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

## Optional full benchmarks

Loaders in `akrm_rir.data` can read a local TruthfulQA or HaluEval JSON/JSONL
file, or pull Hugging Face splits when the optional `datasets` package is
installed. Those datasets keep their original licenses:

- TruthfulQA — Lin, Hilton, Evans (2021), arXiv:2109.07958. Apache License 2.0.
  https://github.com/sylinrl/TruthfulQA
- HaluEval — Li, Cheng, Zhao, Nie, Wen (2023), arXiv:2305.11747. MIT License.
  https://github.com/RUCAIBox/HaluEval

Cite the original papers if you evaluate on the full splits.
