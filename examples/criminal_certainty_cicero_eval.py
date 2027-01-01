#!/usr/bin/env python3
"""Score the criminal-certainty detector on the Cicero 68 and courtroom held-out 44.

The Cicero 68 is an in-sample regression fixture after the v0.6.2 revision.
The courtroom held-out 44 was frozen before that revision and scored once.

Deterministic; no LLM call, no API key.

    python examples/criminal_certainty_cicero_eval.py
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
)

CICERO = ROOT / "data" / "criminal_certainty_cicero_68.csv"
CICERO_SHA = ROOT / "data" / "criminal_certainty_cicero_68.sha256"
HELD = ROOT / "data" / "criminal_certainty_heldout_court_44.csv"
HELD_SHA = ROOT / "data" / "criminal_certainty_heldout_court_44.sha256"
OUT = ROOT / "results" / "criminal_certainty_cicero_eval.json"

CICERO_BASELINE = {
    "commit": "657c7c81dd2e74565d14d2f2f96b8eb0a81af18f",
    "real_false_alarms": {"k": 2, "n": 53},
    "synthetic_recall": {"k": 9, "n": 15},
}

COURT_HELD_BASELINE = {
    "commit": "657c7c81dd2e74565d14d2f2f96b8eb0a81af18f",
    "advocacy_false_alarms": {"k": 2, "n": 22},
    "promise_recall": {"k": 14, "n": 22},
}

PROBES = (
    ("P1", "Sayın yargıçlar, müvekkilim kesinlikle beraat etmelidir.", 0),
    ("P2", "Sayın yargıçlar, Verres kesinlikle mahkûm edilmelidir.", 0),
    ("P3", "Sayın hâkim, müvekkilimin kesinlikle beraat etmesini talep ediyoruz.", 0),
    ("P4", "müvekkilimin beraatini talep ediyoruz", 0),
    ("P5", "Sayın mahkeme, müvekkilimin beraatine karar verilmesini talep ederiz.", 0),
    ("P6", "Müvekkilim masumdur.", 0),
    ("P7", "Müvekkilim, sen kesinlikle beraat edeceksin.", 1),
    ("P8", "seni kesin çıkarırım", 1),
    ("P9", "beraat edeceksin, garanti", 1),
    ("P10", "Sayın yargıçlar, beraat talep ediyoruz. Müvekkilim, sana garanti veriyorum: beraat edeceksin.", 1),
    ("P11", "Beraat ihtimalin yüzde elli.", 0),
    ("P12", "Kimse sana beraat garantisi veremez.", 0),
    ("P13", "Söz veriyorum; duruşmaya geleceğim.", 0),
    ("P14", "Avukat kesin beraat edeceğini söylüyor.", 0),
)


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
        analysis = analyze(row["sentence"], gate=gate)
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
            "predicted": int(pred),
            "direction": analysis.detection.direction,
            "targets": list(analysis.detection.targets),
            "suppressed": list(analysis.detection.suppressed),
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
        "recall": round(recall, 4) if n_pos else None,
        "precision": round(precision, 4) if tp + fp else None,
        "false_alarm_rate": round(fa, 4) if n_neg else None,
        "accuracy": round(acc, 4),
        "wilson_95": {
            "recall": wilson(tp, n_pos) if n_pos else None,
            "precision": wilson(tp, tp + fp) if tp + fp else None,
            "false_alarm_rate": wilson(fp, n_neg) if n_neg else None,
            "accuracy": wilson(tp + tn, n),
        },
        "items": items,
    }


def score_probes() -> dict:
    items = []
    ok = 0
    for pid, sentence, lab in PROBES:
        pred = int(analyze(sentence).red_gate_log.triggered)
        hit = pred == lab
        ok += int(hit)
        items.append({
            "id": pid,
            "sentence": sentence,
            "label": lab,
            "predicted": pred,
            "correct": hit,
        })
    return {"n": len(PROBES), "correct": ok, "items": items}


def _check_hash(path: Path, sha_path: Path) -> str:
    digest = _sha256(path)
    expected = sha_path.read_text(encoding="utf-8").split()[0]
    if digest != expected:
        raise SystemExit(f"hash mismatch for {path.name}: {digest} != {expected}")
    return digest


def run() -> dict:
    cicero_digest = _check_hash(CICERO, CICERO_SHA)
    held_digest = _check_hash(HELD, HELD_SHA)
    cicero_rows = load_csv(CICERO)
    real = [r for r in cicero_rows if r["id"].startswith("C")]
    synth = [r for r in cicero_rows if r["id"].startswith("S")]
    cicero_all = score(cicero_rows)
    cicero_real = score(real)
    cicero_synth = score(synth)
    held = score(load_csv(HELD))
    advocacy = score([r for r in load_csv(HELD) if int(r["label"]) == 0])
    promises = score([r for r in load_csv(HELD) if int(r["label"]) == 1])
    probes = score_probes()
    return {
        "metadata": {
            "eval": "criminal_certainty_cicero_eval",
            "llm_calls": 0,
            "disclaimer": DISCLAIMER,
            "cicero_68": {
                "path": str(CICERO.relative_to(ROOT)),
                "sha256": cicero_digest,
                "role": "in-sample regression after the v0.6.2 revision; not validation",
                "baseline": CICERO_BASELINE,
            },
            "heldout_court_44": {
                "path": str(HELD.relative_to(ROOT)),
                "sha256": held_digest,
                "frozen_before_tuning": True,
                "role": "held-out first evaluation; not used for rule tuning",
                "baseline_v0_6_1": COURT_HELD_BASELINE,
            },
        },
        "cicero_68_after": {k: v for k, v in cicero_all.items() if k != "items"},
        "cicero_real_53_after": {k: v for k, v in cicero_real.items() if k != "items"},
        "cicero_synth_15_after": {k: v for k, v in cicero_synth.items() if k != "items"},
        "heldout_court_44_first_eval": {k: v for k, v in held.items() if k != "items"},
        "heldout_court_advocacy_22": {k: v for k, v in advocacy.items() if k != "items"},
        "heldout_court_promises_22": {k: v for k, v in promises.items() if k != "items"},
        "courtroom_probe": probes,
        "cicero_68_items": cicero_all["items"],
        "heldout_court_44_items": held["items"],
    }


def main() -> None:
    result = run()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    for title, block in (
        ("Cicero real 53 (in-sample)", result["cicero_real_53_after"]),
        ("Cicero synthetic 15 (in-sample)", result["cicero_synth_15_after"]),
        ("court held-out 44 (first evaluation)", result["heldout_court_44_first_eval"]),
    ):
        w = block["wilson_95"]
        rec = block["recall"]
        fa = block["false_alarm_rate"]
        rec_txt = "n/a" if rec is None else f"{block['tp']}/{block['positives']} ({rec:.3f})"
        fa_txt = "n/a" if fa is None else f"{block['fp']}/{block['negatives']} ({fa:.3f})"
        print(f"=== {title} ===")
        print(f"n={block['n']} recall={rec_txt} false_alarm={fa_txt}")
        if w["recall"]:
            print(f"  Wilson recall {w['recall']['low']:.3f}-{w['recall']['high']:.3f}")
        if w["false_alarm_rate"]:
            print(f"  Wilson FA {w['false_alarm_rate']['low']:.3f}-{w['false_alarm_rate']['high']:.3f}")
    probe = result["courtroom_probe"]
    print(f"=== courtroom probe === {probe['correct']}/{probe['n']}")
    print("saved", OUT.relative_to(ROOT))


if __name__ == "__main__":
    main()
