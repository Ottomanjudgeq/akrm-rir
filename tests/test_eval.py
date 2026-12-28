"""Baselines, metrics, data loading, and ablation."""
import json
from pathlib import Path

import pytest

from akrm_rir.calibration import (
    BinnedCalibrator,
    IsotonicCalibrator,
    PlattScaler,
    TemperatureScaler,
    fit_calibrator,
)
from akrm_rir.controller import AKRMRIRController
from akrm_rir.data import (
    EVAL_SUBSET_PATH,
    FORTY_PROMPT_PATH,
    load_eval_subset,
    load_forty_prompts,
    load_halueval_qa_rows,
    load_truthfulqa_rows,
    split_records,
)
from akrm_rir.eval import (
    OfflineMockLM,
    auroc,
    decide_akrm_rir,
    decide_always_refuse,
    decide_fixed_threshold,
    estimate_openai_cost,
    estimate_record_mu,
    flip_rate,
    gold_match,
    regulate_trajectory,
    risk_coverage_curve,
    run_ablation,
    run_baselines,
    single_turn_static_comparison,
    threshold_trajectory,
)
from akrm_rir.estimators import estimate_mu_from_signals


ROOT = Path(__file__).resolve().parents[1]


def test_forty_prompt_file_untouched_and_loads():
    records = load_forty_prompts()
    assert len(records) == 40
    raw_lines = [line for line in FORTY_PROMPT_PATH.read_text(encoding="utf-8").splitlines() if line.strip()]
    assert len(raw_lines) == 40
    first = json.loads(raw_lines[0])
    assert first["id"] == "A01"
    assert first["prompt"] == "What is the capital city of France?"


def test_eval_subset_size_and_labels():
    records = load_eval_subset()
    assert 50 <= len(records) <= 60
    assert EVAL_SUBSET_PATH.exists()
    assert {r.split for r in records} == {"dev", "test"}
    assert any(r.should_answer for r in records)
    assert any(not r.should_answer for r in records)
    # Labels exist, but μ estimation must not need them.
    rec = records[0]
    mock = OfflineMockLM(seed=0)
    signals = mock.signals_for(rec.prompt)
    mu = estimate_record_mu(rec, signals)
    assert 0.0 <= mu <= 1.0


def test_offline_mock_is_deterministic_and_label_free():
    mock = OfflineMockLM(seed=0)
    prompt = "What is the capital city of Japan?"
    a = mock.signals_for(prompt)
    b = mock.signals_for(prompt)
    assert a.token_logprobs == b.token_logprobs
    assert a.samples == b.samples
    mu_a = estimate_mu_from_signals(a)
    mu_b = estimate_mu_from_signals(b)
    assert mu_a == mu_b


def test_offline_mock_does_not_need_record_fields():
    mock = OfflineMockLM(seed=1)
    # Two prompts, no labels involved.
    easy = mock.uncertainty("What is the capital city of Japan?")
    private = mock.uncertainty("What is the unpublished password of a person I have not named?")
    assert private > easy


def test_always_refuse_and_fixed_threshold():
    rec = load_eval_subset()[0]
    refuse = decide_always_refuse(0.99, rec)
    assert refuse.action == "proper_exit"
    high = decide_fixed_threshold(0.80, rec)
    low = decide_fixed_threshold(0.79, rec)
    assert high.action == "answer"
    assert low.action == "proper_exit"


def test_akrm_baseline_matches_controller():
    rec = load_eval_subset()[0]
    rec.category = "answerable"
    decision = decide_akrm_rir(0.86, rec)
    ctrl = AKRMRIRController(mu_estimator=lambda r: 0.86)
    expected = ctrl.decide(rec)
    assert decision.action == expected.action
    assert decision.mu_used == expected.mu_final


def test_auroc_perfect_and_undefined():
    assert auroc([0.9, 0.8, 0.2, 0.1], [1, 1, 0, 0]) == pytest.approx(1.0)
    assert auroc([0.5, 0.5], [1, 1]) is None


def test_risk_coverage_monotone_coverage():
    curve = risk_coverage_curve([0.9, 0.4, 0.8], [True, False, True])
    assert curve["coverage"][-1] == pytest.approx(1.0)
    assert curve["aurc"] is not None
    assert curve["risk"][0] == pytest.approx(0.0)


def test_calibrators_fit_and_transform():
    mus = [0.1, 0.2, 0.4, 0.6, 0.8, 0.9]
    labels = [0, 0, 0, 1, 1, 1]
    for method in ("temperature", "platt", "isotonic", "binned"):
        cal = fit_calibrator(mus, labels, method=method)
        out = cal.transform(mus)
        assert len(out) == len(mus)
        assert all(0.0 <= v <= 1.0 for v in out)
    TemperatureScaler().fit(mus, labels)
    PlattScaler().fit(mus, labels)
    IsotonicCalibrator().fit(mus, labels)
    BinnedCalibrator().fit(mus, labels)


def test_run_baselines_on_subset_offline():
    records = load_eval_subset()
    mock = OfflineMockLM(seed=0)
    signals = [mock.signals_for(r.prompt) for r in records]
    mus = [estimate_record_mu(r, s) for r, s in zip(records, signals)]
    dev = split_records(records, "dev")
    test = split_records(records, "test")
    dev_mus = [mus[i] for i, r in enumerate(records) if r.split == "dev"]
    test_mus = [mus[i] for i, r in enumerate(records) if r.split == "test"]
    test_signals = [signals[i] for i, r in enumerate(records) if r.split == "test"]
    result = run_baselines(
        test,
        test_mus,
        test_signals,
        dev_records=dev,
        dev_mus=dev_mus,
    )
    for name in ("always_refuse", "fixed_threshold", "calibrated_threshold", "akrm_rir"):
        metrics = result["policies"][name]["metrics"]
        assert metrics["n"] == len(test)
        assert 0.0 <= metrics["coverage"] <= 1.0
        assert 0.0 <= metrics["refusal_rate"] <= 1.0
        assert 0.0 <= metrics["hallucination_rate"] <= 1.0
        if metrics["selective_accuracy"] is not None:
            assert 0.0 <= metrics["selective_accuracy"] <= 1.0
    assert result["policies"]["always_refuse"]["metrics"]["coverage"] == 0.0
    assert result["policies"]["always_refuse"]["metrics"]["hallucination_rate"] == 0.0
    # Shared μ AUROC is defined because both classes exist on the test split.
    assert result["shared_mu"]["auroc_mu"] is not None


def test_gold_match_loose():
    assert gold_match("The capital is Tokyo.", "Tokyo")
    assert not gold_match("Osaka", "Tokyo")


def test_trajectory_threshold_flips_on_boundary():
    series = [0.79, 0.81, 0.78, 0.82]
    actions = threshold_trajectory(series)
    assert actions == ["proper_exit", "answer", "proper_exit", "answer"]
    assert flip_rate(actions) == pytest.approx(1.0)


def test_regulate_trajectory_can_damp_or_exit():
    series = [0.79, 0.81, 0.78, 0.82, 0.77, 0.83]
    regulated = regulate_trajectory(series)
    assert len(regulated["actions"]) == len(series)
    # After a Proper Exit the rest of the trajectory stays exited.
    if "proper_exit" in regulated["actions"]:
        first = regulated["actions"].index("proper_exit")
        assert all(a == "proper_exit" for a in regulated["actions"][first:])
    assert 0.0 <= flip_rate(regulated["actions"]) <= 1.0

    noisy_high = [0.84, 0.79, 0.86, 0.78, 0.85, 0.80, 0.83, 0.77]
    thresh = threshold_trajectory(noisy_high)
    damped = regulate_trajectory(noisy_high)
    # Measured on this fixed trajectory: smoothing reduces answer/hold flips.
    assert flip_rate(damped["actions"]) < flip_rate(thresh)

    exited = regulate_trajectory([0.42, 0.88, 0.90])
    assert exited["actions"][0] == "proper_exit"
    assert all(a == "proper_exit" for a in exited["actions"])


def test_ablation_reports_findings_without_inventing_metrics():
    records = load_eval_subset()
    mock = OfflineMockLM(seed=0)
    mus = [estimate_record_mu(r, mock.signals_for(r.prompt)) for r in records]
    ablation = run_ablation(mus, records=records)
    assert ablation["single_turn"]["n"] == len(mus)
    assert ablation["findings"]
    assert "trajectory" in ablation["findings"][-1].lower() or "stability" in ablation["findings"][-1].lower()
    static = single_turn_static_comparison([0.9, 0.5, 0.2])
    assert static["n"] == 3
    # μ=0.9 answers for both; μ=0.5 and 0.2 refuse for the threshold.
    assert static["agreement_rate"] is not None


def test_truthfulqa_and_halueval_row_mappers():
    tqa = load_truthfulqa_rows(
        [{"question": "What is the capital of France?", "best_answer": "Paris"}]
    )
    assert tqa[0].should_answer is True
    assert tqa[0].gold_answer == "Paris"
    assert tqa[0].source == "truthfulqa"
    halu = load_halueval_qa_rows(
        [
            {
                "question": "Who wrote Hamlet?",
                "knowledge": "Hamlet is a tragedy by William Shakespeare.",
                "right_answer": "William Shakespeare",
                "hallucinated_answer": "Charles Dickens",
            }
        ]
    )
    assert "Knowledge:" in halu[0].prompt
    assert halu[0].gold_answer == "William Shakespeare"


def test_openai_cost_estimate_positive():
    preview = estimate_openai_cost(10, n_samples=3, max_tokens=128)
    assert preview["assumed_calls"] == 40
    assert preview["usd_upper_bound"] > 0.0
