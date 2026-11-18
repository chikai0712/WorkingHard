"""
HiStock「台股大盤」頁面爬蟲：https://histock.tw/台股大盤

抓取：
  quote      加權指數即時報價（成交、漲跌、漲幅、成交金額億）
  breadth    買賣力道：上市 / 上櫃 的漲停、上漲、平盤、下跌、跌停、紅K、黑K、上漲比例、下跌比例
  inst_flow  法人累積進出：各區間（當日、三日、一週…今年）外資 / 投信 / 自營 / 總計（億元）

HiStock 沒有公開 API，改版時解析可能失效；每次抓取都會把原始 HTML 存到
backend/data/histock_market_last.html，方便除錯。
"""

import os
import re
import time
from datetime import datetime
from typing import Any, Dict, List, Optional

import requests
from bs4 import BeautifulSoup
from loguru import logger

URL = "https://histock.tw/%E5%8F%B0%E8%82%A1%E5%A4%A7%E7%9B%A4"
DEBUG_HTML = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "histock_market_last.html")
CACHE_SECONDS = 60
_cache: Dict[str, Any] = {}

NUM = r"[+\-]?[\d,]+(?:\.\d+)?"


def _f(s: Optional[str]) -> Optional[float]:
    if s is None:
        return None
    s = s.replace(",", "").replace("+", "").replace("%", "").strip()
    neg = s.startswith("▼") or s.startswith("-")
    s = s.lstrip("▲▼△▽-").strip()
    try:
        v = float(s)
        return -v if neg else v
    except ValueError:
        return None


def _cells(tr) -> List[str]:
    return [c.get_text(" ", strip=True) for c in tr.find_all(["td", "th"])]


def _priceinfo(soup: BeautifulSoup) -> Optional[Dict[str, Any]]:
    """HiStock 實際版面：<ul class="priceinfo"><li class="deal|change|rise|volume"><b>標籤</b><span>值</span>"""
    ul = soup.find("ul", class_="priceinfo")
    if ul is None:
        return None

    def val(cls):
        li = ul.find("li", class_=cls)
        if li is None:
            return None
        sp = li.find_all("span")
        return sp[-1].get_text(strip=True) if sp else None

    price = _f(val("deal"))
    if price is None:
        return None
    return {"name": "加權指數", "price": price, "change": _f(val("change")),
            "change_pct": _f(val("rise")), "amount_100m": _f(val("volume"))}


def parse_quote(soup: BeautifulSoup) -> Dict[str, Any]:
    q = _priceinfo(soup)
    if q:
        return q
    text = soup.get_text(" ", strip=True)
    start = text.find("加權指數")
    seg = text[start:start + 400] if start >= 0 else text[:2000]

    def after(label, pat=NUM):
        m = re.search(label + r"\s*[:：]?\s*(" + pat + ")", seg)
        return m.group(1) if m else None

    price = _f(after("成交"))
    change = after("漲跌", r"[▲▼△▽+\-]?\s*[\d,]+(?:\.\d+)?")
    pct = after("漲幅", r"[+\-]?[\d.]+%?")
    amount = _f(after(r"金額\s*\(億\)"))
    # 標籤與數值分在兩列時：依序取「加權指數」後的數字
    if price is None:
        nums = re.findall(r"[▲▼]?\s*[+\-]?[\d,]+\.\d+%?|[\d,]{3,}", seg)
        vals = [n for n in nums]
        if len(vals) >= 3:
            price, change, pct = _f(vals[0]), vals[1], vals[2]
            amount = _f(vals[3]) if len(vals) > 3 else None
    chg = _f(change.replace(" ", "")) if change else None
    pct_v = _f(pct) if pct else None
    if chg is not None and pct_v is not None and (chg < 0) != (pct_v < 0) and pct_v != 0:
        pct_v = abs(pct_v) * (1 if chg >= 0 else -1)
    return {"name": "加權指數", "price": price, "change": chg, "change_pct": pct_v, "amount_100m": amount}


def _find_table(soup, *keywords) -> Optional[Any]:
    for t in soup.find_all("table"):
        txt = t.get_text(" ", strip=True)
        if all(k in txt for k in keywords):
            return t
    return None


BREADTH_KEYS = ["limit_up", "up", "flat", "down", "limit_down", "red_k", "black_k"]


def parse_breadth(soup: BeautifulSoup) -> Dict[str, Dict[str, Any]]:
    t = _find_table(soup, "漲停", "跌停", "上市")
    out = {}
    if t is None:
        return out
    for tr in t.find_all("tr"):
        c = _cells(tr)
        if not c or c[0] not in ("上市", "上櫃"):
            continue
        rest = c[1:]
        pcts = [_f(x) for x in rest if "%" in x]
        ints = [int(_f(x)) for x in rest if "%" not in x and _f(x) is not None]
        row = dict(zip(BREADTH_KEYS, ints))
        if pcts:
            row["up_ratio_pct"] = pcts[0]
        if len(pcts) > 1:
            row["down_ratio_pct"] = pcts[1]
        out["twse" if c[0] == "上市" else "tpex"] = row
    return out


def parse_inst_flow(soup: BeautifulSoup) -> List[Dict[str, Any]]:
    t = _find_table(soup, "區間", "外資", "投信")
    if t is None:
        return []
    rows = []
    for tr in t.find_all("tr"):
        c = _cells(tr)
        if len(c) < 5 or c[0] in ("區間",):
            continue
        vals = [_f(x) for x in c[1:5]]
        if all(v is None for v in vals):
            continue
        rows.append({"period": c[0], "foreign": vals[0], "trust": vals[1], "dealer": vals[2], "total": vals[3]})
    return rows


def parse_market_page(html: str) -> Dict[str, Any]:
    soup = BeautifulSoup(html, "lxml")
    return {"quote": parse_quote(soup), "breadth": parse_breadth(soup), "inst_flow": parse_inst_flow(soup)}


def fetch_market_snapshot(force: bool = False) -> Dict[str, Any]:
    if not force and _cache.get("at") and time.monotonic() - _cache["at"] < CACHE_SECONDS:
        return _cache["data"]
    try:
        r = requests.get(URL, timeout=20, headers={
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36",
            "Accept-Language": "zh-TW,zh;q=0.9"})
        r.raise_for_status()
        r.encoding = "utf-8"
        html = r.text
    except Exception as e:
        logger.warning(f"[HiStock] 台股大盤抓取失敗: {e}")
        return {"ok": False, "error": str(e), "source": URL}
    try:
        os.makedirs(os.path.dirname(DEBUG_HTML), exist_ok=True)
        with open(DEBUG_HTML, "w", encoding="utf-8") as f:
            f.write(html)
    except Exception:
        pass
    data = parse_market_page(html)
    data.update({"ok": data["quote"].get("price") is not None, "source": URL,
                 "fetched_at": datetime.now().isoformat(timespec="seconds")})
    if not data["ok"]:
        logger.warning(f"[HiStock] 解析不到指數報價，原始頁面已存到 {DEBUG_HTML}")
    _cache.update({"at": time.monotonic(), "data": data})
    return data
