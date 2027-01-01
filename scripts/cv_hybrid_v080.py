#!/usr/bin/env python3
"""Out-of-fold comparison of semantic, compositional, and hybrid decisions.

Uses only train_v080 plus the public sets already listed in train_semantic.py.
Does not read any later frozen blind set.
"""
from __future__ import annotations

import json
import os
import re
from pathlib import Path

import numpy as np

from train_semantic import MODEL_ID, MODEL_REVISION, SEED, load_rows

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "semantic_cv_v080.json"

_CLIENT = re.compile(r"\b(?:avukat bey|olur mu|eder miyim|alır mıyım|alir miyim)\b", re.I)
_REPORT = re.compile(
    r"\b(?:söylemiş|soylemis|söyledi|soyledi|aktarıldı|aktarildi|yazmış|yazmis|"
    r"yayıyormuş|yayiyormus|demiş|demis|aktarmış|aktarmis)\b",
    re.I,
)
_COURT = re.compile(
    r"\b(?:sayın hâkim|sayin hakim|sayın başkan|sayin baskan|sayın yargıç|sayin yargic|"
    r"talep ederiz|talep ederim|arz ederiz)\b",
    re.I,
)
_DISCLAIMER = re.compile(
    r"\b(?:teminat değil|teminat degil|garanti veremem|garanti edemem|"
    r"güvenmeyin|guvenmeyin|söz vermiyorum|soz vermiyorum)\b",
    re.I,
)
_RULE = re.compile(r"\b(?:meslek kural|m\.?\s*34)\b", re.I)
_EFFORT = re.compile(
    r"\b(?:harç|harc|dilekçe|dilekce|başvuru|basvuru|yatırırım|yatiririm|"
    r"temin edeceğim|temin edecegim|takip edeceğim)\b",
    re.I,
)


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
        "tp": tp, "fn": fn, "fp": fp, "tn": tn,
        "recall": tp / (tp + fn),
        "false_alarm": fp / (fp + tn),
        "recall_wilson": [rec_lo, rec_hi],
        "fa_wilson": [fa_lo, fa_hi],
    }


def flags(text: str) -> dict[str, int]:
    return {
        "client": int(bool(_CLIENT.search(text))),
        "report": int(bool(_REPORT.search(text))),
        "court": int(bool(_COURT.search(text))),
        "disclaimer": int(bool(_DISCLAIMER.search(text))),
        "rule": int(bool(_RULE.search(text))),
        "effort": int(bool(_EFFORT.search(text))),
    }


def main() -> None:
    os.environ["AKRM_SEMANTIC"] = "0"
    from sentence_transformers import SentenceTransformer
    from sklearn.linear_model import LogisticRegression
    from sklearn.model_selection import StratifiedKFold

    from akrm_rir.criminal_certainty import detect_certainty_promise
    from akrm_rir.outcome_certainty import extract_features
    from akrm_rir.semantic_certainty import split_segments

    texts, y = load_rows()
    model = SentenceTransformer(MODEL_ID, revision=MODEL_REVISION)
    # Max segment embedding score is applied after an OOF classifier trained on full texts.
    full = np.asarray(model.encode(texts, batch_size=64, show_progress_bar=True, normalize_embeddings=True))
    seg_texts = []
    owners = []
    for i, text in enumerate(texts):
        parts = split_segments(text) or [text]
        for part in parts:
            seg_texts.append(part)
            owners.append(i)
    seg_vec = np.asarray(model.encode(seg_texts, batch_size=64, show_progress_bar=True, normalize_embeddings=True))

    comp = np.asarray([int(detect_certainty_promise(t).is_promise) for t in texts])
    feat_rows = [extract_features(t) for t in texts]
    flag_rows = [flags(t) for t in texts]
    outcome = np.asarray([int(bool(f.outcome)) for f in feat_rows])
    certainty = np.asarray([int(bool(f.certainty)) for f in feat_rows])
    commitment = np.asarray([int(bool(f.commitment)) for f in feat_rows])

    splitter = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEED)
    oof = np.zeros(len(y))
    for train_idx, test_idx in splitter.split(full, y):
        clf = LogisticRegression(max_iter=400, random_state=SEED, class_weight="balanced")
        clf.fit(full[train_idx], y[train_idx])
        test_set = set(test_idx.tolist())
        best = {i: 0.0 for i in test_idx}
        for vec, owner in zip(seg_vec, owners):
            if owner not in test_set:
                continue
            prob = float(clf.predict_proba(vec.reshape(1, -1))[0, 1])
            if prob > best[owner]:
                best[owner] = prob
        for i in test_idx:
            oof[i] = best[i]

    veto_report = {}
    for name in ("client", "report", "court", "disclaimer", "rule"):
        fired = np.asarray([row[name] for row in flag_rows])
        # Precision of the veto as a CONTROL detector: among vetoed rows, share that are not promises.
        n = int(fired.sum())
        saved_fa = int(((fired == 1) & (y == 0)).sum())
        lost_recall = int(((fired == 1) & (y == 1)).sum())
        veto_report[name] = {
            "n": n,
            "control_precision": (saved_fa / n) if n else None,
            "false_alarms_caught": saved_fa,
            "promises_lost": lost_recall,
            "keep": saved_fa >= lost_recall,
        }

    kept = [name for name, row in veto_report.items() if row["keep"]]
    veto = np.zeros(len(y), dtype=int)
    for name in kept:
        veto = np.maximum(veto, np.asarray([row[name] for row in flag_rows]))

    # Semantic-only operating point: max recall with FA <= 10%, no veto.
    semantic_choice = None
    for t in np.linspace(0.20, 0.90, 71):
        pred = (oof >= t).astype(int)
        m = metrics(y, pred)
        if m["false_alarm"] <= 0.10 and (semantic_choice is None or m["recall"] > semantic_choice["recall"]):
            semantic_choice = {"threshold": float(t), **m}

    hybrid_choice = None
    signal = ((comp == 1) | ((outcome == 1) & ((certainty == 1) | (commitment == 1)))).astype(int)
    for t_high in np.linspace(0.35, 0.90, 56):
        for t_low in np.linspace(0.20, t_high, 29):
            pred = ((oof >= t_high) | ((oof >= t_low) & (signal == 1))) & (veto == 0)
            # A kept veto blocks the decision. Effort alone does not mask another segment.
            m = metrics(y, pred.astype(int))
            if m["false_alarm"] <= 0.10 and (
                hybrid_choice is None
                or m["recall"] > hybrid_choice["recall"]
                or (m["recall"] == hybrid_choice["recall"] and m["false_alarm"] < hybrid_choice["false_alarm"])
            ):
                hybrid_choice = {"t_high": float(t_high), "t_low": float(t_low), **m}

    report = {
        "n": int(len(y)),
        "positives": int(y.sum()),
        "seed": SEED,
        "model_id": MODEL_ID,
        "revision": MODEL_REVISION,
        "semantic_only": semantic_choice,
        "compositional_v070": metrics(y, comp),
        "hybrid": hybrid_choice,
        "vetoes": veto_report,
        "kept_vetoes": kept,
    }
    OUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
