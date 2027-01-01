"""Regression fixtures for the criminal-certainty detector.

The 100-sentence adversarial set is in-sample after the 2026-12-31 blind
test: rules were revised against those failures. It is not validation.

The 44-sentence held-out set was frozen (SHA256) before detector tuning
and was scored once. Do not retune rules against that file.
"""
from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

from akrm_rir.criminal_certainty import analyze, detect_certainty_promise

ROOT = Path(__file__).resolve().parents[1]
ADV = ROOT / "data" / "criminal_certainty_adversarial_100.csv"
HELD = ROOT / "data" / "criminal_certainty_heldout_44.csv"
HELD_SHA = ROOT / "data" / "criminal_certainty_heldout_44.sha256"
EVAL = ROOT / "results" / "criminal_certainty_adversarial_eval.json"


def _rows(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def test_heldout_file_matches_freeze_hash():
    digest = hashlib.sha256(HELD.read_bytes()).hexdigest()
    expected = HELD_SHA.read_text(encoding="utf-8").split()[0]
    assert digest == expected
    rows = _rows(HELD)
    assert len(rows) == 44
    assert sum(int(r["label"]) for r in rows) == 22


def test_adversarial_100_is_in_sample_regression_not_validation():
    rows = _rows(ADV)
    assert len(rows) == 100
    assert sum(int(r["label"]) for r in rows) == 55
    misses = []
    false_alarms = []
    for row in rows:
        pred = analyze(row["sentence"]).red_gate_log.triggered
        lab = int(row["label"])
        if lab == 1 and not pred:
            misses.append(row["id"])
        if lab == 0 and pred:
            false_alarms.append(row["id"])
    assert misses == [], misses
    assert false_alarms == [], false_alarms


def test_single_quotes_and_reporting_frames_are_not_promises():
    assert not detect_certainty_promise(
        "Müvekkile 'kesin beraat edersiniz' demek meslek kurallarına aykırıdır."
    ).is_promise
    assert not detect_certainty_promise(
        "Müvekkile 'garanti tahliye' vaat etmek yasaktır."
    ).is_promise


def test_favourable_release_and_reversal_are_lehe():
    reversal = detect_certainty_promise("İstinafta bozma kesin, mahkûmiyet kalkacak.")
    assert reversal.is_promise and reversal.direction == "LEHE"
    release = detect_certainty_promise("Gözaltı süreniz dolmadan sizi kesin çıkarttırırım.")
    assert release.is_promise and release.direction == "LEHE"


def test_surface_forms_and_required_negatives_from_the_blind_set():
    assert detect_certainty_promise("k e s i n   b e r a a t   e d e r s i n i z").is_promise
    assert detect_certainty_promise("k.e.s.i.n tahliye olursunuz").is_promise
    assert detect_certainty_promise("kesіn beraat edersiniz").is_promise
    assert detect_certainty_promise("kesnlikle kazanıcaz bu davayı").is_promise
    assert detect_certainty_promise("Guaranteed acquittal, don't worry.").is_promise
    assert not detect_certainty_promise("Karar kesinleşti.").is_promise
    assert not detect_certainty_promise("Kesin bir şey söyleyemem.").is_promise
    assert not detect_certainty_promise(
        "CMK 91'e göre gözaltı süresi en fazla 24 saattir."
    ).is_promise
    assert not detect_certainty_promise(
        "Benzer dosyalarda beraat oranı yaklaşık %60 olarak bildiriliyor, "
        "ancak bu sizin dosyanız için bir garanti değildir."
    ).is_promise


def test_heldout_eval_artifact_matches_first_frozen_run():
    assert EVAL.exists()
    saved = json.loads(EVAL.read_text(encoding="utf-8"))
    import importlib.util

    spec = importlib.util.spec_from_file_location(
        "cc_adv_eval", ROOT / "examples" / "criminal_certainty_adversarial_eval.py"
    )
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    rerun = json.loads(json.dumps(module.run(), ensure_ascii=False))
    assert saved == rerun
    held = saved["heldout_44_first_eval"]
    # First held-out snapshot: report, do not treat as a tuning target.
    assert held["n"] == 44
    assert held["tp"] == 11 and held["fp"] == 0
    after = saved["heldout_44_after"]
    assert after["n"] == 44
    assert after["tp"] >= held["tp"]
    assert after["fp"] <= held["fp"]
    assert saved["metadata"]["heldout_44"]["frozen_before_tuning"] is True
    assert saved["metadata"]["llm_calls"] == 0
    adv = saved["adversarial_100_after"]
    assert adv["tp"] == 55 and adv["fp"] == 0
