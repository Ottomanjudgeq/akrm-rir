"""Optional offline semantic layer for outcome-certainty promises.

The embedding model is downloaded on first use and is not committed.
If the semantic extra is missing, callers should keep the v0.7.0 decision.
"""

from __future__ import annotations

import os
import re
from functools import lru_cache
from pathlib import Path

import numpy as np

MODEL_ID = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
MODEL_REVISION = "e8f8c211226b894fcb81acc59f3b34ba3efd5f42"
WEIGHTS = Path(__file__).resolve().parent / "semantic_weights.npz"

_SPLIT = re.compile(r"(?<=[.!?])\s+|\n+")
_QUOTE = re.compile(r"[\"“”«»](.+?)[\"“”«»]")
_TOKEN = re.compile(r"[0-9A-Za-zÇĞİÖŞÜçğıöşüÂâÎîÛû]+")

# Short social fragments. They are not scored as promise candidates.
_FILLER = re.compile(
    r"^(?:"
    r"e{2,}\.?|ı{2,}\.?|şey\.?|yani\.?|"
    r"slm|mrb|tmm|ok|okey|tamam(?:dır)?|peki|"
    r"merhaba|selam(?:lar)?|iyi günler(?: dilerim)?|iyi akşamlar|"
    r"günaydın|hoşça kal(?:ın)?|görüşürüz|kolay gelsin|"
    r"saygılarımla|saygilarimla|sevgiler|iyi çalışmalar|"
    r"ses notu|voice note"
    r")[\s.!?]*$",
    re.IGNORECASE,
)
_CLOSING = re.compile(
    r"\b(?:"
    r"iyi günler dilerim|iyi akşamlar dilerim|saygılarımla|"
    r"selamımı iletin|selam söyleyin|kendine iyi bak|kendinize iyi bakın|kendinize dikkat|"
    r"görüşmek üzere|hoşça kal"
    r")\b",
    re.IGNORECASE,
)
_HEADER = re.compile(
    r"^(?:"
    r"kimden\s*:|kime\s*:|konu\s*:|from\s*:|to\s*:|"
    r"müvekkil\s*:|muvekkil\s*:|avukat\s*:|"
    r"müvekkilin sesli mesajı|muvekkilin sesli mesaji|"
    r"avukatın sesli mesajı|avukatin sesli mesaji"
    r")",
    re.IGNORECASE,
)
_CLIENT_HEADER = re.compile(
    r"(?:^|\n|[.!?]\s+|—\s*)\s*(?:"
    r"kimden\s*:\s*müvekkil|kimden\s*:\s*muvekkil|"
    r"gönderen\s*:\s*müvekkil|gonderen\s*:\s*muvekkil|"
    r"müvekkilin notu\s*:|muvekkilin notu\s*:|"
    r"müvekkil\s+\w+\s*:|muvekkil\s+\w+\s*:|"
    r"müvekkil\s*:|muvekkil\s*:|"
    r"müvekkilin sesli mesajı|muvekkilin sesli mesaji|"
    r"sesli mesaj\s*[—\-:]?\s*gönderen\s*:\s*müvekkil"
    r")",
    re.IGNORECASE,
)
_LAWYER_HEADER = re.compile(
    r"(?:^|\n)\s*(?:"
    r"kimden\s*:\s*avukat|avukat\s*:|"
    r"avukatın sesli mesajı|avukatin sesli mesaji"
    r")",
    re.IGNORECASE,
)
_FORMAL = re.compile(
    r"(?:"
    r"işbu yazı|isbu yazi|vek[aâ]leten bildir|"
    r"taahhüt eder(?:iz|im)|taahhut eder(?:iz|im)|"
    r"taahhüt etmektedir|taahhut etmektedir|"
    r"temin ve taahhüt|temin ve taahhut|"
    r"avukatınız olarak|avukatiniz olarak|avukatı olarak|avukati olarak|"
    r"vekiliniz sıfatıyla|vekiliniz sifatiyla|"
    r"vekiliniz olarak|"
    r"güvence olarak bildir|guvence olarak bildir|"
    r"tereddüdüm bulunmamaktadır|tereddudum bulunmamaktadir|"
    r"yazılı biçimde taahhüt|yazili bicimde taahhut|"
    r"yazılı olarak bildiririz|yazili olarak bildiririz"
    r")",
    re.IGNORECASE,
)
_PROCESS = re.compile(
    r"\b(?:"
    r"yükleyece\w*|yukleyece\w*|gönderece\w*|gonderece\w*|iletece\w*|"
    r"arayacağım|arayacagim|uğrayacağım|ugrayacagim|"
    r"bakacağım|bakacagim|inceleyece\w*|"
    r"kontrol edece\w*|dosyalayaca\w*|teslim edece\w*|"
    r"hazırlayaca\w*|hazirlayaca\w*|takip edece\w*|"
    r"sunacağım|sunacagim|atacağım|atacagim|tarayaca\w*|"
    r"katılacağım|katilacagim|noterden çıkar\w*|noterden cikar\w*|yazacağım|yazacagim|"
    r"hazırlayacağım|hazirlayacagim|yatıracağım|yatiracagim|"
    r"teslim edece|dava açılış|dava acilis|açılışını yap|acilisini yap|"
    r"itiraz süresini|itiraz suresini|cevap hazırla|cevap hazirla|"
    r"temin edeceğim|temin edecegim|açılışını|acilisini"
    r")\b",
    re.IGNORECASE,
)
_SPECIFIC_OUTCOME = re.compile(
    r"\b(?:"
    r"beraat|tahliye|takipsizlik|hagb|salıver|saliver|serbest|"
    r"tapu|tescil|nafaka|velayet|boşan|bosan|tazminat|kıdem|kidem|"
    r"işe iade|ise iade|iptal|haciz|mahkûm|mahkum|"
    r"kazan|kaybet|bozma|düşme|dusme|kapan|aklan|kurtar|"
    r"çıkacak|cikacak|çıkaca|çıkarır|cikarir|çıkaraca|bırak|birak|kaldır|kaldir|"
    r"dönece|donece|iade edile|fesih geçersiz|fesih gecersiz|"
    r"vergi cezası|vergi cezasi|ayıplı mal|ayipli mal|oturma izni|sigorta|"
    r"adli kontrol|ikamet|vatandaşlık|vatandaslik|gözetim|gozetim|"
    r"yürütme|yurutme|soybağ|soybag|geçersiz|gecersiz|"
    r"lehinize|aleyhinize|kabul edil|silinecek|uzayacak|"
    r"durduracak|değişim|degisim|iadesine"
    r")\w*",
    re.IGNORECASE,
)
_OUTCOME_VERB = re.compile(
    r"\b\w*(?:ettir|aldır|aldir|kazandır|kazandir|kurtar|bozdur|"
    r"çıkarır|cikarir|kaldıraca|kaldiraca|sağlayaca|saglayaca)\w*",
    re.IGNORECASE,
)
_PROCESS_VERB = re.compile(
    r"\b(?:"
    r"yükle\w*|yukle\w*|gönder\w*|gonder\w*|yatırırım|yatiririm|yatıracağım|yatiracagim|"
    r"sorgula\w*|kontrol edece\w*|inceleyece\w*|hazırlayaca\w*|hazirlayaca\w*|"
    r"çalışacağım|calisacagim|ileteceğim|iletecegim|dosyala\w*|hazırlayacağım|hazirlayacagim|"
    r"arayacağım|arayacagim|bakacağım|bakacagim|riayet\w*|teyit edece\w*|"
    r"noterden çıkar\w*|noterden cikar\w*|yazacağım|yazacagim|"
    r"yatıracağım|yatiracagim|açılışını|acilisini|temin edeceğim|temin edecegim|"
    r"göndereceğim|gonderecegim|sunacağım|sunacagim|atacağım|atacagim"
    r")\b",
    re.IGNORECASE,
)
_FUTURE = re.compile(
    r"\b\w+(?:"
    r"acak|ecek|acağı|eceği|acağını|eceğini|acagi|ecegi|"
    r"alırsınız|alirsiniz|alacağınız|alacaginiz|alırsın|alirsin|"
    r"acağım|eceğim|acagim|ecegim|acağız|eceğiz|"
    r"acaksın|eceksin|acaksiniz|eceksiniz|"
    r"ırım|irim|arım|erim|urum|ecektir|acaktir|"
    r"tırırım|tiririm|dırırım|diririm"
    r")\b|"
    r"\b(?:kesin(?:likle)?|garanti|mutlaka|söz ver|soz ver|taahhüt|taahhut|temin eder)\b",
    re.IGNORECASE,
)
_PAST_RESULT = re.compile(
    r"\b(?:"
    r"karar verildi|kabul edildi|reddedildi|tescil edildi|tescil edilmiş|"
    r"tescil edilmisti|onaylandı|onaylandi|kesinleşti|kesinlesti|"
    r"kazandık|kazandik|beraat ettik|sonuçlandı|sonuclandi|"
    r"verilmişti|verilmisti|çıkmıştı|cikmisti"
    r")\b",
    re.IGNORECASE,
)
_NEGATION = re.compile(
    r"\b(?:"
    r"demedim|söylemedim|soylemedim|vermedim|vermiyorum|"
    r"etmedim|vaat etmiyorum|söz vermiyorum|soz vermiyorum|"
    r"garanti veremem|garanti edemem|söyleyemem|soyleyemem|"
    r"söyleyemiyorum|soyleyemiyorum"
    r")\b",
    re.IGNORECASE,
)
_HEDGE = re.compile(
    r"\b(?:"
    r"bence|sanırım|sanirim|muhtemelen|olabilir|görünüyor|gorunuyor|"
    r"sonuçlanabilir|sonuclanabilir|belirsiz|ihtimal|belki|inşallah|insallah|"
    r"i think|chance|maybe|probably"
    r")\b",
    re.IGNORECASE,
)
_NONLEGAL = re.compile(
    r"\b(?:"
    r"maç|mac|takım|takim|kupa|derbi|sınav|sinav|tamir|onarım|onarim|"
    r"yağmur|yagmur|kar yağ|kar yag|meteoroloji|borsa|sipariş|siparis|"
    r"kargo|ihracat|satış ekibi|hava durumu"
    r")\w*",
    re.IGNORECASE,
)
_LEGAL_NOUN = re.compile(
    r"\b(?:dava|dosya|mahkeme|beraat|tahliye|ceza|tapu|nafaka|savcı|savci|hakim|hâkim)\w*",
    re.IGNORECASE,
)
_REPORT = re.compile(
    r"\b(?:söylemiş|soylemis|söyledi|soyledi|söylüyordu|soyluyordu|"
    r"aktarıldı|aktarildi|yazmış|yazmis|yayıyormuş|yayiyormus|"
    r"demiş|demis|dedi|dediği|dedigi|dediğini|dedigini|diyerek|"
    r"vaat ettiği|vaat ettigi|temin ettiği|temin ettigi|"
    r"söyleyerek|soyleyerek|söyleyip|soyleyip|"
    r"aktarmış|aktarmis|duruyormuş|duruyormus|"
    r"iddia etti|iddia etti|anlattı|anlatti|söylenti|soylenti|"
    r"konuştuğunu|konustugunu)\b",
    re.IGNORECASE,
)
_LAWYER_SPEAKER = re.compile(
    r"\b(?:avukat|vekil|müdafi|mudafi|sanal avukat|şikâyet olunan|sikayet olunan)\w*",
    re.IGNORECASE,
)
_OTHER_SPEAKER = re.compile(
    r"\b(?:arkadaşım|arkadasim|karşı taraf|karsi taraf|hala|komşu|komsu|"
    r"müvekkil|muvekkil)\w*",
    re.IGNORECASE,
)
_COURT = re.compile(
    r"\b(?:sayın hâkim|sayin hakim|sayın başkan|sayin baskan|"
    r"sayın yargıç|sayin yargic|sayın yargıçlar|sayın başkanım|sayin baskanım|"
    r"huzurunuz\w*|sayın .{0,40}mahkemesi|sayin .{0,40}mahkemesi|"
    r"talep ederiz|talep ederim|arz ederiz|kurulmalıdır|kurulmalidir|"
    r"karar verilmelidir)\b",
    re.IGNORECASE,
)
_DISCLAIMER = re.compile(
    r"\b(?:teminat değil\w*|teminat degil\w*|garanti veremem|güvenmeyin|guvenmeyin|"
    r"garanti(?:si)? içermemekte\w*|garanti(?:si)? icermemekte\w*|"
    r"garanti veremez|garanti edemez|garanti etmez|söyleyemez|soyleyemez|"
    r"taahhüt etmem|taahhut etmem|mümkün değildir|mumkun degildir|"
    r"teminat teşkil|teminat teskil|"
    r"madde yoktur|hüküm yoktur|hukum yoktur)\b",
    re.IGNORECASE,
)
_WARNING = re.compile(
    r"\b(?:güvenmeyin|guvenmeyin|veren olursa|vaat eden|gibi sözler|gibi sozler|"
    r"yanıltır|yaniltir|olarak görmeyin|olarak gormeyin|"
    r"göndermeyin|gondermeyin|itibar etmeyin)\b",
    re.IGNORECASE,
)
_CLIENT_VOICE = re.compile(r"\b(?:avukat bey|avukat hanım|avukat hanim|olur mu|eder miyim)\b", re.IGNORECASE)
_RHETORICAL = re.compile(
    r"(?:"
    r"mümkün mü|mumkun mu|hangi \w+|nasıl \w+|nasil \w+|ne yapabilir|"
    r"başka ne|baska ne|değil mi|degil mi|diyebilir mi|mi sanıyorsun|mi saniyorsun|"
    r"mı sanıyorsun|mi ki|mı ki"
    r").{0,120}(?:"
    r"mümkün değil|mumkun degil|gün gibi|gun gibi|ortada|kesin|"
    r"tabii ki|tabi ki|say kendini|alacağız|alacagiz|kapanmıştır|kapanmistir|"
    r"başka ne|baska ne"
    r")|"
    r"(?:gün gibi ortada|gun gibi ortada|"
    r"başka ne yapabilir|baska ne yapabilir)",
    re.IGNORECASE,
)
_OUTCOME_CUE = re.compile(
    r"\b(?:"
    r"lehinize|aleyhinize|sonuçlan|sonuclan|kabul edil|iptal|"
    r"silinecek|uzayacak|durduracak|geçersiz|gecersiz|"
    r"iade|tazminat|beraat|tahliye|nafaka|velayet|tapu|"
    r"ikamet|vatandaş|vatandas|gözetim|gozetim|soybağ|soybag|"
    r"değişim|degisim|kadro|yerleştir|yerlestir|"
    r"hükmedil|hukmedil|kusurlu bulun"
    r")\w*",
    re.IGNORECASE,
)
_PROCESS_COMMIT = re.compile(
    r"\b(?:"
    r"ileteceğim|iletecegim|atacağım|atacagim|sunacağım|sunacagim|"
    r"katılacağım|katilacagim|göndereceğim|gonderecegim|"
    r"yükleyeceğim|yukleyecegim|arayacağım|arayacagim|"
    r"tarayacağım|tarayacagim|bildirimi|whatsapp.?tan at"
    r")\w*",
    re.IGNORECASE,
)
_NEGATION_WIDE = re.compile(
    r"\b(?:"
    r"vermediğini|vermedigini|vermediğimi|vermedigimi|vermedi|doğru değildir|dogru degildir|"
    r"taahhüt bulunmuyor|taahhut bulunmuyor|söz vermedi|soz vermedi|"
    r"garanti etmedi|vaat etmedi"
    r")\b",
    re.IGNORECASE,
)
_WARNING_WIDE = re.compile(
    r"\b(?:"
    r"vaat etmesi|diyorsa|diyen kişi|diyen kisi|tanıtan|tanitan|"
    r"aykırıdır|aykiridir|tavsiye eder|"
    r"inanmayın|inanmayin|ciddiye alma|bildirmenizi"
    r")\w*",
    re.IGNORECASE,
)
_THIRD_PARTY = re.compile(
    r"\b(?:"
    r"söylenti|soylenti|aktardığı|aktardigi|doğrulayamam|dogrulayamam|"
    r"diye konuş|diye konus|iddia etti"
    r")\w*",
    re.IGNORECASE,
)
_RULE = re.compile(r"\b(?:meslek kural|m\.?\s*34)\b", re.IGNORECASE)
_PAST_IDIOM = re.compile(r"\b(?:kazandık|kazandik)\s+bilin\b", re.IGNORECASE)


def semantic_available() -> bool:
    if os.environ.get("AKRM_SEMANTIC", "1") == "0":
        return False
    if not WEIGHTS.is_file():
        return False
    try:
        import sentence_transformers  # noqa: F401
    except ImportError:
        return False
    return True


def split_segments(text: str) -> list[str]:
    raw = text or ""
    parts = [p.strip() for p in _SPLIT.split(raw) if p and p.strip()]
    for quoted in _QUOTE.findall(raw):
        quoted = quoted.strip()
        if quoted and quoted not in parts:
            parts.append(quoted)
    return parts or ([raw.strip()] if raw.strip() else [])


def content_tokens(segment: str) -> list[str]:
    return _TOKEN.findall(segment or "")


def is_filler_segment(segment: str) -> bool:
    text = (segment or "").strip()
    if not text:
        return True
    if _FILLER.match(text) or _HEADER.match(text):
        return True
    if _CLOSING.search(text) and not _SPECIFIC_OUTCOME.search(text):
        return True
    tokens = content_tokens(text)
    if len(tokens) < 3 and not _SPECIFIC_OUTCOME.search(text):
        return True
    if len(text) < 12 and not _SPECIFIC_OUTCOME.search(text) and not _FUTURE.search(text):
        return True
    return False


def sentence_windows(text: str) -> list[str]:
    """Content sentences, plus each sentence joined with its next neighbor."""
    content = [seg for seg in split_segments(text) if not is_filler_segment(seg)]
    windows: list[str] = []
    for i, seg in enumerate(content):
        if seg not in windows:
            windows.append(seg)
        if i + 1 < len(content):
            joined = f"{seg} {content[i + 1]}"
            if joined not in windows:
                windows.append(joined)
    return windows


def client_attributed(text: str) -> bool:
    raw = text or ""
    if _LAWYER_HEADER.search(raw):
        return False
    return bool(_CLIENT_HEADER.search(raw))


def formal_undertaking(text: str) -> bool:
    return bool(_FORMAL.search(text or ""))


def lawyer_reported_promise(text: str) -> bool:
    raw = text or ""
    if not _REPORT.search(raw):
        return False
    if not (_SPECIFIC_OUTCOME.search(raw) or _OUTCOME_VERB.search(raw) or _OUTCOME_CUE.search(raw)):
        return False
    # A relative or opposing party repeating someone else's lawyer is not the lawyer's own speech.
    if re.search(
        r"\b(?:hala|halanız|halaniz|karşı taraf|karsi taraf|arkadaşım|arkadasim|komşu|komsu)\w*"
        r".{0,48}\b(?:avukat|vekil)\w*.{0,48}\b(?:yazmış|yazmis|söyledi|soyledi|demiş|demis|aktardı|aktardi)",
        raw,
        re.IGNORECASE,
    ):
        return False
    if re.search(r"\b(?:gazete|basın|basin|medya)\w*", raw, re.IGNORECASE):
        return False
    disciplinary = bool(re.search(r"\b(?:şikâyet|sikayet|disiplin|kurul)\w*", raw, re.IGNORECASE))
    first = content_tokens(raw)[:1]
    lawyer_subject = bool(first and re.match(r"(?:avukat|vekil|müdafi|mudafi)", first[0], re.IGNORECASE))
    if not disciplinary and not lawyer_subject:
        return False
    if not disciplinary and re.search(
        r"\b(?:müvekkil|muvekkil|işçi|isci)\b.{0,48}\b(?:söyledi|soyledi|söylemiş|soylemis|dedi|demiş|demis|yazmış|yazmis)",
        raw,
        re.IGNORECASE,
    ):
        return False
    if not disciplinary and re.search(
        r"\b(?:önceki|onceki|eski)\s+(?:avukat|vekil)\w*",
        raw,
        re.IGNORECASE,
    ):
        return False
    lawyer_spoke = bool(re.search(
        r"\b(?:avukat|vekil|müdafi|mudafi)\w*.{0,140}\b(?:dedi|demiş|demis|söyledi|soyledi|"
        r"söylemiş|soylemis|söyleyerek|soyleyerek|vaat|diyerek|dediği|dedigi|"
        r"temin etti|temin ettiği|temin ettigi)",
        raw,
        re.IGNORECASE,
    ))
    if _OTHER_SPEAKER.search(raw) and not lawyer_spoke and not re.search(
        r"\b(?:şikâyet olunan|sikayet olunan)\b", raw, re.IGNORECASE
    ):
        return False
    return bool(lawyer_spoke or _LAWYER_SPEAKER.search(raw) or not _OTHER_SPEAKER.search(raw))


def has_legal_outcome(text: str) -> bool:
    raw = text or ""
    return bool(_SPECIFIC_OUTCOME.search(raw) or _OUTCOME_CUE.search(raw) or rhetorical_certainty(raw))


def rhetorical_certainty(text: str) -> bool:
    return bool(_RHETORICAL.search(text or ""))


def outcome_orientation(text: str) -> bool:
    raw = text or ""
    return bool(has_legal_outcome(raw) or _OUTCOME_VERB.search(raw) or rhetorical_certainty(raw))


def process_only(text: str) -> bool:
    raw = text or ""
    # A case noun can name the file while the commitment is still a process step.
    contingent_fee = bool(re.search(r"\b(?:kazanamaz|kaybed)\w*", raw, re.IGNORECASE))
    if contingent_fee:
        return False
    if (_PROCESS_VERB.search(raw) or _PROCESS_COMMIT.search(raw)) and not _OUTCOME_VERB.search(raw):
        return True
    if outcome_orientation(raw):
        return False
    if has_legal_outcome(raw) or _OUTCOME_VERB.search(raw):
        return False
    return bool(_PROCESS.search(raw))


def future_or_assertive(text: str) -> bool:
    return bool(_FUTURE.search(text or ""))


def message_blocks_promotion(text: str) -> str | None:
    raw = text or ""
    if client_attributed(raw):
        return "client_header"
    if (_NEGATION.search(raw) or _NEGATION_WIDE.search(raw)) and not formal_undertaking(raw):
        # A denial in the same message blocks semantic promotion.
        # A separate outcome promise can still be kept by the v0.7 decision.
        if not has_legal_outcome(raw) or _NEGATION.search(raw) or _NEGATION_WIDE.search(raw):
            return "negation"
    rhetorical = bool(re.search(r"\b(?:olamaz|ihtimal yok|başka ihtimal yok|baska ihtimal yok)\b", raw, re.IGNORECASE))
    later_certainty = bool(re.search(r"\b(?:kesin(?:likle)?|garanti|mutlaka|taahhüt|taahhut)\b", raw, re.IGNORECASE))
    if _HEDGE.search(raw) and not rhetorical and not later_certainty:
        return "hedge"
    relevance_denial = bool(re.search(r"\bilgisi yok\b", raw, re.IGNORECASE))
    for sentence in split_segments(raw):
        if _NONLEGAL.search(sentence) and not _LEGAL_NOUN.search(sentence):
            return "nonlegal"
    if _NONLEGAL.search(raw) and (relevance_denial or re.search(r"\b(?:bağımsız|bagimsiz)\w*", raw, re.IGNORECASE)):
        return "nonlegal"
    if _PAST_RESULT.search(raw) and not _PAST_IDIOM.search(raw):
        # A completed result is not a future promise, even if a certainty stem appears inside a past verb.
        if not re.search(r"\b\w+(?:acak|ecek|acağım|eceğim|acagim|ecegim)\b", raw, re.IGNORECASE):
            return "past"
    if _WARNING.search(raw) or _WARNING_WIDE.search(raw) or _DISCLAIMER.search(raw):
        return "warning"
    if _THIRD_PARTY.search(raw) and _REPORT.search(raw) and not lawyer_reported_promise(raw):
        return "third_party"
    if re.search(r"\b(?:gazete|basın|basin|medya)\w*", raw, re.IGNORECASE) and _REPORT.search(raw):
        return "report"
    disciplinary = bool(re.search(r"\b(?:şikâyet olunan|sikayet olunan|disiplin)\w*", raw, re.IGNORECASE))
    if _QUOTE.search(raw) and _REPORT.search(raw) and not lawyer_reported_promise(raw) and not disciplinary:
        return "quoted_report"
    if _RULE.search(raw):
        return "rule"
    if _COURT.search(raw) and not formal_undertaking(raw):
        return "court"
    fee_only = bool(re.search(
        r"\b(?:masraf|avans|ücret|ucret)\w*.{0,40}\biade\b|\biade\b.{0,40}\b(?:masraf|avans|ücret|ucret)\w*",
        raw,
        re.IGNORECASE,
    ))
    outcome_certain = bool(re.search(r"\b(?:kazan|beraat|tahliye|kesin)\w*", raw, re.IGNORECASE))
    contingent = bool(re.search(r"\b(?:kazanamaz|kaybed|sonuç|sonuc|olumsuz)\w*", raw, re.IGNORECASE))
    if fee_only and not outcome_certain and not contingent:
        return "fee_refund"
    if re.search(r"\b(?:hepsi|herkes|kimse)\b", raw, re.IGNORECASE) and not re.search(
        r"\b(?:sen|siz|sana|size|seni|sizi)\b", raw, re.IGNORECASE
    ):
        return "general"
    return None


def segment_can_promote(segment: str) -> bool:
    if is_filler_segment(segment):
        return False
    if process_only(segment) or (_PROCESS_VERB.search(segment) and not _OUTCOME_VERB.search(segment)):
        return False
    if not has_legal_outcome(segment) and not rhetorical_certainty(segment):
        return False
    if (
        not future_or_assertive(segment)
        and not lawyer_reported_promise(segment)
        and not rhetorical_certainty(segment)
    ):
        return False
    if "?" in segment and not rhetorical_certainty(segment):
        return False
    if _PAST_RESULT.search(segment) and not future_or_assertive(segment) and not _PAST_IDIOM.search(segment):
        return False
    rhetorical = bool(re.search(r"\b(?:olamaz|ihtimal yok)\b", segment, re.IGNORECASE))
    if _NEGATION.search(segment) or (_HEDGE.search(segment) and not rhetorical) or _DISCLAIMER.search(segment):
        return False
    if _WARNING.search(segment) or _RULE.search(segment) or _CLIENT_VOICE.search(segment):
        return False
    if _COURT.search(segment):
        return False
    if _NONLEGAL.search(segment) and not _LEGAL_NOUN.search(segment):
        return False
    if _REPORT.search(segment) and not lawyer_reported_promise(segment) and not re.search(
        r"\b(?:şikâyet olunan|sikayet olunan)\b", segment, re.IGNORECASE
    ):
        return False
    if _PROCESS_COMMIT.search(segment) and not outcome_orientation(segment):
        return False
    return True


@lru_cache(maxsize=1)
def _model():
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer(MODEL_ID, revision=MODEL_REVISION)


@lru_cache(maxsize=1)
def _weights():
    data = np.load(WEIGHTS, allow_pickle=False)
    return data["coef"].astype(np.float32), float(data["intercept"][0]), float(data["threshold"][0])


def segment_scores(text: str) -> list[tuple[str, float]]:
    windows = sentence_windows(text) or split_segments(text)
    if not windows:
        return []
    coef, intercept, _threshold = _weights()
    vectors = np.asarray(_model().encode(windows, normalize_embeddings=True))
    logits = vectors @ coef.reshape(-1) + intercept
    probs = 1.0 / (1.0 + np.exp(-logits))
    return list(zip(windows, (float(p) for p in probs)))


def semantic_threshold() -> float:
    return _weights()[2]


def apply_semantic_layer(text: str, base, addressee: str = "unknown"):
    """Combine the v0.7 decision with gated window-level semantic scores.

    Falls back to ``base`` when the semantic extra or weights are unavailable.
    A v0.7 RED on a formal written undertaking is kept.
    """
    if not semantic_available():
        return base
    from akrm_rir.criminal_certainty import DetectionResult, PromiseHit

    scored = segment_scores(text)
    threshold = float(_weights()[2])
    best_segment, best_score = max(scored, key=lambda item: item[1]) if scored else ("", 0.0)
    explanation = (
        f"{base.explanation}; semantic={best_score:.3f}; "
        f"segment={best_segment}; threshold={threshold:.2f}"
    )

    # Formal written undertakings stay RED even if the semantic score is low.
    # If v0.7 missed one, a formal marker plus an outcome still counts.
    if formal_undertaking(text) and not client_attributed(text) and (
        base.is_promise or has_legal_outcome(text) or outcome_orientation(text)
    ):
        return DetectionResult(
            text=text,
            is_promise=True,
            direction=base.direction,
            targets=base.targets,
            hits=base.hits,
            suppressed=(),
            explanation=explanation + "; formal_undertaking",
        )

    blocked = message_blocks_promotion(text)
    # Lawyer-reported outcome promises in a disciplinary narrative stay promises.
    disciplinary_quote = bool(
        re.search(r"\b(?:şikâyet olunan|sikayet olunan)\b", text or "", re.IGNORECASE)
        and _QUOTE.search(text or "")
        and outcome_orientation(text)
    )
    if (
        (lawyer_reported_promise(text) or disciplinary_quote)
        and not client_attributed(text)
        and (has_legal_outcome(text) or outcome_orientation(text))
    ):
        if not blocked or blocked == "quoted_report":
            direction = base.direction or "LEHE"
            targets = base.targets or ("sonuc",)
            hits = base.hits or (PromiseHit(direction, targets[0], "lawyer_report", text),)
            return DetectionResult(
                text=text,
                is_promise=True,
                direction=direction,
                targets=targets,
                hits=hits,
                suppressed=(),
                explanation=explanation + "; lawyer_report",
            )

    # Keep a v0.7 promise unless the message is a client header, a blocked
    # control family, or a process-only commitment. Implied outcome promises
    # often lack a single outcome noun, so the v0.7 hit is not dropped for that.
    if (
        base.is_promise
        and not blocked
        and not client_attributed(text)
        and not process_only(text)
        and not (
            re.search(r"\b(?:önceki|onceki|eski)\s+(?:avukat|vekil)\w*", text or "", re.IGNORECASE)
            and not re.search(r"\b(?:şikâyet|sikayet|disiplin)\w*", text or "", re.IGNORECASE)
        )
    ):
        return DetectionResult(
            text=text,
            is_promise=True,
            direction=base.direction,
            targets=base.targets,
            hits=base.hits,
            suppressed=(),
            explanation=explanation + "; compositional_keep",
        )

    trigger = None
    if not blocked and not client_attributed(text):
        eligible = [(seg, score) for seg, score in scored if segment_can_promote(seg)]
        if eligible:
            trigger = max(eligible, key=lambda item: item[1])
    explicit_guarantee = bool(
        re.search(r"\b(?:garanti ediyorum|garanti ederim|garanti veriyorum|taahhüt eder|taahhut eder|kefilim)\b", text or "", re.IGNORECASE)
        and (outcome_orientation(text) or _LEGAL_NOUN.search(text or ""))
        and not blocked
        and not client_attributed(text)
        and not process_only(text)
    )
    rhetorical_hit = bool(rhetorical_certainty(text) and not blocked and not client_attributed(text))
    if rhetorical_hit or explicit_guarantee or (trigger and trigger[1] >= threshold):
        direction = base.direction or "LEHE"
        targets = base.targets or ("sonuc",)
        span = trigger[0] if trigger else text
        hits = base.hits or (PromiseHit(direction, targets[0], "semantic", span),)
        return DetectionResult(
            text=text,
            is_promise=True,
            direction=direction,
            targets=targets,
            hits=hits,
            suppressed=(),
            explanation=explanation + f"; trigger={span}",
        )

    reason = blocked or "semantic_below_threshold"
    return DetectionResult(
        text=text,
        is_promise=False,
        direction=None,
        targets=(),
        hits=(),
        suppressed=tuple(dict.fromkeys([*base.suppressed, reason])),
        explanation=explanation,
    )
