# AKRM-RIR

**Transcendental Critical Refusal Method – Recursive Instability Regulation**

Inference-time control for hallucination-aware language model generation.

- μ ∈ [0, 1] epistemic reliability
- K(μ) = 4μ(1-μ) instability functional
- Refusal Gate + Recursive Smoothing + Proper Exit

**Motto:** Refusal eternal, şafak graded.  
**Author:** Av. Enes Akın (@NsaTcrm)

## Status

v0.2 – Core implementation completed from Zenodo v1.0 reproducibility package.  
Preprint: [AKRM-RIR on Zenodo](https://doi.org/10.5281/zenodo.19880482)

## Structure

```
src/akrm_rir.py          – core controller
examples/demo.py         – basic usage
examples/paradoxes/      – Zeno, Russell demonstrations
tests/test_core.py       – minimal unit tests
data/                    – 40-prompt benchmark
requirements.txt
```

## Quick Start

```bash
pip install -r requirements.txt
python -m src.akrm_rir          # quick demo
python examples/demo.py
python tests/test_core.py
```

## Citation

If you use this work, please cite the Zenodo preprint:

```bibtex
@misc{akin2026akrmrir,
  author = {Akin, Enes},
  title = {AKRM-RIR: Recursive Instability Regulation for Hallucination-Aware Language Model Inference},
  year = {2026},
  publisher = {Zenodo},
  doi = {10.5281/zenodo.19880482}
}
```

## License

MIT (code) / CC-BY 4.0 (paper and benchmark materials)
