"""
新聞存檔、代號標記、查詢
"""

import json
import os
import re
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

from loguru import logger
from sqlalchemy.orm import Session

from database.models import Stock
from database.models_ai import NewsItem, WatchlistItem
from newsfeed.fetchers import FETCHERS

CONFIG = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "config", "news_sources.json")
CODE_RE = re.compile(r"(?<![\d.])(\d{4,6}[A-Z]?)(?![\d.])")
TICKER_RE = re.compile(r"(?<![A-Za-z])\$?([A-Z]{1,5})(?![A-Za-z])")


def load_sources() -> List[Dict[str, Any]]:
    with open(CONFIG, encoding="utf-8") as f:
        return [s for s in json.load(f)["sources"]]


class Tagger:
    """把新聞標題 / 摘要裡出現的代號或公司名稱，對應到資料庫裡的股票"""

    def __init__(self, db: Session):
        rows = [(s.symbol, s.name, s.market) for s in db.query(Stock)]
        rows += [(w.symbol, w.name, w.market) for w in db.query(WatchlistItem).filter(WatchlistItem.is_active == True)]  # noqa: E712
        self.tw_codes = {sym for sym, _, m in rows if m == "TW"}
        self.us_tickers = {sym.upper() for sym, _, m in rows if m == "US"}
        self.tw_names = {name: sym for sym, name, m in rows if m == "TW" and name and name != sym and len(name) >= 2}

    def tag(self, item: Dict[str, Any], market: str) -> List[str]:
        text = f"{item.get('title', '')} {item.get('summary', '')}"
        found = set(item.get("symbols") or [])
        if market == "TW":
            found |= {c for c in CODE_RE.findall(text) if c in self.tw_codes}
            found |= {sym for name, sym in self.tw_names.items() if name in text}
        else:
            found |= {t for t in TICKER_RE.findall(text) if t in self.us_tickers}
        return sorted(found)


def save_items(db: Session, items: List[Dict[str, Any]], source: str, market: str, tagger: Tagger) -> int:
    if not items:
        return 0
    urls = [i["url"][:1000] for i in items]
    existing = {u for (u,) in db.query(NewsItem.url).filter(NewsItem.url.in_(urls))}
    n = 0
    for it in items:
        url = it["url"][:1000]
        if url in existing:
            continue
        existing.add(url)
        db.add(NewsItem(source=source, market=market, category=it.get("category", "news"),
                        title=it["title"][:500], summary=it.get("summary"), url=url,
                        symbols=tagger.tag(it, market), published_at=it.get("published_at")))
        n += 1
    db.commit()
    return n


def fetch_source(db: Session, src: Dict[str, Any], symbols: Optional[List[str]] = None,
                 max_symbols: int = 30) -> Dict[str, Any]:
    fetch = FETCHERS[src["type"]]
    tagger = Tagger(db)
    if src.get("per_symbol"):
        targets = (symbols or [])[:max_symbols]
        total, new, errors = 0, 0, {}
        for sym in targets:
            try:
                items = fetch(src["url"].replace("{symbol}", sym))
                for it in items:
                    it["symbols"] = sorted(set(it.get("symbols") or []) | {sym})
                total += len(items)
                new += save_items(db, items, src["id"], src["market"], tagger)
            except Exception as e:
                db.rollback()
                errors[sym] = str(e)[:120]
        if targets and len(errors) == len(targets):
            raise RuntimeError(f"{src['name']}：{len(targets)} 檔全部失敗，例：{next(iter(errors.values()))}")
        return {"symbols": len(targets), "fetched": total, "new": new, "errors": len(errors)}
    items = fetch(src["url"])
    new = save_items(db, items, src["id"], src["market"], tagger)
    return {"fetched": len(items), "new": new}


def cleanup(db: Session, days: int) -> int:
    cut = datetime.now() - timedelta(days=days)
    n = db.query(NewsItem).filter(NewsItem.fetched_at < cut).delete()
    db.commit()
    return n


def recent_news(db: Session, symbol: Optional[str] = None, market: Optional[str] = None,
                days: int = 7, limit: int = 8, source: Optional[str] = None) -> List[Dict[str, Any]]:
    q = db.query(NewsItem).filter(NewsItem.fetched_at >= datetime.now() - timedelta(days=days))
    if market:
        q = q.filter(NewsItem.market == market)
    if source:
        q = q.filter(NewsItem.source == source)
    rows = q.order_by(NewsItem.published_at.desc().nullslast(), NewsItem.id.desc()).limit(2000 if symbol else limit).all()
    if symbol:
        rows = [r for r in rows if symbol in (r.symbols or [])][:limit]
    return [{"id": r.id, "source": r.source, "market": r.market, "category": r.category, "title": r.title,
             "summary": (r.summary or "")[:200], "url": r.url, "symbols": r.symbols or [],
             "published_at": r.published_at.isoformat(timespec="minutes") if r.published_at else None}
            for r in rows]
