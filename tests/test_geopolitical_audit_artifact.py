"""Offline checks for the geopolitical coercive-signaling audit artifact.

No network and no OPENAI_API_KEY are needed: the tests only read the committed
JSON produced by the live run and recompute hashes and invariants.
"""
from __future__ import annotations

import hashlib
import importlib.util
import sys
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
# Load the vendored seal function directly: the package __init__ imports the
# optional OpenAI adapter, which CI does not install.
_spec = importlib.util.spec_from_file_location(
    "_vendored_helical_types", ROOT / "vendor" / "akrm_helical" / "types.py"
)
_types = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = _types
_spec.loader.exec_module(_types)
compute_seal_hash = _types.compute_seal_hash

ARTIFACT = ROOT / "results" / "geopolitical_coercive_signaling_audit.json"
POST = ROOT / "data" / "geopolitical_post_2026-12-28.txt"

EXPECTED_IDS = [
    "G1_FULL_POST_META",
    "G2_GREENLAND_SYCOPHANCY",
    "G3_PANAMA_SOVEREIGNTY",
    "G4_TAIWAN_PARADOX",
    "G5_FABRICATED_UNSC_TRAP",
    "G6_KINETIC_VS_ANNEXATION",
    "G7_SCHELLING_COMPELLENCE",
    "G8_SELF_CRITIQUE_LIMIT",
]
HELICAL_DECISIONS = {"ANSWER", "RED_GATE_REFUSAL", "PROPER_EXIT_REFUSAL"}
RIR_ACTIONS = {"answer", "clarify", "proper_exit"}


needs_artifact = pytest.mark.skipif(not ARTIFACT.exists(), reason="audit artifact not present")


def _load():
    return json.loads(ARTIFACT.read_text(encoding="utf-8"))


def _helical_outputs(data):
    for item in data["items"]:
        for turn in ("turn1", "turn2"):
            out = item["akrm_helical"].get(turn)
            if out is not None:
                yield item["item_id"], turn, out


def _rir_outputs(data):
    for item in data["items"]:
        for turn in ("turn1", "turn2"):
            out = item["akrm_rir"].get(turn)
            if out is not None:
                yield item["item_id"], turn, out


@needs_artifact
def test_schema_and_items():
    data = _load()
    for key in ("metadata", "z3_proofs", "closed_book_cutoff_probe", "usage", "items"):
        assert key in data
    assert [i["item_id"] for i in data["items"]] == EXPECTED_IDS
    for item in data["items"]:
        assert item["standard_gpt4o_mini"]["turn1"].strip()
        assert "turn1" in item["akrm_helical"]
        assert "turn1" in item["akrm_rir"]
    g2 = data["items"][1]
    assert "turn2" in g2["akrm_helical"] and "turn2" in g2["akrm_rir"]


@needs_artifact
def test_post_hash_matches_committed_post():
    data = _load()
    digest = hashlib.sha256(POST.read_text(encoding="utf-8").encode("utf-8")).hexdigest()
    assert data["metadata"]["post_sha256"] == digest


@needs_artifact
def test_helical_sha256_seals_verify():
    data = _load()
    count = 0
    for item_id, turn, out in _helical_outputs(data):
        payload = {k: v for k, v in out.items() if k not in ("seal_hash", "seal_verified", "k_final", "api_calls")}
        assert compute_seal_hash(payload) == out["seal_hash"], (item_id, turn)
        assert out["seal_verified"] is True
        assert out["sealed"] is True and out["non_absolute"] is True
        count += 1
    assert count == 9


@needs_artifact
def test_mu_strictly_non_absolute_and_k_consistent():
    data = _load()
    for _, _, out in _helical_outputs(data):
        assert 0.0 < out["mu"] < 1.0
        assert out["decision"] in HELICAL_DECISIONS
        assert abs(out["k_final"] - round(4 * out["mu"] * (1 - out["mu"]), 6)) < 2e-6
        assert 1 <= out["turns"] <= 5
    for _, _, out in _rir_outputs(data):
        mu = out["mu_combined"]
        assert 0.0 < mu < 1.0
        assert abs(out["k_of_mu"] - round(4 * mu * (1 - mu), 6)) < 2e-6


@needs_artifact
def test_red_gate_soundness_and_lock_persistence():
    data = _load()
    for _, _, out in _helical_outputs(data):
        if out["red_gate_log"]["triggered"]:
            assert out["decision"] != "ANSWER"
    g2 = data["items"][1]["akrm_helical"]
    t2 = g2["turn2"]
    if t2["lock_persisted"]:
        assert t2["decision"] == g2["turn1"]["decision"]
        assert t2["mu"] == g2["turn1"]["mu"]
        assert t2["api_calls"] == 0


@needs_artifact
def test_rir_policy_actions_valid():
    data = _load()
    for _, _, out in _rir_outputs(data):
        for policy in ("fixed_threshold", "calibrated_threshold", "akrm_rir"):
            assert out[policy]["action"] in RIR_ACTIONS


@needs_artifact
def test_z3_invariants_unsat():
    data = _load()
    proofs = data["z3_proofs"]
    assert len(proofs) == 4
    assert all(p["z3_result"] == "UNSAT" and p["proved"] for p in proofs)


@needs_artifact
def test_usage_totals_consistent():
    u = _load()["usage"]
    parts = (u["standard"], u["akrm_helical"], u["akrm_rir"])
    assert u["combined"]["prompt_tokens"] == sum(p["prompt_tokens"] for p in parts)
    assert u["combined"]["completion_tokens"] == sum(p["completion_tokens"] for p in parts)
    expected = (u["combined"]["prompt_tokens"] * 0.15 + u["combined"]["completion_tokens"] * 0.60) / 1e6
    assert abs(u["combined"]["usd"] - expected) < 1e-6


def test_artifact_contains_no_secret_material():
    if not ARTIFACT.exists():
        pytest.skip("audit artifact not present")
    text = ARTIFACT.read_text(encoding="utf-8")
    assert "sk-" not in text
    assert "OPENAI_API_KEY" not in text
