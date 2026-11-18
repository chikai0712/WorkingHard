"""SQLite 狀態層：寫入、跨平台去重、狀態機與事件紀錄。"""
from __future__ import annotations

import json
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Iterable, Optional

from .schema import STATUSES, Job

SCHEMA = """
CREATE TABLE IF NOT EXISTS jobs (
  job_uid TEXT PRIMARY KEY,
  dedup_hash TEXT NOT NULL,
  source TEXT NOT NULL,
  source_id TEXT NOT NULL,
  title TEXT, company TEXT, url TEXT, location TEXT, is_remote INTEGER,
  salary_min INTEGER, salary_max INTEGER, salary_raw TEXT,
  description TEXT, posted_date TEXT, keyword TEXT, extra TEXT,
  also_on TEXT DEFAULT '[]',
  status TEXT NOT NULL DEFAULT 'NEW',
  filter_reason TEXT,
  ai_grade TEXT, ai_score INTEGER, ai_summary TEXT, ai_match TEXT, ai_gaps TEXT, ai_direction TEXT,
  resume_file TEXT,
  first_seen TEXT, last_seen TEXT, updated_at TEXT
);
CREATE INDEX IF NOT EXISTS ix_jobs_hash ON jobs(dedup_hash);
CREATE INDEX IF NOT EXISTS ix_jobs_status ON jobs(status);
CREATE TABLE IF NOT EXISTS events (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  job_uid TEXT, at TEXT, from_status TEXT, to_status TEXT, note TEXT
);
CREATE TABLE IF NOT EXISTS runs (
  run_id TEXT PRIMARY KEY, kind TEXT, started_at TEXT, finished_at TEXT, stats TEXT
);
"""


def now() -> str:
    return datetime.now().isoformat(timespec="seconds")


class DB:
    def __init__(self, path: str | Path):
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(str(path))
        self.conn.row_factory = sqlite3.Row
        self.conn.executescript(SCHEMA)

    # ---------- 寫入與去重 ----------
    def upsert(self, job: Job) -> str:
        """回傳 'new'、'seen'（同一筆再次出現）或 'duplicate'（其他平台已有同公司同職稱）。"""
        c = self.conn
        t = now()
        row = c.execute("SELECT job_uid FROM jobs WHERE job_uid=?", (job.job_uid,)).fetchone()
        if row:
            c.execute("UPDATE jobs SET last_seen=? WHERE job_uid=?", (t, job.job_uid))
            return "seen"
        dup = c.execute("SELECT job_uid, also_on FROM jobs WHERE dedup_hash=?", (job.dedup_hash,)).fetchone()
        if dup:
            also = json.loads(dup["also_on"] or "[]")
            entry = {"source": job.source, "job_uid": job.job_uid, "url": job.url}
            if job.job_uid not in [a["job_uid"] for a in also]:
                also.append(entry)
                c.execute("UPDATE jobs SET also_on=?, last_seen=? WHERE job_uid=?", (json.dumps(also, ensure_ascii=False), t, dup["job_uid"]))
            return "duplicate"
        c.execute(
            """INSERT INTO jobs (job_uid,dedup_hash,source,source_id,title,company,url,location,is_remote,
               salary_min,salary_max,salary_raw,description,posted_date,keyword,extra,status,first_seen,last_seen,updated_at)
               VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,'NEW',?,?,?)""",
            (job.job_uid, job.dedup_hash, job.source, job.source_id, job.title, job.company, job.url, job.location,
             int(job.is_remote), job.salary_min, job.salary_max, job.salary_raw, job.description, job.posted_date,
             job.keyword, json.dumps(job.extra, ensure_ascii=False, default=str), t, t, t),
        )
        self._event(job.job_uid, None, "NEW", f"source={job.source} keyword={job.keyword}")
        return "new"

    # ---------- 狀態 ----------
    def set_status(self, job_uid: str, status: str, note: str = "", **fields) -> bool:
        if status not in STATUSES:
            raise ValueError(f"未知狀態 {status}，可用：{', '.join(STATUSES)}")
        row = self.get(job_uid)
        if not row:
            return False
        sets = ["status=?", "updated_at=?"] + [f"{k}=?" for k in fields]
        self.conn.execute(f"UPDATE jobs SET {', '.join(sets)} WHERE job_uid=?", (status, now(), *fields.values(), job_uid))
        self._event(job_uid, row["status"], status, note)
        return True

    def _event(self, job_uid, frm, to, note):
        self.conn.execute("INSERT INTO events (job_uid,at,from_status,to_status,note) VALUES (?,?,?,?,?)", (job_uid, now(), frm, to, note))

    # ---------- 查詢 ----------
    def get(self, job_uid: str) -> Optional[sqlite3.Row]:
        return self.conn.execute("SELECT * FROM jobs WHERE job_uid=?", (job_uid,)).fetchone()

    def by_status(self, *statuses: str, limit: int = 1000) -> list[sqlite3.Row]:
        q = f"SELECT * FROM jobs WHERE status IN ({','.join('?' * len(statuses))}) ORDER BY first_seen DESC LIMIT ?"
        return self.conn.execute(q, (*statuses, limit)).fetchall()

    def counts(self) -> dict:
        return {r["status"]: r["n"] for r in self.conn.execute("SELECT status, COUNT(*) n FROM jobs GROUP BY status")}

    def log_run(self, run_id: str, kind: str, started: str, stats: dict):
        self.conn.execute("INSERT OR REPLACE INTO runs VALUES (?,?,?,?,?)", (run_id, kind, started, now(), json.dumps(stats, ensure_ascii=False)))

    def commit(self):
        self.conn.commit()

    def close(self):
        self.conn.commit()
        self.conn.close()


def iter_rows(rows: Iterable[sqlite3.Row]) -> Iterable[dict]:
    for r in rows:
        d = dict(r)
        for k in ("extra", "also_on", "ai_match", "ai_gaps"):
            if d.get(k):
                try:
                    d[k] = json.loads(d[k])
                except (TypeError, ValueError):
                    pass
        yield d
