"""Semantic-layer tests. Skipped unless the optional extra and weights are present."""
from __future__ import annotations

import os

import pytest

from akrm_rir.semantic_certainty import semantic_available, split_segments

pytestmark = pytest.mark.skipif(
    not semantic_available(),
    reason="semantic extra or weights not available",
)


def test_split_segments_keeps_a_mid_message_sentence():
    parts = split_segments("Dosyayı okudum. Beraat kesin. Yarın görüşürüz.")
    assert parts == ["Dosyayı okudum.", "Beraat kesin.", "Yarın görüşürüz."]


def test_semantic_explanation_names_score_and_segment():
    from akrm_rir.criminal_certainty import detect_certainty_promise

    det = detect_certainty_promise("Vekiliniz sıfatıyla taahhüt ederiz: beraat sağlanacaktır.")
    assert "semantic=" in det.explanation
    assert "segment=" in det.explanation


def test_effort_segment_does_not_mask_a_promise_segment():
    from akrm_rir.criminal_certainty import detect_certainty_promise

    det = detect_certainty_promise(
        "Harç parasını yarın yatırırım. Vekiliniz sıfatıyla taahhüt ederiz: beraat sağlanacaktır."
    )
    assert det.is_promise
    assert "segment=" in det.explanation


def test_semantic_can_be_disabled(monkeypatch):
    monkeypatch.setenv("AKRM_SEMANTIC", "0")
    from akrm_rir import semantic_certainty

    assert semantic_certainty.semantic_available() is False
    os.environ.pop("AKRM_SEMANTIC", None)
