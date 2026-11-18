"""
群益 worker（Windows 專用）：台指期即時 Tick → 分鐘K → 指標 → 警示 → Telegram

包一層「掛掉自動重啟」：群益斷線、例外、登入失敗時，等一段時間後重新啟動監控，
不會影響 Mac 上的爬蟲、新聞、分析、AI 評審團。

    cd backend
    .venv\\Scripts\\python.exe -m workers.capital          常駐（自動重啟）
    .venv\\Scripts\\python.exe -m workers.capital check    只跑連線診斷
"""

import os
import sys
import threading
import time
from datetime import datetime

from loguru import logger

from workers.base import LOG_DIR, Worker

WORKER = Worker("capital", [])
RESTART_WAIT = int(os.getenv("CAPITAL_RESTART_SECONDS", "60"))


def _heartbeat_loop(stop: threading.Event):
    while not stop.is_set():
        WORKER.heartbeat()
        stop.wait(60)


def _set(status: str, error: str = None, result=None):
    from database.models_ai import WorkerStatus  # noqa: F401
    from database.session import SessionLocal
    db = SessionLocal()
    try:
        st = WORKER._status(db, "monitor")
        st.status = status
        now = datetime.now()
        if status == "running":
            st.last_start = now
            st.run_count = (st.run_count or 0) + 1
        else:
            st.last_end = now
        if status == "error":
            st.fail_count = (st.fail_count or 0) + 1
            st.last_error = (error or "")[:2000]
        if status == "ok":
            st.last_ok, st.fail_count, st.last_error = now, 0, None
        if result is not None:
            st.last_result = result
        WORKER._safe_commit(db)
    finally:
        db.close()


def serve():
    if sys.platform != "win32":
        print("群益 worker 只能在 Windows 執行（需要 SKCOM）")
        return 2
    from database.session import init_db
    os.makedirs(LOG_DIR, exist_ok=True)
    logger.add(os.path.join(LOG_DIR, "capital.log"), rotation="10 MB", retention=5, encoding="utf-8")
    init_db()
    stop = threading.Event()
    threading.Thread(target=_heartbeat_loop, args=(stop,), daemon=True).start()
    from capital_api import windows_monitor
    try:
        while True:
            _set("running")
            t0 = time.monotonic()
            try:
                windows_monitor._running = True
                windows_monitor.main()
                if not windows_monitor._running:      # 使用者按 Ctrl+C
                    _set("ok", result={"stopped": "manual"})
                    break
                _set("error", "監控主程式結束（可能是登入或報價連線失敗，見 logs/capital.log）")
            except KeyboardInterrupt:
                _set("ok", result={"stopped": "manual"})
                break
            except Exception as e:
                logger.exception("[capital] 監控例外")
                _set("error", f"{type(e).__name__}: {e}")
            ran = time.monotonic() - t0
            logger.warning(f"[capital] 監控停止（運作 {ran:.0f} 秒），{RESTART_WAIT} 秒後重新啟動")
            time.sleep(RESTART_WAIT)
    finally:
        stop.set()
    return 0


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv and argv[0] == "check":
        import runpy
        runpy.run_path(os.path.join(os.path.dirname(os.path.dirname(__file__)), "capital_api", "check_capital.py"),
                       run_name="__main__")
        return 0
    return serve()


if __name__ == "__main__":
    raise SystemExit(main())
