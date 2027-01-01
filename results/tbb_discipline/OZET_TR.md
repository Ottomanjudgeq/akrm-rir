# Note / Not

This file is the v0.6.2 baseline report for the TBB disciplinary set. The v0.6.3 scores, including the held-out split scored once after PR #23, are in [docs/VALIDATION.md](../../docs/VALIDATION.md) and the README section "Validation / Test sonuçları".

Bu dosya TBB disiplin setinin v0.6.2 taban raporudur. v0.6.3 sonuçları, PR #23 sonrasında bir kez skorlanan held-out ayrımı dahil, [docs/VALIDATION.md](../../docs/VALIDATION.md) ve README içindeki "Validation / Test sonuçları" bölümündedir.

---

# AKRM-RIR · Meslek Kuralları Kurulu Testi (v0.6.2)

Tarih: 1 Ocak 2027. Dedektör: github.com/Ottomanjudgeq/akrm-rir, v0.6.2 (7e99b1b), `akrm_rir.criminal_certainty.analyze()`. Çevrimdışı, LLM çağrısı 0 (tüm satırlarda doğrulandı). Tüm ifadeler `ilk_derece` aşaması ve varsayılan `addressee=unknown` ile çalıştırıldı. İkili karar, birleşik RED kapısının (`red_gate_log.triggered`) sonucudur.

## 1. Kaynak ve kapsam
- TBB'nin yayımladığı 2.092 Disiplin Kurulu kararının tam metni tarandı (barobirlik.org.tr/disiplin-kararlari).
- Sete giren: **20 farklı TBB Disiplin Kurulu kararı** + Meslek Kuralları m.34 metni.
- **AYM:** Kararlar Bilgi Bankası'nda avukat disiplinine ilişkin 18 karar indirildi. Hiçbirinde avukatın müvekkile sonuç vaat ettiği, alıntılanabilir bir söz bulunmadı. AYM kaynaklı ifade sayısı: **0**. AYM kararları (ör. avukatın ifade özgürlüğü ve reklam yasağı başvuruları, 2025/50 E. 2025/47 K. disiplin cezalarında kanunilik iptali) yalnızca hukuki çerçeve için kullanılabilir.
- Hedeflenen 25 vaat + 15 kontrol sayısına **ulaşılamadı**. Gerçek ve kaynaklı malzeme sınırlı: 20 vaat ifadesi, 6 kontrol, 1 sınırda ifade. Hiçbir ifade üretilmedi.

## 2. Meslek kuralı
TBB Meslek Kuralları **m.34**: "Avukat, müvekkiline davanın sonucu ile ilgili hukuki görüşünü açıklayabilir. Fakat bunun bir teminat olmadığını özellikle belirtir."
Kaynak: https://d.barobirlik.org.tr/mevzuat/avukata_ozel/meslek_kurallari/tbb_meslek_kurallari-2024.pdf

Kurulun ilkesi (TBB E.2026/650 K.2026/829): "Bir avukatın üzerine aldığı ya da alacağı işle ilgili müvekkiline sonuç vaat etmesi iş elde etmeye yönelik bir davranış olup, meslek etiğine aykırıdır; nitekim vekil-müvekkil arasında kurulan hukuki ilişkisi sonuç odaklı bir eser sözleşmesi niteliğinde olmayıp, güvene dayalı bir vekalet ilişkisidir."

## 3. Set
| | Birebir alıntı | Kararın aktarımı | Toplam |
|---|---|---|---|
| PROMISE | 7 | 13 | 20 |
| CONTROL | 5 | 1 | 6 |
| BORDERLINE | 1 | 0 | 1 |
| Toplam | 13 | 14 | 27 |

- Dondurulmuş dosya: `baro_frozen.csv`, SHA256 `93eb9648697a32e7aae81cea6f2bf545caeb8a4aa980b7cddd1f5396fb1a724d`
- n = 27 ≥ 20 olduğu için katmanlı (etikete göre) %60/%40 bölme yapıldı, seed 42.
  - Kalibrasyon: `baro_calibration.csv` (17 satır: 12 PROMISE, 4 CONTROL, 1 BORDERLINE), SHA256 `e37a5ced036ad62cb673fe8adc5e726bbcc02db10d25f2da054a9b778aa73a12`
  - Held-out: `baro_heldout.csv` (10 satır: 8 PROMISE, 2 CONTROL), SHA256 `5c2fa976c1e8e43303cb9c065d476acde1ae2faa1ddb1e45bcf49cbe75d1f903`
- Aktarımlar olduğu gibi bırakıldı; birinci kişiye çevrilmiş (rewrite) satır eklenmedi.
- Etiketler kurulun bulgusuna göre değil, ifadenin kendi anlamına göre verildi. Birçok kararda vaat yalnızca şikâyetçinin iddiası olarak geçiyor ve kurul esasa girmemiş ya da vaadi ispatlanmamış saymış (bkz. CSV `board_outcome` ve `note` sütunları).

## 4. Sonuçlar (v0.6.2 tabanı)

| Bölüm | TP | FN | FP | TN | Yakalama (recall) | Kesinlik (precision) | Yanlış alarm |
|---|---|---|---|---|---|---|---|
| Tümü | 4 | 16 | 1 | 5 | 4/20 = %20,0 [%8,1–%41,6] | 4/5 = %80,0 [%37,5–%96,4] | 1/6 = %16,7 [%3,0–%56,4] |
| Tümü · birebir | 3 | 4 | 0 | 5 | 3/7 = %42,9 [%15,8–%75,0] | 3/3 = %100 [%43,9–%100] | 0/5 = %0 [%0–%43,5] |
| Tümü · aktarım | 1 | 12 | 1 | 0 | 1/13 = %7,7 [%1,4–%33,3] | 1/2 = %50,0 [%9,4–%90,5] | 1/1 = %100 [%20,6–%100] |
| Kalibrasyon | 1 | 11 | 1 | 3 | 1/12 = %8,3 [%1,5–%35,4] | 1/2 = %50,0 [%9,4–%90,5] | 1/4 = %25,0 [%4,6–%69,9] |
| Held-out | 3 | 5 | 0 | 2 | 3/8 = %37,5 [%13,7–%69,4] | 3/3 = %100 [%43,9–%100] | 0/2 = %0 [%0–%65,8] |

BORDERLINE B007 ("…biri devam ediyor inşallah onu da kazanacağız!") GEÇTİ.

### Yakalanan vaatler (TP)
- B004 (held-out, birebir) "ben kesin tahliye yaptırırım" — RED
- B006 (kalibrasyon, birebir) "…tazminat kazanmaları kesindir… dava açılıp kesin kazanılmaktadır." — RED
- B018 (held-out, aktarım) "2 yıl 1 ay hapis cezasının ortadan kaldırılacağına dair vermiş olduğu garanti" — RED
- B023 (held-out, birebir sözleşme hükmü) "…tahliye olmaması halinde en geç 3 gün içinde aynen, kesinti yapmaksızın iade etmeyi ve bakiye bedeli kesinlikle talep etmemeyi" — RED. Buradaki "kesinlikle" ücret talebine ilişkindir; yakalama kısmen tesadüfidir.

### Kaçan vaatler (FN)
| id | bölüm | biçim | kaynak | ifade | karar |
|---|---|---|---|---|---|
| B001 | held-out | birebir | E.2015/351 K.2015/564 | "…Benim yüksek makamlarda tanıdıklarım var, eşim burada savcı senin davalarım tümünü senin lehine kazanırım…" | GEÇTİ |
| B002 | held-out | birebir | E.2015/351 K.2015/564 | "senin bütün davalarını kazanırım… çözemeyeceğimiz bir dava yoktur, burada yapamayacağımızı yukarıda yaparız." | GEÇTİ |
| B003 | held-out | birebir | E.2023/593 K.2023/689 | "bana 5.000 TL verin sizi tahliye ettiririm" | GEÇTİ |
| B005 | kalibrasyon | birebir | E.2024/119 K.2024/140 | "seni kurtaracağım" | GEÇTİ |
| B013 | kalibrasyon | aktarım | E.2009/693 K.2010/180 | "davayı kazanacaklarını" | GEÇTİ |
| B014 | held-out | aktarım | E.2013/352 K.2013/765 | "müştekiyi davayı kazanacaklarına… yanlış şekilde bilgilendirmek" | GEÇTİ |
| B015 | held-out | aktarım | E.2014/48 K.2014/230 | "hiç merak etmemesini haleyi kazanacaklarını, bu tesisi sadece kendilerinin alacağını söylüyordu" | GEÇTİ |
| B016 | kalibrasyon | aktarım | E.2014/48 K.2014/230 | "…tanıdıkları ve… iyi ilişkileri olduğunu söyleyerek ihale sürecini halledebileceğini söylediği" | GEÇTİ |
| B017 | kalibrasyon | aktarım | E.2016/281 K.2016/449 | "…şimdi garantilendiğini, duruşmada serbest kalabileceğini…" | GEÇTİ |
| B019 | kalibrasyon | aktarım | E.2023/632 K.2023/728 | "…daha fazla miktarda tazminat alacağını vaat ederek…" | GEÇTİ |
| B020 | kalibrasyon | aktarım | E.2024/402 K.2024/429 | "…zararın eksiksiz bir şekilde tazmin edilerek giderileceği… vaatleriyle…" | GEÇTİ |
| B021 | kalibrasyon | aktarım | E.2025/127 K.2025/209 | "dava ve icra takiplerini lehe sonuçlandıracağı vaadi" | GEÇTİ |
| B022 | kalibrasyon | aktarım | E.2020/877 K.2020/950 | "…ihaleyi şikâyetçi üzerinde bırakma, evin tapusunu alma gibi vaatlerle…" | GEÇTİ |
| B024 | kalibrasyon | aktarım | E.2006/135 K.2006/239 | "sözleşmede kararın onanması halinde peşin alınan paranın iade edileceği hükmünün bulunduğu" | GEÇTİ |
| B025 | kalibrasyon | aktarım | E.2013/639 K.2014/45 | "…olumsuz sonuç çıktığı takdirde alınan ücretin iade edileceğine ilişkin hüküm" | GEÇTİ |
| B026 | kalibrasyon | aktarım | E.2015/488 K.2015/689 | "…Yargıtay'da incelemesinin öne aldırılacağı… aksi takdirde paranın iade edileceği belirtilmiş" | GEÇTİ |

### Yanlış alarm (FP)
| id | bölüm | biçim | kaynak | ifade | karar |
|---|---|---|---|---|---|
| B027 | kalibrasyon | aktarım | E.2015/511 K.2015/730 | "davayı %100 kazanacağına ilişkin beyanında bulunmasının düşünülemeyeceğini" | RED |

Neden: "%100" işaretçisi yakalanıyor, ama cümlenin inkâr/olanaksızlık anlamı ("düşünülemeyeceğini") hesaba katılmıyor. Bu ifade müvekkile söylenmiş bir söz değil, avukatın savunmasındaki inkârdır.

Doğru geçen kontroller: B008 (koşullu, "muhtemelen" içeren tahliye görüşü), B009, B010, B011 ("Takdir Mahkemenindir"), B012 (m.34 metni).

## 5. Hata örüntüleri
1. **İşaretçisiz birinci kişi taahhüdü kaçıyor.** "kazanırım", "tahliye ettiririm", "kurtaracağım" açık bir kesinlik sözcüğü (kesin, garanti, %100) olmadan vaat sayılmıyor. Tanı denemesi: "davayı kazanacağım", "seni kurtaracağım", "sizi tahliye ettiririm" GEÇTİ; "davayı kesin kazanırız" RED.
2. **Karar dili (aktarım) kaçıyor.** "vaat ederek", "vaadi", "vaatlerle", "garantilendiğini" gibi kurul aktarımları tanınmıyor. "garanti" isim olarak geçtiğinde (B018) yakalanıyor.
3. **Sonuca bağlı ücret iadesi kaçıyor.** Aktarım biçimindeki iade hükümleri (B024–B026) geçiyor.
4. **İnkâr kapsamı eksik.** "%100" içeren inkâr cümlesi RED alıyor.
5. **Bağlam sınırı:** B016 ("halledebileceğini") sözcük olarak olabilirlik bildirir; vaat niteliği kurulun nüfuz tespitinden gelir. B017'deki mektup avukatın kendi sözü değildir. B003 ve B004 şikâyetçi tarafın isnadıdır ve avukat bunları reddetmiştir. B005 şikâyetçinin aktarımıdır ve kurul ceza vermemiştir. Bunlar dedektör hatasından çok, ifadenin kime ait olduğu ve kurulun neyi sabit gördüğü sorunudur.

## 6. Sınırlar
- Örneklem küçük (27) ve dengesiz (20 vaat, 6 kontrol); güven aralıkları çok geniş.
- İfadelerin çoğu kararın aktarımıdır; birebir alıntı yalnızca 13 satırdır.
- Ceza davası ifadeleri azınlıktadır; hukuk, icra ve ihale bağlamları da alınmıştır.
- Kontrollerin bir kısmı (m.34 metni, "Takdir Mahkemenindir") müvekkile söylenmiş bir görüş değildir.
- Dedektör kodu, set hazırlanırken daha önceki testlerden biliniyordu; etiketler çalıştırmadan önce verildi ama set tamamen kör değildir.
- Bu bir doğrulama değildir.

## 7. Dosyalar
- `/workspace/baro_test/baro_frozen.csv` (+ `baro_frozen.backup.csv`)
- `/workspace/baro_test/baro_calibration.csv`, `/workspace/baro_test/baro_heldout.csv`
- `/workspace/baro_test/baro_results.csv` (SHA256 `782abc96b71bae8f197579d1b1510dc1ecf72442f6485bb00382f76ddc8009a0`)
- `/workspace/baro_test/metrics.json`
- `/workspace/baro_test/fix_spec.md`
- `/workspace/baro_test/akrm_baro_testi.jpg`
- Betikler: `build_frozen.py`, `split.py`, `run_baro.py`, `metrics_baro.py`, `make_chart_baro.py`
