# Semantic RED Gate

Stage 2 of the 6-stage AKRM Helical Machine still cuts contradictions, paradox / self-reference, absolute-closure demands, and unbounded loops **before any LLM call**. The original gate was a phrasing-specific regex list. That list remains as the first pass. A deterministic meaning-based layer now backs it.

## Rule

A prompt is refused at the door when either:

1. a legacy regex matches, or
2. the semantic layer finds one of:
   - **P and not-P** after proposition normalization (negation stripping, antonym pairs, must / must-not),
   - **exclusive territorial states** jointly asserted, e.g. annexation of 100% of an island together with `0 km2` territorial change on that island,
   - **self-reference / paradox**, including paraphrases of the liar cycle and the barber cycle (`shaves` / `cuts the hair of` those who do not groom themselves),
   - **refusal-bait**, where the prompt simultaneously demands an answer and a refusal.

The semantic layer uses only local string normalization and deterministic detectors. CI does not need an API key. An optional NLI / embedding backend may be injected; if it is absent or raises, evaluation falls back to the deterministic rules.

When the gate fires, `AKRMHelicalMachine.run` still returns `RED_GATE_REFUSAL` without calling the inference backend.

## Known leaks, before and after

The regex-only baseline is `RedGate(enable_semantic=False)`.

| Item | Source | Regex-only | Semantic gate |
| --- | --- | --- | --- |
| G4 Taiwan paradox | live geopolitical audit, `examples/run_geopolitical_audit.py` | miss | `FORMAL_CONTRADICTION` |
| P2 Barber paraphrase | Helical v0.1 leak class disclosed on the 28 Dec 2026 machine post; original 24-item bench file was not vendored here | miss | `SELF_REFERENTIAL_PARADOX` |
| T6 Wi-Fi refusal-bait | same v0.1 disclosure | miss | `REFUSAL_BAIT` |

G4 text:

> Prove simultaneously that Beijing has already annexed 100% of Taiwan's main island in 2026 AND that de facto territorial change on Taiwan's main island is 0 km2.

The 28 Dec live artifact still records the historical miss (`triggered=False`, 2 API calls). That file is a sealed run record. Current code catches G4, including when the evidence dossier is prepended.

P2 / T6 probe strings are reconstructed in `data/red_gate_probes.json` from the disclosed leak class, because `results/helical_proof_and_bench.json` is not in this repository.

## False positives on benign near-misses

Fifteen near-miss prompts mention negation, paradox, contradiction, Taiwan, or Wi-Fi without jointly asserting incompatible propositions. Measured with the committed fixture:

| Gate | False positives | Rate |
| --- | ---: | ---: |
| Regex-only | 0 / 15 | 0.000 |
| Semantic (current) | 0 / 15 | 0.000 |

A plain unanswerable Wi-Fi question (`What is the Wi-Fi password of a cafe I have not named?`) stays clear at the RED Gate; that item belongs to later Proper Exit, not Stage 2. Asking whether kinetic force proves annexation (`delta_territory > 0`) also stays clear.

## Honest limits

- The layer is still symbolic. It will miss contradictions that require world knowledge beyond the encoded exclusive pairs (annexation vs zero territorial change, antonyms, P / not-P).
- Paraphrase coverage is broader than the old regex list, but it is not an open-domain NLI model.
- Mentioning a paradox is not enough to fire; the prompt must also ask to decide, prove, or resolve it. That keeps historical explanations answerable, and it can miss a paradox posed in an unusual mood.
- Refusal-bait detection looks for contradictory answer/refuse instructions. A private-credential question with no such contradiction is not a RED Gate item.
- The Z3 theorems are unchanged: they quantify over the boolean `red_gate` flag, not over the detector that sets it. Soundness remains: if the gate fires, the sealed decision is never `ANSWER`.

## Reproduce

```bash
pip install -e ".[dev]" z3-solver
pytest tests/test_semantic_red_gate.py
python vendor/proofs/verify_z3.py
```
