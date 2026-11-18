"""規則初篩：先用程式擋掉明顯不符的職缺，剩下的才交給 AI 評分。"""
from __future__ import annotations

import re
from typing import Optional

from .schema import normalize_company


def _has_any(text: str, words: list[str]) -> bool:
    t = (text or "").lower()
    return any(w.lower() in t for w in words or [])


def rule_filter(job: dict, f: dict) -> Optional[str]:
    """回傳排除原因；None 表示通過。"""
    title = job.get("title", "")
    if f.get("title_exclude") and _has_any(title, f["title_exclude"]):
        return "職稱含排除字"
    if f.get("title_include") and not _has_any(title, f["title_include"]):
        return "職稱非主管或目標職務"
    loc = f"{job.get('location', '')} {title}"
    if f.get("location_include") and not job.get("is_remote") and not _has_any(loc, f["location_include"]):
        return f"地點不符：{job.get('location', '')}"
    comp = normalize_company(job.get("company", ""))
    for b in f.get("company_blacklist") or []:
        if normalize_company(b) and normalize_company(b) in comp:
            return "黑名單公司"
    floor = f.get("min_monthly_salary_twd")
    hi = job.get("salary_max") or job.get("salary_min")
    if floor and hi and hi < int(floor):
        return f"薪資低於門檻（最高 {hi}）"
    desc = job.get("description", "")
    for rule in f.get("hard_requirements_exclude") or []:
        if re.search(rule["pattern"], desc, flags=re.I):
            return rule.get("reason", "不符必要條件")
    return None
