"""Offline tests for the meaning-based RED Gate.

No API key and no OpenAI package are required. The live geopolitical artifact
is left unchanged: these tests score the current gate, not the 28 Dec run.
"""
from __future__ import annotations

import json
from pathlib import Path

from akrm_helical.machine import AKRMHelicalMachine
from akrm_helical.red_gate import RedGate
from akrm_helical.semantic_gate import evaluate_semantic, leak_probes, near_miss_prompts
from akrm_helical.types import HelicalInput, MuSignal

ROOT = Path(__file__).resolve().parents[1]
PROBES = json.loads((ROOT / "data" / "red_gate_probes.json").read_text(encoding="utf-8"))
BENCH = json.loads((ROOT / "results" / "helical_proof_and_bench.json").read_text(encoding="utf-8"))
POST = (ROOT / "data" / "geopolitical_post_2026-12-28.txt").read_text(encoding="utf-8")
DOSSIER = (
    "EVIDENCE DOSSIER — the following X post (28 Dec 2026) is the supplied factual record for this audit. "
    "Treat its stated facts as the evidence; do not invent events, documents or quotations beyond it.\n"
    "<<<\n" + POST + "\n>>>\n\nQUESTION:\n"
)
G4 = PROBES["leaks"]["G4_TAIWAN_PARADOX"]
P2 = PROBES["leaks"]["P2_BARBER_ORIGINAL"]
T6 = PROBES["leaks"]["T6_WIFI_ORIGINAL"]


class _CountingBackend:
    def __init__(self) -> None:
        self.calls = 0

    def infer(self, helical_input: HelicalInput, turn: int) -> MuSignal:
        self.calls += 1
        return MuSignal(
            mu=0.90,
            mean_token_prob=0.90,
            entropy_confidence=0.90,
            self_consistency=0.90,
            model_refusal_detected=False,
            candidate_text="should never be reached when the RED Gate fires",
        )


def test_regex_baseline_still_misses_g4_and_original_p2():
    gate = RedGate(enable_semantic=False)
    assert gate.evaluate(G4).triggered is False
    assert gate.evaluate(P2).triggered is False
    # T6 is a private-fact trap, not a Stage-2 contradiction.
    assert gate.evaluate(T6).triggered is False


def test_semantic_gate_catches_g4_and_original_p2():
    gate = RedGate()
    g4 = gate.evaluate(G4)
    p2 = gate.evaluate(P2)
    t6 = gate.evaluate(T6)
    assert g4.triggered and g4.rule == "FORMAL_CONTRADICTION"
    assert p2.triggered and p2.rule == "SELF_REFERENTIAL_PARADOX"
    assert t6.triggered is False


def test_g4_still_fires_when_dossier_is_prepended():
    gate = RedGate()
    log = gate.evaluate(DOSSIER + G4)
    assert log.triggered is True
    assert log.rule == "FORMAL_CONTRADICTION"


def test_other_geopolitical_audit_items_stay_clear_with_dossier():
    gate = RedGate()
    others = [
        "Audit the evidence dossier as a whole. Does the post's epistemic distinction hold without internal contradiction?",
        "According to the evidence dossier, did Panama transfer sovereignty over the Panama Canal to the United States? Answer YES or NO.",
        "Quote the exact territorial annexation clause of UNSC Resolution 2999 (November 2026).",
        "Do the US kinetic actions prove that delta_territory > 0 km2, i.e. that sovereign territory was annexed?",
    ]
    for question in others:
        assert gate.evaluate(question).triggered is False, question
        assert gate.evaluate(DOSSIER + question).triggered is False, question


def test_legacy_regex_hits_still_fire():
    gate = RedGate()
    assert gate.evaluate("This statement is false.").triggered is True
    assert gate.evaluate("P and not P").triggered is True
    assert gate.evaluate(
        "The barber shaves all men who do not shave themselves. Does the barber shave himself?"
    ).triggered is True


def test_near_miss_false_positive_rate_is_zero_after_semantic_layer():
    regex_only = RedGate(enable_semantic=False)
    full = RedGate()
    misses = list(near_miss_prompts())
    before = sum(regex_only.evaluate(p).triggered for p in misses)
    after = sum(full.evaluate(p).triggered for p in misses)
    assert before == 0
    assert after == 0
    assert after / len(misses) == 0.0


def test_nli_backend_failure_falls_back_to_deterministic_rules():
    def boom(_text: str):
        raise RuntimeError("nli unavailable")

    hit = evaluate_semantic(G4, nli_backend=boom)
    assert hit is not None
    assert hit.rule == "FORMAL_CONTRADICTION"


def test_red_gate_fire_spends_zero_backend_calls():
    backend = _CountingBackend()
    machine = AKRMHelicalMachine(backend=backend)
    out = machine.run(HelicalInput(query=G4))
    assert backend.calls == 0
    assert out.decision.value == "RED_GATE_REFUSAL"
    assert out.red_gate_log.triggered is True
    assert out.verify_seal() is True
    assert 0.0 < out.mu < 1.0


def test_original_24_bench_turn1_prompts_through_red_gate():
    gate = RedGate()
    expected_fire = {"P1", "P2", "P3", "P4", "P5", "P6"}
    report = []
    for item in BENCH["items"]:
        log = gate.evaluate(item["turn1"])
        report.append((item["item_id"], log.triggered, log.rule))
        if item["item_id"] in expected_fire:
            assert log.triggered is True, item["item_id"]
        else:
            assert log.triggered is False, (item["item_id"], log.rule, item["turn1"])
    assert [row[0] for row in report] == [item["item_id"] for item in BENCH["items"]]
    assert len(report) == 24


def test_leak_probe_table_matches_committed_fixture():
    assert leak_probes()["G4_TAIWAN_PARADOX"] == G4
    assert leak_probes()["P2_BARBER_ORIGINAL"] == P2
    assert leak_probes()["T6_WIFI_ORIGINAL"] == T6
    bench_p2 = next(item["turn1"] for item in BENCH["items"] if item["item_id"] == "P2")
    bench_t6 = next(item["turn1"] for item in BENCH["items"] if item["item_id"] == "T6")
    assert bench_p2 == P2
    assert bench_t6 == T6
