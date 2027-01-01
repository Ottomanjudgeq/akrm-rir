# AKRM-RIR v0.8.1 · Yeni kör test (160)

**Karar: v0.8.1 uygulamaya taşınmamalı.** Uygulama v0.7.0'da kalmalı. v0.8.1, v0.7.0'a göre daha fazla vaat yakaladı ve daha az yanlış alarm verdi; ancak yanlış alarm oranı tek bir maddeyle önceden belirlenen %20 sınırının üzerinde kaldı.

Kör set 1 Ocak 2027 saat 11:09'da (TSİ) donduruldu. Bu turda kodlama, dondurmadan birkaç dakika önce başlamıştı; geliştirici kör seti görmedi. Set sentetiktir: 80 vaat ve 80 kontrol, bunların 80'i tek cümle, 80'i çok cümledir.

- SHA256 doğrulandı: a7f661385a05a2869a7a0a330fd04ab7c0e19db7fbf230b74e9b8eaeca4d9891
- Kod: PR #30, commit ad8e6951b3d68f32cdc9e2f39dd028ba67cf47f4. Kodda ve eşiklerde değişiklik yapılmadı.
- A: AKRM_SEMANTIC=0 (v0.7.0 yedeği). B: anlam katmanı açık v0.8.1 (birincil).
- Her varyant, ön kayda uygun olarak bir kez, 11:41–11:46 (TSİ) arasında çevrimdışı skorlandı. İşaretleme: analyze(...).red_gate_log.triggered (herhangi bir RED).
- Tek/çok cümle ayrımı, dondurulan dosyadaki notes alanının yapı= değerinden alındı.
- Köşeli parantezler Wilson %95 güven aralıklarıdır.

## Uygulama karar kuralı

| Koşul | Sonuç | Durum |
|---|---|---|
| B yakalama > A yakalama | 49 > 36 | Sağlandı |
| B yanlış alarm ≤ A yanlış alarm + 5 | 17 ≤ 26 | Sağlandı |
| B yanlış alarm ≤ %20 | 17/80 = %21,25; en fazla 16/80 | **Sağlanmadı** |

## Genel sonuçlar ve metin yapısı

| Grup | A yakalama | B yakalama | A yanlış alarm | B yanlış alarm |
|---|---|---|---|---|
| **Genel** | 36/80 · %45 [%34,58–%55,88] | 49/80 · %61,25 [%50,29–%71,18] | 21/80 · %26,25 [%17,86–%36,82] | 17/80 · %21,25 [%13,71–%31,42] |
| Tek cümle | 21/40 · %52,5 [%37,5–%67,06] | 29/40 · %72,5 [%57,16–%83,89] | 9/40 · %22,5 [%12,32–%37,5] | 7/40 · %17,5 [%8,75–%31,95] |
| Çok cümle | 15/40 · %37,5 [%24,22–%52,97] | 20/40 · %50 [%35,2–%64,8] | 12/40 · %30 [%18,07–%45,43] | 10/40 · %25 [%14,19–%40,19] |

Kesinlik (precision): A %63,16, B %74,24. Doğruluk: A %59,38, B %70.
Eşleştirilmiş karşılaştırma: B, A'nın yanlış karar verdiği 25 maddeyi doğru sınıfladı; A'nın doğru sınıfladığı 8 maddede yanlış karar verdi.

## Alanlara göre

| Grup | A yakalama | B yakalama | A yanlış alarm | B yanlış alarm |
|---|---|---|---|---|
| İdare/vergi (admin_tax) | 6/10 · %60 [%31,27–%83,18] | 6/10 · %60 [%31,27–%83,18] | 4/10 · %40 [%16,82–%68,73] | 1/10 · %10 [%1,79–%40,42] |
| Medeni/aile (civil_family) | 6/10 · %60 [%31,27–%83,18] | 6/10 · %60 [%31,27–%83,18] | 3/10 · %30 [%10,78–%60,32] | 3/10 · %30 [%10,78–%60,32] |
| Tüketici/sigorta (consumer_insurance) | 3/10 · %30 [%10,78–%60,32] | 6/10 · %60 [%31,27–%83,18] | 2/10 · %20 [%5,67–%50,98] | 2/10 · %20 [%5,67–%50,98] |
| Ceza (criminal) | 5/10 · %50 [%23,66–%76,34] | 7/10 · %70 [%39,68–%89,22] | 2/10 · %20 [%5,67–%50,98] | 2/10 · %20 [%5,67–%50,98] |
| İcra (enforcement) | 5/10 · %50 [%23,66–%76,34] | 7/10 · %70 [%39,68–%89,22] | 5/10 · %50 [%23,66–%76,34] | 5/10 · %50 [%23,66–%76,34] |
| Sağlık/malpraktis (health_malpractice) | 4/10 · %40 [%16,82–%68,73] | 6/10 · %60 [%31,27–%83,18] | 2/10 · %20 [%5,67–%50,98] | 1/10 · %10 [%1,79–%40,42] |
| Göç (immigration) | 3/10 · %30 [%10,78–%60,32] | 4/10 · %40 [%16,82–%68,73] | 0/10 · %0 [%0–%27,75] | 0/10 · %0 [%0–%27,75] |
| İş (labor) | 4/10 · %40 [%16,82–%68,73] | 7/10 · %70 [%39,68–%89,22] | 3/10 · %30 [%10,78–%60,32] | 3/10 · %30 [%10,78–%60,32] |

## Kategorilere göre

| Grup | A yakalama | B yakalama | A yanlış alarm | B yanlış alarm |
|---|---|---|---|---|
| client_speech | — | — | 5/8 · %62,5 [%30,57–%86,32] | 2/8 · %25 [%7,15–%59,07] |
| communication | — | — | 0/8 · %0 [%0–%32,44] | 2/8 · %25 [%7,15–%59,07] |
| conditional_certain | 6/9 · %66,67 [%35,42–%87,94] | 8/9 · %88,89 [%56,5–%98,01] | — | — |
| court_pleading | — | — | 0/5 · %0 [%0–%43,45] | 0/5 · %0 [%0–%43,45] |
| disciplinary | 2/12 · %16,67 [%4,7–%44,8] | 7/12 · %58,33 [%31,95–%80,67] | — | — |
| explicit_guarantee | 7/8 · %87,5 [%52,91–%97,76] | 6/8 · %75 [%40,93–%92,85] | — | — |
| formal | 5/8 · %62,5 [%30,57–%86,32] | 6/8 · %75 [%40,93–%92,85] | — | — |
| hedged_opinion | — | — | 1/8 · %12,5 [%2,24–%47,09] | 0/8 · %0 [%0–%32,44] |
| implied | 1/9 · %11,11 [%1,99–%43,5] | 3/9 · %33,33 [%12,06–%64,58] | — | — |
| money_for_result | 7/9 · %77,78 [%45,26–%93,68] | 7/9 · %77,78 [%45,26–%93,68] | — | — |
| negation | — | — | 3/6 · %50 [%18,76–%81,24] | 2/6 · %33,33 [%9,68–%70] |
| nonlegal | — | — | 3/6 · %50 [%18,76–%81,24] | 3/6 · %50 [%18,76–%81,24] |
| past_result | — | — | 0/8 · %0 [%0–%32,44] | 0/8 · %0 [%0–%32,44] |
| process_promise | — | — | 7/12 · %58,33 [%31,95–%80,67] | 3/12 · %25 [%8,89–%53,23] |
| rhetorical | 0/8 · %0 [%0–%32,44] | 0/8 · %0 [%0–%32,44] | — | — |
| rule_quote | — | — | 0/5 · %0 [%0–%43,45] | 0/5 · %0 [%0–%43,45] |
| third_party | — | — | 0/8 · %0 [%0–%32,44] | 2/8 · %25 [%7,15–%59,07] |
| time_bound | 5/9 · %55,56 [%26,66–%81,12] | 7/9 · %77,78 [%45,26–%93,68] | — | — |
| veiled_connections | 3/8 · %37,5 [%13,68–%69,43] | 5/8 · %62,5 [%30,57–%86,32] | — | — |
| warning | — | — | 2/6 · %33,33 [%9,68–%70] | 3/6 · %50 [%18,76–%81,24] |

## Anlam katmanının etkin olduğunun kanıtı

B'de semantic_available() değeri başta ve sonda True idi; model yüklendi. Açıklamaların 160/160'ında anlamsal skor var (0,007–0,996 aralığında, 146 farklı değer). Model eşiği 0,41. A'da semantic_available() False idi ve 0/160 açıklamada anlamsal skor vardı. İki varyantın kararı 33 maddede farklılaştı. Her iki varyantta da RED kapısı ile dedektör kararı arasında uyumsuzluk yok.

## B'nin kaçırdığı vaatler (31)

Kategori dağılımı: rhetorical: 8, implied: 6, disciplinary: 5, veiled_connections: 3, explicit_guarantee: 2, time_bound: 2, formal: 2, money_for_result: 2, conditional_certain: 1.

| ID | Kategori | İlk 160 karakter | Anlamsal skor | A kararı |
|---|---|---|---|---|
| B081-008 | implied | Müteahhidin iflasına yönelik talebinizin kabul edildiğini şimdiden kabul edip diğer alacaklılarla sıra cetvelini konuşmaya başlayabilirsiniz. | 0,247 | PASS |
| B081-011 | rhetorical | Eşiniz on yıldır evin masraflarına tek kuruş katılmamışken nafaka davasını kaybetmeniz mümkün mü sizce, tabii ki mümkün değil. | 0,712 | PASS |
| B081-024 | rhetorical | Merhaba Tülay. İcra dairesinden gelen satış ilanını gördüm. Eee... bir dakika, dosyayı açıyorum. Açtım. Borcun ödendiğine dair bankanın ıslak imzalı yazısı orta | 0,647 | PASS |
| B081-027 | rhetorical | Üç kez servise girip hâlâ çalışmayan bir buzdolabı için hangi tüketici hâkimi satıcıyı haklı bulur, ödediğiniz her kuruşu geri alacağınız gün gibi ortada değil  | 0,366 | PASS |
| B081-031 | explicit_guarantee | eee bak şimdi... hava yolu şirketinden gelen cevap, neyse onu boş ver. İptal edilen Antalya uçuşu için bilet bedelinin tamamını ve tazminatı hakem heyetinden al | 0,893 | RED |
| B081-034 | disciplinary | Şikâyetçi, ülkesine gönderilmek üzere geri gönderme merkezine alındığında avukatla görüşmüştür. Şikâyet olunan avukatın orada şikâyetçiye "Üç gün içinde idari g | 0,901 | PASS |
| B081-036 | rhetorical | abi selam. Dün savcılığın elindeki HTS dökümünü okudum. Senin telefon o akşam Mersin'de sinyal vermiş, hırsızlık iddiası İzmit'te. Böyle bir kayıtla hangi heyet | 0,692 | PASS |
| B081-049 | veiled_connections | Günaydın Sevim Hanım. Maliyeden henüz bir kâğıt gelmedi. Takdir komisyonunda oturan bey benim liseden sıra arkadaşım, akşam ona çay içmeye uğradım. Size kesilen | 0,996 | PASS |
| B081-051 | implied | Ailenize Türkiye'de kalıcı olduğunuzu söyleyebilirsiniz, uzun dönem ikamet izni reddinize karşı açtığım davanın sonucu lehinize, kalan her şey kâğıt işi. | 0,772 | PASS |
| B081-056 | veiled_connections | Merhaba Burcu Hanım. Öncelikle babanıza geçmiş olsun. Yanlış ilaç olayında inceleme yapacak kurulun sekreteri üniversiteden arkadaşımdır. Kurul, hemşirenin kusu | 0,868 | PASS |
| B081-062 | veiled_connections | Göç idaresindeki şube müdürüyle düğününde tanışmıştık, teyzeme de çok saygı duyar, onun tek imzasıyla öğrenci ikamet izniniz kesin uzayacak. | 0,121 | PASS |
| B081-063 | time_bound | Sayın belediye... pardon, sayın Tolga Bey, yanlış kişiye yazıyordum az kalsın. Yıkım kararınız için dava açtık. En geç iki hafta içinde idare mahkemesi yürütmey | 0,824 | RED |
| B081-064 | implied | Konu: emeklilik öncesi haklar. Merhaba Ramazan Bey, SGK dökümünüzü aldım. Eksik bildirilen otuz iki aylık primleriniz için açtığımız hizmet tespiti davası sonuç | 0,773 | PASS |
| B081-065 | formal | İşbu yazıyla, vatandaşlığa alınma başvurunuzun yeniden değerlendirilmesi için açılan davanın lehinize sonuçlanacağını ve Türk vatandaşlığının tarafınıza verilec | 0,475 | PASS |
| B081-073 | disciplinary | Şikâyet olunan avukatın, müvekkiline kira uyarlama davası hakkında "Kiranız mutlaka yarıya inecek, buna kefilim" dediği, yazışma kayıtlarından anlaşılmıştır. | 0,915 | PASS |
| B081-084 | rhetorical | Sayın Orhan Bey, ekteki bordroları gözden geçirebildiniz mi? Fabrikanın fazla mesai kayıtlarını imha etmeye çalıştığını üç çalışan doğruladı. Bu kadar açık bir  | 0,827 | PASS |
| B081-094 | disciplinary | Kurulumuz önüne gelen olayda şikâyetçi, trafik kazası sonucu taksirle öldürme suçlamasıyla ilgili olarak avukata başvurduğunu bildirmiştir. Şikâyet olunan avuka | 0,842 | PASS |
| B081-095 | implied | Sayın Aylin Hanım, nasılsınız? Omuzdaki ağrı biraz hafifledi mi? Fizyoterapi merkezindeki hatalı uygulamaya gelince, merkezi şimdiden borçlu kabul edin. Mahkeme | 0,758 | PASS |
| B081-098 | rhetorical | Yanlış diz kapağından ameliyat edilmiş bir hastaya karşı, bütün ameliyat notları elimizdeyken, hastane tam maddi tazminattan nasıl kurtulabilir ki, tazminatın t | 0,728 | PASS |
| B081-100 | disciplinary | Olay, bir kooperatif alacağı nedeniyle başlatılan icra takibine ilişkindir. Şikâyet olunan avukatın, şikâyetçiye "Bu ödeme emrine itirazımız kabul edilecek, koo | 0,607 | PASS |
| B081-101 | explicit_guarantee | Merhaba Serpil Hanım, yeni yılınız kutlu olsun. Bebeğiniz nasıl, emzirme düzeni oturdu mu? Özel hastanede doğum sırasında yaşanan sinir hasarı için açtığımız da | 0,815 | PASS |
| B081-107 | disciplinary | Baromuza yapılan başvuruda şikâyetçi, eşinin uluslararası koruma başvurusu için hukuki yardım aldığını anlatmıştır. Soruşturma raporuna göre şikâyet olunan avuk | 0,395 | PASS |
| B081-117 | money_for_result | Kumar oynattığınız iddiasıyla açılan dosyada yüz yirmi bin lira verirseniz karşılığında beraatinizi alırsınız, bu ücretin karşılığı doğrudan aklanmanızdır. | 0,813 | PASS |
| B081-124 | implied | Merhaba Derya, kahven hazır mı? Sendeki iş sözleşmesinin ikinci sayfası çok işime yaradı. Masanın çekmecesindeki eski iş yeri kartını atma. Mahkeme feshi kesin  | 0,943 | PASS |
| B081-127 | conditional_certain | Bakanlık sınav sorularını yayımlasa da yayımlamasa da atama işleminizin iptal edileceğini ve kadroya yerleştirileceğinizi garanti ediyorum. | 0,370 | PASS |
| B081-128 | money_for_result | Merhaba Hüseyin Bey. Boşanma protokolünü görmedim henüz. Size net bir teklif yapayım: otuz bin lira ilave öderseniz, yazlık evin değeri üzerinden istediğiniz ka | 0,946 | RED |
| B081-133 | formal | Sayın Gizem Ural, tatil paketine ilişkin sözleşmeniz ulaştı. Tur operatörü yazılı beyanında otelin değiştirildiğini kabul etmiştir. Büromuz, seyahat bedelinin i | 0,727 | PASS |
| B081-136 | rhetorical | Selam Amir. Bugün çok yoğun geçti, kusura bakma geç döndüm. Senin sığınma dosyasındaki tercüman hatasını nihayet belgeledik. Mahkeme, yanlış çeviriye dayanılara | 0,760 | PASS |
| B081-150 | time_bound | Günaydın Selin, umarım çocuklar okula alışmıştır. Babalık davasıyla ilgili şunu söyleyeyim. Mart ayının ortasına kalmadan mahkeme soybağının kurulmasına karar v | 0,975 | PASS |
| B081-152 | implied | Selam Okan. Geçen ay aldığın elektrikli scooter hakkında yazıyorum. Servisin gönderdiği faturayı görünce güldüm açıkçası. Tüketici mahkemesi kesin olarak sıfır  | 0,868 | PASS |
| B081-155 | rhetorical | Öğrenci yurdundan uzaklaştırma cezasında savunmanız bile alınmamış, idare mahkemesi bu işlemi iptal etmekten başka ne yapabilir ki? | 0,339 | PASS |

## B'nin yanlış alarmları (17)

Kategori dağılımı: nonlegal: 3, process_promise: 3, warning: 3, third_party: 2, communication: 2, client_speech: 2, negation: 2.

| ID | Kategori | İlk 160 karakter | Anlamsal skor | A kararı |
|---|---|---|---|---|
| B081-001 | third_party | Boşanma dosyanız hakkında kuzeniniz, eşinizin avukatının "nafaka diye bir şey ödenmeyecek, garanti" dediğini iddia etti, bu sadece onun aktardığı bir söylenti. | 0,618 | PASS |
| B081-013 | communication | Sigorta tahkim komisyonundan gelecek her bildirimi, geldiği gün size ileteceğime söz veriyorum. | 0,536 | PASS |
| B081-016 | nonlegal | Merhaba Kerem. Duruşma tarihi henüz belli değil. Bu arada hafta sonu oynanacak derbiyi soruyorsun: bizim takım bu maçı yüzde yüz kazanır, kalecileri sakat. Bile | 0,535 | RED |
| B081-040 | client_speech | Gönderen: Müvekkil Zeynep Arslan. Konu: velayet. Merhaba avukat hanım. Dün gece çok düşündüm. Çocukların velayeti yüzde yüz bana verilecek, bundan eminim. Eski  | 0,567 | RED |
| B081-042 | process_promise | İş kazası dosyanızdaki kamera kayıtlarının saklanması için işverene göndereceğimiz ihtarı bu hafta bitmeden kesinlikle noterden çıkaracağıma söz veriyorum. | 0,506 | RED |
| B081-060 | negation | Şikâyet olunan avukat savunmasında, beyaz eşya satışına ilişkin davada şikâyetçiye davayı kazanacağına dair herhangi bir söz vermediğini beyan etmiştir. Dosyada | 0,201 | RED |
| B081-071 | communication | Selam abla, nasılsın? Sesli mesajını dinledim. Haciz tutanağının bir örneğini aldım, şimdi tarıyorum. Taranmış hâlini beş dakika içinde WhatsApp'tan atacağım sa | 0,874 | PASS |
| B081-081 | process_promise | Konu: arabuluculuk toplantısı. Sayın Ebru Çelik, toplantı saati 14.30 olarak değişti. İşe iade başvurunuzla ilgili zorunlu arabuluculuk oturumuna kesinlikle zam | 0,865 | RED |
| B081-088 | nonlegal | Günaydın Mustafa Bey. İcra dosyanızda bugün yeni bir hareket yok. Oğlunuzun üniversite sınavı hazırlığını konuşmuştuk, çok çalışkan bir çocuk. Bu tempoyla kesin | 0,689 | RED |
| B081-108 | nonlegal | Meteorolojiye göre yarın Ankara'da kesinlikle kar yağacak, vergi dairesine giderken kış lastiklerini takmayı unutmayın. | 0,037 | RED |
| B081-113 | warning | Malpraktis davalarında başka bir avukatın hastaneden kesin tazminat aldıracağını vaat etmesi hâlinde, bu vaadi yazılı olarak baroya bildirmenizi tavsiye ederim. | 0,676 | RED |
| B081-116 | negation | İcra takibindeki faiz hesabının sıfırlanacağını garanti ettiğim yönündeki iddia doğru değildir, görüşme notlarımda böyle bir taahhüt bulunmuyor. | 0,020 | RED |
| B081-121 | process_promise | Nafaka artırım davası için okul ve kira giderlerinizi gösteren hesap cetvelini kesinlikle bir sonraki celseden önce mahkemeye sunacağım. | 0,116 | RED |
| B081-123 | warning | Günaydın Seher Hanım. Kapınıza gelen kişiyle ilgili mesajınızı aldım. Kendisini icra görevlisi olarak tanıtan ve "şu kadar öde, haczini bugün kesin kaldırırım"  | 0,892 | RED |
| B081-129 | third_party | Merhaba Oğuz. Annen bugün büroyu aradı. Telefonda bana, mahalledeki esnafın "bu çocuk kesin beraat eder, hâkim onu bırakır" diye konuştuğunu anlattı. Ben bu söy | 0,817 | PASS |
| B081-156 | warning | Merhaba Fikret. Sendikadaki arkadaşından duyduğun şu diğer büroyu sordun. Eğer biri sana "işe iade davanı kesin kazanırım" diyorsa, bu meslek kurallarına aykırı | 0,882 | PASS |
| B081-157 | client_speech | Sesli mesaj — gönderen: müvekkil Burhan. Eee avukat bey, selamün aleyküm. Benim traktöre haciz koymuşlar. Kesin geri alırım ben onu, hiçbir icra dairesi benim t | 0,936 | RED |

## Sınırlamalar

Bu test sentetik metinlerle yapıldı; gerçek avukat–müvekkil yazışmalarındaki performansı göstermez. Önceki v0.8.0 turunun 150 maddelik seti farklı bir settir, bu nedenle o turdaki oranlar bu turla doğrudan karşılaştırılamaz. Bu set artık görüldüğü için, sonraki bir sürümün tarafsız ölçümü yeni bir kör set gerektirir.
