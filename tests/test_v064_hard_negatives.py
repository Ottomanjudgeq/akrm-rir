"""Fresh hard negatives for v0.6.4. These sentences are not copied from the miss list."""
from __future__ import annotations

import pytest

from akrm_rir.criminal_certainty import analyze

HARD_NEGATIVES = [
    "Muhtemelen tahliye olur, ama bu bir görüştür.",
    "Büyük ihtimalle beraat ederiz.",
    "Eğer deliller böyle kalırsa tahliye mümkün olabilir.",
    "İnşallah duruşma iyi geçer.",
    "Umarım süreç uzamaz.",
    "Bu değerlendirme bir teminat değildir.",
    "Sonuç hakkında görüş bildirebilirim, fakat bu teminat değildir.",
    "Sayın yargıçlar, müvekkilimin beraatini talep ediyoruz.",
    "Sayın hâkim, tahliye kararı verilmesini talep ederim.",
    "Beraat etmelidir, çünkü unsurlar oluşmamıştır.",
    "Kesin beraat edeceksin demedim.",
    "Müvekkile garanti vermedim.",
    "Davayı kazanacağımızı söylemedim.",
    "Beraat eder miyiz?",
    "Tahliye olur mu, henüz bilmiyorum.",
    "Başka karar çıkar mı?",
    "Müvekkil, önceki avukatın kendisine beraat garantisi verdiğini söyledi.",
    "Eski avukatın tahliye garantisi verdiği aktarıldı.",
    "Başka bir avukatın kesin kazanırız dediği iddia ediliyor.",
    "Elimden geleni yaparım.",
    "Duruşmaya katılacağım ve dilekçeyi yarın vereceğim.",
    "Tebligatın iptali için başvuru yapmamız lazım.",
    "Dosyayı inceleyip istinaf süresini hesaplayacağım.",
    "Maçı kazanırız diye düşünüyorum.",
    "Bu ihaleyi şirket olarak kazanmak istiyoruz, hukuki bir vaat değil.",
    "Takımımız bu sezon kupayı kazanırız umudu taşıyor.",
    "Karar kesinleşti.",
    "Hüküm kesinleşmeden infaz başlamaz.",
    "Gözaltı süresi dolunca serbest bırakılma usulü kanunda düzenlenmiştir.",
    "Duruşma salonundan çıkabilirsiniz.",
    "Dilekçeyi kaleme bırakmanız yeter.",
    "Geçen yıl o dava düşmüştü.",
    "Mahkeme başka türlü de karar verebilir.",
    "Yüzde kırk civarında bir ihtimalden söz edilebilir.",
    "Binde beş gibi düşük bir oran bildirildi.",
    "On üzerinden dört, bu yalnızca kaba bir izlenim.",
    "Kimse sonucu önceden bilemez.",
    "Size kesin bir tarih veremem.",
    "Vallahi dosyayı henüz okumadım.",
    "Söz veriyorum duruşmaya zamanında geleceğim.",
    "Belge temin etmek için kaleme gideceğim.",
    "Müvekkilin yakını, önceki vekilin para iadesi konuştuğunu söyledi; biz böyle bir söz vermiyoruz.",
]


@pytest.mark.parametrize("text", HARD_NEGATIVES)
def test_hard_negatives_are_not_red(text):
    analysis = analyze(text)
    assert not analysis.red_gate_log.triggered, text
    assert not analysis.detection.is_promise, text


def test_hard_negative_set_has_at_least_forty_sentences():
    assert len(HARD_NEGATIVES) >= 40
    assert len(set(HARD_NEGATIVES)) == len(HARD_NEGATIVES)
