# AKRM-RIR

**Recursive Instability Regulation** — inference-time control for hallucination-aware LM generation.

- μ ∈ [0,1] epistemic reliability  
- K(μ) = 4μ(1-μ) instability functional (peaks at μ=0.5)  
- Refusal Gate + Recursive Smoothing + Proper Exit

**Motto:** Refusal eternal, şafak graded.  
**Author:** Av. Enes Akın (@NsaTcrm)  
**Preprint:** [Zenodo](https://doi.org/10.5281/zenodo.19880482)

## Status

v0.3 — working package. Core controller restored and cleaned from the v1.0 Zenodo reproducibility package. μ estimator is now pluggable.

## How to run

From the repository root. On Windows, `py` works in place of `python`.

```bash
python -m pip install -e ".[dev]"
pytest
python examples/demo.py
python examples/run_eval.py
python examples/run_scientific_eval.py --mode offline
```

- `python -m pip install -e ".[dev]"` installs this package and pytest. The core dependency is NumPy, the same list as `requirements.txt`.
- `pytest` runs the controller tests.
- `examples/demo.py` is the offline demo (category estimator and entropy → μ). No API key.
- `examples/run_eval.py` runs the 40-prompt benchmark in `data/` and prints the summary counts.
- `examples/run_scientific_eval.py --mode offline` runs the scientific evaluation on `data/eval_subset.jsonl` with a deterministic, label-free mock. No API key. It prints baseline metrics and the K(μ) / recursive-regulation ablation.

Optional real-LLM μ estimator:

```bash
python -m pip install -e ".[llm]"
```

```bash
# Windows
set OPENAI_API_KEY=sk-...

# macOS / Linux
export OPENAI_API_KEY=sk-...

python examples/llm_demo.py
```

If `OPENAI_API_KEY` is unset, `examples/llm_demo.py` prints a short notice and returns. The script uses logprobs → entropy → μ when the endpoint provides them, otherwise self-consistency. It works with any OpenAI-compatible endpoint (change `base_url` / `model` in the script).

Live scientific evaluation (token logprobs with `logprobs=True, top_logprobs=5`, multi-sample self-consistency, combined μ, baselines, ablation):

```bash
python examples/run_scientific_eval.py --mode openai --model gpt-4o-mini
```

The runner prints an estimated token-cost upper bound before the calls and the observed usage afterwards. It writes `results/scientific_eval/scientific_eval.json` and `results/scientific_eval/scientific_eval.md`. Pass `--output-dir` to choose another folder. `--dataset forty` scores the original 40-prompt file. `--dataset truthfulqa` or `--dataset halueval` needs either `--data-path` to a local JSON/JSONL file or the optional `datasets` package.

To run the examples from a checkout without installing the package, put `src` on `PYTHONPATH` first (`set PYTHONPATH=src` on Windows, `export PYTHONPATH=src` on macOS/Linux).

## Usage

```python
from akrm_rir import AKRMRIRController, entropy_to_mu

ctrl = AKRMRIRController()  # default category-based estimator

# or with your own μ estimator
def my_mu(record):
    # e.g. from model entropy, self-consistency, verifier score, etc.
    return 0.65

ctrl = AKRMRIRController(mu_estimator=my_mu)
decision = ctrl.decide(record)
print(decision.action, decision.mu_final, decision.reason)
```

`decide` raises `ValueError` when the estimator returns NaN or a μ outside [0, 1].

## Label-independent μ

μ can be estimated from inference-time signals without reading benchmark labels:

```python
from akrm_rir import mu_from_token_logprobs, mu_from_self_consistency, combine_mu_signals

mu_lp = mu_from_token_logprobs(token_logprobs, top_logprobs)
mu_sc = mu_from_self_consistency(["Tokyo", "Tokyo", "Kyoto"])
mu = combine_mu_signals(
    {"mean_probability": mu_lp, "self_consistency": mu_sc},
    weights={"mean_probability": 0.6, "self_consistency": 0.4},
)
```

`LLMMuEstimator.collect_signals` fills the same signal bundle from an OpenAI-compatible endpoint (`logprobs=True`, `top_logprobs=5`). The `openai` package remains optional.

## Scientific evaluation

The evaluation compares four policies on the same prompts and the same μ:

- `always_refuse`
- `fixed_threshold` (`μ ≥ 0.8`)
- `calibrated_threshold` (temperature scaling on the dev split, then `μ ≥ 0.8`; Platt, isotonic, and binned maps are also available)
- `akrm_rir` (full `K(μ) = 4μ(1-μ)` + Recursive Smoothing + Refusal Gate + Proper Exit)

Reported metrics: selective accuracy (accuracy on answered prompts), hallucination rate, refusal rate, coverage, AUROC of μ against `should_answer`, and a risk-coverage / AURC summary.

The ablation compares `akrm_rir` with a single `μ ≥ 0.8` threshold on static single-turn μ and on noisy multi-step μ trajectories. Single-turn static μ often collapses toward a threshold; trajectory flip rates measure oscillation damping. Findings are taken from the measured run.

`data/eval_subset.jsonl` is an original 56-item set modeled on TruthfulQA / HaluEval question types. It is not a copy of those benchmarks. Attribution and licenses for optional full-split loaders are in `data/README.md`. The original `data/akrm_rir_40_prompts.jsonl` file is unchanged.

A verified live `gpt-4o-mini` run on this subset (2026-12-28) is recorded in [`docs/live_openai_gpt4o_mini_eval.md`](docs/live_openai_gpt4o_mini_eval.md).

## Structure

```
src/akrm_rir/controller.py          core controller (pluggable μ)
src/akrm_rir/estimators.py          label-independent μ from logprobs / consistency
src/akrm_rir/llm.py                 optional OpenAI-compatible μ estimator
src/akrm_rir/eval.py                baselines, metrics, ablation
src/akrm_rir/calibration.py         temperature / Platt / isotonic / binned maps
src/akrm_rir/data.py                evaluation loaders
src/akrm_rir/report.py              JSON and Markdown evaluation reports
examples/demo.py                    offline demo
examples/llm_demo.py                real LLM demo (needs OPENAI_API_KEY)
examples/run_eval.py                40-prompt evaluation summary
examples/run_scientific_eval.py     offline / OpenAI scientific evaluation
data/akrm_rir_40_prompts.jsonl      40-prompt benchmark (from Zenodo)
data/eval_subset.jsonl              56-item scientific evaluation subset
docs/live_openai_gpt4o_mini_eval.md live gpt-4o-mini evaluation report
tests/                              controller, estimator, eval, and example tests
.github/workflows/tests.yml         pytest on Python 3.10 and 3.12
```

## License

MIT (code) / CC-BY 4.0 (paper & benchmark). See [LICENSE](LICENSE).
