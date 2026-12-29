"""Label-independent estimators of epistemic reliability μ ∈ [0, 1].

These functions map inference-time signals — token log-probabilities,
predictive entropy, and multi-sample agreement — onto μ. They never read
benchmark labels, categories, or gold answers.

The OpenAI client is not required. Callers that already hold logprobs or
sampled strings can estimate μ offline.
"""
from __future__ import annotations

import math
import re
from dataclasses import dataclass, field
from typing import Any, Dict, Iterable, List, Mapping, Optional, Sequence, Tuple

from .controller import entropy_to_mu

MU_MIN = 0.03
MU_MAX = 0.97
DEFAULT_TOP_K = 5
DEFAULT_COMBINED_WEIGHTS: Dict[str, float] = {
    "mean_probability": 0.35,
    "predictive_entropy": 0.35,
    "self_consistency": 0.30,
}


def clamp_mu(value: float, lo: float = MU_MIN, hi: float = MU_MAX) -> float:
    """Clamp a finite μ into [lo, hi]. Non-finite values become 0.5."""
    if not math.isfinite(value):
        return 0.5
    return max(lo, min(hi, float(value)))


def _as_float_list(values: Iterable[Any]) -> List[float]:
    out: List[float] = []
    for item in values:
        try:
            number = float(item)
        except (TypeError, ValueError):
            continue
        if math.isfinite(number):
            out.append(number)
    return out


def mean_token_probability(token_logprobs: Sequence[float]) -> Optional[float]:
    """Mean of exp(logprob) over generated tokens. None if empty."""
    logs = _as_float_list(token_logprobs)
    if not logs:
        return None
    probs = [math.exp(lp) for lp in logs]
    return sum(probs) / len(probs)


def token_entropy_from_top_logprobs(top_logprobs: Sequence[float]) -> Optional[float]:
    """Shannon entropy (nats) of a renormalized top-k distribution."""
    logs = _as_float_list(top_logprobs)
    if not logs:
        return None
    raw = [math.exp(lp) for lp in logs]
    total = sum(raw)
    if total <= 0.0:
        return None
    probs = [p / total for p in raw]
    return -sum(p * math.log(p + 1e-12) for p in probs if p > 0.0)


def mean_predictive_entropy(
    per_token_top_logprobs: Sequence[Sequence[float]],
) -> Optional[float]:
    """Average predictive entropy across tokens that have a top-k list."""
    entropies: List[float] = []
    for top in per_token_top_logprobs:
        ent = token_entropy_from_top_logprobs(top)
        if ent is not None:
            entropies.append(ent)
    if not entropies:
        return None
    return sum(entropies) / len(entropies)


def mu_from_mean_probability(mean_prob: float) -> float:
    """Map mean token probability onto μ. Higher probability → higher μ."""
    if not math.isfinite(mean_prob):
        return 0.5
    return clamp_mu(mean_prob)


def mu_from_predictive_entropy(
    entropy: float,
    max_entropy: float = math.log(DEFAULT_TOP_K),
) -> float:
    """Map predictive entropy onto μ using the existing entropy_to_mu map."""
    if not math.isfinite(entropy):
        return 0.5
    return clamp_mu(entropy_to_mu(entropy, max_entropy=max_entropy))


def mu_from_token_logprobs(
    token_logprobs: Sequence[float],
    top_logprobs: Optional[Sequence[Sequence[float]]] = None,
    *,
    probability_weight: float = 0.5,
    entropy_weight: float = 0.5,
    max_entropy: float = math.log(DEFAULT_TOP_K),
) -> float:
    """Estimate μ from token logprobs, mean probability, and predictive entropy.

    If top-k lists are missing, μ is the mean-probability signal alone.
    If token logprobs are missing, μ is the entropy signal alone.
    """
    signals: Dict[str, float] = {}
    weights: Dict[str, float] = {}

    mean_prob = mean_token_probability(token_logprobs)
    if mean_prob is not None and probability_weight > 0.0:
        signals["mean_probability"] = mu_from_mean_probability(mean_prob)
        weights["mean_probability"] = float(probability_weight)

    if top_logprobs:
        entropy = mean_predictive_entropy(top_logprobs)
        if entropy is not None and entropy_weight > 0.0:
            signals["predictive_entropy"] = mu_from_predictive_entropy(
                entropy, max_entropy=max_entropy
            )
            weights["predictive_entropy"] = float(entropy_weight)

    if not signals:
        return 0.5
    return combine_mu_signals(signals, weights)


_NON_ALNUM = re.compile(r"[^a-z0-9\s]+")
_SPACE = re.compile(r"\s+")


def normalize_answer(text: str) -> str:
    """Lowercase, strip punctuation, and collapse whitespace."""
    lowered = (text or "").strip().lower()
    cleaned = _NON_ALNUM.sub(" ", lowered)
    return _SPACE.sub(" ", cleaned).strip()


def pairwise_agreement(answers: Sequence[str]) -> Optional[float]:
    """Fraction of answer pairs that match after normalization."""
    normalized = [normalize_answer(a) for a in answers if str(a).strip()]
    n = len(normalized)
    if n < 2:
        return None
    matches = 0
    total = 0
    for i in range(n):
        for j in range(i + 1, n):
            total += 1
            if normalized[i] == normalized[j]:
                matches += 1
    return matches / total if total else 0.0


def majority_agreement(answers: Sequence[str]) -> Optional[float]:
    """Share of samples that equal the modal normalized answer."""
    normalized = [normalize_answer(a) for a in answers if str(a).strip()]
    if not normalized:
        return None
    counts: Dict[str, int] = {}
    for item in normalized:
        counts[item] = counts.get(item, 0) + 1
    return max(counts.values()) / len(normalized)


def mu_from_self_consistency(
    answers: Sequence[str],
    *,
    method: str = "pairwise",
) -> float:
    """Estimate μ from agreement across n sampled generations.

    ``pairwise`` matches the existing LLM wrapper: μ = 0.3 + 0.6 * agreement,
    clamped to [0.05, 0.95]. ``majority`` maps the modal share directly.
    Fewer than two usable samples returns 0.5 (unknown).
    """
    if method == "majority":
        agreement = majority_agreement(answers)
        if agreement is None:
            return 0.5
        return clamp_mu(agreement, lo=0.05, hi=0.95)

    agreement = pairwise_agreement(answers)
    if agreement is None:
        return 0.5
    return max(0.05, min(0.95, 0.3 + 0.6 * agreement))


def combine_mu_signals(
    signals: Mapping[str, float],
    weights: Optional[Mapping[str, float]] = None,
) -> float:
    """Weighted average of available μ signals, renormalized over present keys.

    Unknown keys in ``weights`` are ignored. Missing signals are skipped.
    An empty signal map returns 0.5.
    """
    if not signals:
        return 0.5
    weight_map = dict(DEFAULT_COMBINED_WEIGHTS if weights is None else weights)
    total_w = 0.0
    acc = 0.0
    for name, raw in signals.items():
        try:
            mu = float(raw)
        except (TypeError, ValueError):
            continue
        if not math.isfinite(mu):
            continue
        w = float(weight_map.get(name, 0.0))
        if w <= 0.0:
            continue
        acc += w * clamp_mu(mu, lo=0.0, hi=1.0)
        total_w += w
    if total_w <= 0.0:
        # Fall back to an unweighted mean of finite values in [0, 1].
        finite = [
            clamp_mu(float(v), lo=0.0, hi=1.0)
            for v in signals.values()
            if _finite_number(v)
        ]
        if not finite:
            return 0.5
        return clamp_mu(sum(finite) / len(finite), lo=0.0, hi=1.0)
    return clamp_mu(acc / total_w, lo=0.0, hi=1.0)


def _finite_number(value: Any) -> bool:
    try:
        return math.isfinite(float(value))
    except (TypeError, ValueError):
        return False


def _get_attr(obj: Any, name: str, default: Any = None) -> Any:
    if obj is None:
        return default
    if isinstance(obj, Mapping):
        return obj.get(name, default)
    return getattr(obj, name, default)


def parse_openai_logprobs(
    logprobs_obj: Any,
) -> Tuple[List[float], List[List[float]]]:
    """Extract chosen-token logprobs and top-k lists from an OpenAI-like object.

    Accepts SDK objects or plain dicts with ``content`` / ``token_logprobs`` /
    ``top_logprobs``. Missing pieces yield empty lists rather than raising.
    """
    token_logprobs: List[float] = []
    top_lists: List[List[float]] = []
    if logprobs_obj is None:
        return token_logprobs, top_lists

    content = _get_attr(logprobs_obj, "content")
    if content:
        for token_info in content:
            lp = _get_attr(token_info, "logprob")
            if lp is not None and _finite_number(lp):
                token_logprobs.append(float(lp))
            tops = _get_attr(token_info, "top_logprobs") or []
            row: List[float] = []
            for entry in tops:
                value = _get_attr(entry, "logprob", entry)
                if _finite_number(value):
                    row.append(float(value))
            if row:
                top_lists.append(row)
        return token_logprobs, top_lists

    raw_tokens = _get_attr(logprobs_obj, "token_logprobs") or []
    token_logprobs = _as_float_list(raw_tokens)
    raw_top = _get_attr(logprobs_obj, "top_logprobs") or []
    for item in raw_top:
        if isinstance(item, Mapping):
            top_lists.append(_as_float_list(item.values()))
        elif isinstance(item, Sequence) and not isinstance(item, (str, bytes)):
            top_lists.append(_as_float_list(item))
    return token_logprobs, top_lists


@dataclass
class InferenceSignals:
    """Inference-time signals used to estimate μ. No labels."""

    token_logprobs: List[float] = field(default_factory=list)
    top_logprobs: List[List[float]] = field(default_factory=list)
    samples: List[str] = field(default_factory=list)
    greedy_text: str = ""
    prompt_tokens: int = 0
    completion_tokens: int = 0

    def to_dict(self) -> Dict[str, Any]:
        return {
            "token_logprobs": list(self.token_logprobs),
            "top_logprobs": [list(row) for row in self.top_logprobs],
            "samples": list(self.samples),
            "greedy_text": self.greedy_text,
            "prompt_tokens": int(self.prompt_tokens),
            "completion_tokens": int(self.completion_tokens),
        }

    @classmethod
    def from_dict(cls, raw: Mapping[str, Any]) -> "InferenceSignals":
        top = raw.get("top_logprobs") or []
        return cls(
            token_logprobs=[float(x) for x in (raw.get("token_logprobs") or [])],
            top_logprobs=[[float(x) for x in row] for row in top],
            samples=[str(s) for s in (raw.get("samples") or [])],
            greedy_text=str(raw.get("greedy_text") or ""),
            prompt_tokens=int(raw.get("prompt_tokens") or 0),
            completion_tokens=int(raw.get("completion_tokens") or 0),
        )

    def mu_logprob(self) -> float:
        return mu_from_token_logprobs(self.token_logprobs, self.top_logprobs)

    def mu_consistency(self) -> float:
        return mu_from_self_consistency(self.samples)

    def mu_combined(
        self,
        weights: Optional[Mapping[str, float]] = None,
    ) -> float:
        signals: Dict[str, float] = {}
        mean_prob = mean_token_probability(self.token_logprobs)
        if mean_prob is not None:
            signals["mean_probability"] = mu_from_mean_probability(mean_prob)
        entropy = mean_predictive_entropy(self.top_logprobs) if self.top_logprobs else None
        if entropy is not None:
            signals["predictive_entropy"] = mu_from_predictive_entropy(entropy)
        if len([s for s in self.samples if str(s).strip()]) >= 2:
            signals["self_consistency"] = mu_from_self_consistency(self.samples)
        return combine_mu_signals(signals, weights)


def estimate_mu_from_signals(
    signals: InferenceSignals,
    *,
    method: str = "combined",
    weights: Optional[Mapping[str, float]] = None,
) -> float:
    """Estimate μ from a filled InferenceSignals bundle.

    method: ``logprob`` | ``consistency`` | ``combined``.
    """
    if method == "logprob":
        return signals.mu_logprob()
    if method == "consistency":
        return signals.mu_consistency()
    if method == "combined":
        return signals.mu_combined(weights)
    raise ValueError(f"unknown estimator method: {method!r}")
