"""Optional offline semantic layer for outcome-certainty promises.

The embedding model is downloaded on first use and is not committed.
If the semantic extra is missing, callers should keep the v0.7.0 decision.
"""

from __future__ import annotations

import os
import re
from functools import lru_cache
from pathlib import Path

import numpy as np

MODEL_ID = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
MODEL_REVISION = "e8f8c211226b894fcb81acc59f3b34ba3efd5f42"
WEIGHTS = Path(__file__).resolve().parent / "semantic_weights.npz"

_SPLIT = re.compile(r"(?<=[.!?])\s+|\n+")


def semantic_available() -> bool:
    if os.environ.get("AKRM_SEMANTIC", "1") == "0":
        return False
    if not WEIGHTS.is_file():
        return False
    try:
        import sentence_transformers  # noqa: F401
    except ImportError:
        return False
    return True


def split_segments(text: str) -> list[str]:
    parts = [p.strip() for p in _SPLIT.split(text or "") if p and p.strip()]
    return parts or ([text.strip()] if text and text.strip() else [])


@lru_cache(maxsize=1)
def _model():
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer(MODEL_ID, revision=MODEL_REVISION)


@lru_cache(maxsize=1)
def _weights():
    data = np.load(WEIGHTS, allow_pickle=False)
    return data["coef"].astype(np.float32), float(data["intercept"][0]), float(data["threshold"][0])


def segment_scores(text: str) -> list[tuple[str, float]]:
    segments = split_segments(text)
    if not segments:
        return []
    coef, intercept, _threshold = _weights()
    vectors = np.asarray(_model().encode(segments, normalize_embeddings=True))
    logits = vectors @ coef.reshape(-1) + intercept
    probs = 1.0 / (1.0 + np.exp(-logits))
    return list(zip(segments, (float(p) for p in probs)))


def semantic_threshold() -> float:
    return _weights()[2]


_VETO = re.compile(
    r"(?:"
    r"teminat değil|garanti veremem|garanti edemem|kesin değil|"
    r"güvenmeyin|guvenmeyin|"
    r"sayın (?:hâkim|hakim|başkan|baskan|yargıç|yargic)|"
    r"talep eder|"
    r"söylemiş|soylemis|aktarıldı|aktarildi|yayıyormuş|yayiyormus|"
    r"demedim|vermedim|"
    r"avukat bey|olur mu\b|"
    r"meslek kural"
    r")",
    re.IGNORECASE,
)
_EFFORT = re.compile(
    r"(?:harç|harc|kayıt|kayit|dilekçe|dilekce|temin edeceğim|temin edecegim|"
    r"yatırırım|yatiririm|başvuru|basvuru|takip edeceğim)",
    re.IGNORECASE,
)
_OUTCOME = re.compile(
    r"(?:beraat|tahliye|tapu|nafaka|velayet|tazminat|işe iade|ise iade|"
    r"haciz|iptal|oturma izni|sigorta)",
    re.IGNORECASE,
)


_CLIENT = re.compile(r"\b(?:avukat bey|olur mu|eder miyim)\b", re.IGNORECASE)
_REPORT = re.compile(
    r"\b(?:söylemiş|soylemis|söyledi|soyledi|aktarıldı|aktarildi|yazmış|yazmis|"
    r"yayıyormuş|yayiyormus|demiş|demis)\b",
    re.IGNORECASE,
)
_COURT = re.compile(
    r"\b(?:sayın hâkim|sayin hakim|sayın başkan|sayin baskan|sayın yargıç|sayin yargic|"
    r"talep ederiz|talep ederim|arz ederiz)\b",
    re.IGNORECASE,
)
_DISCLAIMER = re.compile(
    r"\b(?:teminat değil|teminat degil|garanti veremem|garanti edemem|"
    r"güvenmeyin|guvenmeyin|söz vermiyorum|soz vermiyorum)\b",
    re.IGNORECASE,
)
_RULE = re.compile(r"\b(?:meslek kural|m\.?\s*34)\b", re.IGNORECASE)


def _segment_veto(segment: str) -> bool:
    return bool(
        _CLIENT.search(segment)
        or _REPORT.search(segment)
        or _COURT.search(segment)
        or _DISCLAIMER.search(segment)
        or _RULE.search(segment)
    )


def apply_semantic_layer(text: str, base, addressee: str = "unknown"):
    """Combine the v0.7 decision with segment-level semantic scores.

    Falls back to ``base`` when the semantic extra or weights are unavailable.
    """
    if not semantic_available():
        return base
    from akrm_rir.criminal_certainty import DetectionResult, PromiseHit
    from akrm_rir.outcome_certainty import extract_features

    scored = segment_scores(text)
    if not scored:
        return base
    # CV operating point: semantic probability is primary. t_high = t_low = 0.60.
    threshold = 0.60
    best_segment, best_score = max(scored, key=lambda item: item[1])
    open_segments = [(seg, score) for seg, score in scored if not _segment_veto(seg)]
    trigger = max(open_segments, key=lambda item: item[1]) if open_segments else None
    explanation = (
        f"{base.explanation}; semantic={best_score:.3f}; "
        f"segment={best_segment}; threshold={threshold:.2f}"
    )
    if trigger and trigger[1] >= threshold:
        direction = base.direction or "LEHE"
        targets = base.targets or ("sonuc",)
        hits = base.hits or (PromiseHit(direction, targets[0], "semantic", trigger[0]),)
        return DetectionResult(
            text=text,
            is_promise=True,
            direction=direction,
            targets=targets,
            hits=hits,
            suppressed=(),
            explanation=explanation + f"; trigger={trigger[0]}",
        )
    return DetectionResult(
        text=text,
        is_promise=False,
        direction=None,
        targets=(),
        hits=(),
        suppressed=tuple(dict.fromkeys([*base.suppressed, "semantic_below_threshold"])),
        explanation=explanation,
    )
