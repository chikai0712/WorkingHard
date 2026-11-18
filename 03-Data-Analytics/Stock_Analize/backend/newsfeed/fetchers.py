"""
各類新聞來源的抓取與解析（只用標準函式庫解析 RSS / Atom，不需額外套件）

每個 fetcher 回傳 list[dict]：title, url, summary, published_at(datetime, 台北時間), symbols(list), category
"""

import hashlib
import html
import re
import xml.etree.ElementTree as ET
from datetime import datetime, timezone, timedelta
from email.utils import parsedate_to_datetime
from typing import Any, Dict, List, Optional

import requests

TPE = timezone(timedelta(hours=8))
UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Chrome/120 Safari/537.36",
      "Accept-Language": "zh-TW,zh;q=0.9,en;q=0.8"}
TAG_RE = re.compile(r"<[^>]+>")


def clean(s: Optional[str], limit: int = 600) -> str:
    s = html.unescape(TAG_RE.sub(" ", s or ""))
    return re.sub(r"\s+", " ", s).strip()[:limit]


def to_local(dt: Optional[datetime]) -> Optional[datetime]:
    if dt is None:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=TPE)
    return dt.astimezone(TPE).replace(tzinfo=None)


def parse_date(s: Optional[str]) -> Optional[datetime]:
    if not s:
        return None
    s = s.strip()
    try:
        return to_local(parsedate_to_datetime(s))
    except Exception:
        pass
    for fmt in ("%Y-%m-%dT%H:%M:%S%z", "%Y-%m-%dT%H:%M:%SZ", "%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%S.%f%z"):
        try:
            d = datetime.strptime(s.replace("Z", "+0000") if fmt.endswith("%z") else s, fmt)
            if fmt.endswith("Z"):
                d = d.replace(tzinfo=timezone.utc)
            return to_local(d)
        except Exception:
            continue
    return None


def get(url: str, timeout: int = 20) -> requests.Response:
    r = requests.get(url, headers=UA, timeout=timeout)
    r.raise_for_status()
    return r


# ---------------------------------------------------------------- RSS / Atom
def parse_rss(text: str) -> List[Dict[str, Any]]:
    root = ET.fromstring(text.encode("utf-8") if isinstance(text, str) else text)
    out = []

    def local(tag):
        return tag.rsplit("}", 1)[-1]

    for el in root.iter():
        name = local(el.tag)
        if name not in ("item", "entry"):
            continue
        f = {}
        for c in el:
            n = local(c.tag)
            if n == "link" and c.get("href"):
                f.setdefault("link", c.get("href"))
            else:
                f.setdefault(n, (c.text or "").strip())
        url = f.get("link") or f.get("guid") or f.get("id")
        title = clean(f.get("title"), 500)
        if not url or not title:
            continue
        out.append({
            "title": title,
            "url": url.strip(),
            "summary": clean(f.get("description") or f.get("summary") or f.get("content")),
            "published_at": parse_date(f.get("pubDate") or f.get("published") or f.get("updated") or f.get("date")),
            "symbols": [],
            "category": "news",
        })
    return out


def fetch_rss(url: str) -> List[Dict[str, Any]]:
    r = get(url)
    r.encoding = r.encoding or "utf-8"
    return parse_rss(r.text)


# ---------------------------------------------------------------- 鉅亨網 JSON
def parse_cnyes(data: dict) -> List[Dict[str, Any]]:
    items = (data.get("items") or {}).get("data") or []
    out = []
    for it in items:
        nid = it.get("newsId")
        if not nid or not it.get("title"):
            continue
        syms = [m.get("code") for m in (it.get("market") or []) if m.get("code")]
        ts = it.get("publishAt")
        out.append({
            "title": clean(it.get("title"), 500),
            "url": f"https://news.cnyes.com/news/id/{nid}",
            "summary": clean(it.get("summary")),
            "published_at": datetime.fromtimestamp(ts, TPE).replace(tzinfo=None) if ts else None,
            "symbols": syms,
            "category": "news",
        })
    return out


def fetch_cnyes(url: str) -> List[Dict[str, Any]]:
    return parse_cnyes(get(url).json())


# ---------------------------------------------------------------- 公開資訊觀測站重大訊息
def _roc_date(s: str) -> Optional[str]:
    s = str(s or "").strip()
    if len(s) < 7:
        return None
    return f"{int(s[:-4]) + 1911}-{s[-4:-2]}-{s[-2:]}"


def parse_mops(rows: list) -> List[Dict[str, Any]]:
    out = []
    for r in rows or []:
        r = {str(k).strip(): v for k, v in r.items()}       # 「主旨 」欄位名稱有尾端空白
        code = str(r.get("公司代號") or r.get("SecuritiesCompanyCode") or "").strip()
        subject = clean(r.get("主旨") or r.get("Subject"), 500)
        if not code or not subject:
            continue
        d = _roc_date(r.get("發言日期") or r.get("Date"))
        t = str(r.get("發言時間") or r.get("Time") or "0").strip().zfill(6)
        pub = None
        if d:
            try:
                pub = datetime.strptime(f"{d} {t[:2]}:{t[2:4]}:{t[4:6]}", "%Y-%m-%d %H:%M:%S")
            except ValueError:
                pub = None
        key = hashlib.md5(f"{code}{d}{t}{subject}".encode()).hexdigest()[:12]
        out.append({
            "title": f"[重訊] {code} {clean(r.get('公司名稱') or r.get('CompanyName'), 40)}：{subject}",
            "url": f"https://mops.twse.com.tw/mops/#/web/t05sr01_1?co_id={code}&k={key}",
            "summary": clean(r.get("說明") or r.get("Description"), 800),
            "published_at": pub,
            "symbols": [code],
            "category": "announcement",
        })
    return out


def fetch_mops(url: str) -> List[Dict[str, Any]]:
    return parse_mops(get(url).json())


FETCHERS = {"rss": fetch_rss, "cnyes": fetch_cnyes, "mops": fetch_mops}
