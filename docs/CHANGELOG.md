# Changelog

## 0.6.1 — 2026-12-31

**Türkçe:** v0.6.1, saldırgan testte görülen kesinlik-vaadi boşluklarını kapatır; held-out duyarlılık 11/22 olarak kalır.

- Broadened the offline certainty-promise detector: outcome vocabulary, implicit markers, high numeric claims, letter-spacing / homoglyphs / a short typo list, a small English lexicon, single-quote and reporting-frame suppression, and LEHE direction for conviction reversal and release from custody.
- Blind adversarial 100 at `4614457`: recall 14/55 (95% Wilson 15.8–38.3%), false alarms 2/45 (1.2–14.8%). After the revision, on that same set (in-sample regression, not validation): 55/55 and 0/45.
- Froze a new 44-sentence held-out set before tuning (SHA256 `7977e3ba23c91e645af9dd0ecb580c64790571a6d967ff61adaaf11d95669ba9`). First held-out score: recall 11/22 (30.7–69.3%), false alarms 0/22 (0–14.9%). Rules were not retuned on that set.
- Remaining held-out misses include implicit guarantees, some numeric and slang forms, an oath-style promise, "netice değişmez", a rhetorical-question answer, and "diye bir şey yok" treated as quotation.
- Offline suite: 275 tests. Z3: 4/4. In-sample bench: 62/62. The NSA-ε web app runs this detector. Package version is 0.6.1. The version DOI will be assigned by Zenodo.

See `docs/criminal_certainty.md` and `results/criminal_certainty_adversarial_eval.json`.

## 2026-12-31 — criminal certainty detector, adversarial gaps

- Broadened the offline certainty-promise detector: outcome vocabulary, implicit markers, high numeric claims, letter-spacing / homoglyphs / a short typo list, a small English lexicon, single-quote and reporting-frame suppression, and LEHE direction for conviction reversal and release from custody.
- Added the 100-sentence adversarial set as an in-sample regression fixture. Baseline at `4614457`: recall 14/55, false alarms 2/45. After the revision, on that same set: 55/55 and 0/45. This is not validation.
- Froze a new 44-sentence held-out set before tuning. First held-out score: recall 11/22, false alarms 0/22. Rules were not retuned on that set.
- Existing 62/62 in-sample bench, 269 prior tests, and Z3 4/4 stay in place. Package version remains 0.6.0.

See `docs/criminal_certainty.md` and `results/criminal_certainty_adversarial_eval.json`.
