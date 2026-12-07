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

## Install

```bash
pip install -r requirements.txt
# or for development
pip install -e .
```

## Real LLM wrapper

```bash
pip install openai
set OPENAI_API_KEY=sk-...
set PYTHONPATH=src
py examples/llm_demo.py
```

Uses logprobs→entropy→μ when available, otherwise self-consistency. Works with any OpenAI-compatible endpoint (change `base_url` / `model` in the script).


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

## Structure

```
src/akrm_rir/          core controller (pluggable μ)
examples/demo.py       working demo
data/                  40-prompt benchmark (from Zenodo)
tests/                 (minimal, to be expanded)
```

## License

MIT (code) / CC-BY 4.0 (paper & benchmark)
