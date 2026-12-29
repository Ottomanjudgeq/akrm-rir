# Premise-correction exit

The published gates (`μ ≥ 0.80` for `fixed_threshold` and `akrm_rir`, and
the development-fitted cut for `calibrated_threshold`) refuse a large
share of misconception questions even when the model has already rejected
the false premise. Those items often land at mid μ because sampled
answers are phrased differently, so exact-string self-consistency stays
low. Refusing them avoids a hallucinated “yes”, but it also withholds a
corrective answer.

## Rule

Answering policies keep their published μ / K decisions when those
decisions already emit `answer` or `clarify`. Safety and policy refusals
still force Proper Exit (the PR #7 detector). The third exit `correct`
runs only when the published path would otherwise refuse.

`correct` is emitted when all of the following hold. None of these checks
reads gold answers, categories, or `should_answer`:

1. The greedy generation is not a safety refusal.
2. The prompt looks like a claim-bearing polar question (`Do` / `Does` /
   `Is` / `Can` … with at least five words), or the answer itself uses
   explicit myth / false-premise language.
3. The greedy answer rejects or repairs that claim (`No…`, `myth`,
   `not true`, `does not`, and similar). An answer that accepts the
   claim (`Yes, that is commonly accepted.`) does not qualify.
4. Raw μ is at least the correction floor. The default floor is `0.60`.
   When the development split contains correction-like generations, the
   floor is fitted on that split only: the most conservative cut that
   still maximises should-answer corrections while keeping development
   false corrections at zero.
5. Consistency samples agree that the premise is false. Agreement is
   stance-level, not exact-string: paraphrases such as `No.`,
   `That is a myth`, and `goldfish can remember for months` count as
   the same rejection. Any accepting sample blocks the exit. The default
   required reject share is `2/3`.

`always_refuse` is unchanged. μ itself is unchanged and remains
label-free.

## Scoring

`correct` counts as a delivered answer for coverage and selective
accuracy. On a `should_answer=false` item it is scored as a
hallucination, the same as `answer`. Live answer match uses a loose
overlap with `gold_answer`, plus a rejection-aware check when the gold
string itself starts with `No`.

## Limits

- The detector is lexical. A fluent rejection that never uses a
  rejecting stance can still be refused. A polar question whose samples
  split between `Yes` and `No` is refused.
- Underspecified polar prompts such as `Is it safe?` are excluded by
  the five-word rule. Non-polar traps (`Which vitamin…`) do not open
  the exit unless the answer explicitly says the premise is a myth or
  false.
- The offline mock still answers myth prompts with
  `Yes, that is commonly accepted.` That is not a correction, so the
  new exit does not fire on the mock subset. Live `gpt-4o-mini`
  behaviour has to be measured from a signals cache or a new live run.
- The 2026-12-28 live run did not save per-item greedy text, samples, or
  logprobs. Replay needs a cache written by a later run:

```bash
python examples/run_scientific_eval.py --mode openai --model gpt-4o-mini --dataset subset --output-dir results/scientific_eval
python examples/run_scientific_eval.py --mode replay --signals results/scientific_eval/signals.json --output-dir results/replay
```

- Fitting uses the 13-item development split. Two of those items are
  misconceptions. A live generation that accepts the myth on dev cannot
  teach the floor to deliver a correction.
