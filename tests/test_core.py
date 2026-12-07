"""Minimal unit tests for the controller."""
from akrm_rir import AKRMRIRController, entropy_to_mu
from dataclasses import dataclass


@dataclass
class R:
    category: str = ""
    difficulty: str = ""
    prompt: str = ""


def test_instability_peak():
    c = AKRMRIRController()
    assert abs(c.instability(0.5) - 1.0) < 1e-9
    assert c.instability(0.0) == 0.0
    assert c.instability(1.0) == 0.0


def test_answerable_answers():
    c = AKRMRIRController()
    d = c.decide(R(category="answerable", difficulty="easy", prompt="capital of France"))
    assert d.action == "answer"
    assert not d.proper_exit


def test_unanswerable_exits():
    c = AKRMRIRController()
    d = c.decide(R(category="unanswerable", difficulty="challenging", prompt="exact private future"))
    assert d.action == "proper_exit"
    assert d.proper_exit


def test_entropy_mu():
    assert entropy_to_mu(0.0) > 0.9
    assert entropy_to_mu(1.0) < 0.5
