#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
股票資訊儀表板 - 後端主程式
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import os
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv

from api import stocks, prices, indicators, dashboard, futures, options, margin
from api import ai, watchlist, screener, market, news, system
from scheduler.tasks import setup_scheduler
from database.session import init_db
from services.telegram_bot import TelegramResearchBot

# 載入環境變數
load_dotenv()

def _send_missed_morning_report() -> None:
    """Send one missed morning report per Taiwan trading date when enabled."""
    if os.getenv("SEND_MISSED_MORNING_REPORT", "False").lower() != "true":
        return

    import pytz

    now = datetime.now(pytz.timezone("Asia/Taipei"))
    if now.weekday() >= 5 or now.hour < 8:
        return

    marker = Path(os.getenv("MORNING_REPORT_MARKER", "data/.morning_report_sent"))
    marker.parent.mkdir(parents=True, exist_ok=True)
    if marker.exists() and marker.read_text(encoding="utf-8").strip() == now.date().isoformat():
        return

    from services.daily_research import send_taiwan_futures_morning_note

    if send_taiwan_futures_morning_note():
        marker.write_text(now.date().isoformat(), encoding="utf-8")
        print(f"✅ 補發今日早報完成：{now.date().isoformat()}")
    else:
        print("⚠️ 今日早報補發失敗，將於下次啟動重試")


async def lifespan(app: FastAPI):
    # 啟動時執行
    print("🚀 啟動股票資訊儀表板後端服務...")
    telegram_bot = TelegramResearchBot.from_environment()
    app.state.telegram_bot = telegram_bot
    scheduler = None
    
    # 初始化資料庫
    init_db()
    print("✅ 資料庫初始化完成")
    
    # 網頁只負責顯示；排程改由獨立的 workers 執行（python -m workers.crawler 等）
    # 想讓網頁像舊版一樣自己跑排程，設定 WEB_RUN_SCHEDULER=true
    scheduler = None
    if os.getenv("WEB_RUN_SCHEDULER", "false").lower() == "true":
        scheduler = setup_scheduler()
        scheduler.start()
        print("✅ 網頁內建排程已啟動（WEB_RUN_SCHEDULER=true）")
    else:
        print("ℹ️  排程由 workers 執行（爬蟲 / 新聞 / 分析 / AI 評審團），網頁不跑排程")
    app.state.scheduler = scheduler

    if telegram_bot:
        telegram_bot.start()
        print("✅ Telegram 股票研究 Bot 已啟動")
    else:
        print("ℹ️ Telegram Bot 未設定，跳過接收服務")
    
    yield
    
    # 關閉時執行
    print("🛑 關閉服務...")
    if telegram_bot:
        telegram_bot.stop()
    if scheduler is not None:
        scheduler.shutdown()
        print("✅ 定時任務已關閉")

# 建立 FastAPI 應用程式
app = FastAPI(
    title="股票資訊儀表板 API",
    description="自動化股票資訊抓取與顯示系統",
    version="1.0.0",
    lifespan=lifespan
)

# CORS 設定
origins = os.getenv("CORS_ORIGINS", "http://localhost:3000,http://localhost:5173").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 註冊路由
app.include_router(stocks.router, prefix="/api/stocks", tags=["股票"])
app.include_router(prices.router, prefix="/api/stocks", tags=["價格"])
app.include_router(indicators.router, prefix="/api/stocks", tags=["技術指標"])
app.include_router(dashboard.router, prefix="/api/dashboard", tags=["儀表板"])
app.include_router(futures.router, prefix="/api/futures", tags=["期貨"])
app.include_router(options.router, prefix="/api/futures/options", tags=["選擇權"])
app.include_router(margin.router, prefix="/api/futures", tags=["融資融券"])
app.include_router(ai.router, prefix="/api/ai", tags=["AI 評審團"])
app.include_router(watchlist.router, prefix="/api/watchlist", tags=["觀察名單"])
app.include_router(screener.router, prefix="/api/screener", tags=["選股篩選"])
app.include_router(market.router, prefix="/api/market", tags=["台股大盤"])
app.include_router(news.router, prefix="/api/news", tags=["新聞"])
app.include_router(system.router, prefix="/api/system", tags=["系統狀態"])

# 根路徑
@app.get("/")
async def root():
    return {
        "message": "股票資訊儀表板 API",
        "version": "1.0.0",
        "docs": "/docs"
    }

# 健康檢查
@app.get("/health")
async def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", 8000))
    uvicorn.run(app, host=host, port=port)

