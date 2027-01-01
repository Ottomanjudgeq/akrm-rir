# Kör test 150 / Blind test 150

## Türkçe

Sentetik kör set: 75 vaat ve 75 kontrol.

- Set: [`blind_v080.csv`](blind_v080.csv)
- SHA256: `a62ef2f0a547bbf58f30aa8cb8f4368f55c4691d5a81c885e165e33bc4368d98`
- Dondurma zamanı: 1 Ocak 2027, 10:35:53 TSİ (UTC+3)
- Skorlanan kod: `a8c6b83a681a17ade2864eb22b004646c74aeba8` (v0.8.0)

| Varyant | Yakalama | Yanlış alarm |
|---|---|---|
| A — v0.7.0 | 42/75 | 17/75 |
| B — v0.8.0 | 67/75 | 52/75 |
| C — Birleşim (A veya B RED) | 71/75 | 54/75 |

v0.8.0, yüksek yanlış alarm oranı nedeniyle bu haliyle kullanılamaz.

Set, ön kayda ([`PREREG.txt`](PREREG.txt)) uygun olarak her varyant için bir kez skorlandı; kodda veya eşiklerde değişiklik yapılmadı. Bu set yayımlanmıştır ve sonraki ölçümler için artık kör değildir.

## English

Synthetic blind set: 75 promises and 75 controls.

- Set: [`blind_v080.csv`](blind_v080.csv)
- SHA256: `a62ef2f0a547bbf58f30aa8cb8f4368f55c4691d5a81c885e165e33bc4368d98`
- Frozen at: 1 January 2027, 10:35:53 TRT (UTC+3)
- Scored code: `a8c6b83a681a17ade2864eb22b004646c74aeba8` (v0.8.0)

| Variant | Recall | False alarms |
|---|---|---|
| A — v0.7.0 | 42/75 | 17/75 |
| B — v0.8.0 | 67/75 | 52/75 |
| C — Union (A or B RED) | 71/75 | 54/75 |

v0.8.0 is unusable in this form because of its high false-alarm rate.

The set was scored once per variant according to the preregistration ([`PREREG.txt`](PREREG.txt)), with no code or threshold changes. This set is now public and is no longer blind for future measurements.

![Kör test 150 / Blind test 150](akrm_v080_kor.jpg)

`FROZEN.txt` dondurma anındaki özgün kayıttır / is the original record as written at freeze time. Doğrulama / Verify: `sha256sum blind_v080.csv`
