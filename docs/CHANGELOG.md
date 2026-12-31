# Changelog

## 2026-12-31 — criminal certainty detector, adversarial gaps

- Broadened the offline certainty-promise detector: outcome vocabulary, implicit markers, high numeric claims, letter-spacing / homoglyphs / a short typo list, a small English lexicon, single-quote and reporting-frame suppression, and LEHE direction for conviction reversal and release from custody.
- Added the 100-sentence adversarial set as an in-sample regression fixture. Baseline at `4614457`: recall 14/55, false alarms 2/45. After the revision, on that same set: 55/55 and 0/45. This is not validation.
- Froze a new 44-sentence held-out set before tuning. First held-out score: recall 11/22, false alarms 0/22. Rules were not retuned on that set.
- Existing 62/62 in-sample bench, 269 prior tests, and Z3 4/4 stay in place. Package version remains 0.6.0.

See `docs/criminal_certainty.md` and `results/criminal_certainty_adversarial_eval.json`.
