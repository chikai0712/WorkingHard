"""Runnable reference simulator of the Flink Async I/O + Redis + Resilience4j enricher.

Demonstrates and verifies:
1. Claim-Check fast path (~80% events skip origin lookup)
2. Redis short-timeout Fail-Open behavior
3. TTL random jitter (+/- 20%) against cache avalanche
4. Null Cache sentinel against cache penetration
5. Per-subsidiary isolated circuit breakers (cb-game, cb-wallet, cb-cinema)
6. Non-blocking try_acquire_permission() emitting DEGRADED events to Retry Topic
"""

from __future__ import annotations

import random
import time
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional

NULL_SENTINEL = "__NULL__"


@dataclass
class UnifiedEvent:
    event_id: str
    group_uuid: str
    subsidiary: str  # game | wallet | cinema
    claim_check_uri: Optional[str] = None
    attributes: Dict[str, Any] = field(default_factory=dict)
    status: str = "RAW"
    degraded_reason: Optional[str] = None


class SubsidiaryCircuitBreaker:
    """Lightweight non-blocking circuit breaker mirroring Resilience4j semantics."""

    def __init__(
        self,
        name: str,
        failure_threshold: int = 3,
        open_wait_seconds: float = 30.0,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self.name = name
        self.failure_threshold = failure_threshold
        self.open_wait_seconds = open_wait_seconds
        self._clock = clock
        self.state = "CLOSED"
        self.consecutive_failures = 0
        self.opened_at: Optional[float] = None

    def try_acquire_permission(self) -> bool:
        if self.state == "CLOSED":
            return True
        if self.state == "OPEN":
            assert self.opened_at is not None
            if (self._clock() - self.opened_at) >= self.open_wait_seconds:
                self.state = "HALF_OPEN"
                return True
            return False
        # HALF_OPEN allows probe call
        return True

    def on_success(self) -> None:
        self.consecutive_failures = 0
        self.state = "CLOSED"
        self.opened_at = None

    def on_error(self) -> None:
        self.consecutive_failures += 1
        if self.consecutive_failures >= self.failure_threshold or self.state == "HALF_OPEN":
            self.state = "OPEN"
            self.opened_at = self._clock()


class JitteredCache:
    """In-memory cache with randomized TTL jitter and optional simulated Redis outage."""

    def __init__(
        self,
        base_ttl: int = 300,
        null_ttl: int = 30,
        rng: Optional[random.Random] = None,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self.base_ttl = base_ttl
        self.null_ttl = null_ttl
        self._rng = rng or random.Random(42)
        self._clock = clock
        self.simulate_timeout = False
        self._entries: Dict[str, tuple[str, float]] = {}
        self.recorded_ttls: List[float] = []

    def get(self, key: str) -> Optional[str]:
        if self.simulate_timeout:
            raise TimeoutError("Redis lookup exceeded 120ms threshold")
        item = self._entries.get(key)
        if item is None:
            return None
        val, exp = item
        if exp <= self._clock():
            self._entries.pop(key, None)
            return None
        return val

    def set(self, key: str, value: str, is_null: bool = False) -> float:
        if is_null:
            ttl = float(self.null_ttl)
        else:
            delta = self.base_ttl * 0.2
            ttl = self.base_ttl + self._rng.uniform(-delta, delta)
        self.recorded_ttls.append(ttl)
        self._entries[key] = (value, self._clock() + ttl)
        return ttl


class ResilientEnricher:
    def __init__(
        self,
        cache: JitteredCache,
        origin_fetcher: Callable[[str, str], tuple[int, Optional[str]]],
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self.cache = cache
        self.origin_fetcher = origin_fetcher
        self.breakers: Dict[str, SubsidiaryCircuitBreaker] = {
            "game": SubsidiaryCircuitBreaker("cb-game", clock=clock),
            "wallet": SubsidiaryCircuitBreaker("cb-wallet", clock=clock),
            "cinema": SubsidiaryCircuitBreaker("cb-cinema", clock=clock),
        }
        self.retry_topic: List[UnifiedEvent] = []
        self.clickhouse_sink: List[UnifiedEvent] = []

    def process(self, event: UnifiedEvent) -> UnifiedEvent:
        # 1. Claim-Check fast path
        if not event.claim_check_uri:
            event.status = "ENRICHED"
            self.clickhouse_sink.append(event)
            return event

        cache_key = f"enrich:{event.subsidiary}:{event.group_uuid}"

        # 2. Redis short-timeout Fail-Open lookup
        cached: Optional[str] = None
        try:
            cached = self.cache.get(cache_key)
        except TimeoutError:
            cached = None  # Fail-Open: proceed safely to origin with circuit breaker

        if cached == NULL_SENTINEL:
            event.status = "ENRICHED"
            event.attributes["cache_hit"] = "null_cache"
            self.clickhouse_sink.append(event)
            return event

        if cached is not None:
            event.status = "ENRICHED"
            event.attributes["origin_profile"] = cached
            event.attributes["cache_hit"] = "hit"
            self.clickhouse_sink.append(event)
            return event

        # 3. Per-subsidiary isolated non-blocking circuit breaker
        cb = self.breakers[event.subsidiary]
        if not cb.try_acquire_permission():
            event.status = "DEGRADED"
            event.degraded_reason = f"CIRCUIT_OPEN:{cb.name}"
            self.retry_topic.append(event)
            return event

        status_code, body = self.origin_fetcher(event.subsidiary, event.claim_check_uri)
        if status_code == 404:
            cb.on_success()
            self.cache.set(cache_key, NULL_SENTINEL, is_null=True)
            event.status = "ENRICHED"
            event.attributes["origin_not_found"] = True
            self.clickhouse_sink.append(event)
            return event

        if status_code >= 500 or status_code in (408, 429):
            cb.on_error()
            event.status = "DEGRADED"
            event.degraded_reason = f"ORIGIN_HTTP_{status_code}"
            self.retry_topic.append(event)
            return event

        if not 200 <= status_code < 300:
            # Other 4xx: origin is healthy but the request is bad. Never cache the error body.
            cb.on_success()
            event.status = "DEGRADED"
            event.degraded_reason = f"ORIGIN_HTTP_{status_code}"
            self.retry_topic.append(event)
            return event

        cb.on_success()
        assert body is not None
        self.cache.set(cache_key, body, is_null=False)
        event.status = "ENRICHED"
        event.attributes["origin_profile"] = body
        self.clickhouse_sink.append(event)
        return event
