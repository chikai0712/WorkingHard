"""
觀察名單批次判斷（排程或手動觸發）

每檔：增量更新日 K → 評審團判斷 → 與上一次判斷比較
推播：一則總覽 + 只對「重點」個股推送詳細內容
  重點 = 未被降級的 buy/sell、方向與上次不同、觸及停損/停利
"""

import os
from datetime import datetime
from typing import Any, Dict, List, Optional

from loguru import logger
from sqlalchemy.orm import Session

from ai_judge.context import refresh_bars
from ai_judge.providers import LLMProvider
from ai_judge.service import ACT_ZH, DIR_ZH, format_telegram, run_judgment, send_telegram
from data_adapters.base import MarketDataAdapter
from database.models_ai import AIJudgment, WatchlistItem

LAST_RUN: Dict[str, Any] = {}   # 最近一次執行摘要（給 API 查詢）


def _kinds() -> List[str]:
    return [k.strip() for k in os.getenv("AI_SCHEDULE_KINDS", "holding,focus").split(",") if k.strip()]


def _highlight(item: WatchlistItem, prev: Optional[AIJudgment], r) -> List[str]:
    why = []
    if not r.gated and r.action.value in ("buy", "sell"):
        why.append(f"{ACT_ZH[r.action.value]}")
    if prev and prev.direction != r.direction.value:
        why.append(f"方向改變 {DIR_ZH.get(prev.direction, prev.direction)}→{DIR_ZH[r.direction.value]}")
    price = r.context_summary.get("price")
    if price is not None:
        if item.stop_loss and price <= item.stop_loss:
            why.append(f"觸及停損 {item.stop_loss}")
        if item.take_profit and price >= item.take_profit:
            why.append(f"觸及停利 {item.take_profit}")
    return why


async def run_watchlist(db: Session, providers: List[LLMProvider], adapter: Optional[MarketDataAdapter],
                        kinds: Optional[List[str]] = None, max_items: Optional[int] = None,
                        notify: bool = True, cross_review: bool = True) -> Dict[str, Any]:
    kinds = kinds or _kinds()
    max_items = max_items or int(os.getenv("AI_SCHEDULE_MAX", "20"))
    started = datetime.now()
    LAST_RUN.clear()
    LAST_RUN.update({"status": "running", "started_at": started.isoformat(), "kinds": kinds})

    items = (db.query(WatchlistItem)
             .filter(WatchlistItem.is_active == True, WatchlistItem.kind.in_(kinds))  # noqa: E712
             .order_by(WatchlistItem.kind, WatchlistItem.symbol).limit(max_items).all())
    if os.getenv("AI_SCHEDULE_MARKET", "true").lower() == "true" and not any(i.symbol == "TAIEX" for i in items):
        items = [WatchlistItem(symbol="TAIEX", name="加權指數", kind="market")] + list(items)
    rows, highlights, failed = [], [], []

    if not providers:
        LAST_RUN.update({"status": "skipped", "reason": "沒有可用的 AI 模型"})
        return dict(LAST_RUN)

    for it in items:
        try:
            if adapter is not None:
                refresh_bars(db, it.symbol, adapter)
            prev = (db.query(AIJudgment).filter(AIJudgment.symbol == it.symbol)
                    .order_by(AIJudgment.created_at.desc()).first())
            r = await run_judgment(db, it.symbol, providers, adapter, cross_review=cross_review,
                                   fetch=True, trigger="schedule")
            why = _highlight(it, prev, r)
            row = {"symbol": it.symbol, "name": it.name, "kind": it.kind,
                   "direction": r.direction.value, "action": r.action.value,
                   "confidence": r.confidence, "status": r.status, "gated": r.gated,
                   "price": r.context_summary.get("price"), "highlight": why}
            rows.append(row)
            if why:
                highlights.append((r, why))
        except Exception as e:
            logger.exception(f"[watchlist] {it.symbol} 失敗")
            failed.append({"symbol": it.symbol, "error": str(e)[:200]})

    summary = {"status": "done", "started_at": started.isoformat(),
               "finished_at": datetime.now().isoformat(), "kinds": kinds,
               "count": len(rows), "results": rows, "failed": failed,
               "highlights": [r.symbol for r, _ in highlights]}
    LAST_RUN.clear()
    LAST_RUN.update(summary)

    if notify and (rows or failed):
        send_telegram(format_digest(summary))
        for r, why in highlights:
            send_telegram("🔔 " + "、".join(why) + "\n" + format_telegram(r))
    return summary


def format_digest(s: Dict[str, Any]) -> str:
    lines = [f"📋 <b>觀察名單 AI 判斷</b>（{s['started_at'][:16].replace('T', ' ')}，{s['count']} 檔）"]
    for r in s["results"]:
        star = "⭐" if r["highlight"] else "・"
        gate = "（降級）" if r["gated"] else ""
        name = f" {r['name']}" if r.get("name") else ""
        lines.append(f"{star}{r['symbol']}{name} {r['price']}｜{DIR_ZH[r['direction']]}・{ACT_ZH[r['action']]}"
                     f" {r['confidence']:.2f}{gate}")
    for f in s["failed"]:
        lines.append(f"✖ {f['symbol']} 失敗：{f['error'][:60]}")
    lines.append("<i>AI 研究判斷，非投資建議。</i>")
    return "\n".join(lines)
