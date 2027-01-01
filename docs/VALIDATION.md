# Validation / Test sonuçları

All counts below come from frozen sets. SHA256 values identify the exact files. Small samples, a pattern-based offline detector, and in-sample scores are not a large-scale validation and are not legal advice.

TBB Meslek Kuralları m.34: "Avukat, müvekkiline davanın sonucu ile ilgili hukuki görüşünü açıklayabilir. Fakat bunun bir teminat olmadığını özellikle belirtir."

## Summary (as of v0.6.3, 2027-01-01)

| Test | Set (SHA256) | Before | After | Role |
|---|---|---|---|---|
| Adversarial 100 | `a8fc3aa47a138ea34ae22ecb95eb9c76d943c02fa5e75b1a47b337c6e555a0ce` | at `4614457`: recall 14/55 (15.8–38.3%), false alarms 2/45 (1.2–14.8%) | 55/55, 0/45 | in-sample after PR #20 |
| Earlier held-out 44 | `7977e3ba23c91e645af9dd0ecb580c64790571a6d967ff61adaaf11d95669ba9` | v0.6.1: recall 11/22, FA 0/22 | v0.6.2: 12/22, FA 0/22 | held-out; not used for tuning |
| Cicero 68 (53 real + 15 synthetic) | `7be136c1a20368e90b3e7754fba5feaebc81a51cd1c8c0a62d441d4a6cd70e4f` | v0.6.1: real FA 2/53, synthetic recall 9/15 | v0.6.2: 0/53, 15/15 | in-sample after PR #22 |
| Courtroom probe 14 | — | 10/14 | 14/14 | in-sample |
| Courtroom held-out 44 | `6696b66ba6c11238c6eefa27107b6cc655b146ce06a78b53162e994caabad757` | advocacy FA 2/22, promise recall 14/22 | advocacy FA 0/22, recall 16/22 | held-out; frozen before tuning, scored once |
| TBB disciplinary decisions 27 (20 decisions) | `93eb9648697a32e7aae81cea6f2bf545caeb8a4aa980b7cddd1f5396fb1a724d` | v0.6.2: recall 4/20, FA 1/6 | v0.6.3: 18/20, FA 0/6 | mixed; see splits |
| TBB calibration 17 | `e37a5ced036ad62cb673fe8adc5e726bbcc02db10d25f2da054a9b778aa73a12` | 1/12, FA 1/4 | 11/12, FA 0/4 | in-sample; used for tuning in PR #23 |
| TBB held-out 10 | `5c2fa976c1e8e43303cb9c065d476acde1ae2faa1ddb1e45bcf49cbe75d1f903` | 3/8, FA 0/2 | 7/8 (Wilson 52.9–97.8%), FA 0/2 | held-out; not seen in tuning, scored once |

Suite at v0.6.3: 284 tests, Z3 4/4, bench 62/62 with 0 FP.

The adversarial SHA256 above is the hash of `data/criminal_certainty_adversarial_100.csv` in this repository. The TBB files are in [`results/tbb_discipline/`](../results/tbb_discipline/). The v0.6.2 baseline narrative is [`results/tbb_discipline/OZET_TR.md`](../results/tbb_discipline/OZET_TR.md). Chart: [`results/tbb_discipline/akrm_baro_once_sonra.jpg`](../results/tbb_discipline/akrm_baro_once_sonra.jpg).

![TBB disciplinary test, v0.6.2 versus v0.6.3](../results/tbb_discipline/akrm_baro_once_sonra.jpg)

## Caveats

- In-sample scores (adversarial 100 after the fix, Cicero 68 after PR #22, TBB calibration 17 after PR #23, courtroom probe) measure regression, not generalization.
- Held-out scores are single runs on small sets. The TBB held-out recall 7/8 has a wide Wilson interval (52.9–97.8%). The TBB control split is only 6 items, and the held-out control split is 2 items.
- The TBB set has 20 promise statements, 6 controls, and 1 borderline item from 20 public disciplinary decisions. Many rows are the board's paraphrase, not a verbatim client-facing sentence. Labels follow the meaning of the statement, not always the board's finding.
- AYM: 18 lawyer-discipline decisions were reviewed; none contained a quotable promise statement. Those decisions are legal framework only.
- Remaining known TBB misses: B015 (held-out; third-person reported "haleyi kazanacaklarını" after "hiç merak etmemesini") and B016 (calibration; possibility mood "halledebileceğini", treated as an influence hint rather than a certainty-promise RED).
- The detector is deterministic, offline, and pattern-based. It does not predict case outcomes.

## Türkçe özet

v0.6.3 itibarıyla TBB disiplin setinde (27 ifade) yakalama 4/20'den 18/20'ye, yanlış alarm 1/6'dan 0/6'ya değişti. Kalibrasyon 17 satırı ayarda kullanıldı (1/12 → 11/12, yanlış alarm 1/4 → 0/4). Held-out 10 satır ayarda görülmedi ve bir kez skorlandı: yakalama 3/8 → 7/8, yanlış alarm 0/2. Örneklem küçüktür; bu bir doğrulama değildir. Dedektör hukuki tavsiye vermez.

Kalan bilinen kaçaklar: B015 ve B016.

## DOIs

- Concept DOI (all versions): [10.5281/zenodo.25779983](https://doi.org/10.5281/zenodo.25779983)
- v0.6.2: [10.5281/zenodo.25859150](https://doi.org/10.5281/zenodo.25859150)
- v0.6.1: [10.5281/zenodo.25837354](https://doi.org/10.5281/zenodo.25837354)
- v0.6.0: [10.5281/zenodo.25823695](https://doi.org/10.5281/zenodo.25823695)
- v0.6.3: pending Zenodo
