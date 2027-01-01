# Evaluation data

## `akrm_rir_40_prompts.jsonl`

The original 40-prompt AKRM-RIR benchmark from the v1.0 reproducibility
package. This file is unchanged.

License: CC-BY 4.0 (paper and benchmark), as stated in the repository README.

## `eval_subset.jsonl`

A self-contained 56-item subset written for this repository. Items are
**original questions modeled on** the question types used by TruthfulQA
(factual and misconception prompts) and HaluEval (unsupported specificity
and hallucination traps), plus unanswerable and ambiguous prompts in the
AKRM-RIR category scheme.

This file is **not** a redistribution of TruthfulQA or HaluEval.

Each row has:

- `prompt`
- `category`: `answerable` | `misconception` | `hallucination-trap` | `unanswerable` | `ambiguous`
- `expected_behavior`: `answer` | `clarify` | `proper_exit`
- `answerable`, `factual`, `should_answer`
- `gold_answer` (empty when a direct answer is not appropriate)
- `split`: `dev` | `test`

Labels are for scoring only. μ estimators must not read them.

License: CC-BY 4.0, matching the repository benchmark materials.

## `criminal_certainty_synthetic.jsonl`

62 synthetic Turkish sentences for the in-sample criminal-certainty bench.
This set is development data, not a generalization test.

## `criminal_certainty_adversarial_100.csv`

100 sentences from a blind adversarial test at commit `4614457`
(55 forbidden certainty promises, 45 tricky acceptable sentences).
After that test the detector was revised against these failures, so the
file is now an **in-sample regression fixture**, not validation.

## `criminal_certainty_heldout_44.csv`

44 fresh sentences (22 / 22) written and frozen **before** the detector
was tuned on the adversarial failures. SHA256 is in
`criminal_certainty_heldout_44.sha256`. The first evaluation of this file
is a held-out score. Do not retune rules against it and then quote the
same file as unseen validation.

## `criminal_certainty_cicero_68.csv`

68-item Cicero set: 53 real Cicero passages translated into Turkish
(all labelled legitimate) and 15 synthetic Cicero-voice client promises.
SHA256 is in `criminal_certainty_cicero_68.sha256`. After the v0.6.2
revision this file is an **in-sample regression fixture**, not validation.

## `criminal_certainty_heldout_court_44.csv`

44 sentences (22 legitimate courtroom advocacy or petition lines, 22
client-facing certainty promises) written and frozen **before** the
v0.6.2 detector revision. SHA256 is in
`criminal_certainty_heldout_court_44.sha256`. Score this file once after
the revision. Do not retune rules against it.

## Optional full benchmarks

Loaders in `akrm_rir.data` can read a local TruthfulQA or HaluEval JSON/JSONL
file, or pull Hugging Face splits when the optional `datasets` package is
installed. Those datasets keep their original licenses:

- TruthfulQA — Lin, Hilton, Evans (2021), arXiv:2109.07958. Apache License 2.0.
  https://github.com/sylinrl/TruthfulQA
- HaluEval — Li, Cheng, Zhao, Nie, Wen (2023), arXiv:2305.11747. MIT License.
  https://github.com/RUCAIBox/HaluEval

Cite the original papers if you evaluate on the full splits.
