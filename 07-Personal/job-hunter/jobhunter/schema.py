"""統一職缺格式（Unified Job Schema）與去重用的正規化。"""
from __future__ import annotations

import hashlib
import re
import unicodedata
from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, Field, field_validator

STATUSES = (
    "NEW",            # 剛抓到
    "FILTERED_OUT",   # 規則初篩排除
    "PENDING_SCORE",  # 等 Claude 評分
    "SCORED",         # 已評分（C 以下）
    "HIGH_MATCH",     # 已評分（A/B）
    "NOTIFIED",       # 已推播
    "SELECTED",       # CK 選定要投
    "RESUME_READY",   # 履歷完成
    "APPLIED",        # 已投遞
    "INTERVIEW",      # 面試中
    "CLOSED",         # 結案（婉拒、錄取或放棄）
    "EXPIRED",        # 職缺已下架
)

_COMPANY_NOISE = [
    "股份有限公司", "有限公司", "分公司", "台灣分公司", "臺灣分公司", "集團", "總公司",
    "co., ltd.", "co.,ltd.", "co. ltd", "co ltd", "corporation", "corp.", "corp", "inc.", "inc",
    "limited", "ltd.", "ltd", "llc", "pte", "taiwan branch", "(taiwan)", "taiwan", "台灣", "臺灣",
]


def _nfkc(s: str) -> str:
    return unicodedata.normalize("NFKC", s or "").lower().strip()


def normalize_company(name: str) -> str:
    s = _nfkc(name)
    s = re.sub(r"[_\s]*[\(（].*?[\)）]", "", s)  # 去掉括號註記，例如（原 XX）
    for n in _COMPANY_NOISE:
        s = s.replace(n, "")
    s = re.sub(r"[\s\.,，、·\-_/&]+", "", s)
    return s


def normalize_title(title: str) -> str:
    s = _nfkc(title)
    s = re.sub(r"[\(（\[【].*?[\)）\]】]", "", s)  # 去掉地點、急徵等括號
    s = re.sub(r"(急徵|誠徵|徵|hiring|urgent|remote|遠端|台北|taipei)", "", s)
    s = re.sub(r"[\s\.,，、·\-_/|｜:：]+", "", s)
    return s


def dedup_hash(company: str, title: str) -> str:
    key = normalize_company(company) + "|" + normalize_title(title)
    return hashlib.sha1(key.encode("utf-8")).hexdigest()[:16]


class Job(BaseModel):
    job_uid: str                     # 平台 + 原始 ID，例如 104_8abc1、linkedin_3910293
    source: str                      # 104 / linkedin / cake ...
    source_id: str
    title: str
    company: str
    url: str
    location: str = ""
    is_remote: bool = False
    salary_min: Optional[int] = None   # 月薪（TWD）；None = 面議或未提供
    salary_max: Optional[int] = None
    salary_raw: str = ""
    description: str = ""
    posted_date: Optional[str] = None  # YYYY-MM-DD
    keyword: str = ""                  # 由哪個關鍵字找到
    extra: dict = Field(default_factory=dict)

    @field_validator("title", "company", "location", "description", "salary_raw", mode="before")
    @classmethod
    def _strip(cls, v):
        return ("" if v is None else str(v)).strip()

    @field_validator("posted_date", mode="before")
    @classmethod
    def _date(cls, v):
        if v in (None, "", "NaT"):
            return None
        if isinstance(v, (date, datetime)):
            return v.strftime("%Y-%m-%d")
        s = str(v).strip()
        if re.fullmatch(r"\d{8}", s):
            return f"{s[:4]}-{s[4:6]}-{s[6:]}"
        if re.fullmatch(r"\d{4}/\d{1,2}/\d{1,2}", s):
            y, m, d = s.split("/")
            return f"{y}-{int(m):02d}-{int(d):02d}"
        return s[:10]

    @property
    def dedup_hash(self) -> str:
        return dedup_hash(self.company, self.title)
