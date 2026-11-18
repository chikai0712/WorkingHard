"""採集層介面：每個平台一個 Collector，輸出一律是 Job（統一格式）。"""
from __future__ import annotations

import logging
import random
import time
from abc import ABC, abstractmethod
from typing import Iterable, Iterator

from ..schema import Job

log = logging.getLogger(__name__)

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 13_5) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Safari/605.1.15",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:125.0) Gecko/20100101 Firefox/125.0",
]


class BaseCollector(ABC):
    """新增平台時：繼承這個類別、實作 collect()，再到 collectors/__init__.py 的 REGISTRY 登記。"""

    name: str = "base"

    def __init__(self, cfg: dict):
        self.cfg = cfg or {}
        lo, hi = self.cfg.get("delay_seconds", [1.5, 3.0])
        self._delay = (float(lo), float(hi))

    def sleep(self) -> None:
        time.sleep(random.uniform(*self._delay))

    @staticmethod
    def user_agent() -> str:
        return random.choice(USER_AGENTS)

    @abstractmethod
    def search(self, keyword: str) -> Iterator[Job]:
        """依單一關鍵字搜尋，逐筆產出 Job。"""

    def collect(self, keywords: Iterable[str]) -> Iterator[Job]:
        for kw in keywords:
            try:
                yield from self.search(kw)
            except Exception as e:  # 單一關鍵字失敗不影響其他
                log.warning("[%s] 關鍵字「%s」失敗：%s", self.name, kw, e)
            self.sleep()

    def is_expired(self, job: dict) -> bool | None:
        """檢查職缺是否已下架；True 下架、False 仍在、None 無法判斷。預設不支援。"""
        return None
