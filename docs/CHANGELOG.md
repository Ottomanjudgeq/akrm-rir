# Changelog

## 0.8.2 — 2027-01-01

**Türkçe:** v0.8.2, anlam katmanının füzyon kurallarını düzeltir. Retorik soru ve ardından gelen kesinlik cevabı, açık garanti ve disiplin anlatısındaki avukat sözü vaat sayılır. Süreç taahhüdü, müvekkil başlığı, inkâr, uyarı ve hukuk dışı kesinlik yanlış alarm üretmez. `AKRM_SEMANTIC=0` hâlâ v0.7.0 kararıdır.

**English:** v0.8.2 revises the semantic fusion rules. A rhetorical question followed by a certainty answer, an explicit guarantee, and a lawyer's quoted words in a disciplinary narrative count as promises. Process commitments, client headers, denials, warnings, and non-legal certainty do not raise false alarms. `AKRM_SEMANTIC=0` remains the v0.7.0 decision.

- Package version is 0.8.2.
- Seen blind 160: recall 69/80, FA 0/80. This set was inspected while revising the rules, so the score is in-sample.
- Message-level CV: recall 1573/1619, FA 0/1690. Multi-sentence FA 0/1154.

## Unreleased — blind-test results

- [Blind 160](../results/blind_160/): v0.7.0 recall 36/80, FA 21/80; v0.8.1 (`ad8e695`) recall 49/80 [50.3–71.2%], FA 17/80 (21.25%). Failed the preregistered FA ≤ 20% app rule by one item; the app stays on v0.7.0.
- [Blind 150](../results/blind_150/): v0.7.0 recall 42/75, FA 17/75; v0.8.0 recall 67/75, FA 52/75 (unusable); union recall 71/75, FA 54/75.

## 0.8.1 — 2027-01-01

**Türkçe:** v0.8.1, anlamsal katmanın kısa dolgu cümleleri ve süreç taahhütleri üzerindeki yanlış alarmlarını keser. Avukatın disiplin anlatısındaki kendi sözü vaat sayılır. 150 maddelik eski kör set yakılmıştır ve bu sürümde skorlanmamıştır.

**English:** v0.8.1 stops the semantic layer from treating short fillers and process commitments as promises. A lawyer's own words in a disciplinary narrative remain a promise. The earlier 150-item blind set is burned and is not scored in this release.

- Package version is 0.8.1.
- Message-level CV: recall 1572/1619, false alarms 0/1690. Multi-sentence false alarms 0/1154.

## 0.8.0 — 2027-01-01

**Türkçe:** v0.8.0 isteğe bağlı çevrimdışı anlamsal katman ekler. 150 maddelik kör set bu sürümde skorlanmamıştır.

**English:** v0.8.0 adds an optional offline semantic layer. The 150-item blind set is not scored in this release.

- blind evaluation pending: 150 items frozen 2027-01-01 10:35:53 TSİ, sha256 a62ef2f0a547bbf58f30aa8cb8f4368f55c4691d5a81c885e165e33bc4368d98
- Package version is 0.8.0.

## 0.7.0 — 2027-01-01

**Türkçe:** v0.7.0, kesinlik vaadini bileşimsel özelliklerle arar. Geliştirme seti örneklem içidir. Kör 60 eski bir satır olarak raporlanır. 120 cümlelik kör set birleştirmeden sonra bir kez skorlanacaktır.

**English:** v0.7.0 detects certainty promises compositionally. The development set is in-sample. The blind 60 is a legacy row. The 120-sentence blind set is pending a single score after merge.

- blind evaluation pending: 120-sentence set frozen 2027-01-01 10:06 TSİ, sha256 d9b2de125ff1f463f953030c42b5b61b587b9437d6a2c420afc739d7c0d54a9e
- Package version is 0.7.0.

## 0.6.4 — 2027-01-01

**Türkçe:** v0.6.4, temin etmek, netice değişmez, cepte/halloldu, tahliye fiilleri, oranlar, yemin, retorik cevap ve önceki avukat aktarımını genel kurallarla ele alır. Eski held-out setleri örneklem içidir. Yeni kör set bu sürümde skorlanmamıştır.

**English:** v0.6.4 adds general rules for temin etmek, outcome invariance, completed-case idioms, release verbs, odds, oaths, rhetorical answers, and unadopted reports of a previous lawyer. Former held-out sets are in-sample. The new held-out set is not scored in this release.

- Miss-list regression: 18 previously missed promises are RED; the previous-lawyer false alarm is PASS.
- 42 fresh hard negatives stay PASS. Suite: 327 tests, Z3 4/4, bench 62/62 with 0 FP.
- Package version is 0.6.4.

## 0.6.3 — 2027-01-01

**Türkçe:** v0.6.3, TBB disiplin kararlarındaki işaretçisiz vaat, aktarım, ücret iadesi ve inkâr kapsamını genel kurallarla ele alır. TBB Meslek Kuralları m.34: "Avukat, müvekkiline davanın sonucu ile ilgili hukuki görüşünü açıklayabilir. Fakat bunun bir teminat olmadığını özellikle belirtir."

**English:** v0.6.3 adds general rules for unmarked first-person commitments, reported promise nouns, outcome-contingent fee refunds, and denied certainty speech. TBB Professional Rules art. 34: a lawyer may explain a legal opinion on the outcome, but must state that it is not a guarantee.

- Calibration split only: 17 TBB rows in `tests/data/baro_calibration.csv`. The separate 10-row held-out set was not used.
- Before: calibration PROMISE recall 1/12, CONTROL false alarm 1/4. After: PROMISE recall 11/12, CONTROL false alarm 0/4. B007 with inşallah stays PASS. B016 remains a context boundary (influence hint, not CERTAINTY_PROMISE).
- Existing suite stays green: courtroom advocacy, hedges, adversarial 100, Cicero 68, bench 62/62. Package version is 0.6.3.

## 0.6.2 — 2027-01-01

**Türkçe:** v0.6.2, mahkeme talebini müvekkile vaatten ayırır; Cicero 68 örneklem içidir, mahkeme held-out 44 ayardan önce dondurulmuştur.

- Courtroom requests and assertions are not treated as client certainty promises. Personal guarantees to the client remain flagged. Optional `addressee` defaults to `unknown` and still uses textual cues.
- Cicero 68 at `657c7c8`: real false alarms 2/53 (95% Wilson 1.0–12.8%), synthetic recall 9/15 (35.7–80.2%). After the revision, in-sample: 0/53 (0–6.8%) and 15/15 (79.6–100%). This is not validation.
- Courtroom probe: 10/14 then 14/14.
- Earlier held-out 44: first score recall 11/22, false alarms 0/22; after v0.6.2 recall 12/22 (34.7–73.1%), false alarms 0/22. Not used for tuning.
- New courtroom held-out 44, frozen before tuning (SHA256 `6696b66ba6c11238c6eefa27107b6cc655b146ce06a78b53162e994caabad757`): first score advocacy false alarms 0/22 (0–14.9%), promise recall 16/22 (51.8–86.8%).
- Adversarial 100 remains 55/55 and 0/45. Offline suite: 281 tests. Z3: 4/4. In-sample bench: 62/62. Package version is 0.6.2.

See `docs/criminal_certainty.md` and `results/criminal_certainty_cicero_eval.json`.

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
