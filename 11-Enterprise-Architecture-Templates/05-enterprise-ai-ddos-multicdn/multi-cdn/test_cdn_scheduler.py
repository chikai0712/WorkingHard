import unittest

from cdn_scheduler import CdnTelemetry, MultiCdnScheduler


class TestMultiCdnScheduler(unittest.TestCase):
    def test_finops_cost_bias_and_cooldown_anti_oscillation(self) -> None:
        now = [1000.0]
        sched = MultiCdnScheduler(
            initial_weights={"cdn-a": 50, "cdn-b": 50},
            cooldown_seconds=300.0,
            clock=lambda: now[0],
        )
        telemetry = [
            CdnTelemetry("cdn-a", rum_p95_ttfb_ms=110, active_probe_p95_ms=105, error_rate_pct=0.05, cost_per_gb_usd=0.02),
            CdnTelemetry("cdn-b", rum_p95_ttfb_ms=95, active_probe_p95_ms=90, error_rate_pct=0.02, cost_per_gb_usd=0.05),
        ]

        first = sched.evaluate(telemetry)
        self.assertTrue(first.applied)
        self.assertEqual(first.weights["cdn-a"], 70)
        self.assertEqual(first.weights["cdn-b"], 30)

        # Within cooldown window: hold weights even if costs flip
        now[0] += 60.0
        flipped = [
            CdnTelemetry("cdn-a", 110, 105, 0.05, 0.06),
            CdnTelemetry("cdn-b", 95, 90, 0.02, 0.01),
        ]
        second = sched.evaluate(flipped)
        self.assertFalse(second.applied)
        self.assertEqual(second.mode, "COOLDOWN_HOLD")
        self.assertEqual(second.weights["cdn-a"], 70)

    def test_shadow_mode_records_without_mutating_live_weights(self) -> None:
        sched = MultiCdnScheduler(
            initial_weights={"cdn-a": 60, "cdn-b": 40},
            shadow_mode=True,
        )
        telemetry = [
            CdnTelemetry("cdn-a", 250, 260, 1.5, 0.02),  # Degraded
            CdnTelemetry("cdn-b", 90, 85, 0.01, 0.05),   # Healthy
        ]
        decision = sched.evaluate(telemetry)
        self.assertFalse(decision.applied)
        self.assertEqual(decision.mode, "SHADOW")
        self.assertEqual(decision.weights["cdn-b"], 100)
        self.assertEqual(sched.current_weights["cdn-a"], 60)
        self.assertEqual(len(sched.shadow_recommendations), 1)


if __name__ == "__main__":
    unittest.main()
