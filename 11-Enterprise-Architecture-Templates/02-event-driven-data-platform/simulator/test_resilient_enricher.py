from __future__ import annotations

import random
import unittest
from typing import Optional

from resilient_enricher_sim import JitteredCache, ResilientEnricher, UnifiedEvent


class TestResilientEnricher(unittest.TestCase):
    def test_claim_check_skips_origin_call(self) -> None:
        origin_calls = 0

        def fetcher(sub: str, uri: str) -> tuple[int, str]:
            nonlocal origin_calls
            origin_calls += 1
            return 200, '{"tier":"VIP"}'

        enricher = ResilientEnricher(JitteredCache(), fetcher)
        out = enricher.process(UnifiedEvent("e1", "u1", "game", claim_check_uri=None))

        self.assertEqual(out.status, "ENRICHED")
        self.assertEqual(origin_calls, 0)
        self.assertEqual(len(enricher.clickhouse_sink), 1)

    def test_subsidiary_circuit_breaker_isolates_failure(self) -> None:
        def fetcher(sub: str, uri: str) -> tuple[int, Optional[str]]:
            if sub == "cinema":
                return 503, None
            return 200, '{"ok":true}'

        enricher = ResilientEnricher(JitteredCache(), fetcher)

        # Trip cb-cinema after 3 failures
        for i in range(4):
            ev = UnifiedEvent(f"c{i}", f"uc{i}", "cinema", claim_check_uri="https://acl/cinema")
            enricher.process(ev)

        self.assertEqual(enricher.breakers["cinema"].state, "OPEN")
        self.assertEqual(enricher.retry_topic[-1].degraded_reason, "CIRCUIT_OPEN:cb-cinema")

        # cb-game and cb-wallet remain completely unaffected
        game_out = enricher.process(UnifiedEvent("g1", "ug1", "game", claim_check_uri="https://acl/game"))
        wallet_out = enricher.process(UnifiedEvent("w1", "uw1", "wallet", claim_check_uri="https://acl/wallet"))
        self.assertEqual(game_out.status, "ENRICHED")
        self.assertEqual(wallet_out.status, "ENRICHED")
        self.assertEqual(enricher.breakers["game"].state, "CLOSED")
        self.assertEqual(enricher.breakers["wallet"].state, "CLOSED")

    def test_null_cache_stops_cache_penetration(self) -> None:
        origin_calls = 0

        def fetcher(sub: str, uri: str) -> tuple[int, None]:
            nonlocal origin_calls
            origin_calls += 1
            return 404, None

        enricher = ResilientEnricher(JitteredCache(), fetcher)
        enricher.process(UnifiedEvent("p1", "missing-id", "wallet", claim_check_uri="https://acl/404"))
        second = enricher.process(UnifiedEvent("p2", "missing-id", "wallet", claim_check_uri="https://acl/404"))

        self.assertEqual(origin_calls, 1)
        self.assertEqual(second.attributes.get("cache_hit"), "null_cache")

    def test_redis_timeout_fails_open_and_ttl_has_jitter(self) -> None:
        cache = JitteredCache(base_ttl=300, rng=random.Random(7))
        enricher = ResilientEnricher(cache, lambda s, u: (200, '{"vip":true}'))

        cache.simulate_timeout = True
        out = enricher.process(UnifiedEvent("f1", "uf1", "game", claim_check_uri="https://acl/ok"))
        self.assertEqual(out.status, "ENRICHED")

        cache.simulate_timeout = False
        for i in range(10):
            enricher.process(UnifiedEvent(f"j{i}", f"uj{i}", "game", claim_check_uri="https://acl/ok"))

        unique_ttls = set(round(t, 2) for t in cache.recorded_ttls)
        self.assertGreater(len(unique_ttls), 5)
        self.assertTrue(all(240.0 <= t <= 360.0 for t in cache.recorded_ttls))

    def test_client_error_is_degraded_and_never_cached(self) -> None:
        cache = JitteredCache()
        enricher = ResilientEnricher(cache, lambda s, u: (401, '{"error":"unauthorized"}'))

        out = enricher.process(UnifiedEvent("c1", "uc1", "wallet", claim_check_uri="https://acl/x"))
        self.assertEqual(out.status, "DEGRADED")
        self.assertEqual(out.degraded_reason, "ORIGIN_HTTP_401")
        self.assertEqual(cache.recorded_ttls, [])
        self.assertEqual(enricher.breakers["wallet"].state, "CLOSED")


if __name__ == "__main__":
    unittest.main()
