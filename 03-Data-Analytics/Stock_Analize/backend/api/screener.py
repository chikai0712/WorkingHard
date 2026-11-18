"""
選股篩選 API：對觀察名單（或指定代號）跑規則評分
"""

from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from ai_judge.context import get_bars
from api.ai import get_adapter
from database.models import Stock
from database.models_ai import WatchlistItem
from database.session import get_db
from screener.rules import evaluate

router = APIRouter()


@router.get("")
async def run_screener(symbols: Optional[str] = Query(None, description="逗號分隔；留空則用觀察名單 + 已有資料的股票"),
                       tag: Optional[str] = Query(None, description="只回傳含此標籤者，例如 buy_signal"),
                       fetch: bool = Query(False, description="缺資料時向 TWSE 補抓（每檔約 18 秒）"),
                       db: Session = Depends(get_db), adapter=Depends(get_adapter)):
    if symbols:
        syms = [s.strip() for s in symbols.split(",") if s.strip()]
    else:
        syms = sorted({w.symbol for w in db.query(WatchlistItem).filter(WatchlistItem.is_active == True)}  # noqa: E712
                      | {s.symbol for s in db.query(Stock).filter(Stock.market == "TW", Stock.is_active == True)})  # noqa: E712
    results, missing = [], []
    for s in syms:
        df = get_bars(db, s, adapter, fetch=fetch)
        if df is None or len(df) < 21:
            missing.append(s)
            continue
        snap = evaluate(df)
        if tag and tag not in snap["tags"]:
            continue
        results.append({"symbol": s, **snap})
    results.sort(key=lambda r: (r["health_score"], r["score"]), reverse=True)
    return {"count": len(results), "results": results, "missing_data": missing}
