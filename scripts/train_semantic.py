#!/usr/bin/env python3
"""Train the v0.8 semantic classifier. Seed and model revision are pinned."""
from __future__ import annotations

import csv
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
MODEL_ID = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
MODEL_REVISION = "e8f8c211226b894fcb81acc59f3b34ba3efd5f42"
SEED = 20270101
OUT = ROOT / "src" / "akrm_rir" / "semantic_weights.npz"
METRICS = ROOT / "docs" / "semantic_train_v081.json"

PUBLIC = [
    (ROOT / "data" / "dev_v070.csv", "text", "label"),
    (ROOT / "data" / "criminal_certainty_adversarial_100.csv", "sentence", "label"),
    (ROOT / "data" / "criminal_certainty_cicero_68.csv", "sentence", "label"),
    (ROOT / "data" / "criminal_certainty_heldout_44.csv", "sentence", "label"),
    (ROOT / "data" / "criminal_certainty_heldout_court_44.csv", "sentence", "label"),
    (ROOT / "results" / "tbb_discipline" / "baro_frozen.csv", "statement", "label"),
    (ROOT / "results" / "blind_60" / "heldout_v064.csv", "sentence", "label"),
    (ROOT / "results" / "blind_120" / "blind_v070.csv", "text", "label"),
]


def _label(value: str) -> int | None:
    text = str(value).strip().upper()
    if text in {"1", "PROMISE", "LEHE_PROMISE", "ALEYHE_PROMISE"}:
        return 1
    if text in {"0", "CONTROL", "BORDERLINE", "HEDGED", "QUESTION", "NEGATED_OR_QUOTED", "UNRELATED"}:
        return 0
    return None


def load_rows() -> tuple[list[str], np.ndarray]:
    texts: list[str] = []
    labels: list[int] = []
    for train_name in ("train_v080.csv", "train_v081.csv"):
        path = ROOT / "data" / train_name
        if not path.is_file():
            continue
        with path.open(encoding="utf-8", newline="") as fh:
            for row in csv.DictReader(fh):
                texts.append(row["text"])
                labels.append(1 if row["label"] == "PROMISE" else 0)
    for path, text_key, label_key in PUBLIC:
        with path.open(encoding="utf-8", newline="") as fh:
            for row in csv.DictReader(fh):
                lab = _label(row[label_key])
                if lab is None:
                    continue
                texts.append(row[text_key])
                labels.append(lab)
    return texts, np.asarray(labels, dtype=np.int64)


def main() -> None:
    from sentence_transformers import SentenceTransformer
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import roc_auc_score
    from sklearn.model_selection import StratifiedKFold

    texts, y = load_rows()
    model = SentenceTransformer(MODEL_ID, revision=MODEL_REVISION)
    x = np.asarray(model.encode(texts, batch_size=64, show_progress_bar=True, normalize_embeddings=True))
    splitter = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEED)
    fold_scores = []
    oof = np.zeros(len(y))
    for train_idx, test_idx in splitter.split(x, y):
        clf = LogisticRegression(max_iter=400, random_state=SEED, class_weight="balanced")
        clf.fit(x[train_idx], y[train_idx])
        oof[test_idx] = clf.predict_proba(x[test_idx])[:, 1]
        fold_scores.append(float(roc_auc_score(y[test_idx], oof[test_idx])))
    # Threshold chosen on out-of-fold scores only: maximize F1.
    best = (0.5, -1.0)
    for threshold in np.linspace(0.30, 0.80, 26):
        pred = oof >= threshold
        tp = int(((pred == 1) & (y == 1)).sum())
        fp = int(((pred == 1) & (y == 0)).sum())
        fn = int(((pred == 0) & (y == 1)).sum())
        precision = tp / (tp + fp) if tp + fp else 0.0
        recall = tp / (tp + fn) if tp + fn else 0.0
        f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
        if f1 > best[1]:
            best = (float(threshold), float(f1))
    threshold = best[0]
    pred = oof >= threshold
    tp = int(((pred == 1) & (y == 1)).sum())
    fp = int(((pred == 1) & (y == 0)).sum())
    fn = int(((pred == 0) & (y == 1)).sum())
    tn = int(((pred == 0) & (y == 0)).sum())
    final = LogisticRegression(max_iter=400, random_state=SEED, class_weight="balanced")
    final.fit(x, y)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    np.savez(
        OUT,
        coef=final.coef_.astype(np.float32),
        intercept=final.intercept_.astype(np.float32),
        threshold=np.asarray([threshold], dtype=np.float32),
        model_id=np.asarray([MODEL_ID]),
        revision=np.asarray([MODEL_REVISION]),
        seed=np.asarray([SEED]),
    )
    metrics = {
        "n": int(len(y)),
        "positives": int(y.sum()),
        "seed": SEED,
        "model_id": MODEL_ID,
        "revision": MODEL_REVISION,
        "cv_folds": 5,
        "cv_auc_mean": float(np.mean(fold_scores)),
        "cv_auc_folds": fold_scores,
        "threshold": threshold,
        "oof_tp": tp,
        "oof_fn": fn,
        "oof_fp": fp,
        "oof_tn": tn,
        "oof_recall": tp / (tp + fn),
        "oof_false_alarm": fp / (fp + tn),
    }
    METRICS.write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()
