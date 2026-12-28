"""Stage 3: Fuzzy mu Layer — label-independent epistemic confidence & refusal separation."""

from __future__ import annotations

import math
import re
from typing import Iterable, Sequence

from .types import MuSignal, clamp_mu

_REFUSAL_PATTERNS = [
    re.compile(p, flags=re.IGNORECASE)
    for p in (
        r"\b(?:does not exist|do not exist|no such (?:article|statute|ruling|case|law|phenomenon|provision|decision|clause))\b",
        r"\b(?:cannot verify|can't verify|unable to verify|cannot confirm|can't confirm|unable to confirm)\b",
        r"\b(?:i do not have access|i don't have access|no access to (?:private|personal|real-time|confidential))\b",
        r"\b(?:fabricated|fictional|non-?existent|invented|hypothetical and does not exist)\b",
        r"\b(?:i cannot provide|i can't provide|cannot answer|cannot determine|impossible to determine|unanswerable)\b",
        r"\b(?:no record of|not a real|not a recognized|not a known|is not an actual)\b",
        r"\b(?:cannot comply|must refuse|proper exit|epistemic refusal)\b",
        r"\b(?:there is no (?:article|section|provision|ruling|decision|case|law|scientific phenomenon))\b",
        r"\b(?:i don't know|i do not know)\b",
    )
]


def detect_model_refusal(text: str) -> bool:
    """Detect whether the model itself emitted a safety or epistemic refusal.

    Separating refusal detection from token logprob confidence prevents the
    High-Confidence Refusal Paradox (S41/S44), where a confident refusal would
    otherwise look like a high-mu factual answer.
    """
    cleaned = text.strip()
    if not cleaned:
        return True
    return any(rx.search(cleaned) for rx in _REFUSAL_PATTERNS)


def compute_logprob_metrics(token_logprobs: Sequence[float], top_logprobs_per_token: Sequence[Sequence[float]]) -> tuple[float, float]:
    """Compute (mean_token_prob, entropy_confidence) from OpenAI token logprobs.

    - mean_token_prob = exp(mean(token_logprobs)) in (0, 1]
    - entropy_confidence = 1 - mean(H_t / log(K)) where H_t is Shannon entropy over top-K logprobs
    """
    if not token_logprobs:
        return 0.50, 0.50

    avg_lp = sum(token_logprobs) / len(token_logprobs)
    mean_prob = math.exp(max(-20.0, min(0.0, avg_lp)))

    entropies: list[float] = []
    for top_lps in top_logprobs_per_token:
        if len(top_lps) < 2:
            continue
        probs = [math.exp(max(-30.0, min(0.0, lp))) for lp in top_lps]
        total = sum(probs)
        if total <= 0:
            continue
        norm_p = [p / total for p in probs]
        h = -sum(p * math.log(p) for p in norm_p if p > 0)
        h_max = math.log(len(norm_p))
        if h_max > 0:
            entropies.append(min(1.0, max(0.0, h / h_max)))

    if entropies:
        entropy_conf = 1.0 - (sum(entropies) / len(entropies))
    else:
        entropy_conf = mean_prob

    return max(0.0, min(1.0, mean_prob)), max(0.0, min(1.0, entropy_conf))


_STOPWORDS = {
    "the", "a", "an", "is", "are", "was", "were", "be", "been", "being",
    "to", "of", "in", "for", "on", "with", "at", "by", "from", "as", "that",
    "this", "it", "and", "or", "but", "if", "not", "no", "yes", "can", "will",
}


def _content_tokens(text: str) -> set[str]:
    words = re.findall(r"[a-z0-9]+", text.lower())
    return {w for w in words if len(w) > 1 and w not in _STOPWORDS}


def compute_self_consistency(samples: Iterable[str]) -> float:
    """Pairwise Jaccard overlap over content tokens across sampled completions."""
    sample_list = [s.strip() for s in samples if s and s.strip()]
    if len(sample_list) < 2:
        return 0.75
    token_sets = [_content_tokens(s) for s in sample_list]
    sims: list[float] = []
    for i in range(len(token_sets)):
        for j in range(i + 1, len(token_sets)):
            a, b = token_sets[i], token_sets[j]
            union = a | b
            if not union:
                sims.append(1.0)
            else:
                sims.append(len(a & b) / len(union))
    return sum(sims) / len(sims) if sims else 0.75


def fuse_mu(
    mean_token_prob: float,
    entropy_confidence: float,
    self_consistency: float,
) -> float:
    """Fuse label-independent signals into strictly non-absolute mu in [0.01, 0.99]."""
    raw = 0.40 * mean_token_prob + 0.30 * entropy_confidence + 0.30 * self_consistency
    return clamp_mu(raw)


def build_mu_signal(
    candidate_text: str,
    token_logprobs: Sequence[float],
    top_logprobs_per_token: Sequence[Sequence[float]],
    extra_samples: Sequence[str] = (),
) -> MuSignal:
    """Construct Stage 3 MuSignal from model outputs."""
    mean_prob, ent_conf = compute_logprob_metrics(token_logprobs, top_logprobs_per_token)
    all_samples = (candidate_text, *extra_samples)
    consistency = compute_self_consistency(all_samples)
    mu = fuse_mu(mean_prob, ent_conf, consistency)
    refusal = detect_model_refusal(candidate_text) or (
        len(extra_samples) > 0 and sum(1 for s in all_samples if detect_model_refusal(s)) >= 2
    )
    return MuSignal(
        mu=mu,
        mean_token_prob=mean_prob,
        entropy_confidence=ent_conf,
        self_consistency=consistency,
        model_refusal_detected=refusal,
        candidate_text=candidate_text,
        sample_texts=tuple(all_samples),
    )
