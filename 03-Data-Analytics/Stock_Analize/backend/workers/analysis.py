"""
技術分析 worker：收盤後對所有追蹤標的計算指標、健康分數、選股標籤並存進資料庫

只讀資料庫裡的日K，不連外網：爬蟲壞掉時它用上一次的K線照算，
它壞掉時 AI 評審團會改成直接用K線即時計算。

    python -m workers.analysis         常駐
    python -m workers.analysis once    立刻算一次
"""

from loguru import logger

from workers.base import Job, Worker
from workers.common import tw_symbols


def job_compute(db):
    from ai_judge.context import load_bars
    from screener.rules import evaluate
    from screener.store import save_snapshot
    done, skipped, failed = 0, [], []
    for s in tw_symbols(db, include_index=True):
        try:
            df = load_bars(db, s, min_bars=21)
            if df is None:
                skipped.append(s)
                continue
            save_snapshot(db, s, evaluate(df))
            done += 1
        except Exception as e:
            db.rollback()
            logger.warning(f"[analysis] {s} 失敗：{e}")
            failed.append(s)
    if failed and not done:
        raise RuntimeError(f"全部計算失敗：{failed[:5]}")
    return {"computed": done, "no_data": skipped, "failed": failed}


WORKER = Worker("analysis", [
    Job("compute", job_compute, cron="0 15 * * mon-fri", env_cron="ANALYSIS_CRON", desc="收盤後技術分析"),
    Job("compute_late", job_compute, cron="40 16 * * mon-fri", desc="籌碼與補抓後再算一次"),
])

if __name__ == "__main__":
    raise SystemExit(WORKER.main())
