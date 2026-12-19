import threading
import unittest

from idempotency_middleware import IdempotencyConflictError, IdempotencyMiddleware


class TestIdempotencyMiddleware(unittest.TestCase):
    def test_replays_identical_request_without_reexecuting_handler(self) -> None:
        calls = 0
        mw = IdempotencyMiddleware(ttl_seconds=60)

        def handler(payload: dict) -> dict:
            nonlocal calls
            calls += 1
            return {"grant_id": f"gr-{calls}", "sku": payload["sku_code"]}

        payload = {"group_uuid": "1111-2222", "sku_code": "VIP_PASS", "quantity": 1}
        first, replayed_first = mw.execute("idem-key-0000-0001", payload, handler)
        second, replayed_second = mw.execute("idem-key-0000-0001", payload, handler)

        self.assertFalse(replayed_first)
        self.assertTrue(replayed_second)
        self.assertEqual(calls, 1)
        self.assertEqual(first, second)

    def test_rejects_same_key_with_different_payload(self) -> None:
        mw = IdempotencyMiddleware(ttl_seconds=60)
        mw.execute("idem-key-0000-0002", {"amount": 100}, lambda p: {"ok": True})
        with self.assertRaises(IdempotencyConflictError):
            mw.execute("idem-key-0000-0002", {"amount": 200}, lambda p: {"ok": True})

    def test_rejects_concurrent_in_flight_duplicate(self) -> None:
        mw = IdempotencyMiddleware(ttl_seconds=60)
        entered = threading.Event()
        release = threading.Event()
        conflict_seen = []

        def slow_handler(payload: dict) -> dict:
            entered.set()
            release.wait(timeout=2)
            return {"done": True}

        t = threading.Thread(
            target=lambda: mw.execute("idem-key-0000-0003", {"x": 1}, slow_handler)
        )
        t.start()
        self.assertTrue(entered.wait(timeout=2))

        try:
            mw.execute("idem-key-0000-0003", {"x": 1}, slow_handler)
        except IdempotencyConflictError as exc:
            conflict_seen.append(str(exc))
        finally:
            release.set()
            t.join(timeout=2)

        self.assertEqual(len(conflict_seen), 1)

    def test_allows_retry_after_ttl_expiry(self) -> None:
        now = [100.0]
        mw = IdempotencyMiddleware(ttl_seconds=30, clock=lambda: now[0])
        calls = 0

        def handler(payload: dict) -> dict:
            nonlocal calls
            calls += 1
            return {"seq": calls}

        r1, rep1 = mw.execute("idem-key-0000-0004", {"a": 1}, handler)
        now[0] += 35.0
        r2, rep2 = mw.execute("idem-key-0000-0004", {"a": 1}, handler)

        self.assertFalse(rep1)
        self.assertFalse(rep2)
        self.assertEqual(r1["seq"], 1)
        self.assertEqual(r2["seq"], 2)


if __name__ == "__main__":
    unittest.main()
