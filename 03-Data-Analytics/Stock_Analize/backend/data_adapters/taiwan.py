"""
台股統一入口：自動判別上市（TWSE）或上櫃（TPEx），並快取法人資料
"""

from datetime import date
from typing import Dict, Optional

import pandas as pd
from loguru import logger

from data_adapters.base import MarketDataAdapter
from data_adapters.taiex import TaiexAdapter, is_index
from data_adapters.tpex import TPExAdapter
from data_adapters.twse import TWSEAdapter


class TaiwanAdapter(MarketDataAdapter):
    name = "taiwan"
    _board_cache: Dict[str, str] = {}               # symbol -> twse | tpex（跨實例共用）
    _insti_cache: Dict[date, Dict[str, Dict[str, float]]] = {}

    def __init__(self, twse: Optional[MarketDataAdapter] = None, tpex: Optional[MarketDataAdapter] = None,
                 taiex: Optional[MarketDataAdapter] = None):
        self.twse = twse or TWSEAdapter()
        self.tpex = tpex or TPExAdapter()
        self.taiex = taiex or TaiexAdapter()

    def board(self, symbol: str) -> Optional[str]:
        return self._board_cache.get(symbol)

    def get_daily(self, symbol: str, months: int = 6) -> Optional[pd.DataFrame]:
        if is_index(symbol):
            return self.taiex.get_daily("TAIEX", months)
        known = self._board_cache.get(symbol)
        order = [known] if known else ["twse", "tpex"]
        for b in order:
            src = self.twse if b == "twse" else self.tpex
            df = src.get_daily(symbol, months)
            if df is not None and len(df):
                self._board_cache[symbol] = b
                return df
        logger.warning(f"[taiwan] {symbol} 在上市、上櫃都查不到")
        return None

    def get_institutional(self, trade_date: date) -> Dict[str, Dict[str, float]]:
        if trade_date in self._insti_cache:
            return self._insti_cache[trade_date]
        merged = {**self.tpex.get_institutional(trade_date), **self.twse.get_institutional(trade_date)}
        if merged:  # 空結果（假日或尚未公布）不快取，之後可重試
            self._insti_cache[trade_date] = merged
            if len(self._insti_cache) > 10:
                self._insti_cache.pop(min(self._insti_cache))
        return merged
