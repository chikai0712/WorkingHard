"""
新聞 worker：公開資訊觀測站、鉅亨網、MoneyDJ、經濟日報、工商時報、Yahoo（台股 / 美股）、CNBC

每個來源是獨立的工作：某個網站掛掉或改版，只有它自己顯示錯誤，其他來源照常抓。
來源網址在 backend/config/news_sources.json，失效時改那裡即可。

    python -m workers.news               常駐
    python -m workers.news once          全部來源跑一次
    python -m workers.news once cnyes_tw 只跑鉅亨網台股
    python -m workers.news list          列出來源
"""

import os

from workers.base import Job, Worker
from workers.common import tw_symbols, us_symbols


def _make_job(src):
    def run(db):
        from newsfeed.store import fetch_source
        syms = None
        if src.get("per_symbol"):
            syms = tw_symbols(db) if src["market"] == "TW" else us_symbols(db)
        return fetch_source(db, src, syms, max_symbols=int(os.getenv("NEWS_MAX_SYMBOLS", "30")))
    every = src.get("every_minutes") or int(os.getenv("NEWS_INTERVAL_MINUTES", "30"))
    if src.get("per_symbol"):
        every = max(every, 60)          # 個股來源每檔一次請求，頻率放低
    return Job(src["id"], run, every_minutes=every, desc=src["name"] + ("" if src.get("verified") else "（網址未實測）"))


def _cleanup(db):
    from newsfeed.store import cleanup
    return {"deleted": cleanup(db, int(os.getenv("NEWS_RETENTION_DAYS", "90")))}


def build():
    from newsfeed.store import load_sources
    jobs = [_make_job(s) for s in load_sources() if s.get("enabled", True)]
    jobs.append(Job("cleanup", _cleanup, cron="10 3 * * *", desc="刪除 90 天前的新聞"))
    return Worker("news", jobs)


WORKER = build()

if __name__ == "__main__":
    raise SystemExit(WORKER.main())
