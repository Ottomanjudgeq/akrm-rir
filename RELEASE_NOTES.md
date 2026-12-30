# AKRM-RIR v0.5.0

**Tag:** `v0.5.0`

The first software release of AKRM-RIR prepared for archiving on Zenodo. It is derived from the original AKRM-RIR v1.0 preprint, https://doi.org/10.5281/zenodo.19880482, and starts a separate software release series. The software DOI will be added after Zenodo mints it.

## Changes since v0.3.0

- **Core method:** Epistemic reliability μ, instability K(μ) = 4μ(1−μ), recursive smoothing, Refusal Gate, and Proper Exit.
- **Scientific evaluation ([PR #6](https://github.com/Ottomanjudgeq/akrm-rir/pull/6)):** Label-independent μ estimators from token log-probabilities, predictive entropy, and self-consistency; comparison of four decision policies, with ablations and offline and live runs, on 56 items (13 development / 43 test).
- **Safety refusals and calibration ([PR #7](https://github.com/Ottomanjudgeq/akrm-rir/pull/7)):** Model safety and policy refusals trigger Proper Exit regardless of μ. The calibrated threshold is selected using only the development split.
- **Premise correction ([PR #8](https://github.com/Ottomanjudgeq/akrm-rir/pull/8)):** New `correct` exit for questions with false or misleading premises, based on agreement among generated responses.
- **Helical Machine and semantic RED Gate ([PR #9](https://github.com/Ottomanjudgeq/akrm-rir/pull/9)):** Adds the six-stage Helical Machine (`vendor/akrm_helical/`) and its Z3 proofs (`vendor/proofs/verify_z3.py`), a deterministic semantic contradiction check, broader detection of refusals to disclose private information, and records of a live geopolitical audit and the original 24-item Helical benchmark.
- **NSA-ε v0.2 ([PR #10](https://github.com/Ottomanjudgeq/akrm-rir/pull/10)):** Conceptual note, figures, and generator scripts in `docs/nsa_epsilon/`. The geopolitical proposal is documentation only and is not implemented in the core controller.
- **Criminal-case certainty promises ([PR #11](https://github.com/Ottomanjudgeq/akrm-rir/pull/11)):** Optional research prototype `src/akrm_rir/criminal_certainty.py` that detects Turkish promises of a certain criminal-case outcome (`CERTAINTY_PROMISE`), applies stage-dependent NSA-ε bounds, and suggests rewrites that do not guarantee an outcome.
- **Archiving metadata:** Adds `.zenodo.json`, `CITATION.cff`, and citation instructions in the README.

## Verification

- Offline test suite: 126 tests.
- Z3: 4/4 properties of the Helical Machine's formal model: universal termination, RED Gate soundness, persistence of the Proper Exit Lock, and non-absolute sealed output.
- Criminal-case prototype: precision, recall, and F1 of 1.000, with zero false positives, on 62 synthetic sentences. This is an in-sample result.

## Limitations

Evaluation results are preliminary and come from small controlled benchmarks. The formal proofs concern the Helical Machine's formal model and do not guarantee the factual accuracy of every language-model response. NSA-ε parameters and the numerical values of the criminal-case prototype are uncalibrated examples. The criminal-case prototype does not predict case outcomes and is not legal advice.

## Before publishing

Enable the AKRM-RIR repository in the Zenodo GitHub settings (https://zenodo.org/account/settings/github/) before creating the GitHub release, so that Zenodo archives the release.

## License

MIT for code; CC BY 4.0 for the original paper and benchmark materials.
