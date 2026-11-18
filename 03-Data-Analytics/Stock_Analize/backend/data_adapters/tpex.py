"""
證券櫃檯買賣中心（上櫃）資料
  日K： 新版 /www/zh-tw/afterTrading/tradingStock，失敗時退回舊版 st43_result.php
  法人：新版 /www/zh-tw/insti/dailyTrade，失敗時退回舊版 3itrade_hedge_result.php
成交量單位為「張」（千股），統一換算成股。
"""

import time
from datetime import date
from typing import Dict, List, Optional

import pandas as pd
import requests
from loguru import logger

from data_adapters.base import MarketDataAdapter, OHLCV
from data_adapters.twse import _num, _roc_to_date

BASE = "https://www.tpex.org.tw"
MIN_INTERVAL = 2.0


def _rows_and_fields(data: dict):
    """新版回 tables[0]{fields,data}；舊版回 aaData"""
    if not data:
        return [], []
    tables = data.get("tables") or []
    if tables and tables[0].get("data"):
        return tables[0].get("data", []), [str(f).replace(" ", "") for f in tables[0].get("fields", [])]
    return data.get("aaData") or data.get("data") or [], [str(f).replace(" ", "") for f in data.get("fields", [])]


def parse_tpex_daily(data: dict) -> List[dict]:
    rows, fields = _rows_and_fields(data)
    idx = {f: i for i, f in enumerate(fields)}

    def pos(names, default):
        for n in names:
            if n in idx:
                return idx[n]
        return default

    i_date = pos(["日期"], 0)
    i_vol = pos(["成交張數", "成交仟股"], 1)
    i_open, i_high, i_low, i_close = pos(["開盤"], 3), pos(["最高"], 4), pos(["最低"], 5), pos(["收盤"], 6)
    out = []
    for r in rows:
        try:
            vol = _num(r[i_vol])
            out.append({"date": _roc_to_date(str(r[i_date]).replace("＊", "").strip()),
                        "open": _num(r[i_open]), "high": _num(r[i_high]), "low": _num(r[i_low]),
                        "close": _num(r[i_close]), "volume": vol * 1000 if vol is not None else None})
        except Exception:
            continue
    return out


def parse_tpex_insti(data: dict) -> Dict[str, Dict[str, float]]:
    rows, fields = _rows_and_fields(data)

    def find(pred, default):
        for i, f in enumerate(fields):
            if pred(f):
                return i
        return default

    net = lambda f: "買賣超" in f  # noqa: E731
    i_foreign = find(lambda f: net(f) and "外資及陸資" in f and "不含" in f, 4)
    i_trust = find(lambda f: net(f) and f.startswith("投信"), 13)
    i_dealer = find(lambda f: net(f) and f.startswith("自營商") and "自行" not in f and "避險" not in f, 22)
    i_total = find(lambda f: net(f) and "三大法人" in f, 23)
    out = {}
    for r in rows:
        if not r:
            continue
        g = lambda i: (_num(r[i]) or 0.0) if i < len(r) else 0.0  # noqa: E731
        out[str(r[0]).strip()] = {"foreign": g(i_foreign), "trust": g(i_trust),
                                  "dealer": g(i_dealer), "total": g(i_total)}
    return out


class TPExAdapter(MarketDataAdapter):
    name = "tpex"

    def __init__(self):
        self.session = requests.Session()
        self.session.headers["User-Agent"] = "Mozilla/5.0 StockAnalize/1.0"
        self._last = 0.0

    def _get(self, url: str, params: dict) -> Optional[dict]:
        wait = MIN_INTERVAL - (time.monotonic() - self._last)
        if wait > 0:
            time.sleep(wait)
        self._last = time.monotonic()
        try:
            r = self.session.get(url, params=params, timeout=20)
            r.raise_for_status()
            return r.json()
        except Exception as e:
            logger.warning(f"[TPEx] {url} {params} 失敗: {e}")
            return None

    def _month(self, symbol: str, y: int, m: int) -> List[dict]:
        data = self._get(f"{BASE}/www/zh-tw/afterTrading/tradingStock",
                         {"code": symbol, "date": f"{y}/{m:02d}/01", "response": "json"})
        rows = parse_tpex_daily(data) if data else []
        if not rows:
            data = self._get(f"{BASE}/web/stock/aftertrading/daily_trading_info/st43_result.php",
                             {"l": "zh-tw", "d": f"{y - 1911}/{m:02d}", "stkno": symbol})
            rows = parse_tpex_daily(data) if data else []
        return rows

    def has_symbol(self, symbol: str) -> bool:
        t = date.today()
        if self._month(symbol, t.year, t.month):
            return True
        y, m = (t.year, t.month - 1) if t.month > 1 else (t.year - 1, 12)
        return bool(self._month(symbol, y, m))

    def get_daily(self, symbol: str, months: int = 6) -> Optional[pd.DataFrame]:
        today = date.today()
        rows = []
        for back in range(months - 1, -1, -1):
            y, m = today.year, today.month - back
            while m <= 0:
                y, m = y - 1, m + 12
            rows += self._month(symbol, y, m)
        if not rows:
            return None
        df = pd.DataFrame(rows).dropna(subset=["close"]).drop_duplicates("date").set_index("date").sort_index()
        return df[OHLCV]

    def get_institutional(self, trade_date: date) -> Dict[str, Dict[str, float]]:
        data = self._get(f"{BASE}/www/zh-tw/insti/dailyTrade",
                         {"type": "Daily", "sect": "AL", "date": trade_date.strftime("%Y/%m/%d"), "response": "json"})
        out = parse_tpex_insti(data) if data else {}
        if not out:
            roc = f"{trade_date.year - 1911}/{trade_date:%m/%d}"
            data = self._get(f"{BASE}/web/stock/3insti/daily_trade/3itrade_hedge_result.php",
                             {"l": "zh-tw", "o": "json", "se": "EW", "t": "D", "d": roc})
            out = parse_tpex_insti(data) if data else {}
        return out
