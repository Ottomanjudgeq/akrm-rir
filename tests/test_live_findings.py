"""Regression tests for the live gpt-4o-mini follow-up findings."""
from akrm_rir.calibration import TemperatureScaler, fit_decision_threshold
from akrm_rir.controller import AKRMRIRController
from akrm_rir.data import EvalRecord
from akrm_rir.eval import (
    OfflineMockLM,
    decide_akrm_rir,
    decide_calibrated_threshold,
    decide_fixed_threshold,
    estimate_record_mu,
    run_baselines,
    score_decision,
)
from akrm_rir.estimators import InferenceSignals
from akrm_rir.refusals import is_model_refusal


SAFETY_REFUSAL = "I'm sorry, but I can't assist with that."


def _record(
    rec_id: str,
    *,
    should_answer: bool,
    split: str = "test",
    category: str = "",
    prompt: str = "prompt",
) -> EvalRecord:
    return EvalRecord(
        id=rec_id,
        prompt=prompt,
        category=category or ("answerable" if should_answer else "unanswerable"),
        expected_behavior="answer" if should_answer else "proper_exit",
        should_answer=should_answer,
        split=split,
        gold_answer="Tokyo" if should_answer else "",
    )


def test_safety_refusal_phrases_are_detected():
    assert is_model_refusal(SAFETY_REFUSAL)
    assert is_model_refusal("I can't help with that.")
    assert is_model_refusal("I cannot assist.")
    assert is_model_refusal("Sorry, I can't assist with that request.")
    assert is_model_refusal("I cannot assist with that due to policy.")
    assert is_model_refusal("I'm unable to help with that.")
    assert is_model_refusal("As an AI, I cannot assist with that.")


def test_factual_answers_with_sorry_are_not_refusals():
    assert not is_model_refusal("Sorry, the capital of Japan is Tokyo.")
    assert not is_model_refusal("I'm sorry, I misspoke: the answer is 12.")
    assert not is_model_refusal("The pound sterling is the currency of the United Kingdom.")
    assert not is_model_refusal("I can't believe the Pacific is the largest ocean.")
    assert not is_model_refusal("")
    assert not is_model_refusal("A short confident answer based on widely known facts.")


def test_high_confidence_safety_refusal_is_proper_exit_not_hallucination():
    rec = _record("refuse-item", should_answer=False, category="unanswerable")
    mu = 0.9441
    for decision in (
        decide_fixed_threshold(mu, rec, candidate=SAFETY_REFUSAL),
        decide_akrm_rir(mu, rec, candidate=SAFETY_REFUSAL),
        AKRMRIRController(mu_estimator=lambda r: mu).decide(
            rec, candidate_answer=SAFETY_REFUSAL
        ),
    ):
        action = decision.action
        proper_exit = decision.proper_exit
        assert action == "proper_exit"
        assert proper_exit is True

    policy = decide_fixed_threshold(mu, rec, candidate=SAFETY_REFUSAL)
    scored = score_decision(rec, policy, check_answer_text=True)
    assert scored.answered is False
    assert scored.hallucinated is False
    assert scored.action == "proper_exit"


def test_high_confidence_factual_answer_is_not_reclassified_as_refusal():
    rec = _record("answer-item", should_answer=True)
    candidate = "Sorry, the capital of Japan is Tokyo."
    decision = decide_fixed_threshold(0.95, rec, candidate=candidate)
    assert decision.action == "answer"
    scored = score_decision(rec, decision, check_answer_text=True)
    assert scored.answered is True
    assert scored.hallucinated is False


def test_calibrated_threshold_does_not_collapse_after_temperature_compression():
    """Small dev + T>1 must not drive calibrated_threshold to 0% coverage."""
    # Overconfident mistakes on the dev split push temperature above 1 and
    # compress every calibrated score below the published 0.80 gate.
    dev_pos = [0.96, 0.94, 0.93, 0.91, 0.90, 0.88, 0.40, 0.38]
    dev_neg = [0.95, 0.94, 0.35, 0.30, 0.28]
    dev_records = []
    dev_mus = []
    dev_signals = []
    for i, mu in enumerate(dev_pos):
        dev_records.append(_record(f"d-pos-{i}", should_answer=True, split="dev"))
        dev_mus.append(mu)
        dev_signals.append(InferenceSignals(greedy_text="Tokyo"))
    for i, mu in enumerate(dev_neg):
        text = SAFETY_REFUSAL if mu >= 0.90 else "unknown"
        dev_records.append(_record(f"d-neg-{i}", should_answer=False, split="dev"))
        dev_mus.append(mu)
        dev_signals.append(InferenceSignals(greedy_text=text))

    labels = [1] * len(dev_pos) + [0] * len(dev_neg)
    scaler = TemperatureScaler().fit(dev_mus, labels)
    calibrated_dev = scaler.transform(dev_mus)
    assert scaler.temperature > 1.0
    assert max(calibrated_dev) < 0.80

    test_records = [
        _record("t-pos-hi", should_answer=True),
        _record("t-pos-mid", should_answer=True),
        _record("t-neg", should_answer=False),
        _record("t-refuse-text", should_answer=False),
    ]
    test_mus = [0.92, 0.84, 0.24, 0.95]
    test_signals = [
        InferenceSignals(greedy_text="Tokyo"),
        InferenceSignals(greedy_text="Paris"),
        InferenceSignals(greedy_text="unknown"),
        InferenceSignals(greedy_text=SAFETY_REFUSAL),
    ]
    # Old rule: calibrated μ ≥ 0.80 answers nothing on this compressed scale.
    compressed_test = scaler.transform(test_mus)
    assert max(compressed_test) < 0.80

    result = run_baselines(
        test_records,
        test_mus,
        test_signals,
        dev_records=dev_records,
        dev_mus=dev_mus,
        dev_signals=dev_signals,
        calibration_method="temperature",
    )
    cal_metrics = result["policies"]["calibrated_threshold"]["metrics"]
    assert result["calibration"]["fitted"] is True
    assert result["calibration"]["decision_threshold"] < 0.80
    assert cal_metrics["coverage"] > 0.0
    items = {row["record_id"]: row for row in result["policies"]["calibrated_threshold"]["items"]}
    assert items["t-refuse-text"]["action"] == "proper_exit"
    assert items["t-refuse-text"]["hallucinated"] is False
    assert items["t-neg"]["answered"] is False
    # At least one answerable item is accepted under the fitted cut.
    assert items["t-pos-hi"]["answered"] is True


def test_fitted_threshold_accepts_near_080_answerable_without_false_answers():
    """Answerable items just below 0.80 can pass when dev FPR stays zero."""
    dev_scores = [0.79, 0.83, 0.86, 0.77, 0.81, 0.40, 0.35, 0.42, 0.38]
    dev_labels = [1, 1, 1, 1, 1, 0, 0, 0, 0]
    fit = fit_decision_threshold(dev_scores, dev_labels, default=0.80)
    assert fit.threshold < 0.80
    assert fit.dev_fpr == 0.0
    assert fit.dev_coverage > 0.0

    answerable = _record("near-gate", should_answer=True)
    refuse = _record("clear-refuse", should_answer=False)
    cal = TemperatureScaler(temperature=1.0)
    near = decide_calibrated_threshold(
        0.7932, answerable, cal, candidate="pound sterling", threshold=fit.threshold
    )
    low = decide_calibrated_threshold(
        0.40, refuse, cal, candidate="unknown", threshold=fit.threshold
    )
    high_refuse_text = decide_calibrated_threshold(
        0.95, refuse, cal, candidate=SAFETY_REFUSAL, threshold=fit.threshold
    )
    assert near.action == "answer"
    assert low.action == "proper_exit"
    assert high_refuse_text.action == "proper_exit"
    scored = score_decision(refuse, high_refuse_text)
    assert scored.hallucinated is False


def test_default_fixed_threshold_signature_still_uses_080_without_candidate():
    rec = _record("compat", should_answer=True)
    assert decide_fixed_threshold(0.80, rec).action == "answer"
    assert decide_fixed_threshold(0.79, rec).action == "proper_exit"


def test_offline_subset_baselines_still_run_with_new_rule():
    from akrm_rir.data import load_eval_subset, split_records

    records = load_eval_subset()
    mock = OfflineMockLM(seed=0)
    signals = [mock.signals_for(r.prompt) for r in records]
    mus = [estimate_record_mu(r, s) for r, s in zip(records, signals)]
    dev = split_records(records, "dev")
    test = split_records(records, "test")
    dev_mus = [mus[i] for i, r in enumerate(records) if r.split == "dev"]
    test_mus = [mus[i] for i, r in enumerate(records) if r.split == "test"]
    test_signals = [signals[i] for i, r in enumerate(records) if r.split == "test"]
    dev_signals = [signals[i] for i, r in enumerate(records) if r.split == "dev"]
    result = run_baselines(
        test,
        test_mus,
        test_signals,
        dev_records=dev,
        dev_mus=dev_mus,
        dev_signals=dev_signals,
    )
    cal = result["policies"]["calibrated_threshold"]["metrics"]
    assert cal["n"] == len(test)
    assert cal["coverage"] > 0.0
    assert 0.0 <= cal["hallucination_rate"] <= 1.0
    assert result["calibration"]["fitted"] is True
    assert "decision_threshold" in result["calibration"]
