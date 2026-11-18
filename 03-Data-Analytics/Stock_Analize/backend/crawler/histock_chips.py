"""
HiStock 籌碼子頁爬蟲（每頁都有近 30 個交易日）

  三大法人     https://histock.tw/stock/three.aspx
      ① 上市三大法人買賣超（億）  ② 台股期貨三大法人未平倉（口）  ③ 十大交易人（口）
  選擇權       https://histock.tw/stock/optionthree.aspx
  融資融券     https://histock.tw/stock/three.aspx?m=mg

解析方式：找出每張表「第一欄是日期（MM/DD）」的列，依表頭關鍵字判斷是哪張表、依欄位位置對應。
HiStock 改版時可能失效，原始頁面會存到 backend/data/histock_<page>_last.html。
"""

import os
import re
import time
from datetime import date
from typing import Any, Dict, List, Optional

import requests
from bs4 import BeautifulSoup
from loguru import logger

BASE = "https://histock.tw"
PAGES = {
    "three": "/stock/three.aspx",
    "option": "/stock/optionthree.aspx",
    "margin": "/stock/three.aspx?m=mg",
}
DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
DATE_RE = re.compile(r"^(?:(\d{4})/)?(\d{1,2})/(\d{1,2})$")


def _f(s: str) -> Optional[float]:
    s = (s or "").replace(",", "").replace("%", "").replace("+", "").strip()
    neg = s.startswith(("▼", "-"))
    s = s.lstrip("▲▼-").strip()
    try:
        v = float(s)
        return -v if neg else v
    except ValueError:
        return None


def _to_date(s: str, today: Optional[date] = None) -> Optional[date]:
    m = DATE_RE.match(s.strip())
    if not m:
        return None
    today = today or date.today()
    y = int(m.group(1)) if m.group(1) else today.year
    mo, d = int(m.group(2)), int(m.group(3))
    if not m.group(1) and mo > today.month:   # 跨年：12 月的資料在 1 月看
        y -= 1
    try:
        return date(y, mo, d)
    except ValueError:
        return None


def _date_rows(table, today=None) -> List[List[Any]]:
    """回傳 [[date, v1, v2, ...], ...]，略過全為 0 的佔位列"""
    out = []
    for tr in table.find_all("tr"):
        cells = [c.get_text(" ", strip=True) for c in tr.find_all(["td", "th"])]
        if not cells:
            continue
        d = _to_date(cells[0], today)
        if d is None:
            continue
        vals = [_f(c) for c in cells[1:]]
        if all(v in (None, 0) for v in vals):
            continue
        out.append([d] + vals)
    return out


def _head(table) -> str:
    rows = table.find_all("tr")[:3]
    return " ".join(c.get_text(" ", strip=True) for r in rows for c in r.find_all(["th", "td"]))


def _assign(rows, keys, min_len) -> Dict[date, Dict[str, float]]:
    out = {}
    for r in rows:
        if len(r) - 1 < min_len:
            continue
        out[r[0]] = {k: v for k, v in zip(keys, r[1:]) if k and v is not None}
    return out


def parse_three(html: str, today=None) -> Dict[date, Dict[str, float]]:
    soup = BeautifulSoup(html, "lxml")
    merged: Dict[date, Dict[str, float]] = {}

    def merge(part):
        for d, v in part.items():
            merged.setdefault(d, {}).update(v)

    for t in soup.find_all("table"):
        head = _head(t)
        rows = _date_rows(t, today)
        if not rows:
            continue
        if "自營避險" in head or "自營自買" in head:
            merge(_assign(rows, ["inst_foreign", "inst_trust", "inst_dealer", "inst_dealer_self",
                                 "inst_dealer_hedge", "inst_total"], 6))
        elif "前五大" in head or "前十大" in head:
            merge(_assign(rows, ["top5", "top10", "top5_special", "top10_special"], 4))
        elif "外資" in head and "投信" in head:
            merge(_assign(rows, ["fut_oi_foreign", "fut_oi_trust", "fut_oi_dealer", "fut_oi_total"], 4))
    return merged


def parse_option(html: str, today=None) -> Dict[date, Dict[str, float]]:
    soup = BeautifulSoup(html, "lxml")
    keys = ["index_close", "index_change", "index_change_pct",
            "opt_vol_foreign", "opt_vol_trust", "opt_vol_dealer", "opt_pc_volume",
            "opt_oi_foreign", "opt_oi_foreign_chg", "opt_oi_trust", "opt_oi_trust_chg",
            "opt_oi_dealer", "opt_oi_dealer_chg", "opt_pc_oi"]
    best: Dict[date, Dict[str, float]] = {}
    for t in soup.find_all("table"):
        part = _assign(_date_rows(t, today), keys, 14)
        if len(part) > len(best):
            best = part
    return best


def parse_margin(html: str, today=None) -> Dict[date, Dict[str, float]]:
    soup = BeautifulSoup(html, "lxml")
    keys = ["margin_balance", "margin_change", "short_balance", "short_change",
            "index_close", "index_change_pct", "turnover_100m"]
    best: Dict[date, Dict[str, float]] = {}
    for t in soup.find_all("table"):
        if "融資" not in _head(t) and "融券" not in _head(t):
            continue
        part = _assign(_date_rows(t, today), keys, 7)
        if len(part) > len(best):
            best = part
    return best


PARSERS = {"three": parse_three, "option": parse_option, "margin": parse_margin}


def fetch_page(name: str) -> Optional[str]:
    try:
        r = requests.get(BASE + PAGES[name], timeout=20, headers={
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36",
            "Accept-Language": "zh-TW,zh;q=0.9"})
        r.raise_for_status()
        r.encoding = "utf-8"
    except Exception as e:
        logger.warning(f"[HiStock] {name} 抓取失敗: {e}")
        return None
    try:
        os.makedirs(DATA_DIR, exist_ok=True)
        with open(os.path.join(DATA_DIR, f"histock_{name}_last.html"), "w", encoding="utf-8") as f:
            f.write(r.text)
    except Exception:
        pass
    return r.text


def fetch_all_chips(pause: float = 2.0) -> Dict[str, Any]:
    """抓三個子頁並合併成 {date: {欄位: 值}}；同時回報每頁解析到幾天"""
    merged: Dict[date, Dict[str, float]] = {}
    report = {}
    for i, name in enumerate(PAGES):
        if i:
            time.sleep(pause)
        html = fetch_page(name)
        part = PARSERS[name](html) if html else {}
        report[name] = len(part)
        if html and not part:
            logger.warning(f"[HiStock] {name} 解析不到資料，原始頁面在 data/histock_{name}_last.html")
        for d, v in part.items():
            cur = merged.setdefault(d, {})
            for k, val in v.items():
                cur.setdefault(k, val)   # 指數欄位以先抓到的為準
    return {"rows": merged, "report": report}
