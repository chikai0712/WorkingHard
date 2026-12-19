"""Risk scoring engine with anti-baseline-poisoning guardrails.

Combines:
- Immutable hard red-line policies (NEVER delegated to dynamic ML baselines)
- MITRE ATT&CK / Sigma rule matches
- Peer-group UEBA anomaly scores (excludes promo/incident/release windows)
- Frozen baseline protection + tiered response (LOG_ONLY / STEP_UP_AUTH / ALERT_RATE_LIMIT_FREEZE)
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Set

HARD_RED_LINE_EVENTS: Set[str] = {
    "PROD_CONTAINER_SHELL_SPAWN",
    "UNAPPROVED_OLTP_CROSS_ZONE_QUERY",
    "VAULT_TOKEN_EXFIL_PATTERN",
    "DISABLE_AUDIT_LOGGING",
}


@dataclass
class SecuritySignal:
    actor_id: str
    peer_group: str
    event_code: str
    sigma_severity: str = "none"  # none | low | medium | high | critical
    mitre_tactics: List[str] = field(default_factory=list)
    ueba_zscore_vs_peers: float = 0.0
    ja4_suspicious: bool = False
    device_attested: bool = True
    is_special_window: bool = False  # promo | incident | major_release


@dataclass
class RiskDecision:
    score: int
    tier: str       # LOW | MEDIUM | HIGH
    action: str     # LOG_ONLY | STEP_UP_AUTH | ALERT_RATE_LIMIT_FREEZE
    reasons: List[str]


class BaselineManager:
    """Prevents poisoned ('learning while compromised') UEBA baselines."""

    def __init__(self) -> None:
        self.frozen = False
        self.threat_hunt_verified = False
        self.peer_samples: Dict[str, List[float]] = {}

    def verify_clean_corpus(self) -> None:
        self.threat_hunt_verified = True

    def freeze_baseline(self) -> None:
        self.frozen = True

    def ingest_training_sample(
        self,
        peer_group: str,
        metric_value: float,
        event_code: str,
        is_special_window: bool = False,
    ) -> bool:
        """Accepts a baseline sample only if corpus is clean, unfrozen, non-redline, and normal window."""
        if not self.threat_hunt_verified:
            return False
        if self.frozen:
            return False
        if event_code in HARD_RED_LINE_EVENTS:
            return False
        if is_special_window:
            return False
        self.peer_samples.setdefault(peer_group, []).append(metric_value)
        return True


class RiskScoringEngine:
    SIGMA_WEIGHTS = {
        "none": 0,
        "low": 15,
        "medium": 35,
        "high": 60,
        "critical": 85,
    }

    def evaluate(self, signal: SecuritySignal) -> RiskDecision:
        reasons: List[str] = []

        # 1. Immutable security red lines bypass dynamic baselines immediately
        if signal.event_code in HARD_RED_LINE_EVENTS:
            return RiskDecision(
                score=100,
                tier="HIGH",
                action="ALERT_RATE_LIMIT_FREEZE",
                reasons=[f"HARD_RED_LINE:{signal.event_code}"],
            )

        score = 0
        sigma_pts = self.SIGMA_WEIGHTS.get(signal.sigma_severity.lower(), 0)
        if sigma_pts:
            score += sigma_pts
            reasons.append(f"SIGMA:{signal.sigma_severity}")

        if signal.mitre_tactics:
            tactic_pts = min(25, 10 * len(signal.mitre_tactics))
            score += tactic_pts
            reasons.append(f"MITRE:{','.join(signal.mitre_tactics)}")

        if signal.ueba_zscore_vs_peers >= 3.0 and not signal.is_special_window:
            score += 25
            reasons.append(f"UEBA_PEER_ZSCORE:{signal.ueba_zscore_vs_peers:.1f}")

        if signal.ja4_suspicious and not signal.device_attested:
            score += 30
            reasons.append("JA4_AND_MISSING_ATTESTATION")

        score = min(100, score)
        if score >= 70:
            return RiskDecision(score=score, tier="HIGH", action="ALERT_RATE_LIMIT_FREEZE", reasons=reasons)
        if score >= 35:
            return RiskDecision(score=score, tier="MEDIUM", action="STEP_UP_AUTH", reasons=reasons)
        return RiskDecision(score=score, tier="LOW", action="LOG_ONLY", reasons=reasons or ["NORMAL"])
