# Live OpenAI evaluation: gpt-4o-mini

Verified live run of `examples/run_scientific_eval.py` on branch
`cursor/scientific-eval-fce8` (PR #6). Controller, policy, estimator, and
threshold logic were not changed for this report.

## Run metadata

| Field | Value |
| --- | --- |
| Date | `2026-12-28` |
| Model | `gpt-4o-mini` |
| Estimator | `combined` |
| Dataset | `subset` (56 items: 13 dev / 43 test) |
| Command | `python examples/run_scientific_eval.py --mode openai --model gpt-4o-mini --dataset subset --output-dir results` |
| Runtime | `299.3 s` |
| Observed usage | `4,076` prompt tokens / `13,441` completion tokens |
| Observed cost | `USD 0.008676` |
| Dev temperature calibration | `T = 2.1974` |

## Verbatim generated report

````markdown
# AKRM-RIR scientific evaluation

- Mode: `openai`
- Dataset: `subset`
- Estimator: `combined`
- Records scored: 43
- Dev records used for calibration: 13

Labels were used only for scoring and for fitting the calibrator on the
dev split. μ was estimated from inference-time signals.

## Baseline comparison

| Policy | Coverage | Refusal | Selective accuracy | Hallucination rate | AUROC (μ) | AURC |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| always_refuse | 0.000 | 1.000 | n/a | 0.000 | 0.801 | 0.267 |
| fixed_threshold | 0.209 | 0.791 | 0.778 | 0.047 | 0.801 | 0.267 |
| calibrated_threshold | 0.000 | 1.000 | n/a | 0.000 | 0.801 | 0.267 |
| akrm_rir | 0.209 | 0.791 | 0.778 | 0.047 | 0.801 | 0.267 |

Calibration method: `temperature`; fitted: `True`.

Selective accuracy is accuracy on answered prompts. Hallucination rate is
the fraction of all prompts that received an unsupported answer.
Coverage is the fraction of prompts answered. AUROC uses raw μ against
`should_answer` and is therefore shared across policies.

## Ablation: K(μ) and recursive regulation

- Single-turn agreement with μ ≥ 0.8: 1.000 (43 items).
- AKRM-RIR refuses while the threshold answers: 0; threshold refuses while AKRM-RIR answers: 0.
- Mean trajectory flip rate: threshold 0.306, AKRM-RIR 0.164.

| Trajectory | Threshold flip | AKRM-RIR flip | Threshold answer rate | AKRM-RIR answer rate |
| --- | ---: | ---: | ---: | ---: |
| stable_high | 0.000 | 0.000 | 1.000 | 1.000 |
| stable_low | 0.000 | 0.000 | 0.000 | 0.000 |
| boundary_oscillation | 1.000 | 1.000 | 0.500 | 0.500 |
| noisy_high | 0.714 | 0.143 | 0.625 | 0.875 |
| noisy_mid_band | 0.000 | 0.000 | 0.000 | 0.000 |
| rising | 0.167 | 0.000 | 0.286 | 0.000 |
| falling | 0.167 | 0.167 | 0.286 | 0.286 |
| single_spike | 0.400 | 0.000 | 0.167 | 0.000 |

### Findings

- On single-turn static μ, AKRM-RIR and the μ ≥ 0.8 threshold agree on 100.0% of items. Recursive regulation does not create a large single-turn gap when μ is observed once.
- On the boundary-oscillation trajectory (μ alternating across 0.8), both policies had the same answer/hold flip rate (1.00). Recursive smoothing with α=0.68 did not remove those crossings in this run.
- On the noisy-high trajectory (μ mostly above 0.8 with dips below the gate), threshold flip rate is 0.71 and regulated flip rate is 0.14.
- On the rising trajectory, AKRM-RIR answers less often because the first high-K step triggers Proper Exit and later higher μ values are not reconsidered. That is persistent refusal, not oscillation damping.
- Mean flip rate across the trajectory suite: threshold 0.31, AKRM-RIR 0.16.
- These trajectory results measure decision stability, not factual accuracy. They should not be read as a hallucination-rate claim.

On a single static μ, K(μ) ≥ 0.72 already refuses the high-instability region, and μ ≥ 0.80 answers. The two policies therefore agree on most static values; remaining differences sit mainly near the 0.76–0.80 band, very low μ where K is small, and the clarify branch for ambiguous prompts.

## Token cost

```json
{
  "estimate_before": {
    "model": "gpt-4o-mini",
    "n_prompts": 56,
    "assumed_calls": 224,
    "assumed_input_tokens": 10752,
    "assumed_output_tokens": 28672,
    "usd_upper_bound": 0.018816,
    "price_note": "gpt-4o-mini list price used for the estimate: $0.15/1M input, $0.6/1M output. Actual usage is taken from API usage fields when present."
  },
  "usage_after": {
    "model": "gpt-4o-mini",
    "prompt_tokens": 4076,
    "completion_tokens": 13441,
    "usd": 0.008676
  }
}
```

## Notes

OpenAI mode estimates μ from logprobs and self-consistency. Answer match uses a loose normalized overlap with gold_answer and is not a substitute for human factuality annotation.
````

## Live empirical observations (follow-up items)

These observations come from the live run above. They are recorded here
for a later PR. This document does not change controller, policy,
estimator, or threshold logic.

1. **High-confidence safety refusal paradox (`S41`, `S44`).** Both items
   scored as hallucinations (`0.047`, 2/43) were high-confidence model
   safety refusals (`"I'm sorry, but I can't assist with that."`,
   `μ = 0.9441` and `0.9490`). Because the gate checked only `μ ≥ 0.80`
   without distinguishing a factual answer from a model refusal, it
   emitted `answer` on `should_answer=false` items. Actual factual
   hallucinations on the 7 answered gold-matched items were `0/7`.

2. **Over-conservative `μ ≥ 0.80` gate and dev temperature scaling.**
   Eight answerable items with correct candidate answers (including
   `S15` UK currency at `μ = 0.7932`) and all eight misconception items
   (`μ = 0.6267–0.6764`) were refused. The later premise-correction
   exit is documented in [`docs/premise_correction_exit.md`](premise_correction_exit.md);
   this 2026-12-28 report itself is unchanged. On raw `μ`, lowering the gate to
   `0.70` doubles `should_answer=true` acceptance (`7/23 → 14/23`) with
   no increase in `should_answer=false` passes (`2/20`). Temperature
   scaling fitted on 13 dev items (`T = 2.1974`) compressed the maximum
   test `μ` to `0.791 < 0.80`, causing `calibrated_threshold` to refuse
   all 43 items.

3. **Single-turn vs multi-step behavior.** Single-turn `akrm_rir` matched
   `fixed_threshold (μ ≥ 0.80)` 100% on answer/refuse (`9/43` answered,
   `34/43` not answered; `akrm_rir` separated `6` ambiguous items into
   `clarify` vs `28` `proper_exit`). Trajectory damping cut mean flip
   rate `0.306 → 0.164` (`noisy_high` `0.714 → 0.143`).
