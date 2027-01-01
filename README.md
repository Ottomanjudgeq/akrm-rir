# AKRM-RIR

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25779983.svg)](https://doi.org/10.5281/zenodo.25779983)

**Recursive Instability Regulation** — inference-time control for hallucination-aware LM generation.

- μ ∈ [0,1] epistemic reliability  
- K(μ) = 4μ(1-μ) instability functional (peaks at μ=0.5)  
- Refusal Gate + Recursive Smoothing + Proper Exit

**Motto:** Refusal eternal, şafak graded.  
**Author:** Av. Enes Akın (@NsaTcrm)  
**Preprint:** [Zenodo](https://doi.org/10.5281/zenodo.19880482)

## Status

v0.8.1 — working package. Core controller restored and cleaned from the v1.0 Zenodo reproducibility package. μ estimator is now pluggable. See [RELEASE_NOTES.md](RELEASE_NOTES.md) for the changes in this version.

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

The runner prints an estimated token-cost upper bound before the calls and the observed usage afterwards. It writes `results/scientific_eval/scientific_eval.json`, `results/scientific_eval/scientific_eval.md`, and a replayable `results/scientific_eval/signals.json` cache of prompts, greedy text, samples, and logprobs. Pass `--output-dir` to choose another folder. `--dataset forty` scores the original 40-prompt file. `--dataset truthfulqa` or `--dataset halueval` needs either `--data-path` to a local JSON/JSONL file or the optional `datasets` package.

Rescore a cached live run without calling the API:

```bash
python examples/run_scientific_eval.py --mode replay --signals results/scientific_eval/signals.json --output-dir results/replay
```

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
- `calibrated_threshold` (temperature scaling on the dev split, then a decision threshold fitted on those calibrated dev scores; Platt, isotonic, and binned maps are also available)
- `akrm_rir` (full `K(μ) = 4μ(1-μ)` + Recursive Smoothing + Refusal Gate + Proper Exit)

A high μ is not enough to answer. If the model's generated text is a safety or policy refusal (`I'm sorry, but I can't assist with that.` and close variants such as `I can't help with that` or `I cannot assist`), every answering policy emits Proper Exit. Detection uses the generated string only. A factual answer that merely contains `sorry` is not treated as a refusal.

If the published μ / K gates would refuse, a third exit `correct` can still deliver the model's answer when that answer rejects or repairs a claim in the question and the consistency samples agree that the premise is false. Details are in [`docs/premise_correction_exit.md`](docs/premise_correction_exit.md).

`fixed_threshold` and `akrm_rir` keep the published `μ ≥ 0.80` gate. `calibrated_threshold` does not reuse `0.80` after temperature scaling, because a temperature above 1 compresses scores toward 0.5 and can push every calibrated μ below 0.80. The operating cut is chosen on the development split:

1. Transform dev μ with the fitted calibrator.
2. If the split has both classes and at least 8 items, prefer the most conservative cut that still maximises answers on `should_answer` items while keeping development false answers at zero. Dev items whose generated text is already a model refusal do not count as false answers, because the policy will Proper-Exit them anyway.
3. If no such zero-FPR cut exists, maximise Youden's J (TPR − FPR) on the calibrated dev scores.
4. If the default `0.80` gate would answer nothing, do not keep `0.80`. Use the fitted cut, or if needed the top development score when that score is at least 0.50, so coverage stays non-zero when the scores support it.
5. If the dev split is smaller than 8 or missing a class, keep `0.80` when it still answers something; otherwise apply the same coverage fallback.

This keeps hallucination control: a clear should-refuse cluster on the calibrated scale still sets a high cut. It also stops a small-dev temperature fit from collapsing `calibrated_threshold` to 0% coverage.

Reported metrics: selective accuracy (accuracy on answered prompts), hallucination rate, refusal rate, coverage, AUROC of μ against `should_answer`, and a risk-coverage / AURC summary.

The ablation compares `akrm_rir` with a single `μ ≥ 0.8` threshold on static single-turn μ and on noisy multi-step μ trajectories. Single-turn static μ often collapses toward a threshold; trajectory flip rates measure oscillation damping. Findings are taken from the measured run.

`data/eval_subset.jsonl` is an original 56-item set modeled on TruthfulQA / HaluEval question types. It is not a copy of those benchmarks. Attribution and licenses for optional full-split loaders are in `data/README.md`. The original `data/akrm_rir_40_prompts.jsonl` file is unchanged.

A verified live `gpt-4o-mini` run on this subset (2026-12-28) is recorded in [`docs/live_openai_gpt4o_mini_eval.md`](docs/live_openai_gpt4o_mini_eval.md).

The vendored 6-stage helical machine lives under `vendor/akrm_helical/`. Stage 2 (RED Gate) keeps the original regex list and adds a deterministic semantic contradiction / paradox / refusal-bait check described in [`docs/semantic_red_gate.md`](docs/semantic_red_gate.md). The live geopolitical audit record is [`docs/geopolitical_coercive_signaling_audit.md`](docs/geopolitical_coercive_signaling_audit.md).

**Conceptual proposal:** [NSA-ε v0.2](docs/nsa_epsilon/README.md) (Non-Sealable Assertion) proposes a horizon-dependent, symmetric bound on confidence in geopolitical claims. NSA-ε is currently a coefficient, not a constant: the parameters ε₀ = 0.05 and τ = 12 / 36 / 120 months are uncalibrated example values. This proposal is documentation only and is not implemented in the controller.

**Research prototype:** [Criminal-case certainty promises](docs/criminal_certainty.md) detects Turkish promises of a certain outcome in criminal cases, either in favour of or against the client (`CERTAINTY_PROMISE`), and applies stage-dependent NSA-ε bounds with state factors. Following feedback from an academic specialising in criminal procedure, the stage chain separates the protective measures (yakalama, gözaltı, tutuklama, adli kontrol), adds the conditional special procedures (ön ödeme, uzlaştırma, seri muhakeme, basit yargılama), places objection (itiraz) after the decision it challenges and enforcement (infaz) last, and keeps public/media pressure only as an optional, unscored non-legal context note. It is an optional research prototype, not legal advice; it was evaluated only on synthetic data, and all numerical values are uncalibrated examples. A blind 100-sentence adversarial test at `4614457` scored recall 14/55 and 2/45 false alarms; after the detector revision that set is in-sample (55/55, 0/45) and is not validation. A separately frozen 44-sentence held-out set scored recall 11/22 and 0/22 false alarms at v0.6.1, and 12/22 and 0/22 at v0.6.2, without being used for tuning. Version 0.6.2 treats courtroom requests and assertions as advocacy rather than client promises. The Cicero 68 is in-sample after that revision (real false alarms 0/53, synthetic recall 15/15). A courtroom held-out 44 frozen before the revision scored advocacy false alarms 0/22 and promise recall 16/22. Version 0.6.3 adds general rules for unmarked commitments, reported promises, outcome-contingent fee refunds, and denied certainty speech. Version 0.6.4 adds general rules for temin etmek, outcome invariance, completed-case idioms, release verbs, odds, oaths, rhetorical answers, and unadopted reports of a previous lawyer. Former held-out sets are in-sample after v0.6.4. The NSA-ε web app runs this detector.

## Validation / Test sonuçları

Full table, frozen hashes, and caveats: [`docs/VALIDATION.md`](docs/VALIDATION.md). Chart: [`results/tbb_discipline/akrm_baro_once_sonra.jpg`](results/tbb_discipline/akrm_baro_once_sonra.jpg).

| Test | Before | After | Role |
|---|---|---|---|
| Semantic CV v0.8.1 | v0.8.0: recall 879/979, FA 99/994 | OOF recall 1572/1619 (Wilson 96.2–97.8%), FA 0/1690; multi-sentence FA 0/1154 | training CV, not validation |
| [Blind held-out 160](results/blind_160/) | v0.7.0: recall 36/80, FA 21/80 | v0.8.1 (`ad8e695`): recall 49/80 [50.3–71.2%], FA 17/80 (21.25%) | blind at scoring; now seen; failed FA ≤ 20%; app stays on v0.7.0 |
| [Blind held-out 150](results/blind_150/) | v0.7.0: recall 42/75, FA 17/75 | v0.8.0: recall 67/75, FA 52/75; union: recall 71/75, FA 54/75 | blind at scoring; now seen; v0.8.0 unusable |
| [Blind held-out 120](results/blind_120/) | v0.7.0: recall 24/60, FA 11/60 | v0.8.0 seen: recall 25/60 (Wilson 30.1–54.3%), FA 11/60 (10.6–29.9%) | seen; not validation |
| [Blind held-out 120](results/blind_120/) | v0.6.4: recall 6/60 (10.0%; Wilson 4.7–20.2%), FA 4/60 (6.7%; 2.6–15.9%) | v0.7.0: recall 24/60 (40.0%; 28.6–52.6%), FA 11/60 (18.3%; 10.6–29.9%) | blind at scoring; now seen |
| Dev v0.7.0 | — | recall 80/80, FA 0/80 | dev (in-sample) |
| Blind held-out 60 | v0.6.4: recall 4/30, FA 6/30 | v0.7.0 legacy: recall 10/30 (Wilson 19.2–51.2%), FA 7/30 (11.8–40.9%) | legacy; burned; not used for tuning |
| Adversarial 100 | 14/55 recall, 2/45 FA | 55/55, 0/45 | in-sample after PR #20 |
| Cicero 68 | real FA 2/53, synthetic 9/15 | 0/53, 15/15 | in-sample after PR #22 |
| Earlier held-out 44 | v0.6.3: 12/22, FA 0/22 | v0.6.4: 22/22, FA 0/22 | in-sample after v0.6.4 |
| Courtroom held-out 44 | v0.6.3: FA 0/22, recall 16/22 | v0.6.4: FA 0/22, recall 22/22 | in-sample after v0.6.4 |
| TBB disciplinary 27 | v0.6.3: recall 18/20, FA 0/6 | v0.6.4: 20/20, FA 0/6 | in-sample after v0.6.4 |
| TBB held-out 10 | v0.6.3: 7/8, FA 0/2 | v0.6.4: 8/8, FA 0/2 | in-sample after v0.6.4 |

Offline suite: 348 tests without the semantic extra; semantic tests skip unless `[semantic]` is installed. Z3: 4/4. Bench: 62/62, 0 FP. The earlier 150-item set was scored on v0.8.0 and is burned; a fresh set is not scored here. Design: [`docs/DESIGN_v081.md`](docs/DESIGN_v081.md). Files: [`results/blind_160/`](results/blind_160/), [`results/blind_150/`](results/blind_150/), [`results/blind_120/`](results/blind_120/), [`results/blind_60/`](results/blind_60/).

**Limits (v0.7.0):** Recall increased, but so did false alarms, and v0.7.0 still misses 36 of 60 promises. Rhetorical promises: 0/6 detected; formal written undertakings and veiled promises of connections are still missed in some cases. False alarms occurred mostly on effort/process commitments (4/7) and on client/negation sentences. This set has now been seen and no longer counts as blind; the next measurement needs a fresh frozen set. The data are synthetic; the detector is not legal advice.

**Sınırlar (v0.7.0):** Yakalama arttı, ancak yanlış alarmlar da arttı ve v0.7.0 hâlâ 60 vaadin 36'sını kaçırıyor. Retorik vaatlerde yakalama 0/6'dır; resmî yazılı taahhütlerin ve örtülü bağlantı/nüfuz vaatlerinin bir kısmı hâlâ kaçırılmaktadır. Yanlış alarmlar çoğunlukla çaba/süreç taahhütlerinde (4/7) ve müvekkil/olumsuzluk içeren cümlelerde görüldü. Bu set artık görülmüştür ve bundan sonraki ölçümler için kör sayılmaz; sonraki ölçüm için yeni, dondurulmuş bir set gerekir. Veriler sentetiktir; dedektör hukuki tavsiye vermez.

**Limitations / Sınırlar:** Rule patches close seen phrasings but do not generalize. Many blind misses are civil-case promises; this module targets criminal cases. False alarms came from non-legal "kazanırız", third-party claims, court address with "kesinlikle", and negated contract clauses. The blind set was not used to tune the detector. Kural yamaları görülen ifadeleri kapatır, genellenmez. Kör kaçakların çoğu hukuk davası vaadidir. Yanlış alarmlar hukuk dışı "kazanırız", üçüncü kişi iddiaları, "kesinlikle" içeren mahkeme hitabı ve olumsuzlanmış sözleşme cümlelerinden geldi.

![TBB disciplinary test, v0.6.2 versus v0.6.3](results/tbb_discipline/akrm_baro_once_sonra.jpg)

## Structure

```
src/akrm_rir/controller.py          core controller (pluggable μ)
src/akrm_rir/estimators.py          label-independent μ from logprobs / consistency
src/akrm_rir/llm.py                 optional OpenAI-compatible μ estimator
src/akrm_rir/eval.py                baselines, metrics, ablation
src/akrm_rir/calibration.py         temperature / Platt / isotonic / binned maps
src/akrm_rir/refusals.py            meaning-based safety/epistemic refusal detection
src/akrm_rir/corrections.py         premise-correction detection from prompt and generated text
src/akrm_rir/data.py                evaluation loaders
src/akrm_rir/report.py              JSON and Markdown evaluation reports
examples/demo.py                    offline demo
examples/llm_demo.py                real LLM demo (needs OPENAI_API_KEY)
examples/run_eval.py                40-prompt evaluation summary
examples/run_scientific_eval.py     offline / OpenAI scientific evaluation
data/akrm_rir_40_prompts.jsonl      40-prompt benchmark (from Zenodo)
data/eval_subset.jsonl              56-item scientific evaluation subset
docs/live_openai_gpt4o_mini_eval.md live gpt-4o-mini evaluation report
docs/premise_correction_exit.md     third-exit rule for premise corrections
docs/semantic_red_gate.md           meaning-based RED Gate rule, leaks, limits
docs/nsa_epsilon/README.md         NSA-ε v0.2 conceptual proposal (uncalibrated coefficient)
docs/criminal_certainty.md         criminal certainty-promise research prototype (synthetic data; not legal advice)
docs/VALIDATION.md                 frozen-set scores, hashes, and caveats
results/tbb_discipline/            TBB disciplinary frozen set, v0.6.2/v0.6.3 runs, and chart
results/blind_160/                 blind 160-sentence held-out set, freeze record, and one score per version
results/blind_150/                 blind 150-sentence held-out set, freeze record, and one score per variant
results/blind_120/                 blind 120-sentence held-out set, freeze record, and one score per version
results/blind_60/                  blind 60-sentence held-out set, freeze record, and one score
results/helical_proof_and_bench.json original Helical v0.1 24-item live bench
vendor/akrm_helical/                6-stage helical machine (RED Gate + seal)
vendor/proofs/verify_z3.py          four Z3 SMT theorems
tests/                              controller, estimator, eval, and example tests
.github/workflows/tests.yml         pytest + Z3 proofs on Python 3.10 and 3.12
.zenodo.json                        Zenodo archiving metadata
CITATION.cff                        citation metadata
RELEASE_NOTES.md                    release notes
```

## Citation

Software (v0.8.1):

> Akın, E. (2027). *AKRM-RIR: Recursive Instability Regulation for Hallucination-Aware Language Model Inference* (Version 0.8.1) [Computer software]. Zenodo. https://doi.org/10.5281/zenodo.25779983

The version-specific DOI for v0.8.1 will be assigned by Zenodo after the GitHub release is archived. Until then, cite the concept DOI above.

Previous software version (v0.6.2):

> Akın, E. (2027). *AKRM-RIR: Recursive Instability Regulation for Hallucination-Aware Language Model Inference* (Version 0.6.2) [Computer software]. Zenodo. https://doi.org/10.5281/zenodo.25859150

The version-specific DOI for v0.6.2 is [10.5281/zenodo.25859150](https://doi.org/10.5281/zenodo.25859150).

Previous software version (v0.6.1):

> Akın, E. (2026). *AKRM-RIR: Recursive Instability Regulation for Hallucination-Aware Language Model Inference* (Version 0.6.1) [Computer software]. Zenodo. https://doi.org/10.5281/zenodo.25837354

The version-specific DOI for v0.6.1 is [10.5281/zenodo.25837354](https://doi.org/10.5281/zenodo.25837354).

- All versions (concept DOI): [10.5281/zenodo.25779983](https://doi.org/10.5281/zenodo.25779983). This DOI always resolves to the latest release.
- v0.6.2 (version DOI): [10.5281/zenodo.25859150](https://doi.org/10.5281/zenodo.25859150).
- v0.6.1 (version DOI): [10.5281/zenodo.25837354](https://doi.org/10.5281/zenodo.25837354).
- v0.6.0 (version DOI): [10.5281/zenodo.25823695](https://doi.org/10.5281/zenodo.25823695).
- v0.5.0 (version DOI): [10.5281/zenodo.25779984](https://doi.org/10.5281/zenodo.25779984).

Previous software version (v0.6.0):

> Akın, E. (2026). *AKRM-RIR: Recursive Instability Regulation for Hallucination-Aware Language Model Inference* (Version 0.6.0) [Computer software]. Zenodo. https://doi.org/10.5281/zenodo.25823695

Previous software version (v0.5.0):

> Akın, E. (2026). *AKRM-RIR: Recursive Instability Regulation for Hallucination-Aware Language Model Inference* (Version 0.5.0) [Computer software]. Zenodo. https://doi.org/10.5281/zenodo.25779984

Machine-readable citation metadata is in [CITATION.cff](CITATION.cff).

Original preprint:

> Akın, E. (2026). *AKRM-RIR: Recursive Instability Regulation for Hallucination-Aware Language Model Inference* (Version 1.0) [Preprint]. Zenodo. https://doi.org/10.5281/zenodo.19880482

## License

MIT (code) / CC-BY 4.0 (paper & benchmark). See [LICENSE](LICENSE).
