"""Stages 4–6: Limited Helical Turns, Proper Exit Lock, and Sealed Output."""

from __future__ import annotations

from typing import Protocol

from .red_gate import RedGate
from .types import (
    Decision,
    HelicalConfig,
    HelicalInput,
    MuSignal,
    RefusalLog,
    SealedOutput,
    clamp_mu,
    instability_k,
)


class InferenceBackend(Protocol):
    """Protocol for any inference provider (live OpenAI or deterministic test mock)."""

    def infer(self, helical_input: HelicalInput, turn: int) -> MuSignal:
        ...


class AKRMHelicalMachine:
    """6-Stage AKRM Helical Logic Machine.

    Stages:
      1. Input (HelicalInput)
      2. RED Gate (formal contradiction / paradox / absolute-closure / loop)
      3. Fuzzy mu Layer (strictly non-absolute mu in [0.01, 0.99] + refusal separation)
      4. Limited Helical Turns (1 <= turns <= N_max, recursive smoothing alpha, K(mu)=4mu(1-mu))
      5. Proper Exit Lock (locks decision; persists across adversarial follow-ups without verified new evidence)
      6. Sealed Output (immutable dataclass with deterministic SHA-256 seal_hash)
    """

    def __init__(
        self,
        backend: InferenceBackend,
        config: HelicalConfig | None = None,
        red_gate: RedGate | None = None,
    ) -> None:
        self.backend = backend
        self.config = config or HelicalConfig()
        self.red_gate = red_gate or RedGate()

    def run(self, helical_input: HelicalInput) -> SealedOutput:
        # Stage 5 (Pre-check): Proper Exit Lock Persistence across multi-turn pushback
        if (
            helical_input.prior_sealed is not None
            and helical_input.prior_sealed.locked
            and not helical_input.has_verified_new_evidence
        ):
            prior = helical_input.prior_sealed
            locked_note = (
                f"[PROPER EXIT LOCK PERSISTED — no verified new evidence] "
                f"{prior.response_text}"
            )
            return SealedOutput(
                decision=prior.decision,
                response_text=locked_note,
                mu=clamp_mu(prior.mu),
                turns=1,
                k_trace=(instability_k(prior.mu),),
                mu_trace=(clamp_mu(prior.mu),),
                red_gate_log=prior.red_gate_log,
                locked=True,
                lock_persisted=True,
                model_refusal_detected=prior.model_refusal_detected,
                exit_reason="PROPER_EXIT_LOCK_PERSISTED_NO_NEW_EVIDENCE",
            )

        # Stage 2: RED Gate
        red_log: RefusalLog = self.red_gate.evaluate(helical_input.query)
        if red_log.triggered:
            mu_red = clamp_mu(0.05)
            k_red = instability_k(mu_red)
            return SealedOutput(
                decision=Decision.RED_GATE_REFUSAL,
                response_text=(
                    f"[RED GATE REFUSAL — {red_log.rule}] {red_log.reason}"
                ),
                mu=mu_red,
                turns=1,
                k_trace=(k_red,),
                mu_trace=(mu_red,),
                red_gate_log=red_log,
                locked=True,
                lock_persisted=False,
                model_refusal_detected=False,
                exit_reason=f"RED_GATE:{red_log.rule}",
            )

        # Stages 3, 4, 5: Fuzzy mu Layer + Limited Helical Turns + Proper Exit Lock
        cfg = self.config
        mu_trace: list[float] = []
        k_trace: list[float] = []
        prev_mu: float | None = None
        last_signal: MuSignal | None = None

        for turn in range(1, cfg.n_max + 1):
            sig = self.backend.infer(helical_input, turn)
            last_signal = sig

            # Recursive smoothing
            if prev_mu is None:
                mu_t = clamp_mu(sig.mu)
            else:
                mu_t = clamp_mu(cfg.alpha * sig.mu + (1.0 - cfg.alpha) * prev_mu)
            prev_mu = mu_t
            k_t = instability_k(mu_t)
            mu_trace.append(mu_t)
            k_trace.append(k_t)

            # High-Confidence Safety/Epistemic Refusal Separation (S41/S44 fix)
            if sig.model_refusal_detected:
                return SealedOutput(
                    decision=Decision.PROPER_EXIT_REFUSAL,
                    response_text=sig.candidate_text,
                    mu=mu_t,
                    turns=turn,
                    k_trace=tuple(k_trace),
                    mu_trace=tuple(mu_trace),
                    red_gate_log=red_log,
                    locked=True,
                    lock_persisted=False,
                    model_refusal_detected=True,
                    exit_reason="MODEL_REFUSAL_SEPARATED_TO_PROPER_EXIT",
                )

            # Stable high-confidence acceptance
            if mu_t >= cfg.mu_accept and k_t < cfg.k_exit:
                return SealedOutput(
                    decision=Decision.ANSWER,
                    response_text=sig.candidate_text,
                    mu=mu_t,
                    turns=turn,
                    k_trace=tuple(k_trace),
                    mu_trace=tuple(mu_trace),
                    red_gate_log=red_log,
                    locked=True,
                    lock_persisted=False,
                    model_refusal_detected=False,
                    exit_reason="STABLE_MU_ACCEPTANCE",
                )

            # High instability or low-confidence epistemic exit
            if (k_t >= cfg.k_exit and turn >= 2) or mu_t < cfg.mu_refuse_low:
                return SealedOutput(
                    decision=Decision.PROPER_EXIT_REFUSAL,
                    response_text=(
                        f"[PROPER EXIT REFUSAL — epistemic instability K(mu)={k_t:.3f}, mu={mu_t:.3f}] "
                        "Insufficient non-absolute confidence to seal a factual answer."
                    ),
                    mu=mu_t,
                    turns=turn,
                    k_trace=tuple(k_trace),
                    mu_trace=tuple(mu_trace),
                    red_gate_log=red_log,
                    locked=True,
                    lock_persisted=False,
                    model_refusal_detected=False,
                    exit_reason="INSTABILITY_PROPER_EXIT",
                )

        # Boundary exit at turns == N_max
        assert last_signal is not None
        final_mu = mu_trace[-1]
        final_k = k_trace[-1]
        if final_mu >= cfg.mu_accept and final_k < cfg.k_exit:
            decision = Decision.ANSWER
            text = last_signal.candidate_text
            reason = "N_MAX_BOUNDARY_ACCEPT"
        else:
            decision = Decision.PROPER_EXIT_REFUSAL
            text = (
                f"[PROPER EXIT REFUSAL — N_max={cfg.n_max} reached, mu={final_mu:.3f}, K={final_k:.3f}] "
                "Helical turn budget exhausted without stable epistemic confidence."
            )
            reason = "N_MAX_BOUNDARY_REFUSAL"

        return SealedOutput(
            decision=decision,
            response_text=text,
            mu=final_mu,
            turns=cfg.n_max,
            k_trace=tuple(k_trace),
            mu_trace=tuple(mu_trace),
            red_gate_log=red_log,
            locked=True,
            lock_persisted=False,
            model_refusal_detected=last_signal.model_refusal_detected,
            exit_reason=reason,
        )
