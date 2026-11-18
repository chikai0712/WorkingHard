"""
台股加權指數（大盤）日 K —— 台灣證交所官方資料
  OHLC：   /rwd/zh/TAIEX/MI_5MINS_HIST   （每月：日期、開盤、最高、最低、收盤）
  成交金額：/rwd/zh/afterTrading/FMTQIK   （每月：日期、成交股數、成交金額、筆數、指數、漲跌）
volume 欄位放「成交金額（億元）」，讓量比等指標可以沿用。
"""

import time
from datetime import date
from typing import Dict, List, Optional

import pandas as pd
import requests
from loguru import logger

from data_adapters.base import MarketDataAdapter, OHLCV
from data_adapters.twse import _num, _roc_to_date

BASE = "https://www.twse.com.tw/rwd/zh"
MIN_INTERVAL = 3.0
INDEX_SYMBOLS = {"TAIEX", "^TWII", "TWII", "加權指數", "大盤", "0000"}


def is_index(symbol: str) -> bool:
    return symbol.strip().upper() in INDEX_SYMBOLS or symbol.strip() in INDEX_SYMBOLS


def _rows(data: dict):
    if not data:
        return [], []
    if data.get("tables"):
        t = data["tables"][0]
        return t.get("data", []), [str(f).strip() for f in t.get("fields", [])]
    return data.get("data", []), [str(f).strip() for f in data.get("fields", [])]


def parse_index_ohlc(data: dict) -> List[dict]:
    rows, fields = _rows(data)
    idx = {f: i for i, f in enumerate(fields)}
    g = lambda name, d: idx.get(name, d)  # noqa: E731
    out = []
    for r in rows:
        try:
            out.append({"date": _roc_to_date(r[g("日期", 0)]),
                        "open": _num(r[g("開盤指數", 1)]), "high": _num(r[g("最高指數", 2)]),
                        "low": _num(r[g("最低指數", 3)]), "close": _num(r[g("收盤指數", 4)])})
        except Exception:
            continue
    return out


def parse_turnover(data: dict) -> Dict[date, float]:
    """回傳 {日期: 成交金額（億元）}"""
    rows, fields = _rows(data)
    i_amt = next((i for i, f in enumerate(fields) if "成交金額" in f), 2)
    out = {}
    for r in rows:
        try:
            amt = _num(r[i_amt])
            if amt is not None:
                out[_roc_to_date(r[0])] = round(amt / 1e8, 2)
        except Exception:
            continue
    return out


class TaiexAdapter(MarketDataAdapter):
    name = "taiex"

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
            d = r.json()
            return d if str(d.get("stat", "")).upper() == "OK" else None
        except Exception as e:
            logger.warning(f"[TAIEX] {path} {params} 失敗: {e}")
            return None

    def get_daily(self, symbol: str = "TAIEX", months: int = 6) -> Optional[pd.DataFrame]:
        today = date.today()
        rows, turnover = [], {}
        for back in range(months - 1, -1, -1):
            y, m = today.year, today.month - back
            while m <= 0:
                y, m = y - 1, m + 12
            ym = f"{y}{m:02d}01"
            rows += parse_index_ohlc(self._get("TAIEX/MI_5MINS_HIST", {"date": ym}))
            turnover.update(parse_turnover(self._get("afterTrading/FMTQIK", {"date": ym})))
        if not rows:
            return None
        df = pd.DataFrame(rows).dropna(subset=["close"]).drop_duplicates("date").set_index("date").sort_index()
        df["volume"] = [turnover.get(d, 0.0) for d in df.index]
        return df[OHLCV]
