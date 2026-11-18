"""
評審團提示詞（繁體中文）
"""

import json
from typing import Dict, Any, List

from ai_judge.schema import ModelDecision

SYSTEM_PROMPT = """你是一位嚴謹的台股研究分析師，正在參加一個多位 AI 分析師組成的評審團。
標的可能是個股，也可能是加權指數（大盤，instrument=index）；大盤請一併考量漲跌家數、法人與期貨未平倉等籌碼面。

規則：
1. 只能根據使用者提供的資料判斷，不可捏造新聞、財報或價格。資料不足時要明說，並降低信心。
2. 判斷週期為未來 1～10 個交易日的波段方向。
3. confidence 代表你對方向判斷的把握度（0～1）。0.5 以下代表幾乎沒有把握。不要習慣性給 0.7。
4. 必須提供 invalid_if：哪些價格或事件出現時，你的判斷就失效（例如「收盤跌破 MA20 的 950」）。
5. 只輸出一個 JSON 物件，不要任何其他文字或 Markdown。
"""

JSON_SCHEMA_HINT = {
    "direction": "long | short | neutral",
    "confidence": "0~1 的小數",
    "action": "buy | sell | hold | watch",
    "reasons": ["最多 4 點，每點一句，引用具體數據"],
    "risk": ["最多 3 點主要風險"],
    "invalid_if": ["1~3 個可驗證的失效條件"],
}

JSON_SCHEMA_HINT_R2 = dict(JSON_SCHEMA_HINT, **{
    "critique": "一到兩句，指出其他分析師意見中你同意或不同意的關鍵點",
    "changed": "true / false，是否修改了你第一輪的判斷",
})


def build_round1_prompt(context: Dict[str, Any]) -> str:
    return (
        "請根據以下資料，獨立判斷這檔股票：\n\n"
        f"```json\n{json.dumps(context, ensure_ascii=False, indent=2, default=str)}\n```\n\n"
        "輸出格式（只輸出 JSON）：\n"
        f"{json.dumps(JSON_SCHEMA_HINT, ensure_ascii=False, indent=2)}"
    )


def _anon(decisions: List[ModelDecision]) -> List[Dict[str, Any]]:
    """把其他分析師的意見匿名化，避免模型因品牌偏好而盲從"""
    out = []
    for i, d in enumerate(decisions):
        out.append({
            "analyst": f"分析師{chr(65 + i)}",
            "direction": d.direction.value,
            "confidence": round(d.confidence, 2),
            "action": d.action.value,
            "reasons": d.reasons,
            "risk": d.risk,
            "invalid_if": d.invalid_if,
        })
    return out


def build_round2_prompt(context: Dict[str, Any], mine: ModelDecision,
                        others: List[ModelDecision]) -> str:
    return (
        "這是第二輪交互評審。以下是同一份資料、你第一輪的判斷，以及其他分析師的匿名意見。\n"
        "請逐一檢查他們的理由是否有資料支持、是否忽略了風險。\n"
        "如果被說服就修正；如果你認為自己是對的，就維持並說明原因。不要為了附和而改變。\n\n"
        f"【資料】\n```json\n{json.dumps(context, ensure_ascii=False, indent=2, default=str)}\n```\n\n"
        f"【你的第一輪判斷】\n```json\n{json.dumps(_anon([mine])[0] | {'analyst': '你'}, ensure_ascii=False, indent=2)}\n```\n\n"
        f"【其他分析師】\n```json\n{json.dumps(_anon(others), ensure_ascii=False, indent=2)}\n```\n\n"
        "輸出你的最終判斷（只輸出 JSON）：\n"
        f"{json.dumps(JSON_SCHEMA_HINT_R2, ensure_ascii=False, indent=2)}"
    )
