"""
大盤籌碼存取：寫入資料庫（每天一筆）、讀出近 N 日 + 摘要統計給 AI
"""

from datetime import date, datetime, timedelta
from typing import Any, Dict, List, Optional

from loguru import logger
from sqlalchemy.orm import Session

from database.models_ai import MarketChipDaily

FIELDS = [c.name for c in MarketChipDaily.__table__.columns
          if c.name not in ("id", "date", "source", "created_at", "updated_at")]


def upsert_chips(db: Session, rows: Dict[date, Dict[str, float]], source: str = "histock") -> int:
    n = 0
    existing = {r.date: r for r in db.query(MarketChipDaily).filter(MarketChipDaily.date.in_(list(rows)))} if rows else {}
    for d, vals in rows.items():
        vals = {k: v for k, v in vals.items() if k in FIELDS and v is not None}
        if not vals:
            continue
        row = existing.get(d)
        if row is None:
            db.add(MarketChipDaily(date=d, source=source, **vals))
            n += 1
        else:
            changed = False
            for k, v in vals.items():
                if getattr(row, k) != v:
                    setattr(row, k, v)
                    changed = True
            n += int(changed)
    db.commit()
    return n


def update_chips(db: Session) -> Dict[str, Any]:
    from crawler.histock_chips import fetch_all_chips
    res = fetch_all_chips()
    n = upsert_chips(db, res["rows"])
    total = db.query(MarketChipDaily).count()
    logger.info(f"[chips] 更新 {n} 筆，各頁解析天數 {res['report']}，資料庫共 {total} 天")
    return {"updated": n, "pages": res["report"], "total_days": total}


def ensure_fresh(db: Session, max_age_hours: float = 12) -> Optional[Dict[str, Any]]:
    """資料庫最新一筆太舊（或還沒有資料）時才去抓"""
    last = db.query(MarketChipDaily).order_by(MarketChipDaily.updated_at.desc()).first()
    if last and last.updated_at and datetime.utcnow() - last.updated_at < timedelta(hours=max_age_hours):
        return None
    try:
        return update_chips(db)
    except Exception as e:
        logger.warning(f"[chips] 更新失敗: {e}")
        return None


def load_chips(db: Session, days: int = 22) -> List[Dict[str, Any]]:
    rows = db.query(MarketChipDaily).order_by(MarketChipDaily.date.desc()).limit(days).all()
    out = []
    for r in reversed(rows):
        d = {"date": str(r.date)}
        d.update({k: getattr(r, k) for k in FIELDS if getattr(r, k) is not None})
        out.append(d)
    return out


def _sum(rows, key, n):
    vals = [r[key] for r in rows[-n:] if r.get(key) is not None]
    return round(sum(vals), 2) if vals else None


def _delta(rows, key, n):
    vals = [r[key] for r in rows if r.get(key) is not None]
    if len(vals) < 2:
        return None
    base = vals[-n - 1] if len(vals) > n else vals[0]
    return round(vals[-1] - base, 2)


def summarize_chips(rows: List[Dict[str, Any]]) -> Dict[str, Any]:
    """把一個月的籌碼壓成幾個關鍵數字，減少 AI 要自己算的負擔"""
    if not rows:
        return {}
    latest = rows[-1]
    pcs = [r["opt_pc_oi"] for r in rows if r.get("opt_pc_oi") is not None]
    streak, sign = 0, None
    for r in reversed(rows):
        v = r.get("inst_foreign")
        if v is None or v == 0:
            break
        s = v > 0
        if sign is None:
            sign = s
        if s != sign:
            break
        streak += 1
    return {
        "days": len(rows), "from": rows[0]["date"], "to": latest["date"],
        "foreign_spot_sum_5d_100m": _sum(rows, "inst_foreign", 5),
        "foreign_spot_sum_20d_100m": _sum(rows, "inst_foreign", 20),
        "trust_spot_sum_20d_100m": _sum(rows, "inst_trust", 20),
        "foreign_spot_streak": (f"連{'買' if sign else '賣'} {streak} 天" if streak else None),
        "foreign_futures_oi_latest": latest.get("fut_oi_foreign"),
        "foreign_futures_oi_change_5d": _delta(rows, "fut_oi_foreign", 5),
        "foreign_futures_oi_change_20d": _delta(rows, "fut_oi_foreign", 20),
        "top10_special_latest": latest.get("top10_special"),
        "option_pc_oi_latest": latest.get("opt_pc_oi"),
        "option_pc_oi_avg": round(sum(pcs) / len(pcs), 1) if pcs else None,
        "foreign_option_oi_change_5d": _delta(rows, "opt_oi_foreign", 5),
        "margin_balance_latest_100m": latest.get("margin_balance"),
        "margin_change_20d_100m": _delta(rows, "margin_balance", 20),
        "short_change_20d_lots": _delta(rows, "short_balance", 20),
    }
