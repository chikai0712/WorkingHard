"""
台灣證券交易所（上市）官方資料
  日K：  /rwd/zh/afterTrading/STOCK_DAY（每次一個月）
  法人：  /rwd/zh/fund/T86（每日全市場）
TWSE 有頻率限制，連續請求之間會自動間隔。
"""

import time
from datetime import date
from typing import Dict, Optional

import pandas as pd
import requests
from loguru import logger

from data_adapters.base import MarketDataAdapter, OHLCV

BASE = "https://www.twse.com.tw/rwd/zh"
MIN_INTERVAL = 3.0  # 秒


def _num(s) -> Optional[float]:
    try:
        s = str(s).replace(",", "").replace("X", "").strip()
        if s in ("", "--", "---"):
            return None
        return float(s)
    except ValueError:
        return None


def _roc_to_date(s: str) -> date:
    y, m, d = s.strip().split("/")
    return date(int(y) + 1911, int(m), int(d))


class TWSEAdapter(MarketDataAdapter):
    name = "twse"

    def __init__(self):
        self.session = requests.Session()
        self.session.headers["User-Agent"] = "Mozilla/5.0 StockAnalize/1.0"
        self._last = 0.0

    def _get(self, path: str, params: dict) -> Optional[dict]:
        wait = MIN_INTERVAL - (time.monotonic() - self._last)
        if wait > 0:
            time.sleep(wait)
        self._last = time.monotonic()
        try:
            r = self.session.get(f"{BASE}/{path}", params={**params, "response": "json"}, timeout=20)
            r.raise_for_status()
            data = r.json()
            return data if data.get("stat") == "OK" else None
        except Exception as e:
            logger.warning(f"[TWSE] {path} {params} 失敗: {e}")
            return None

    def get_daily(self, symbol: str, months: int = 6) -> Optional[pd.DataFrame]:
        today = date.today()
        rows = []
        for back in range(months - 1, -1, -1):
            y, m = today.year, today.month - back
            while m <= 0:
                y, m = y - 1, m + 12
            data = self._get("afterTrading/STOCK_DAY", {"date": f"{y}{m:02d}01", "stockNo": symbol})
            if not data:
                continue
            fields = data.get("fields", [])
            idx = {f: i for i, f in enumerate(fields)}
            for r in data.get("data", []):
                try:
                    rows.append({
                        "date": _roc_to_date(r[idx.get("日期", 0)]),
                        "open": _num(r[idx.get("開盤價", 3)]),
                        "high": _num(r[idx.get("最高價", 4)]),
                        "low": _num(r[idx.get("最低價", 5)]),
                        "close": _num(r[idx.get("收盤價", 6)]),
                        "volume": _num(r[idx.get("成交股數", 1)]),
                    })
                except Exception:
                    continue
        if not rows:
            return None
        df = pd.DataFrame(rows).dropna(subset=["close"]).drop_duplicates("date").set_index("date").sort_index()
        return df[OHLCV]

    def get_institutional(self, trade_date: date) -> Dict[str, Dict[str, float]]:
        data = self._get("fund/T86", {"date": trade_date.strftime("%Y%m%d"), "selectType": "ALLBUT0999"})
        return parse_t86(data) if data else {}


def parse_t86(data: dict) -> Dict[str, Dict[str, float]]:
    """解析 T86 三大法人買賣超（欄位名稱以前綴比對，容忍 TWSE 改版）"""
    fields = [str(f).strip() for f in data.get("fields", [])]

    def col(*prefixes: str) -> Optional[int]:
        for p in prefixes:
            for i, f in enumerate(fields):
                if f.startswith(p):
                    return i
        return None

    i_foreign = col("外陸資買賣超股數", "外資買賣超股數")
    i_trust = col("投信買賣超股數")
    i_dealer = col("自營商買賣超股數")
    i_total = col("三大法人買賣超股數")
    out: Dict[str, Dict[str, float]] = {}
    for r in data.get("data", []):
        g = lambda i: (_num(r[i]) or 0.0) if i is not None and i < len(r) else 0.0  # noqa: E731
        out[str(r[0]).strip()] = {"foreign": g(i_foreign), "trust": g(i_trust),
                                  "dealer": g(i_dealer), "total": g(i_total)}
    return out
