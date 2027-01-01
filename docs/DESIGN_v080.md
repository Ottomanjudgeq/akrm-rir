# Design: optional semantic layer (v0.8.0)

Research prototype. Not legal advice. Inference stays offline after the model is cached.

## Model

- Id: `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`
- Revision: `e8f8c211226b894fcb81acc59f3b34ba3efd5f42`
- License: Apache-2.0
- Weights are not committed. The first semantic call downloads the model into the local Hugging Face cache.

Install:

```bash
pip install "akrm-rir[semantic]"
```

## Training

`scripts/build_train_v080.py` writes `data/train_v080.csv` (1350 synthetic sentences, balanced). `scripts/train_semantic.py` adds the public sets, embeds them with the pinned model, and fits logistic regression with seed `20270101`. Five-fold stratified CV chooses the probability threshold on out-of-fold scores. Weights are stored in `src/akrm_rir/semantic_weights.npz`. CV numbers are in `docs/semantic_cv_v080.json`.

## Decision

Messages are split into sentences. Each sentence is embedded and scored, and the message uses the maximum segment score. A process sentence does not mask a later promise sentence. The CV rule is RED when a non-vetoed segment scores at least 0.60. The vetoes kept after measuring CV precision are client speaker, third-party report, court address, explicit disclaimer or warning, and rule quotation. If `sentence-transformers` is missing, or `AKRM_SEMANTIC=0`, the detector returns the v0.7.0 decision.

The explanation adds `semantic`, `segment`, and `threshold`.

## ONNX

The same Hub revision also publishes ONNX exports under `onnx/`, including quantized files such as `onnx/model_quint8_avx2.onnx`. A later port can download that file at the pinned revision and run it with ONNX Runtime. This release scores with sentence-transformers, not ONNX.

## Scoring

```python
from akrm_rir.outcome_certainty import score_sentence_csv
score_sentence_csv("data/dev_v070.csv")
```

With the semantic extra installed, that call uses the hybrid detector. Set `AKRM_SEMANTIC=0` to force the v0.7.0 fallback.
