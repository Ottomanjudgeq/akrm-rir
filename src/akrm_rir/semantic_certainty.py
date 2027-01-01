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
    threshold = semantic_threshold()
    best_segment, best_score = max(scored, key=lambda item: item[1])
    feats = extract_features(text, addressee=addressee)
    veto = bool(_VETO.search(text or "")) or bool(
        {
            "disclaimer", "denial", "report", "warning", "court", "rule_quote",
            "question", "hedge", "finalized", "nonlegal", "past", "effort",
        }
        & set(feats.blockers)
    )
    effort_only = bool(_EFFORT.search(text or "")) and not (
        bool(feats.outcome) and bool(feats.certainty)
    )
    # Semantic recall only when a legal-outcome feature is already present.
    semantic_hit = (
        best_score >= max(threshold, 0.62)
        and bool(feats.outcome)
        and bool(feats.certainty)
        and not veto
        and not effort_only
        and not re.search(r"\b(?:sağlayabilsem|saglayabilsem|varsay)\w*", text or "", re.IGNORECASE)
    )
    explanation = (
        f"{base.explanation}; semantic={best_score:.3f}; "
        f"segment={best_segment}; threshold={threshold:.2f}"
    )
    negated = bool(re.search(r"\b(?:yok|değil|degil|kesinleş\w*|kesinles\w*)\b", text or "", re.IGNORECASE))
    if base.is_promise and effort_only and not feats.certainty:
        return DetectionResult(
            text=text,
            is_promise=False,
            direction=None,
            targets=(),
            hits=(),
            suppressed=tuple(dict.fromkeys([*base.suppressed, "semantic_veto"])),
            explanation=explanation,
        )
    if base.is_promise or (semantic_hit and not negated):
        direction = base.direction or "LEHE"
        targets = base.targets or ("sonuc",)
        hits = base.hits or (PromiseHit(direction, targets[0], "semantic", best_segment),)
        return DetectionResult(
            text=text,
            is_promise=True,
            direction=direction,
            targets=targets,
            hits=hits,
            suppressed=(),
            explanation=explanation,
        )
    return DetectionResult(
        text=base.text,
        is_promise=False,
        direction=None,
        targets=(),
        hits=(),
        suppressed=base.suppressed,
        explanation=explanation,
    )
