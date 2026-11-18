"""
觀察名單 / 持股 API
"""

from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict
from sqlalchemy.orm import Session

from database.models_ai import WatchlistItem
from database.session import get_db

router = APIRouter()


class WatchlistIn(BaseModel):
    symbol: str
    market: str = "TW"
    name: Optional[str] = None
    kind: str = "watch"            # holding | focus | watch
    group: Optional[str] = None
    horizon: Optional[str] = None  # long | short
    cost: Optional[float] = None
    shares: Optional[float] = None
    stop_loss: Optional[float] = None
    take_profit: Optional[float] = None
    buy_zone_low: Optional[float] = None
    buy_zone_high: Optional[float] = None
    note: Optional[str] = None


class WatchlistOut(WatchlistIn):
    id: int
    is_active: bool

    model_config = ConfigDict(from_attributes=True)


@router.get("", response_model=List[WatchlistOut])
async def list_items(kind: Optional[str] = None, db: Session = Depends(get_db)):
    q = db.query(WatchlistItem).filter(WatchlistItem.is_active == True)  # noqa: E712
    if kind:
        q = q.filter(WatchlistItem.kind == kind)
    return q.order_by(WatchlistItem.kind, WatchlistItem.symbol).all()


@router.put("", response_model=WatchlistOut)
async def upsert_item(item: WatchlistIn, db: Session = Depends(get_db)):
    row = db.query(WatchlistItem).filter(WatchlistItem.symbol == item.symbol,
                                         WatchlistItem.market == item.market).first()
    if row is None:
        row = WatchlistItem(**item.model_dump())
        db.add(row)
    else:
        for k, v in item.model_dump().items():
            setattr(row, k, v)
        row.is_active = True
    db.commit()
    db.refresh(row)
    return row


@router.delete("/{symbol}")
async def remove_item(symbol: str, market: str = "TW", db: Session = Depends(get_db)):
    row = db.query(WatchlistItem).filter(WatchlistItem.symbol == symbol, WatchlistItem.market == market).first()
    if not row:
        raise HTTPException(404, "不在名單中")
    row.is_active = False
    db.commit()
    return {"removed": symbol}
