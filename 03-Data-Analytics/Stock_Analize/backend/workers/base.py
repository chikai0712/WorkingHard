"""
Worker 共用框架

- 每個工作（job）包在 try/except 裡：一個工作出錯，同一個 worker 的其他工作照跑
- 每次執行都把狀態寫進 worker_status 表（running / ok / error、連續失敗次數、錯誤訊息）
- 每個 worker 有自己的紀錄檔 logs/<worker>.log
- 每 60 秒寫一次 heartbeat，網頁可判斷 worker 是否還活著
"""

import argparse
import os
import signal
import socket
import sys
import time
import traceback
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Callable, Dict, List, Optional

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv  # noqa: E402

load_dotenv(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env"))

import pytz  # noqa: E402
from apscheduler.schedulers.blocking import BlockingScheduler  # noqa: E402
from apscheduler.triggers.cron import CronTrigger  # noqa: E402
from apscheduler.triggers.interval import IntervalTrigger  # noqa: E402
from loguru import logger  # noqa: E402

TZ = pytz.timezone("Asia/Taipei")
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LOG_DIR = os.path.join(ROOT, "logs")


@dataclass
class Job:
    name: str
    func: Callable[[Any], Any]          # func(db) -> 可序列化的結果
    cron: Optional[str] = None          # crontab（台北時間），星期用 mon-fri
    every_minutes: Optional[int] = None
    run_on_start: bool = False
    desc: str = ""
    env_cron: Optional[str] = None      # 可用環境變數覆寫 cron


@dataclass
class Worker:
    name: str
    jobs: List[Job] = field(default_factory=list)

    # ---------------------------------------------------------------- 狀態
    def _status(self, db, job: str):
        from database.models_ai import WorkerStatus
        row = db.query(WorkerStatus).filter(WorkerStatus.worker == self.name, WorkerStatus.job == job).first()
        if row is None:
            row = WorkerStatus(worker=self.name, job=job, status="idle", run_count=0, fail_count=0)
            db.add(row)
        row.host, row.pid, row.heartbeat = socket.gethostname(), os.getpid(), datetime.now()
        return row

    def _safe_commit(self, db):
        try:
            db.commit()
        except Exception as e:
            db.rollback()
            logger.warning(f"[{self.name}] 狀態寫入失敗：{e}")

    def run_job(self, job: Job) -> bool:
        from database.session import SessionLocal
        db = SessionLocal()
        t0 = time.monotonic()
        try:
            st = self._status(db, job.name)
            st.status, st.last_start = "running", datetime.now()
            self._safe_commit(db)
            logger.info(f"[{self.name}.{job.name}] 開始")
            result = job.func(db)
            st = self._status(db, job.name)
            st.status, st.last_end, st.last_ok = "ok", datetime.now(), datetime.now()
            st.run_count = (st.run_count or 0) + 1
            st.fail_count, st.last_error = 0, None
            st.last_result = _jsonable(result)
            self._safe_commit(db)
            logger.info(f"[{self.name}.{job.name}] 完成（{time.monotonic() - t0:.1f}s）：{st.last_result}")
            return True
        except Exception as e:
            db.rollback()
            logger.error(f"[{self.name}.{job.name}] 失敗：{e}\n{traceback.format_exc()}")
            try:
                st = self._status(db, job.name)
                st.status, st.last_end = "error", datetime.now()
                st.run_count = (st.run_count or 0) + 1
                st.fail_count = (st.fail_count or 0) + 1
                st.last_error = f"{type(e).__name__}: {e}"[:2000]
                self._safe_commit(db)
            except Exception:
                pass
            return False
        finally:
            db.close()

    def heartbeat(self):
        from database.models_ai import WorkerStatus
        from database.session import SessionLocal
        db = SessionLocal()
        try:
            st = self._status(db, "_heartbeat")
            st.status = "ok"
            self._safe_commit(db)
            sched = getattr(self, "_sched", None)
            if sched:
                for j in sched.get_jobs():
                    row = db.query(WorkerStatus).filter(WorkerStatus.worker == self.name,
                                                        WorkerStatus.job == j.id).first()
                    if row and j.next_run_time:
                        row.next_run = j.next_run_time.replace(tzinfo=None)
                self._safe_commit(db)
        except Exception as e:
            logger.warning(f"[{self.name}] heartbeat 失敗：{e}")
        finally:
            db.close()

    # ---------------------------------------------------------------- 執行
    def _setup_logging(self):
        os.makedirs(LOG_DIR, exist_ok=True)
        logger.add(os.path.join(LOG_DIR, f"{self.name}.log"), rotation="10 MB", retention=5,
                   encoding="utf-8", enqueue=True)

    def serve(self):
        from database.session import init_db
        self._setup_logging()
        init_db()
        sched = BlockingScheduler(timezone=TZ)
        self._sched = sched
        for job in self.jobs:
            cron = os.getenv(job.env_cron) if job.env_cron and os.getenv(job.env_cron) else job.cron
            if cron:
                trig = CronTrigger.from_crontab(cron, timezone=TZ)
                when = cron
            elif job.every_minutes:
                trig = IntervalTrigger(minutes=job.every_minutes)
                when = f"每 {job.every_minutes} 分鐘"
            else:
                continue
            sched.add_job(self.run_job, trig, args=[job], id=job.name, name=job.desc or job.name,
                          max_instances=1, coalesce=True, misfire_grace_time=3600)
            logger.info(f"[{self.name}] 排程 {job.name}：{when}  {job.desc}")
        sched.add_job(self.heartbeat, IntervalTrigger(seconds=60), id="_heartbeat", next_run_time=datetime.now(TZ))

        def stop(*_):
            logger.info(f"[{self.name}] 收到停止訊號")
            sched.shutdown(wait=False)

        signal.signal(signal.SIGINT, stop)
        signal.signal(signal.SIGTERM, stop)
        for job in self.jobs:
            if job.run_on_start:
                self.run_job(job)
        logger.info(f"[{self.name}] 啟動（PID {os.getpid()}）")
        sched.start()

    def main(self, argv=None):
        ap = argparse.ArgumentParser(prog=f"python -m workers.{self.name}")
        ap.add_argument("cmd", nargs="?", default="run", choices=["run", "once", "list"])
        ap.add_argument("job", nargs="*", help="once 時要跑的工作名稱（留空 = 全部）")
        a = ap.parse_args(argv)
        if a.cmd == "list":
            for j in self.jobs:
                print(f"{j.name:16s} {j.cron or (f'每 {j.every_minutes} 分鐘' if j.every_minutes else '手動')}  {j.desc}")
            return 0
        if a.cmd == "once":
            from database.session import init_db
            self._setup_logging()
            init_db()
            targets = [j for j in self.jobs if not a.job or j.name in a.job]
            if not targets:
                print(f"找不到工作：{a.job}；可用：{[j.name for j in self.jobs]}")
                return 2
            ok = all([self.run_job(j) for j in targets])
            return 0 if ok else 1
        self.serve()
        return 0


def _jsonable(x):
    if x is None or isinstance(x, (str, int, float, bool)):
        return x
    if isinstance(x, dict):
        return {str(k): _jsonable(v) for k, v in x.items()}
    if isinstance(x, (list, tuple, set)):
        return [_jsonable(v) for v in x]
    return str(x)
