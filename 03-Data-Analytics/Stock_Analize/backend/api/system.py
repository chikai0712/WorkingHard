"""
系統狀態：各 worker 是否活著、每個工作上次成功 / 失敗
"""

from datetime import datetime, timedelta

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database.models_ai import WorkerStatus
from database.session import get_db

router = APIRouter()
ALIVE_SECONDS = 180
WORKERS = {
    "crawler": "爬蟲（台股 / 大盤 / 籌碼 / 期貨）",
    "news": "新聞與公告",
    "analysis": "技術分析",
    "judge": "AI 評審團",
    "capital": "群益台指期（Windows）",
}


def _iso(d):
    return d.isoformat(timespec="seconds") if d else None


@router.get("/workers")
async def workers(db: Session = Depends(get_db)):
    rows = db.query(WorkerStatus).all()
    now = datetime.now()
    out = []
    for w, label in WORKERS.items():
        mine = [r for r in rows if r.worker == w]
        hb = next((r.heartbeat for r in mine if r.job == "_heartbeat"), None)
        alive = bool(hb and now - hb < timedelta(seconds=ALIVE_SECONDS))
        jobs = [{"job": r.job, "status": r.status, "last_ok": _iso(r.last_ok), "last_end": _iso(r.last_end),
                 "next_run": _iso(r.next_run), "fail_count": r.fail_count or 0, "last_error": r.last_error,
                 "last_result": r.last_result} for r in sorted(mine, key=lambda r: r.job) if r.job != "_heartbeat"]
        errors = [j for j in jobs if j["status"] == "error"]
        health = "stopped" if not alive else ("degraded" if errors else "ok")
        if not mine:
            health = "never"
        out.append({"worker": w, "label": label, "alive": alive, "heartbeat": _iso(hb), "health": health,
                    "host": next((r.host for r in mine if r.host), None), "jobs": jobs})
    return out
