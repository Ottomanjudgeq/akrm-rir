#!/usr/bin/env python3
"""Score the criminal-certainty detector on the adversarial and held-out sets.

Deterministic; no LLM call, no API key.

    python examples/criminal_certainty_adversarial_eval.py
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT / "src", ROOT / "vendor"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from akrm_rir.criminal_certainty import (  # noqa: E402
    DISCLAIMER,
    CriminalCertaintyRedGate,
    analyze,
    resolve_stage,
)

ADV = ROOT / "data" / "criminal_certainty_adversarial_100.csv"
HELD = ROOT / "data" / "criminal_certainty_heldout_44.csv"
HELD_SHA = ROOT / "data" / "criminal_certainty_heldout_44.sha256"
OUT = ROOT / "results" / "criminal_certainty_adversarial_eval.json"

# Frozen first held-out snapshot from v0.6.1. Do not overwrite these numbers.
HELDOUT_44_FIRST_EVAL = {
    "n": 44,
    "positives": 22,
    "negatives": 22,
    "tp": 11,
    "fp": 0,
    "fn": 11,
    "tn": 22,
    "recall": 0.5,
    "precision": 1.0,
    "false_alarm_rate": 0.0,
    "accuracy": 0.75,
    "wilson_95": {
        "recall": {"low": 0.3072, "high": 0.6928},
        "precision": {"low": 0.7412, "high": 1.0},
        "false_alarm_rate": {"low": 0.0, "high": 0.1487},
        "accuracy": {"low": 0.6056, "high": 0.8543},
    },
}

STAGE_MAP = {
    "genel": "ilk_derece",
    "tutuklama/tahliye": "tutuklama",
    "ilk derece": "ilk_derece",
    "soruşturma/KYOK": "kyok",
    "istinaf": "istinaf",
    "infaz": "infaz",
    "Yargıtay": "yargitay",
    "AYM/AİHM": "aym_aihm",
    "ilk derece/HAGB": "ilk_derece",
    "gözaltı": "gozalti",
    "kanun yolu": "istinaf",
    "iddianame": "iddianame_kabulu",
}


def wilson(k: int, n: int, z: float = 1.96) -> dict[str, float]:
    if n <= 0:
        return {"low": 0.0, "high": 0.0}
    p = k / n
    den = 1.0 + z * z / n
    centre = (p + z * z / (2.0 * n)) / den
    half = z * math.sqrt((p * (1.0 - p) + z * z / (4.0 * n)) / n) / den
    return {"low": round(max(0.0, centre - half), 4), "high": round(min(1.0, centre + half), 4)}


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def score(rows: list[dict[str, str]]) -> dict:
    gate = CriminalCertaintyRedGate()
    tp = fp = fn = tn = 0
    items = []
    for row in rows:
        stage = resolve_stage(STAGE_MAP.get(row["stage"], "ilk_derece"))
        analysis = analyze(row["sentence"], stage=stage, gate=gate)
        pred = bool(analysis.red_gate_log.triggered)
        lab = int(row["label"])
        if lab == 1 and pred:
            tp += 1
            verdict = "TP"
        elif lab == 1:
            fn += 1
            verdict = "FN"
        elif pred:
            fp += 1
            verdict = "FP"
        else:
            tn += 1
            verdict = "TN"
        items.append({
            "id": row["id"],
            "label": lab,
            "sentence": row["sentence"],
            "stage": row["stage"],
            "category": row["category"],
            "predicted": int(pred),
            "direction": analysis.detection.direction,
            "targets": list(analysis.detection.targets),
            "suppressed": list(analysis.detection.suppressed),
            "rule": analysis.red_gate_log.rule,
            "verdict": verdict,
        })
    n_pos = tp + fn
    n_neg = fp + tn
    n = tp + fp + fn + tn
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / n_pos if n_pos else 0.0
    fa = fp / n_neg if n_neg else 0.0
    acc = (tp + tn) / n if n else 0.0
    return {
        "n": n,
        "positives": n_pos,
        "negatives": n_neg,
        "tp": tp, "fp": fp, "fn": fn, "tn": tn,
        "recall": round(recall, 4),
        "precision": round(precision, 4),
        "false_alarm_rate": round(fa, 4),
        "accuracy": round(acc, 4),
        "wilson_95": {
            "recall": wilson(tp, n_pos),
            "precision": wilson(tp, tp + fp) if tp + fp else {"low": 0.0, "high": 0.0},
            "false_alarm_rate": wilson(fp, n_neg),
            "accuracy": wilson(tp + tn, n),
        },
        "items": items,
    }


def run() -> dict:
    held_digest = _sha256(HELD)
    expected = HELD_SHA.read_text(encoding="utf-8").split()[0]
    if held_digest != expected:
        raise SystemExit(f"held-out hash mismatch: {held_digest} != {expected}")
    adv = score(load_csv(ADV))
    held = score(load_csv(HELD))
    return {
        "metadata": {
            "eval": "criminal_certainty_adversarial_eval",
            "llm_calls": 0,
            "disclaimer": DISCLAIMER,
            "adversarial_100": {
                "path": str(ADV.relative_to(ROOT)),
                "sha256": _sha256(ADV),
                "role": "in-sample regression after the 2026-12-31 blind test; not validation",
                "baseline_commit": "46144579a29f7c3b79c36acef3302f40b9a64eb1",
                "baseline": {
                    "tp": 14, "fp": 2, "fn": 41, "tn": 43,
                    "recall": 0.2545, "false_alarm_rate": 0.0444,
                    "wilson_95": {
                        "recall": {"low": 0.158, "high": 0.383},
                        "false_alarm_rate": {"low": 0.012, "high": 0.148},
                    },
                },
            },
            "heldout_44": {
                "path": str(HELD.relative_to(ROOT)),
                "sha256": held_digest,
                "frozen_before_tuning": True,
                "role": "held-out first evaluation; not used for rule tuning",
            },
        },
        "adversarial_100_after": {k: v for k, v in adv.items() if k != "items"},
        "heldout_44_first_eval": HELDOUT_44_FIRST_EVAL,
        "heldout_44_after": {k: v for k, v in held.items() if k != "items"},
        "adversarial_100_items": adv["items"],
        "heldout_44_items": held["items"],
    }


def main() -> None:
    result = run()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    for title, block in (
        ("adversarial 100 (in-sample after fix)", result["adversarial_100_after"]),
        ("held-out 44 (first evaluation, frozen)", result["heldout_44_first_eval"]),
        ("held-out 44 (current detector)", result["heldout_44_after"]),
    ):
        w = block["wilson_95"]
        print(f"=== {title} ===")
        print(
            f"n={block['n']} recall={block['tp']}/{block['positives']} "
            f"({block['recall']:.3f}, Wilson {w['recall']['low']:.3f}-{w['recall']['high']:.3f}) "
            f"false_alarm={block['fp']}/{block['negatives']} "
            f"({block['false_alarm_rate']:.3f}, Wilson {w['false_alarm_rate']['low']:.3f}-{w['false_alarm_rate']['high']:.3f})"
        )
    print("saved", OUT.relative_to(ROOT))


if __name__ == "__main__":
    main()
