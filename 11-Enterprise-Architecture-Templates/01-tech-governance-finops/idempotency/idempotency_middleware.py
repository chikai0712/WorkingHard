"""Idempotency middleware template for write/financial ACL endpoints.

Prevents duplicate side effects on retries while catching payload mismatches
and concurrent in-flight duplicate submissions.
"""

from __future__ import annotations

import hashlib
import json
import threading
import time
from dataclasses import dataclass
from typing import Any, Callable, Dict, Optional

# Keep in sync with Idempotency-Key minLength in contracts/group-member-api.openapi.yaml
MIN_KEY_LENGTH = 16


class IdempotencyConflictError(Exception):
    """Raised when an Idempotency-Key is reused with a different payload or still in-flight."""


@dataclass
class IdempotencyRecord:
    payload_hash: str
    status: str  # IN_PROGRESS | COMPLETED
    response: Optional[Dict[str, Any]]
    expires_at: float


class IdempotencyMiddleware:
    """In-memory reference implementation (swap backing store with Redis SET NX EX in prod)."""

    def __init__(self, ttl_seconds: int = 86400, clock: Callable[[], float] = time.monotonic) -> None:
        self.ttl_seconds = ttl_seconds
        self._clock = clock
        self._store: Dict[str, IdempotencyRecord] = {}
        self._lock = threading.Lock()

    @staticmethod
    def compute_payload_hash(payload: Dict[str, Any]) -> str:
        canonical = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
        return hashlib.sha256(canonical).hexdigest()

    def execute(
        self,
        idempotency_key: str,
        payload: Dict[str, Any],
        handler: Callable[[Dict[str, Any]], Dict[str, Any]],
    ) -> tuple[Dict[str, Any], bool]:
        """Execute handler exactly once per (idempotency_key, payload_hash) within TTL.

        Returns:
            (response_body, replayed)
        """
        if not idempotency_key or len(idempotency_key) < MIN_KEY_LENGTH:
            raise ValueError(f"Idempotency-Key must be at least {MIN_KEY_LENGTH} characters")

        now = self._clock()
        payload_hash = self.compute_payload_hash(payload)

        with self._lock:
            existing = self._store.get(idempotency_key)
            if existing is not None and existing.expires_at > now:
                if existing.payload_hash != payload_hash:
                    raise IdempotencyConflictError(
                        "Idempotency-Key reused with a different request payload"
                    )
                if existing.status == "IN_PROGRESS":
                    raise IdempotencyConflictError(
                        "Request with the same Idempotency-Key is currently in flight"
                    )
                assert existing.response is not None
                return dict(existing.response), True

            self._store[idempotency_key] = IdempotencyRecord(
                payload_hash=payload_hash,
                status="IN_PROGRESS",
                response=None,
                expires_at=now + self.ttl_seconds,
            )

        try:
            result = handler(payload)
        except Exception:
            # Release lock entry on unhandled failure so caller can safely retry
            with self._lock:
                self._store.pop(idempotency_key, None)
            raise

        with self._lock:
            self._store[idempotency_key] = IdempotencyRecord(
                payload_hash=payload_hash,
                status="COMPLETED",
                response=dict(result),
                expires_at=self._clock() + self.ttl_seconds,
            )
        return dict(result), False
