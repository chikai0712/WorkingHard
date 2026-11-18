"""104 人力銀行：呼叫網站自己用的 JSON API（搜尋列表＋職缺內頁），不解析 HTML。

104 會不定期調整 API。這裡同時支援新版（/jobs/search/api/jobs）與舊版（/jobs/search/list）
回應格式；若兩者都失敗，執行 `python main.py diagnose 104` 看原始回應再調整欄位對應。
"""
from __future__ import annotations

import logging
import re
from typing import Iterator, Optional

import requests

from ..schema import Job
from .base import BaseCollector

log = logging.getLogger(__name__)

SEARCH_NEW = "https://www.104.com.tw/jobs/search/api/jobs"
SEARCH_OLD = "https://www.104.com.tw/jobs/search/list"
DETAIL = "https://www.104.com.tw/job/ajax/content/{code}"
JOB_URL = "https://www.104.com.tw/job/{code}"


def _job_code(item: dict) -> Optional[str]:
    link = item.get("link") or {}
    url = link.get("job") if isinstance(link, dict) else None
    url = url or item.get("jobUrl") or ""
    m = re.search(r"/job/([0-9a-z]+)", url)
    if m:
        return m.group(1)
    return item.get("jobNo") and str(item["jobNo"]) or None


def _salary(item: dict) -> tuple[Optional[int], Optional[int], str]:
    lo = item.get("salaryLow") or item.get("salaryMin") or 0
    hi = item.get("salaryHigh") or item.get("salaryMax") or 0
    raw = item.get("salaryDesc") or item.get("salary") or ""
    try:
        lo, hi = int(lo), int(hi)
    except (TypeError, ValueError):
        lo, hi = 0, 0
    # 104 的 9999999 代表「以上」；0 代表面議
    if hi >= 9999999:
        hi = 0
    # 年薪換算成月薪（以 14 個月計）
    if "年薪" in str(raw):
        lo, hi = (lo // 14 if lo else 0), (hi // 14 if hi else 0)
    return (lo or None), (hi or None), str(raw or ("面議" if not lo else ""))


class Collector104(BaseCollector):
    name = "104"

    def __init__(self, cfg: dict):
        super().__init__(cfg)
        self.s = requests.Session()

    def _headers(self, referer: str) -> dict:
        return {"User-Agent": self.user_agent(), "Referer": referer, "Accept": "application/json, text/plain, */*"}

    def _search_page(self, keyword: str, page: int) -> list[dict]:
        params = {"keyword": keyword, "page": page, "pagesize": 20, "order": 15, "mode": "s",
                  "jobsource": "index_s", "searchJobs": 1}
        if self.cfg.get("area"):
            params["area"] = self.cfg["area"]
        ref = "https://www.104.com.tw/jobs/search/?keyword=" + requests.utils.quote(keyword)
        try:
            r = self.s.get(SEARCH_NEW, params=params, headers=self._headers(ref), timeout=20)
            if r.ok:
                data = r.json().get("data")
                if isinstance(data, list):
                    return data
        except (requests.RequestException, ValueError) as e:
            log.info("[104] 新版搜尋 API 失敗，改用舊版：%s", e)
        old = {"ro": 0, "kwop": 7, "keyword": keyword, "page": page, "mode": "s", "jobsource": "2018indexpoc", "order": 15}
        if self.cfg.get("area"):
            old["area"] = self.cfg["area"]
        r = self.s.get(SEARCH_OLD, params=old, headers=self._headers(ref), timeout=20)
        r.raise_for_status()
        data = r.json().get("data") or {}
        return data.get("list") or []

    def fetch_detail(self, code: str) -> Optional[dict]:
        r = self.s.get(DETAIL.format(code=code), headers=self._headers(JOB_URL.format(code=code)), timeout=20)
        if r.status_code in (400, 404, 410):
            return None
        r.raise_for_status()
        js = r.json()
        if js.get("error") or not js.get("data"):
            return None
        return js["data"]

    @staticmethod
    def _detail_text(d: dict) -> str:
        jd = d.get("jobDetail") or {}
        cond = d.get("condition") or {}
        parts = [jd.get("jobDescription", "")]
        if cond.get("workExp"):
            parts.append("工作經歷：" + str(cond["workExp"]))
        if cond.get("edu"):
            parts.append("學歷要求：" + str(cond["edu"]))
        for key, label in (("specialty", "擅長工具"), ("skill", "工作技能"), ("certificate", "證照")):
            vals = [x.get("description", "") for x in cond.get(key) or [] if isinstance(x, dict)]
            if vals:
                parts.append(label + "：" + "、".join(v for v in vals if v))
        if cond.get("language"):
            langs = [f"{x.get('language', '')}{x.get('ability', '')}" for x in cond["language"] if isinstance(x, dict)]
            parts.append("語文條件：" + "、".join(langs))
        if cond.get("other"):
            parts.append("其他條件：" + str(cond["other"]))
        return "\n".join(p for p in parts if p)

    def to_job(self, item: dict, keyword: str) -> Optional[Job]:
        code = _job_code(item)
        if not code:
            return None
        lo, hi, raw = _salary(item)
        loc = item.get("jobAddrNoDesc") or item.get("jobAddress") or item.get("jobAddrNo") or ""
        remote = bool(item.get("remoteWorkType")) or "遠端" in str(item.get("jobName", ""))
        return Job(
            job_uid=f"104_{code}", source="104", source_id=code,
            title=item.get("jobName", ""), company=item.get("custName", ""),
            url=JOB_URL.format(code=code), location=str(loc), is_remote=remote,
            salary_min=lo, salary_max=hi, salary_raw=raw,
            description=item.get("description", "") or item.get("descSnippet", ""),
            posted_date=item.get("appearDate"), keyword=keyword,
            extra={"industry": item.get("coIndustryDesc", ""), "experience": item.get("periodDesc", "")},
        )

    def search(self, keyword: str) -> Iterator[Job]:
        for page in range(1, int(self.cfg.get("pages_per_keyword", 2)) + 1):
            items = self._search_page(keyword, page)
            if not items:
                break
            for it in items:
                job = self.to_job(it, keyword)
                if not job:
                    continue
                if self.cfg.get("fetch_detail", True):
                    self.sleep()
                    try:
                        d = self.fetch_detail(job.source_id)
                        if d:
                            job.description = self._detail_text(d) or job.description
                            jd = d.get("jobDetail") or {}
                            if jd.get("salary"):
                                job.salary_raw = jd["salary"]
                            addr = (jd.get("addressRegion") or "") + (jd.get("addressDetail") or "")
                            job.location = addr or job.location
                            if (jd.get("remoteWork") or {}).get("type"):
                                job.is_remote = True
                    except Exception as e:
                        log.info("[104] 內頁 %s 讀取失敗：%s", job.source_id, e)
                yield job
            self.sleep()

    def is_expired(self, job: dict) -> bool | None:
        try:
            return self.fetch_detail(job["source_id"]) is None
        except Exception:
            return None
