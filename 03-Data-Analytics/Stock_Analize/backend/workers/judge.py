"""
AI 評審團 worker：收盤後對大盤 + 持股 + 重點關注跑 Claude / Codex / Gemini 交互判斷並推播

需要本機已登入的 claude / codex / agy CLI；找不到時這個 worker 自己標記錯誤，不影響其他功能。

    python -m workers.judge          常駐
    python -m workers.judge once     立刻跑一次
"""

import asyncio

from workers.base import Job, Worker


def job_watchlist(db):
    from ai_judge.providers import build_providers_from_env
    from ai_judge.watchlist_runner import run_watchlist
    from data_adapters.taiwan import TaiwanAdapter
    providers, skipped = build_providers_from_env()
    if not providers:
        raise RuntimeError(f"沒有可用的 AI CLI：{skipped}")
    s = asyncio.run(run_watchlist(db, providers, TaiwanAdapter(), notify=True))
    return {"count": s.get("count"), "highlights": s.get("highlights"), "failed": len(s.get("failed", [])),
            "providers": [p.name for p in providers], "unavailable": skipped}


WORKER = Worker("judge", [
    Job("watchlist", job_watchlist, cron="50 16 * * mon-fri", env_cron="AI_SCHEDULE_CRON",
        desc="大盤 + 持股 + 重點關注 AI 評審"),
])

if __name__ == "__main__":
    raise SystemExit(WORKER.main())
