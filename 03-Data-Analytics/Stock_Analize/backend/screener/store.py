"""
技術分析結果存取：analysis worker 寫入，AI 評審團與網頁讀取
"""

from datetime import date, datetime
from typing import Any, Dict, List, Optional

from sqlalchemy.orm import Session

from database.models_ai import AnalysisSnapshot


def save_snapshot(db: Session, symbol: str, snap: Dict[str, Any]) -> bool:
    d = date.fromisoformat(snap["as_of"])
    row = db.query(AnalysisSnapshot).filter(AnalysisSnapshot.symbol == symbol, AnalysisSnapshot.date == d).first()
    if row is None:
        row = AnalysisSnapshot(symbol=symbol, date=d)
        db.add(row)
    row.price, row.health_score, row.score = snap.get("price"), snap.get("health_score"), snap.get("score")
    row.rule_suggestion, row.tags, row.data = snap.get("rule_suggestion"), snap.get("tags"), snap
    row.computed_at = datetime.utcnow()
    db.commit()
    return True


def latest_snapshot(db: Session, symbol: str, on_or_after: Optional[date] = None) -> Optional[Dict[str, Any]]:
    q = db.query(AnalysisSnapshot).filter(AnalysisSnapshot.symbol == symbol)
    if on_or_after:
        q = q.filter(AnalysisSnapshot.date >= on_or_after)
    row = q.order_by(AnalysisSnapshot.date.desc()).first()
    return row.data if row else None


def latest_all(db: Session, tag: Optional[str] = None) -> List[Dict[str, Any]]:
    """每檔最新一筆"""
    from sqlalchemy import func
    sub = (db.query(AnalysisSnapshot.symbol, func.max(AnalysisSnapshot.date).label("d"))
           .group_by(AnalysisSnapshot.symbol).subquery())
    rows = (db.query(AnalysisSnapshot)
            .join(sub, (AnalysisSnapshot.symbol == sub.c.symbol) & (AnalysisSnapshot.date == sub.c.d)).all())
    out = [{"symbol": r.symbol, **(r.data or {})} for r in rows]
    if tag:
        out = [o for o in out if tag in (o.get("tags") or [])]
    return sorted(out, key=lambda o: (o.get("health_score") or 0, o.get("score") or 0), reverse=True)
