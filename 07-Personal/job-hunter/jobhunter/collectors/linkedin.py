"""LinkedIn：用 python-jobspy 抓「免登入」的公開職缺，不使用你的 LinkedIn 帳號，避免主帳號被限制。

單一 IP 抓太多頁會被 429，所以每個關鍵字只抓少量、關鍵字之間加長延遲。
"""
from __future__ import annotations

import logging
import math
import re
from typing import Iterator, Optional

import requests

from ..schema import Job
from .base import BaseCollector

log = logging.getLogger(__name__)


def _clean(v):
    if v is None:
        return None
    if isinstance(v, float) and math.isnan(v):
        return None
    if str(v) in ("nan", "NaT", "None"):
        return None
    return v


def _location(v) -> str:
    v = _clean(v)
    if v is None:
        return ""
    if isinstance(v, dict):
        return ", ".join(str(x) for x in (v.get("city"), v.get("state"), v.get("country")) if x)
    return str(v)


def _monthly(amount, interval) -> Optional[int]:
    amount = _clean(amount)
    if amount is None:
        return None
    factor = {"yearly": 1 / 12, "monthly": 1, "weekly": 52 / 12, "daily": 22, "hourly": 176}.get(str(_clean(interval) or "monthly"), 1)
    return int(float(amount) * factor)


class CollectorLinkedIn(BaseCollector):
    name = "linkedin"

    def _scrape(self, keyword: str):
        from jobspy import scrape_jobs  # 延遲載入：沒裝 jobspy 時 104 仍可用
        return scrape_jobs(
            site_name=["linkedin"], search_term=keyword,
            location=self.cfg.get("location", "Taiwan"),
            results_wanted=int(self.cfg.get("results_per_keyword", 25)),
            hours_old=int(self.cfg.get("hours_old", 24)),
            fetch_description=bool(self.cfg.get("fetch_description", True)),
            description_format="markdown", verbose=0,
        )

    def row_to_job(self, row: dict, keyword: str) -> Optional[Job]:
        url = _clean(row.get("job_url")) or ""
        sid = str(_clean(row.get("id")) or "")
        m = re.search(r"(\d{6,})", sid) or re.search(r"/view/(?:[^/]*-)?(\d{6,})", url)
        if not m:
            return None
        sid = m.group(1)
        cur = str(_clean(row.get("currency")) or "")
        lo = _monthly(row.get("min_amount"), row.get("interval"))
        hi = _monthly(row.get("max_amount"), row.get("interval"))
        if cur and cur.upper() != "TWD":   # 非台幣不比較薪資門檻
            raw = f"{cur} {row.get('min_amount')}–{row.get('max_amount')} / {row.get('interval')}"
            lo = hi = None
        else:
            raw = "" if lo is None else f"TWD {lo}–{hi or ''} / 月"
        return Job(
            job_uid=f"linkedin_{sid}", source="linkedin", source_id=sid,
            title=_clean(row.get("title")) or "", company=_clean(row.get("company")) or "",
            url=url, location=_location(row.get("location")),
            is_remote=bool(_clean(row.get("is_remote"))), salary_min=lo, salary_max=hi, salary_raw=raw,
            description=_clean(row.get("description")) or "", posted_date=_clean(row.get("date_posted")),
            keyword=keyword,
            extra={k: _clean(row.get(k)) for k in ("job_level", "company_industry", "company_num_employees", "job_url_direct") if _clean(row.get(k))},
        )

    def search(self, keyword: str) -> Iterator[Job]:
        df = self._scrape(keyword)
        if df is None or len(df) == 0:
            return
        for row in df.to_dict(orient="records"):
            job = self.row_to_job(row, keyword)
            if job:
                yield job

    def is_expired(self, job: dict) -> bool | None:
        url = f"https://www.linkedin.com/jobs-guest/jobs/api/jobPosting/{job['source_id']}"
        try:
            r = requests.get(url, headers={"User-Agent": self.user_agent()}, timeout=20)
        except requests.RequestException:
            return None
        if r.status_code in (404, 410):
            return True
        if r.status_code == 200:
            return "No longer accepting applications" in r.text
        return None
