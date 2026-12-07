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
```

- `python -m pip install -e ".[dev]"` installs this package and pytest. The core dependency is NumPy, the same list as `requirements.txt`.
- `pytest` runs the controller tests.
- `examples/demo.py` is the offline demo (category estimator and entropy → μ). No API key.
- `examples/run_eval.py` runs the 40-prompt benchmark in `data/` and prints the summary counts.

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

## Structure

```
src/akrm_rir/controller.py          core controller (pluggable μ)
src/akrm_rir/llm.py                 optional OpenAI-compatible μ estimator
examples/demo.py                    offline demo
examples/llm_demo.py                real LLM demo (needs OPENAI_API_KEY)
examples/run_eval.py                40-prompt evaluation summary
data/akrm_rir_40_prompts.jsonl      40-prompt benchmark (from Zenodo)
tests/                              controller, LLM-wrapper, and example tests
.github/workflows/tests.yml         pytest on Python 3.10 and 3.12
```

## License

MIT (code) / CC-BY 4.0 (paper & benchmark). See [LICENSE](LICENSE).
