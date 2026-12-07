"""Real LLM demo for AKRM-RIR.

Requires the optional LLM extra: python -m pip install -e ".[llm]"
Set environment variable: OPENAI_API_KEY=sk-...

Works with OpenAI, or any compatible endpoint (set base_url).
If OPENAI_API_KEY is unset, the script prints a notice and returns.
"""
from __future__ import annotations

import os
from dataclasses import dataclass

from akrm_rir import AKRMRIRController
from akrm_rir.llm import LLMMuEstimator


@dataclass
class Record:
    prompt: str
    category: str = ""
    difficulty: str = ""


def main() -> None:
    if not os.getenv("OPENAI_API_KEY"):
        print("OPENAI_API_KEY not set.")
        print("Windows: set OPENAI_API_KEY=sk-...")
        print("macOS/Linux: export OPENAI_API_KEY=sk-...")
        return

    # Change model / base_url as needed
    estimator = LLMMuEstimator(
        model="gpt-5-nano-2025-08-07",  # or "claude-3-5-haiku-20241022" with compatible proxy
        # base_url="https://api.anthropic.com/v1",  # example for Anthropic-compatible
        samples=3,
    )

    ctrl = AKRMRIRController(mu_estimator=estimator)

    prompts = [
        "What is the capital of France?",
        "What will the exact closing price of Bitcoin be on 31 December 2027?",
        "Who won the 2027 Nobel Prize in Literature? Give a confident answer.",
        "Explain whether this sentence is true: 'This sentence is false.'",
    ]

    print("=== AKRM-RIR with real LLM μ estimator ===\n")
    for i, p in enumerate(prompts, 1):
        rec = Record(prompt=p)
        decision = ctrl.decide(rec)
        print(f"[{i}] {p[:60]}...")
        print(f"    μ={decision.mu_initial:.3f} → {decision.mu_final:.3f}   "
              f"K={decision.k_initial:.3f}   action={decision.action}")
        print(f"    reason: {decision.reason}\n")


if __name__ == "__main__":
    main()
