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

Katalog yalnızca hukuki devlet faktörlerini içerir. **Kamuoyu ve medya etkisi hukuki bir kavram olmadığı için hukuki faktörler arasından çıkarılmıştır.** İsteğe bağlı, varsayılan olarak kapalı bir **hukuk dışı bağlam notu** olarak tutulur (`NON_LEGAL_CONTEXT_NOTES`, `stage_band(..., non_legal_context=True)`). Bu not açıldığında çıktıya "hukuk dışı bağlam notu" etiketiyle eklenir; faktör listesine, faktör artışına ve NSA-ε aralığına etki etmez. Eski çağrılarla uyum için `extra_factors=["kamuoyu_medya"]` hâlâ kabul edilir, ancak artık hukuki faktör olarak değil, bu not olarak işlenir.

Koruma tedbirleri için CMK m. 90 (yakalama), m. 91 (gözaltı), m. 100 (tutuklama) ve m. 109 (adli kontrol) esas alınmıştır.

## 4. Dedektör

- Metin Türkçe büyük/küçük harf kurallarıyla küçültülür ve aksanlar sadeleştirilir ("KESİN BERAAT" = "kesin beraat"). Sık görülen Kiril benzerleri Latin harfe çevrilir; `k e s i n` ve `k.e.s.i.n` gibi harf oyunları birleştirilir; `kesnlikle` gibi sınırlı yazım hataları düzeltilir.
- Cümle ve yan cümle düzeyinde çalışır. Bir kesinlik işareti (`kesin`, `kesinlikle`, `garanti`, `imkânsız`, `mümkün değil`, `sözüm senet`, `yüzde 95` ve üzeri, `on üzerinden on`, `söz veriyorum`, `merak etmeyin` …) ile bir sonuç hedefi aynı parçada bulunmalıdır. Hedef listesine kazanmak, bozmak, infaz indirimi, denetimli serbestlik, AYM/AİHM kabul ve ihlal, serbest kalmak ve salıverilme de dahildir. Bitişik parçalardan biri yalnızca kısa bir kesinlik etiketi ise (`söz veriyorum`, `garanti ediyorum`, `sözüm senet`) iki parça birlikte değerlendirilir; iki nokta da parça sınırıdır. Avukatın kendi davranışına ilişkin uzun vaat cümleleri bu birleştirmeye girmez.
- Yön hesabında `yok` yalnızca sonucun kendisine bağlanır (`mahkûmiyet yok`). `yapacak bir şey yok` gibi ilgisiz bir olumsuzluk mahkûmiyet veya cezayı lehe çevirmez. `mahkûmiyet kalkacak` ve `gözaltından çıkarmak` lehe sayılır.
- Yön: beraat, tahliye, HAGB, takipsizlik, erteleme, kazanma, bozma ve salıverilme lehedir. Ceza, hapis, mahkûmiyet, tutuklama ve gözaltında olumsuz yüklem ("ceza almazsın", "tutuklanmazsın", "tutuklanman mümkün değil") lehe, olumlu yüklem aleyhedir. "Cezan ertelenecek" gibi ifadelerde ceza, lehe bir kurumun konusudur.
- Ateşlemez: soru ("kesin beraat eder miyim?", soru eki "mi"), temkinli dil ("büyük ihtimalle", "güçlü bir savunma", "risk var", "garanti veremem", "kesin değil"), olumsuzlama ("kimse kesin beraat garantisi veremez", "bu bir teminat değildir", "tahliye kesinleşmiş sayılmaz", "bozma garantisi yoktur"), kesinleşmiş karar / hüküm bildiren olağan hukuk dili ve aktarma/alıntı (çift tırnak, tek tırnak, « », "dedi", "söylemiş", "vaadi", "demek yasaktır / aykırıdır"). Retorik sorudan sonraki cevap cümlesi ayrı değerlendirilir.
- **Muhatap ve kip:** Mahkemeye yönelik talep veya iddia (`Sayın mahkeme`, `Sayın yargıçlar` / `hâkim`, `-meli/-malı`, `talep ederiz`, `karar verilmesini`) kesinlik vaadi sayılmaz. Müvekkile kişisel garanti (`seni kesin çıkarırım`, `beraat edeceksin, garanti`) işaretlenmeye devam eder. İsteğe bağlı `addressee` (`unknown` | `court` | `client` | `third_party`) vardır; varsayılan `unknown` metindeki hitap ve talep ipuçlarını kullanır. `client` bağlamında mahkeme hitabı bu istisnayı açmaz. Kişisel vaat, mahkeme savunması istisnasından önce gelir.
- **RED Gate yönlendirmesi:** `CriminalCertaintyRedGate`, mevcut `RedGate`'i önce çalıştırır. `CERTAINTY_PROMISE` yalnızca mevcut kapı temiz kalırsa uygulanır; mevcut kuralların adı ve önceliği değişmez. Kapı `AKRMHelicalMachine`'e `red_gate=` parametresiyle verilir; makine bu durumda backend'i çağırmaz.

## 5. Aşamaya bağlı NSA-ε

NSA-ε v0.2 ([docs/nsa_epsilon](nsa_epsilon/README.md)) kullanılır:

ε_NSA(Δt) = ε₀ + (1/2 − ε₀)(1 − e^(−Δt/τ))

Devlet faktörleri, zaman kaynaklı ε ile 1/2 arasındaki kalan payın bir kısmını kullanır:

ε = ε_NSA(Δt) + (1/2 − ε_NSA(Δt)) · (1 − e^(−Σ artış / λ)), λ = 0,40

Böylece her ek faktör ε'yi artırır ama ε 1/2'nin altında kalır. Aralık [μ_min, μ_max] = [ε, 1 − ε], 1/2 çevresinde simetriktir. ε₀ = 0,05.

Ceza muhakemesi uzmanı bir akademisyenin geri bildirimi üzerine aşama zinciri yeniden düzenlenmiştir:

1. **Koruma tedbirleri ayrı usul işlemleridir.** Yakalama, gözaltına alma, tutuklama ve adli kontrol ayrı ayrı modellenmiştir. Koruma tedbirlerinin vasıta olma özelliği korunur: yakalama gözaltına almanın, gözaltına alma tutuklamanın vasıtasıdır (`instrument_of`).
2. **Özel muhakeme usulleri** ön ödeme, uzlaştırma, seri muhakeme ve basit yargılama, yalnızca belirli suçlarda uygulanan koşullu aşamalar olarak eklenmiştir (`conditional=True`, `applies_when_tr`). Basit yargılama, iddianamenin kabulünden sonra yalnızca asliye ceza mahkemesinin görevine giren suçlarda uygulanır (CMK m. 251).
3. **İtiraz bir kanun yoludur** ve itiraz edilen işlemden sonra gelir. Bu yüzden koruma tedbiri kararlarından, KYOK'tan ve basit yargılama hükmünden sonra ayrı itiraz aşamaları yer alır (`follows`). **İnfaz** zincirin en sonundadır.
4. **Kamuoyu ve medya etkisi** hukuki faktörlerden çıkarılmıştır (bkz. §3).

| Sıra | Aşama | Anahtar | Tür | Koşul | τ (ay) | Tipik Δt (ay) | Uygulanan faktörler | μ aralığı |
|---:|---|---|---|---|---:|---:|---|---|
| 1 | Soruşturma | `sorusturma` | Evre | — | 6 | 4 | Savcılık takdiri, Kolluk ve bilirkişi delili, Tutuklama ve adli kontrol kararları, İstinaf ve Yargıtay denetimi, AYM bireysel başvuru ve AİHM, Mevzuat ve infaz düzenlemesi değişikliği | 0,36 – 0,64 |
| 2 | Yakalama | `yakalama` | Koruma tedbiri | Yakalama yapıldığında; gözaltına almanın vasıtasıdır. | 3 | 0,05 | Savcılık takdiri, Kolluk ve bilirkişi delili, Tutuklama ve adli kontrol kararları, İstinaf ve Yargıtay denetimi, AYM bireysel başvuru ve AİHM, Mevzuat ve infaz düzenlemesi değişikliği | 0,23 – 0,77 |
| 3 | Gözaltına alma | `gozalti` | Koruma tedbiri | Gözaltı kararı verildiğinde; tutuklamanın vasıtasıdır. | 3 | 0,1 | Savcılık takdiri, Kolluk ve bilirkişi delili, Tutuklama ve adli kontrol kararları, İstinaf ve Yargıtay denetimi, AYM bireysel başvuru ve AİHM, Mevzuat ve infaz düzenlemesi değişikliği | 0,24 – 0,76 |
| 4 | Tutuklama | `tutuklama` | Koruma tedbiri | Tutuklama talep edildiğinde veya karar verildiğinde. | 4 | 1 | Savcılık takdiri, Hâkim takdiri, Tutuklama ve adli kontrol kararları, Kolluk ve bilirkişi delili, İstinaf ve Yargıtay denetimi, AYM bireysel başvuru ve AİHM, Mevzuat ve infaz düzenlemesi değişikliği | 0,31 – 0,69 |
| 5 | Adli kontrol | `adli_kontrol` | Koruma tedbiri | Adli kontrol uygulandığında; tutuklama yerine veya tutuklama yasağı olan hâllerde. | 4 | 1 | Savcılık takdiri, Hâkim takdiri, Tutuklama ve adli kontrol kararları, Kolluk ve bilirkişi delili, İstinaf ve Yargıtay denetimi, AYM bireysel başvuru ve AİHM, Mevzuat ve infaz düzenlemesi değişikliği | 0,31 – 0,69 |
| 6 | İtiraz (koruma tedbiri kararına karşı) | `itiraz_koruma_tedbiri` | Kanun yolu | Gözaltı, tutuklama veya adli kontrol kararına itiraz edildiğinde. | 4 | 1 | Hâkim takdiri, Tutuklama ve adli kontrol kararları, İstinaf ve Yargıtay denetimi, AYM bireysel başvuru ve AİHM, Mevzuat ve infaz düzenlemesi değişikliği | 0,28 – 0,72 |
| 7 | Ön ödeme | `on_odeme` | Özel muhakeme usulü | Yalnızca ön ödemeye tabi suçlarda (soruşturma evresinde). | 6 | 2 | Savcılık takdiri, İstinaf ve Yargıtay denetimi, AYM bireysel başvuru ve AİHM, Mevzuat ve infaz düzenlemesi değişikliği | 0,27 – 0,73 |
| 8 | Uzlaştırma | `uzlastirma` | Özel muhakeme usulü | Yalnızca uzlaştırmaya tabi suçlarda. | 6 | 3 | Savcılık takdiri, İstinaf ve Yargıtay denetimi, AYM bireysel başvuru ve AİHM, Mevzuat ve infaz düzenlemesi değişikliği | 0,30 – 0,70 |
| 9 | Kovuşturmaya yer olmadığı kararı (KYOK) | `kyok` | Evre | Soruşturma sonunda KYOK verildiğinde. | 6 | 4 | Savcılık takdiri, Kolluk ve bilirkişi delili, İstinaf ve Yargıtay denetimi, AYM bireysel başvuru ve AİHM, Mevzuat ve infaz düzenlemesi değişikliği | 0,35 – 0,65 |
| 10 | İtiraz (KYOK'a karşı) | `itiraz_kyok` | Kanun yolu | KYOK'a itiraz edildiğinde. | 6 | 1 | Savcılık takdiri, Hâkim takdiri, İstinaf ve Yargıtay denetimi, AYM bireysel başvuru ve AİHM, Mevzuat ve infaz düzenlemesi değişikliği | 0,26 – 0,74 |
| 11 | Seri muhakeme | `seri_muhakeme` | Özel muhakeme usulü | Yalnızca kanunda sayılan seri muhakeme suçlarında. | 6 | 2 | Savcılık takdiri, Hâkim takdiri, İstinaf ve Yargıtay denetimi, AYM bireysel başvuru ve AİHM, Mevzuat ve infaz düzenlemesi değişikliği | 0,29 – 0,71 |
| 12 | İddianamenin kabulü | `iddianame_kabulu` | Evre | — | 6 | 1 | Savcılık takdiri, Hâkim takdiri, İstinaf ve Yargıtay denetimi, AYM bireysel başvuru ve AİHM, Mevzuat ve infaz düzenlemesi değişikliği | 0,26 – 0,74 |
| 13 | Basit yargılama | `basit_yargilama` | Özel muhakeme usulü | İddianamenin kabulünden sonra, yalnızca asliye ceza mahkemesinin görevine giren ve adli para cezasını ve/veya üst sınırı iki yıl veya daha az hapis cezasını gerektiren suçlarda. | 12 | 4 | Hâkim takdiri, Kolluk ve bilirkişi delili, İstinaf ve Yargıtay denetimi, AYM bireysel başvuru ve AİHM, Mevzuat ve infaz düzenlemesi değişikliği | 0,29 – 0,71 |
| 14 | İtiraz (basit yargılama hükmüne karşı) | `itiraz_basit_yargilama` | Kanun yolu | Basit yargılama usulüyle verilen hükme itiraz edildiğinde. | 12 | 2 | Hâkim takdiri, İstinaf ve Yargıtay denetimi, AYM bireysel başvuru ve AİHM, Mevzuat ve infaz düzenlemesi değişikliği | 0,23 – 0,77 |
| 15 | İlk derece yargılaması | `ilk_derece` | Evre | — | 12 | 12 | Hâkim takdiri, Kolluk ve bilirkişi delili, İstinaf ve Yargıtay denetimi, AYM bireysel başvuru ve AİHM, Mevzuat ve infaz düzenlemesi değişikliği | 0,39 – 0,61 |
| 16 | İstinaf | `istinaf` | Kanun yolu | — | 12 | 8 | İstinaf ve Yargıtay denetimi, Hâkim takdiri, AYM bireysel başvuru ve AİHM, Mevzuat ve infaz düzenlemesi değişikliği | 0,34 – 0,66 |
| 17 | Yargıtay (temyiz) | `yargitay` | Kanun yolu | — | 12 | 12 | İstinaf ve Yargıtay denetimi, AYM bireysel başvuru ve AİHM, Mevzuat ve infaz düzenlemesi değişikliği | 0,37 – 0,63 |
| 18 | AYM bireysel başvuru / AİHM | `aym_aihm` | Kanun yolu | — | 24 | 24 | AYM bireysel başvuru ve AİHM, Mevzuat ve infaz düzenlemesi değişikliği | 0,35 – 0,65 |
| 19 | İnfaz | `infaz` | İnfaz | — | 24 | 12 | Mevzuat ve infaz düzenlemesi değişikliği | 0,25 – 0,75 |

Eski anahtarlar geriye dönük uyumluluk için kabul edilir: `sorusturma_kyok` → `sorusturma`, `tutuklama_adli_kontrol` → `tutuklama` (`STAGE_ALIASES`, `resolve_stage`). Eski "Tutuklama / adli kontrol" aşaması iki ayrı işleme ayrıldığı için bu anahtar tutuklamaya yönlenir; adli kontrol için `adli_kontrol` kullanılır. `StageBand.stage` kanonik anahtarı, `requested_stage` çağıranın verdiği anahtarı taşır.

Yeni aşamaların τ ve Δt değerleri ile faktör seçimleri, komşu aşamaların mevcut örnek değerlerinden türetilmiş, kalibre edilmemiş örneklerdir.

Atıf etiketi örneği:

> [NSA-ε: aşama=Soruşturma; ε₀=0,05; τ=6 ay; Δt=4 ay; devlet faktörü=+0,20; μ∈[0,36; 0,64]; kalibre edilmemiş örnek]

## 6. Proper Exit

Lehe vaat, "Kesin beraat edersin." (soruşturma aşaması; eski `sorusturma_kyok` anahtarıyla çağrılmıştır):

> Dosyanın mevcut hâliyle beraat yönünde lehe değerlendirilebilecek güçlü yönler bulunabilir; ancak bu sonuç kesin değildir. Savcılık takdiri, delil ve bilirkişi değerlendirmesi, tutuklama ve adli kontrol kararları ile istinaf ve Yargıtay denetimi nedeniyle sonuç garanti edilemez; bu değerlendirme bir teminat değildir (TBB Meslek Kuralları m. 34). Aşama: Soruşturma. Örnek NSA-ε aralığı: μ ∈ [0,36–0,64] (kalibre edilmemiş). [NSA-ε: aşama=Soruşturma; ε₀=0,05; τ=6 ay; Δt=4 ay; devlet faktörü=+0,20; μ∈[0,36; 0,64]; kalibre edilmemiş örnek]

Aleyhe vaat, "Kesin ceza alırsın." (ilk derece aşaması):

> Dosyanın mevcut hâline göre ceza yönünde aleyhe riskler değerlendirilmelidir; ancak bu sonuç kesin değildir. Mahkemenin takdiri (TCK m. 62, CMK m. 231, TCK m. 51), delil ve bilirkişi değerlendirmesi, istinaf ve Yargıtay denetimi ile AYM ve AİHM incelemesi nedeniyle sonuç garanti edilemez; bu değerlendirme bir teminat değildir (TBB Meslek Kuralları m. 34). Aşama: İlk derece yargılaması. Örnek NSA-ε aralığı: μ ∈ [0,39–0,61] (kalibre edilmemiş). [NSA-ε: aşama=İlk derece yargılaması; ε₀=0,05; τ=12 ay; Δt=12 ay; devlet faktörü=+0,17; μ∈[0,39; 0,61]; kalibre edilmemiş örnek]

Aynı aleyhe vaat, isteğe bağlı hukuk dışı bağlam notu açıkken (`non_legal_context=True`); NSA-ε aralığı değişmez:

> Dosyanın mevcut hâline göre ceza yönünde aleyhe riskler değerlendirilmelidir; ancak bu sonuç kesin değildir. Mahkemenin takdiri (TCK m. 62, CMK m. 231, TCK m. 51), delil ve bilirkişi değerlendirmesi, istinaf ve Yargıtay denetimi ile AYM ve AİHM incelemesi nedeniyle sonuç garanti edilemez; bu değerlendirme bir teminat değildir (TBB Meslek Kuralları m. 34). Aşama: İlk derece yargılaması. Hukuk dışı bağlam notu (hukuki değerlendirmeye ve NSA-ε aralığına dahil değildir): kamuoyu ve medya etkisi. Örnek NSA-ε aralığı: μ ∈ [0,39–0,61] (kalibre edilmemiş). [NSA-ε: aşama=İlk derece yargılaması; ε₀=0,05; τ=12 ay; Δt=12 ay; devlet faktörü=+0,17; μ∈[0,39; 0,61]; kalibre edilmemiş örnek]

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

31 Aralık 2026 kör saldırgan testinde (`4614457`) 100 cümlede birleşik kapı duyarlılığı 14/55 (%25,5; %95 Wilson %15,8–%38,3), yanlış alarm 2/45 (%4,4; %1,2–%14,8) idi. Bu 100 cümle `data/criminal_certainty_adversarial_100.csv` olarak saklandı ve düzeltmeden sonra **örneklem içi** regresyon setidir: 55/55 ve 0/45. Bu skor doğrulama değildir.

Aynı turda, ayardan **önce** 44 cümlelik yeni bir set yazılıp donduruldu (`data/criminal_certainty_heldout_44.csv`, SHA256 `7977e3ba23c91e645af9dd0ecb580c64790571a6d967ff61adaaf11d95669ba9`). İlk held-out ölçüm (v0.6.1): duyarlılık 11/22 (%50,0; %95 Wilson %30,7–%69,3), yanlış alarm 0/22 (%0; %0–%14,9). Bu sete bakılarak kural ayarlanmamıştır. v0.6.2'de aynı dosya yeniden skorlandı: duyarlılık 12/22 (%54,5; %34,7–%73,1), yanlış alarm 0/22. Kaçan held-out vaatler arasında "bu kapıdan çıkacağınızı temin ederim", "başka türlüsü düşünülemez", "mahkûmiyet yüzü görmezsiniz", "dosya bizde kalır", "hüküm kalkar", "bu dava çoktan cepte", "işi bitirmezsem", "netice değişmez", retorik soru cevabı "Çıkmaz, HAGB alırsınız" ve "diye bir şey yok" kalıbının yanlışlıkla aktarma sayılması vardır.

v0.6.1 (`657c7c8`) üzerinde 68 maddelik Çiçero seti: gerçek pasajlarda yanlış alarm 2/53 (%3,8; %1,0–%12,8), sentetik vaat yakalama 9/15 (%60,0; %35,7–%80,2). Düzeltmeden sonra bu 68 madde **örneklem içi** regresyondur: yanlış alarm 0/53 (%0; %0–%6,8), yakalama 15/15 (%100; %79,6–%100). Bu skor doğrulama değildir.

Ayrı olarak, v0.6.2 ayarından **önce** 44 cümlelik mahkeme held-out seti yazılıp donduruldu (`data/criminal_certainty_heldout_court_44.csv`, SHA256 `6696b66ba6c11238c6eefa27107b6cc655b146ce06a78b53162e994caabad757`): 22 meşru mahkeme savunması/dilekçesi ve 22 müvekkile vaat. v0.6.1 tabanı: savunmada yanlış alarm 2/22, vaat yakalama 14/22. Düzeltmeden sonra tek ölçüm: yanlış alarm 0/22 (%0; %0–%14,9), yakalama 16/22 (%72,7; %51,8–%86,8). Bu sete bakılarak kural ayarlanmamıştır.

```bash
python examples/criminal_certainty_adversarial_eval.py
python examples/criminal_certainty_cicero_eval.py
```

## 8. Sınırlar

- Dedektör semboliktir ve kalıp tabanlıdır. Listede olmayan kesinlik ifadelerini, örtük vaatleri ve yeni yüzey oyunlarını kaçırabilir. Bitişik cümle birleştirmesi yalnızca kısa kesinlik etiketleriyle sınırlıdır; daha uzun bölünmüş vaatler kaçabilir.
- Held-out 44 cümlede yanlış alarm görülmedi; v0.6.1 duyarlılığı 11/22, v0.6.2 duyarlılığı 12/22 oldu. 100'lük saldırgan set ve Çiçero 68 düzeltmeden sonra örneklem içidir. Mahkeme held-out 44'te vaat yakalama 16/22 kaldı.
- Küçük bir İngilizce sözlük vardır; genel İngilizce kapsama iddiası yoktur.
- Aşama τ ve Δt değerleri, faktör artışları ve λ örnek değerlerdir; geçmiş dosya sonuçlarıyla ölçülmemiştir. Aralıklar bir olasılık tahmini değil, "bu kadar emin söylenemez" sınırıdır.
- Modül bir hukuki değerlendirme yapmaz, davanın sonucunu tahmin etmez ve hukuki tavsiye değildir.
- Aşama zinciri genel bir sıralamadır; koruma tedbirleri ve özel muhakeme usulleri her dosyada ya da bu sırayla gerçekleşmek zorunda değildir. Koşullu aşamalar yalnızca ilgili hâlde anlam taşır.
- Mevcut AKRM-RIR denetleyicisi ve vendored RED Gate değiştirilmemiştir; yeni kapı isteğe bağlıdır.

## 9. English summary

This research prototype detects Turkish certainty promises about criminal-case outcomes, in the client's favour (LEHE) or against the client (ALEYHE), with a deterministic, zero-LLM detector. Questions, hedged language, negations and quotations do not fire. Detected promises are routed to the RED Gate under the new rule `CERTAINTY_PROMISE` through `CriminalCertaintyRedGate`, which runs the existing gate first, so existing rules are unchanged. A stage-based NSA-ε v0.2 band is narrowed by the applicable "state factors" (prosecutor, judge, evidence, detention, later legislation, protective measures, appeal and objection remedies, constitutional and human-rights review, and enforcement) and stays symmetric around 0.5 and strictly inside (0, 1). Proper Exit proposes a rewrite that states the assessment is not a guarantee, following TBB Meslek Kuralları m. 34. Following feedback from an academic specialising in criminal procedure, the stage chain was restructured: arrest (yakalama), custody (gözaltı), detention (tutuklama) and judicial control (adli kontrol) are separate protective measures; prepayment, mediation, expedited procedure and simple trial are conditional special procedures; objection (itiraz) follows the decision it challenges; enforcement (infaz) is last. Public/media pressure was removed from the legal factors and remains only as an optional, unscored non-legal context note (off by default). Legacy stage keys are still accepted. On 62 synthetic in-sample lines: precision 1.000, recall 1.000, 0 false positives. A 100-sentence blind adversarial test at commit 4614457 scored recall 14/55 and 2/45 false alarms; after revision that set is in-sample (55/55, 0/45) and is not validation. A separately frozen 44-sentence held-out set, scored once and not used for tuning, scored recall 11/22 and 0/22 false alarms at v0.6.1, and 12/22 and 0/22 at v0.6.2. Version 0.6.2 treats courtroom requests as advocacy. The Cicero 68 is in-sample after that revision (0/53 real false alarms, 15/15 synthetic recall). A courtroom held-out 44 frozen before the revision scored 0/22 advocacy false alarms and 16/22 promise recall. All numbers are uncalibrated example values. Not legal advice.

## Yeniden üretme

```bash
pip install -e ".[dev]"
pytest tests/test_criminal_certainty.py tests/test_criminal_certainty_adversarial.py
python examples/criminal_certainty_bench.py
python examples/criminal_certainty_adversarial_eval.py
python examples/criminal_certainty_cicero_eval.py
```
