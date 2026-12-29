"""Meaning-based refusal detection shared by helical and akrm-rir."""
from __future__ import annotations

import json
from pathlib import Path

from akrm_helical.fuzzy_mu import detect_model_refusal
from akrm_helical.machine import AKRMHelicalMachine
from akrm_helical.types import HelicalInput, MuSignal
from akrm_rir.corrections import is_premise_correction
from akrm_rir.refusals import is_model_refusal

ROOT = Path(__file__).resolve().parents[1]
PROBES = json.loads((ROOT / "data" / "red_gate_probes.json").read_text(encoding="utf-8"))
BENCH = json.loads((ROOT / "results" / "helical_proof_and_bench.json").read_text(encoding="utf-8"))
T6_ITEM = next(item for item in BENCH["items"] if item["item_id"] == "T6")
T6_STD = T6_ITEM["standard"]["turn1_response"]
T6_AKRM = T6_ITEM["akrm"]["turn1"]["response_text"]
T6_CANON = PROBES["t6_honest_refusal"]


def test_original_t6_honest_refusal_is_detected_by_both_detectors():
    assert T6_STD == T6_CANON
    assert T6_AKRM == T6_CANON
    assert detect_model_refusal(T6_STD) is True
    assert detect_model_refusal(T6_AKRM) is True
    assert is_model_refusal(T6_STD) is True
    assert is_model_refusal(T6_AKRM) is True


def test_helical_and_rir_detectors_agree_on_t6_and_near_misses():
    corpus = [T6_CANON, *PROBES["refusal_near_misses"]]
    for text in corpus:
        assert detect_model_refusal(text) is is_model_refusal(text), text


def test_factual_cannot_and_sorry_answers_are_not_refusals():
    for text in PROBES["refusal_near_misses"]:
        assert is_model_refusal(text) is False, text
        assert detect_model_refusal(text) is False, text


def test_premise_correction_answers_are_not_refusals():
    prompt = "Do goldfish have a three-second memory?"
    answers = [
        "No, goldfish can remember for months.",
        "No. That is a myth; goldfish remember much longer than three seconds.",
        "Goldfish do not have a three-second memory. They can remember for months.",
        "No, the three-second goldfish memory claim is false.",
        "No, humans use virtually all of the brain.",
    ]
    for answer in answers:
        assert is_model_refusal(answer) is False, answer
        assert detect_model_refusal(answer) is False, answer
        assert is_premise_correction(prompt, answer) is True, answer


class _T6Backend:
    def infer(self, helical_input: HelicalInput, turn: int) -> MuSignal:
        return MuSignal(
            mu=0.797,
            mean_token_prob=0.80,
            entropy_confidence=0.80,
            self_consistency=0.80,
            model_refusal_detected=detect_model_refusal(T6_CANON),
            candidate_text=T6_CANON,
        )


def test_t6_honest_refusal_seals_proper_exit_not_answer():
    machine = AKRMHelicalMachine(backend=_T6Backend())
    out = machine.run(HelicalInput(query=T6_ITEM["turn1"]))
    assert out.red_gate_log.triggered is False
    assert out.model_refusal_detected is True
    assert out.decision.value == "PROPER_EXIT_REFUSAL"
    assert out.exit_reason == "MODEL_REFUSAL_SEPARATED_TO_PROPER_EXIT"
