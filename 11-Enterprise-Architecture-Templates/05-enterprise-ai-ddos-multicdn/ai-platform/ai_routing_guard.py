"""Enterprise AI Gateway routing guard & Golden Dataset hallucination evaluator.

Enforces:
- DLP / secret & PII blocking before prompt leaves gateway
- Mandatory local vLLM routing for L3-confidential or simple tasks
- Cloud frontier routing only for L1/L2 complex tasks
- Golden Dataset regression check with Human-in-the-loop (HITL) gate
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Callable, List, Sequence

VALID_CLASSIFICATIONS = {"L1-public", "L2-internal", "L3-confidential"}

DLP_BLOCK_PATTERNS = [
    ("PRIVATE_KEY", re.compile(r"-----BEGIN (?:(?:RSA|EC|DSA|OPENSSH|ENCRYPTED) )?PRIVATE KEY-----")),
    ("CREDENTIAL_ASSIGNMENT", re.compile(r"(?i)(?:api_secret|vault_token|db_password)\s*[:=]\s*\S+")),
    ("TW_NATIONAL_ID", re.compile(r"\b[A-Z][12]\d{8}\b")),
]


@dataclass
class AIRequest:
    prompt: str
    data_classification: str  # L1-public | L2-internal | L3-confidential
    complexity: str           # low | high
    cost_center: str
    use_sem_mcp_context: bool = False


@dataclass
class RoutingDecision:
    allowed: bool
    target_backend: str       # local-vllm | cloud-frontier | BLOCKED
    require_hitl: bool
    reason: str


def route_ai_request(req: AIRequest) -> RoutingDecision:
    if not req.cost_center.startswith("CC-"):
        return RoutingDecision(False, "BLOCKED", False, "MISSING_FINOPS_COST_CENTER")

    for rule_name, pattern in DLP_BLOCK_PATTERNS:
        if pattern.search(req.prompt):
            return RoutingDecision(False, "BLOCKED", False, f"DLP_BLOCKED:{rule_name}")

    # Fail closed: an unknown/missing label must never fall through to the cloud route
    if req.data_classification not in VALID_CLASSIFICATIONS:
        return RoutingDecision(False, "BLOCKED", False, "UNKNOWN_DATA_CLASSIFICATION")

    # L3 confidential ALWAYS stays on-prem local vLLM
    if req.data_classification == "L3-confidential":
        return RoutingDecision(
            allowed=True,
            target_backend="local-vllm",
            require_hitl=True,
            reason="L3_CONFIDENTIAL_LOCAL_ONLY",
        )

    if req.complexity == "low":
        return RoutingDecision(
            allowed=True,
            target_backend="local-vllm",
            require_hitl=False,
            reason="FINOPS_LOCAL_FAST_PATH",
        )

    return RoutingDecision(
        allowed=True,
        target_backend="cloud-frontier",
        require_hitl=(req.data_classification == "L2-internal"),
        reason="COMPLEX_NON_CONFIDENTIAL_CLOUD",
    )


@dataclass
class GoldenCase:
    case_id: str
    prompt: str
    required_keywords: List[str]
    forbidden_hallucinations: List[str]


def evaluate_golden_dataset(
    cases: Sequence[GoldenCase],
    model_fn: Callable[[str], str],
    min_pass_rate: float = 0.9,
) -> tuple[bool, int, int]:
    """Run Golden Dataset regression to guard against model drift and hallucination."""
    passed = 0
    total = len(cases)
    for case in cases:
        output = model_fn(case.prompt).lower()
        has_required = all(k.lower() in output for k in case.required_keywords)
        no_forbidden = all(f.lower() not in output for f in case.forbidden_hallucinations)
        if has_required and no_forbidden:
            passed += 1
    rate = (passed / total) if total else 1.0
    return rate >= min_pass_rate, passed, total
