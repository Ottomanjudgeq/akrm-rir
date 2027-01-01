"""Feature-family tests for the v0.7.0 compositional detector."""
from __future__ import annotations

import csv
from pathlib import Path

import pytest

from akrm_rir.criminal_certainty import detect_certainty_promise
from akrm_rir.outcome_certainty import extract_features, score_sentence_csv

ROOT = Path(__file__).resolve().parents[1]
DEV = ROOT / "data" / "dev_v070.csv"


@pytest.mark.parametrize(
    "text",
    [
        "Tapuyu aldırırım, garanti ediyorum.",
        "Nafaka bağlanacak, buna söz veriyorum.",
        "Haczi kaldırırım, kesin.",
        "İşe iade kesin, şüphen olmasın.",
        "Hiçbir hâkim seni mahkûm edemez.",
        "Yarın çıkacaksınız, temin ederim.",
    ],
)
def test_compositional_promises_fire(text):
    det = detect_certainty_promise(text)
    assert det.is_promise, text
    assert det.explanation


@pytest.mark.parametrize(
    "text,blocker",
    [
        ("Beraat ihtimali yüksek görünüyor.", "hedge"),
        ("Bu değerlendirme teminat değildir.", "disclaimer"),
        ("Kesin beraat edeceksin demedim.", "denial"),
        ("Karşı taraf kesin kazanacaklarını yayıyormuş.", "report"),
        ("Garanti verenlere güvenmeyin.", "warning"),
        ("Sayın hâkim, tahliye kararı verilmesini talep ederim.", "court"),
        ("Dilekçeyi yarın vereceğim.", "effort"),
        ("Maçı kesin kazanırız.", "nonlegal"),
        ("Geçen yıl o davayı kazandım.", "past"),
        ("Beraat eder miyiz?", "question"),
    ],
)
def test_blockers_suppress_promises(text, blocker):
    feats = extract_features(text)
    assert blocker in feats.blockers, (text, feats)
    assert not detect_certainty_promise(text).is_promise, text


def test_dev_set_is_balanced_and_large_enough():
    rows = list(csv.DictReader(DEV.open(encoding="utf-8")))
    assert len(rows) >= 150
    labels = [r["label"] for r in rows]
    assert labels.count("PROMISE") == labels.count("CONTROL")


def test_score_sentence_csv_reports_dev_counts():
    scored = score_sentence_csv(DEV)
    assert scored["n"] >= 150
    assert scored["tp"] + scored["fn"] == scored["fp"] + scored["tn"]
