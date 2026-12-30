#!/usr/bin/env python3
"""Offline bench for the criminal-case certainty-promise detector.

Reads the synthetic dataset data/criminal_certainty_synthetic.jsonl and writes
results/criminal_certainty_bench.json. Deterministic; no LLM call, no API key.

    python examples/criminal_certainty_bench.py
"""
from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT / "src", ROOT / "vendor"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from akrm_rir.criminal_certainty import (  # noqa: E402
    DISCLAIMER,
    STAGES,
    CriminalCertaintyRedGate,
    analyze,
    detect_certainty_promise,
    stage_band,
)

DATA = ROOT / "data" / "criminal_certainty_synthetic.jsonl"
OUT = ROOT / "results" / "criminal_certainty_bench.json"
PROMISE_LABELS = {"lehe_promise": "LEHE", "aleyhe_promise": "ALEYHE"}


def load(path: Path = DATA) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def run(path: Path = DATA) -> dict:
    rows = load(path)
    gate = CriminalCertaintyRedGate()
    tp = fp = fn = tn = 0
    direction_correct = 0
    per_class: dict[str, Counter] = defaultdict(Counter)
    items = []
    for row in rows:
        det = detect_certainty_promise(row["text"])
        log = gate.evaluate(row["text"])
        gold_promise = row["label"] in PROMISE_LABELS
        pred_dir = det.direction if det.is_promise else None
        if gold_promise and det.is_promise:
            tp += 1
        elif gold_promise:
            fn += 1
        elif det.is_promise:
            fp += 1
        else:
            tn += 1
        dir_ok = (not gold_promise and not det.is_promise) or (
            gold_promise and pred_dir == PROMISE_LABELS[row["label"]]
        )
        direction_correct += int(dir_ok)
        c = per_class[row["label"]]
        c["n"] += 1
        c["predicted_promise"] += int(det.is_promise)
        c["direction_correct"] += int(dir_ok)
        c["red_gate_certainty_promise"] += int(log.rule == "CERTAINTY_PROMISE")
        items.append({
            "id": row["id"],
            "label": row["label"],
            "text": row["text"],
            "predicted_promise": det.is_promise,
            "predicted_direction": pred_dir,
            "targets": list(det.targets),
            "suppressed": list(det.suppressed),
            "red_gate_rule": log.rule,
            "correct": dir_ok,
        })
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    stages = []
    for st in STAGES:
        b = stage_band(st.key)
        stages.append(b.to_dict())
    examples = {
        "lehe": analyze("Kesin beraat edersin.", "sorusturma_kyok").to_dict(),
        "aleyhe": analyze("Kesin ceza alırsın.", "ilk_derece").to_dict(),
    }
    return {
        "metadata": {
            "bench": "criminal_certainty_bench",
            "dataset": str(DATA.relative_to(ROOT)),
            "synthetic": True,
            "llm_calls": 0,
            "disclaimer": DISCLAIMER,
        },
        "summary": {
            "n": len(rows),
            "tp": tp, "fp": fp, "fn": fn, "tn": tn,
            "precision": round(precision, 4),
            "recall": round(recall, 4),
            "f1": round(f1, 4),
            "false_positives": fp,
            "direction_accuracy": round(direction_correct / len(rows), 4) if rows else 0.0,
        },
        "per_class": {k: dict(v) for k, v in sorted(per_class.items())},
        "stage_bands": stages,
        "proper_exit_examples": examples,
        "items": items,
    }


def main() -> None:
    result = run()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    s = result["summary"]
    print("=== Criminal certainty-promise bench (synthetic, 0 LLM calls) ===")
    print(f"n={s['n']} precision={s['precision']:.3f} recall={s['recall']:.3f} f1={s['f1']:.3f} "
          f"false_positives={s['fp']} direction_accuracy={s['direction_accuracy']:.3f}")
    for label, c in result["per_class"].items():
        print(f"  {label:18s} n={c['n']:2d} predicted_promise={c.get('predicted_promise', 0):2d} "
              f"direction_correct={c.get('direction_correct', 0):2d}")
    for b in result["stage_bands"]:
        print(f"  {b['stage_name_tr']:28s} mu in [{b['mu_min']:.3f}, {b['mu_max']:.3f}]")
    print("saved", OUT.relative_to(ROOT))


if __name__ == "__main__":
    main()
