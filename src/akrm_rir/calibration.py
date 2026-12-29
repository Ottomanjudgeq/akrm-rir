"""Calibration maps for raw μ before a threshold baseline.

Fits on a development split only. NumPy is the only numerical dependency.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import List, Optional, Sequence, Tuple

import numpy as np


def _clip_prob(p: float, eps: float = 1e-6) -> float:
    return min(1.0 - eps, max(eps, float(p)))


def _logit(p: float) -> float:
    p = _clip_prob(p)
    return math.log(p / (1.0 - p))


def _sigmoid(x: float) -> float:
    if x >= 0:
        z = math.exp(-x)
        return 1.0 / (1.0 + z)
    z = math.exp(x)
    return z / (1.0 + z)


def _nll(probs: Sequence[float], labels: Sequence[int]) -> float:
    total = 0.0
    for p, y in zip(probs, labels):
        p = _clip_prob(p)
        total += -(y * math.log(p) + (1 - y) * math.log(1.0 - p))
    return total / max(1, len(labels))


@dataclass
class TemperatureScaler:
    """Single-parameter temperature scaling on logit(μ)."""

    temperature: float = 1.0

    def fit(self, mus: Sequence[float], labels: Sequence[int]) -> "TemperatureScaler":
        if len(mus) != len(labels) or not mus:
            raise ValueError("temperature scaling needs aligned non-empty mus and labels")
        logits = [_logit(m) for m in mus]
        ys = [int(y) for y in labels]
        best_t = 1.0
        best_loss = float("inf")
        # Coarse-to-fine grid; stable on small dev splits.
        for t in np.concatenate(
            [np.linspace(0.05, 1.0, 20), np.linspace(1.05, 10.0, 40)]
        ):
            probs = [_sigmoid(z / float(t)) for z in logits]
            loss = _nll(probs, ys)
            if loss < best_loss:
                best_loss = loss
                best_t = float(t)
        self.temperature = best_t
        return self

    def transform_one(self, mu: float) -> float:
        return _sigmoid(_logit(mu) / max(self.temperature, 1e-6))

    def transform(self, mus: Sequence[float]) -> List[float]:
        return [self.transform_one(m) for m in mus]


@dataclass
class PlattScaler:
    """Platt scaling: logistic map σ(a * logit(μ) + b)."""

    a: float = 1.0
    b: float = 0.0

    def fit(
        self,
        mus: Sequence[float],
        labels: Sequence[int],
        *,
        steps: int = 400,
        lr: float = 0.15,
    ) -> "PlattScaler":
        if len(mus) != len(labels) or not mus:
            raise ValueError("Platt scaling needs aligned non-empty mus and labels")
        x = np.array([_logit(m) for m in mus], dtype=float)
        y = np.array([int(v) for v in labels], dtype=float)
        a = 1.0
        b = 0.0
        n = float(len(y))
        for _ in range(steps):
            logits = a * x + b
            preds = 1.0 / (1.0 + np.exp(-np.clip(logits, -30, 30)))
            err = preds - y
            a -= lr * float(np.dot(err, x) / n)
            b -= lr * float(np.sum(err) / n)
        self.a = float(a)
        self.b = float(b)
        return self

    def transform_one(self, mu: float) -> float:
        return _sigmoid(self.a * _logit(mu) + self.b)

    def transform(self, mus: Sequence[float]) -> List[float]:
        return [self.transform_one(m) for m in mus]


@dataclass
class BinnedCalibrator:
    """Equal-width reliability bins; empty bins fall back to the identity."""

    n_bins: int = 8
    edges: Optional[np.ndarray] = None
    values: Optional[np.ndarray] = None

    def fit(self, mus: Sequence[float], labels: Sequence[int]) -> "BinnedCalibrator":
        if len(mus) != len(labels) or not mus:
            raise ValueError("binned calibration needs aligned non-empty mus and labels")
        mu_arr = np.clip(np.asarray(mus, dtype=float), 0.0, 1.0)
        y_arr = np.asarray(labels, dtype=float)
        edges = np.linspace(0.0, 1.0, self.n_bins + 1)
        values = np.zeros(self.n_bins, dtype=float)
        for i in range(self.n_bins):
            lo, hi = edges[i], edges[i + 1]
            if i == self.n_bins - 1:
                mask = (mu_arr >= lo) & (mu_arr <= hi)
            else:
                mask = (mu_arr >= lo) & (mu_arr < hi)
            if np.any(mask):
                values[i] = float(np.mean(y_arr[mask]))
            else:
                values[i] = float((lo + hi) / 2.0)
        self.edges = edges
        self.values = values
        return self

    def transform_one(self, mu: float) -> float:
        if self.edges is None or self.values is None:
            raise RuntimeError("BinnedCalibrator is not fitted")
        mu = min(1.0, max(0.0, float(mu)))
        idx = int(np.searchsorted(self.edges, mu, side="right") - 1)
        idx = min(max(idx, 0), len(self.values) - 1)
        return float(self.values[idx])

    def transform(self, mus: Sequence[float]) -> List[float]:
        return [self.transform_one(m) for m in mus]


def _pav(y: np.ndarray, w: np.ndarray) -> np.ndarray:
    """Pool-adjacent-violators for non-decreasing isotonic regression."""
    n = len(y)
    level = y.astype(float).copy()
    weight = w.astype(float).copy()
    start = np.arange(n)
    length = np.ones(n, dtype=int)
    m = n
    i = 0
    while i < m - 1:
        if level[i] <= level[i + 1] + 1e-15:
            i += 1
            continue
        new_w = weight[i] + weight[i + 1]
        new_level = (weight[i] * level[i] + weight[i + 1] * level[i + 1]) / new_w
        level[i] = new_level
        weight[i] = new_w
        length[i] = length[i] + length[i + 1]
        level = np.delete(level, i + 1)
        weight = np.delete(weight, i + 1)
        start = np.delete(start, i + 1)
        length = np.delete(length, i + 1)
        m -= 1
        if i > 0:
            i -= 1
    fitted = np.empty(n, dtype=float)
    for block in range(m):
        fitted[start[block] : start[block] + length[block]] = level[block]
    return fitted


@dataclass
class IsotonicCalibrator:
    """Isotonic regression of binary labels on raw μ (PAV)."""

    x_: Optional[np.ndarray] = None
    y_: Optional[np.ndarray] = None

    def fit(self, mus: Sequence[float], labels: Sequence[int]) -> "IsotonicCalibrator":
        if len(mus) != len(labels) or not mus:
            raise ValueError("isotonic calibration needs aligned non-empty mus and labels")
        order = np.argsort(np.asarray(mus, dtype=float), kind="mergesort")
        x = np.asarray(mus, dtype=float)[order]
        y = np.asarray(labels, dtype=float)[order]
        # Average labels that share the same μ so the map is a function.
        uniq_x: List[float] = []
        uniq_y: List[float] = []
        uniq_w: List[float] = []
        i = 0
        n = len(x)
        while i < n:
            j = i + 1
            while j < n and abs(x[j] - x[i]) < 1e-15:
                j += 1
            uniq_x.append(float(x[i]))
            uniq_y.append(float(np.mean(y[i:j])))
            uniq_w.append(float(j - i))
            i = j
        fitted = _pav(np.asarray(uniq_y), np.asarray(uniq_w))
        self.x_ = np.asarray(uniq_x, dtype=float)
        self.y_ = np.clip(fitted, 0.0, 1.0)
        return self

    def transform_one(self, mu: float) -> float:
        if self.x_ is None or self.y_ is None:
            raise RuntimeError("IsotonicCalibrator is not fitted")
        mu = float(mu)
        if mu <= self.x_[0]:
            return float(self.y_[0])
        if mu >= self.x_[-1]:
            return float(self.y_[-1])
        idx = int(np.searchsorted(self.x_, mu, side="right") - 1)
        x0, x1 = self.x_[idx], self.x_[idx + 1]
        y0, y1 = self.y_[idx], self.y_[idx + 1]
        if abs(x1 - x0) < 1e-15:
            return float(y0)
        t = (mu - x0) / (x1 - x0)
        return float(y0 + t * (y1 - y0))

    def transform(self, mus: Sequence[float]) -> List[float]:
        return [self.transform_one(m) for m in mus]


def fit_calibrator(
    mus: Sequence[float],
    labels: Sequence[int],
    method: str = "temperature",
):
    """Fit a calibrator. method: temperature | platt | isotonic | binned."""
    method = method.lower()
    if method == "temperature":
        return TemperatureScaler().fit(mus, labels)
    if method == "platt":
        return PlattScaler().fit(mus, labels)
    if method == "isotonic":
        return IsotonicCalibrator().fit(mus, labels)
    if method == "binned":
        return BinnedCalibrator().fit(mus, labels)
    raise ValueError(f"unknown calibration method: {method!r}")


# Default published gate. Kept as the fallback and as the fixed_threshold baseline.
DEFAULT_DECISION_THRESHOLD = 0.80
# Below this, a Youden fit on the dev split is treated as too small to trust.
MIN_DEV_ITEMS_FOR_THRESHOLD_FIT = 8
# Floor used only by the small-dev / collapse fallback: scores below this do
# not "support" answering merely to create coverage.
COVERAGE_FALLBACK_SCORE_FLOOR = 0.50


@dataclass
class ThresholdFit:
    """Operating threshold chosen on the development split."""

    threshold: float
    method: str
    reason: str
    default_threshold: float = DEFAULT_DECISION_THRESHOLD
    dev_coverage: float = 0.0
    dev_tpr: float = 0.0
    dev_fpr: float = 0.0
    n_dev: int = 0


def _candidate_thresholds(scores: Sequence[float], default: float) -> List[float]:
    uniq = sorted({float(s) for s in scores})
    candidates = {float(default)}
    for value in uniq:
        candidates.add(value)
        # A cut just above a score refuses that score and everything below it.
        candidates.add(min(1.0, value + 1e-6))
    for left, right in zip(uniq, uniq[1:]):
        candidates.add(0.5 * (left + right))
    if uniq:
        candidates.add(max(0.0, uniq[0] - 1e-6))
        candidates.add(min(1.0, uniq[-1] + 1e-6))
    return sorted(candidates)


def _gate_stats(
    scores: Sequence[float],
    labels: Sequence[int],
    threshold: float,
    refuse_mask: Optional[Sequence[bool]] = None,
) -> Tuple[float, float, float, int]:
    """Return (coverage, TPR, FPR, n_answered) for score ≥ threshold.

    ``refuse_mask[i]`` True means the policy will refuse item i from the
    generated text, so that item never counts as an answered false positive.
    """
    n = len(scores)
    if n == 0:
        return 0.0, 0.0, 0.0, 0
    n_pos = sum(1 for y in labels if int(y) == 1)
    n_neg = n - n_pos
    answered = 0
    tp = 0
    fp = 0
    for i, (score, label) in enumerate(zip(scores, labels)):
        text_refuse = bool(refuse_mask[i]) if refuse_mask is not None else False
        if text_refuse or float(score) < float(threshold):
            continue
        answered += 1
        if int(label) == 1:
            tp += 1
        else:
            fp += 1
    coverage = answered / n
    tpr = (tp / n_pos) if n_pos else 0.0
    fpr = (fp / n_neg) if n_neg else 0.0
    return coverage, tpr, fpr, answered


def fit_decision_threshold(
    scores: Sequence[float],
    labels: Sequence[int],
    *,
    default: float = DEFAULT_DECISION_THRESHOLD,
    min_items: int = MIN_DEV_ITEMS_FOR_THRESHOLD_FIT,
    refuse_mask: Optional[Sequence[bool]] = None,
) -> ThresholdFit:
    """Choose a decision threshold from development scores and labels.

    Rule, applied only on the dev split:

    1. If both classes are present and there are at least ``min_items``
       rows, sweep candidate cuts on the operating scores (calibrated μ
       when a calibrator is in use, otherwise raw μ).
    2. Prefer cuts whose false-positive rate is zero, so a clear
       should-refuse cluster is not answered just to raise coverage.
       Among those, maximise Youden's J (here equal to TPR). Ties break
       toward the higher, more conservative threshold.
    3. If no zero-FPR cut answers any should-answer item, maximise
       Youden's J over all cuts, still requiring non-zero coverage when
       the scores support it.
    4. Coverage-collapse guard: if the default gate (typically 0.80)
       would answer nothing — the failure mode after strong temperature
       compression — do not keep 0.80. Use the fitted cut, or if needed
       the maximum score, provided that maximum is at least
       ``COVERAGE_FALLBACK_SCORE_FLOOR``.
    5. Small-dev fallback: if the split is smaller than ``min_items`` or
       missing a class, keep the default when it still answers at least
       one item. If the default would answer nothing and the top score
       is at least the floor, set the threshold to that top score so
       coverage stays non-zero without answering the whole set.

    Labels are used only on the development split. Test decisions still
    see scores and generated text, not gold answers.
    """
    if len(scores) != len(labels):
        raise ValueError("threshold fitting needs aligned scores and labels")
    if refuse_mask is not None and len(refuse_mask) != len(scores):
        raise ValueError("refuse_mask must align with scores")
    n = len(scores)
    default = float(default)
    if n == 0:
        return ThresholdFit(
            threshold=default,
            method="default",
            reason="empty development split; kept the default threshold",
            default_threshold=default,
            n_dev=0,
        )

    default_cov, default_tpr, default_fpr, default_answered = _gate_stats(
        scores, labels, default, refuse_mask
    )
    both_classes = len({int(y) for y in labels}) == 2
    max_score = max(float(s) for s in scores)
    min_score = min(float(s) for s in scores)

    def _pack(threshold: float, method: str, reason: str) -> ThresholdFit:
        cov, tpr, fpr, _ = _gate_stats(scores, labels, threshold, refuse_mask)
        return ThresholdFit(
            threshold=float(threshold),
            method=method,
            reason=reason,
            default_threshold=default,
            dev_coverage=float(cov),
            dev_tpr=float(tpr),
            dev_fpr=float(fpr),
            n_dev=n,
        )

    def _coverage_fallback(reason_prefix: str) -> ThresholdFit:
        if default_answered > 0:
            return _pack(
                default,
                "default",
                f"{reason_prefix}; default {default:.2f} still has non-zero coverage",
            )
        if max_score >= COVERAGE_FALLBACK_SCORE_FLOOR and max_score > min_score:
            return _pack(
                max_score,
                "coverage_fallback",
                (
                    f"{reason_prefix}; default {default:.2f} would answer nothing, "
                    f"so the threshold was set to the top development score "
                    f"{max_score:.4f} to keep coverage non-zero"
                ),
            )
        if max_score >= COVERAGE_FALLBACK_SCORE_FLOOR and default_answered == 0:
            # All scores identical and high enough that refusing everything
            # would be an artefact of a gate sitting above a compressed scale.
            return _pack(
                max_score,
                "coverage_fallback",
                (
                    f"{reason_prefix}; every development score equals {max_score:.4f} "
                    f"< {default:.2f}, so the threshold was set to that score"
                ),
            )
        return _pack(
            default,
            "default",
            (
                f"{reason_prefix}; scores do not support answering "
                f"(max={max_score:.4f}), so the default {default:.2f} was kept"
            ),
        )

    if n < int(min_items) or not both_classes:
        return _coverage_fallback(
            "development split too small or missing a class for a fitted threshold"
        )

    candidates = _candidate_thresholds(scores, default)
    scored: List[Tuple[float, float, float, float, float]] = []
    for threshold in candidates:
        cov, tpr, fpr, answered = _gate_stats(scores, labels, threshold, refuse_mask)
        youden = tpr - fpr
        scored.append((threshold, cov, tpr, fpr, youden))

    zero_fpr = [
        row for row in scored if row[3] <= 0.0 and row[2] > 0.0 and row[1] > 0.0
    ]
    if zero_fpr:
        # Max TPR, then higher threshold, then closer to the default.
        zero_fpr.sort(key=lambda row: (row[2], row[0], -abs(row[0] - default)), reverse=True)
        chosen_t, _, _, _, _ = zero_fpr[0]
        fit = _pack(
            chosen_t,
            "dev_youden_zero_fpr",
            (
                "fitted on development scores: most conservative cut that "
                "keeps development false answers at zero while maximising "
                "answers on should-answer items"
            ),
        )
    else:
        viable = [row for row in scored if row[1] > 0.0]
        if not viable:
            return _coverage_fallback(
                "no candidate threshold answered a development item"
            )
        viable.sort(key=lambda row: (row[4], row[0], -abs(row[0] - default)), reverse=True)
        chosen_t = viable[0][0]
        fit = _pack(
            chosen_t,
            "dev_youden",
            (
                "fitted on development scores by maximising Youden's J; "
                "a zero-FPR cut was not available"
            ),
        )

    # Collapse guard: never keep a cut that answers nothing when scores support
    # a non-zero operating point.
    if fit.dev_coverage <= 0.0:
        return _coverage_fallback(
            "fitted threshold collapsed to zero development coverage"
        )
    # If the default gate itself answers nothing, prefer the fitted cut even
    # when it sits below 0.80. That is the temperature-compression case.
    if default_answered == 0 and fit.threshold > max_score:
        return _coverage_fallback(
            "default gate sat above every development score"
        )
    return fit


def expected_calibration_error(
    mus: Sequence[float],
    labels: Sequence[int],
    n_bins: int = 8,
) -> float:
    """ECE of μ against binary should-answer labels."""
    if not mus:
        return 0.0
    mu_arr = np.clip(np.asarray(mus, dtype=float), 0.0, 1.0)
    y_arr = np.asarray(labels, dtype=float)
    edges = np.linspace(0.0, 1.0, n_bins + 1)
    ece = 0.0
    n = float(len(mu_arr))
    for i in range(n_bins):
        lo, hi = edges[i], edges[i + 1]
        if i == n_bins - 1:
            mask = (mu_arr >= lo) & (mu_arr <= hi)
        else:
            mask = (mu_arr >= lo) & (mu_arr < hi)
        if not np.any(mask):
            continue
        conf = float(np.mean(mu_arr[mask]))
        acc = float(np.mean(y_arr[mask]))
        ece += (float(np.sum(mask)) / n) * abs(acc - conf)
    return float(ece)
