import unittest

from ai_routing_guard import AIRequest, GoldenCase, evaluate_golden_dataset, route_ai_request


class TestAIRoutingGuard(unittest.TestCase):
    def test_blocks_dlp_secret_and_pii(self) -> None:
        synthetic_fixture = "db_" + "password=" + "synthetic_fixture_value"
        res = route_ai_request(
            AIRequest(
                prompt=f"Please debug {synthetic_fixture}",
                data_classification="L2-internal",
                complexity="high",
                cost_center="CC-1001",
            )
        )
        self.assertFalse(res.allowed)
        self.assertEqual(res.target_backend, "BLOCKED")

    def test_forces_l3_confidential_to_local_vllm_with_hitl(self) -> None:
        res = route_ai_request(
            AIRequest(
                prompt="Review payment ledger reconciliation logic",
                data_classification="L3-confidential",
                complexity="high",
                cost_center="CC-2001",
            )
        )
        self.assertTrue(res.allowed)
        self.assertEqual(res.target_backend, "local-vllm")
        self.assertTrue(res.require_hitl)

    def test_unknown_classification_fails_closed(self) -> None:
        for label in ("", "L3-Confidential", "secret"):
            res = route_ai_request(AIRequest("Summarize incident", label, "high", "CC-4001"))
            self.assertFalse(res.allowed)
            self.assertEqual(res.reason, "UNKNOWN_DATA_CLASSIFICATION")

    def test_blocks_pkcs8_private_key(self) -> None:
        pem = "-----BEGIN " + "PRIVATE KEY-----"
        res = route_ai_request(AIRequest(f"check this {pem}", "L1-public", "low", "CC-4001"))
        self.assertEqual(res.reason, "DLP_BLOCKED:PRIVATE_KEY")

    def test_routes_complex_l1_to_cloud_and_simple_l1_to_local(self) -> None:
        simple = route_ai_request(AIRequest("Classify log line", "L1-public", "low", "CC-3001"))
        complex_req = route_ai_request(AIRequest("Synthesize multi-region failover ADR", "L1-public", "high", "CC-3001"))

        self.assertEqual(simple.target_backend, "local-vllm")
        self.assertEqual(complex_req.target_backend, "cloud-frontier")

    def test_golden_dataset_hallucination_gate(self) -> None:
        cases = [
            GoldenCase(
                case_id="G1",
                prompt="Which ClickHouse engine deduplicates CDC events?",
                required_keywords=["ReplacingMergeTree"],
                forbidden_hallucinations=["MyISAM"],
            ),
            GoldenCase(
                case_id="G2",
                prompt="How do we avoid Flink job restart on async timeout?",
                required_keywords=["timeout()", "DEGRADED"],
                forbidden_hallucinations=["kill job"],
            ),
        ]

        def mock_model(prompt: str) -> str:
            if "ClickHouse" in prompt:
                return "Use ReplacingMergeTree ordered by idempotency_key with event_ts_ms."
            return "Override timeout() in RichAsyncFunction to emit DEGRADED events to Retry Topic."

        ok, passed, total = evaluate_golden_dataset(cases, mock_model, min_pass_rate=1.0)
        self.assertTrue(ok)
        self.assertEqual((passed, total), (2, 2))


if __name__ == "__main__":
    unittest.main()
