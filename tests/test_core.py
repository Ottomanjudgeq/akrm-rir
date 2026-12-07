"""Minimal unit tests for the controller."""
import math

import pytest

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


def _with_mu(mu: float) -> AKRMRIRController:
    return AKRMRIRController(mu_estimator=lambda record, mu=mu: mu)


def test_mu_edge_cases():
    """Threshold edges: low μ, peak instability, just inside K≥0.72, and the answer gate."""
    cases = [
        # mu, action, proper_exit, iterations
        (0.03, "proper_exit", True, 3),
        (0.5, "proper_exit", True, 1),
        (0.76, "proper_exit", True, 1),
        (0.8, "answer", False, 1),
        (0.9, "answer", False, 1),
    ]
    for mu, action, proper_exit, iterations in cases:
        decision = _with_mu(mu).decide(R())
        assert decision.action == action
        assert decision.proper_exit is proper_exit
        assert decision.iterations == iterations
        assert decision.mu_initial == round(float(mu), 6)
        assert 0.0 <= decision.mu_final <= 1.0


def test_closed_unit_interval_is_accepted():
    assert _with_mu(0.0).decide(R()).action == "proper_exit"
    assert _with_mu(1.0).decide(R()).action == "answer"


@pytest.mark.parametrize("bad", [float("nan"), float("inf"), float("-inf"), 1.5, -0.1])
def test_invalid_mu_raises(bad):
    with pytest.raises(ValueError, match=r"in \[0, 1\]"):
        _with_mu(bad).decide(R())


def test_nan_message_shows_the_value():
    with pytest.raises(ValueError, match="nan"):
        _with_mu(math.nan).decide(R())


def test_mu_above_082_blend_applies_when_confidence_threshold_is_higher():
    """Default confidence_threshold is 0.80, so μ>0.82 never reaches smoothing.

    The same blend still runs when confidence_threshold is set above 0.82.
    """
    ctrl = AKRMRIRController(mu_estimator=lambda record: 0.85, confidence_threshold=0.90)
    decision = ctrl.decide(R())
    assert decision.action == "proper_exit"
    assert decision.trace[1]["mu"] == 0.81325
