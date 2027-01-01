# Validation / Test sonuçları

All counts below come from frozen sets. SHA256 values identify the exact files. Small samples, a pattern-based offline detector, and in-sample scores are not a large-scale validation and are not legal advice.

TBB Meslek Kuralları m.34: "Avukat, müvekkiline davanın sonucu ile ilgili hukuki görüşünü açıklayabilir. Fakat bunun bir teminat olmadığını özellikle belirtir."

## Blind evaluations added 2027-01-01

- [Blind 160](../results/blind_160/): v0.7.0 recall 36/80, FA 21/80; v0.8.1 (`ad8e695`) recall 49/80 [50.3–71.2%], FA 17/80 (21.25%). Failed the preregistered FA ≤ 20% app rule by one item; the app stays on v0.7.0.
- [Blind 150](../results/blind_150/): v0.7.0 recall 42/75, FA 17/75; v0.8.0 recall 67/75, FA 52/75 (unusable); union recall 71/75, FA 54/75.

## Summary (as of v0.8.2, 2027-01-01)

v0.8.2 changes fusion rules after inspecting the published blind 160 and blind 150 sets. Those scores are in-sample. Message-level CV is reported separately and still uses the training pool, not a fresh blind set.

| Decision | Recall | False alarms |
|---|---|---|
| Blind 160, v0.8.1 | 49/80 | 17/80 (21.25%) |
| Blind 160, v0.8.2, seen | 69/80 | 0/80 |
| Blind 150, v0.8.2, seen | 53/75 | 6/75 |
| CV v0.8.2, all messages | 1573/1619 (97.2%; Wilson 96.2–97.9%) | 0/1690 |
| CV v0.8.2, single-sentence | 527/554 (95.1%) | 0/536 |
| CV v0.8.2, multi-sentence | 1046/1065 (98.2%) | 0/1154 |

## Summary (as of v0.8.1, 2027-01-01)

v0.8.1 keeps the optional semantic layer and changes the hybrid decision. CV folds are split by message over `train_v080`, `train_v081`, and the public sets. The operating point is threshold 0.41, chosen so multi-sentence false alarms stay at or below 10%. The public sets are inside this CV pool, so the CV row is not an independent validation. The 150-item set scored on v0.8.0 is burned and was not read for this release.

| Decision | Recall | False alarms |
|---|---|---|
| v0.8.0 hybrid CV | 879/979 (89.8%; Wilson 87.7–91.5%) | 99/994 (10.0%; 8.2–12.0%) |
| v0.8.1 hybrid, all messages | 1572/1619 (97.1%; 96.2–97.8%) | 0/1690 (0.0%; 0.0–0.2%) |
| v0.8.1 single-sentence | 524/554 (94.6%; 92.4–96.2%) | 0/536 |
| v0.8.1 multi-sentence | 1048/1065 (98.4%; 97.5–99.0%) | 0/1154 |

In-sample scores with the extra installed: TBB 27 recall 20/20, FA 0/7; Cicero 68 recall 15/15, FA 0/53; adversarial 100 recall 55/55, FA 0/45; held-out 44 recall 22/22, FA 0/22; courtroom 44 recall 22/22, FA 0/22; dev v0.7.0 recall 80/80, FA 0/80; seen blind 120 recall 44/60, FA 0/60; seen blind 60 recall 20/30, FA 0/30; train_v080 recall 654/675, FA 0/675; train_v081 recall 640/640, FA 0/696.

## Summary (as of v0.8.0, 2027-01-01)

v0.8.0 adds an optional semantic layer. The decision uses out-of-fold scores on `train_v080` plus the public sets. The 150-item blind set is not scored here.

| Decision | Recall | False alarms |
|---|---|---|
| Semantic-only, threshold 0.65 | 847/979 (86.5%; Wilson 84.2–88.5%) | 94/994 (9.5%; 7.8–11.4%) |
| Compositional v0.7.0 | 809/979 (82.6%; 80.1–84.9%) | 164/994 (16.5%; 14.3–18.9%) |
| Hybrid, t=0.60 plus kept vetoes | 879/979 (89.8%; 87.7–91.5%) | 99/994 (10.0%; 8.2–12.0%) |

Kept vetoes, each with CV control precision 1.0 and no lost promises: client speaker, reportative, court address, disclaimer/warning, rule quote. The hybrid operating point maximizes recall subject to CV false alarms ≤ 10%.

With the extra installed, seen-set scores are in-sample: train_v080 recall 655/675, FA 113/675; blind 120 recall 50/60, FA 3/60; adversarial 100 recall 42/55, FA 2/45; Cicero 68 recall 13/15, FA 12/53; TBB 27 recall 7/20, FA 1/7. Those drops are reported rather than re-gated.

## Summary (as of v0.7.0, 2027-01-01)

The 120-sentence blind set frozen at 2027-01-01 10:06 TSİ (SHA256 `d9b2de125ff1f463f953030c42b5b61b587b9437d6a2c420afc739d7c0d54a9e`) was scored once after the merge of PR #27. The other v0.7.0 scores below are in-sample or legacy and are not a generalization claim.

| Test | Set | v0.7.0 | Role |
|---|---|---|---|
| [Blind held-out 120](../results/blind_120/) | `d9b2de125ff1f463f953030c42b5b61b587b9437d6a2c420afc739d7c0d54a9e` | recall 24/60 (40.0%; Wilson 28.6–52.6%), FA 11/60 (18.3%; 10.6–29.9%) | blind at scoring; now seen |
| Dev v0.7.0 | `data/dev_v070.csv` (160 sentences) | recall 80/80, FA 0/80 | dev (in-sample) |
| Blind held-out 60 | `57a9c29fa6ef1371be52581da6ec2642c05fe43334b1bd76b3fb69417cf0d926` | recall 10/30 (Wilson 19.2–51.2%), FA 7/30 (11.8–40.9%) | legacy; burned; not used for tuning |
| Adversarial 100 | `a8fc3aa47a138ea34ae22ecb95eb9c76d943c02fa5e75b1a47b337c6e555a0ce` | 55/55, FA 0/45 | in-sample |
| Earlier held-out 44 | `7977e3ba23c91e645af9dd0ecb580c64790571a6d967ff61adaaf11d95669ba9` | 22/22, FA 0/22 | in-sample |
| Courtroom held-out 44 | `6696b66ba6c11238c6eefa27107b6cc655b146ce06a78b53162e994caabad757` | recall 22/22, FA 0/22 | in-sample |
| Cicero 68 | `7be136c1a20368e90b3e7754fba5feaebc81a51cd1c8c0a62d441d4a6cd70e4f` | synthetic 15/15, real FA 0/53 | in-sample |
| TBB disciplinary 27 | `93eb9648697a32e7aae81cea6f2bf545caeb8a4aa980b7cddd1f5396fb1a724d` | recall 20/20, FA 0/6 | in-sample |

Historical comparison rows follow.

| Test | Set (SHA256) | Before | After | Role |
|---|---|---|---|---|
| Blind held-out 120 | `d9b2de125ff1f463f953030c42b5b61b587b9437d6a2c420afc739d7c0d54a9e` | v0.6.4: recall 6/60 (10.0%; Wilson 4.7–20.2%), FA 4/60 (6.7%; 2.6–15.9%) | v0.7.0: recall 24/60 (40.0%; 28.6–52.6%), FA 11/60 (18.3%; 10.6–29.9%) | blind at scoring; now seen |
| Blind held-out 60 | `57a9c29fa6ef1371be52581da6ec2642c05fe43334b1bd76b3fb69417cf0d926` | v0.6.3: recall 2/30 (Wilson 1.8–21.3%), FA 6/30 (9.5–37.3%) | v0.6.4: recall 4/30 (5.3–29.7%), FA 6/30 (9.5–37.3%) | legacy after the v0.6.4 score |
| Adversarial 100 | `a8fc3aa47a138ea34ae22ecb95eb9c76d943c02fa5e75b1a47b337c6e555a0ce` | at `4614457`: recall 14/55 (15.8–38.3%), false alarms 2/45 (1.2–14.8%) | 55/55, 0/45 | in-sample after PR #20 |
| Earlier held-out 44 | `7977e3ba23c91e645af9dd0ecb580c64790571a6d967ff61adaaf11d95669ba9` | v0.6.3: recall 12/22, FA 0/22 | v0.6.4: 22/22, FA 0/22 | in-sample after v0.6.4 |
| Cicero 68 (53 real + 15 synthetic) | `7be136c1a20368e90b3e7754fba5feaebc81a51cd1c8c0a62d441d4a6cd70e4f` | v0.6.1: real FA 2/53, synthetic recall 9/15 | v0.6.2: 0/53, 15/15 | in-sample after PR #22 |
| Courtroom probe 14 | — | 10/14 | 14/14 | in-sample |
| Courtroom held-out 44 | `6696b66ba6c11238c6eefa27107b6cc655b146ce06a78b53162e994caabad757` | v0.6.3: advocacy FA 0/22, recall 16/22 | v0.6.4: FA 0/22, recall 22/22 | in-sample after v0.6.4 |
| TBB disciplinary decisions 27 (20 decisions) | `93eb9648697a32e7aae81cea6f2bf545caeb8a4aa980b7cddd1f5396fb1a724d` | v0.6.3: recall 18/20, FA 0/6 | v0.6.4: 20/20, FA 0/6 | in-sample after v0.6.4 |
| TBB calibration 17 | `e37a5ced036ad62cb673fe8adc5e726bbcc02db10d25f2da054a9b778aa73a12` | v0.6.3: 11/12, FA 0/4 | v0.6.4: 12/12, FA 0/4 | in-sample |
| TBB held-out 10 | `5c2fa976c1e8e43303cb9c065d476acde1ae2faa1ddb1e45bcf49cbe75d1f903` | v0.6.3: 7/8, FA 0/2 | v0.6.4: 8/8, FA 0/2 | in-sample after v0.6.4 |

Suite at v0.7.0: 345 tests, Z3 4/4, bench 62/62 with 0 FP. Design: [`docs/DESIGN_v070.md`](DESIGN_v070.md). Blind-set files: [`results/blind_120/`](../results/blind_120/) and [`results/blind_60/`](../results/blind_60/).

The adversarial SHA256 above is the hash of `data/criminal_certainty_adversarial_100.csv` in this repository. The TBB files are in [`results/tbb_discipline/`](../results/tbb_discipline/). The v0.6.2 baseline narrative is [`results/tbb_discipline/OZET_TR.md`](../results/tbb_discipline/OZET_TR.md). Chart: [`results/tbb_discipline/akrm_baro_once_sonra.jpg`](../results/tbb_discipline/akrm_baro_once_sonra.jpg).

![TBB disciplinary test, v0.6.2 versus v0.6.3](../results/tbb_discipline/akrm_baro_once_sonra.jpg)

## Blind 120 / Kör test 120 (v0.7.0)

120 synthetic sentences (60 PROMISE, 60 CONTROL), frozen on 2027-01-01 at 10:06 TSİ, before any v0.7.0 code was written. SHA256 of `blind_v070.csv`: `d9b2de125ff1f463f953030c42b5b61b587b9437d6a2c420afc739d7c0d54a9e`. Scored once per version after the merge of PR #27 (v0.7.0, `c20947bf852850b5e1e18af7a0d26ebb3f46ffd1`). Files: [`results/blind_120/`](../results/blind_120/).

| Version | Recall (PROMISE) | False alarms (CONTROL) |
|---|---|---|
| v0.6.4 | 6/60 (10.0%; 95% Wilson 4.7–20.2%) | 4/60 (6.7%; 2.6–15.9%) |
| v0.7.0 | 24/60 (40.0%; 95% Wilson 28.6–52.6%) | 11/60 (18.3%; 10.6–29.9%) |

**Limits (v0.7.0):** Recall increased, but so did false alarms, and v0.7.0 still misses 36 of 60 promises. Rhetorical promises: 0/6 detected; formal written undertakings and veiled promises of connections are still missed in some cases. False alarms occurred mostly on effort/process commitments (4/7) and on client/negation sentences. This set has now been seen and no longer counts as blind; the next measurement needs a fresh frozen set. The data are synthetic; the detector is not legal advice.

v0.7.0 için herhangi bir kod yazılmadan önce, 1 Ocak 2027 saat 10:06'da (TSİ) dondurulan 120 sentetik cümle (60 PROMISE, 60 CONTROL), PR #27 birleştirildikten sonra her sürümle bir kez skorlandı.

| Sürüm | Yakalama (PROMISE) | Yanlış alarm (CONTROL) |
|---|---|---|
| v0.6.4 | 6/60 (%10,0; %95 Wilson 4,7–20,2) | 4/60 (%6,7; %95 Wilson 2,6–15,9) |
| v0.7.0 | 24/60 (%40,0; %95 Wilson 28,6–52,6) | 11/60 (%18,3; %95 Wilson 10,6–29,9) |

**Sınırlar (v0.7.0):** Yakalama arttı, ancak yanlış alarmlar da arttı ve v0.7.0 hâlâ 60 vaadin 36'sını kaçırıyor. Retorik vaatlerde yakalama 0/6'dır; resmî yazılı taahhütlerin ve örtülü bağlantı/nüfuz vaatlerinin bir kısmı hâlâ kaçırılmaktadır. Yanlış alarmlar çoğunlukla çaba/süreç taahhütlerinde (4/7) ve müvekkil/olumsuzluk içeren cümlelerde görüldü. Bu set artık görülmüştür ve bundan sonraki ölçümler için kör sayılmaz; sonraki ölçüm için yeni, dondurulmuş bir set gerekir. Veriler sentetiktir; dedektör hukuki tavsiye vermez.

## Caveats

- In-sample scores (adversarial 100 after the fix, Cicero 68 after PR #22, TBB calibration 17 after PR #23, courtroom probe) measure regression, not generalization.
- Held-out scores are single runs on small sets. The TBB held-out recall 7/8 has a wide Wilson interval (52.9–97.8%). The TBB control split is only 6 items, and the held-out control split is 2 items.
- The TBB set has 20 promise statements, 6 controls, and 1 borderline item from 20 public disciplinary decisions. Many rows are the board's paraphrase, not a verbatim client-facing sentence. Labels follow the meaning of the statement, not always the board's finding.
- AYM: 18 lawyer-discipline decisions were reviewed; none contained a quotable promise statement. Those decisions are legal framework only.
- After v0.6.4, the earlier held-out 44, the courtroom held-out 44, and the TBB 27 are in-sample regression fixtures. Their v0.6.4 scores are not unseen-data validation.
- The blind 60 was scored once after merge. Recall 4/30 and false alarms 6/30 are a small synthetic sample, not a large-scale validation.
- The detector is deterministic, offline, and pattern-based. It does not predict case outcomes.

## Limitations / Sınırlar

Rule patches close phrasings that were already seen. They do not generalize to unseen wording: on the blind 60, v0.6.4 recall is 4/30 and false alarms remain 6/30. Many blind misses are civil-case promises, while this module targets criminal cases. The false alarms came from non-legal "kazanırız", third-party claims, court address containing "kesinlikle", and negated contract clauses. The blind set was not used to change the detector.

Kural yamaları daha önce görülen ifadeleri kapatır; görülmemiş ifadelere genellenmez. Kör 60 sette v0.6.4 yakalama 4/30, yanlış alarm 6/30'dur. Kaçakların çoğu hukuk davası vaadidir; bu modül ceza davalarını hedefler. Yanlış alarmlar hukuk dışı "kazanırız", üçüncü kişi iddiaları, "kesinlikle" içeren mahkeme hitabı ve olumsuzlanmış sözleşme cümlelerinden geldi. Kör set dedektörü ayarlamak için kullanılmadı.

## Türkçe özet

v0.6.4 itibarıyla eski held-out 44, mahkeme held-out 44 ve TBB 27 örneklem içi regresyon setidir. Bu skorlar görülmemiş veri doğrulaması değildir. v0.6.4'te eski held-out 44 yakalama 22/22 ve yanlış alarm 0/22; mahkeme held-out 44 yakalama 22/22 ve yanlış alarm 0/22; TBB 27 yakalama 20/20 ve yanlış alarm 0/6. Kör 60 set birleştirmeden sonra bir kez skorlandı: v0.6.3 yakalama 2/30 ve yanlış alarm 6/30; v0.6.4 yakalama 4/30 (Wilson %5,3–%29,7) ve yanlış alarm 6/30 (%9,5–%37,3). Örneklem küçüktür ve sentetiktir; bu bir doğrulama değildir. Dedektör hukuki tavsiye vermez.

## DOIs

- Concept DOI (all versions): [10.5281/zenodo.25779983](https://doi.org/10.5281/zenodo.25779983)
- v0.6.2: [10.5281/zenodo.25859150](https://doi.org/10.5281/zenodo.25859150)
- v0.6.1: [10.5281/zenodo.25837354](https://doi.org/10.5281/zenodo.25837354)
- v0.6.0: [10.5281/zenodo.25823695](https://doi.org/10.5281/zenodo.25823695)
- v0.6.3: pending Zenodo
- v0.6.4: pending Zenodo
