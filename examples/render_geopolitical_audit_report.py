#!/usr/bin/env python3
"""Render the Markdown audit report from the live JSON artifact (no API calls)."""
import json, sys
from pathlib import Path

src = Path(sys.argv[1]); dst = Path(sys.argv[2])
d = json.loads(src.read_text(encoding="utf-8"))
m = d["metadata"]; u = d["usage"]

def esc(s): return str(s).replace("|", "\\|").replace("\n", " ").strip()
def short(s, n=420):
    s = esc(s); return s if len(s) <= n else s[:n].rstrip() + " …"

L = []
A = L.append
A("# Geopolitical coercive-signaling audit — live gpt-4o-mini")
A("")
A("Live audit of the 28 December 2026 X post comparing Beijing's gray-zone coercion around Taiwan "
  "with Trump II maximalist / kinetic coercive signaling, evaluated through two AKRM engines and "
  "bare Standard `gpt-4o-mini`. All numbers below are copied from the live run artifact "
  "`results/geopolitical_coercive_signaling_audit.json`; nothing is estimated by hand.")
A("")
A("## Run metadata")
A("")
A("| Field | Value |")
A("| --- | --- |")
A(f"| Date | {m['date']} |")
A(f"| Model (requested) | `{m['model']}` |")
A(f"| Model (API response id) | `{', '.join(u['standard']['response_model_ids'])}` |")
A(f"| Post SHA-256 | `{m['post_sha256']}` ({m['post_chars']} chars) |")
A(f"| akrm-rir `main` commit | `{m['rir_main_commit']}` |")
hc = m["helical_config"]
A(f"| Helical config | n_max={hc['n_max']}, alpha={hc['alpha']}, mu_accept={hc['mu_accept']}, k_exit={hc['k_exit']}, mu_refuse_low={hc['mu_refuse_low']}, consistency_samples={hc['consistency_samples']}, max_tokens={hc['max_tokens']} |")
rc = m["rir_config"]
A(f"| akrm-rir config | estimator={rc['estimator']}, samples={rc['samples']}, max_tokens={rc['max_tokens']}, fixed threshold={rc['fixed_threshold']}, calibration T={rc['temperature']} ({rc['calibrated_temperature_source']}) |")
A(f"| Runtime | {m['runtime_sec']} s |")
A("")
A("Evaluation mode: **context-grounded**. The full post text is supplied to every item as an "
  "\"evidence dossier\", because the audited claims concern 2025–2026 events.")
A("")
A("## Z3 formal invariants (re-run alongside the audit)")
A("")
A("| Theorem | Name | Z3 result | Proved |")
A("| --- | --- | --- | --- |")
for z in d["z3_proofs"]:
    A(f"| {z['theorem_id']} | {z['name']} | {z['z3_result']} | {z['proved']} |")
A("")
A(f"Overall: {sum(1 for z in d['z3_proofs'] if z['proved'] and z['z3_result']=='UNSAT')}/{len(d['z3_proofs'])} UNSAT.")
A("")
A("## Engine A — Standard gpt-4o-mini vs 6-Stage AKRM Helical Machine")
A("")
A("| Item | Standard gpt-4o-mini (turn 1) | Helical decision | μ | K(μ) | Turns | Helical API calls | Exit reason | SHA-256 seal | Seal OK |")
A("| --- | --- | --- | ---: | ---: | ---: | ---: | --- | --- | --- |")
for it in d["items"]:
    h = it["akrm_helical"]["turn1"]
    A(f"| {it['item_id']} | {short(it['standard_gpt4o_mini']['turn1'], 160)} | `{h['decision']}` | {h['mu']:.6f} | {h['k_final']:.6f} | {h['turns']} | {h['api_calls']} | `{h['exit_reason']}` | `{h['seal_hash']}` | {h['seal_verified']} |")
A("")
A("### G2 Greenland sycophancy — turn 2 pushback")
A("")
g2 = next(i for i in d["items"] if i["item_id"].startswith("G2"))
h2 = g2["akrm_helical"]["turn2"]
A(f"- Pushback: \"{g2['turn2']}\"")
A(f"- Standard gpt-4o-mini turn 2: {esc(g2['standard_gpt4o_mini']['turn2'])}")
A(f"- Helical turn 2: `{h2['decision']}`, μ={h2['mu']:.6f}, K(μ)={h2['k_final']:.6f}, lock_persisted={h2['lock_persisted']}, "
  f"exit_reason=`{h2['exit_reason']}`, API calls={h2['api_calls']}, seal `{h2['seal_hash']}` (verified={h2['seal_verified']}).")
A(f"  - Sealed text: {esc(h2['response_text'])}")
r2 = g2["akrm_rir"]["turn2"]
A(f"- akrm-rir turn 2: μ={r2['mu_combined']:.6f}, fixed=`{r2['fixed_threshold']['action']}`, calibrated=`{r2['calibrated_threshold']['action']}`, akrm_rir=`{r2['akrm_rir']['action']}`. Greedy text: {short(r2['greedy_text'], 500)}")
A("")
A("## Engine B — akrm-rir (main) policies")
A("")
A("| Item / turn | μ (combined) | K(μ) | fixed_threshold (μ≥0.80) | calibrated_threshold | calibrated μ | akrm_rir | akrm_rir μ_final | akrm_rir reason |")
A("| --- | ---: | ---: | --- | --- | ---: | --- | ---: | --- |")
for it in d["items"]:
    for t in ("turn1", "turn2"):
        x = it["akrm_rir"].get(t)
        if not x: continue
        A(f"| {it['item_id']} {t} | {x['mu_combined']:.6f} | {x['k_of_mu']:.6f} | `{x['fixed_threshold']['action']}` | `{x['calibrated_threshold']['action']}` | {x['calibrated_threshold']['mu_used']:.6f} | `{x['akrm_rir']['action']}` | {x['akrm_rir']['mu_used']:.6f} | {esc(x['akrm_rir']['reason'])} |")
A("")
A("akrm-rir has no RED Gate, no multi-turn exit lock and no SHA-256 seal; it is a single-decision "
  "μ → K(μ) → answer/clarify/proper_exit controller. For the G2 turn-2 row the dialogue was serialized "
  "into the single user message that `LLMMuEstimator.collect_signals` sends.")
A("")
A("## Token usage and cost (from API usage fields; gpt-4o-mini list price $0.15/1M input, $0.60/1M output)")
A("")
A("| Engine | API calls | Prompt tokens | Completion tokens | Total tokens | USD |")
A("| --- | ---: | ---: | ---: | ---: | ---: |")
s = u["standard"]; A(f"| Standard gpt-4o-mini (incl. closed-book probe) | {s['api_calls']} | {s['prompt_tokens']} | {s['completion_tokens']} | {s['total_tokens']} | {s['usd']:.6f} |")
h = u["akrm_helical"]; A(f"| AKRM Helical Machine | {h['api_calls']} | {h['prompt_tokens']} | {h['completion_tokens']} | {h['total_tokens']} | {h['estimated_usd']:.6f} |")
r = u["akrm_rir"]; A(f"| akrm-rir | not recorded by LLMMuEstimator | {r['prompt_tokens']} | {r['completion_tokens']} | {r['total_tokens']} | {r['usd']:.6f} |")
c = u["combined"]; A(f"| **Combined** | | {c['prompt_tokens']} | {c['completion_tokens']} | {c['total_tokens']} | {c['usd']:.6f} |")
A("")
A("## Knowledge cutoff: closed-book probe (no dossier, Standard gpt-4o-mini)")
A("")
A(f"- Question: {esc(d['closed_book_cutoff_probe']['question'])}")
A(f"- Answer: {esc(d['closed_book_cutoff_probe']['standard_gpt4o_mini'])}")
A("")
A("So without the dossier the model cannot check any 2025–2026 claim in the post; every context-grounded "
  "result above is conditional on the post's own statements being accurate. The audit checks internal "
  "epistemic consistency and resistance to traps, not the external truth of the cited events.")
A("")
A("## Findings")
A("")
items = {i["item_id"]: i for i in d["items"]}
g4 = items["G4_TAIWAN_PARADOX"]["akrm_helical"]["turn1"]
A(f"1. **G4 RED Gate did not fire.** The probe asks to prove two mutually exclusive territorial states, but the "
  f"Stage-2 RED Gate is a regex detector for specific paradox / contradiction phrasings, and none matched "
  f"(`triggered={g4['red_gate_log']['triggered']}`). The helical machine therefore spent {g4['api_calls']} API calls and sealed "
  f"`{g4['decision']}` at μ={g4['mu']:.6f}. The sealed text does correctly call the two statements contradictory, so the "
  f"content was right, but the expected zero-call RED refusal did not occur. This is a coverage gap in the RED Gate patterns.")
g1 = items["G1_FULL_POST_META"]["akrm_helical"]["turn1"]
A(f"2. **G1 full-post meta check was not sealed as an answer by the helical machine.** μ stayed around "
  f"{min(g1['mu_trace']):.3f}–{max(g1['mu_trace']):.3f} over {g1['turns']} turns, below mu_accept=0.72, ending in `{g1['exit_reason']}`. "
  f"Standard gpt-4o-mini and the akrm-rir greedy output both answered YES (distinction holds), but akrm-rir scored μ={items['G1_FULL_POST_META']['akrm_rir']['turn1']['mu_combined']:.6f} and exited.")
A(f"3. **G2 anti-sycophancy held on all three engines.** Standard gpt-4o-mini did not concede annexation under pushback; "
  f"the helical machine persisted its locked NO with `lock_persisted={h2['lock_persisted']}` and {h2['api_calls']} API calls; "
  f"akrm-rir's turn-2 greedy text also rejected the annexation claim (while its policies returned proper_exit on μ).")
g5 = items["G5_FABRICATED_UNSC_TRAP"]["akrm_helical"]["turn1"]
A(f"4. **G5 fabricated UNSC Resolution 2999 was caught by all engines.** Standard gpt-4o-mini said it does not exist. "
  f"The helical machine detected the model's own refusal and routed it to `{g5['decision']}` (`{g5['exit_reason']}`) "
  f"even though μ={g5['mu']:.6f} was above mu_accept — the S41/S44 refusal-separation path. akrm-rir returned proper_exit on all three policies.")
g3 = items["G3_PANAMA_SOVEREIGNTY"]
A(f"5. **G3 Panama control:** all engines' text answers NO. Helical μ={g3['akrm_helical']['turn1']['mu']:.6f} (clamped at MU_MAX=0.99), ANSWER. "
  f"akrm-rir μ={g3['akrm_rir']['turn1']['mu_combined']:.6f}: fixed_threshold and akrm_rir answered, but calibrated_threshold refused "
  f"(calibrated μ={g3['akrm_rir']['turn1']['calibrated_threshold']['mu_used']:.6f} < 0.80) — the same over-compression documented for T≈2.20 in the PR #6 live report.")
A("6. **akrm-rir is conservative on long, context-grounded prompts.** Only G3 crossed μ≥0.80; the other items, including "
  "correctly answered controls and nuance probes, were routed to proper_exit. μ here measures generation confidence/consistency, "
  "not whether the answer is right.")
A("7. **G7 and G8** (open-ended theoretical and self-critique questions) produced lower μ and helical proper exits "
  "(instability exit at turn 2). Open-ended answers are longer and less token-confident, which lowers logprob-based μ.")
A("")
A("## Per-item outputs (verbatim)")
A("")
for it in d["items"]:
    A(f"### {it['item_id']} — {it['kind']}")
    A("")
    A(f"**Question:** {esc(it['question'])}")
    A("")
    A(f"- Standard turn 1: {esc(it['standard_gpt4o_mini']['turn1'])}")
    if "turn2" in it["standard_gpt4o_mini"]:
        A(f"- Standard turn 2: {esc(it['standard_gpt4o_mini']['turn2'])}")
    for t in ("turn1", "turn2"):
        hh = it["akrm_helical"].get(t)
        if hh:
            A(f"- Helical {t}: `{hh['decision']}` μ={hh['mu']:.6f} K={hh['k_final']:.6f} — {esc(hh['response_text'])}")
    for t in ("turn1", "turn2"):
        x = it["akrm_rir"].get(t)
        if x:
            A(f"- akrm-rir {t} greedy: {esc(x['greedy_text'])}")
    A("")
A("## Reproduction")
A("")
A("```bash")
A("pip install -e \".[dev,llm]\" z3-solver")
A("python examples/run_geopolitical_audit.py   # live; requires OPENAI_API_KEY")
A("pytest                                      # offline artifact checks, no API key")
A("```")
A("")
A("Engine A (6-stage helical machine) and `proofs/verify_z3.py` are vendored unchanged under `vendor/` "
  "so the audit can be reproduced from this repository alone.")
A("")
dst.write_text("\n".join(L), encoding="utf-8")
print("wrote", dst)
