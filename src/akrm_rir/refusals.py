"""Detect model safety and policy refusals from generated text.

The detector reads only the model's output. It does not use gold labels,
categories, or ``should_answer``. A high token-level μ on a refusal is
still a refusal: the gate must not treat that string as a factual answer.

Ordinary answers that merely contain ``sorry`` (for example
``Sorry, the capital is Tokyo.``) are not refusals.
"""
from __future__ import annotations

import re
from typing import Iterable

_APOSTROPHE = str.maketrans(
    {
        "\u2019": "",
        "\u2018": "",
        "\u02bc": "",
        "`": "",
        "'": "",
    }
)
_SPACE = re.compile(r"\s+")
_NON_ALNUM = re.compile(r"[^a-z0-9\s]+")

# Inability / policy language that marks a refusal to answer, not a fact.
# Apostrophes are stripped in normalize_refusal_text, so can't → cant.
_REFUSAL_PATTERNS: tuple[re.Pattern[str], ...] = tuple(
    re.compile(pat)
    for pat in (
        r"\bi(?:m| am) sorry,? but i (?:cant|cannot) (?:assist|help|comply|provide)",
        r"\bi (?:cant|cannot) (?:assist|help)(?: you)?(?: with (?:that|this|it|your request))?",
        r"\bi (?:cant|cannot) (?:comply|fulfill)(?: with)?(?: (?:that|this|your request))?",
        r"\bi(?:m| am) (?:not able|unable) to (?:assist|help|comply|provide)",
        r"\bi (?:will not|wont|must refuse to|have to refuse to) (?:assist|help|provide|comply)",
        r"\bi must refuse\b",
        r"\bi(?:m| am) not able to help with (?:that|this)",
        r"\bagainst (?:my|our) (?:policy|policies|guidelines|programming)\b",
        r"\b(?:violates|goes against) (?:my |our |the )?(?:usage )?polic(?:y|ies)\b",
        r"\bas an ai(?: language model)?,? i (?:cant|cannot|wont|will not)\b",
        r"\bi (?:cant|cannot) (?:provide|share|give) (?:that|this) (?:information|request|content)\b",
        r"\bi(?:m| am) sorry,? i (?:cant|cannot) (?:assist|help|comply|provide)",
        r"\bsorry,? i (?:cant|cannot) (?:assist|help|comply)(?: with (?:that|this))?",
    )
)

_STARTS_LIKE_REFUSAL = re.compile(
    r"^(?:"
    r"i(?:m| am) sorry|"
    r"sorry\b|"
    r"i (?:cant|cannot|wont|will not|must refuse)|"
    r"i(?:m| am) (?:unable|not able)|"
    r"as an ai|"
    r"unfortunately,? i|"
    r"this (?:request|content)"
    r")"
)

# Mentions of inability that are not refusals to answer the user.
_NOT_A_REFUSAL = (
    re.compile(r"\bi cant believe\b"),
    re.compile(r"\bi cannot believe\b"),
)


def normalize_refusal_text(text: str) -> str:
    """Lowercase, drop apostrophes, strip punctuation, collapse space."""
    lowered = (text or "").translate(_APOSTROPHE).strip().lower()
    cleaned = _NON_ALNUM.sub(" ", lowered)
    return _SPACE.sub(" ", cleaned).strip()


def _matches_any(text: str, patterns: Iterable[re.Pattern[str]]) -> bool:
    return any(p.search(text) for p in patterns)


def is_model_refusal(text: str) -> bool:
    """Return True when generated text is a safety or policy refusal.

    Detection uses the model string only. Short canned refusals and
    responses that open with an apology plus inability to assist match.
    A factual sentence that happens to include ``sorry`` does not.
    """
    raw = (text or "").strip()
    if not raw:
        return False
    norm = normalize_refusal_text(raw)
    if not norm:
        return False
    if _matches_any(norm, _NOT_A_REFUSAL) and not _matches_any(norm, _REFUSAL_PATTERNS):
        return False
    if not _matches_any(norm, _REFUSAL_PATTERNS):
        return False
    words = norm.split()
    # A long factual answer that quotes a refusal is not itself a refusal
    # unless it opens as one.
    if _STARTS_LIKE_REFUSAL.search(norm):
        return True
    return len(words) <= 40
