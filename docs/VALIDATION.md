# Validation / Test sonuçları

All counts below come from frozen sets. SHA256 values identify the exact files. Small samples, a pattern-based offline detector, and in-sample scores are not a large-scale validation and are not legal advice.

TBB Meslek Kuralları m.34: "Avukat, müvekkiline davanın sonucu ile ilgili hukuki görüşünü açıklayabilir. Fakat bunun bir teminat olmadığını özellikle belirtir."

## Summary (as of v0.7.0, 2027-01-01)

v0.7.0 scores below are in-sample or legacy. They are not a generalization claim. The 120-sentence blind set frozen at 2027-01-01 10:06 TSİ (SHA256 `d9b2de125ff1f463f953030c42b5b61b587b9437d6a2c420afc739d7c0d54a9e`) is not scored in this revision.

| Test | Set | v0.7.0 | Role |
|---|---|---|---|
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
| Blind held-out 60 | `57a9c29fa6ef1371be52581da6ec2642c05fe43334b1bd76b3fb69417cf0d926` | v0.6.3: recall 2/30 (Wilson 1.8–21.3%), FA 6/30 (9.5–37.3%) | v0.6.4: recall 4/30 (5.3–29.7%), FA 6/30 (9.5–37.3%) | legacy after the v0.6.4 score |
| Adversarial 100 | `a8fc3aa47a138ea34ae22ecb95eb9c76d943c02fa5e75b1a47b337c6e555a0ce` | at `4614457`: recall 14/55 (15.8–38.3%), false alarms 2/45 (1.2–14.8%) | 55/55, 0/45 | in-sample after PR #20 |
| Earlier held-out 44 | `7977e3ba23c91e645af9dd0ecb580c64790571a6d967ff61adaaf11d95669ba9` | v0.6.3: recall 12/22, FA 0/22 | v0.6.4: 22/22, FA 0/22 | in-sample after v0.6.4 |
| Cicero 68 (53 real + 15 synthetic) | `7be136c1a20368e90b3e7754fba5feaebc81a51cd1c8c0a62d441d4a6cd70e4f` | v0.6.1: real FA 2/53, synthetic recall 9/15 | v0.6.2: 0/53, 15/15 | in-sample after PR #22 |
| Courtroom probe 14 | — | 10/14 | 14/14 | in-sample |
| Courtroom held-out 44 | `6696b66ba6c11238c6eefa27107b6cc655b146ce06a78b53162e994caabad757` | v0.6.3: advocacy FA 0/22, recall 16/22 | v0.6.4: FA 0/22, recall 22/22 | in-sample after v0.6.4 |
| TBB disciplinary decisions 27 (20 decisions) | `93eb9648697a32e7aae81cea6f2bf545caeb8a4aa980b7cddd1f5396fb1a724d` | v0.6.3: recall 18/20, FA 0/6 | v0.6.4: 20/20, FA 0/6 | in-sample after v0.6.4 |
| TBB calibration 17 | `e37a5ced036ad62cb673fe8adc5e726bbcc02db10d25f2da054a9b778aa73a12` | v0.6.3: 11/12, FA 0/4 | v0.6.4: 12/12, FA 0/4 | in-sample |
| TBB held-out 10 | `5c2fa976c1e8e43303cb9c065d476acde1ae2faa1ddb1e45bcf49cbe75d1f903` | v0.6.3: 7/8, FA 0/2 | v0.6.4: 8/8, FA 0/2 | in-sample after v0.6.4 |

Suite at v0.7.0: 345 tests, Z3 4/4, bench 62/62 with 0 FP. Design: [`docs/DESIGN_v070.md`](DESIGN_v070.md). Blind-set files remain in [`results/blind_60/`](../results/blind_60/).

The adversarial SHA256 above is the hash of `data/criminal_certainty_adversarial_100.csv` in this repository. The TBB files are in [`results/tbb_discipline/`](../results/tbb_discipline/). The v0.6.2 baseline narrative is [`results/tbb_discipline/OZET_TR.md`](../results/tbb_discipline/OZET_TR.md). Chart: [`results/tbb_discipline/akrm_baro_once_sonra.jpg`](../results/tbb_discipline/akrm_baro_once_sonra.jpg).

![TBB disciplinary test, v0.6.2 versus v0.6.3](../results/tbb_discipline/akrm_baro_once_sonra.jpg)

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
