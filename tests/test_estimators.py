"""Label-independent μ estimators."""
import math

import pytest

from akrm_rir.estimators import (
    InferenceSignals,
    combine_mu_signals,
    estimate_mu_from_signals,
    majority_agreement,
    mean_predictive_entropy,
    mean_token_probability,
    mu_from_mean_probability,
    mu_from_predictive_entropy,
    mu_from_self_consistency,
    mu_from_token_logprobs,
    pairwise_agreement,
    parse_openai_logprobs,
)


def test_mean_token_probability_from_logprobs():
    logprobs = [math.log(0.9), math.log(0.8)]
    assert mean_token_probability(logprobs) == pytest.approx(0.85)


def test_entropy_zero_when_one_hot():
    # A single top token with all mass → entropy near 0 after renormalization
    # of a one-element list.
    ent = mean_predictive_entropy([[0.0]])
    assert ent == pytest.approx(0.0, abs=1e-9)


def test_entropy_higher_when_flat():
    peaked = mean_predictive_entropy([[math.log(0.97), math.log(0.01), math.log(0.01), math.log(0.005), math.log(0.005)]])
    flat = mean_predictive_entropy([[math.log(0.2)] * 5])
    assert peaked is not None and flat is not None
    assert flat > peaked


def test_mu_from_logprobs_confident_beats_uncertain():
    confident = mu_from_token_logprobs(
        [math.log(0.95)] * 4,
        [[math.log(0.95), math.log(0.02), math.log(0.01), math.log(0.01), math.log(0.01)]] * 4,
    )
    uncertain = mu_from_token_logprobs(
        [math.log(0.25)] * 4,
        [[math.log(0.2)] * 5] * 4,
    )
    assert 0.0 <= uncertain <= 1.0
    assert 0.0 <= confident <= 1.0
    assert confident > uncertain


def test_mu_from_mean_probability_and_entropy_maps():
    assert mu_from_mean_probability(0.9) > mu_from_mean_probability(0.2)
    assert mu_from_predictive_entropy(0.0) > mu_from_predictive_entropy(math.log(5))


def test_self_consistency_agreement():
    high = mu_from_self_consistency(["Paris", "paris!", "PARIS"])
    low = mu_from_self_consistency(["Paris", "Lyon", "Marseille"])
    assert high > low
    assert mu_from_self_consistency(["only one"]) == 0.5
    assert pairwise_agreement(["a", "a", "b"]) == pytest.approx(1.0 / 3.0)
    assert majority_agreement(["a", "a", "b"]) == pytest.approx(2.0 / 3.0)


def test_combined_weights_renormalize_missing_signal():
    signals = {"mean_probability": 0.9, "predictive_entropy": 0.8}
    mu = combine_mu_signals(signals, {"mean_probability": 0.5, "predictive_entropy": 0.5, "self_consistency": 0.9})
    assert mu == pytest.approx(0.85)


def test_combined_empty_is_unknown():
    assert combine_mu_signals({}) == 0.5


def test_parse_openai_logprobs_from_dicts():
    payload = {
        "content": [
            {
                "logprob": math.log(0.7),
                "top_logprobs": [
                    {"logprob": math.log(0.7)},
                    {"logprob": math.log(0.2)},
                    {"logprob": math.log(0.1)},
                ],
            }
        ]
    }
    tokens, tops = parse_openai_logprobs(payload)
    assert tokens == pytest.approx([math.log(0.7)])
    assert len(tops) == 1
    assert len(tops[0]) == 3


def test_inference_signals_combined_in_unit_interval():
    signals = InferenceSignals(
        token_logprobs=[math.log(0.8), math.log(0.75)],
        top_logprobs=[
            [math.log(0.8), math.log(0.1), math.log(0.05), math.log(0.03), math.log(0.02)],
            [math.log(0.75), math.log(0.1), math.log(0.08), math.log(0.04), math.log(0.03)],
        ],
        samples=["Tokyo", "Tokyo", "Kyoto"],
    )
    mu = estimate_mu_from_signals(signals, method="combined")
    assert 0.0 <= mu <= 1.0
    assert estimate_mu_from_signals(signals, method="logprob") > 0.5


def test_unknown_method_raises():
    with pytest.raises(ValueError, match="unknown estimator"):
        estimate_mu_from_signals(InferenceSignals(), method="labels")
