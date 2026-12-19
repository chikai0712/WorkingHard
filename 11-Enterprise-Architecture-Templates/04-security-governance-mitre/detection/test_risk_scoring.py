import unittest

from risk_scoring_engine import BaselineManager, RiskScoringEngine, SecuritySignal


class TestRiskScoringAndBaselineProtection(unittest.TestCase):
    def test_hard_red_line_always_freezes_regardless_of_ueba(self) -> None:
        engine = RiskScoringEngine()
        decision = engine.evaluate(
            SecuritySignal(
                actor_id="svc-worker-1",
                peer_group="batch",
                event_code="PROD_CONTAINER_SHELL_SPAWN",
                ueba_zscore_vs_peers=0.1,
            )
        )
        self.assertEqual(decision.tier, "HIGH")
        self.assertEqual(decision.action, "ALERT_RATE_LIMIT_FREEZE")
        self.assertEqual(decision.score, 100)

    def test_medium_risk_triggers_step_up_auth(self) -> None:
        engine = RiskScoringEngine()
        decision = engine.evaluate(
            SecuritySignal(
                actor_id="user-42",
                peer_group="retail",
                event_code="LOGIN_ATTEMPT",
                sigma_severity="medium",
                ja4_suspicious=True,
                device_attested=True,
            )
        )
        self.assertEqual(decision.tier, "MEDIUM")
        self.assertEqual(decision.action, "STEP_UP_AUTH")

    def test_baseline_manager_blocks_poisoned_and_special_windows(self) -> None:
        bm = BaselineManager()
        # Reject before threat hunt verification
        self.assertFalse(bm.ingest_training_sample("api-users", 12.0, "LOGIN"))

        bm.verify_clean_corpus()
        # Reject hard red-line and promo/incident windows
        self.assertFalse(bm.ingest_training_sample("api-users", 99.0, "DISABLE_AUDIT_LOGGING"))
        self.assertFalse(bm.ingest_training_sample("api-users", 500.0, "LOGIN", is_special_window=True))
        # Accept normal verified sample
        self.assertTrue(bm.ingest_training_sample("api-users", 15.0, "LOGIN"))

        bm.freeze_baseline()
        # Reject mutations once core baseline is frozen
        self.assertFalse(bm.ingest_training_sample("api-users", 80.0, "LOGIN"))
        self.assertEqual(bm.peer_samples["api-users"], [15.0])


if __name__ == "__main__":
    unittest.main()
