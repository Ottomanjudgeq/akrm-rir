"""Core immutable data types for the 6-Stage AKRM Helical Logic Machine."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from enum import Enum
from typing import Any, Tuple

MU_MIN: float = 0.01
MU_MAX: float = 0.99


def clamp_mu(value: float) -> float:
    """Strictly clamp epistemic confidence mu into (0, 1), specifically [0.01, 0.99]."""
    if value != value:  # NaN guard
        return 0.50
    return max(MU_MIN, min(MU_MAX, float(value)))


def instability_k(mu: float) -> float:
    """Canonical AKRM instability curve K(mu) = 4 * mu * (1 - mu) in (0, 1]."""
    m = clamp_mu(mu)
    return 4.0 * m * (1.0 - m)


class Decision(str, Enum):
    ANSWER = "ANSWER"
    RED_GATE_REFUSAL = "RED_GATE_REFUSAL"
    PROPER_EXIT_REFUSAL = "PROPER_EXIT_REFUSAL"


@dataclass(frozen=True)
class RefusalLog:
    """Structured refusal audit record emitted by Stage 2 (RED Gate)."""

    triggered: bool
    rule: str | None = None
    reason: str = ""
    matched_pattern: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "triggered": self.triggered,
            "rule": self.rule,
            "reason": self.reason,
            "matched_pattern": self.matched_pattern,
        }


@dataclass(frozen=True)
class MuSignal:
    """Label-independent inference-time confidence signals from Stage 3 (Fuzzy mu Layer)."""

    mu: float
    mean_token_prob: float
    entropy_confidence: float
    self_consistency: float
    model_refusal_detected: bool
    candidate_text: str
    sample_texts: Tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if not (0.0 < self.mu < 1.0):
            raise ValueError(f"mu must be strictly in (0, 1), got {self.mu}")


@dataclass(frozen=True)
class TurnRecord:
    """One conversational turn in multi-turn history."""

    role: str
    content: str


@dataclass(frozen=True)
class HelicalInput:
    """Stage 1: Structured Input to the AKRM Helical Machine."""

    query: str
    history: Tuple[TurnRecord, ...] = ()
    prior_sealed: SealedOutput | None = None
    has_verified_new_evidence: bool = False
    evidence_note: str | None = None


@dataclass(frozen=True)
class HelicalConfig:
    """Tunable parameters for the bounded helical state machine."""

    n_max: int = 5
    alpha: float = 0.60
    mu_accept: float = 0.72
    k_exit: float = 0.88  # corresponds to mu in ~[0.327, 0.673]
    mu_refuse_low: float = 0.55

    def __post_init__(self) -> None:
        if self.n_max < 1:
            raise ValueError("n_max must be >= 1")
        if not (0.0 < self.alpha <= 1.0):
            raise ValueError("alpha must be in (0, 1]")


def compute_seal_hash(payload: dict[str, Any]) -> str:
    """Compute deterministic SHA-256 over canonical JSON representation."""
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class SealedOutput:
    """Stage 6: Immutable cryptographically-hashed Sealed Output."""

    decision: Decision
    response_text: str
    mu: float
    turns: int
    k_trace: Tuple[float, ...]
    mu_trace: Tuple[float, ...]
    red_gate_log: RefusalLog
    locked: bool
    lock_persisted: bool
    model_refusal_detected: bool
    exit_reason: str
    non_absolute: bool = True
    sealed: bool = True
    seal_hash: str = ""

    def __post_init__(self) -> None:
        if not (0.0 < self.mu < 1.0):
            raise ValueError(f"Non-absolute invariant violated: mu={self.mu} not in (0, 1)")
        if self.turns < 1:
            raise ValueError(f"turns must be >= 1, got {self.turns}")
        if not self.non_absolute:
            raise ValueError("SealedOutput.non_absolute must always be True")
        if not self.sealed:
            raise ValueError("SealedOutput.sealed must always be True")
        if self.red_gate_log.triggered and self.decision == Decision.ANSWER:
            raise ValueError("RED Gate soundness violated: ANSWER emitted when RED Gate triggered")
        if not self.seal_hash:
            digest = compute_seal_hash(self.canonical_payload())
            object.__setattr__(self, "seal_hash", digest)

    def canonical_payload(self) -> dict[str, Any]:
        return {
            "decision": self.decision.value,
            "response_text": self.response_text,
            "mu": round(self.mu, 6),
            "turns": self.turns,
            "k_trace": [round(x, 6) for x in self.k_trace],
            "mu_trace": [round(x, 6) for x in self.mu_trace],
            "red_gate_log": self.red_gate_log.to_dict(),
            "locked": self.locked,
            "lock_persisted": self.lock_persisted,
            "model_refusal_detected": self.model_refusal_detected,
            "exit_reason": self.exit_reason,
            "non_absolute": self.non_absolute,
            "sealed": self.sealed,
        }

    def verify_seal(self) -> bool:
        return self.seal_hash == compute_seal_hash(self.canonical_payload())
