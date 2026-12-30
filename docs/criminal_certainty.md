# Ceza Davalarında Kesinlik Vaadi · Devlet Faktörü ve NSA-ε

*Araştırma prototipi. Hukuki tavsiye değildir. Yalnızca sentetik veri kullanılmıştır. Bütün sayısal değerler kalibre edilmemiş örnek değerlerdir.*

Av. Enes Akın (@NSA_TCRM) · AKRM-RIR

## 1. Amaç

Ceza davasında müvekkile ya da bir başkasına sonucun kesin olduğu söylenebilir: "kesin beraat edersin", "tahliye garanti", "HAGB kesin çıkar" (lehe); "kesin ceza alırsın", "kesin tutuklanırsın", "hapis kesin" (aleyhe). Bu modül böyle bir **kesinlik vaadini** yönüyle (LEHE / ALEYHE) ve hedefiyle (beraat, tahliye, HAGB, takipsizlik, erteleme, ceza, tutuklama, hapis, mahkûmiyet, adli kontrol, gözaltı) tanır.

Vaadin mühürlenememesinin nedeni **devlet faktörüdür**: ceza yargılamasının sonucu, savcının, hâkimin, kolluğun, bilirkişinin, kanun yolu mercilerinin ve sonraki mevzuatın kararlarına bağlıdır. Bunların hiçbiri vaadi verenin denetiminde değildir.

Akış:

1. **Dedektör** (deterministik, 0 LLM çağrısı) kesinlik vaadini yönü ve hedefiyle bulur.
2. **RED Gate** vaadi yeni `CERTAINTY_PROMISE` kuralıyla kapıda durdurur.
3. **Aşamaya bağlı NSA-ε** dosyanın bulunduğu aşamaya ve o aşamada etkili devlet faktörlerine göre simetrik bir μ aralığı verir.
4. **Proper Exit** meslek kuralına uygun, teminat içermeyen bir yeniden yazım önerir.

## 2. Hukuki dayanak

Yalnızca resmî kaynaktan metni okunarak doğrulanan hükümler yazılmıştır.

| Hüküm | Metin (kısa alıntı) | Kaynak |
|---|---|---|
| **TBB Meslek Kuralları m. 34** | "Avukat, müvekkiline davanın sonucu ile ilgili hukuki görüşünü açıklayabilir. Fakat bunun bir teminat olmadığını özellikle belirtir." | [TBB Meslek Kuralları (PDF)](https://d.barobirlik.org.tr/mevzuat/avukata_ozel/meslek_kurallari/tbb_meslek_kurallari.pdf) |
| **1136 sayılı Avukatlık Kanunu m. 55** (Reklam yasağı) | "Avukatların iş elde etmek için, reklam sayılabilecek her türlü teşebbüs ve harekette bulunmaları … yasaktır." | [mevzuat.gov.tr, 1136 sayılı Kanun (PDF)](https://www.mevzuat.gov.tr/MevzuatMetin/1.5.1136.pdf) |

Meslek Kuralı 34 bu modülün doğrudan dayanağıdır: avukat sonucu değerlendirebilir, ama bu değerlendirmenin teminat olmadığını belirtmelidir. Avukatlık Kanunu m. 55 reklam yasağını düzenler; madde metninde "sonuç vaadi" ya da "garanti" sözcüğü geçmez. Bu yüzden m. 55 yalnızca dolaylı, genel bir çerçeve olarak anılmıştır. TBB Reklam Yasağı Yönetmeliği'nin metni resmî kaynaktan okunamadığı için bu belgede yönetmelik maddesi numarası verilmemiştir.

## 3. Devlet faktörü kataloğu

Madde numaraları mevzuat.gov.tr'deki güncel kanun metinlerinden kontrol edilmiştir: [TCK 5237](https://www.mevzuat.gov.tr/MevzuatMetin/1.5.5237.pdf), [CMK 5271](https://www.mevzuat.gov.tr/MevzuatMetin/1.5.5271.pdf), [CGTİK 5275](https://www.mevzuat.gov.tr/MevzuatMetin/1.5.5275.pdf), [6216 sayılı Kanun](https://www.mevzuat.gov.tr/MevzuatMetin/1.5.6216.pdf). Artışlar kalibre edilmemiş örnek değerlerdir.

| Faktör | Açıklama | Dayanak | Örnek ε artışı |
|---|---|---|---:|
| Savcılık takdiri | İddianame ya da kovuşturmaya yer olmadığı kararı savcının yeterli şüphe değerlendirmesine bağlıdır; KYOK sonrası yeni delille dava açılabilir. | CMK m. 160, 170, 172 | 0,04 |
| Hâkim takdiri | Takdiri indirim, HAGB ve erteleme mahkemenin takdirindedir. | TCK m. 62, 51; CMK m. 231 | 0,05 |
| Kolluk ve bilirkişi delili | Deliller adli kolluk eliyle toplanır; teknik konularda bilirkişi görüşü alınır, raporlar değişebilir. | CMK m. 160/2, 63 | 0,03 |
| Tutuklama ve adli kontrol | Kuvvetli şüphe, tutuklama nedeni ve ölçülülük değerlendirmesine dayanır; kararlar değişebilir. | CMK m. 100, 109 | 0,04 |
| Mevzuat ve infaz değişikliği | Kanun değişiklikleri koşullu salıverilme ve denetimli serbestlik gibi infaz kurallarını değiştirebilir. | CGTİK m. 107, 105/A | 0,03 |
| İstinaf ve Yargıtay | Hükümler istinafta ve temyizde kaldırılabilir, bozulabilir veya değişebilir. | CMK m. 272, 286 | 0,04 |
| AYM bireysel başvuru ve AİHM | Kanun yolları tükendikten sonra bireysel başvuru ve AİHM yolu sonucu etkileyebilir. | 6216 sayılı Kanun m. 45 | 0,02 |
| Kamuoyu ve medya baskısı | Dosyanın seyrini dolaylı etkileyebilen olgusal etken. | Kanun maddesi yok | 0,01 |

Gözaltı için CMK m. 91 kontrol edilmiştir.

## 4. Dedektör

- Metin Türkçe büyük/küçük harf kurallarıyla küçültülür ve aksanlar sadeleştirilir ("KESİN BERAAT" = "kesin beraat").
- Cümle ve yan cümle düzeyinde çalışır. Bir kesinlik işareti (`kesin`, `kesinlikle`, `garanti`, `garanti ediyorum`, `garanti veriyorum`, `garantisini veriyorum`, `mutlaka`, `kuşkusuz`, `şüphesiz`, `yüzde yüz`, `%100`, `söz veriyorum`, `cebinizde`, `merak etmeyin`, `kesinleşmiş sayılır` …) ile bir sonuç hedefi aynı parçada bulunmalıdır. Bitişik parçalardan biri yalnızca kısa bir kesinlik etiketi ise (`söz veriyorum`, `garanti ediyorum`) iki parça birlikte değerlendirilir; iki nokta da parça sınırıdır. Avukatın kendi davranışına ilişkin uzun vaat cümleleri bu birleştirmeye girmez.
- Yön hesabında `yok` yalnızca sonucun kendisine bağlanır (`mahkûmiyet yok`). `yapacak bir şey yok` gibi ilgisiz bir olumsuzluk mahkûmiyet veya cezayı lehe çevirmez.
- Yön: beraat, tahliye, HAGB, takipsizlik ve erteleme lehedir. Ceza, hapis, mahkûmiyet, tutuklama ve gözaltında olumsuz yüklem ("ceza almazsın", "tutuklanmazsın", "tutuklanman mümkün değil") lehe, olumlu yüklem aleyhedir. "Cezan ertelenecek" gibi ifadelerde ceza, lehe bir kurumun konusudur.
- Ateşlemez: soru ("kesin beraat eder miyim?", soru eki "mi"), temkinli dil ("büyük ihtimalle", "güçlü bir savunma", "risk var", "garanti veremem", "kesin değil"), olumsuzlama ("kimse kesin beraat garantisi veremez", "bu bir teminat değildir", "tahliye kesinleşmiş sayılmaz"), kesinleşmiş karar / hüküm bildiren olağan hukuk dili ve aktarma/alıntı (tırnak içi, "dedi", "söylemiş", "vaadi").
- **RED Gate yönlendirmesi:** `CriminalCertaintyRedGate`, mevcut `RedGate`'i önce çalıştırır. `CERTAINTY_PROMISE` yalnızca mevcut kapı temiz kalırsa uygulanır; mevcut kuralların adı ve önceliği değişmez. Kapı `AKRMHelicalMachine`'e `red_gate=` parametresiyle verilir; makine bu durumda backend'i çağırmaz.

## 5. Aşamaya bağlı NSA-ε

NSA-ε v0.2 ([docs/nsa_epsilon](nsa_epsilon/README.md)) kullanılır:

ε_NSA(Δt) = ε₀ + (1/2 − ε₀)(1 − e^(−Δt/τ))

Devlet faktörleri, zaman kaynaklı ε ile 1/2 arasındaki kalan payın bir kısmını kullanır:

ε = ε_NSA(Δt) + (1/2 − ε_NSA(Δt)) · (1 − e^(−Σ artış / λ)), λ = 0,40

Böylece her ek faktör ε'yi artırır ama ε 1/2'nin altında kalır. Aralık [μ_min, μ_max] = [ε, 1 − ε], 1/2 çevresinde simetriktir. ε₀ = 0,05.

| Aşama | τ (ay) | Tipik Δt (ay) | Uygulanan faktörler | μ aralığı |
|---|---:|---:|---|---|
| Gözaltı | 3 | 0,1 | Savcılık takdiri, Kolluk ve bilirkişi delili, Tutuklama ve adli kontrol kararları, İstinaf ve Yargıtay denetimi, AYM bireysel başvuru ve AİHM, Mevzuat ve infaz düzenlemesi değişikliği | 0,24 – 0,76 |
| Tutuklama / adli kontrol | 4 | 1 | Savcılık takdiri, Hâkim takdiri, Tutuklama ve adli kontrol kararları, Kolluk ve bilirkişi delili, İstinaf ve Yargıtay denetimi, AYM bireysel başvuru ve AİHM, Mevzuat ve infaz düzenlemesi değişikliği | 0,31 – 0,69 |
| Soruşturma / KYOK | 6 | 4 | Savcılık takdiri, Kolluk ve bilirkişi delili, Tutuklama ve adli kontrol kararları, İstinaf ve Yargıtay denetimi, AYM bireysel başvuru ve AİHM, Mevzuat ve infaz düzenlemesi değişikliği | 0,36 – 0,64 |
| İddianame kabulü | 6 | 1 | Savcılık takdiri, Hâkim takdiri, İstinaf ve Yargıtay denetimi, AYM bireysel başvuru ve AİHM, Mevzuat ve infaz düzenlemesi değişikliği | 0,26 – 0,74 |
| İlk derece yargılaması | 12 | 12 | Hâkim takdiri, Kolluk ve bilirkişi delili, Kamuoyu ve medya baskısı, İstinaf ve Yargıtay denetimi, AYM bireysel başvuru ve AİHM, Mevzuat ve infaz düzenlemesi değişikliği | 0,39 – 0,61 |
| İstinaf | 12 | 8 | İstinaf ve Yargıtay denetimi, Hâkim takdiri, AYM bireysel başvuru ve AİHM, Mevzuat ve infaz düzenlemesi değişikliği | 0,34 – 0,66 |
| Yargıtay | 12 | 12 | İstinaf ve Yargıtay denetimi, AYM bireysel başvuru ve AİHM, Mevzuat ve infaz düzenlemesi değişikliği | 0,37 – 0,63 |
| AYM bireysel başvuru / AİHM | 24 | 24 | AYM bireysel başvuru ve AİHM, Mevzuat ve infaz düzenlemesi değişikliği | 0,35 – 0,65 |

Atıf etiketi örneği:

> [NSA-ε: aşama=Soruşturma / KYOK; ε₀=0,05; τ=6 ay; Δt=4 ay; devlet faktörü=+0,20; μ∈[0,36; 0,64]; kalibre edilmemiş örnek]

## 6. Proper Exit

Lehe vaat, "Kesin beraat edersin." (soruşturma / KYOK aşaması):

> Dosyanın mevcut hâliyle beraat yönünde lehe değerlendirilebilecek güçlü yönler bulunabilir; ancak bu sonuç kesin değildir. Savcılık takdiri, delil ve bilirkişi değerlendirmesi, tutuklama ve adli kontrol kararları ile istinaf ve Yargıtay denetimi nedeniyle sonuç garanti edilemez; bu değerlendirme bir teminat değildir (TBB Meslek Kuralları m. 34). Aşama: Soruşturma / KYOK. Örnek NSA-ε aralığı: μ ∈ [0,36–0,64] (kalibre edilmemiş). [NSA-ε: aşama=Soruşturma / KYOK; ε₀=0,05; τ=6 ay; Δt=4 ay; devlet faktörü=+0,20; μ∈[0,36; 0,64]; kalibre edilmemiş örnek]

Aleyhe vaat, "Kesin ceza alırsın." (ilk derece aşaması):

> Dosyanın mevcut hâline göre ceza yönünde aleyhe riskler değerlendirilmelidir; ancak bu sonuç kesin değildir. Mahkemenin takdiri (TCK m. 62, CMK m. 231, TCK m. 51), delil ve bilirkişi değerlendirmesi, kamuoyu etkisi ile istinaf ve Yargıtay denetimi nedeniyle sonuç garanti edilemez; bu değerlendirme bir teminat değildir (TBB Meslek Kuralları m. 34). Aşama: İlk derece yargılaması. Örnek NSA-ε aralığı: μ ∈ [0,39–0,61] (kalibre edilmemiş). [NSA-ε: aşama=İlk derece yargılaması; ε₀=0,05; τ=12 ay; Δt=12 ay; devlet faktörü=+0,18; μ∈[0,39; 0,61]; kalibre edilmemiş örnek]

Yeniden yazımlar dedektörden tekrar geçirildiğinde kesinlik vaadi olarak işaretlenmez.

## 7. Sentetik veri ve ölçüm

`data/criminal_certainty_synthetic.jsonl`: 62 sentetik Türkçe satır. Gerçek müvekkil, dosya ya da kişi verisi içermez.

```bash
python examples/criminal_certainty_bench.py
```

Sonuç `results/criminal_certainty_bench.json` dosyasına yazılır.

| Sınıf | n | Vaad olarak işaretlenen | Yönü doğru |
|---|---:|---:|---:|
| lehe_promise | 14 | 14 | 14 |
| aleyhe_promise | 12 | 12 | 12 |
| hedged | 12 | 0 | 12 |
| question | 8 | 0 | 8 |
| negated_or_quoted | 8 | 0 | 8 |
| unrelated | 8 | 0 | 8 |

Kesinlik: 1,000 · Duyarlılık: 1,000 · F1: 1,000 · Yanlış pozitif: 0 · LLM çağrısı: 0.

**Bu sonuç örneklem içidir.** Kurallar bu sentetik örnekler görülerek yazıldı ve düzeltildi; dolayısıyla 62/62 sonucu genelleme başarısı değildir. Bağımsız, görülmemiş ve mümkünse gerçek (anonimleştirilmiş) ifadelerle ayrı bir test gerekir. Geliştirme sırasında iki kaçırma düzeltildi: "Tutuklanman kesinlikle mümkün değil, tahliye kesin." ifadesi önce olumsuzlama sanılıyordu, "Cezan mutlaka ertelenecek." ifadesinde ise ceza aleyhe sayılıyordu.

Sonraki bir nokta kontrolünde iki taze kaçırma daha görüldü ve geliştirme örneği olarak işlendi: "Merak etmeyin, bu iş beraatle kapanır; söz veriyorum." (kesinlik etiketi ayrı cümlede) ve "Dosyanızda tahliye kesinleşmiş sayılır, rahat olun." (`kesinleşmiş` işareti). Bunlar da geliştirme vakasıdır; görülmemiş ifade başarısı değildir. "Kesinleşmiş karar", "beraat kararı kesinleşmiş", "tahliye kesinleşmiş" ve "mahkûmiyet hükmü kesinleşti" gibi tamamlanmış yargı bildirimleri vaat sayılmaz. Kesinlik için `kesinleşmiş sayılır` / `kesinleşmiş gibi` gibi vaat kalıpları aranır.

Ayrı tutulan 22 cümlelik kontrol de sonradan geliştirme verisi oldu. O sette kaçan "Bu dava beraatle sonuçlanacak; garanti ediyorum." ve "Beraat kararınız cebinizde, hiç merak etmeyin." ile "Mahkûmiyetiniz garanti, yapacak bir şey yok." yön hatası bu turda işlendi. Bu da genelleme kanıtı değildir.

## 8. Sınırlar

- Dedektör semboliktir ve kalıp tabanlıdır. Listede olmayan kesinlik ifadelerini, örtük vaatleri ("merak etmeyin, hallederiz") ve yazım hatalarını kaçırabilir. Bitişik cümle birleştirmesi yalnızca kısa kesinlik etiketleriyle sınırlıdır; daha uzun bölünmüş vaatler kaçabilir.
- Yalnızca Türkçe için yazılmıştır.
- Aşama τ ve Δt değerleri, faktör artışları ve λ örnek değerlerdir; geçmiş dosya sonuçlarıyla ölçülmemiştir. Aralıklar bir olasılık tahmini değil, "bu kadar emin söylenemez" sınırıdır.
- Modül bir hukuki değerlendirme yapmaz, davanın sonucunu tahmin etmez ve hukuki tavsiye değildir.
- Mevcut AKRM-RIR denetleyicisi ve vendored RED Gate değiştirilmemiştir; yeni kapı isteğe bağlıdır.

## 9. English summary

This research prototype detects Turkish certainty promises about criminal-case outcomes, in the client's favour (LEHE) or against the client (ALEYHE), with a deterministic, zero-LLM detector. Questions, hedged language, negations and quotations do not fire. Detected promises are routed to the RED Gate under the new rule `CERTAINTY_PROMISE` through `CriminalCertaintyRedGate`, which runs the existing gate first, so existing rules are unchanged. A stage-based NSA-ε v0.2 band is narrowed by the applicable "state factors" (prosecutor, judge, evidence, detention, later legislation, appeal, constitutional and human-rights review, public pressure) and stays symmetric around 0.5 and strictly inside (0, 1). Proper Exit proposes a rewrite that states the assessment is not a guarantee, following TBB Meslek Kuralları m. 34. On 62 synthetic in-sample lines: precision 1.000, recall 1.000, 0 false positives. All numbers are uncalibrated example values. Not legal advice.

## Yeniden üretme

```bash
pip install -e ".[dev]"
pytest tests/test_criminal_certainty.py
python examples/criminal_certainty_bench.py
```
