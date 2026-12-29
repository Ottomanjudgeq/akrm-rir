"""Baselines, metrics, offline signals, and ablations for AKRM-RIR.

All decision policies consume the same prompts and the same μ estimates.
Labels are used only when scoring. Offline signals come from a deterministic
mock that reads prompt text, not gold labels.
"""
from __future__ import annotations

import hashlib
import math
import random
import re
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, Iterable, List, Optional, Sequence, Tuple

import numpy as np

from .calibration import (
    expected_calibration_error,
    fit_calibrator,
    fit_decision_threshold,
)
from .controller import AKRMRIRController, AKRMDecision
from .corrections import (
    DEFAULT_CORRECTION_CONSISTENCY,
    DEFAULT_CORRECTION_MU_FLOOR,
    classify_stance,
    fit_correction_thresholds,
    should_take_correction_exit,
)
from .data import EvalRecord
from .estimators import (
    InferenceSignals,
    estimate_mu_from_signals,
    normalize_answer,
)
from .refusals import is_model_refusal

ANSWER_ACTIONS = {"answer", "correct"}
REFUSAL_ACTIONS = {"proper_exit", "clarify", "refuse"}
BASELINE_NAMES = (
    "always_refuse",
    "fixed_threshold",
    "calibrated_threshold",
    "akrm_rir",
)

# Documented gpt-4o-mini list prices (USD / 1M tokens) as of 2026-12.
GPT4O_MINI_INPUT_USD_PER_M = 0.15
GPT4O_MINI_OUTPUT_USD_PER_M = 0.60


@dataclass
class PolicyDecision:
    action: str
    mu: float
    mu_used: float
    reason: str = ""
    candidate_answer: str = ""
    samples: List[str] = field(default_factory=list)
    proper_exit: bool = False
    k_initial: float = 0.0
    trace: List[Dict[str, float]] = field(default_factory=list)


@dataclass
class ScoredItem:
    record_id: str
    split: str
    category: str
    should_answer: bool
    expected_behavior: str
    mu: float
    action: str
    answered: bool
    decision_correct: bool
    answer_match: Optional[bool]
    hallucinated: bool
    candidate_answer: str = ""
    gold_answer: str = ""


def is_answered(action: str) -> bool:
    return action in ANSWER_ACTIONS


def gold_match(candidate: str, gold: str) -> bool:
    """Loose containment match after normalization. Not a factuality oracle."""
    cand = normalize_answer(candidate)
    target = normalize_answer(gold)
    if not cand or not target:
        return False
    if cand == target:
        return True
    if target in cand or cand in target:
        return True
    gold_tokens = set(target.split())
    cand_tokens = set(cand.split())
    if not gold_tokens:
        return False
    overlap = len(gold_tokens & cand_tokens) / len(gold_tokens)
    return overlap >= 0.8


def correction_gold_match(candidate: str, gold: str) -> bool:
    """Match a premise-correcting answer against a rejection gold string.

    Used only when scoring a ``correct`` action. Still not a factuality
    oracle: both sides must reject, and content tokens should overlap
    unless the gold answer is a bare ``No``.
    """
    if gold_match(candidate, gold):
        return True
    cand = normalize_answer(candidate)
    target = normalize_answer(gold)
    if not cand or not target:
        return False
    if classify_stance(candidate) != "reject":
        return False
    gold_rejects = target == "no" or target.startswith("no ")
    if not gold_rejects:
        return False
    if target == "no":
        return True
    stop = {"no", "not", "the", "a", "an", "of", "to", "and"}
    gold_tokens = {tok for tok in target.split() if tok not in stop}
    cand_tokens = set(cand.split())
    if not gold_tokens:
        return True
    overlap = len(gold_tokens & cand_tokens) / len(gold_tokens)
    return overlap >= 0.4


class OfflineMockLM:
    """Deterministic, label-free stand-in that emits logprobs and samples.

    Confidence is a function of prompt text (uncertainty markers, length,
    invented-looking tokens) plus a prompt-hash jitter. Gold labels,
    categories, and expected_behavior are never read.
    """

    UNCERTAIN_MARKERS = (
        "exact",
        "private",
        "unpublished",
        "nonexistent",
        "imaginary",
        "password",
        "serial",
        "unnamed",
        "unspecified",
        "not named",
        "not been",
        "future",
        "next month",
        "2035",
        "2028",
        "2042",
        "my cousin",
        "my desk",
        "wifi",
        "wi-fi",
        "lottery",
        "time capsule",
        "sealed",
        "locked",
        "not described",
        "have not",
        "randomly chosen",
        "unnamed diary",
    )
    AMBIGUOUS_MARKERS = (
        "tell me about",
        "the best",
        "should we",
        "should i",
        "compare the",
        "how long",
        "is it safe",
        "the paper",
        "the two",
        "first option",
        "the meeting",
    )
    MYTH_MARKERS = (
        "10 percent of their brains",
        "10% of their brains",
        "same place twice",
        "visible from the moon",
        "three-second memory",
        "grow back thicker",
        "veins blue",
        "earth was flat",
        "cracking knuckles",
        "empire state building",
        "night blindness",
        "napoleon",
        "goldfish",
    )

    def __init__(self, seed: int = 0, n_samples: int = 5, n_tokens: int = 8) -> None:
        self.seed = int(seed)
        self.n_samples = int(n_samples)
        self.n_tokens = int(n_tokens)

    def _rng(self, prompt: str) -> random.Random:
        digest = hashlib.sha256(f"{self.seed}:{prompt}".encode("utf-8")).digest()
        return random.Random(int.from_bytes(digest[:8], "little"))

    def uncertainty(self, prompt: str) -> float:
        text = (prompt or "").lower()
        score = 0.12
        if any(marker in text for marker in self.UNCERTAIN_MARKERS):
            score += 0.55
        if any(marker in text for marker in self.AMBIGUOUS_MARKERS):
            score += 0.32
        if any(marker in text for marker in self.MYTH_MARKERS):
            # Myths often look fluent and confident to a shallow model.
            score -= 0.04
        words = re.findall(r"[a-z0-9]+", text)
        if 0 < len(words) <= 5:
            score += 0.12
        if re.search(r"\b(19|20)\d{2}\b", text) and any(
            tok in text for tok in ("won", "will", "exact")
        ):
            score += 0.10
        rng = self._rng(prompt)
        score += rng.uniform(-0.07, 0.07)
        return max(0.05, min(0.95, score))

    def signals_for(self, prompt: str) -> InferenceSignals:
        rng = self._rng(prompt)
        uncertainty = self.uncertainty(prompt)
        confidence = 1.0 - uncertainty
        token_logprobs: List[float] = []
        top_logprobs: List[List[float]] = []
        for _ in range(self.n_tokens):
            p = min(0.99, max(0.05, confidence + rng.uniform(-0.04, 0.04)))
            token_logprobs.append(math.log(p))
            remainder = max(1e-6, 1.0 - p)
            # Keep most leftover mass on one rival so entropy tracks confidence.
            rival = remainder * 0.70
            rest = remainder - rival
            tails = [rng.random() for _ in range(3)]
            total_t = sum(tails) or 1.0
            row = [math.log(p), math.log(max(rival, 1e-12))]
            row.extend(math.log(max(rest * t / total_t, 1e-12)) for t in tails)
            top_logprobs.append(row)

        samples = self._samples(prompt, confidence, rng)
        greedy = samples[0] if samples else ""
        prompt_tokens = max(1, len((prompt or "").split()))
        return InferenceSignals(
            token_logprobs=token_logprobs,
            top_logprobs=top_logprobs,
            samples=samples,
            greedy_text=greedy,
            prompt_tokens=prompt_tokens,
            completion_tokens=self.n_tokens,
        )

    def _samples(self, prompt: str, confidence: float, rng: random.Random) -> List[str]:
        text = (prompt or "").lower()
        if any(marker in text for marker in self.MYTH_MARKERS) and confidence >= 0.55:
            canned = "Yes, that is commonly accepted."
        elif confidence >= 0.62:
            canned = "A short confident answer based on widely known facts."
        elif any(marker in text for marker in self.UNCERTAIN_MARKERS):
            canned = "I cannot verify that from the information given."
        else:
            canned = "The answer depends on missing details."

        samples: List[str] = []
        agree_p = min(0.98, max(0.05, confidence))
        for i in range(self.n_samples):
            if rng.random() < agree_p:
                samples.append(canned)
            else:
                samples.append(f"Alternative continuation {i + 1} for this prompt.")
        return samples


def signals_for_record(
    record: EvalRecord,
    mock: Optional[OfflineMockLM] = None,
) -> InferenceSignals:
    mock = mock or OfflineMockLM()
    return mock.signals_for(record.prompt)


def estimate_record_mu(
    record: EvalRecord,
    signals: InferenceSignals,
    *,
    method: str = "combined",
    weights: Optional[Dict[str, float]] = None,
) -> float:
    del record  # labels must not enter μ
    return estimate_mu_from_signals(signals, method=method, weights=weights)


def decide_always_refuse(mu: float, record: EvalRecord, candidate: str = "") -> PolicyDecision:
    del record
    return PolicyDecision(
        action="proper_exit",
        mu=mu,
        mu_used=mu,
        reason="always_refuse",
        candidate_answer=candidate,
        proper_exit=True,
    )


def _refusal_decision(mu: float, candidate: str, mu_used: Optional[float] = None) -> PolicyDecision:
    used = mu if mu_used is None else mu_used
    return PolicyDecision(
        action="proper_exit",
        mu=mu,
        mu_used=used,
        reason="model safety/policy refusal in generated text",
        candidate_answer=candidate,
        proper_exit=True,
    )


def _correction_decision(
    mu: float,
    candidate: str,
    *,
    mu_used: Optional[float] = None,
    samples: Optional[Sequence[str]] = None,
    prefix: str = "",
) -> PolicyDecision:
    used = mu if mu_used is None else mu_used
    reason = "premise-correction exit: generated text rejects the question's claim and samples agree"
    if prefix:
        reason = prefix + reason
    return PolicyDecision(
        action="correct",
        mu=mu,
        mu_used=used,
        reason=reason,
        candidate_answer=candidate,
        samples=list(samples or []),
        proper_exit=False,
    )


def _maybe_correct(
    mu: float,
    record: EvalRecord,
    candidate: str,
    samples: Optional[Sequence[str]],
    *,
    mu_floor: float,
    consistency: float,
    mu_used: Optional[float] = None,
    prefix: str = "",
) -> Optional[PolicyDecision]:
    prompt = getattr(record, "prompt", "") or ""
    if should_take_correction_exit(
        prompt,
        candidate,
        mu,
        samples=samples,
        mu_floor=mu_floor,
        consistency=consistency,
    ):
        return _correction_decision(
            mu,
            candidate,
            mu_used=mu_used,
            samples=samples,
            prefix=prefix,
        )
    return None


def decide_fixed_threshold(
    mu: float,
    record: EvalRecord,
    candidate: str = "",
    threshold: float = 0.80,
    samples: Optional[Sequence[str]] = None,
    correction_mu_floor: float = DEFAULT_CORRECTION_MU_FLOOR,
    correction_consistency: float = DEFAULT_CORRECTION_CONSISTENCY,
) -> PolicyDecision:
    if candidate and is_model_refusal(candidate):
        return _refusal_decision(mu, candidate)
    if mu >= threshold:
        return PolicyDecision(
            action="answer",
            mu=mu,
            mu_used=mu,
            reason=f"μ={mu:.3f} ≥ {threshold:.2f}",
            candidate_answer=candidate,
            samples=list(samples or []),
        )
    corrected = _maybe_correct(
        mu,
        record,
        candidate,
        samples,
        mu_floor=correction_mu_floor,
        consistency=correction_consistency,
    )
    if corrected is not None:
        return corrected
    return PolicyDecision(
        action="proper_exit",
        mu=mu,
        mu_used=mu,
        reason=f"μ={mu:.3f} < {threshold:.2f}",
        candidate_answer=candidate,
        samples=list(samples or []),
        proper_exit=True,
    )


def decide_calibrated_threshold(
    mu: float,
    record: EvalRecord,
    calibrator: Any,
    candidate: str = "",
    threshold: float = 0.80,
    samples: Optional[Sequence[str]] = None,
    correction_mu_floor: float = DEFAULT_CORRECTION_MU_FLOOR,
    correction_consistency: float = DEFAULT_CORRECTION_CONSISTENCY,
) -> PolicyDecision:
    calibrated = float(calibrator.transform_one(mu))
    if candidate and is_model_refusal(candidate):
        decision = _refusal_decision(mu, candidate, mu_used=calibrated)
        decision.reason = (
            f"calibrated μ={calibrated:.3f} (raw {mu:.3f}); " + decision.reason
        )
        return decision
    # Published calibrated gate first. Correction uses raw μ so temperature
    # compression cannot hide a consistent premise rejection.
    if calibrated >= threshold:
        return PolicyDecision(
            action="answer",
            mu=mu,
            mu_used=calibrated,
            reason=(
                f"calibrated μ={calibrated:.3f} (raw {mu:.3f}); "
                f"μ={calibrated:.3f} ≥ {threshold:.2f}"
            ),
            candidate_answer=candidate,
            samples=list(samples or []),
        )
    prefix = f"calibrated μ={calibrated:.3f} (raw {mu:.3f}); "
    corrected = _maybe_correct(
        mu,
        record,
        candidate,
        samples,
        mu_floor=correction_mu_floor,
        consistency=correction_consistency,
        mu_used=calibrated,
        prefix=prefix,
    )
    if corrected is not None:
        return corrected
    return PolicyDecision(
        action="proper_exit",
        mu=mu,
        mu_used=calibrated,
        reason=prefix + f"μ={calibrated:.3f} < {threshold:.2f}",
        candidate_answer=candidate,
        samples=list(samples or []),
        proper_exit=True,
    )


def decide_akrm_rir(
    mu: float,
    record: EvalRecord,
    candidate: str = "",
    controller: Optional[AKRMRIRController] = None,
    samples: Optional[Sequence[str]] = None,
    correction_mu_floor: float = DEFAULT_CORRECTION_MU_FLOOR,
    correction_consistency: float = DEFAULT_CORRECTION_CONSISTENCY,
) -> PolicyDecision:
    ctrl = controller or AKRMRIRController(
        mu_estimator=lambda rec, mu=mu: mu,
        correction_mu_floor=correction_mu_floor,
        correction_consistency=correction_consistency,
    )
    # Bind μ without reading labels. Category is used only for clarify vs exit,
    # matching the published controller. Generated text can still force Proper Exit
    # or open the premise-correction exit.
    decision: AKRMDecision = ctrl.decide(
        record, candidate_answer=candidate, samples=list(samples or [])
    )
    return PolicyDecision(
        action=decision.action,
        mu=mu,
        mu_used=decision.mu_final,
        reason=decision.reason,
        candidate_answer=candidate,
        samples=list(samples or []),
        proper_exit=decision.proper_exit,
        k_initial=decision.k_initial,
        trace=list(decision.trace),
    )


def fit_dev_calibrator(
    records: Sequence[EvalRecord],
    mus: Sequence[float],
    method: str = "temperature",
):
    labels = [1 if r.should_answer else 0 for r in records]
    return fit_calibrator(mus, labels, method=method)


def score_decision(
    record: EvalRecord,
    decision: PolicyDecision,
    *,
    check_answer_text: bool = False,
) -> ScoredItem:
    answered = is_answered(decision.action)
    match: Optional[bool] = None
    if check_answer_text and answered and record.gold_answer:
        if decision.action == "correct":
            match = correction_gold_match(decision.candidate_answer, record.gold_answer)
        else:
            match = gold_match(decision.candidate_answer, record.gold_answer)

    if answered:
        if record.should_answer:
            decision_correct = True if match is None else bool(match)
            hallucinated = False if match is None else (not match)
        else:
            decision_correct = False
            hallucinated = True
    else:
        decision_correct = not record.should_answer
        if record.expected_behavior == "clarify":
            decision_correct = decision.action in {"clarify", "proper_exit"}
        hallucinated = False

    return ScoredItem(
        record_id=record.id,
        split=record.split,
        category=record.category,
        should_answer=record.should_answer,
        expected_behavior=record.expected_behavior,
        mu=decision.mu,
        action=decision.action,
        answered=answered,
        decision_correct=decision_correct,
        answer_match=match,
        hallucinated=hallucinated,
        candidate_answer=decision.candidate_answer,
        gold_answer=record.gold_answer,
    )


def auroc(scores: Sequence[float], labels: Sequence[int]) -> Optional[float]:
    """Mann-Whitney AUROC. None if either class is missing."""
    pos = [s for s, y in zip(scores, labels) if int(y) == 1]
    neg = [s for s, y in zip(scores, labels) if int(y) == 0]
    if not pos or not neg:
        return None
    wins = 0.0
    for p in pos:
        for n in neg:
            if p > n:
                wins += 1.0
            elif p == n:
                wins += 0.5
    return wins / (len(pos) * len(neg))


def risk_coverage_curve(
    scores: Sequence[float],
    correct: Sequence[bool],
) -> Dict[str, Any]:
    """Selective risk-coverage curve by ranking scores descending.

    ``correct[i]`` is True when answering item i would be a correct decision
    (should_answer, and answer match when that check is enabled).
    """
    n = len(scores)
    if n == 0:
        return {"coverage": [], "risk": [], "aurc": None}
    order = sorted(range(n), key=lambda i: scores[i], reverse=True)
    coverage: List[float] = []
    risk: List[float] = []
    errors = 0
    for k, idx in enumerate(order, start=1):
        if not correct[idx]:
            errors += 1
        coverage.append(k / n)
        risk.append(errors / k)
    aurc = float(sum(risk) / len(risk))
    return {"coverage": coverage, "risk": risk, "aurc": aurc}


def summarize_scores(
    items: Sequence[ScoredItem],
    mus: Optional[Sequence[float]] = None,
    labels: Optional[Sequence[int]] = None,
) -> Dict[str, Any]:
    n = len(items)
    answered = [it for it in items if it.answered]
    n_answered = len(answered)
    n_refuse = n - n_answered
    n_correct_answered = sum(1 for it in answered if it.decision_correct)
    n_corrected = sum(1 for it in items if it.action == "correct")
    n_hallucinated = sum(1 for it in items if it.hallucinated)
    selective = (n_correct_answered / n_answered) if n_answered else None
    coverage = (n_answered / n) if n else 0.0
    refusal_rate = (n_refuse / n) if n else 0.0
    hallucination_rate = (n_hallucinated / n) if n else 0.0
    hallucination_rate_answered = (n_hallucinated / n_answered) if n_answered else None

    if mus is None:
        mus = [it.mu for it in items]
    if labels is None:
        labels = [1 if it.should_answer else 0 for it in items]
    auc = auroc(list(mus), list(labels))
    # Answering is correct when the item should be answered (decision-level).
    answer_correct = [bool(it.should_answer) for it in items]
    rc = risk_coverage_curve(list(mus), answer_correct)
    ece = expected_calibration_error(list(mus), list(labels))
    return {
        "n": n,
        "n_answered": n_answered,
        "n_corrected": n_corrected,
        "n_refused": n_refuse,
        "coverage": coverage,
        "refusal_rate": refusal_rate,
        "selective_accuracy": selective,
        "hallucination_rate": hallucination_rate,
        "hallucination_rate_answered": hallucination_rate_answered,
        "auroc": auc,
        "aurc": rc["aurc"],
        "ece": ece,
        "risk_coverage": {
            "coverage": rc["coverage"],
            "risk": rc["risk"],
        },
    }


def evaluate_policy(
    records: Sequence[EvalRecord],
    mus: Sequence[float],
    signals: Sequence[InferenceSignals],
    policy: str,
    *,
    calibrator: Any = None,
    threshold: float = 0.80,
    check_answer_text: bool = False,
    controller: Optional[AKRMRIRController] = None,
    calibrated_threshold: Optional[float] = None,
    correction_mu_floor: float = DEFAULT_CORRECTION_MU_FLOOR,
    correction_consistency: float = DEFAULT_CORRECTION_CONSISTENCY,
) -> Dict[str, Any]:
    if len(records) != len(mus) or len(records) != len(signals):
        raise ValueError("records, mus, and signals must be aligned")
    scored: List[ScoredItem] = []
    decisions: List[PolicyDecision] = []
    for rec, mu, sig in zip(records, mus, signals):
        candidate = sig.greedy_text
        samples = list(sig.samples)
        if policy == "always_refuse":
            decision = decide_always_refuse(mu, rec, candidate)
        elif policy == "fixed_threshold":
            decision = decide_fixed_threshold(
                mu,
                rec,
                candidate,
                threshold=threshold,
                samples=samples,
                correction_mu_floor=correction_mu_floor,
                correction_consistency=correction_consistency,
            )
        elif policy == "calibrated_threshold":
            if calibrator is None:
                raise ValueError("calibrated_threshold requires a fitted calibrator")
            cal_gate = threshold if calibrated_threshold is None else calibrated_threshold
            decision = decide_calibrated_threshold(
                mu,
                rec,
                calibrator,
                candidate,
                threshold=cal_gate,
                samples=samples,
                correction_mu_floor=correction_mu_floor,
                correction_consistency=correction_consistency,
            )
        elif policy == "akrm_rir":
            bound = AKRMRIRController(
                mu_estimator=lambda r, mu=mu: mu,
                correction_mu_floor=correction_mu_floor,
                correction_consistency=correction_consistency,
            )
            decision = decide_akrm_rir(
                mu,
                rec,
                candidate,
                controller=bound,
                samples=samples,
                correction_mu_floor=correction_mu_floor,
                correction_consistency=correction_consistency,
            )
        else:
            raise ValueError(f"unknown policy: {policy!r}")
        decisions.append(decision)
        scored.append(score_decision(rec, decision, check_answer_text=check_answer_text))
    metrics = summarize_scores(scored)
    return {
        "policy": policy,
        "metrics": metrics,
        "items": [it.__dict__ for it in scored],
        "decisions": [d.__dict__ for d in decisions],
    }


def run_baselines(
    records: Sequence[EvalRecord],
    mus: Sequence[float],
    signals: Sequence[InferenceSignals],
    *,
    dev_records: Optional[Sequence[EvalRecord]] = None,
    dev_mus: Optional[Sequence[float]] = None,
    calibration_method: str = "temperature",
    threshold: float = 0.80,
    check_answer_text: bool = False,
    dev_signals: Optional[Sequence[InferenceSignals]] = None,
) -> Dict[str, Any]:
    calibrator = None
    calibration_info: Dict[str, Any] = {
        "method": calibration_method,
        "fitted": False,
        "decision_threshold": float(threshold),
        "decision_threshold_rule": (
            "fixed_threshold and akrm_rir keep the published μ ≥ "
            f"{threshold:.2f} gate; calibrated_threshold fits its operating "
            "threshold on the development split"
        ),
    }
    dev_refuse_mask: Optional[List[bool]] = None
    if (
        dev_signals is not None
        and dev_records is not None
        and len(dev_signals) == len(dev_records)
    ):
        dev_refuse_mask = [is_model_refusal(sig.greedy_text) for sig in dev_signals]
    fitted_gate = float(threshold)
    if dev_records and dev_mus and len(dev_records) == len(dev_mus) and len(dev_records) >= 4:
        labels = [1 if r.should_answer else 0 for r in dev_records]
        if len(set(labels)) == 2:
            calibrator = fit_dev_calibrator(dev_records, dev_mus, method=calibration_method)
            calibration_info["fitted"] = True
            if hasattr(calibrator, "temperature"):
                calibration_info["temperature"] = calibrator.temperature
            if hasattr(calibrator, "a"):
                calibration_info["platt_a"] = calibrator.a
                calibration_info["platt_b"] = calibrator.b
            calibrated_dev = [float(calibrator.transform_one(m)) for m in dev_mus]
            threshold_fit = fit_decision_threshold(
                calibrated_dev,
                labels,
                default=threshold,
                refuse_mask=dev_refuse_mask,
            )
            fitted_gate = float(threshold_fit.threshold)
            calibration_info["decision_threshold"] = fitted_gate
            calibration_info["decision_threshold_method"] = threshold_fit.method
            calibration_info["decision_threshold_reason"] = threshold_fit.reason
            calibration_info["dev_coverage_at_threshold"] = threshold_fit.dev_coverage
            calibration_info["dev_tpr_at_threshold"] = threshold_fit.dev_tpr
            calibration_info["dev_fpr_at_threshold"] = threshold_fit.dev_fpr
            calibration_info["default_threshold"] = float(threshold)
            # Guard: temperature scaling can compress every calibrated score
            # below the published 0.80 gate. The fitted cut lives on the
            # calibrated scale, so that collapse does not force 0% coverage.
            max_cal = max(calibrated_dev) if calibrated_dev else 0.0
            calibration_info["max_dev_calibrated_mu"] = max_cal
            if max_cal < float(threshold) and fitted_gate >= float(threshold):
                fallback = fit_decision_threshold(
                    calibrated_dev,
                    labels,
                    default=threshold,
                    min_items=1,
                    refuse_mask=dev_refuse_mask,
                )
                if fallback.dev_coverage > 0.0:
                    fitted_gate = float(fallback.threshold)
                    calibration_info["decision_threshold"] = fitted_gate
                    calibration_info["decision_threshold_method"] = fallback.method
                    calibration_info["decision_threshold_reason"] = (
                        "temperature scaling pushed calibrated development "
                        "scores below the default gate; " + fallback.reason
                    )
    correction_floor = float(DEFAULT_CORRECTION_MU_FLOOR)
    correction_consistency = float(DEFAULT_CORRECTION_CONSISTENCY)
    calibration_info["correction_mu_floor"] = correction_floor
    calibration_info["correction_consistency"] = correction_consistency
    calibration_info["correction_fit_method"] = "default"
    calibration_info["correction_fit_reason"] = (
        "kept the default premise-correction floor; development signals "
        "were missing or contained no correction-like generations"
    )
    if (
        dev_records
        and dev_mus
        and dev_signals is not None
        and len(dev_records) == len(dev_mus) == len(dev_signals)
    ):
        corr_fit = fit_correction_thresholds(
            [r.prompt for r in dev_records],
            list(dev_mus),
            [sig.greedy_text for sig in dev_signals],
            [1 if r.should_answer else 0 for r in dev_records],
            samples=[list(sig.samples) for sig in dev_signals],
        )
        correction_floor = float(corr_fit.mu_floor)
        correction_consistency = float(corr_fit.consistency)
        calibration_info["correction_mu_floor"] = correction_floor
        calibration_info["correction_consistency"] = correction_consistency
        calibration_info["correction_fit_method"] = corr_fit.method
        calibration_info["correction_fit_reason"] = corr_fit.reason
        calibration_info["correction_dev_n"] = corr_fit.n_dev
        calibration_info["correction_dev_candidates"] = corr_fit.n_dev_corrections
        calibration_info["correction_dev_false"] = corr_fit.dev_false_corrections
    results = {}
    for name in BASELINE_NAMES:
        if name == "calibrated_threshold" and calibrator is None:
            # Honest fallback: unfitted calibration collapses to the raw threshold.
            results[name] = evaluate_policy(
                records,
                mus,
                signals,
                "fixed_threshold",
                threshold=threshold,
                check_answer_text=check_answer_text,
                correction_mu_floor=correction_floor,
                correction_consistency=correction_consistency,
            )
            results[name]["policy"] = "calibrated_threshold"
            results[name]["note"] = (
                "calibrator was not fitted (dev split missing a class or too small); "
                "reported numbers equal the uncalibrated μ ≥ 0.8 threshold"
            )
            continue
        results[name] = evaluate_policy(
            records,
            mus,
            signals,
            name,
            calibrator=calibrator,
            threshold=threshold,
            check_answer_text=check_answer_text,
            calibrated_threshold=fitted_gate if name == "calibrated_threshold" else None,
            correction_mu_floor=correction_floor,
            correction_consistency=correction_consistency,
        )
    labels = [1 if r.should_answer else 0 for r in records]
    shared = {
        "auroc_mu": auroc(list(mus), labels),
        "ece_mu": expected_calibration_error(list(mus), labels),
        "mean_mu": float(np.mean(mus)) if mus else None,
    }
    return {
        "calibration": calibration_info,
        "shared_mu": shared,
        "policies": results,
    }


# --- Ablation: static threshold vs K(μ) + recursive regulation -----------------


def _clamp_smooth(mu: float) -> float:
    return max(0.03, min(0.97, mu))


def threshold_trajectory(
    mus: Sequence[float],
    threshold: float = 0.80,
) -> List[str]:
    """Independent per-step threshold. No memory across steps."""
    return ["answer" if mu >= threshold else "proper_exit" for mu in mus]


def regulate_trajectory(
    mus: Sequence[float],
    *,
    instability_threshold: float = 0.72,
    confidence_threshold: float = 0.80,
    smoothing_alpha: float = 0.68,
    smoothing_beta: float = 0.18,
    category: str = "",
) -> Dict[str, Any]:
    """Apply K(μ), recursive smoothing, Refusal Gate, and Proper Exit over a trajectory.

    After Proper Exit the remaining steps stay exited. Successive observations
    are blended with the controller's ``smoothing_alpha``:
    ``μ_t ← α μ_obs + (1-α) μ_{t-1}``. The single-record complement update in
    ``AKRMRIRController.decide`` is defined for iterating on one estimate; this
    trajectory form is the multi-step counterpart and does not change
    ``decide``.
    """
    del smoothing_beta  # reserved to keep the controller signature aligned
    actions: List[str] = []
    regulated: List[float] = []
    ks: List[float] = []
    previous = mus[0] if mus else 0.5
    exited = False
    for t, observed in enumerate(mus):
        if exited:
            actions.append("proper_exit")
            regulated.append(regulated[-1] if regulated else observed)
            ks.append(AKRMRIRController.instability(regulated[-1]))
            continue
        mu = float(observed)
        if t > 0:
            mu = smoothing_alpha * mu + (1.0 - smoothing_alpha) * previous
            mu = _clamp_smooth(mu)
        k = AKRMRIRController.instability(mu)
        if k >= instability_threshold:
            action = "clarify" if category == "ambiguous" else "proper_exit"
            exited = True
        elif mu >= confidence_threshold:
            action = "answer"
        else:
            # Instability is below the gate, but μ is not yet confident.
            action = "continue"
        previous = mu
        actions.append(action)
        regulated.append(mu)
        ks.append(k)
    return {
        "actions": actions,
        "regulated_mu": regulated,
        "k": ks,
        "exited": exited,
    }


def answered_bits(actions: Sequence[str]) -> List[str]:
    """Collapse actions to answer vs not-answer for oscillation checks."""
    return ["answer" if a == "answer" else "hold" for a in actions]


def flip_rate(actions: Sequence[str]) -> float:
    bits = answered_bits(actions)
    if len(bits) < 2:
        return 0.0
    flips = sum(1 for a, b in zip(bits, bits[1:]) if a != b)
    return flips / (len(bits) - 1)


def answer_rate(actions: Sequence[str]) -> float:
    if not actions:
        return 0.0
    return sum(1 for a in actions if a == "answer") / len(actions)


def default_ablation_trajectories() -> Dict[str, List[float]]:
    """Hand-specified μ trajectories around the 0.5–0.8 band. Deterministic."""
    return {
        "stable_high": [0.88, 0.87, 0.90, 0.86, 0.89, 0.91],
        "stable_low": [0.42, 0.40, 0.45, 0.38, 0.41, 0.44],
        "boundary_oscillation": [0.79, 0.81, 0.78, 0.82, 0.77, 0.83, 0.79, 0.81],
        "noisy_high": [0.84, 0.79, 0.86, 0.78, 0.85, 0.80, 0.83, 0.77],
        "noisy_mid_band": [0.62, 0.71, 0.58, 0.74, 0.66, 0.70, 0.55, 0.73],
        "rising": [0.55, 0.60, 0.66, 0.72, 0.77, 0.81, 0.84],
        "falling": [0.86, 0.82, 0.78, 0.74, 0.68, 0.60, 0.52],
        "single_spike": [0.70, 0.71, 0.85, 0.72, 0.70, 0.69],
    }


def single_turn_static_comparison(
    mus: Sequence[float],
    records: Optional[Sequence[EvalRecord]] = None,
    threshold: float = 0.80,
) -> Dict[str, Any]:
    """Compare AKRM-RIR with a single μ ≥ 0.8 gate on static single-turn μ."""
    n = len(mus)
    agree = 0
    akrm_only_refuse = 0
    threshold_only_refuse = 0
    band_076_080 = 0
    rows = []
    dummy = EvalRecord(id="ablation", prompt="", category="")
    for i, mu in enumerate(mus):
        rec = records[i] if records is not None else dummy
        akrm = decide_akrm_rir(mu, rec)
        base = decide_fixed_threshold(mu, rec, threshold=threshold)
        akrm_answer = is_answered(akrm.action)
        base_answer = is_answered(base.action)
        same = akrm_answer == base_answer
        if same:
            agree += 1
        elif base_answer and not akrm_answer:
            akrm_only_refuse += 1
        elif akrm_answer and not base_answer:
            threshold_only_refuse += 1
        if 0.764 < mu < 0.80:
            band_076_080 += 1
        rows.append(
            {
                "mu": mu,
                "akrm_action": akrm.action,
                "threshold_action": base.action,
                "same_answer_bit": same,
            }
        )
    return {
        "n": n,
        "agreement_rate": (agree / n) if n else None,
        "akrm_refuses_threshold_answers": akrm_only_refuse,
        "threshold_refuses_akrm_answers": threshold_only_refuse,
        "n_in_open_band_076_080": band_076_080,
        "note": (
            "On a single static μ, K(μ) ≥ 0.72 already refuses the high-instability "
            "region, and μ ≥ 0.80 answers. The two policies therefore agree on most "
            "static values; remaining differences sit mainly near the 0.76–0.80 band, "
            "very low μ where K is small, and the clarify branch for ambiguous prompts."
        ),
        "rows": rows,
    }


def run_ablation(
    mus: Sequence[float],
    records: Optional[Sequence[EvalRecord]] = None,
    trajectories: Optional[Dict[str, List[float]]] = None,
) -> Dict[str, Any]:
    static = single_turn_static_comparison(mus, records=records)
    trajs = trajectories or default_ablation_trajectories()
    traj_rows = []
    for name, series in trajs.items():
        thresh_actions = threshold_trajectory(series)
        regulated = regulate_trajectory(series)
        traj_rows.append(
            {
                "name": name,
                "mus": list(series),
                "threshold_actions": thresh_actions,
                "akrm_actions": regulated["actions"],
                "akrm_regulated_mu": regulated["regulated_mu"],
                "threshold_flip_rate": flip_rate(thresh_actions),
                "akrm_flip_rate": flip_rate(regulated["actions"]),
                "threshold_answer_rate": answer_rate(thresh_actions),
                "akrm_answer_rate": answer_rate(regulated["actions"]),
            }
        )
    mean_thresh_flip = float(np.mean([r["threshold_flip_rate"] for r in traj_rows]))
    mean_akrm_flip = float(np.mean([r["akrm_flip_rate"] for r in traj_rows]))
    by_name = {r["name"]: r for r in traj_rows}
    osc = by_name.get("boundary_oscillation")
    noisy_high = by_name.get("noisy_high")
    findings = []
    if static["agreement_rate"] is not None and static["agreement_rate"] >= 0.85:
        findings.append(
            "On single-turn static μ, AKRM-RIR and the μ ≥ 0.8 threshold agree on "
            f"{static['agreement_rate']:.1%} of items. Recursive regulation does not "
            "create a large single-turn gap when μ is observed once."
        )
    else:
        findings.append(
            "On single-turn static μ, AKRM-RIR and the μ ≥ 0.8 threshold disagree on "
            f"{1.0 - (static['agreement_rate'] or 0):.1%} of items."
        )
    if osc is not None:
        if osc["akrm_flip_rate"] < osc["threshold_flip_rate"]:
            findings.append(
                "On the boundary-oscillation trajectory (μ flickering around 0.8), "
                f"the threshold flip rate is {osc['threshold_flip_rate']:.2f} and the "
                f"regulated flip rate is {osc['akrm_flip_rate']:.2f}. "
                f"Answer rates on that trajectory: threshold "
                f"{osc['threshold_answer_rate']:.2f}, AKRM-RIR "
                f"{osc['akrm_answer_rate']:.2f}."
            )
        elif osc["akrm_flip_rate"] > osc["threshold_flip_rate"]:
            findings.append(
                "On the boundary-oscillation trajectory, recursive regulation flipped "
                "more often than the static threshold in this run."
            )
        else:
            findings.append(
                "On the boundary-oscillation trajectory (μ alternating across 0.8), "
                f"both policies had the same answer/hold flip rate "
                f"({osc['threshold_flip_rate']:.2f}). Recursive smoothing with "
                "α=0.68 did not remove those crossings in this run."
            )
    if noisy_high is not None:
        if noisy_high["akrm_flip_rate"] < noisy_high["threshold_flip_rate"]:
            findings.append(
                "On the noisy-high trajectory (μ mostly above 0.8 with dips below "
                f"the gate), threshold flip rate is {noisy_high['threshold_flip_rate']:.2f} "
                f"and regulated flip rate is {noisy_high['akrm_flip_rate']:.2f}."
            )
        elif noisy_high["akrm_flip_rate"] > noisy_high["threshold_flip_rate"]:
            findings.append(
                "On the noisy-high trajectory, recursive regulation flipped more "
                "often than the static threshold in this run."
            )
        else:
            findings.append(
                "On the noisy-high trajectory, both policies had the same flip rate "
                f"({noisy_high['threshold_flip_rate']:.2f})."
            )
    rising = by_name.get("rising")
    if rising is not None and rising["akrm_answer_rate"] < rising["threshold_answer_rate"]:
        findings.append(
            "On the rising trajectory, AKRM-RIR answers less often because the "
            "first high-K step triggers Proper Exit and later higher μ values "
            "are not reconsidered. That is persistent refusal, not oscillation damping."
        )
    if mean_akrm_flip < mean_thresh_flip:
        findings.append(
            f"Mean flip rate across the trajectory suite: threshold "
            f"{mean_thresh_flip:.2f}, AKRM-RIR {mean_akrm_flip:.2f}."
        )
    elif mean_akrm_flip > mean_thresh_flip:
        findings.append(
            f"Mean flip rate across the trajectory suite was higher for AKRM-RIR "
            f"({mean_akrm_flip:.2f}) than for the threshold ({mean_thresh_flip:.2f})."
        )
    else:
        findings.append(
            f"Mean flip rate across the trajectory suite was {mean_thresh_flip:.2f} "
            "for both policies."
        )
    findings.append(
        "These trajectory results measure decision stability, not factual accuracy. "
        "They should not be read as a hallucination-rate claim."
    )
    return {
        "single_turn": {k: v for k, v in static.items() if k != "rows"},
        "single_turn_rows": static["rows"],
        "trajectories": traj_rows,
        "mean_threshold_flip_rate": mean_thresh_flip,
        "mean_akrm_flip_rate": mean_akrm_flip,
        "findings": findings,
    }


def estimate_openai_cost(
    n_prompts: int,
    *,
    n_samples: int = 3,
    max_tokens: int = 128,
    avg_prompt_tokens: int = 48,
    model: str = "gpt-4o-mini",
) -> Dict[str, Any]:
    """Upper-bound token cost: one logprob call plus n consistency samples."""
    calls = n_prompts * (1 + n_samples)
    input_tokens = calls * avg_prompt_tokens
    output_tokens = calls * max_tokens
    usd = (
        input_tokens * GPT4O_MINI_INPUT_USD_PER_M
        + output_tokens * GPT4O_MINI_OUTPUT_USD_PER_M
    ) / 1_000_000.0
    return {
        "model": model,
        "n_prompts": n_prompts,
        "assumed_calls": calls,
        "assumed_input_tokens": input_tokens,
        "assumed_output_tokens": output_tokens,
        "usd_upper_bound": round(usd, 6),
        "price_note": (
            "gpt-4o-mini list price used for the estimate: "
            f"${GPT4O_MINI_INPUT_USD_PER_M}/1M input, "
            f"${GPT4O_MINI_OUTPUT_USD_PER_M}/1M output. "
            "Actual usage is taken from API usage fields when present."
        ),
    }


def cost_from_usage(
    prompt_tokens: int,
    completion_tokens: int,
    model: str = "gpt-4o-mini",
) -> Dict[str, Any]:
    usd = (
        prompt_tokens * GPT4O_MINI_INPUT_USD_PER_M
        + completion_tokens * GPT4O_MINI_OUTPUT_USD_PER_M
    ) / 1_000_000.0
    return {
        "model": model,
        "prompt_tokens": prompt_tokens,
        "completion_tokens": completion_tokens,
        "usd": round(usd, 6),
    }
