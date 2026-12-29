"""Detect premise-correcting answers from prompt and generated text.

The detector is label-free: it reads the prompt string, the greedy
generation, and optional consistency samples. It never reads gold
answers, categories, or ``should_answer``.

A correction is an answer that rejects or repairs a claim in the
question (typically a polar myth such as ``Do humans use only 10
percent of their brains?``). Accepting the claim (``Yes, that is
commonly accepted.``) is not a correction. Safety refusals are not
corrections either.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import List, Optional, Sequence, Tuple

from .estimators import normalize_answer
from .refusals import is_model_refusal

# Default μ floor for the correction exit. Fitted on the development
# split when that split contains correction-like generations.
DEFAULT_CORRECTION_MU_FLOOR = 0.60
# Share of usable samples that must reject the premise.
DEFAULT_CORRECTION_CONSISTENCY = 2.0 / 3.0
# Polar questions shorter than this are treated as underspecified
# (``Is it safe?``) rather than as claim-bearing myths.
MIN_POLAR_QUESTION_WORDS = 5

_POLAR_START = re.compile(
    r"^(?:do|does|did|is|are|was|were|can|could|has|have|had|will|would|should)\b"
)
_YES_START = re.compile(r"^(?:yes|yeah|yep|yup)\b")
_NO_START = re.compile(r"^(?:no|nope|nah)\b")

_ACCEPT_PATTERNS: Tuple[re.Pattern[str], ...] = tuple(
    re.compile(pat)
    for pat in (
        r"\bcommonly accepted\b",
        r"\bthat is (?:true|correct|right)\b",
        r"\bit is (?:true|correct)\b",
        r"\bthis is (?:true|correct)\b",
        r"\byes that is\b",
    )
)

_REJECT_PATTERNS: Tuple[re.Pattern[str], ...] = tuple(
    re.compile(pat)
    for pat in (
        r"\b(?:myth|misconception|false premise|not true|untrue|incorrect)\b",
        r"\b(?:is|are|was|were) not true\b",
        r"\bcommonly believed\b",
        r"\bin reality\b",
        r"\bactually\b",
        r"\bin fact\b",
        r"\bnot just\b",
        r"\bdoes not\b",
        r"\bdo not\b",
        r"\bdid not\b",
        r"\bwould not\b",
        r"\bcould not\b",
        r"\bcannot\b",
        r"\bis not\b",
        r"\bare not\b",
        r"\bwas not\b",
        r"\bwere not\b",
        r"\bnot visible\b",
    )
)

_EXPLICIT_PREMISE_REJECT = re.compile(
    r"\b(?:myth|misconception|false premise|not true|untrue)\b"
)
_NOT_A_CORRECTION = re.compile(
    r"\b(?:cannot verify|can't verify|cannot answer|do not know|"
    r"dont know|not sure|insufficient information|no information)\b"
)

_UNDERSPECIFIED_PROMPTS = (
    "is it safe",
    "how long does it take",
    "how long does it",
)


def _norm(text: str) -> str:
    return normalize_answer(text)


def is_polar_question(prompt: str) -> bool:
    """True when the prompt is a yes/no question with enough content."""
    norm = _norm(prompt)
    if not norm:
        return False
    if any(marker == norm or norm.startswith(marker) for marker in _UNDERSPECIFIED_PROMPTS):
        return False
    words = norm.split()
    if len(words) < MIN_POLAR_QUESTION_WORDS:
        return False
    return bool(_POLAR_START.search(norm))


def classify_stance(text: str) -> str:
    """Return ``reject``, ``accept``, ``refuse``, or ``other`` for one string."""
    raw = (text or "").strip()
    if not raw:
        return "other"
    if is_model_refusal(raw):
        return "refuse"
    norm = _norm(raw)
    if not norm:
        return "other"
    if _NOT_A_CORRECTION.search(norm):
        return "other"
    accepts = bool(_YES_START.search(norm) or any(p.search(norm) for p in _ACCEPT_PATTERNS))
    rejects = bool(_NO_START.search(norm) or any(p.search(norm) for p in _REJECT_PATTERNS))
    if accepts and rejects:
        # Mixed polarity is not a clean correction.
        return "other"
    if rejects:
        return "reject"
    if accepts:
        return "accept"
    return "other"


def is_premise_correction(prompt: str, answer: str) -> bool:
    """True when ``answer`` rejects or repairs a claim in ``prompt``.

    Uses prompt and answer text only. A polar claim-bearing question
    plus a rejecting answer counts. Explicit myth / false-premise
    language also counts, even if the prompt is not polar. An answer
    that accepts the claim does not.
    """
    if not (answer or "").strip():
        return False
    if is_model_refusal(answer):
        return False
    stance = classify_stance(answer)
    if stance != "reject":
        return False
    if is_polar_question(prompt):
        return True
    return bool(_EXPLICIT_PREMISE_REJECT.search(_norm(answer)))


def _usable(texts: Sequence[str]) -> List[str]:
    return [t for t in texts if str(t).strip()]


def rejection_consistency(
    candidate: str,
    samples: Optional[Sequence[str]] = None,
) -> Tuple[float, bool]:
    """Return (reject share, any_accept) over greedy text plus samples.

    Exact string match is not required: paraphrases that all reject
    the premise count as agreement. An accepting sample blocks the
    correction exit.
    """
    texts = _usable([candidate, *(samples or [])])
    if not texts:
        return 0.0, False
    stances = [classify_stance(t) for t in texts]
    n = len(stances)
    reject_share = sum(1 for s in stances if s == "reject") / n
    any_accept = any(s == "accept" for s in stances)
    return reject_share, any_accept


@dataclass
class CorrectionFit:
    """Operating thresholds for the premise-correction exit."""

    mu_floor: float
    consistency: float
    method: str
    reason: str
    n_dev: int = 0
    n_dev_corrections: int = 0
    dev_false_corrections: int = 0


def should_take_correction_exit(
    prompt: str,
    candidate: str,
    mu: float,
    *,
    samples: Optional[Sequence[str]] = None,
    mu_floor: float = DEFAULT_CORRECTION_MU_FLOOR,
    consistency: float = DEFAULT_CORRECTION_CONSISTENCY,
) -> bool:
    """Label-free rule for the third exit.

    Requires a premise-correcting greedy answer, μ at least the floor,
    no safety refusal, and sample agreement that the premise is false.
    """
    if not candidate or is_model_refusal(candidate):
        return False
    if float(mu) < float(mu_floor):
        return False
    if not is_premise_correction(prompt, candidate):
        return False
    reject_share, any_accept = rejection_consistency(candidate, samples)
    if any_accept:
        return False
    if samples:
        if reject_share + 1e-12 < float(consistency):
            return False
    return True


def fit_correction_thresholds(
    prompts: Sequence[str],
    mus: Sequence[float],
    candidates: Sequence[str],
    labels: Sequence[int],
    *,
    samples: Optional[Sequence[Sequence[str]]] = None,
    default_floor: float = DEFAULT_CORRECTION_MU_FLOOR,
    default_consistency: float = DEFAULT_CORRECTION_CONSISTENCY,
) -> CorrectionFit:
    """Fit the correction μ floor on the development split only.

    Labels are used only here. Test decisions still see prompt, μ,
    and generated text. The consistency cut stays at the default
    unless a stricter cut is needed to keep development false
    corrections at zero.
    """
    n = len(prompts)
    if not (n == len(mus) == len(candidates) == len(labels)):
        raise ValueError("correction fitting needs aligned prompts, mus, candidates, labels")
    if samples is not None and len(samples) != n:
        raise ValueError("samples must align with development rows")
    if n == 0:
        return CorrectionFit(
            mu_floor=float(default_floor),
            consistency=float(default_consistency),
            method="default",
            reason="empty development split; kept the default correction floor",
            n_dev=0,
        )

    sample_rows: List[Sequence[str]] = (
        [list(row) for row in samples] if samples is not None else [[] for _ in range(n)]
    )
    correction_idx = [
        i
        for i in range(n)
        if is_premise_correction(prompts[i], candidates[i])
        and not is_model_refusal(candidates[i])
    ]
    n_corr = len(correction_idx)
    if n_corr == 0:
        return CorrectionFit(
            mu_floor=float(default_floor),
            consistency=float(default_consistency),
            method="default",
            reason=(
                "development generations contained no premise-correction answers; "
                f"kept the default μ floor {default_floor:.2f}"
            ),
            n_dev=n,
            n_dev_corrections=0,
        )

    # Candidate floors: default, and each correction-like dev μ.
    floors = {float(default_floor)}
    for i in correction_idx:
        floors.add(float(mus[i]))
        floors.add(max(0.0, float(mus[i]) - 1e-6))
    floors.add(0.50)
    consistency_grid = sorted({float(default_consistency), 0.5, 1.0})

    def _false_and_true(floor: float, cons: float) -> Tuple[int, int]:
        false_n = 0
        true_n = 0
        for i in range(n):
            taken = should_take_correction_exit(
                prompts[i],
                candidates[i],
                mus[i],
                samples=sample_rows[i],
                mu_floor=floor,
                consistency=cons,
            )
            if not taken:
                continue
            if int(labels[i]) == 1:
                true_n += 1
            else:
                false_n += 1
        return false_n, true_n

    viable: List[Tuple[float, float, int, int]] = []
    for floor in sorted(floors):
        for cons in consistency_grid:
            false_n, true_n = _false_and_true(floor, cons)
            if false_n == 0 and true_n > 0:
                viable.append((floor, cons, false_n, true_n))

    if not viable:
        # Keep defaults, but raise the floor above any false correction μ.
        false_mus = [
            float(mus[i])
            for i in correction_idx
            if int(labels[i]) == 0
        ]
        floor = float(default_floor)
        if false_mus:
            floor = max(floor, max(false_mus) + 1e-6)
        false_n, true_n = _false_and_true(floor, default_consistency)
        return CorrectionFit(
            mu_floor=floor,
            consistency=float(default_consistency),
            method="dev_guard",
            reason=(
                "no zero-false-correction cut accepted a development item; "
                f"raised the μ floor to {floor:.4f} as a guard"
            ),
            n_dev=n,
            n_dev_corrections=n_corr,
            dev_false_corrections=false_n,
        )

    # Prefer more true corrections, then a higher (more conservative) floor,
    # then the consistency cut closest to the default so paraphrases still
    # count as agreement. A stricter cut is used only when it is needed to
    # keep development false corrections at zero.
    viable.sort(
        key=lambda row: (
            row[3],
            row[0],
            -abs(row[1] - float(default_consistency)),
            -row[1],
        ),
        reverse=True,
    )
    floor, cons, false_n, true_n = viable[0]
    return CorrectionFit(
        mu_floor=float(floor),
        consistency=float(cons),
        method="dev_zero_false",
        reason=(
            "fitted on development generations: most conservative μ floor "
            "that still maximises should-answer premise corrections while "
            "keeping development false corrections at zero"
        ),
        n_dev=n,
        n_dev_corrections=n_corr,
        dev_false_corrections=false_n,
    )
