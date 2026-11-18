"""
AI 評審團排程：收盤後對觀察名單（預設持股 + 重點關注）跑判斷並推播

環境變數：
  AI_SCHEDULE_ENABLED  true/false（預設 true；沒有可用模型時任務會自動略過）
  AI_SCHEDULE_CRON     crontab 格式，台北時間（預設 "40 16 * * mon-fri"：法人資料公布後）
                       星期請用 mon-fri 這類英文縮寫：APScheduler 的數字星期 0=週一，寫 1-5 會變成週二到週六
  AI_SCHEDULE_KINDS    要跑的名單類型（預設 holding,focus）
  AI_SCHEDULE_MAX      每次最多幾檔（預設 20）
"""

import asyncio
import os

import pytz
from apscheduler.triggers.cron import CronTrigger
from loguru import logger


def run_watchlist_job():
    from ai_judge.providers import build_providers_from_env
    from ai_judge.watchlist_runner import run_watchlist
    from data_adapters.taiwan import TaiwanAdapter
    from database.session import SessionLocal

    providers, skipped = build_providers_from_env()
    if not providers:
        logger.warning(f"[AI 排程] 沒有可用模型，略過：{skipped}")
        return
    db = SessionLocal()
    try:
        s = asyncio.run(run_watchlist(db, providers, TaiwanAdapter(), notify=True))
        logger.info(f"[AI 排程] 完成 {s.get('count')} 檔，重點 {s.get('highlights')}，失敗 {len(s.get('failed', []))}")
    except Exception:
        logger.exception("[AI 排程] 執行失敗")
    finally:
        db.close()


def update_chips_job():
    from ai_judge.chips_store import update_chips
    from database.session import SessionLocal
    db = SessionLocal()
    try:
        update_chips(db)
    except Exception:
        logger.exception("[籌碼] 更新失敗")
    finally:
        db.close()


def setup_ai_scheduler(scheduler) -> None:
    # 大盤籌碼每日存檔（不需要 AI，一律啟用）；選擇權、期貨未平倉約 15:00 後公布
    chips_cron = os.getenv("CHIPS_UPDATE_CRON", "20 16 * * mon-fri")
    scheduler.add_job(func=update_chips_job,
                      trigger=CronTrigger.from_crontab(chips_cron, timezone=pytz.timezone("Asia/Taipei")),
                      id="market_chips_update", name="大盤籌碼存檔", replace_existing=True,
                      max_instances=1, coalesce=True, misfire_grace_time=3600)
    print(f"✅ 大盤籌碼存檔排程：{chips_cron}（台北時間）")

    if os.getenv("AI_SCHEDULE_ENABLED", "true").lower() != "true":
        print("⏸️  AI 評審團排程未啟用（AI_SCHEDULE_ENABLED=false）")
        return
    cron = os.getenv("AI_SCHEDULE_CRON", "40 16 * * mon-fri")
    scheduler.add_job(
        func=run_watchlist_job,
        trigger=CronTrigger.from_crontab(cron, timezone=pytz.timezone("Asia/Taipei")),
        id="ai_watchlist_judgment",
        name="觀察名單 AI 評審",
        replace_existing=True,
        max_instances=1,
        coalesce=True,
        misfire_grace_time=1800,
    )
    print(f"✅ AI 評審團排程：{cron}（台北時間）")
