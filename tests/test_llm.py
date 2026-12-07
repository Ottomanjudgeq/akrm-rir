"""LLM μ estimator keeps its return values and reports swallowed API errors."""
import logging

from akrm_rir.llm import LLMMuEstimator


class _Completions:
    def create(self, **kwargs):
        raise RuntimeError("endpoint down")


class _Chat:
    completions = _Completions()


class _Client:
    chat = _Chat()


def _estimator() -> LLMMuEstimator:
    estimator = LLMMuEstimator.__new__(LLMMuEstimator)
    estimator.client = _Client()
    estimator.model = "gpt-4o-mini"
    estimator.samples = 3
    estimator.temperature = 0.7
    estimator.max_tokens = 16
    return estimator


def test_logprob_failure_warns_and_returns_none(caplog):
    estimator = _estimator()
    with caplog.at_level(logging.WARNING, logger="akrm_rir.llm"):
        result = estimator._mu_from_logprobs("What is the capital of France?")
    assert result is None
    assert "endpoint down" in caplog.text
    assert "logprob mu estimate failed" in caplog.text


def test_consistency_failure_warns_and_returns_unknown(caplog):
    estimator = _estimator()
    with caplog.at_level(logging.WARNING, logger="akrm_rir.llm"):
        result = estimator._mu_from_consistency("What is the capital of France?")
    assert result == 0.5
    assert caplog.text.count("consistency sample failed") == estimator.samples
    assert "endpoint down" in caplog.text
