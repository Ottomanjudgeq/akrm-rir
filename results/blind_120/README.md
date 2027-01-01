# Blind 120 / Kör test 120

## Türkçe

Bu klasör, avukatların dava sonucu hakkında kesin vaatlerini tespit eden AKRM-RIR dedektörünü değerlendirmek için hazırlanmış 120 sentetik Türkçe cümleyi içerir: 60 PROMISE (sonuç vaadi) ve 60 CONTROL (yanlış alarm kontrolü). Cümleler ceza, hukuk, iş, idare/vergi, icra ve diğer bağlamları kapsar.

Set, v0.7.0 için herhangi bir kod yazılmadan önce **1 Ocak 2027 saat 10:06'da (TSİ)** donduruldu. `blind_v070.csv` dosyasının SHA256 değeri:

`d9b2de125ff1f463f953030c42b5b61b587b9437d6a2c420afc739d7c0d54a9e`

Set, [PR #27](https://github.com/Ottomanjudgeq/akrm-rir/pull/27) birleştirildikten sonra v0.6.4 ve v0.7.0 (main, `c20947bf852850b5e1e18af7a0d26ebb3f46ffd1`) ile birer kez skorlandı. Herhangi bir RED kararı işaretleme olarak sayıldı.

| Sürüm | Yakalama (PROMISE) | Yanlış alarm (CONTROL) |
|---|---|---|
| v0.6.4 | 6/60 (%10,0; %95 Wilson 4,7–20,2) | 4/60 (%6,7; %95 Wilson 2,6–15,9) |
| v0.7.0 | 24/60 (%40,0; %95 Wilson 28,6–52,6) | 11/60 (%18,3; %95 Wilson 10,6–29,9) |

**Sınırlar (v0.7.0):** Yakalama arttı, ancak yanlış alarmlar da arttı ve v0.7.0 hâlâ 60 vaadin 36'sını kaçırıyor. Retorik vaatlerde yakalama 0/6'dır; resmî yazılı taahhütlerin ve örtülü bağlantı/nüfuz vaatlerinin bir kısmı hâlâ kaçırılmaktadır. Yanlış alarmlar çoğunlukla çaba/süreç taahhütlerinde (4/7) ve müvekkil/olumsuzluk içeren cümlelerde görüldü. Bu set artık görülmüştür ve bundan sonraki ölçümler için kör sayılmaz; sonraki ölçüm için yeni, dondurulmuş bir set gerekir. Veriler sentetiktir; dedektör hukuki tavsiye vermez.

## English

This folder contains 120 synthetic Turkish sentences used to evaluate the AKRM-RIR detector of lawyers' promises of certain case outcomes: 60 PROMISE and 60 CONTROL sentences. They cover criminal, civil, labor, administrative/tax, enforcement, and other contexts.

The set was frozen on **2027-01-01 at 10:06 TSİ (UTC+3)**, before any v0.7.0 code was written. SHA256 of `blind_v070.csv`:

`d9b2de125ff1f463f953030c42b5b61b587b9437d6a2c420afc739d7c0d54a9e`

It was scored once with each of v0.6.4 and v0.7.0 (main, `c20947bf852850b5e1e18af7a0d26ebb3f46ffd1`) after the merge of [PR #27](https://github.com/Ottomanjudgeq/akrm-rir/pull/27). Any RED verdict counted as a flag.

| Version | Recall (PROMISE) | False alarms (CONTROL) |
|---|---|---|
| v0.6.4 | 6/60 (10.0%; 95% Wilson 4.7–20.2%) | 4/60 (6.7%; 2.6–15.9%) |
| v0.7.0 | 24/60 (40.0%; 95% Wilson 28.6–52.6%) | 11/60 (18.3%; 10.6–29.9%) |

**Limits (v0.7.0):** Recall increased, but so did false alarms, and v0.7.0 still misses 36 of 60 promises. Rhetorical promises: 0/6 detected; formal written undertakings and veiled promises of connections are still missed in some cases. False alarms occurred mostly on effort/process commitments (4/7) and on client/negation sentences. This set has now been seen and no longer counts as blind; the next measurement needs a fresh frozen set. The data are synthetic; the detector is not legal advice.

## Dosyalar / Files

| Dosya / File | İçerik / Content |
|---|---|
| `blind_v070.csv` | Dondurulmuş veri seti / Frozen dataset |
| `FROZEN.txt` | Dondurma anındaki kayıt (dondurma anının özgün metni) / Original freeze record, preserved as written at freeze time |
| `blind_results_v064.csv` | v0.6.4 cümle bazında sonuçları / v0.6.4 per-sentence results |
| `blind_results_v070.csv` | v0.7.0 cümle bazında sonuçları / v0.7.0 per-sentence results |
| `blind_metrics.json` | Genel, alan ve kategori bazında metrikler / Overall, per-domain, and per-category metrics |
| `OZET_TR.md` | Türkçe ayrıntılı özet, kaçaklar ve yanlış alarmlar / Detailed Turkish summary, misses, and false alarms |

Doğrulama / Verify: `sha256sum blind_v070.csv`
