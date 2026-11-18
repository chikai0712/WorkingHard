"""
組裝給 AI 評審團的資料包（盡量精簡，省 token）
"""

from datetime import date, timedelta
from typing import Any, Dict, Optional

import pandas as pd
from loguru import logger
from sqlalchemy.orm import Session

from data_adapters.base import MarketDataAdapter, OHLCV
from database.models import Stock, StockPrice
from database.models_ai import WatchlistItem
from screener.rules import compute_indicators, evaluate
from data_adapters.taiex import is_index


def load_bars(db: Session, symbol: str, min_bars: int = 60) -> Optional[pd.DataFrame]:
    stock = db.query(Stock).filter(Stock.symbol == symbol).first()
    if not stock:
        return None
    rows = (db.query(StockPrice).filter(StockPrice.stock_id == stock.id)
            .order_by(StockPrice.date.desc()).limit(250).all())
    if len(rows) < min_bars:
        return None
    df = pd.DataFrame([{"date": r.date, "open": r.open, "high": r.high, "low": r.low,
                        "close": r.close, "volume": r.volume or 0} for r in rows])
    return df.set_index("date").sort_index()[OHLCV]


def save_bars(db: Session, symbol: str, df: pd.DataFrame, market: str = "TW") -> int:
    """寫入日 K；已存在的日期會以新資料覆蓋（修正盤中寫入的未收盤 K 棒）"""
    stock = db.query(Stock).filter(Stock.symbol == symbol).first()
    if not stock:
        stock = Stock(symbol=symbol, market="INDEX" if symbol == "TAIEX" else market,
                      name="加權指數" if symbol == "TAIEX" else symbol)
        db.add(stock)
        db.flush()
    existing = {r.date: r for r in db.query(StockPrice).filter(StockPrice.stock_id == stock.id,
                                                                StockPrice.date >= min(df.index))}
    n, prev = 0, None
    for dt, r in df.iterrows():
        chg = (r.close - prev) if prev else None
        pct = (chg / prev * 100) if prev else None
        row = existing.get(dt)
        if row is None:
            db.add(StockPrice(stock_id=stock.id, date=dt, open=r.open, high=r.high, low=r.low,
                              close=r.close, volume=int(r.volume or 0), change_amount=chg, change_percent=pct))
            n += 1
        elif (row.close, row.high, row.low, row.volume) != (r.close, r.high, r.low, int(r.volume or 0)):
            row.open, row.high, row.low, row.close, row.volume = r.open, r.high, r.low, r.close, int(r.volume or 0)
            if chg is not None:
                row.change_amount, row.change_percent = chg, pct
            n += 1
        prev = r.close
    db.commit()
    return n


def refresh_bars(db: Session, symbol: str, adapter: MarketDataAdapter, months: int = 1) -> int:
    """增量更新最近 N 個月日 K（本地不足 60 根時補 6 個月）"""
    if load_bars(db, symbol) is None:
        months = max(months, 6)
    df = adapter.get_daily(symbol, months=months)
    return save_bars(db, symbol, df) if df is not None and len(df) else 0


def get_bars(db: Session, symbol: str, adapter: Optional[MarketDataAdapter] = None,
             fetch: bool = True) -> Optional[pd.DataFrame]:
    symbol = normalize_symbol(symbol)
    df = load_bars(db, symbol)
    if df is None and fetch and adapter is not None:
        logger.info(f"[context] {symbol} 本地資料不足，向 {adapter.name} 補抓")
        df = adapter.get_daily(symbol, months=6)
        if df is not None and len(df):
            save_bars(db, symbol, df)
    return df


def _latest_institutional(adapter: Optional[MarketDataAdapter], symbol: str,
                          as_of: date) -> Optional[Dict[str, float]]:
    if adapter is None:
        return None
    for back in range(0, 5):
        d = as_of - timedelta(days=back)
        data = adapter.get_institutional(d)
        if data:
            v = data.get(symbol)
            return {**v, "date": str(d)} if v else None
    return None


def normalize_symbol(symbol: str) -> str:
    return "TAIEX" if is_index(symbol) else symbol.strip().upper()


def build_context(db: Session, symbol: str, adapter: Optional[MarketDataAdapter] = None,
                  fetch: bool = True, with_institutional: bool = True) -> Dict[str, Any]:
    symbol = normalize_symbol(symbol)
    if symbol == "TAIEX":
        from ai_judge.market_context import build_market_context
        return build_market_context(db, get_bars(db, symbol, adapter, fetch))
    df = get_bars(db, symbol, adapter, fetch)
    if df is None or len(df) < 21:
        raise ValueError(f"{symbol} 沒有足夠的日 K 資料")

    as_of = df.index[-1]
    inst = _latest_institutional(adapter, symbol, as_of) if with_institutional else None
    snap = evaluate(df, inst=inst)     # 即時計算一定成功；analysis worker 的存檔只作為紀錄與網頁顯示

    ind = compute_indicators(df).tail(20)
    recent = [{"date": str(i), "close": round(r.close, 2), "vol_ratio": round(r.vol_ratio, 2)
               if pd.notna(r.vol_ratio) else None, "rsi": round(r.rsi14, 1)} for i, r in ind.iterrows()]

    stock = db.query(Stock).filter(Stock.symbol == symbol).first()
    wl = db.query(WatchlistItem).filter(WatchlistItem.symbol == symbol, WatchlistItem.is_active == True).first()  # noqa: E712
    position = None
    if wl:
        position = {k: getattr(wl, k) for k in ("kind", "horizon", "cost", "shares", "stop_loss",
                                               "take_profit", "buy_zone_low", "buy_zone_high", "note")
                    if getattr(wl, k) is not None}
        if wl.cost:
            position["unrealized_pct"] = round((snap["price"] / wl.cost - 1) * 100, 2)

    return {
        "symbol": symbol,
        "name": (stock.name if stock and stock.name != symbol else None) or (wl.name if wl else None),
        "market": "TW",
        "as_of": str(as_of),
        "price": snap["price"],
        "screener": snap,
        "institutional_latest": inst,
        "recent_20d": recent,
        "position": position,
        "news_7d": _news(db, symbol, "TW"),
        "notes": "institutional 單位為股；vol_ratio = 當日量 / 5 日均量；ibs = (收-低)/(高-低)；"
                 "news_7d 為近 7 天相關新聞與公告標題（可能不完整，僅供參考）",
    }


def _news(db: Session, symbol: Optional[str], market: str, limit: int = 8):
    """近 7 天新聞標題；新聞 worker 沒在跑或表不存在時回傳空清單，不影響判斷"""
    try:
        from newsfeed.store import recent_news
        return [{"date": n["published_at"], "source": n["source"], "title": n["title"]}
                for n in recent_news(db, symbol=symbol, market=market if symbol else market, limit=limit)]
    except Exception as e:
        logger.debug(f"[context] 讀新聞失敗：{e}")
        return []
