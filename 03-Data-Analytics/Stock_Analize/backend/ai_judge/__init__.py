"""
AI 交互判斷模組（多模型評審團）

流程：
  Round 1  各模型（Claude / OpenAI(Codex) / Gemini）獨立判斷
  Round 2  每個模型看到其他模型的匿名意見後，提出質疑並決定是否修正
  Aggregate 依方向與信心整合，分歧或信心不足時強制降為「觀察」

本模組只產出研究判斷，不下單。
"""

from ai_judge.schema import Direction, Action, ModelDecision, ConsensusResult
from ai_judge.panel import JudgePanel

__all__ = ["Direction", "Action", "ModelDecision", "ConsensusResult", "JudgePanel"]
