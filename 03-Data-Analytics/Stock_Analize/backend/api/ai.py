"""
AI 評審團 API
"""

from typing import List, Optional

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from ai_judge.providers import LLMProvider, build_providers_from_env
from ai_judge.schema import ConsensusResult
from ai_judge.service import push_telegram, run_judgment
from data_adapters.base import MarketDataAdapter
from data_adapters.taiwan import TaiwanAdapter
from database.models_ai import AIJudgment
from database.session import SessionLocal, get_db
from ai_judge.watchlist_runner import LAST_RUN, run_watchlist

router = APIRouter()


def get_providers() -> List[LLMProvider]:
    return build_providers_from_env()[0]


def get_adapter() -> Optional[MarketDataAdapter]:
    return TaiwanAdapter()


@router.get("/providers")
async def list_providers():
    """目前可用的評審團成員與不可用原因"""
    ok, skipped = build_providers_from_env()
    return {"active": [p.describe() for p in ok], "unavailable": skipped}


@router.post("/judge/{symbol}", response_model=ConsensusResult)
async def judge(symbol: str,
                cross_review: bool = Query(True, description="是否進行第二輪交互評審"),
                fetch: bool = Query(True, description="本地資料不足時是否向 TWSE 補抓"),
                notify: bool = Query(False, description="完成後推播 Telegram"),
                db: Session = Depends(get_db),
                providers: List[LLMProvider] = Depends(get_providers),
                adapter: Optional[MarketDataAdapter] = Depends(get_adapter)):
    if not providers:
        raise HTTPException(503, "沒有可用的 AI 模型：請在這台電腦安裝並登入 claude / codex / gemini CLI，再執行 scripts/check_ai_cli.py 檢查")
    try:
        result = await run_judgment(db, symbol, providers, adapter, cross_review=cross_review, fetch=fetch)
    except ValueError as e:
        raise HTTPException(404, str(e))
    if notify:
        push_telegram(result)
    return result


@router.get("/judgments")
async def list_judgments(symbol: Optional[str] = None, limit: int = Query(20, le=200),
                         db: Session = Depends(get_db)):
    q = db.query(AIJudgment)
    if symbol:
        q = q.filter(AIJudgment.symbol == symbol)
    rows = q.order_by(AIJudgment.created_at.desc()).limit(limit).all()
    return [{"id": r.id, "symbol": r.symbol, "direction": r.direction, "action": r.action,
             "confidence": r.confidence, "agreement": r.agreement, "status": r.status,
             "gated": r.gated, "gate_reason": r.gate_reason, "providers": r.providers,
             "created_at": r.created_at} for r in rows]


@router.get("/judgments/{judgment_id}")
async def get_judgment(judgment_id: int, db: Session = Depends(get_db)):
    r = db.get(AIJudgment, judgment_id)
    if not r:
        raise HTTPException(404, "找不到這筆判斷")
    return r.result


@router.post("/run-watchlist", status_code=202)
async def trigger_watchlist(background: BackgroundTasks,
                            kinds: Optional[str] = Query(None, description="逗號分隔，預設 holding,focus"),
                            notify: bool = Query(True),
                            providers: List[LLMProvider] = Depends(get_providers),
                            adapter: Optional[MarketDataAdapter] = Depends(get_adapter)):
    """手動觸發觀察名單批次判斷（背景執行，用 GET /run-watchlist/last 查進度）"""
    if not providers:
        raise HTTPException(503, "沒有可用的 AI 模型")
    if LAST_RUN.get("status") == "running":
        raise HTTPException(409, "上一批還在執行中")
    kind_list = [k.strip() for k in kinds.split(",")] if kinds else None

    async def _job():
        db = SessionLocal()
        try:
            await run_watchlist(db, providers, adapter, kinds=kind_list, notify=notify)
        finally:
            db.close()

    LAST_RUN.clear()
    LAST_RUN.update({"status": "running"})
    background.add_task(_job)
    return {"accepted": True}


@router.get("/run-watchlist/last")
async def last_watchlist_run():
    return LAST_RUN or {"status": "never"}
