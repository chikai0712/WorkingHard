"""
評審團：兩輪交互判斷 + 共識整合 + 信心閘門
"""

import asyncio
import os
from collections import Counter, defaultdict
from typing import Any, Dict, List, Optional, Tuple

from loguru import logger

from ai_judge.prompts import SYSTEM_PROMPT, build_round1_prompt, build_round2_prompt
from ai_judge.providers import LLMProvider
from ai_judge.schema import (Action, ConsensusResult, Direction, ModelDecision,
                             ProviderError)

MIN_CONFIDENCE = float(os.getenv("AI_MIN_CONFIDENCE", "0.6"))

# 方向與動作的合理組合；不一致時以方向為準修正動作
_ALLOWED = {
    Direction.LONG: {Action.BUY, Action.HOLD, Action.WATCH},
    Direction.SHORT: {Action.SELL, Action.WATCH},
    Direction.NEUTRAL: {Action.HOLD, Action.WATCH},
}


def _dedup(items: List[str], limit: int) -> List[str]:
    seen, out = set(), []
    for x in items:
        k = x.strip()
        if k and k not in seen:
            seen.add(k)
            out.append(k)
        if len(out) >= limit:
            break
    return out


class JudgePanel:
    def __init__(self, providers: List[LLMProvider], cross_review: bool = True,
                 min_confidence: float = MIN_CONFIDENCE):
        self.providers = providers
        self.cross_review = cross_review
        self.min_confidence = min_confidence

    # ------------------------------------------------------------ 單次呼叫
    async def _ask(self, p: LLMProvider, user: str, rnd: int) -> ModelDecision:
        data, ms = await p.complete_json(SYSTEM_PROMPT, user)
        d = ModelDecision(provider=p.name, model=p.model, round=rnd, latency_ms=ms,
                          **{k: v for k, v in data.items() if k in ModelDecision.model_fields
                             and k not in ("provider", "model", "round", "latency_ms")})
        if d.action not in _ALLOWED[d.direction]:
            d.action = Action.WATCH
        return d

    async def _run_round(self, jobs: List[Tuple[LLMProvider, str]], rnd: int
                         ) -> Tuple[List[ModelDecision], List[ProviderError]]:
        results = await asyncio.gather(*(self._ask(p, u, rnd) for p, u in jobs), return_exceptions=True)
        ok, errs = [], []
        for (p, _), r in zip(jobs, results):
            if isinstance(r, Exception):
                logger.warning(f"[AI] {p.name} round{rnd} 失敗: {r!r}")
                errs.append(ProviderError(provider=p.name, round=rnd, error=f"{type(r).__name__}: {r}"[:300]))
            else:
                ok.append(r)
        return ok, errs

    # ------------------------------------------------------------ 主流程
    async def judge(self, symbol: str, context: Dict[str, Any]) -> ConsensusResult:
        r1, errors = await self._run_round(
            [(p, build_round1_prompt(context)) for p in self.providers], 1)

        final = list(r1)
        if self.cross_review and len(r1) >= 2:
            by_name = {p.name: p for p in self.providers}
            jobs = []
            for mine in r1:
                others = [d for d in r1 if d is not mine]
                jobs.append((by_name[mine.provider], build_round2_prompt(context, mine, others)))
            r2, errs2 = await self._run_round(jobs, 2)
            errors += errs2
            r2_by = {d.provider: d for d in r2}
            # 第二輪失敗的成員沿用第一輪意見
            final = [r2_by.get(d.provider, d) for d in r1]

        result = self.aggregate(symbol, final)
        result.round1 = r1
        result.errors = errors
        result.context_summary = {k: context.get(k) for k in ("symbol", "name", "as_of", "price", "screener")}
        live = context.get("live") or {}
        if live.get("quote"):
            result.context_summary["live_quote"] = live["quote"]
        return result

    # ------------------------------------------------------------ 整合
    def aggregate(self, symbol: str, decisions: List[ModelDecision]) -> ConsensusResult:
        if not decisions:
            return ConsensusResult(symbol=symbol, direction=Direction.NEUTRAL, confidence=0.0,
                                   action=Action.WATCH, status="none", agreement=0.0, gated=True,
                                   gate_reason="沒有任何模型成功回應")

        votes: Dict[str, float] = defaultdict(float)
        for d in decisions:
            votes[d.direction.value] += d.confidence
        winner = Direction(max(votes, key=votes.get))
        winners = [d for d in decisions if d.direction == winner]
        losers = [d for d in decisions if d.direction != winner]
        n = len(decisions)
        agreement = len(winners) / n

        if n == 1:
            status = "single"
        elif agreement == 1.0:
            status = "consensus"
        elif agreement > 0.5:
            status = "majority"
        else:
            status = "split"

        avg_conf = sum(d.confidence for d in winners) / len(winners)
        confidence = round(avg_conf * agreement, 3)
        action = Counter(d.action for d in winners).most_common(1)[0][0]

        gated, gate_reason = False, None
        if status == "split":
            gated, gate_reason = True, "模型意見分歧"
        elif status == "single":
            gated, gate_reason = True, "只有一個模型回應，無法交叉驗證"
        elif confidence < self.min_confidence:
            gated, gate_reason = True, f"整合信心 {confidence:.2f} 低於門檻 {self.min_confidence:.2f}"
        if gated and action in (Action.BUY, Action.SELL):
            action = Action.WATCH

        return ConsensusResult(
            symbol=symbol, direction=winner, confidence=confidence, action=action,
            status=status, agreement=round(agreement, 3), gated=gated, gate_reason=gate_reason,
            reasons=_dedup([r for d in winners for r in d.reasons], 6),
            risk=_dedup([r for d in decisions for r in d.risk], 6),
            invalid_if=_dedup([r for d in winners for r in d.invalid_if], 4),
            dissent=_dedup([f"[{d.provider}] {d.direction.value}：{r}" for d in losers for r in d.reasons[:2]], 6),
            votes={k: round(v, 3) for k, v in votes.items()},
            final=decisions,
        )
