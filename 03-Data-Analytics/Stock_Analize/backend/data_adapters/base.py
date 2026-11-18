"""
行情資料來源統一介面（參考 us-stock-radar 的 data_adapters/base.py 設計）

新增資料源只要實作這個介面，下游（指標、篩選、AI）完全不用改。
回傳的 DataFrame 一律為：index=date（datetime.date），欄位 open/high/low/close/volume。
"""

from abc import ABC, abstractmethod
from datetime import date
from typing import Dict, Optional

import pandas as pd

OHLCV = ["open", "high", "low", "close", "volume"]


class MarketDataAdapter(ABC):
    name: str = "base"

    @abstractmethod
    def get_daily(self, symbol: str, months: int = 6) -> Optional[pd.DataFrame]:
        """取得最近 N 個月的日 K"""

    def get_institutional(self, trade_date: date) -> Dict[str, Dict[str, float]]:
        """三大法人買賣超（股），{symbol: {foreign, trust, dealer, total}}；不支援則回傳空 dict"""
        return {}
