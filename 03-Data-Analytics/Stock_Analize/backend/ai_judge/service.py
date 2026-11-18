"""
評審團服務：組資料 → 交互判斷 → 存檔 → （可選）Telegram 推播
"""

import os
from typing import List, Optional

from loguru import logger
from sqlalchemy.orm import Session

from ai_judge.context import build_context
from ai_judge.panel import JudgePanel
from ai_judge.providers import LLMProvider
from ai_judge.schema import ConsensusResult
from data_adapters.base import MarketDataAdapter
from database.models_ai import AIJudgment

DIR_ZH = {"long": "偏多", "short": "偏空", "neutral": "中性"}
ACT_ZH = {"buy": "可考慮布局", "sell": "可考慮減碼", "hold": "續抱", "watch": "觀察"}
STATUS_ZH = {"consensus": "全體一致", "majority": "多數同意", "split": "意見分歧",
             "single": "僅單一模型", "none": "無回應"}


async def run_judgment(db: Session, symbol: str, providers: List[LLMProvider],
                       adapter: Optional[MarketDataAdapter], cross_review: bool = True,
                       fetch: bool = True, trigger: str = "manual") -> ConsensusResult:
    from ai_judge.context import normalize_symbol
    symbol = normalize_symbol(symbol)
    context = build_context(db, symbol, adapter=adapter, fetch=fetch)
    panel = JudgePanel(providers, cross_review=cross_review)
    result = await panel.judge(symbol, context)

    db.add(AIJudgment(
        symbol=symbol, direction=result.direction.value, action=result.action.value,
        confidence=result.confidence, agreement=result.agreement, status=result.status,
        gated=result.gated, gate_reason=result.gate_reason,
        providers=",".join(d.provider for d in result.final), trigger=trigger,
        result=result.model_dump(mode="json"),
    ))
    db.commit()
    return result


def format_telegram(r: ConsensusResult) -> str:
    lines = [
        f"🤖 <b>AI 評審團｜{r.symbol}</b>（{r.context_summary.get('as_of')}，收 {r.context_summary.get('price')}）",
        f"結論：<b>{DIR_ZH[r.direction.value]}・{ACT_ZH[r.action.value]}</b>　信心 {r.confidence:.2f}　{STATUS_ZH.get(r.status, r.status)}",
    ]
    if r.gated:
        lines.append(f"⚠️ 降級為觀察：{r.gate_reason}")
    for d in r.final:
        mark = "↺" if d.changed else "・"
        lines.append(f"{mark}{d.provider}：{DIR_ZH[d.direction.value]} {d.confidence:.2f}")
    if r.reasons:
        lines.append("理由：" + "；".join(r.reasons[:3]))
    if r.invalid_if:
        lines.append("失效條件：" + "；".join(r.invalid_if[:2]))
    if r.dissent:
        lines.append("少數意見：" + r.dissent[0])
    lines.append(f"<i>{r.disclaimer}</i>")
    return "\n".join(lines)


def send_telegram(text: str) -> bool:
    token, chat = os.getenv("TELEGRAM_BOT_TOKEN", ""), os.getenv("TELEGRAM_CHAT_ID", "")
    if not (token and chat):
        logger.info("[AI] Telegram 未設定，略過推播")
        return False
    try:
        from capital_api.notifier import TelegramNotifier
        return TelegramNotifier(token, chat).send_message(text)
    except Exception as e:
        logger.warning(f"[AI] Telegram 推播失敗: {e}")
        return False


def push_telegram(r: ConsensusResult) -> bool:
    return send_telegram(format_telegram(r))
