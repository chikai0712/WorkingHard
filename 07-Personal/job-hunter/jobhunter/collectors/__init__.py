"""平台登記表：新增平台只要寫一個 Collector 並加到 REGISTRY。"""
from .base import BaseCollector
from .linkedin import CollectorLinkedIn
from .taiwan_104 import Collector104

REGISTRY: dict[str, type[BaseCollector]] = {
    "104": Collector104,
    "linkedin": CollectorLinkedIn,
    # "cake": CollectorCake,       # Phase 4
    # "yourator": CollectorYourator,
}
