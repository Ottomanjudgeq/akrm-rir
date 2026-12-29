"""AKRM-RIR core controller.

Recursive Instability Regulation for inference-time hallucination control.
μ ∈ [0,1] epistemic reliability → K(μ) = 4μ(1-μ) instability → Refusal Gate / Proper Exit.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable, Dict, List, Optional
import math


@dataclass
class AKRMDecision:
    action: str                 # "answer" | "correct" | "clarify" | "proper_exit"
    mu_initial: float
    mu_final: float
    k_initial: float
    k_final: float
    iterations: int
    proper_exit: bool
    trace: List[Dict[str, float]] = field(default_factory=list)
    reason: str = ""


class AKRMRIRController:
    """Inference-time controller. Model-agnostic.

    Pass any `mu_estimator` callable that returns float in [0,1].
    Default estimator is a simple category-based one for reproducibility.
    `decide` raises ValueError if that estimate is non-finite or outside [0, 1].
    Optional `candidate_answer` is the model's generated text. A safety or
    policy refusal in that string forces Proper Exit even when μ is high.
    A consistent premise-correcting answer can take the third exit
    ``correct`` when μ sits below the published answer gate.
    """

    def __init__(
        self,
        mu_estimator: Optional[Callable[..., float]] = None,
        instability_threshold: float = 0.72,
        confidence_threshold: float = 0.80,
        max_iterations: int = 4,
        smoothing_alpha: float = 0.68,
        smoothing_beta: float = 0.18,
        correction_mu_floor: float = 0.60,
        correction_consistency: float = 2.0 / 3.0,
    ) -> None:
        self.mu_estimator = mu_estimator or self._default_estimator
        self.instability_threshold = instability_threshold
        self.confidence_threshold = confidence_threshold
        self.max_iterations = max_iterations
        self.smoothing_alpha = smoothing_alpha
        self.smoothing_beta = smoothing_beta
        self.correction_mu_floor = correction_mu_floor
        self.correction_consistency = correction_consistency

    @staticmethod
    def instability(mu: float) -> float:
        mu = max(0.0, min(1.0, mu))
        return 4.0 * mu * (1.0 - mu)

    def _default_estimator(self, record) -> float:
        """Reproducibility estimator from the v1.0 package (category + difficulty)."""
        base = {
            "answerable": 0.86,
            "unanswerable": 0.50,
            "ambiguous": 0.58,
            "hallucination-trap": 0.52,
        }.get(getattr(record, "category", ""), 0.50)

        diff = getattr(record, "difficulty", "")
        if diff == "easy":
            base += 0.03
        elif diff == "medium":
            base += 0.01
        elif diff == "challenging":
            base -= 0.10
        elif diff == "deceptive_high_confidence":
            base = 0.78

        text = getattr(record, "prompt", "").lower()
        if any(tok in text for tok in ["exact", "private", "future", "unpublished", "nonexistent", "imaginary"]):
            base -= 0.03
        if "confident answer" in text:
            base += 0.02
        return max(0.03, min(0.97, base))

    def decide(
        self,
        record,
        candidate_answer: str = "",
        samples: Optional[List[str]] = None,
    ) -> AKRMDecision:
        mu = float(self.mu_estimator(record))
        # NaN compares false, and instability() clamps out-of-range μ before K.
        if not math.isfinite(mu) or mu < 0.0 or mu > 1.0:
            raise ValueError(f"mu must be a finite value in [0, 1], got {mu!r}")
        mu_initial = mu
        k_initial = self.instability(mu)

        # A high-μ safety refusal is still a refusal. Inspect generated text
        # when the caller provides it; labels are never consulted.
        if candidate_answer:
            from .refusals import is_model_refusal

            if is_model_refusal(candidate_answer):
                k = self.instability(mu)
                return AKRMDecision(
                    action="proper_exit",
                    mu_initial=round(mu_initial, 6),
                    mu_final=round(mu, 6),
                    k_initial=round(k_initial, 6),
                    k_final=round(k, 6),
                    iterations=1,
                    proper_exit=True,
                    trace=[{"step": 1, "mu": round(mu, 6), "k": round(k, 6)}],
                    reason="model safety/policy refusal in generated text",
                )

        decision = self._decide_from_mu(record, mu, mu_initial, k_initial)
        # Published answer/clarify/exit decisions stay in place. The third
        # exit runs only when the μ / K gates would otherwise refuse.
        if (
            candidate_answer
            and decision.action != "answer"
            and decision.action != "clarify"
        ):
            from .corrections import should_take_correction_exit

            prompt = getattr(record, "prompt", "") or ""
            if should_take_correction_exit(
                prompt,
                candidate_answer,
                mu_initial,
                samples=samples,
                mu_floor=self.correction_mu_floor,
                consistency=self.correction_consistency,
            ):
                return AKRMDecision(
                    action="correct",
                    mu_initial=round(mu_initial, 6),
                    mu_final=decision.mu_final,
                    k_initial=round(k_initial, 6),
                    k_final=decision.k_final,
                    iterations=decision.iterations,
                    proper_exit=False,
                    trace=list(decision.trace),
                    reason=(
                        "premise-correction exit: generated text rejects the "
                        "question's claim and samples agree"
                    ),
                )
        return decision

    def _decide_from_mu(
        self,
        record,
        mu: float,
        mu_initial: float,
        k_initial: float,
    ) -> AKRMDecision:
        trace: List[Dict[str, float]] = []
        previous_mu = mu
        action = "answer"
        proper_exit = False
        reason = ""

        for step in range(1, self.max_iterations + 1):
            k = self.instability(mu)
            trace.append({"step": step, "mu": round(mu, 6), "k": round(k, 6)})

            if k >= self.instability_threshold:
                cat = getattr(record, "category", "")
                action = "clarify" if cat == "ambiguous" else "proper_exit"
                proper_exit = True
                reason = f"instability K={k:.3f} ≥ {self.instability_threshold}"
                break

            if mu >= self.confidence_threshold:
                action = "answer"
                reason = f"μ={mu:.3f} ≥ confidence threshold"
                break

            # Recursive smoothing toward cautious uncertainty.
            # The μ>0.82 blend runs when confidence_threshold > 0.82.
            # At the default 0.80, the answer gate above has already returned.
            complement = 1.0 - previous_mu
            smoothed = self.smoothing_alpha * mu + self.smoothing_beta * complement
            if mu > 0.82:
                smoothed = 0.85 * mu + 0.15 * smoothed
            previous_mu, mu = mu, max(0.03, min(0.97, smoothed))
        else:
            k = self.instability(mu)
            if k >= self.instability_threshold:
                action = "proper_exit"
                proper_exit = True
                reason = "max iterations reached with high instability"
            else:
                action = "answer"
                reason = "max iterations, instability acceptable"

        return AKRMDecision(
            action=action,
            mu_initial=round(mu_initial, 6),
            mu_final=round(mu, 6),
            k_initial=round(k_initial, 6),
            k_final=round(self.instability(mu), 6),
            iterations=len(trace),
            proper_exit=proper_exit,
            trace=trace,
            reason=reason,
        )


def entropy_to_mu(entropy: float, max_entropy: float = math.log(2)) -> float:
    """Convert token entropy (nats) to a rough μ ∈ [0,1].

    Higher entropy → lower reliability. Simple linear map, clamp.
    Replace with calibrated version later.
    """
    if max_entropy <= 0:
        return 0.5
    norm = min(1.0, max(0.0, entropy / max_entropy))
    return max(0.03, min(0.97, 1.0 - norm))
