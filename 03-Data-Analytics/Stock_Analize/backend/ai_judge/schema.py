"""
AI 判斷的結構化輸出定義（對應 CONTEXT.md 的 AI 輸出規格）
"""

from enum import Enum
from typing import List, Optional, Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field, field_validator


class Direction(str, Enum):
    LONG = "long"        # 偏多
    SHORT = "short"      # 偏空
    NEUTRAL = "neutral"  # 中性


class Action(str, Enum):
    BUY = "buy"      # 可考慮布局
    SELL = "sell"    # 可考慮減碼 / 出場
    HOLD = "hold"    # 續抱
    WATCH = "watch"  # 僅觀察，不動作


class ModelDecision(BaseModel):
    """單一模型在單一回合的判斷"""
    provider: str
    model: str
    round: int = 1
    direction: Direction
    confidence: float = Field(ge=0.0, le=1.0)
    action: Action
    reasons: List[str] = Field(default_factory=list)
    risk: List[str] = Field(default_factory=list)
    invalid_if: List[str] = Field(default_factory=list)
    critique: Optional[str] = None   # Round 2：對其他分析師意見的評論
    changed: bool = False            # Round 2：是否修正了自己 Round 1 的判斷
    latency_ms: Optional[int] = None

    @field_validator("confidence", mode="before")
    @classmethod
    def _normalize_conf(cls, v):
        # 容忍模型回 0~100 的百分比
        v = float(v)
        if v > 1.0:
            v = v / 100.0
        return max(0.0, min(1.0, v))

    @field_validator("reasons", "risk", "invalid_if", mode="before")
    @classmethod
    def _to_list(cls, v):
        if v is None:
            return []
        if isinstance(v, str):
            return [v]
        return [str(x) for x in v]


class ProviderError(BaseModel):
    provider: str
    round: int
    error: str


class ConsensusResult(BaseModel):
    """評審團整合結果"""
    symbol: str
    direction: Direction
    confidence: float
    action: Action
    status: str               # consensus | majority | split | single | none
    agreement: float          # 與最終方向一致的模型比例 0~1
    gated: bool = False       # 是否被風控閘門降級為 watch
    gate_reason: Optional[str] = None
    reasons: List[str] = Field(default_factory=list)
    risk: List[str] = Field(default_factory=list)
    invalid_if: List[str] = Field(default_factory=list)
    dissent: List[str] = Field(default_factory=list)   # 少數意見
    votes: Dict[str, float] = Field(default_factory=dict)
    round1: List[ModelDecision] = Field(default_factory=list)
    final: List[ModelDecision] = Field(default_factory=list)
    errors: List[ProviderError] = Field(default_factory=list)
    context_summary: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    disclaimer: str = "AI 研究判斷，非投資建議；不會自動下單。"
