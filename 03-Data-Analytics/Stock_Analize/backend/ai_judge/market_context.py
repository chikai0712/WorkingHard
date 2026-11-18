"""
大盤（加權指數）資料包：給 AI 評審團判斷台股整體方向（也可作為台指期方向參考）

來源：
  - 加權指數日 K（TWSE 官方，成交量欄位為成交金額億元）
  - HiStock 台股大盤頁：即時報價、上市櫃漲跌家數、法人累積進出
  - 本機資料庫既有的期貨資料（若有）：三大法人期貨淨額、台指期未平倉、融資融券
"""

from typing import Any, Dict, List, Optional

import pandas as pd
from loguru import logger
from sqlalchemy.orm import Session

import os

from ai_judge.chips_store import ensure_fresh, load_chips, summarize_chips
from crawler.histock_market import fetch_market_snapshot

HISTORY_DAYS = int(os.getenv("AI_MARKET_HISTORY_DAYS", "22"))   # 約一個月交易日
# 每日明細只帶這些欄位給 AI（完整欄位都在資料庫）
HISTORY_KEYS = ["date", "index_close", "index_change_pct", "turnover_100m",
                "inst_foreign", "inst_trust", "inst_dealer", "inst_total",
                "fut_oi_foreign", "fut_oi_trust", "top10_special",
                "opt_oi_foreign", "opt_pc_oi", "margin_balance", "margin_change", "short_balance"]
from screener.rules import compute_indicators, evaluate

INDEX_SYMBOL = "TAIEX"


def _recent(db: Session, model, fields: List[str], n: int = 5, **filters) -> List[Dict[str, Any]]:
    try:
        q = db.query(model)
        for k, v in filters.items():
            q = q.filter(getattr(model, k) == v)
        rows = q.order_by(model.date.desc()).limit(n).all()
        return [{"date": str(r.date), **{f: getattr(r, f) for f in fields if getattr(r, f) is not None}} for r in rows]
    except Exception as e:
        logger.debug(f"[market] 讀取 {model.__name__} 失敗: {e}")
        return []


def futures_context(db: Session) -> Dict[str, Any]:
    try:
        from database.models_futures import FuturesOpenInterest, InstitutionalTradingData, MarginTradingData
    except Exception:
        return {}
    out = {
        "institutional_100m": _recent(db, InstitutionalTradingData,
                                      ["foreign_net", "trust_net", "dealer_net", "total_net"], market_type="weighted"),
        "futures_open_interest": _recent(db, FuturesOpenInterest,
                                         ["foreign_oi", "foreign_oi_change", "trust_oi", "dealer_oi",
                                          "retail_oi", "retail_oi_change", "top10_oi"]),
        "margin": _recent(db, MarginTradingData,
                          ["margin_balance", "margin_change", "short_selling_balance", "short_selling_change"],
                          market_type="weighted"),
    }
    return {k: v for k, v in out.items() if v}


def chips_context(db: Session, refresh: bool = True, days: int = HISTORY_DAYS) -> Dict[str, Any]:
    if refresh:
        ensure_fresh(db)
    rows = load_chips(db, days)
    if not rows:
        return {}
    return {"summary": summarize_chips(rows),
            "daily": [{k: r[k] for k in HISTORY_KEYS if k in r} for r in rows]}


def build_market_context(db: Session, bars: pd.DataFrame, snapshot: Optional[Dict[str, Any]] = None,
                         refresh_chips: bool = True) -> Dict[str, Any]:
    if bars is None or len(bars) < 21:
        raise ValueError("加權指數日 K 不足，無法判斷大盤")
    snap = snapshot if snapshot is not None else fetch_market_snapshot()
    scr = evaluate(bars)
    ind = compute_indicators(bars).tail(20)
    recent = [{"date": str(i), "close": round(r.close, 2), "amount_100m": round(r.volume, 1),
               "rsi": round(r.rsi14, 1)} for i, r in ind.iterrows()]
    live = {}
    if snap.get("ok"):
        live = {"quote": snap.get("quote"), "breadth": snap.get("breadth"),
                "institutional_cumulative_100m": snap.get("inst_flow"), "fetched_at": snap.get("fetched_at")}
    ctx = {
        "symbol": INDEX_SYMBOL,
        "name": "台股加權指數（大盤）",
        "instrument": "index",
        "market": "TW",
        "as_of": str(bars.index[-1]),
        "price": scr["price"],
        "screener": scr,
        "recent_20d": recent,
        "live": live or None,
        "chips_month": chips_context(db, refresh=refresh_chips) or None,
        "market_news_3d": _market_news(db),
        "derivatives_and_credit": None,
        "notes": ("這是指數不是個股：volume / amount_100m 為上市成交金額（億元）；"
                  "breadth 為漲跌家數；institutional_cumulative_100m 為法人累積買賣超（億元）；"
                  "chips_month 為近一個月每日籌碼（inst_* 現貨買賣超億元、fut_oi_* 台指期未平倉淨口數、"
                  "opt_* 選擇權、opt_pc_oi 未平倉 P/C 比%、margin_* 融資億元、short_balance 融券張），"
                  "summary 為預先算好的 5/20 日累計與變化。判斷結果可作為台指期方向參考。"),
    }
    if not ctx["chips_month"]:   # 沒有 HiStock 籌碼時，退回資料庫既有的期貨爬蟲資料
        ctx["derivatives_and_credit"] = futures_context(db) or None
    return ctx


def _market_news(db: Session, limit: int = 12):
    try:
        from newsfeed.store import recent_news
        return [{"date": n["published_at"], "source": n["source"], "title": n["title"]}
                for n in recent_news(db, market="TW", days=3, limit=limit) if n["category"] != "announcement"]
    except Exception as e:
        logger.debug(f"[market] 讀新聞失敗：{e}")
        return []
