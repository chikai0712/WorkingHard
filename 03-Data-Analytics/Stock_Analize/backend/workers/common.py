"""worker 之間共用的小工具"""

from typing import List

from database.models import Stock
from database.models_ai import WatchlistItem


def tw_symbols(db, include_index: bool = False) -> List[str]:
    """要追蹤的台股：觀察名單（含持股）+ 資料庫裡的台股"""
    syms = {w.symbol for w in db.query(WatchlistItem).filter(WatchlistItem.is_active == True,  # noqa: E712
                                                              WatchlistItem.market == "TW")}
    syms |= {s.symbol for s in db.query(Stock).filter(Stock.market == "TW", Stock.is_active == True)}  # noqa: E712
    syms.discard("TAIEX")
    out = sorted(syms)
    return (["TAIEX"] + out) if include_index else out


def us_symbols(db) -> List[str]:
    syms = {w.symbol for w in db.query(WatchlistItem).filter(WatchlistItem.is_active == True,  # noqa: E712
                                                              WatchlistItem.market == "US")}
    syms |= {s.symbol for s in db.query(Stock).filter(Stock.market == "US", Stock.is_active == True)}  # noqa: E712
    return sorted(syms)
