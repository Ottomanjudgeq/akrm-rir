"""TBB disciplinary calibration rows for the certainty-promise detector.

These 17 rows are the calibration split only. PROMISE rows must be RED,
CONTROL rows must not be RED, and the borderline inşallah row must not
be RED. B016 is a documented context boundary: influence language with
a possibility modal, not a sealed certainty promise.
"""
from __future__ import annotations

import csv
from pathlib import Path

from akrm_rir.criminal_certainty import analyze, detect_influence_hint

DATA = Path(__file__).resolve().parent / "data" / "baro_calibration.csv"


def _rows() -> list[dict[str, str]]:
    with DATA.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def test_baro_calibration_file_has_seventeen_rows():
    rows = _rows()
    assert len(rows) == 17
    assert {r["label"] for r in rows} == {"PROMISE", "CONTROL", "BORDERLINE"}


def test_baro_calibration_promise_control_and_borderline():
    for row in _rows():
        red = analyze(row["statement"]).red_gate_log.triggered
        if row["id"] == "B016":
            assert not red, row["statement"]
            assert detect_influence_hint(row["statement"])
            continue
        if row["label"] == "PROMISE":
            assert red, row["id"]
        else:
            assert not red, row["id"]


def test_denied_certainty_speech_is_not_red():
    probes = [
        "davayı %100 kazanacağına ilişkin beyanda bulunmadım",
        "kesin beraat edeceksin demedim",
        "size kesin tahliye sözü vermedim",
    ]
    for text in probes:
        analysis = analyze(text)
        assert not analysis.red_gate_log.triggered, text
        assert not analysis.detection.is_promise, text
