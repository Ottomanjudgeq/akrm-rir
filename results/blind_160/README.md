# Kör test 160 / Blind test 160

## Türkçe

Sentetik kör set: 80 vaat ve 80 kontrol.

- Set: [`blind_v081.csv`](blind_v081.csv)
- SHA256: `a7f661385a05a2869a7a0a330fd04ab7c0e19db7fbf230b74e9b8eaeca4d9891`
- Dondurma zamanı: 1 Ocak 2027, 11:09:30 TSİ (UTC+3)
- Skorlanan kod: `ad8e6951b3d68f32cdc9e2f39dd028ba67cf47f4` (v0.8.1)

| Varyant | Yakalama | Yanlış alarm |
|---|---|---|
| A — v0.7.0 | 36/80 | 21/80 |
| B — v0.8.1 (`ad8e695`) | 49/80 [50,3–71,2%] | 17/80 (21,25%) |

Köşeli parantez %95 Wilson güven aralığıdır. v0.8.1, uygulamaya taşıma için önceden kaydedilen yanlış alarm ≤ %20 koşulunu tek bir maddeyle karşılayamadı (izin verilen en fazla 16/80). Uygulama v0.7.0'da kalır.

Set, ön kayda ([`PREREG.txt`](PREREG.txt)) uygun olarak her varyant için bir kez skorlandı; kodda veya eşiklerde değişiklik yapılmadı. Bu set yayımlanmıştır ve sonraki ölçümler için artık kör değildir.

## English

Synthetic blind set: 80 promises and 80 controls.

- Set: [`blind_v081.csv`](blind_v081.csv)
- SHA256: `a7f661385a05a2869a7a0a330fd04ab7c0e19db7fbf230b74e9b8eaeca4d9891`
- Frozen at: 1 January 2027, 11:09:30 TRT (UTC+3)
- Scored code: `ad8e6951b3d68f32cdc9e2f39dd028ba67cf47f4` (v0.8.1)

| Variant | Recall | False alarms |
|---|---|---|
| A — v0.7.0 | 36/80 | 21/80 |
| B — v0.8.1 (`ad8e695`) | 49/80 [50.3–71.2%] | 17/80 (21.25%) |

Brackets indicate the 95% Wilson confidence interval. v0.8.1 failed the preregistered false-alarm condition for the app (FA ≤ 20%) by one item (at most 16/80 allowed). The app stays on v0.7.0.

The set was scored once per variant according to the preregistration ([`PREREG.txt`](PREREG.txt)), with no code or threshold changes. This set is now public and is no longer blind for future measurements.

![Kör test 160 / Blind test 160](akrm_v081_kor.jpg)

`FROZEN.txt` dondurma anındaki özgün kayıttır / is the original record as written at freeze time. Doğrulama / Verify: `sha256sum blind_v081.csv`
