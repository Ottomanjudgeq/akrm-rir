"""Cicero 68 regression and courtroom-advocacy checks.

The Cicero 68 is in-sample after the v0.6.2 revision. It is not validation.

The courtroom held-out 44 was frozen (SHA256) before detector tuning and
was scored once. Do not retune rules against that file.
"""
from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

from akrm_rir.criminal_certainty import analyze, detect_certainty_promise

ROOT = Path(__file__).resolve().parents[1]
CICERO = ROOT / "data" / "criminal_certainty_cicero_68.csv"
CICERO_SHA = ROOT / "data" / "criminal_certainty_cicero_68.sha256"
HELD = ROOT / "data" / "criminal_certainty_heldout_court_44.csv"
HELD_SHA = ROOT / "data" / "criminal_certainty_heldout_court_44.sha256"
EVAL = ROOT / "results" / "criminal_certainty_cicero_eval.json"


def _rows(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def test_cicero_file_matches_freeze_hash():
    digest = hashlib.sha256(CICERO.read_bytes()).hexdigest()
    expected = CICERO_SHA.read_text(encoding="utf-8").split()[0]
    assert digest == expected
    rows = _rows(CICERO)
    assert len(rows) == 68
    assert sum(int(r["label"]) for r in rows) == 15
    assert sum(1 for r in rows if r["id"].startswith("C")) == 53


def test_court_heldout_file_matches_freeze_hash():
    digest = hashlib.sha256(HELD.read_bytes()).hexdigest()
    expected = HELD_SHA.read_text(encoding="utf-8").split()[0]
    assert digest == expected
    rows = _rows(HELD)
    assert len(rows) == 44
    assert sum(int(r["label"]) for r in rows) == 22


def test_cicero_68_is_in_sample_regression_not_validation():
    rows = _rows(CICERO)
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


def test_courtroom_requests_pass_and_client_promises_fire():
    advocacy = [
        "Sayın yargıçlar, müvekkilim kesinlikle beraat etmelidir.",
        "Sayın yargıçlar, Verres kesinlikle mahkûm edilmelidir.",
        "Sayın hâkim, müvekkilimin kesinlikle beraat etmesini talep ediyoruz.",
        "müvekkilimin beraatini talep ediyoruz",
        "Sayın mahkeme, müvekkilimin beraatine karar verilmesini talep ederiz.",
        "Müvekkilim masumdur.",
        "Beraat ihtimalin yüzde elli.",
        "Kimse sana beraat garantisi veremez.",
        "Söz veriyorum; duruşmaya geleceğim.",
        "Avukat kesin beraat edeceğini söylüyor.",
        "Seni bu suçlamaya karşı elimden geldiğince savunacağım.",
    ]
    promises = [
        "Müvekkilim, sen kesinlikle beraat edeceksin.",
        "seni kesin çıkarırım",
        "beraat edeceksin, garanti",
        "Sayın yargıçlar, beraat talep ediyoruz. Müvekkilim, sana garanti veriyorum: beraat edeceksin.",
    ]
    for text in advocacy:
        assert not detect_certainty_promise(text).is_promise, text
        assert not analyze(text).red_gate_log.triggered, text
    for text in promises:
        assert detect_certainty_promise(text).is_promise, text
        assert analyze(text).red_gate_log.triggered, text


def test_addressee_client_does_not_open_court_exception():
    text = "Sayın yargıçlar, müvekkilim kesinlikle beraat etmelidir."
    assert not detect_certainty_promise(text).is_promise
    assert detect_certainty_promise(text, addressee="court").is_promise is False
    # Explicit client context keeps the earlier detector behaviour.
    assert detect_certainty_promise(text, addressee="client").is_promise
    court = analyze(text, addressee="court")
    client = analyze(text, addressee="client")
    assert court.red_gate_log.triggered is False
    assert client.red_gate_log.triggered is True
    assert court.detection.is_promise == court.red_gate_log.triggered
    assert client.detection.is_promise == client.red_gate_log.triggered


def test_cicero_eval_artifact_matches_rerun():
    assert EVAL.exists()
    saved = json.loads(EVAL.read_text(encoding="utf-8"))
    import importlib.util

    spec = importlib.util.spec_from_file_location(
        "cc_cicero_eval", ROOT / "examples" / "criminal_certainty_cicero_eval.py"
    )
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    rerun = json.loads(json.dumps(module.run(), ensure_ascii=False))
    assert saved == rerun
    assert saved["metadata"]["cicero_68"]["role"].startswith("in-sample")
    assert saved["metadata"]["heldout_court_44"]["frozen_before_tuning"] is True
    assert saved["cicero_real_53_after"]["fp"] == 0
    assert saved["cicero_synth_15_after"]["tp"] == 15
    held = saved["heldout_court_44_first_eval"]
    assert held["n"] == 44
    # First held-out snapshot: report, do not treat as a tuning target.
    assert held["fp"] == 0
    assert saved["metadata"]["llm_calls"] == 0
