"""Multi-CDN scheduling engine combining RUM + active probes, FinOps cost bias,
cooldown anti-oscillation, and shadow-mode dry runs.
"""

from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Callable, Dict, List


@dataclass
class CdnTelemetry:
    cdn_id: str
    rum_p95_ttfb_ms: float
    active_probe_p95_ms: float
    error_rate_pct: float
    cost_per_gb_usd: float


@dataclass
class ScheduleDecision:
    weights: Dict[str, int]
    applied: bool
    mode: str      # LIVE | SHADOW | COOLDOWN_HOLD
    reason: str


class MultiCdnScheduler:
    def __init__(
        self,
        initial_weights: Dict[str, int],
        max_ttfb_ms: float = 180.0,
        max_error_rate_pct: float = 0.2,
        cooldown_seconds: float = 300.0,
        shadow_mode: bool = False,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self.current_weights = dict(initial_weights)
        self.max_ttfb_ms = max_ttfb_ms
        self.max_error_rate_pct = max_error_rate_pct
        self.cooldown_seconds = cooldown_seconds
        self.shadow_mode = shadow_mode
        self._clock = clock
        self._last_switch_ts: float = -1e9
        self.shadow_recommendations: List[Dict[str, int]] = []

    def evaluate(self, telemetry: List[CdnTelemetry]) -> ScheduleDecision:
        now = self._clock()
        healthy = [
            t
            for t in telemetry
            if t.rum_p95_ttfb_ms <= self.max_ttfb_ms
            and t.active_probe_p95_ms <= self.max_ttfb_ms
            and t.error_rate_pct <= self.max_error_rate_pct
        ]

        # Emergency fallback: if all degrade, pick lowest error rate + lowest latency
        if not healthy:
            ranked = sorted(telemetry, key=lambda t: (t.error_rate_pct, t.rum_p95_ttfb_ms))
            proposed = {t.cdn_id: (100 if i == 0 else 0) for i, t in enumerate(ranked)}
            reason = "EMERGENCY_DEGRADED_FALLBACK"
            emergency = True
        else:
            # FinOps cost bias: among SLA-compliant CDNs, prefer lower $/GB while preserving active-active floor
            ranked = sorted(healthy, key=lambda t: (t.cost_per_gb_usd, t.rum_p95_ttfb_ms))
            proposed = {t.cdn_id: 0 for t in telemetry}
            if len(ranked) == 1:
                proposed[ranked[0].cdn_id] = 100
            else:
                proposed[ranked[0].cdn_id] = 70
                remaining = 30
                others = ranked[1:]
                share = remaining // len(others)
                for idx, item in enumerate(others):
                    proposed[item.cdn_id] = share if idx < len(others) - 1 else remaining - share * (len(others) - 1)
            reason = "FINOPS_SLA_OPTIMIZED"
            emergency = False

        # Cooldown guard against flapping (bypassed only on emergency outage)
        if not emergency and (now - self._last_switch_ts) < self.cooldown_seconds:
            return ScheduleDecision(
                weights=dict(self.current_weights),
                applied=False,
                mode="COOLDOWN_HOLD",
                reason="WITHIN_COOLDOWN_WINDOW",
            )

        if self.shadow_mode:
            self.shadow_recommendations.append(dict(proposed))
            return ScheduleDecision(
                weights=dict(proposed),
                applied=False,
                mode="SHADOW",
                reason=f"SHADOW_ONLY:{reason}",
            )

        self.current_weights = dict(proposed)
        self._last_switch_ts = now
        return ScheduleDecision(
            weights=dict(proposed),
            applied=True,
            mode="LIVE",
            reason=reason,
        )
