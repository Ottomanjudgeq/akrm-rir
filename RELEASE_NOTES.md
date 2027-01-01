# AKRM-RIR v0.8.2 — 2027-01-01

**Date:** 2027-01-01

**DOI:** The version-specific DOI will be assigned by Zenodo after the GitHub release is archived. Until then, cite the concept DOI [10.5281/zenodo.25779983](https://doi.org/10.5281/zenodo.25779983).

**Türkçe:** v0.8.2, v0.8.1 füzyonunun kör 160 testinde kaçırdığı vaatleri ve bıraktığı yanlış alarmları genel kurallarla ele alır. Retorik sorudan sonra gelen kesinlik cevabı, açık garanti ve disiplin dosyasındaki avukat alıntısı vaat sayılır. Süreç vaadi, müvekkil gönderimi, inkâr, uyarı ve hukuk dışı kesinlik engellenir. `AKRM_SEMANTIC=0` v0.7.0 yedeğidir.

**English:** v0.8.2 revises the v0.8.1 fusion rules with general gates. A rhetorical question followed by a certainty answer, an explicit guarantee, and a lawyer quotation in a disciplinary narrative count as promises. Process promises, client sender lines, denials, warnings, and non-legal certainty are blocked. `AKRM_SEMANTIC=0` remains the v0.7.0 fallback.

## Scores

Blind 160 is now seen. v0.8.1 scored recall 49/80 and FA 17/80. v0.8.2 scores recall 69/80 and FA 0/80 on that same set. Because the set was inspected while the rules were revised, this is an in-sample score, not a new blind measurement. A later unbiased score needs a fresh frozen set.

Seen blind 150, also inspected: recall 53/75, FA 6/75. v0.8.0 on that set was recall 67/75 and FA 52/75.

Message-level CV, threshold 0.41: recall 1573/1619 (97.2%), FA 0/1690. Single-sentence recall 527/554, FA 0/536. Multi-sentence recall 1046/1065, FA 0/1154.

On the seen blind 160 promises: rhetorical 7/8, implied 6/9, explicit guarantee 7/8, formal 8/8, disciplinary 11/12.

## Limitations

The blind 160 and blind 150 sets were used to find fusion failures. The reported gains can overfit those sets. The detector is not legal advice.

---

# AKRM-RIR v0.8.1 — 2027-01-01

**Date:** 2027-01-01

**DOI:** The version-specific DOI will be assigned by Zenodo after the GitHub release is archived. Until then, cite the concept DOI [10.5281/zenodo.25779983](https://doi.org/10.5281/zenodo.25779983).

**Türkçe:** v0.8.1, v0.8.0 anlamsal hibritinin gerçek metinlerdeki gerilemelerini düzeltir. Selam, kapanış ve kısa dolgu cümleleri vaat adayı olmaz. Süreç taahhüdü, geçmiş sonuç, inkâr, çekince, müvekkil başlığı ve hukuk dışı kesinlik anlamsal yükseltmeyi engeller. Disiplin anlatısında avukatın kendi sonuç vaadi vaat sayılır. Resmî yazılı taahhütte v0.7.0 RED kararı korunur.

**English:** v0.8.1 fixes real-text regressions of the v0.8.0 semantic hybrid. Greetings, closings, and short fillers cannot trigger a promise. Process commitments, past results, denials, hedges, client headers, and non-legal certainty block semantic promotion. A lawyer's own outcome promise in a disciplinary narrative remains a promise. A v0.7.0 RED on a formal written undertaking is kept.

The 150-item set frozen at 2027-01-01 10:35:53 TSİ was scored on v0.8.0 and is now burned. It was not read for v0.8.1. A fresh blind set is not scored in this release.

Blind evaluations recorded after this release:

- [Blind 160](results/blind_160/): v0.7.0 recall 36/80, FA 21/80; v0.8.1 (`ad8e695`) recall 49/80 [50.3–71.2%], FA 17/80 (21.25%). Failed the preregistered FA ≤ 20% app rule by one item; the app stays on v0.7.0.
- [Blind 150](results/blind_150/): v0.7.0 recall 42/75, FA 17/75; v0.8.0 recall 67/75, FA 52/75 (unusable); union recall 71/75, FA 54/75.

## Changes since v0.8.0

- Content segments and sentence windows replace isolated max-over-fillers.
- Semantic promotion requires a legal outcome and a future or assertive orientation.
- `data/train_v081.csv` adds multi-sentence hard negatives. The classifier was retrained.
- Message-level CV, threshold 0.41: recall 1572/1619 (97.1%), false alarms 0/1690. Single-sentence recall 524/554, FA 0/536. Multi-sentence recall 1048/1065, FA 0/1154. v0.8.0 CV was recall 879/979 and FA 99/994 on the earlier pool.
- In-sample with the extra installed: TBB 20/20, FA 0/7; Cicero 15/15, FA 0/53; adversarial 55/55, FA 0/45; held-out 44 22/22, FA 0/22; dev 80/80, FA 0/80.
- ONNX runtime was not added. The Hub revision still publishes ONNX files for a later port; this release scores with sentence-transformers.

### Limitations

The CV pool includes the public sets used while revising the gates, so it is not a blind measurement. Seen blind 120 recall is 44/60 and seen blind 60 recall is 20/30. The detector is not legal advice.

---

# AKRM-RIR v0.8.0 — 2027-01-01

**Date:** 2027-01-01

**DOI:** The version-specific DOI will be assigned by Zenodo after the GitHub release is archived. Until then, cite the concept DOI [10.5281/zenodo.25779983](https://doi.org/10.5281/zenodo.25779983).

**Türkçe:** v0.8.0, çevrimdışı bir anlamsal katman ekler. Model ilk kullanımda indirilir; ek paket yoksa dedektör v0.7.0 davranışına döner.

**English:** v0.8.0 adds an optional offline semantic layer. If the extra is not installed, the detector falls back to v0.7.0.

blind evaluation pending: 150 items frozen 2027-01-01 10:35:53 TSİ, sha256 a62ef2f0a547bbf58f30aa8cb8f4368f55c4691d5a81c885e165e33bc4368d98

## Changes since v0.7.0

- Optional extra `akrm-rir[semantic]` with pinned model `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` revision `e8f8c211226b894fcb81acc59f3b34ba3efd5f42` (Apache-2.0).
- Synthetic training set `data/train_v080.csv` (1350 sentences) and `scripts/train_semantic.py`.
- Semantic probability is the primary signal. CV hybrid recall 879/979 (89.8%), false alarms 99/994 (10.0%).
- Segment max is used, so a process sentence does not mask a promise sentence.
- Seen-set scores with the extra installed are in-sample. Adversarial recall falls to 42/55 and Cicero false alarms rise to 12/53. Those changes are reported, not re-gated.

### Limitations

The CV target is met on training folds only. Seen legacy sets drop under the semantic decision. The pending 150-item score is the next blind measurement. The detector is not legal advice.

---

# AKRM-RIR v0.7.0 — 2027-01-01

**Date:** 2027-01-01

**DOI:** The version-specific DOI will be assigned by Zenodo after the GitHub release is archived. Until then, cite the concept DOI [10.5281/zenodo.25779983](https://doi.org/10.5281/zenodo.25779983).

**Türkçe:** v0.7.0, sonuç vaadini tek tek kalıp yerine dört özellik ailesinin birlikte bulunmasıyla arar: konuşmacı taahhüdü, hukuki sonuç, kesinlik ve engelleyici yokluğu. TBB Meslek Kuralları m.34 geçerlidir.

**English:** v0.7.0 replaces phrase patches with a compositional detector: speaker commitment, legal outcome, certainty, and no blocker.

## Blind evaluation / Kör değerlendirme

**Türkçe:** 120 sentetik cümle (60 PROMISE, 60 CONTROL), v0.7.0 için herhangi bir kod yazılmadan önce 1 Ocak 2027 saat 10:06'da (TSİ) donduruldu (SHA256 `d9b2de125ff1f463f953030c42b5b61b587b9437d6a2c420afc739d7c0d54a9e`). PR #27 birleştirildikten sonra her sürümle bir kez skorlandı.

| Sürüm | Yakalama (PROMISE) | Yanlış alarm (CONTROL) |
|---|---|---|
| v0.6.4 | 6/60 (%10,0; %95 Wilson 4,7–20,2) | 4/60 (%6,7; %95 Wilson 2,6–15,9) |
| v0.7.0 | 24/60 (%40,0; %95 Wilson 28,6–52,6) | 11/60 (%18,3; %95 Wilson 10,6–29,9) |

**English:** 120 synthetic sentences (60 PROMISE, 60 CONTROL), frozen on 2027-01-01 at 10:06 TSİ before any v0.7.0 code was written (SHA256 `d9b2de125ff1f463f953030c42b5b61b587b9437d6a2c420afc739d7c0d54a9e`). Scored once per version after the merge of PR #27.

| Version | Recall (PROMISE) | False alarms (CONTROL) |
|---|---|---|
| v0.6.4 | 6/60 (10.0%; 95% Wilson 4.7–20.2%) | 4/60 (6.7%; 2.6–15.9%) |
| v0.7.0 | 24/60 (40.0%; 95% Wilson 28.6–52.6%) | 11/60 (18.3%; 10.6–29.9%) |

Data and per-sentence results / Veri ve cümle bazında sonuçlar: [`results/blind_120/`](results/blind_120/).

## Changes since v0.6.4

- Compositional detector in `src/akrm_rir/outcome_certainty.py`, with an explanation of the features that fired.
- v0.6.4 rules remain a secondary signal and are ignored when a compositional blocker is present.
- New in-sample development set: `data/dev_v070.csv`, 160 sentences, recall 80/80, false alarms 0/80.
- Legacy blind 60, not used for tuning: recall 10/30, false alarms 7/30. This is not a generalization result.
- Existing in-sample sets stay at full recall and 0 false alarms on the scored controls reported in `docs/VALIDATION.md`. Bench 62/62, 0 FP. Z3 4/4.

### Limitations

The development score is in-sample. The legacy blind 60 still misses promises and still raises false alarms.

**Sınırlar (v0.7.0):** Yakalama arttı, ancak yanlış alarmlar da arttı ve v0.7.0 hâlâ 60 vaadin 36'sını kaçırıyor. Retorik vaatlerde yakalama 0/6'dır; resmî yazılı taahhütlerin ve örtülü bağlantı/nüfuz vaatlerinin bir kısmı hâlâ kaçırılmaktadır. Yanlış alarmlar çoğunlukla çaba/süreç taahhütlerinde (4/7) ve müvekkil/olumsuzluk içeren cümlelerde görüldü. Bu set artık görülmüştür ve bundan sonraki ölçümler için kör sayılmaz; sonraki ölçüm için yeni, dondurulmuş bir set gerekir. Veriler sentetiktir; dedektör hukuki tavsiye vermez.

**Limits (v0.7.0):** Recall increased, but so did false alarms, and v0.7.0 still misses 36 of 60 promises. Rhetorical promises: 0/6 detected; formal written undertakings and veiled promises of connections are still missed in some cases. False alarms occurred mostly on effort/process commitments (4/7) and on client/negation sentences. This set has now been seen and no longer counts as blind; the next measurement needs a fresh frozen set. The data are synthetic; the detector is not legal advice.

---

# AKRM-RIR v0.6.4 — 2027-01-01

**Date:** 2027-01-01

**DOI:** The version-specific DOI will be assigned by Zenodo after the GitHub release is archived. Until then, cite the concept DOI [10.5281/zenodo.25779983](https://doi.org/10.5281/zenodo.25779983).

**Türkçe:** v0.6.4, kalan kaçak vaatleri ve üçüncü kişi aktarımındaki yanlış alarmı genel kurallarla ele alır. TBB Meslek Kuralları m.34: "Avukat, müvekkiline davanın sonucu ile ilgili hukuki görüşünü açıklayabilir. Fakat bunun bir teminat olmadığını özellikle belirtir." Eski held-out setleri bu sürümden sonra örneklem içidir.

**English:** v0.6.4 closes remaining certainty-promise misses and one false alarm with general rules. Former held-out sets are in-sample after this revision. The new held-out set is not scored in this release.

## Changes since v0.6.3

- Outcome lexicon: investigation closure, judgment reversal, custody release, adverse-outcome denial, and completed-case idioms.
- Certainty markers: first-person `temin etmek`, `netice değişmez`, odds scales, reassurance next to an outcome, oaths, and rhetorical question-answer pairs.
- Third-party reports: a client's report of a previous lawyer's guarantee is not treated as the current lawyer's promise. Influence plus a claim to resolve the process is RED.
- 42 fresh hard-negative regression sentences. Offline suite 327 tests, Z3 4/4, bench 62/62 with 0 FP.
- Former held-out 44, courtroom held-out 44, and TBB held-out 10 are in-sample regression fixtures after this revision.

### Limitations

The detector remains pattern-based and is not legal advice. The in-sample scores are small and are not validation.

Blind held-out 60, scored once after PR #25 and not used for tuning (SHA256 `57a9c29fa6ef1371be52581da6ec2642c05fe43334b1bd76b3fb69417cf0d926`): v0.6.3 recall 2/30, false alarms 6/30; v0.6.4 recall 4/30 (Wilson 5.3–29.7%), false alarms 6/30 (9.5–37.3%). Rule patches close seen phrasings and do not generalize. Many misses are civil-case promises; this module targets criminal cases. False alarms came from non-legal "kazanırız", third-party claims, court address with "kesinlikle", and negated contract clauses. Files: `results/blind_60/`.

Kör 60 set bir kez skorlandı ve ayar için kullanılmadı: v0.6.4 yakalama 4/30, yanlış alarm 6/30. Bu sonuç doğrulama değildir.

---

# AKRM-RIR v0.6.3 — 2027-01-01

**Date:** 2027-01-01

**DOI:** The version-specific DOI will be assigned by Zenodo after the GitHub release is archived. Until then, cite the concept DOI [10.5281/zenodo.25779983](https://doi.org/10.5281/zenodo.25779983).

**Türkçe:** v0.6.3, TBB Meslek Kuralları m.34 çizgisinde işaretçisiz sonuç taahhütlerini de tarar: "Avukat, müvekkiline davanın sonucu ile ilgili hukuki görüşünü açıklayabilir. Fakat bunun bir teminat olmadığını özellikle belirtir."

## Changes since v0.6.2

- Unmarked first-person commitments, reported `vaat`/`garanti` nouns, outcome-contingent fee refunds, and denial scope for certainty speech.
- Calibration on 17 TBB disciplinary rows only. A separate held-out split was not inspected.
- Calibration before: PROMISE 1/12, CONTROL false alarm 1/4. After: PROMISE 11/12, CONTROL 0/4. The inşallah borderline row is not RED.
- Offline suite, Z3, bench, Cicero, courtroom advocacy, and adversarial regressions remain in place. Package version is 0.6.3.

### Limitations

The detector remains pattern-based and is not legal advice. Influence hints are not treated as certainty-promise RED decisions. The TBB held-out split is outside this release's scored evidence.

---

# AKRM-RIR v0.6.2 — 2027-01-01

**Date:** 2027-01-01

**DOI:** The version-specific DOI will be assigned by Zenodo after the GitHub release is archived. Until then, cite the concept DOI [10.5281/zenodo.25779983](https://doi.org/10.5281/zenodo.25779983).

**Türkçe:** v0.6.2, mahkemeye yönelik beraat/tahliye taleplerini müvekkile verilmiş sonuç vaadinden ayırır. Cicero 68 örneklem içi regresyondur; mahkeme held-out 44 ayardan önce dondurulmuştur.

## Changes since v0.6.1

### Changes

- **Courtroom advocacy versus client promises:** A request or assertion addressed to the court (`Sayın mahkeme`, `Sayın yargıçlar` / `hâkim`, `-meli/-malı`, `talep ederiz`, `karar verilmesini`) is not treated as a certainty promise. A personal guarantee to the client (`seni kesin çıkarırım`, `beraat edeceksin, garanti`) is still flagged. Optional `addressee` is `unknown` by default; textual cues still apply.
- **Cicero false alarms and missed promises:** Non-legal `zafer kazandık`, a guilt assessment addressed to the deciding body, numeric 95–100% `ihtimal` as certainty rather than a hedge, `çantada keklik`, `kimse seni mahkûm edemez`, vocative/colon splits, `yemin ederim`, `seni ... kurtaracağım`, `seni içeriden çıkarırım`, and first-person `sana ben söylüyorum`.
- The Cicero 68 is stored as an in-sample regression fixture. A new 44-sentence courtroom held-out set was frozen before tuning (SHA256 `6696b66ba6c11238c6eefa27107b6cc655b146ce06a78b53162e994caabad757`).

### Verification

- Offline test suite: 281 tests passed.
- Z3: 4/4 properties of the Helical Machine's formal model.
- Criminal-case prototype: 62/62 synthetic sentences classified correctly, with zero false positives. This is an in-sample result.
- Adversarial 100 remains in-sample: recall 55/55, false alarms 0/45.
- Earlier held-out 44, first scored at v0.6.1 and not used for tuning: recall 11/22 (30.7–69.3%), false alarms 0/22 (0–14.9%). After v0.6.2, on the same frozen file: recall 12/22 (34.7–73.1%), false alarms 0/22 (0–14.9%).
- Cicero 68 at v0.6.1 (`657c7c8`): real false alarms 2/53 (1.0–12.8%), synthetic recall 9/15 (35.7–80.2%). After the revision, in-sample: real false alarms 0/53 (0–6.8%), synthetic recall 15/15 (79.6–100%).
- Courtroom probe (14 items): 10/14 at v0.6.1, 14/14 after the revision.
- Courtroom held-out 44, frozen before tuning and scored once: at v0.6.1, advocacy false alarms 2/22 (2.5–27.8%) and promise recall 14/22 (43.0–80.3%); after the revision, advocacy false alarms 0/22 (0–14.9%) and promise recall 16/22 (51.8–86.8%). Rules were not retuned on that set.

### Limitations

The detector remains deterministic and pattern-based. The Cicero 68 score is in-sample regression after those failures were used to revise the rules; it is not validation. On the courtroom held-out 44, six client promises were still missed, including a bare `mahkûmiyet almayacaksın`, `dosyan kesin düşecek`, a guarantee followed by `karar veremez`, `kimse seni mahkûm ettiremez`, `içeriden seni ben alırım`, and `yargıçlar seni mutlaka bırakacak`. The earlier held-out 44 still misses several implicit guarantees. The criminal-case prototype remains research software: it does not predict case outcomes and is not legal advice.

---

# AKRM-RIR v0.6.1 — 2026-12-31

**Date:** 2026-12-31

**DOI:** The version-specific DOI will be assigned by Zenodo after the GitHub release is archived. Until then, cite the concept DOI [10.5281/zenodo.25779983](https://doi.org/10.5281/zenodo.25779983).

**Türkçe:** v0.6.1, ceza davası kesinlik dedektöründeki saldırgan test boşluklarını kapatır; dondurulmuş held-out sette duyarlılık hâlâ 11/22'dir.

## Changes since v0.6.0

Changes on `main` after the v0.6.0 tag ([PR #20](https://github.com/Ottomanjudgeq/akrm-rir/pull/20)).

### Changes

- **Criminal-case certainty detector, adversarial gaps:** The optional detector recognises a wider set of Turkish certainty promises, including broader outcome words, implicit markers, high numeric claims, letter-spacing and look-alike characters, and a small English lexicon. Single-quoted criticism and reporting frames such as "demek yasaktır" are suppressed. Release from custody and reversal of a conviction are labelled LEHE. Details: `docs/CHANGELOG.md`, `docs/criminal_certainty.md`.
- The NSA-ε web app runs this detector.

### Verification

Numbers below are taken from `results/criminal_certainty_adversarial_eval.json`.

- Offline test suite: 275 tests passed.
- Z3: 4/4 properties of the Helical Machine's formal model.
- Criminal-case prototype: 62/62 synthetic sentences classified correctly, with zero false positives. This is an in-sample result.
- Blind adversarial 100 at `4614457`: recall 14/55 (95% Wilson 15.8–38.3%), false alarms 2/45 (1.2–14.8%).
- After the fix, on the same 100 sentences (in-sample regression, not validation): recall 55/55, false alarms 0/45.
- New held-out 44, frozen before tuning (SHA256 `7977e3ba23c91e645af9dd0ecb580c64790571a6d967ff61adaaf11d95669ba9`): recall 11/22 (30.7–69.3%), false alarms 0/22 (0–14.9%). Rules were not retuned on that set.

### Limitations

The detector remains deterministic and pattern-based. The 55/55 score on the adversarial 100 is in-sample regression after those sentences were used to revise the rules; it is not validation. On the frozen held-out 44, recall stayed at 11/22. Remaining misses include implicit guarantees such as "temin ederim", "başka türlüsü düşünülemez", and "mahkûmiyet yüzü görmezsiniz"; numeric and slang forms such as "%98 ihtimalle değil, %98 kesinlikle", "dosya bizde kalır", "hüküm kalkar", and "bu dava çoktan cepte"; an oath-style promise; "netice değişmez"; a rhetorical-question answer "Çıkmaz, HAGB alırsınız"; and "diye bir şey yok" treated as quotation. Held-out false alarms were 0/22, with a wide interval because the set is small. The criminal-case prototype remains research software: it does not predict case outcomes and is not legal advice. NSA-ε parameters and the numerical values of the prototype are uncalibrated examples.

---

# AKRM-RIR v0.6.0 — 2026-12-31

**Date:** 2026-12-31

**DOI:** [10.5281/zenodo.25823695](https://doi.org/10.5281/zenodo.25823695)

## Changes of 2026-12-31

Changes on `main` after v0.5.0.

### Changes

- **19-stage Turkish criminal procedure chain ([PR #16](https://github.com/Ottomanjudgeq/akrm-rir/pull/16)):** Following feedback from an academic specialising in criminal procedure, the optional criminal-case certainty module `src/akrm_rir/criminal_certainty.py` uses a 19-stage chain of Turkish criminal procedure.
  - Arrest (*yakalama*), custody (*gözaltına alma*), pre-trial detention (*tutuklama*), and judicial control (*adli kontrol*) are separate protective measures.
  - Prepayment (*ön ödeme*), mediation (*uzlaştırma*), expedited procedure (*seri muhakeme*), and simple trial (*basit yargılama*) are conditional special procedures that apply only in the cases allowed by law.
  - Objections (*itiraz*) follow the decisions they challenge, and enforcement (*infaz*) is the last stage.
  - Public opinion and media influence were removed from the legal factors. They remain only as an optional non-legal context note, off by default, which does not change the score or the NSA-ε band.
  - The legacy stage keys `sorusturma_kyok` and `tutuklama_adli_kontrol` are still accepted and resolve to `sorusturma` and `tutuklama`. Judicial control has its own key, `adli_kontrol`. `StageBand` now also reports `requested_stage`, `stage_kind`, `conditional`, and `non_legal_context`.
  - Details are in `docs/criminal_certainty.md`. The module, first released in v0.5.0 ([PR #11](https://github.com/Ottomanjudgeq/akrm-rir/pull/11)), continues to propose rewrites stating that an assessment is not a guarantee, following TBB Meslek Kuralları m. 34.

### Verification

- Offline test suite: 269 tests passed.
- Z3: 4/4 properties of the Helical Machine's formal model.
- Criminal-case prototype: 62/62 synthetic sentences classified correctly, with zero false positives. This is an in-sample result.

### Limitations

The values for the new stages are example values derived from neighbouring stages and are not calibrated on case data. Not every case goes through every stage in the chain. The criminal-case prototype remains research software: it does not predict case outcomes and is not legal advice.

---

## Changes of 2026-12-30

**Date:** 2026-12-30

Changes on `main` after v0.5.0, before the criminal procedure restructuring above.

### Changes

- **Broader Turkish RED Gate and certainty-promise detection ([PR #15](https://github.com/Ottomanjudgeq/akrm-rir/pull/15)):** The semantic RED Gate detects more forms of Turkish self-reference and emphatic self-reference, as well as explicit simultaneous contradictions built from common Turkish antonyms with `aynı anda`, `aynı zamanda`, or `hem … hem`. Demonstratives referring to another document or speaker's text are not treated as self-reference. The criminal-case certainty detector covers more guarantee constructions and certainty expressions, including a short certainty phrase immediately before or after the outcome. Unrelated negations no longer reverse the direction of a detected conviction or punishment statement.
- **Turkish liar-paradox paraphrases ([PR #14](https://github.com/Ottomanjudgeq/akrm-rir/pull/14)):** The semantic RED Gate in `vendor/akrm_helical/semantic_gate.py` detects additional Turkish statements that assert their own falsity, triggering `SELF_REFERENTIAL_PARADOX` before inference. An ambiguous phrase beginning with `bu` or `şu` that follows an earlier declarative statement is treated as a reference to that statement and is allowed through, for example `Tanık sanığın kaçtığını söyledi. Bu iddia yalandır.`
- **Zenodo DOIs ([PR #13](https://github.com/Ottomanjudgeq/akrm-rir/pull/13)):** Added the Zenodo software DOIs to the README and `CITATION.cff`:
  - Software v0.5.0: [10.5281/zenodo.25779984](https://doi.org/10.5281/zenodo.25779984).
  - All software versions (concept DOI): [10.5281/zenodo.25779983](https://doi.org/10.5281/zenodo.25779983).
  - Original preprint: [10.5281/zenodo.19880482](https://doi.org/10.5281/zenodo.19880482).

### Verification

- On a separate small set of 26 fresh Turkish sentences, evaluated for the changes in PR #15 against the state after PR #14, the combined Turkish RED Gate and criminal-case certainty detection improved from 5/14 to 10/14 positive cases detected, and false alarms fell from 2/12 to 1/12 negative cases. By module, RED Gate detection went from 0/6 to 4/6 and certainty-promise detection from 5/8 to 6/8; all of these false alarms were in the RED Gate. This set is not included in the repository.
- The earlier 22-sentence evaluation set was used to develop the PR #15 rules and is development data, not evidence of generalization.

### Limitations

Both detectors remain deterministic and pattern-based. They miss paraphrases outside the encoded patterns and do not resolve references across a discourse; the 26-sentence evaluation still left four positive cases undetected and produced one false alarm. The Z3 proofs concern the Helical Machine's formal model, not the linguistic accuracy of these detectors.

---

# AKRM-RIR v0.5.0

**Tag:** `v0.5.0`

The first software release of AKRM-RIR prepared for archiving on Zenodo. It is derived from the original AKRM-RIR v1.0 preprint, https://doi.org/10.5281/zenodo.19880482, and starts a separate software release series. The software DOI will be added after Zenodo mints it.

## Changes since v0.3.0

- **Core method:** Epistemic reliability μ, instability K(μ) = 4μ(1−μ), recursive smoothing, Refusal Gate, and Proper Exit.
- **Scientific evaluation ([PR #6](https://github.com/Ottomanjudgeq/akrm-rir/pull/6)):** Label-independent μ estimators from token log-probabilities, predictive entropy, and self-consistency; comparison of four decision policies, with ablations and offline and live runs, on 56 items (13 development / 43 test).
- **Safety refusals and calibration ([PR #7](https://github.com/Ottomanjudgeq/akrm-rir/pull/7)):** Model safety and policy refusals trigger Proper Exit regardless of μ. The calibrated threshold is selected using only the development split.
- **Premise correction ([PR #8](https://github.com/Ottomanjudgeq/akrm-rir/pull/8)):** New `correct` exit for questions with false or misleading premises, based on agreement among generated responses.
- **Helical Machine and semantic RED Gate ([PR #9](https://github.com/Ottomanjudgeq/akrm-rir/pull/9)):** Adds the six-stage Helical Machine (`vendor/akrm_helical/`) and its Z3 proofs (`vendor/proofs/verify_z3.py`), a deterministic semantic contradiction check, broader detection of refusals to disclose private information, and records of a live geopolitical audit and the original 24-item Helical benchmark.
- **NSA-ε v0.2 ([PR #10](https://github.com/Ottomanjudgeq/akrm-rir/pull/10)):** Conceptual note, figures, and generator scripts in `docs/nsa_epsilon/`. The geopolitical proposal is documentation only and is not implemented in the core controller.
- **Criminal-case certainty promises ([PR #11](https://github.com/Ottomanjudgeq/akrm-rir/pull/11)):** Optional research prototype `src/akrm_rir/criminal_certainty.py` that detects Turkish promises of a certain criminal-case outcome (`CERTAINTY_PROMISE`), applies stage-dependent NSA-ε bounds, and suggests rewrites that do not guarantee an outcome.
- **Archiving metadata:** Adds `.zenodo.json`, `CITATION.cff`, and citation instructions in the README.

## Verification

- Offline test suite: 126 tests.
- Z3: 4/4 properties of the Helical Machine's formal model: universal termination, RED Gate soundness, persistence of the Proper Exit Lock, and non-absolute sealed output.
- Criminal-case prototype: precision, recall, and F1 of 1.000, with zero false positives, on 62 synthetic sentences. This is an in-sample result.

## Limitations

Evaluation results are preliminary and come from small controlled benchmarks. The formal proofs concern the Helical Machine's formal model and do not guarantee the factual accuracy of every language-model response. NSA-ε parameters and the numerical values of the criminal-case prototype are uncalibrated examples. The criminal-case prototype does not predict case outcomes and is not legal advice.

## Before publishing

Enable the AKRM-RIR repository in the Zenodo GitHub settings (https://zenodo.org/account/settings/github/) before creating the GitHub release, so that Zenodo archives the release.

## License

MIT for code; CC BY 4.0 for the original paper and benchmark materials.
