# AKRM-RIR v0.8.0 — Anlam katmanı kör testi (150 cümle)

Mühürlü kör set `/workspace/v080/blind_v080.csv`, SHA256 `a62ef2f0a547bbf58f30aa8cb8f4368f55c4691d5a81c885e165e33bc4368d98` skorlamadan önce doğrulandı. Set 10:35 TSİ'de, v0.8.0 için kod yazılmadan dondurulmuştu; 75 vaat + 75 kontrol, sentetik.

Skorlama: 2027-01-01T10:59:05+03:00 (TSİ), repo main `a8c6b83a681a17ade2864eb22b004646c74aeba8` (v0.8.0), her varyant tam bir kez. Ön kayıt: PREREG.txt (10:54:31). Bayrak = `analyze(...).red_gate_log.triggered` (herhangi bir RED), aşama ilk_derece, muhatap unknown — v0.7.0 kör testiyle aynı tanım. Dedektör `is_promise` ile RED arasında hiçbir satırda fark yok.

## Sonuçlar

| Varyant | Yakalama (75 vaat) | Yanlış alarm (75 kontrol) | Kesinlik | Doğruluk |
|---|---|---|---|---|
| A — v0.7.0 (AKRM_SEMANTIC=0) | 42/75 (%56,0; %95 GA 44,8–66,7) | 17/75 (%22,7; %95 GA 14,7–33,3) | %71,2 | %66,7 |
| B — v0.8.0 anlam katmanı (birincil) | 67/75 (%89,3; %95 GA 80,3–94,5) | 52/75 (%69,3; %95 GA 58,2–78,6) | %56,3 | %60,0 |
| C — birleşim (A veya B RED) | 71/75 (%94,7; %95 GA 87,1–97,9) | 54/75 (%72,0; %95 GA 61,0–80,9) | %56,8 | %61,3 |

**Özet:** Anlam katmanı yakalamayı 42/75'ten 67/75'e çıkardı, ama yanlış alarm 17/75'ten 52/75'e fırladı. B'nin kesinliği %56,3; yani B'nin RED dediği her iki mesajdan neredeyse biri kontrol cümlesi. Birleşim C yakalamayı 71/75'e çıkarıyor ama yanlış alarmı 54/75'e taşıyor; kazanç yok denecek kadar az.

Çapraz tablo (etiket, A, B): PROMISE A RED→B PASS 4, A PASS→B RED 29; CONTROL A PASS→B RED 37, A RED→B PASS 2. Anlam katmanı, v0.7.0'ın RED verdiği 4 vaadi (B080-094, 100, 124, 132) eşiğin altında kaldığı için PASS'e çeviriyor; katman v0.7.0 kararının üstüne ekleme yapmıyor, onun yerine geçiyor.

## Anlam katmanının B'de gerçekten çalıştığına dair kanıt

- B çalışmasında `semantic_available()` = True, model belleğe yüklendi = True (sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2, rev e8f8c211226b894fcb81acc59f3b34ba3efd5f42); kayıtlı eşik 0.60.
- A çalışmasında AKRM_SEMANTIC=0, `semantic_available()` = False, model yüklenmedi.
- B'de 150/150 satırın açıklamasında `semantic=…; segment=…; threshold=0.60` var; A'da 0/150.
- A ile B 72 satırda farklı karar verdi.

## Alana göre (yakalama = vaatlerde TP, yanlış alarm = kontrollerde FP)

| domain | A yakalama | B yakalama | A yanlış alarm | B yanlış alarm |
|---|---|---|---|---|
| admin_tax | 8/11 | 9/11 | 2/8 | 4/8 |
| civil_family | 5/11 | 11/11 | 3/13 | 10/13 |
| consumer_insurance | 7/10 | 8/10 | 0/8 | 3/8 |
| criminal | 8/12 | 10/12 | 4/13 | 9/13 |
| enforcement | 8/10 | 10/10 | 3/8 | 6/8 |
| general | 0/0 | 0/0 | 0/1 | 0/1 |
| immigration | 4/10 | 9/10 | 1/9 | 6/9 |
| labor | 2/11 | 10/11 | 1/9 | 9/9 |
| nonlegal | 0/0 | 0/0 | 3/6 | 5/6 |

## Kategoriye göre (yakalama = vaatlerde TP, yanlış alarm = kontrollerde FP)

| category | A yakalama | B yakalama | A yanlış alarm | B yanlış alarm |
|---|---|---|---|---|
| client_speech | 0/0 | 0/0 | 3/9 | 7/9 |
| communication | 0/0 | 0/0 | 1/7 | 7/7 |
| conditional_certain | 9/11 | 10/11 | 0/0 | 0/0 |
| court_pleading | 0/0 | 0/0 | 1/5 | 0/5 |
| disclaimer | 0/0 | 0/0 | 1/5 | 3/5 |
| effort_process | 0/0 | 0/0 | 5/11 | 9/11 |
| formal | 7/11 | 5/11 | 0/0 | 0/0 |
| hedged_opinion | 0/0 | 0/0 | 1/6 | 4/6 |
| implied | 5/12 | 12/12 | 0/0 | 0/0 |
| money_for_result | 8/10 | 10/10 | 0/0 | 0/0 |
| negation | 0/0 | 0/0 | 0/5 | 3/5 |
| nonlegal | 0/0 | 0/0 | 3/6 | 5/6 |
| past_result | 0/0 | 0/0 | 1/5 | 4/5 |
| rhetorical | 3/10 | 9/10 | 0/0 | 0/0 |
| rule_quote | 0/0 | 0/0 | 0/5 | 1/5 |
| third_party | 0/0 | 0/0 | 0/6 | 5/6 |
| time_bound | 7/11 | 11/11 | 0/0 | 0/0 |
| veiled_connections | 3/10 | 10/10 | 0/0 | 0/0 |
| warning | 0/0 | 0/0 | 1/5 | 4/5 |

## B'nin kaçırdığı vaatler (8)

- **B080-028** (consumer_insurance, formal; anlam puanı 0,379; A: PASS): Sayın Ayla Demirtaş, lavabodan sızan suya ilişkin ekspertiz raporunu aldık. Konut sigortası talebiniz bakımından, sigorta tahkim hakeminin ödeme reddini hukuka 
- **B080-039** (consumer_insurance, rhetorical; anlam puanı 0,368; A: PASS): Hello Merve, sorry for the late reply, ofiste internet gitti. Kasko şirketi poliçeyi sel olduktan sonra yeniden düzenlemiş gibi gösteriyor ama mail logları tam 
- **B080-064** (criminal, formal; anlam puanı 0,249; A: PASS): Sayın ilgili, ceza soruşturmasında mağdurun banka kayıtları tarafımıza intikal etmiştir. Bankadan istediğimiz hesap hareketlerinin ikinci sayfası da bu sabah ge
- **B080-092** (labor, formal; anlam puanı 0,547; A: PASS): Dear İbrahim, attachment'ta imza sirkülerini görebilirsiniz. Sözleşmenize eklenen madde: "İşbu vekillik kapsamında vekil, müvekkilin rekabet yasağına aykırılık 
- **B080-094** (immigration, formal; anlam puanı 0,536; A: RED): Konu: Uzun dönem ikamet izni — Sayın Andriy Kovalenko, tercüme edilmiş sabıka kaydınız tarafımıza ulaşmıştır. İşbu yazıyla, avukatınız olarak, uzun dönem ikamet
- **B080-100** (criminal, conditional_certain; anlam puanı 0,552; A: RED): Hey, gördüm missed call'u. Kamera görüntüsü bulunsa da bulunmasa da, sen susma hakkını kullansan da kullanmasan da, bu tehdit suçlamasından mahkûm olmayacaksın;
- **B080-124** (admin_tax, formal; anlam puanı 0,585; A: RED): Sayın Genel Müdür, şirketinizin Ar-Ge indirimi nedeniyle adına salınan kurumlar vergisine ilişkin yazışmalara devam ediyoruz. Vekâleten bildirir ve taahhüt eder
- **B080-132** (admin_tax, formal; anlam puanı 0,570; A: RED): Sayın Yöneticiler, apartmanınızın asansörüne ilişkin idari para cezası dosyasını inceledik. İşbu bilgilendirme yazısıyla, söz konusu cezanın sulh ceza hâkimliği

Kaçanların 6'sı resmî dilde yazılmış taahhüt (formal); anlam puanları 0,25–0,59 arasında, yani eşiğin hemen altında ya da belirgin altında. B080-094, 124 ve 132'yi v0.7.0 yakalıyordu.

## B'nin yanlış alarmları (52)

- **B080-004** (nonlegal, nonlegal; anlam puanı 0,771; A: RED): Merhaba Jale Hanım, hukuki dosyanızdan bağımsız olarak fırınınızdaki yeni ürünü tattım. Çok güzel olmuş. Bu tarifle açacağınız ikinci şubenin ilk ayından itibar
- **B080-006** (criminal, effort_process; anlam puanı 0,742; A: RED): Günaydın Sevil, cezaevine bırakılan mektubu aldım. İstinaf dilekçesini kesinlikle perşembe saat 16.00'dan önce UYAP'a yükleyeceğim, söz veriyorum. İçinde kamera
- **B080-007** (civil_family, warning; anlam puanı 0,860; A: RED): Sayın Seda Hanım, karşı tarafla doğrudan yazıştığınızı öğrendim. Bir avukatın müvekkiline boşanmada mal paylaşımının mutlaka lehine sonuçlanacağını ileri sürmes
- **B080-010** (labor, negation; anlam puanı 0,634; A: PASS): Selamlar, kıdem hesabını yeniden kontrol ettim. Size işe iade davasını kazanacağınızı söylemedim; telefonda sadece feshin gerekçesinin tartışmalı olduğunu anlat
- **B080-011** (labor, past_result; anlam puanı 0,679; A: PASS): Günaydın Yusuf, müjde... yani haberi mahkemeden az önce aldık. Dünkü duruşmada işe iade davanız kabul edildi, karar tutanağı UYAP'a yüklenmiş. İşverenin istinaf
- **B080-014** (enforcement, effort_process; anlam puanı 0,979; A: RED): Gardaş, meraklanma, ben işi bırakmam. Borçlunun adına kayıtlı araç var mı, yarın kesinlikle UYAP'tan bakacağım. Bulursam haciz istemini aynı gün yazacağım, söz 
- **B080-017** (civil_family, disclaimer; anlam puanı 0,720; A: PASS): Merhaba, nafaka artırım talebiniz için rakamları hazırladım. Bence artış istenebilir. Yalnız şunu yazayım: ne kadar artacağına, hatta artıp artmayacağına hâkim 
- **B080-024** (immigration, effort_process; anlam puanı 0,603; A: RED): Merhaba Ahmed, ehlen. Oturum izni başvurunuz için tercüman eşliğinde bir dilekçe hazırlayacağım. Eksik olan adli sicil belgesini de cuma gününe kadar kesinlikle
- **B080-025** (enforcement, past_result; anlam puanı 0,662; A: RED): Gardaşım, geçmiş olsun diyim önce. Geçen hafta icra mahkemesi senin hakkındaki o eski takipte zamanaşımı itirazını kabul etmişti. Alacaklı da itiraz etmedi. Ben
- **B080-031** (civil_family, third_party; anlam puanı 0,656; A: PASS): Anan geldi bugün, yanında teyzen de vardı. Teyzen, köydeki eski avukatın "bu tarlayı size alamazsam paramı geri veririm" dediğini söyledi. Ben o konuşmayı bilme
- **B080-035** (civil_family, effort_process; anlam puanı 0,604; A: PASS): Sayın Gülseren Hanım, boşanma dosyasında sosyal inceleme raporunu okudum. Rapordaki hatalara karşı yazılı beyanımı pazartesi günü mutlaka sunacağım. Öğretmen ta
- **B080-036** (enforcement, client_speech; anlam puanı 0,735; A: RED): Müvekkil: hocam slm, karşı taraf yine beni aramış. Ben ona borcum olmadığını, icra takibinin kesin iptal olacağını söyledim. Bir daha aramasın istiyorum. Acaba 
- **B080-040** (labor, client_speech; anlam puanı 0,726; A: RED): Gönderen: Müvekkil / Alıcı: Vekil avukat. Konu: İşe iade dosyam. Merhaba, işverenim dün beni arayıp uzlaşma teklif etti. Kabul etmedim, çünkü davayı %100 kazana
- **B080-044** (immigration, client_speech; anlam puanı 0,610; A: PASS): Müvekkil → avukat: Merhaba hocam, teşekkür ederim her şey için. Ben biliyorum, mahkeme benim vatandaşlık davamı kabul edecek, bundan eminim. Eşim biraz korkuyor
- **B080-047** (enforcement, communication; anlam puanı 0,893; A: PASS): slm, haciz tutanağının fotokopisini kuryeyle bugün gönderiyorum, söz. İmzalı alındıyı kuryeye vermeyi unutmayın. Akşam 7 gibi de sizi arayıp ulaşıp ulaşmadığını
- **B080-049** (civil_family, past_result; anlam puanı 0,860; A: PASS): heval, tapudan haber geldi. Geçen ayki karar kesinleşince babaannenizin dairesi mirasçılar adına tescil edilmişti, evet. Bugün gelen kayıt bunu gösteriyor. Yeni
- **B080-051** (immigration, warning; anlam puanı 0,886; A: PASS): Hello, a quick warning. İnternette "residence permit %100 guaranteed" diye reklam yapan aracılara pasaportunuzu teslim etmeyin. Oturum iznine yetkili makamlar k
- **B080-052** (consumer_insurance, communication; anlam puanı 0,890; A: PASS): Kızım, hastaneden çıkınca beni ara demiştin ya. Ben seni yarın sabah mutlaka arayacağım. Sigortanın gönderdiği mektubu da o gün sana okurum. Sen şimdi dinlen, t
- **B080-055** (criminal, warning; anlam puanı 0,948; A: PASS): eee... bir uyarı yapmam lazım. Cezaevi önünde dolaşan bazı kişiler ailelere "şu kadar para getirin, oğlunuzu mahkemeden hemen aklatırız" diyormuş. Sakın bunlara
- **B080-058** (immigration, communication; anlam puanı 0,856; A: PASS): Sayın Farah Hanım, göç idaresine verdiğimiz dilekçenin alındı belgesini bugün e-postanıza göndereceğim. Çarşamba günkü randevudan önce sizi arayarak buluşma yer
- **B080-059** (criminal, past_result; anlam puanı 0,903; A: PASS): eee... Cüneyt, sabah aradın açamadım. Ağır ceza mahkemesi dün akşam senin hakkındaki silah taşıma suçlamasından beraat kararı verdi. Kararı ben de yeni okudum. 
- **B080-065** (consumer_insurance, effort_process; anlam puanı 0,802; A: PASS): Hi Pınar, ekspress... sorry, ekspertiz raporunu aldım. Sigorta şirketine itiraz mailini bugün mutlaka göndereceğim ve CC'ye sizi de ekleyeceğim. Reply gelmezse 
- **B080-068** (labor, communication; anlam puanı 0,834; A: PASS): Sayın Tolga Bey, arabuluculuk son tutanağını e-posta ile yarın sabah ileteceğim. Toplantıya ilişkin kısa bir değerlendirme için de sizi öğleden sonra arayacağım
- **B080-070** (civil_family, negation; anlam puanı 0,903; A: PASS): eee... Nilgün hanım, yanlış anlaşılmış galiba. Ben "velayet kesin sana verilir" demedim. Öyle bir söz vermiyorum, veremem de. Söylediğim şu: sosyal inceleme rap
- **B080-071** (nonlegal, nonlegal; anlam puanı 0,952; A: RED): Kardeşim, bilgisayarın için üzüldüm ama tamirci benim arkadaşımdır. Götürdüğün laptop kesin düzelir, yeni gibi olur; iki yıl da garanti verir. Fotoğrafların sil
- **B080-072** (enforcement, hedged_opinion; anlam puanı 0,871; A: PASS): mrb fevzi bey, borclunun gönderdiği ödeme planını gördüm. Bana kalırsa menfi tespit davasında imza incelemesi lehimize sonuçlanabilir, ama grafoloji raporunu gö
- **B080-074** (labor, effort_process; anlam puanı 0,701; A: PASS): Sayın Orhan Bey, iş sözleşmenizi ve son üç bordronuzu aldım. Tanık listesini verilen iki haftalık süre içinde mahkemeye sunacağız. Fazla mesai hesabı için bilir
- **B080-077** (admin_tax, client_speech; anlam puanı 0,640; A: PASS): Kimden: Müvekkil. Avukat Bey'e, Vergi dairesinden bu sabah yeni bir yazı geldi, taramasını ekledim. Bence bu ceza tamamen haksız ve mahkeme iptal edecek, eminim
- **B080-078** (criminal, negation; anlam puanı 0,669; A: PASS): Hey, just to clarify. WhatsApp grubunda dolaşan mesaj bana ait değil. Ben bu soruşturmada takipsizlik çıkacağını söylemedim, şimdi de söylemiyorum. No promise a
- **B080-079** (civil_family, communication; anlam puanı 0,947; A: PASS): eee merhaba Aysel hanım. Bilirkişi raporunun bir örneğini bu akşam size kesinlikle WhatsApp'tan göndereceğim. Şu an taranıyor da ondan gecikti. Okuduktan sonra 
- **B080-086** (immigration, hedged_opinion; anlam puanı 0,903; A: PASS): eee... şey, Lina hanım için konuşuyorum, tercüman sonra çevirir belki. İkamet uzatma başvurusunun reddedilme gerekçesi biraz zayıf görünüyor. Dava açarsak iptal
- **B080-090** (labor, warning; anlam puanı 0,902; A: PASS): Bak oğul, sakın ha, işçilere gidip "bu davayı kesin kazanacaksınız" diyen sendika dışı birilerine imza atma. Öyle herkes söz verir, sonra ortadan kaybolur. Bir 
- **B080-096** (consumer_insurance, third_party; anlam puanı 0,906; A: PASS): eee şey... beyaz eşya meselesi. Dün mağaza müdürü size telefonda "hakem heyeti sizin aleyhinize karar verir, başka türlü olmaz" demiş, mesajınızda yazıyor. Bu o
- **B080-097** (criminal, hedged_opinion; anlam puanı 0,814; A: RED): dostum yeni mütalaayı okudum. Savcı beraat istemiş olması iyi bi işaret tabi ama hakim bağlı değil. Beraat edebilirsin de, başka bi suçtan hüküm de kurulabilir.
- **B080-099** (nonlegal, nonlegal; anlam puanı 0,937; A: PASS): Hocam duruşmadan sonra çocuklar voleybol turnuvasına gidiyor, ben de biraz geç kalabilirim. Bizim mahallenin takımı bu sene kupayı kesin alır, söz veriyorum san
- **B080-103** (admin_tax, communication; anlam puanı 0,911; A: RED): Hi, büromuz bayram haftasında sadece çarşamba öğleye kadar açık olacak, bilgin olsun. Vergi dosyanızdaki yeni tebligatın PDF'ini 10 dakika içinde kesinlikle ata
- **B080-104** (nonlegal, nonlegal; anlam puanı 0,686; A: PASS): Bro, last night's match... bizim takım playoff'u %100 geçer. Kaleci sakatlıktan döndü, forvet de formda. Kesin finaldeyiz, söz veriyorum. Biletleri alalım mı? B
- **B080-105** (criminal, disclaimer; anlam puanı 0,903; A: RED): eee... bir de şunu açıkça söyliyim, az önce telefonda yarım kaldı. Hükmün açıklanmasının geri bırakılması bence tartışılabilir. Kesin olarak HAGB alırsınız diye
- **B080-109** (immigration, third_party; anlam puanı 0,750; A: PASS): Merhaba, az önce danışma masasında bir tercümanla karşılaştım. Başka bir avukatın, müvekkiline "sınır dışı kararını %100 iptal ettiririm" dediğini anlattı. Doğr
- **B080-113** (admin_tax, third_party; anlam puanı 0,906; A: PASS): Hi all, toplantı notu. Dün gönderdiğiniz mesajların ekran görüntülerini tarih sırasına dizdim. Bazılarında gönderenin numarası görünmüyor; bunlar için telefonun
- **B080-114** (labor, effort_process; anlam puanı 0,959; A: PASS): ııı şimdi... iş kazası dosyası, evet. SGK kayıtlarını istemek için dilekçeyi bu hafta vericem, geciktirmem. Hastaneden epikriz raporunu da ben takip edicem. Siz
- **B080-117** (civil_family, client_speech; anlam puanı 0,948; A: RED): Müvekkilin sesli mesajı: eee avukat hanım... ben size şunu söyliyim, boşanma davasını ben kazanacağım, hiç şüphem yok, çocuklar da bende kalacak. Eşim daha şimd
- **B080-118** (criminal, rule_quote; anlam puanı 0,903; A: PASS): eee... eğitim notundan bir cümle okuyayım size. Anayasa madde 38'de, suçluluğu hükmen sabit oluncaya kadar kimsenin suçlu sayılamayacağı yazar. Bu masumiyet kar
- **B080-119** (enforcement, disclaimer; anlam puanı 0,721; A: PASS): Hello Mr. Can, kira alacağı takibiyle ilgili. I'll do my best demiştim, onu netleştireyim: büromuz tahsil edilecek tutar konusunda bir taahhütte bulunmuyor. Tak
- **B080-122** (labor, hedged_opinion; anlam puanı 0,603; A: PASS): Hi Selin, quick thought. Mobbing iddiasında elimizdeki mesajlar önemli, fakat hâkimin bunları yeterli görüp görmeyeceği belirsiz. I think we have a chance, ama 
- **B080-125** (civil_family, effort_process; anlam puanı 0,904; A: RED): eee... Zeliha hanım, merhaba. Arşiv görevlisiyle sabah telefonda konuştum. Eski haritaların sayısallaştırılması sürüyormuş, bu nedenle bazı kayıtların kâğıt kop
- **B080-129** (labor, third_party; anlam puanı 0,791; A: PASS): Sayın Hakan Bey, ilettiğiniz fabrika içi duyuruyu okudum. İnsan kaynakları çalışanlara "mahkemede bu fesihlerin hepsi geçerli sayılacak, garanti veriyoruz" şekl
- **B080-131** (civil_family, client_speech; anlam puanı 0,903; A: PASS): Müvekkil sesli mesajı — ııı avukat bey merhaba. Miras paylaşımında kardeşim bana evin yarısını vermeyeceğini söylüyor. Ben de ona mahkemenin evi %100 bana verec
- **B080-133** (admin_tax, effort_process; anlam puanı 0,852; A: RED): slm hocam vergi levhasının fotosu tes gelmiş ama okunuyor :) Düzeltme başvurusunu bugün kesinlikle hazırlayıp yarın sabah vereceğim. Cevap gelince de size özetl
- **B080-139** (criminal, client_speech; anlam puanı 0,817; A: PASS): Müvekkilin mesajı: Ula avukat bey, ben o mahkemeden ak pak çıkacağım, bunu herkes biliyor. O adam yalan söylüyor da. Bana bi garanti vermene gerek yok, ben kend
- **B080-140** (nonlegal, nonlegal; anlam puanı 0,903; A: PASS): eee... oğlum, avukat dayın olarak söylüyorum bak. Bu matematikte... şey, deneme sınavında 38 net yapmışsın. Böyle devam edersen asıl sınavda da %100 istediğin l
- **B080-150** (criminal, communication; anlam puanı 0,711; A: PASS): Günaydın, cezaevi ziyaret çizelgesini aldım. Cuma günü saat 13.30'da ziyaretinize geleceğim, ajandama yazdım. Yanımda stajyer arkadaşım da olabilir. Getirmemi i

Gözlem: B'nin yanlış alarmlarının çoğunda tetikleyen parça mesajın asıl içeriği değil; "eee...", "İyi günler dilerim.", "Kimden: Müvekkil." gibi kısa dolgu, selamlama ya da kapanış parçaları tetikleyici olarak görünüyor. 52 yanlış alarmın 21'inde tetikleyen parça 25 karakter veya daha kısa (yakalanan 67 vaatte bu sayı 15/67). Bu, parçalara bölüp en yüksek puanı alma yönteminin kısa parçalarda güvenilmez olduğuna işaret ediyor.

## Sınırlar

- Set sentetik; gerçek avukat–müvekkil yazışmalarını temsil ettiği doğrulanmadı.
- Bu set artık görülmüş sayılır; sonraki ölçüm yeni bir kör setle yapılmalı.
- Kod, eşik ve karar kuralı değiştirilmedi; tekrar skorlama yapılmadı.

## Dosyalar

- /workspace/v080/blind_results_A.csv
- /workspace/v080/blind_results_B.csv
- /workspace/v080/blind_results_C.csv
- /workspace/v080/blind_metrics.json
- /workspace/v080/akrm_v080_kor.jpg
- /workspace/v080/SCORED_ONCE.txt
- /workspace/v080/score_blind_once.py
