"""
台股大盤 API
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from ai_judge.context import get_bars
from ai_judge.chips_store import load_chips, summarize_chips, update_chips
from ai_judge.market_context import futures_context
from api.ai import get_adapter
from crawler.histock_market import fetch_market_snapshot
from database.session import get_db
from screener.rules import evaluate

router = APIRouter()


@router.get("/overview")
async def market_overview(refresh: bool = Query(False, description="強制重新抓 HiStock（預設快取 60 秒）"),
                          fetch: bool = Query(True, description="本地沒有加權指數日 K 時向 TWSE 補抓"),
                          db: Session = Depends(get_db), adapter=Depends(get_adapter)):
    """加權指數即時報價、漲跌家數、法人累積進出、技術面快照、期貨籌碼"""
    snap = fetch_market_snapshot(force=refresh)
    technical, err = None, None
    try:
        bars = get_bars(db, "TAIEX", adapter, fetch=fetch)
        if bars is not None and len(bars) >= 21:
            technical = evaluate(bars)
    except Exception as e:
        err = str(e)
    rows = load_chips(db, 22)
    return {"live": snap, "technical": technical, "technical_error": err,
            "chips_summary": summarize_chips(rows), "chips_latest": rows[-1] if rows else None,
            "derivatives_and_credit": futures_context(db)}


@router.get("/chips")
async def market_chips(days: int = Query(22, le=500), db: Session = Depends(get_db)):
    """資料庫裡的大盤每日籌碼（近 N 日）與摘要"""
    rows = load_chips(db, days)
    return {"summary": summarize_chips(rows), "daily": rows}


@router.post("/chips/update")
async def market_chips_update(db: Session = Depends(get_db)):
    """立即抓 HiStock 三個籌碼子頁並存檔（第一次會回補約 30 個交易日）"""
    return update_chips(db)
