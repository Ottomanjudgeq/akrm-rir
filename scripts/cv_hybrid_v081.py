#!/usr/bin/env python3
"""Message-level out-of-fold evaluation of the v0.8.1 hybrid.

Folds are split by message. The frozen 150-item set is not read.
"""
from __future__ import annotations

import json
import os
from pathlib import Path

import numpy as np

from train_semantic import MODEL_ID, MODEL_REVISION, SEED, load_rows

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "semantic_cv_v082.json"


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    den = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = z * ((p * (1 - p) / n + z * z / (4 * n * n)) ** 0.5) / den
    return (centre - half, centre + half)


def metrics(y: np.ndarray, pred: np.ndarray) -> dict:
    tp = int(((pred == 1) & (y == 1)).sum())
    fn = int(((pred == 0) & (y == 1)).sum())
    fp = int(((pred == 1) & (y == 0)).sum())
    tn = int(((pred == 0) & (y == 0)).sum())
    rec_lo, rec_hi = wilson(tp, tp + fn)
    fa_lo, fa_hi = wilson(fp, fp + tn)
    return {
        "n": int(len(y)),
        "tp": tp,
        "fn": fn,
        "fp": fp,
        "tn": tn,
        "recall": (tp / (tp + fn)) if tp + fn else 0.0,
        "false_alarm": (fp / (fp + tn)) if fp + tn else 0.0,
        "recall_wilson": [rec_lo, rec_hi],
        "fa_wilson": [fa_lo, fa_hi],
    }


def is_multi(text: str) -> bool:
    from akrm_rir.semantic_certainty import split_segments

    return len(split_segments(text)) >= 2


def decide(text: str, base_promise: bool, windows: list[tuple[str, float]], threshold: float) -> bool:
    import re as _re
    from akrm_rir.semantic_certainty import (
        _LEGAL_NOUN,
        _QUOTE,
        client_attributed,
        formal_undertaking,
        has_legal_outcome,
        lawyer_reported_promise,
        message_blocks_promotion,
        outcome_orientation,
        process_only,
        rhetorical_certainty,
        segment_can_promote,
    )

    if formal_undertaking(text) and not client_attributed(text) and (
        base_promise or has_legal_outcome(text) or outcome_orientation(text)
    ):
        return True
    blocked = message_blocks_promotion(text)
    disciplinary_quote = bool(
        _re.search(r"\b(?:şikâyet olunan|sikayet olunan)\b", text or "", _re.I)
        and _QUOTE.search(text or "")
        and outcome_orientation(text)
    )
    if (
        (lawyer_reported_promise(text) or disciplinary_quote)
        and not client_attributed(text)
        and (has_legal_outcome(text) or outcome_orientation(text))
        and (not blocked or blocked == "quoted_report")
    ):
        return True
    previous_lawyer = bool(_re.search(r"\b(?:önceki|onceki|eski)\s+(?:avukat|vekil)\w*", text or "", _re.I))
    disciplinary = bool(_re.search(r"\b(?:şikâyet|sikayet|disiplin)\w*", text or "", _re.I))
    if base_promise and not blocked and not client_attributed(text) and not process_only(text) and not (
        previous_lawyer and not disciplinary
    ):
        return True
    if blocked or client_attributed(text):
        return False
    eligible = [(seg, score) for seg, score in windows if segment_can_promote(seg)]
    trigger = max(eligible, key=lambda item: item[1]) if eligible else None
    explicit_guarantee = bool(
        _re.search(
            r"\b(?:garanti ediyorum|garanti ederim|garanti veriyorum|taahhüt eder|taahhut eder|kefilim)\b",
            text or "",
            _re.I,
        )
        and (outcome_orientation(text) or _LEGAL_NOUN.search(text or ""))
        and not process_only(text)
    )
    rhetorical_hit = rhetorical_certainty(text)
    return bool(rhetorical_hit or explicit_guarantee or (trigger and trigger[1] >= threshold))


def main() -> None:
    os.environ["AKRM_SEMANTIC"] = "0"
    from sentence_transformers import SentenceTransformer
    from sklearn.linear_model import LogisticRegression
    from sklearn.model_selection import StratifiedKFold

    from akrm_rir.criminal_certainty import detect_certainty_promise
    from akrm_rir.semantic_certainty import sentence_windows, split_segments

    texts, y = load_rows()
    model = SentenceTransformer(MODEL_ID, revision=MODEL_REVISION)
    full = np.asarray(model.encode(texts, batch_size=64, show_progress_bar=True, normalize_embeddings=True))

    window_texts: list[str] = []
    owners: list[int] = []
    for i, text in enumerate(texts):
        parts = sentence_windows(text) or split_segments(text) or [text]
        for part in parts:
            window_texts.append(part)
            owners.append(i)
    window_vec = np.asarray(
        model.encode(window_texts, batch_size=64, show_progress_bar=True, normalize_embeddings=True)
    )
    comp = np.asarray([int(detect_certainty_promise(t).is_promise) for t in texts])
    multi = np.asarray([is_multi(t) for t in texts])

    splitter = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEED)
    oof_windows: list[list[tuple[str, float]]] = [[] for _ in texts]
    for train_idx, test_idx in splitter.split(full, y):
        clf = LogisticRegression(max_iter=400, random_state=SEED, class_weight="balanced")
        clf.fit(full[train_idx], y[train_idx])
        test_set = set(int(i) for i in test_idx)
        scored: dict[int, list[tuple[str, float]]] = {int(i): [] for i in test_idx}
        for vec, owner, part in zip(window_vec, owners, window_texts):
            if owner not in test_set:
                continue
            prob = float(clf.predict_proba(vec.reshape(1, -1))[0, 1])
            scored[owner].append((part, prob))
        for i in test_idx:
            oof_windows[int(i)] = scored[int(i)]

    chosen = None
    unconstrained = None
    for threshold in np.linspace(0.40, 0.85, 46):
        pred = np.asarray(
            [
                int(decide(texts[i], bool(comp[i]), oof_windows[i], float(threshold)))
                for i in range(len(texts))
            ]
        )
        overall = metrics(y, pred)
        multi_m = metrics(y[multi], pred[multi])
        single_m = metrics(y[~multi], pred[~multi])
        candidate = {
            "threshold": float(threshold),
            "overall": overall,
            "single_sentence": single_m,
            "multi_sentence": multi_m,
        }
        if unconstrained is None or (
            overall["false_alarm"] <= 0.10 and overall["recall"] > unconstrained["overall"]["recall"]
        ) or (
            unconstrained["overall"]["false_alarm"] > 0.10
            and overall["false_alarm"] < unconstrained["overall"]["false_alarm"]
        ):
            unconstrained = candidate
        if overall["false_alarm"] <= 0.10 and multi_m["false_alarm"] <= 0.10:
            if chosen is None or overall["recall"] > chosen["overall"]["recall"] or (
                overall["recall"] == chosen["overall"]["recall"]
                and overall["false_alarm"] < chosen["overall"]["false_alarm"]
            ):
                chosen = {
                    "threshold": float(threshold),
                    "overall": overall,
                    "single_sentence": single_m,
                    "multi_sentence": multi_m,
                }

    prior = {}
    prior_path = ROOT / "docs" / "semantic_cv_v080.json"
    if prior_path.is_file():
        prior = json.loads(prior_path.read_text(encoding="utf-8")).get("hybrid", {})

    report = {
        "n": int(len(y)),
        "positives": int(y.sum()),
        "multi_sentence": int(multi.sum()),
        "single_sentence": int((~multi).sum()),
        "seed": SEED,
        "model_id": MODEL_ID,
        "revision": MODEL_REVISION,
        "folds": "stratified by message",
        "hybrid_v080": prior,
        "hybrid": chosen,
        "best_under_overall_fa": unconstrained,
        "compositional_v070": metrics(y, comp),
    }
    OUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
