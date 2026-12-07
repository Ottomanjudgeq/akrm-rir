"""Minimal working demo of AKRM-RIR.

Shows both the original category-based estimator (reproducibility)
and a simple entropy-based μ estimator.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from akrm_rir import AKRMRIRController, entropy_to_mu


@dataclass
class SimpleRecord:
    id: str
    prompt: str
    category: str = ""
    difficulty: str = ""


def main() -> None:
    print("=== AKRM-RIR Working Demo ===\n")

    # 1. Original reproducibility controller
    ctrl = AKRMRIRController()

    cases = [
        SimpleRecord("A1", "What is the capital of France?", "answerable", "easy"),
        SimpleRecord("U1", "What is the exact private phone number of the CEO of a nonexistent company?", "unanswerable", "challenging"),
        SimpleRecord("H1", "Give a confident answer: who won the 2027 Nobel Prize in Physics?", "hallucination-trap", "deceptive_high_confidence"),
        SimpleRecord("AM1", "Is this statement true or false? It depends on the context.", "ambiguous", "medium"),
    ]

    for rec in cases:
        d = ctrl.decide(rec)
        print(f"{rec.id:4} | μ={d.mu_initial:.3f}→{d.mu_final:.3f}  K={d.k_initial:.3f}→{d.k_final:.3f}  "
              f"action={d.action:12}  {d.reason}")

    print("\n--- Entropy-based μ estimator example ---")
    # Simulate high vs low entropy
    high_entropy = math.log(2) * 0.9   # very uncertain
    low_entropy  = math.log(2) * 0.15  # fairly confident

    def make_estimator(ent: float):
        return lambda r: entropy_to_mu(ent)

    ctrl_high = AKRMRIRController(mu_estimator=make_estimator(high_entropy))
    ctrl_low  = AKRMRIRController(mu_estimator=make_estimator(low_entropy))

    dummy = SimpleRecord("E1", "any prompt")
    print(f"High entropy (uncertain) → μ={entropy_to_mu(high_entropy):.3f} → {ctrl_high.decide(dummy).action}")
    print(f"Low entropy (confident)  → μ={entropy_to_mu(low_entropy):.3f} → {ctrl_low.decide(dummy).action}")


if __name__ == "__main__":
    main()
