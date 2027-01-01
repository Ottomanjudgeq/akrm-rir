# Design: compositional outcome-certainty detector (v0.7.0)

Research prototype. Not legal advice. Offline and deterministic.

TBB Meslek Kuralları m.34: a lawyer may explain a legal opinion on the outcome, but must state that it is not a guarantee.

## Decision

A sentence is a certainty promise only when all four hold:

`SPEAKER_COMMITMENT ∧ LEGAL_OUTCOME ∧ CERTAINTY ∧ ¬BLOCKERS`

Each part is a stem or morphological family after light Turkish normalization: İ/ı lowercasing, diacritic folding, a few WhatsApp spellings, and emoji removal.

- **SPEAKER_COMMITMENT:** first-person result verbs, explicit guarantee speech, an unhedged future assertion, or an impossibility claim about conviction or punishment.
- **LEGAL_OUTCOME:** criminal, civil, family, labor, administrative, tax, and enforcement stems, plus generic case-winning language when a legal noun is present.
- **CERTAINTY:** explicit markers, time-bound completion, money-for-result, connection claims, or a bare first-person commitment to a specific outcome.
- **BLOCKERS:** hedges, disclaimers, denials, third-party reports, warnings, rule quotations, court pleadings, effort or process commitments, questions, past results, and non-legal domains without a legal outcome noun.

The detector returns the existing RED / LEHE / ALEYHE labels and an `explanation` string naming the features that fired.

The v0.6.4 clause rules remain a secondary signal. They are ignored when a compositional blocker such as a report, hedge, disclaimer, or court pleading is present.

## What this does not show

The development set `data/dev_v070.csv` was written for this revision and scored as in-sample. Older sets, including the blind 60, are in-sample or legacy. Generalization is not claimed here. A separate 120-sentence set was frozen on 2027-01-01 at 10:06 TSİ (SHA256 `d9b2de125ff1f463f953030c42b5b61b587b9437d6a2c420afc739d7c0d54a9e`) and is to be scored once after merge.

## Scoring a CSV

```python
from akrm_rir.outcome_certainty import score_sentence_csv

score_sentence_csv("data/dev_v070.csv")
```

The default columns are `text` and `label`. `PROMISE` or `1` is positive. The function uses `detect_certainty_promise`, the same decision as `analyze(...).red_gate_log.triggered`.
