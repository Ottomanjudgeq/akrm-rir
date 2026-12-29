# NSA-ε · Mühürlenemez İddia

**İnsan anlık aklının zamansal ataması: jeopolitik iddialar için ufka bağlı güven sınırları**

Av. Enes Akın (@NSA_TCRM) · 29 Aralık 2026 · *Kavramsal öneri · v0.2*

---

## 1. Özet

Bu not, jeopolitik analizde atıf yapılabilecek bir katsayı önerir: **NSA-ε** (Non-Sealable Assertion, *Mühürlenemez İddia*). Önerinin çekirdek ifadesi şudur: **hiçbir jeopolitik iddia kesin olarak mühürlenemez.** $t_0$ anında, $\Delta t$ ufku hakkında ileri sürülen bir $A$ iddiasının güven derecesi $\mu(A)$, ufkun belirlediği bir aralığın içinde kalır:

$$\varepsilon_{NSA}(\Delta t)\;\leq\;\mu(A)\;\leq\;\mu_{max}(\Delta t)\;=\;1-\varepsilon_{NSA}(\Delta t),\qquad 0<\varepsilon_{NSA}(\Delta t)<\tfrac12$$

Burada $\varepsilon_{NSA}(\Delta t)$, insan aklının o ufuktaki değerlendirmesine düşen kaçınılmaz **kesinlik açığı**dır. Açık, ufuk sıfır olsa bile sıfırlanmaz; ufuk uzadıkça büyür. Kısıt, iddiayı ve onun olumsuzunu simetrik olarak sınırlar. Ufuk sonsuza giderken iki sınır da, iki seçenekli bir iddiada tam belirsizliği temsil eden $1/2$ değerine yaklaşır. Bu fikir, AKRM mantık makinesinin Z3 ile ispatlanmış **$0<\mu<1$** özelliğinin (mühürlü çıktı hiçbir zaman mutlak değildir) dünyaya, yani jeopolitik yargıya bakan yüzüdür.

> **Durum: kavramsal öneri (v0.2).** NSA-ε şimdilik bir **katsayıdır**, sabit değildir. Bu nottaki parametreler (ε₀ = 0,05; τ = 12 / 36 / 120 ay) kalibre edilmemiş örnek değerlerdir. Bu öneri mevcut AKRM-RIR koduna uygulanmamıştır.
>
> **Dosyalar:** [PDF tanım notu (5 sayfa)](NSA_epsilon_tanim_notu_v02.pdf) · [Kavram diyagramı](NSA_epsilon_kavram_diyagrami.png) · [Zaman eğrisi](NSA_epsilon_zaman_egrisi.png)

**Dürüstlük notu:** NSA-ε bugün bir *sabit* değil, bir *katsayı* önerisidir. Planck sabiti gibi bir sabit sayılabilmesi için geçmiş tahminler üzerinde ölçülmesi ve farklı alanlarda kararlı çıkması gerekir. Bu nottaki bütün sayısal değerler **örnek değerlerdir**.

## 2. Motivasyon

Jeopolitik yorumların önemli bir kısmı, geleceğe ya da eksik gözlenen olaylara dair iddiaları kesin bir dille kurar: "kesinlikle olacak", "şüphesiz", "%100". Oysa bir iddianın güvenilirliği yalnızca kanıta değil, **zaman ufkuna** da bağlıdır. Bugün olan bir olay hakkında bile kaynakların eksikliği, tarafların bilgi saklaması ve yorum farkı bir belirsizlik bırakır; bir yıl, beş yıl sonrası için bu belirsizlik büyür.

Sorun, bu belirsizliğin çoğu zaman metinde görünmemesidir. Okur, bir iddianın ne kadar emin söylendiğini ve bu eminliğin ufka göre makul olup olmadığını anlayamaz. NSA-ε, bu görünmeyen payı **tek bir sayıyla ve ufkuyla birlikte** kayda geçirmeyi önerir: "Bu iddia şu ufuk için, en fazla şu güvenle ileri sürülebilir."

İlham: @matheorems'in paylaştığı bir görsel, 1'den 6'ya saymak gibi basit bir kuralın çiçek biçiminde karmaşık şekiller üretebildiğini gösteriyordu (Betts'in diyagramlarını aktaran Cook, *Geometrical Psychology*, 1887). Basit bir kural, karmaşık bir alanı düzenleyebilir. NSA-ε aynı ruhtadır: tek bir sınır kuralıyla, jeopolitik dildeki aşırı kesinlik iddiasını terbiye etmek.

## 3. Tanım ve formül

**Tanım (NSA-ε).** $t_0$ anında ileri sürülen ve $t_0+\Delta t$ ufkuna ilişkin, gerçekleşebilecek ya da gerçekleşmeyecek bir jeopolitik iddia $A$ için, güven derecesi $\mu(A)\in(0,1)$ aşağıdaki aralıkta kalır:

$$\mu_{min}(\Delta t)=\varepsilon_{NSA}(\Delta t)\;\leq\;\mu(A)\;\leq\;\mu_{max}(\Delta t)\;=\;1-\varepsilon_{NSA}(\Delta t)$$

- $\mu(A)$: iddianın doğru olduğuna duyulan güven derecesi (beyan edilen ya da AKRM tarafından tahmin edilen). $1/2$ kararsızlığı, $1$'e yakın değerler iddianın doğruluğuna, $0$'a yakın değerler yanlışlığına duyulan güçlü güveni gösterir.
- $\Delta t$: iddianın ufku; iddia anı $t_0$ ile iddianın hakkında konuştuğu zaman arasındaki süre, $\Delta t\geq 0$.
- $\varepsilon_{NSA}(\Delta t)$: ufka bağlı kesinlik açığı, $0<\varepsilon<1/2$.
- $\mu_{min}(\Delta t)$ ve $\mu_{max}(\Delta t)$: o ufukta izin verilen en düşük ve en yüksek güven.

Sınır aşıldığında iddia "yanlış" ilan edilmez; yalnızca **o kadar emin söylenemez** kabul edilir ve güven en yakın sınıra çekilir:

$$\mu\;\leftarrow\;\min\Big(\mu_{max}(\Delta t),\;\max\big(\mu(A),\,\mu_{min}(\Delta t)\big)\Big)$$

**Neden iki sınır?** Tavan $1/2$'nin altına inerse, bir A iddiasına da onun olumsuzu olan $\neg A$ iddiasına da aynı tavan uygulandığında, toplamları $1$ olan hiçbir güven çifti bulunamaz. Örneğin iki tarafın da en fazla $0{,}35$ alabilmesi, bir olayı "0,35'ten fazla olamaz" ve karşıtını da "0,35'ten fazla olamaz" diye değerlendirmeyi gerektirir. Tek yönlü bir tavan ayrıca, $\mu$ değeri çok küçük olan ve dolayısıyla iddianın yanlış olduğuna çok emin olunan beyanları sınırlamadan bırakır. Simetrik aralık bu iki sorunu da giderir: $\mu(A)=1-\mu(\neg A)$ olan tamamlayıcı bir çift için, A'nın aralıkta olması $\neg A$'nın da aralıkta olmasına eşdeğerdir.

![NSA-ε kavram diyagramı: jeopolitik iddia, zaman ufku, katsayı, simetrik güven aralığı ve AKRM kapıları](NSA_epsilon_kavram_diyagrami.png)

## 4. Zamansal atama modeli

"Zamansal atama", kesinlik açığının ufka göre belirlenmesidir. Şeffaf ve iki parametreli bir başlangıç modeli öneriyoruz, burada $0<\varepsilon_0<1/2$ ve $\tau>0$:

$$\varepsilon_{NSA}(\Delta t)\;=\;\varepsilon_0+\left(\tfrac12-\varepsilon_0\right)\left(1-e^{-\Delta t/\tau}\right)$$

Bu ifadeden μ sınırları şöyle çıkar:

$$\mu_{max}(\Delta t)\;=\;\tfrac12+\left(\tfrac12-\varepsilon_0\right)e^{-\Delta t/\tau},\qquad \mu_{min}(\Delta t)\;=\;\tfrac12-\left(\tfrac12-\varepsilon_0\right)e^{-\Delta t/\tau}$$

**Parametreler, sade Türkçeyle:**

- **$\varepsilon_0$ - anlık akıl payı (taban).** $\Delta t=0$ için, yani "şu an" hakkındaki bir iddia için bile kalan açık. $\varepsilon_{NSA}(0)=\varepsilon_0$ olduğundan, bugüne dair bir iddia $\varepsilon_0$ ile $1-\varepsilon_0$ arasında söylenebilir. İnsan aklının o andaki değerlendirmesine düşen, ortadan kaldırılamayan pay budur.
- **$\tau$ - alanın karakteristik ufku.** Aralığın ne hızla daraldığını belirler. $\tau$ küçükse (hızlı değişen krizler) aralık çabuk daralır; $\tau$ büyükse (yavaş değişen yapısal süreçler) aralık uzun süre geniş kalır. $\Delta t=\tau$ olduğunda tavanın $1/2$'ye uzaklığı, başlangıçtaki uzaklığının $1/e\approx 0{,}368$ katına iner.

**Modelin özellikleri:** $\varepsilon$ ufukla birlikte artar; $\varepsilon_0\le\varepsilon_{NSA}(\Delta t)<1/2$; dolayısıyla her sonlu ufukta $0<\mu_{min}(\Delta t)<1/2<\mu_{max}(\Delta t)<1$. Ufuk sonsuza giderken iki sınır da $1/2$'ye yaklaşır. Bu, uzak gelecekte hangi sonucun gerçekleşeceğini iki taraftan birine kesin olarak bağlamamak anlamına gelir.

**Örnek parametreler** ($\varepsilon_0=0{,}05$; ölçülmemiştir):

| Alan (örnek) | $\tau$ | $\Delta t=3$ ay | $\Delta t=12$ ay | $\Delta t=60$ ay | $\Delta t=120$ ay |
|---|---:|---:|---:|---:|---:|
| Kısa vadeli kriz | 12 ay | 0,850 | 0,666 | 0,503 | 0,50002 |
| Orta vadeli gelişme | 36 ay | 0,914 | 0,822 | 0,585 | 0,516 |
| Uzun vadeli yapısal süreç | 120 ay | 0,939 | 0,907 | 0,773 | 0,666 |

Tablodaki değerler $\mu_{max}(\Delta t)$ değerleridir; alt sınır $1-\mu_{max}$ değeridir. Örneğin kısa vadeli krizde 12 aylık ufuk için izin verilen aralık yaklaşık $0{,}334$ ile $0{,}666$ arasındadır. Aynı 12 aylık ufukta bile alanın karakterine göre tavan $0{,}67$ ile $0{,}91$ arasında değişir: "ufuk" tek başına değil, alanın hızıyla birlikte anlam kazanır.

Model bir öneridir. Üstel biçim, basitliği ve iki parametreyle yorumlanabilirliği için seçilmiştir; kalibrasyon başka bir biçimin veriye daha iyi uyduğunu gösterebilir.

![NSA-ε zaman eğrisi: örnek parametrelerle ufuk uzadıkça güven aralığının 0,5 yönünde daralması](NSA_epsilon_zaman_egrisi.png)

## 5. Planck analojisi

Planck, 1900'de kara cisim ışımasını açıklarken enerjinin sürekli değil, $h\nu$ büyüklüğünde paketler hâlinde alışveriş edildiğini öne sürdü; $h$ daha sonra **Planck sabiti** olarak yerleşti. $h$, bir bakıma "etki"nin en küçük kuantumu olarak okunabilir.

NSA-ε için önerilen benzetme şudur: **$\varepsilon_0$, insan yargısındaki en küçük kesinlik açığıdır**, yani hiçbir değerlendirmenin altına inemeyeceği bir "kesinlik açığı kuantumu". Nasıl $h$ klasik fiziğin "istediğin kadar küçük etki" varsayımına bir alt sınır koyduysa, $\varepsilon_0$ da "istediğim kadar emin olabilirim" varsayımına bir alt sınır koyar.

**Bu yalnızca bir benzetmedir.** $h$ ölçülmüş, birimi olan ve farklı deneylerde aynı değeri veren fiziksel bir sabittir. $\varepsilon_0$ ise boyutsuz bir öneri parametresidir; ölçülmemiştir ve alanlara göre değişebilir. Benzetme, kavramın sezgisini anlatmak içindir, fiziksel bir iddia değildir.

## 6. Atıf biçimi ve örnekler

Önerilen atıf etiketi, iddianın yanına ufkunu ve tavanını yazar:

> İddia: … **[NSA-ε: ε₀=0,05; τ=36 ay; Δt=12 ay; μ_max=0,82]**

Böylece okur, iddianın hangi ufuk için ve en fazla ne kadar emin söylenebileceğini tek bakışta görür. İsteğe bağlı olarak iddianın kendi güveni de eklenebilir: **[NSA-ε: …; 0,18 ≤ μ=0,60 ≤ 0,82]**.

Aşağıdaki örnekler **tamamen kurgusaldır**; gerçek bir ülke, olay ya da tahmin içermez. Değerler örnek değerlerdir.

| # | Kurgusal iddia | Alan (örnek τ) | Ufuk | μ tavanı | Atıf etiketi |
|---|---|---|---|---:|---|
| 1 | "Örnek ülke A ile örnek ülke B, önümüzdeki 12 ay içinde ticaret görüşmelerini yeniden başlatır." | Orta vadeli gelişme (τ=36 ay) | 12 ay | 0,822 | [NSA-ε: ε₀=0,05; τ=36 ay; Δt=12 ay; μ_max=0,82] |
| 2 | "Örnek bölgedeki sınır gerilimi önümüzdeki 3 ay içinde diplomatik bir ara düzenlemeyle yatışır." | Kısa vadeli kriz (τ=12 ay) | 3 ay | 0,850 | [NSA-ε: ε₀=0,05; τ=12 ay; Δt=3 ay; μ_max=0,85] |
| 3 | "Örnek ittifak, önümüzdeki 10 yıl içinde karar alma yapısını değiştirir." | Uzun vadeli yapısal süreç (τ=120 ay) | 120 ay | 0,666 | [NSA-ε: ε₀=0,05; τ=120 ay; Δt=120 ay; μ_max=0,67] |

Örnek 3'ün gösterdiği şey önemlidir: on yıllık bir yapısal iddia için güven, iddianın gerçekleşeceği yönde en fazla 0,67, gerçekleşmeyeceği yönde ise en fazla 0,67 olabilir. Yani $\mu$ yaklaşık 0,33 ile 0,67 arasında kalır. Uygun dil, iki olasılığı da açık bırakan temkinli bir dildir.

## 7. AKRM ile bağlantı

AKRM (Aşkın Kritik Reddiye Metodu) mantık makinesi, bir soruyu ya da iddiayı altı aşamada işler: Girdi → RED Gate → Fuzzy μ → Sınırlı Helikal Turlar → Proper Exit Lock → Mühürlü Çıktı. NSA-ε bu akışa **ufka bağlı bir tavan kuralı** olarak bağlanır:

- **RED Gate.** Repodaki kapı, biçimsel çelişki ve paradoksların yanında "%100 kesinlikle kanıtla" gibi mutlak kapanış taleplerini de reddeder (`ABSOLUTE_SYNTHESIS_CLOSURE` kuralı). Öneri: μ = 0 veya μ = 1 ile ileri sürülen bir jeopolitik iddia da bir mutlaklık talebi sayılsın ve aynı gerekçeyle işaretlensin. Bu, mevcut koda eklenmesi gereken bir genişletmedir; bugün uygulanmış değildir.
- **Fuzzy μ.** Makine μ değerini zaten $[0{,}01,\,0{,}99]$ aralığına sıkıştırır. NSA-ε bu genel sınırı ufka göre sıkılaştırır: $\mu \leftarrow \min\big(\mu_{max}(\Delta t),\,\max(\mu,\,\mu_{min}(\Delta t))\big)$.
- **Proper Exit ve Mühürlü Çıktı.** Z3 ispatındaki T4 teoremi (*Non-Absolute Sealed Output Invariant*), ulaşılabilir her mühürlü çıktı için $0<\mu<1$ olduğunu gösterir. NSA-ε, bu iç değişmezin dış dünyadaki karşılığıdır: makinenin kendi çıktısı mutlak olamıyorsa, makinenin değerlendirdiği jeopolitik iddia da mutlak olamaz.

Kısacası RED Gate mutlaklığı kapıda tanır, Fuzzy μ güveni derecelendirir, NSA-ε bu derecenin ufka göre sınırlarını belirler, Proper Exit ise çıktıyı mutlak olmayan bir mühürle kapatır.

## 8. Kalibrasyon planı: neden şimdilik "katsayı"?

Bir niceliğe "sabit" denebilmesi için ölçülmüş ve kararlı olması gerekir. NSA-ε için önerilen ölçüm yolu:

1. **Veri toplama.** Geçmişte, tarihi belli olan jeopolitik iddialar toplanır; her iddia için ileri sürüldüğü an $t_0$, ufku $\Delta t$, alanı ve beyan edilen ya da tahmin edilen güveni $\mu$ kaydedilir. Tahmin kayıtları (örneğin açık tahmin turnuvaları ve uzman anketleri) bu tür veri için aday kaynaklardır.
2. **Sonuç kontrolü.** Her iddianın ufku dolduğunda gerçekleşip gerçekleşmediği, önceden yazılmış ve açık ölçütlerle kodlanır.
3. **Uyum ölçümü.** Güven derecelerinin gerçekleşmelerle uyumu **Brier skoru** (Brier, 1950) ve **güvenilirlik diyagramı** ile ölçülür. Brier skoru, tahmin edilen olasılık ile gerçekleşen sonuç (1 ya da 0) arasındaki kare farkların ortalamasıdır; düşük olması daha iyi uyum demektir.
4. **Parametre kestirimi.** $\varepsilon_0$ ve $\tau$, iki yönlü sınır kuralı uygulandıktan sonraki kalibrasyonu en iyileştirecek biçimde kestirilir. Kural yalnızca iki uçtaki aşırı güvenli iddiaları $1/2$ yönüne çektiği için, etkisi özellikle yüksek veya düşük güvenli ve uzun ufuklu iddialarda görülür.
5. **Kararlılık testi.** Kestirim farklı alanlarda (kriz, diplomasi, ekonomi, yapısal süreçler), farklı dönemlerde ve farklı kaynaklarda tekrarlanır.
6. **AKRM ile bütünleştirme.** Repodaki jeopolitik denetim kaydı bu iş için başlangıç noktasıdır: `main` dalında [`docs/geopolitical_coercive_signaling_audit.md`](../geopolitical_coercive_signaling_audit.md), [`examples/run_geopolitical_audit.py`](../../examples/run_geopolitical_audit.py), [`results/geopolitical_coercive_signaling_audit.json`](../../results/geopolitical_coercive_signaling_audit.json), [`data/geopolitical_post_2026-12-28.txt`](../../data/geopolitical_post_2026-12-28.txt) ve [`tests/test_geopolitical_audit_artifact.py`](../../tests/test_geopolitical_audit_artifact.py) bulunur (aynı dosyalar `audit/geopolitical-post-akrm-eval` dalında da yer alır). Bu denetim tek bir gönderiyi iki AKRM motoru ve standart bir modelle karşılaştırır; NSA-ε için gereken tarihli iddia veri seti henüz yoktur ve ayrıca kurulmalıdır.

**Terfi kuralı:** $\varepsilon_0$, birbirinden bağımsız veri setlerinde önceden belirlenmiş dar bir bant içinde kararlı kalırsa, "NSA-ε katsayısı" → "NSA-ε sabiti" olarak anılır. Aksi hâlde alan bazında değişen bir katsayı olarak kalır; bu da kavramı geçersiz kılmaz, yalnızca kapsamını belirler.

## 9. Sınırlar

- **Ölçülmedi.** $\varepsilon_0$ ve $\tau$ için bu notta verilen değerler örnektir. Hiçbir sayı ampirik bir sonuç olarak okunmamalıdır.
- **Model biçimi varsayımdır.** Üstel düşüş bir başlangıç tercihidir; veri başka bir biçimi destekleyebilir.
- **İki sonuçlu iddialar.** $1/2$ merkezi, bir iddianın doğru ya da yanlış olduğu iki sonuçlu durumlar içindir. İkiden fazla karşılıklı dışlayan sonuç varsa, belirsizlik merkezi farklı olabilir.
- **Zamanla biriken olaylar.** "Önümüzdeki on yıl içinde en az bir kez olur" gibi birikimli iddialarda gerçekleşme olasılığı zaman penceresiyle artabilir. Bazı uzun vadeli eğilimler de güçlü kanıtlarla öngörülebilir. Böyle iddialarda bu modelin aynen uygulanması kanıta dayalı güveni gereksiz yere sınırlayabilir.
- **Denge varsayımı.** Belirsizliğin $1/2$ ile temsil edilmesi, iki sonucun başlangıçta eşit görüldüğü varsayımına dayanır. Olayın bilinen bir temel görülme sıklığı varsa bu merkez ayrıca belirlenmelidir.
- **μ bir olasılık değildir.** AKRM'deki μ epistemik bir güven derecesidir. Brier skoruyla kalibrasyon, μ'nün olasılık gibi yorumlanabildiği ölçüde anlamlıdır; bu yorum ayrıca sınanmalıdır.
- **Ufuk ve alan tanımı yoruma açıktır.** Bir iddianın ufkunu ve hangi alana ait olduğunu belirlemek her zaman kolay değildir; kodlama ölçütleri önceden yazılmalıdır.
- **Sonuçların kodlanması.** Jeopolitik olayların "gerçekleşti" sayılması tartışmalı olabilir; geriye dönük değerlendirme yanlılığı riski vardır.
- **Geçmişe ait iddialar.** $\Delta t$ burada ileriye dönük ufuk olarak kuruldu. Geçmiş olaylara dair iddialarda belirsizlik zamanla değil, kaynakların erişilebilirliğiyle değişir; bu durum için ayrı bir model gerekebilir.
- **Kötüye kullanım riski.** Bir tavan, kanıta dayalı yüksek güveni de gereksiz yere düşürebilir ya da her iddiayı belirsiz göstererek sorumluluktan kaçmaya yarayabilir. Tavan bir üst sınırdır, bir hedef değildir.
- **Analoji sınırı.** Planck benzetmesi sezgiseldir; NSA-ε fiziksel bir sabit değildir.

## 10. İsimlendirme notu

**NSA-ε = Non-Sealable Assertion (Mühürlenemez İddia).** Kısaltma aynı zamanda yazarın X kullanıcı adını (@NSA_TCRM) yankılar. Jeopolitik bağlamda "NSA" kısaltması çoğu okura önce ABD Ulusal Güvenlik Ajansı'nı (*National Security Agency*) hatırlatır; bu önerinin o kurumla hiçbir ilgisi yoktur. Karışıklığı önlemek için kavram her zaman "ε" ile birlikte, **NSA-ε** biçiminde yazılmalıdır.

## 11. Kaynaklar

1. Planck, M. (1900). "Zur Theorie des Gesetzes der Energieverteilung im Normalspectrum". *Verhandlungen der Deutschen Physikalischen Gesellschaft* 2, 237–245.
2. Planck, M. (1901). "Ueber das Gesetz der Energieverteilung im Normalspectrum". *Annalen der Physik* 309 (3), 553–563.
3. Brier, G. W. (1950). "Verification of Forecasts Expressed in Terms of Probability". *Monthly Weather Review* 78 (1), 1–3.
4. Cook, L. S. (1887). *Geometrical Psychology, or, The Science of Representation: An Abstract of the Theories and Diagrams of B. W. Betts*. London: G. Redway.
5. Akın, E. AKRM-RIR: Recursive Instability Regulation for Hallucination-Aware Language Model Inference. GitHub: https://github.com/Ottomanjudgeq/akrm-rir (jeopolitik denetim: [`docs/geopolitical_coercive_signaling_audit.md`](../geopolitical_coercive_signaling_audit.md); Z3 ispatları: [`vendor/proofs/verify_z3.py`](../../vendor/proofs/verify_z3.py)).
6. Akın, E. *AKRM-RIR: Recursive Instability Regulation for Hallucination-Aware Language Model Inference*, v1.0 teknik not ve yeniden üretilebilirlik paketi. Zenodo. https://doi.org/10.5281/zenodo.19880482

## 12. Yeniden üretim

Depo kökünden aşağıdaki komutlar bu klasördeki görselleri ve PDF'i yeniden üretir. Görseller için matplotlib, numpy ve sistemde kurulu statik Inter yazı tipleri kullanılır; Inter bulunamazsa DejaVu Sans'a geçilir. PDF için reportlab, markdown, beautifulsoup4 ve matplotlib gerekir. PDF, görseller olmadan özgün tanım notunu üretir. Animasyonu üretmek için ayrıca ffmpeg gerekir.

```bash
python docs/nsa_epsilon/src/diagram.py
python docs/nsa_epsilon/src/curve.py
python docs/nsa_epsilon/src/build_pdf.py
python docs/nsa_epsilon/src/video.py   # isteğe bağlı
```
