"""
爬蟲 worker：台股日K（上市 / 上櫃）、加權指數、大盤籌碼、期貨資料

    python -m workers.crawler            常駐
    python -m workers.crawler once       全部跑一次
    python -m workers.crawler once chips 只跑大盤籌碼
"""

import os

from loguru import logger

from workers.base import Job, Worker
from workers.common import tw_symbols


def job_tw_prices(db):
    """觀察名單與資料庫裡所有台股：增量更新最近一個月日K"""
    from ai_judge.context import refresh_bars
    from data_adapters.taiwan import TaiwanAdapter
    ad = TaiwanAdapter()
    ok, fail = [], []
    for s in tw_symbols(db):
        try:
            refresh_bars(db, s, ad)
            ok.append(s)
        except Exception as e:      # 單一股票失敗不影響其他
            logger.warning(f"[prices] {s} 失敗：{e}")
            fail.append(s)
    if fail and not ok:
        raise RuntimeError(f"全部失敗（{len(fail)} 檔），可能是 TWSE / TPEx 連線問題")
    return {"ok": len(ok), "failed": fail}


def job_taiex(db):
    from ai_judge.context import refresh_bars
    from data_adapters.taiwan import TaiwanAdapter
    n = refresh_bars(db, "TAIEX", TaiwanAdapter())
    return {"updated_rows": n}


def job_chips(db):
    from ai_judge.chips_store import update_chips
    res = update_chips(db)
    if not any(res["pages"].values()):
        raise RuntimeError(f"HiStock 三個籌碼頁都沒解析到資料：{res['pages']}")
    return res


def job_futures(db):
    """既有的期貨 / 三大法人 / 融資融券爬蟲（TAIFEX、TWSE）"""
    from datetime import date
    from crawler.futures_data_fetcher import FuturesDataFetcher
    success, total = FuturesDataFetcher(db).fetch_and_save_all(date.today())
    if total and not success:
        raise RuntimeError(f"期貨資料 0/{total} 成功")
    return {"success": success, "total": total}


def job_legacy_prices(db):
    """舊版儀表板用的 yfinance 價格更新（含美股）；僅交易時間執行"""
    from scheduler.tasks import is_trading_hours
    if not is_trading_hours():
        return {"skipped": "不在交易時間"}
    from crawler.stock_crawler import StockCrawler
    use_rt = os.getenv("USE_TWSE_REALTIME", "False").lower() == "true"
    return StockCrawler(db, use_realtime=use_rt).update_all_stocks()


WORKER = Worker("crawler", [
    Job("tw_prices", job_tw_prices, cron="45 14 * * mon-fri", env_cron="CRAWLER_PRICES_CRON",
        desc="台股日K（上市+上櫃）"),
    Job("taiex", job_taiex, cron="50 14 * * mon-fri", env_cron="CRAWLER_TAIEX_CRON", desc="加權指數日K"),
    Job("futures", job_futures, cron="35 15 * * mon-fri", env_cron="CRAWLER_FUTURES_CRON",
        desc="期貨 / 三大法人 / 融資融券（TAIFEX、TWSE）"),
    Job("chips", job_chips, cron="20 16 * * mon-fri", env_cron="CHIPS_UPDATE_CRON",
        desc="大盤籌碼（HiStock 三大法人 / 選擇權 / 融資融券）"),
    Job("chips_retry", job_chips, cron="30 21 * * mon-fri", desc="大盤籌碼補抓（晚間公布較慢時）"),
    Job("legacy_prices", job_legacy_prices, every_minutes=int(os.getenv("UPDATE_INTERVAL_MINUTES", "5")),
        desc="舊版儀表板即時價格（yfinance，交易時間）"),
])

if __name__ == "__main__":
    raise SystemExit(WORKER.main())
