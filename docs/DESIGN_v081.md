# Design: hybrid decision (v0.8.1)

Research prototype. Not legal advice. Inference stays offline after the model is cached.

## Model

The embedding model is unchanged: `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`, revision `e8f8c211226b894fcb81acc59f3b34ba3efd5f42`, Apache-2.0. Weights are in `src/akrm_rir/semantic_weights.npz`.

## Decision

Messages are split into sentences, and quoted spans are added as segments. Greetings, closings, headers, and short fillers are not scored. Each remaining sentence is scored alone and together with the next content sentence.

A v0.7.0 promise is kept unless the message is a client header, a blocked control family, or a process-only commitment. A formal written undertaking stays RED even when the semantic score is low. Reported speech is a promise only when the lawyer is the speaker. A third party repeating a lawyer's words stays vetoed.

Semantic promotion requires all of the following: the window is not a filler, it names a legal outcome rather than only a process step, it has a future or assertive orientation, and the message is not blocked by a client header, denial, hedge, past result, warning, court address, or non-legal certainty.

If `sentence-transformers` is missing, or `AKRM_SEMANTIC=0`, the detector returns the v0.7.0 decision.

## Scoring

```python
from akrm_rir.criminal_certainty import detect_certainty_promise

result = detect_certainty_promise(text, addressee="unknown")
print(result.is_promise, result.explanation)
```

```python
from akrm_rir.outcome_certainty import score_sentence_csv
score_sentence_csv("data/dev_v070.csv")
```

## ONNX

An ONNX runtime was not added, so CI does not gain a new dependency. The same Hub revision publishes ONNX exports under `onnx/`. A later web port can download that file at the pinned revision and apply the linear head in `semantic_weights.npz`.

## CV

`scripts/cv_hybrid_v081.py` splits folds by message. Results are in `docs/semantic_cv_v081.json`.
