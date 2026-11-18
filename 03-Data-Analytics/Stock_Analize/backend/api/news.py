"""
新聞 API（資料由 news worker 寫入）
"""

from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from database.session import get_db
from newsfeed.store import load_sources, recent_news

router = APIRouter()


@router.get("")
async def list_news(symbol: Optional[str] = None, market: Optional[str] = Query(None, description="TW / US"),
                    source: Optional[str] = None, days: int = Query(7, le=90), limit: int = Query(50, le=500),
                    db: Session = Depends(get_db)):
    return recent_news(db, symbol=symbol, market=market, source=source, days=days, limit=limit)


@router.get("/sources")
async def list_sources():
    return [{k: s.get(k) for k in ("id", "name", "market", "type", "enabled", "verified", "per_symbol")}
            for s in load_sources()]
