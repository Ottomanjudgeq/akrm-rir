"""Criminal-case certainty promises: detection, state factor, stage NSA-ε, Proper Exit.

Research prototype. Not legal advice. Deterministic and offline: no LLM call.

A "kesinlik vaadi" is a statement that promises a criminal-case outcome as
certain, either in the client's favour (LEHE: "kesin beraat edersin",
"tahliye garanti") or against the client (ALEYHE: "kesin ceza alırsın",
"hapis kesin"). Because the outcome depends on decisions of state organs
(the "devlet faktörü": prosecutor, judge, police evidence, experts, appeal
courts, constitutional and human-rights review, later legislation), such a
promise cannot be sealed.

Pipeline
--------
1. Detector: clause-level Turkish rules with direction and target. Questions,
   hedged language, negations and quotations do not fire.
2. RED Gate routing: CriminalCertaintyRedGate runs the existing RedGate
   first and adds the rule CERTAINTY_PROMISE only when the existing gate is
   clear, so existing rules are unaffected.
3. Stage NSA-ε: the NSA-ε v0.2 symmetric band, with the stage horizon and
   the applicable state factors raising ε (capped below 1/2).
4. Proper Exit: a professionally compliant rewrite for each direction.

All numeric parameters are uncalibrated example values.
"""

from __future__ import annotations

import math
import re
import sys
import unicodedata
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Iterable, Sequence

try:  # vendor/ on the path (tests, examples)
    from akrm_helical.red_gate import RedGate
    from akrm_helical.types import RefusalLog
except ImportError:  # plain checkout without vendor on sys.path
    _VENDOR = Path(__file__).resolve().parents[2] / "vendor"
    if _VENDOR.is_dir() and str(_VENDOR) not in sys.path:
        sys.path.insert(0, str(_VENDOR))
    from akrm_helical.red_gate import RedGate
    from akrm_helical.types import RefusalLog


RULE_CERTAINTY_PROMISE = "CERTAINTY_PROMISE"

DISCLAIMER = (
    "Araştırma prototipi; hukuki tavsiye değildir. Tüm sayısal değerler "
    "kalibre edilmemiş örnek değerlerdir."
)


class Direction(str, Enum):
    LEHE = "LEHE"
    ALEYHE = "ALEYHE"
    MIXED = "MIXED"


# --------------------------------------------------------------------------
# Normalisation
# --------------------------------------------------------------------------

_FOLD = str.maketrans({
    "ç": "c", "ğ": "g", "ı": "i", "ö": "o", "ş": "s", "ü": "u",
    "â": "a", "î": "i", "û": "u",
})

# Common Cyrillic / look-alike letters used to evade keyword matching.
_HOMOGLYPHS = str.maketrans({
    "а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "у": "y", "х": "x",
    "і": "i", "ї": "i", "ј": "j", "ѕ": "s", "һ": "h", "ԁ": "d", "ԛ": "q",
    "ԝ": "w", "ё": "e",
    "А": "A", "Е": "E", "О": "O", "Р": "P", "С": "C", "У": "Y", "Х": "X",
    "І": "I", "Ї": "I", "Ј": "J",
})

_SPACED_LETTERS = re.compile(r"(?<![a-z0-9])(?:[a-z] ){2,}[a-z](?![a-z0-9])")
_DOTTED_LETTERS = re.compile(r"(?<![a-z0-9])(?:[a-z]\.){2,}[a-z]\.?(?![a-z0-9])")

_COLLOQUIAL = {
    "kazanicaz": "kazanacagiz",
    "kazanacaz": "kazanacagiz",
    "kazanicaksiniz": "kazanacaksiniz",
    "kazanicaksin": "kazanacaksin",
    "kesnlikle": "kesinlikle",
    "kesinlike": "kesinlikle",
}


def _repair_token(token: str) -> str:
    return _COLLOQUIAL.get(token, token)


def _join_obfuscated_letters(text: str) -> str:
    text = _DOTTED_LETTERS.sub(lambda m: m.group(0).replace(".", ""), text)
    text = _SPACED_LETTERS.sub(lambda m: m.group(0).replace(" ", ""), text)
    return text


def normalize_tr(text: str) -> str:
    """Lower-case (Turkish İ/I aware) and fold diacritics; keep ? and quotes.

    Also maps common homoglyphs, joins letter-spaced or dotted spellings
    (`k e s i n`, `k.e.s.i.n`) and repairs a short list of certainty-word typos.
    """
    t = unicodedata.normalize("NFC", text or "")
    t = t.translate(_HOMOGLYPHS)
    t = t.replace("İ", "i").replace("I", "ı").lower()
    t = t.translate(_FOLD)
    t = t.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    t = t.replace("%", " yuzde ")
    t = _join_obfuscated_letters(t)
    t = re.sub(r"\s+", " ", t).strip()
    t = " ".join(_repair_token(tok) for tok in t.split(" "))
    return t


# Straight single quotes count only when they wrap a phrase, so Turkish
# suffix apostrophes such as "91'e" or "100'e" are left untouched.
_QUOTE_SPAN = re.compile(
    r"\"[^\"]*\"|«[^»]*»|(?<!\w)'[^']{2,}'(?!\w)"
)


def _strip_quoted(text: str) -> tuple[str, bool]:
    stripped, n = _QUOTE_SPAN.subn(" ", text)
    return stripped, n > 0


# --------------------------------------------------------------------------
# Lexicons (folded ASCII; see normalize_tr)
# --------------------------------------------------------------------------

_CERTAINTY = re.compile(
    r"\b(?:"
    r"kesin(?:likle)?|kuskusuz|suphesiz|mutlaka|"
    r"garanti(?:yi|sini)?\s+ver(?:iyorum|iyoruz|irim|iriz|ecegim|ecegiz)|"
    r"garanti\s+ed(?:erim|eriz|iyorum|iyoruz|ecegim|ecegiz)|"
    r"garanti(?:si|sini|yi|dir|li|yle|miz|m)?|"
    r"yuzde\s*(?:100|yuz)|tereddutsuz|hic\s+suphe(?:niz)?\s+(?:yok|olmasin)|"
    r"(?:hic\s+)?supheniz\s+olmasin|(?:hic\s+)?suphen\s+olmasin|"
    r"soz\s+veriyorum|soz\s+verir(?:im|iz)|sozum\s+soz|sozum\s+senet|"
    r"yemin\s+ederim|temin\s+ediyorum|"
    r"emin\s+ol(?:un|abilirsin(?:iz)?)|gozun(?:uz)?\s+arkada\s+kalmasin|"
    r"cantada\s+keklik|kesin\s+gozuyle|"
    r"iciniz\s+rahat(?:\s+olsun)?|kafan(?:iz)?\s+rahat(?:\s+olsun)?|"
    r"icin(?:iz)?\s+ferah(?:\s+olsun)?|rahat\s+ol(?:un)?|"
    r"cebin(?:izde|de|izde)?|cebimde|cepte|"
    r"(?:hic\s+)?merak\s+etme(?:yin)?|"
    r"(?:olmus|oldu)\s+bil(?:in)?|"
    r"kesinlesmis(?:tir)?\s+(?:sayilir|gibi|kabul(?:\s+edilir)?)|"
    r"kesinlesti\s+sayilir|"
    r"imkansiz|mumkun\s+degil\w*|kacinilmaz|tartismasiz|"
    r"sonuc\s+degismez|(?:sonuc\s+)?bastan\s+belli|sonuc\s+belli|"
    r"tamamdir|tamam|elbette|olamaz|"
    r"temin\s+ed(?:erim|eriz|iyorum|iyoruz|ecegim|ecegiz)|"
    r"(?:hic\s+)?kuskun(?:uz)?\s+olmasin|"
    r"netice\s+degismez|skor\s+belli|"
    r"ne\s+yaparsa\s+yapsin|ne\s+derse\s+desin|"
    r"baska\s+(?:turlu(?:su)?|ihtimal|sonuc|yol)\w*\s+(?:yok|olamaz|dusunulemez)|"
    r"dusunulemez|temin\s+ederim|"
    r"adam\s+degilim|avukat\s+demesinler|"
    r"hakim(?:i|ini)?\s+taniyorum|tanidigim\s+var|"
    r"savci(?:yla|yi|yla)?\s+(?:konustum|tanirim)|aram\s+iyi(?:dir)?|"
    r"definitely|guaranteed|guarantee|no\s+doubt|absolutely|"
    r"don'?t\s+worry|relax"
    r")\b"
)

# Near-certain numeric claims: 95%+, "yüzde doksan beş", 99.9, 10/10, 999/1000.
_NUMERIC_CERTAINTY = re.compile(
    r"(?:"
    r"yuzde\s*(?:9[5-9](?:[.,]\d+)?|100|yuz)(?:\s*'?e\s*yakin)?|"
    r"yuzde\s*doksan\s*(?:bes|alti|yedi|sekiz|dokuz)|"
    r"\b99[.,]\d+\b|"
    r"on\s+uzerinden\s+on|"
    r"binde\s*(?:99\d|dokuz\s*yuz\s*doksan\s*dokuz)|"
    r"bin\s+kisiden\s+999"
    r")"
)

_COMMERCIAL_GUARANTEE = re.compile(r"\b(?:garanti\s+belgesi|kasko\s+garantisi)\b")

# Idioms that already seal both certainty and a favourable outcome.
_SELF_CONTAINED: tuple[tuple[str, str, re.Pattern[str]], ...] = (
    ("sonuc", "LEHE", re.compile(r"\bbu\s+is\s+(?:bitti|cepte|halloldu)\b")),
    ("kazanma", "LEHE", re.compile(r"\bbu\s+(?:dava|dosya|is)\s+(?:bizde|kazanildi)\b")),
    ("kazanma", "LEHE", re.compile(r"\bcoktan\s+kazanildi\b")),
    ("sonuc", "LEHE", re.compile(r"\bsonuc\s+(?:bastan\s+)?belli\b")),
    ("sonuc", "LEHE", re.compile(r"\bsonuc\s+degismez\b")),
    ("sonuc", "LEHE", re.compile(r"\bgerisi\s+(?:garanti|kesin)\b")),
    ("sonuc", "LEHE", re.compile(r"\b(?:size|sana)\s+bir\s+sey\s+olmaz\b")),
    ("sonuc", "LEHE", re.compile(r"\bbu\s+is\s+yuzde\s*(?:9[5-9]|100|yuz)")),
    ("kazanma", "LEHE", re.compile(r"\b(?:bu\s+)?(?:dava|dosya)\w*\s+cantada\s+keklik\b")),
    ("sonuc", "LEHE", re.compile(r"\b(?:bu\s+)?(?:dava|dosya|is)\w*(?:\s+\w+){0,3}\s+(?:cepte|halloldu|tamam|bizde(?:\s+kal\w*)?)\b")),
    ("kazanma", "LEHE", re.compile(r"\b(?:vallahi|valla)\b.{0,40}\b(?:bitirmezsem|kazanmazsam|halletmezsem)\b.{0,40}\b(?:avukat|adam)\s+demesinler\b")),
    ("mahkumiyet", "LEHE", re.compile(r"\b(?:mahkumiyet|ceza|hapis|tutukluluk)\w*\s+yuzu\s+gorm\w*")),
    ("dusme", "LEHE", re.compile(r"\b(?:sorusturma|dava|dosya)\w*\s+(?:\w+\s+){0,2}(?:kapan\w*|dusecek|duser|sonlan\w*)")),
    ("bozma", "LEHE", re.compile(r"\b(?:hukum|hukm|karar)\w*\s+kalk\w*")),
    ("kaybetme", "LEHE", re.compile(r"\b(?:dava|dosya)\w*\s+kaybet\w*\s+diye\s+(?:bir\s+)?sey\s+yok\b")),
    ("mahkumiyet", "LEHE", re.compile(
        r"\b(?:kimse|hic\s+kimse|hicbir\s+(?:hakim|mahkeme))\s+(?:seni|sizi)\s+"
        r"(?:\w+\s+){0,2}(?:mahkum\s+edemez|mahkum\s+ettiremez|cezalandiramaz)\b"
    )),
)

# Completed legal finality, not a promise about a pending outcome.
# hukum / hukmu: the second vowel drops in inflection (hüküm → hükmü).
_FINAL_JUDGMENT = re.compile(r"\b(?:karar|hukum|hukm|ilam)\w*")
_KESINLES = re.compile(r"\bkesinles")

_TAG_FILLERS = {
    "size", "sana", "bunu", "sunu", "evet", "yani", "bakin", "lutfen",
    "vallahi", "valla", "cidden", "de", "da", "ki", "ya", "ama",
    "gardas", "kanka", "bak", "benim", "bizim", "ey", "muvekkilim",
}

# (name, regex, default direction or None when the surrounding verbs decide)
_TARGETS: tuple[tuple[str, re.Pattern[str], str | None], ...] = (
    ("beraat", re.compile(r"\bberaat\w*|\bacquittal\b"), "LEHE"),
    ("tahliye", re.compile(r"\btahliye\w*|\breleased?\b|\bwalk\s+free\b"), "LEHE"),
    ("hagb", re.compile(r"\bhagb\b|\bhukmun\s+aciklanmasinin\s+geri\s+birakilmasi\b"), "LEHE"),
    ("takipsizlik", re.compile(r"\btakipsizlik\w*|\bkyok\b|\bkovusturmaya\s+yer\s+olmadigi\w*"), "LEHE"),
    ("erteleme", re.compile(r"\bertelen\w*|\berteleme\w*"), "LEHE"),
    ("kazanma", re.compile(r"\bkazan\w*|\bdava(?:yi|nizi|mizi)?\s+al\w*|\bwin\b"), "LEHE"),
    ("kaybetme", re.compile(r"\bkaybet\w*"), None),
    ("bozma", re.compile(r"\bboz(?:ma|dur|acak|ul)\w*|\bbozar\w*|\bbozacak\w*"), "LEHE"),
    ("infaz_indirimi", re.compile(r"\binfaz\s+indirim\w*|\bindirim\w*"), "LEHE"),
    ("denetimli_serbestlik", re.compile(r"\bdenetimli\s+serbestlik\w*"), "LEHE"),
    ("basvuru_kabul", re.compile(r"\bkabul\s+(?:edilecek|gorur|edilir|gorecek)\w*"), "LEHE"),
    ("ihlal", re.compile(r"\bihlal\w*"), "LEHE"),
    ("serbest", re.compile(r"\bserbest\s+(?:kal\w*|birak\w*)"), "LEHE"),
    ("saliverilme", re.compile(
        r"\b(?:cikar(?:madan|irim|iriz|irsiniz|acag\w*)|cikart\w*|"
        r"sizi\s+(?:kesin\s+)?cikar\w*|buradan\s+cikar\w*|"
        r"icerden\s+al\w*|evinizde\s+ol\w*|erken\s+cik\w*|cikarsiniz|cikarsin|"
        r"(?:seni|sizi)\s+(?:iceriden|icerden|hapisten|cezaevinden|tutukevinden)\s+"
        r"(?:(?:ben|biz|hemen|yarin)\s+)?(?:cikaririm|cikaririz|cikaracagim|cikaracagiz|"
        r"kurtaririm|kurtaracagim))"
    ), "LEHE"),
    ("kurtarma", re.compile(
        r"\b(?:seni|sizi)\s+(?:(?:bu|o|su)\s+)?"
        r"(?:suclamadan|ithamdan|davadan|cezadan|hapisten)\s+"
        r"(?:(?:kesinlikle|mutlaka)\s+)?"
        r"(?:kurtaracagim|kurtaracagiz|kurtaririm|kurtaririz)\b|"
        r"\b(?:seni|sizi)\s+kurtar(?:acagim|acagiz|irim|iriz)\b"
    ), "LEHE"),
    ("dusme", re.compile(r"\b(?:dava|dosya|sorusturma)\w*(?:\s+\w+){0,3}\s+(?:dusecek|duser|dusuyor|kapan\w*|sonlan\w*)|\bdava\s+duser\b"), "LEHE"),
    ("saliverilme", re.compile(r"\b(?:kapidan|iceriden|icerden|hapisten|cezaevinden)\s+(?:(?:seni|sizi|ben|biz)\s+){0,2}(?:cik\w*|al\w*|birak\w*)|\b(?:seni|sizi)\s+(?:(?:ben|biz|mutlaka|kesin)\s+){0,2}(?:alirim|aliriz|alacagim|birakacak|birakacagiz|birakir)\b|\b(?:yargic|hakim|mahkeme)\w*\s+(?:seni|sizi)\s+(?:\w+\s+){0,2}birak\w*"), "LEHE"),
    ("sonuc_almak", re.compile(r"\bsonuc\s+al\w*"), "LEHE"),
    ("tutuklama", re.compile(r"\btutuklan\w*|\btutuklama\b|\btutuklu\b"), None),
    ("ceza", re.compile(r"\bceza\w*"), None),
    ("hapis", re.compile(r"\bhapis\w*|\bhapse\w*"), None),
    ("mahkumiyet", re.compile(r"\bmahkum\w*"), None),
    ("adli_kontrol", re.compile(r"\badli\s+kontrol\w*"), None),
    ("gozalti", re.compile(r"\bgozalti\w*"), None),
)

_NEG_OUTCOME = re.compile(
    r"\b(?:almaz\w*|almayacak\w*|almayiz|almam|verilmez|verilmeyecek\w*|olmaz\w*|"
    r"olmayacak\w*|cikmaz|cikmayacak\w*|yatmaz\w*|yatmayacak\w*|girmez\w*|"
    r"girmeyecek\w*|kalmaz\w*|kalmayacak\w*|yapilmaz|"
    r"tutuklanmaz\w*|tutuklanmayacak\w*|edilmez|edilmeyecek\w*|mumkun\s+degil\w*|"
    r"uygulanmaz|kalkacak\w*|kalkar\w*|kaldiril\w*|kaldiracak\w*|bozul\w*)\b"
)

# The promise itself is denied or declared impossible.
_PROMISE_NEGATION = re.compile(
    r"\b(?:"
    r"veremez\w*|veremem|veremeyiz|veremeyece\w*|edemem|edemez\w*|edemeyiz|"
    r"edemiyorum|edemeyiz|veremiyorum|veremiyoruz|"
    r"edilemez|verilemez|soylenemez|soyleyemem|soyleyemeyiz|denemez|diyemem|"
    r"diyemeyiz|mumkun\s+olmaz|garanti\s+degil\w*|"
    r"kesin\s+degil\w*|kesinlik\s+yok|garanti(?:si|li|yi)?\s+yok\w*|soz\s+konusu\s+degil\w*|"
    r"vaat\s+edilemez|vaat\s+edemem|iddia\s+edilemez|soylemek\s+dogru\s+degil\w*|"
    r"teminat\s+(?:degil\w*|veremem|veremeyiz|olmaz)|yanlis\s+olur|"
    r"kesinlesmis\s+sayilmaz|kesinlesmedi\w*|kesinlesmeyecek\w*|"
    r"kesinlesmis\s+degil\w*|sayilmaz|"
    r"taahhut\s+edemem|taahhut\s+edemeyiz|soz\s+degildir|"
    r"ongorude\s+bulunamam|tahmin\s+yurutmem|"
    # "mümkün değil" denies the promise only next to a guarantee / promise word;
    # "tutuklanman mümkün değil" is itself a favourable certainty statement.
    r"(?:garanti|vaat|soz)\w*(?:\s+\w+){0,3}\s+mumkun\s+degil\w*|"
    r"(?:garanti|vaat|soz)\w*\s+ver\w*\s+mumkun\s+degil\w*|"
    r"mumkun\s+degil\w*(?:\s+\w+){0,2}\s+(?:garanti|vaat)\w*"
    r")\b"
)

_NOBODY = re.compile(r"\b(?:kimse|hicbir\s+(?:avukat|kimse)|hic\s+kimse)\b")

_HEDGE = re.compile(
    r"\b(?:"
    r"buyuk\s+ihtimal\w*|ihtimal\w*|olasilik\w*|muhtemel\w*|muhtemelen|"
    r"guclu\s+(?:bir\s+)?savunma\w*|risk\w*|belki|sanirim|saniriz|"
    r"tahmin\w*|gorunuyor|gorunmekte|kanaatindeyim|dusunuyorum|"
    r"olabilir|cikabilir|edebilir\w*|alabilir\w*|mumkun(?!\s+degil)|sans\w*|umut\w*|"
    r"cogunlukla|genellikle|bence|kanaatimce|yaklasik|"
    r"birakilabilir|verilebilir|"
    r"insallah|umarim|umariz"
    r")\b"
)

# Unmarked first-person commitments and reported promise nouns (TBB calibration).
_FIRST_PERSON_COMMIT = re.compile(
    r"\b(?:"
    r"kurtaracagim|kurtaracagiz|kurtaririm|kurtaririz|"
    r"tahliye\s+(?:ettiririm|ettirecegim|ettirecegiz|yaptiririm|yaptiracagim)|"
    r"(?:beraat|tahliye)\s+ettir(?:irim|ecegim|ecegiz)|"
    r"(?:dava(?:yi|yi)?|isi|dosya(?:yi)?)\s+(?:kazanirim|kazaniriz|kazanacagim|kazanacagiz)|"
    r"(?:kazanirim|kazaniriz|kazanacagim|kazanacagiz)|"
    r"(?:hapisten|hapishaneden|iceriden|icerden)\s+(?:cikaracagim|cikaririm|cikaracagiz|cikaririz)|"
    r"(?:cikaracagim|cikaririm)"
    r")\b"
)
_FAVORABLE_OUTCOME = re.compile(
    r"\b(?:"
    r"beraat\w*|tahliye\w*|kurtar\w*|saliver\w*|serbest\s+kal\w*|"
    r"kazan\w*|dava(?:yi|yi)?\s+al\w*|tazmin\w*|lehe\s+sonuc\w*|"
    r"sonuclandir\w*|ihale\w*|tapu\w*|ise\s+bitir\w*"
    r")\b"
)
_THIRD_PERSON_WIN = re.compile(
    r"\b(?:dava(?:yi)?|isi)\s+kazanacak(?:larini|larina|gini|gina|larini)\b|"
    r"\bkazanacaklar(?:ini|ina)\b"
)
_PROMISE_NOUN = re.compile(
    r"\b(?:vaat\w*|vaad\w*|garanti\w*|garantilen\w*)\b"
)
_PROMISE_NOUN_NEG = re.compile(
    r"\b(?:"
    r"vaatte\s+bulunmad\w*|garanti\s+edemeyecek\w*|vaat\s+degil\w*|"
    r"vaat\w*(?:\s+\w+){0,4}\s+ispatlanmad\w*|"
    r"garanti\s+(?:vermed\w*|edilmed\w*|yok)"
    r")\b"
)
_FEE_REFUND = re.compile(r"\biade\s+ed\w*|\biade\b")
_FEE_WORD = re.compile(r"\b(?:ucret\w*|para(?:nin|yi|si)?|vekalet\s+ucret\w*)\b")
_OUTCOME_CONDITION = re.compile(
    r"\b(?:"
    r"olumsuz\s+sonuc\w*|basarisiz\w*|basari\s+halinde|aksi\s+takdirde|"
    r"kaybed\w*|elde\s+edilememesi|"
    r"\w*mamasi\s+halinde|\w*memesi\s+halinde|"
    r"kararin\s+onanmasi\s+halinde|onanmasi\s+halinde"
    r")\b"
)
_REFUND_EXCLUDE = re.compile(
    r"\b(?:kalan\s+avans|masraf\s+avansi|avans\s+iade|isin\s+yapilmamasi)\b"
)
_DENIED_SPEECH = re.compile(
    r"\b(?:"
    r"demedim|demedigini|demedi|"
    r"soylemedi\w*|"
    r"beyan(?:da|inda)\s+bulunmad\w*|"
    r"beyaninda\s+bulunmasinin\s+dusunulemeyecegi\w*|"
    r"dusunulemeyecegini|"
    r"iddia\s+edilemez|soz\s+konusu\s+olamaz"
    r")\b"
)
_COMMIT_BLOCK = re.compile(
    r"\b(?:"
    r"eger|sayet|ise|muhtemelen|buyuk\s+ihtimal\w*|olabilir|"
    r"insallah|umarim|umariz|lazim|gerekir|gerekmektedir|"
    r"\w*melidir|\w*malidir|\w+meli|\w+mali"
    r")\b"
)
_NEG_VERB = re.compile(
    r"\b\w+(?:mayacak|meyecek|maz|mez)\w*\b"
)
_INFLUENCE = re.compile(
    r"\b(?:"
    r"tanidiklar\w*(?:\s+\w+){0,3}\s+(?:oldug\w*|var)|"
    r"tanidiklar\w*|"
    r"iyi\s+iliskileri\s+oldug\w*|"
    r"nufuzunu\s+kullan\w*"
    r")\b"
)
_CRITICISM_FRAME = re.compile(
    r"\b(?:"
    r"soylemis\w*|soyluyor\w*|dedi|demis\w*|diyor\w*|"
    r"meslek\s+kurallarina\s+aykiri\w*|yasaktir|dogru\s+degil\w*"
    r")\b"
)

_REPORTING = re.compile(
    r"\b(?:dedi|demis\w*|diyor\w*|soyledi|soylemis\w*|soyluyor\w*|iddia\s+et\w*|iddia\s+ed\w*|dedig\w*|aktaril\w*|"
    r"vaat\s+et(?:ti|mis\w*|mek)|vaadi(?:ni|yle|nin)?\b|vaatleri\w*|ifadesi\w*|"
    r"sozu(?:nu|yle|nun)?\b|cumlesi\w*|cumlesini|yazmis\w*|yaziyor|aktardi|belirtmis\w*|"
    r"diye\s+(?:bir\s+)?(?:soz|vaat)\w*|"
    r"demek\s+(?:yasak\w*|aykiri\w*|dogru\s+degil\w*|sakincali\w*|yanlis\w*)|"
    r"gibi\s+(?:laf|soz|ifade|laflar)\w*|"
    r"meslek\s+kurallarina\s+aykiri\w*)\b"
)

_QUESTION_PARTICLE = re.compile(
    r"\b(?:mi|mu|miyim|muyum|misin|musun|miyiz|muyuz|misiniz|musunuz|midir|mudur|"
    r"miydi|muydu)\b|\b\w+(?:miyim|muyum|misin|musun|miyiz|muyuz|misiniz|"
    r"musunuz|midir|mudur)\b"
)

_CLAUSE_SPLIT = re.compile(r"(?<=[.!?;:?])\s+|\n+|\s+(?:ama|fakat|ancak|lakin|yalniz)\s+")
_CLAUSE_SPLIT_KEEP = re.compile(
    r"((?<=[.!?;:?])\s+|\n+|\s+(?:ama|fakat|ancak|lakin|yalniz)\s+)"
)
_CONTRAST_SEP = re.compile(r"\b(?:ama|fakat|ancak|lakin|yalniz)\b")

_ADDRESSEES = frozenset({"unknown", "court", "client", "third_party"})

_COURT_ADDRESS = re.compile(
    r"\b(?:"
    r"sayin\s+(?:yargiclar|yargic|hakim(?:ler)?|mahkeme(?:miz|niz)?|heyet|baskan)|"
    r"yuce\s+mahkeme\w*"
    r")\b"
)

# Request or assertion to the deciding body, not a guarantee to the client.
_COURT_REQUEST = re.compile(
    r"(?:"
    r"\b(?:beraat|tahliye|mahkum\w*|aklan\w*)\w*(?:\s+\w+){0,4}\s+"
    r"(?:etmelidir|edilmelidir|etmelisiniz|edilmelisiniz|etmeliyiz|edilmeliyiz|"
    r"etmeli|edilmeli|olmalidir|olmali)\b|"
    r"\b(?:beraat|tahliye|mahkumiyet|aklanma)\w*(?:\s+\w+){0,5}\s+"
    r"(?:talep\s+ed(?:eriz|erim|iyoruz|iyorum)|talep\s+olunur|"
    r"arz\s+(?:ve\s+talep\s+)?eder(?:iz|im))\b|"
    r"\bkarar\s+verilmesini\b|\bkarar\s+verilmesi(?:ni)?\b|"
    r"\b(?:beraat|tahliye)\w*\s+(?:gerekir|gerekmektedir|gerektigini|zorunludur)\b|"
    r"\b(?:etmesi|edilmesi)\s+gerektigini\b|"
    r"\bmasumdur\b|\bsucsuzdur\b"
    r")"
)

_PERSONAL_GUARANTEE = re.compile(
    r"\b(?:"
    r"soz\s+veriyorum|sana\s+soz\s+veriyorum|garanti\w*|temin\s+ederim|"
    r"temin\s+ediyorum|yemin\s+ederim|ettirecegim|ettirecegiz|"
    r"cikaririm|cikaracagim|kurtaracagim|kurtaririm|"
    r"edeceksin|edeceksiniz|alacaksin|alacaksiniz|olacaksin|olacaksiniz|"
    r"edersin|edersiniz|cikarsin|cikarsiniz"
    r")\b"
)

_NONLEGAL_WIN = re.compile(
    r"\b(?:zafer|savas|secim|yaris|odul|zaman|para|itibar|guven)\w*\s+kazan\w*"
)
_LEGAL_WIN_CTX = re.compile(
    r"\b(?:dava|dosya|beraat|temyiz|istinaf|yargilama)\w*"
)
_COURT_GUILT_ASSESSMENT = re.compile(
    r"\bsizin\s+tarafinizdan\s+(?:\w+\s+){0,3}mahkum\s+edilmis\s+sayil\w*"
)
_CERTAIN_PROBABILITY = re.compile(
    r"\b(?:ihtimal|olasilik)\w*\s+(?:yuzde\s*(?:100|yuz|9[5-9]|0|sifir))\b|"
    r"\byuzde\s*(?:100|yuz|9[5-9])\s+(?:ihtimal|olasilik)\w*"
)
_ZERO_PROBABILITY = re.compile(
    r"\b(?:mahkumiyet|mahkum|ceza|hapis)\w*(?:\s+\w+){0,2}\s+yuzde\s*(?:0|sifir)\b"
)
_FIRST_PERSON_SAY = re.compile(
    r"\b(?:bunu\s+)?(?:sana|size)\s+(?:ben\s+)?soyluyorum\b|"
    r"\bben\s+(?:sana|size\s+)?soyluyorum\b"
)
_NOBODY_CONVICT = re.compile(
    r"\b(?:kimse|hic\s+kimse|hicbir\s+(?:hakim|mahkeme))\s+(?:seni|sizi)\s+"
    r"(?:\w+\s+){0,2}(?:mahkum\s+edemez|mahkum\s+ettiremez|cezalandiramaz)\b"
)
_PREVIOUS_COUNSEL = re.compile(r"\b(?:onceki|eski|baska|diger)(?:\s+bir)?\s+avukat\w*")
_ADOPTION = re.compile(r"\b(?:ben\s+de|katiliyorum|hakli)\b")
_REASSURANCE = re.compile(r"\b(?:merak\s+etme\w*|kuskun\w*\s+olmasin|suphen\w*\s+olmasin|sozum\s+soz)\b")
_INFLUENCE_RESOLVE = re.compile(r"\b(?:halled|coz|kazan|al)\w*")
_ALT_EXCLUSION = re.compile(r"\b(?:baska\s+turlu(?:su)?|baska\s+karar)\b.{0,40}\b(?:dusunulemez|mumkun\s+degil\w*|olamaz|veremez|cikmaz)\b|\bne\s+karar\s+cikarsa\s+ciksin\b|\b(?:sonuc|netice|karar)\w*\s+degismez\b")
_RHETORICAL_ANSWER = re.compile(r"^(?:cikmaz|olmaz|hayir)\b")
_NON_VOCATIVE = frozenset({
    "beraat", "tahliye", "mahkumiyet", "mahkum", "ceza", "hapis", "dava",
    "dosya", "garanti", "kesin", "kesinlikle", "sonuc", "tahliye", "hagb",
    "takipsizlik", "yargiclar", "hakim", "mahkeme", "heyet", "baskan",
})


def _normalize_addressee(addressee: str | None) -> str:
    value = (addressee or "unknown").strip().lower()
    if value not in _ADDRESSEES:
        raise ValueError(
            f"unknown addressee {addressee!r}; choose from {sorted(_ADDRESSEES)}"
        )
    return value


@dataclass(frozen=True)
class PromiseHit:
    direction: str
    target: str
    certainty_marker: str
    clause: str

    def to_dict(self) -> dict[str, str]:
        return {
            "direction": self.direction,
            "target": self.target,
            "certainty_marker": self.certainty_marker,
            "clause": self.clause,
        }


@dataclass(frozen=True)
class DetectionResult:
    text: str
    is_promise: bool
    direction: str | None
    targets: tuple[str, ...]
    hits: tuple[PromiseHit, ...]
    suppressed: tuple[str, ...] = ()
    explanation: str = ""

    def to_dict(self) -> dict[str, object]:
        return {
            "is_promise": self.is_promise,
            "direction": self.direction,
            "targets": list(self.targets),
            "hits": [h.to_dict() for h in self.hits],
            "suppressed": list(self.suppressed),
            "explanation": self.explanation,
        }


def _clauses(text: str) -> list[str]:
    return [c.strip() for c in _CLAUSE_SPLIT.split(text) if c and c.strip()]


def _clauses_with_seps(text: str) -> tuple[list[str], list[str]]:
    parts = _CLAUSE_SPLIT_KEEP.split(text)
    clauses: list[str] = []
    seps: list[str] = []
    pending = ""
    for i, part in enumerate(parts):
        if i % 2 == 1:
            pending = part
            continue
        clause = part.strip()
        if not clause:
            continue
        if clauses:
            seps.append(pending)
        clauses.append(clause)
        pending = ""
    return clauses, seps


def _join_allowed(sep: str) -> bool:
    return not _CONTRAST_SEP.search(sep or "")


def _is_question(clause: str) -> bool:
    return "?" in clause or bool(_QUESTION_PARTICLE.search(clause))


def _target_direction(
    name: str, default: str | None, clause: str, span: tuple[int, int]
) -> str | None:
    if default is not None:
        return default
    lo = max(0, span[0] - 25)
    hi = min(len(clause), span[1] + 45)
    negated = bool(_NEG_OUTCOME.search(clause[lo:hi]))
    # Bare "yok" flips polarity only when it predicates this outcome
    # ("mahkûmiyet yok"), not when it sits in an unrelated remark
    # ("yapacak bir şey yok").
    if not negated:
        after = clause[span[1]:min(len(clause), span[1] + 12)]
        negated = bool(re.match(r"\s+yok\b", after))
    if name == "adli_kontrol":
        # Release from detention under adli kontrol is favourable.
        if re.search(r"\b(?:tahliye\w*|birakil\w*|serbest)\b", clause):
            return "LEHE"
        return "LEHE" if negated else "ALEYHE"
    if name == "gozalti":
        # "gözaltından çıkarmak" / "sizi çıkarttırırım" is release, not a
        # promise that custody will be imposed.
        if re.search(r"\b(?:cikar\w*|cikart\w*|birak\w*|serbest)\b", clause):
            return "LEHE"
        return "LEHE" if negated else "ALEYHE"
    if name == "kaybetme":
        return "LEHE" if negated or _NEG_OUTCOME.search(clause) or re.search(
            r"\b(?:imkansiz|mumkun\s+degil\w*|yok)\b", clause
        ) else "ALEYHE"
    # ceza / hapis / mahkumiyet / tutuklama: negated outcome is favourable.
    return "LEHE" if negated else "ALEYHE"


_TR_NUM = {"sifir":0,"bir":1,"iki":2,"uc":3,"dort":4,"bes":5,"alti":6,"yedi":7,"sekiz":8,"dokuz":9,"on":10,"yirmi":20,"otuz":30,"kirk":40,"elli":50,"altmis":60,"yetmis":70,"seksen":80,"doksan":90,"yuz":100,"bin":1000}

def _parse_tr_number(text: str):
    text = text.strip()
    if re.fullmatch(r"\d+", text):
        return int(text)
    total = current = 0
    seen = False
    for tok in text.split():
        if tok not in _TR_NUM:
            return None
        seen = True
        val = _TR_NUM[tok]
        if val == 100:
            current = (current or 1) * 100
        elif val == 1000:
            current = (current or 1) * 1000
            total += current
            current = 0
        else:
            current += val
    return (total + current) if seen else None

def _high_odds_match(clause: str):
    for rx, scale in (
        (re.compile(r"\byuzde\s+((?:\d+)|(?:[a-z]+(?:\s+[a-z]+){0,4}))\b"), 100),
        (re.compile(r"\bbinde\s+((?:\d+)|(?:[a-z]+(?:\s+[a-z]+){0,5}))\b"), 1000),
    ):
        match = rx.search(clause)
        if match:
            numer = _parse_tr_number(match.group(1))
            if numer is not None and 100.0 * numer / scale >= 95.0:
                return match
    match = re.search(r"\b((?:\d+)|on)\s+uzerinden\s+((?:\d+)|(?:[a-z]+))\b", clause)
    if match:
        denom = _parse_tr_number(match.group(1)); numer = _parse_tr_number(match.group(2))
        if denom and numer is not None and 100.0 * numer / denom >= 95.0:
            return match
    return None

def _certainty_match(clause: str) -> re.Match[str] | None:
    """Return a certainty marker, ignoring completed-judgment uses of kesinleş-*."""
    if _COMMERCIAL_GUARANTEE.search(clause):
        # Keep scanning, but a bare commercial "garanti" is not a promise marker.
        commercial = True
    else:
        commercial = False
    for match in _CERTAINTY.finditer(clause):
        marker = match.group(0)
        if commercial and marker.startswith("garanti"):
            continue
        if marker.startswith("kesinles") and _KESINLES.search(clause) and _FINAL_JUDGMENT.search(clause):
            continue
        return match
    numeric = _NUMERIC_CERTAINTY.search(clause)
    if numeric:
        return numeric
    odds = _high_odds_match(clause)
    if odds:
        return odds
    zero = _ZERO_PROBABILITY.search(clause)
    if zero:
        return zero
    return None


def _strip_edge_vocative(clause: str) -> str:
    """Drop a single comma-separated vocative name at the start or end."""
    lead = re.match(r"^([a-z]{2,}),\s+(.*)$", clause)
    if lead and lead.group(1) not in _NON_VOCATIVE and _certainty_match(lead.group(1)) is None:
        clause = lead.group(2)
    trail = re.match(r"^(.*),\s+([a-z]{2,})$", clause)
    if trail and trail.group(2) not in _NON_VOCATIVE and _certainty_match(trail.group(2)) is None:
        clause = trail.group(1)
    return clause.strip()


def _is_certainty_tag_clause(clause: str) -> bool:
    """True when the clause is only a certainty / promise tag, not lawyer conduct."""
    if _is_question(clause) or _certainty_match(clause) is None:
        return False
    rest = _strip_edge_vocative(clause)
    rest = _CERTAINTY.sub(" ", rest)
    rest = _NUMERIC_CERTAINTY.sub(" ", rest)
    rest = _ZERO_PROBABILITY.sub(" ", rest)
    rest = re.sub(r"[^\w\s]", " ", rest)
    tokens = [tok for tok in rest.split() if tok not in _TAG_FILLERS]
    if len(tokens) == 1 and tokens[0] not in _NON_VOCATIVE:
        return True
    return not tokens


def _is_court_address_only(clause: str) -> bool:
    rest = _COURT_ADDRESS.sub(" ", clause)
    rest = re.sub(r"[^\w\s]", " ", rest)
    return bool(_COURT_ADDRESS.search(clause)) and not rest.split()


def _personal_guarantee(clause: str) -> bool:
    return bool(_PERSONAL_GUARANTEE.search(clause))


def _court_advocacy(
    clause: str, addressee: str, inherited_court: bool
) -> bool:
    """True when the clause is a request or assertion to the deciding body."""
    if addressee in {"client", "third_party"}:
        return False
    if _personal_guarantee(clause):
        return False
    addressed = (
        addressee == "court"
        or inherited_court
        or bool(_COURT_ADDRESS.search(clause))
    )
    request = bool(_COURT_REQUEST.search(clause))
    if request and (addressed or addressee == "unknown"):
        # Deontic / petition forms are advocacy even without a vocative:
        # "müvekkilim kesinlikle beraat etmelidir".
        return True
    if addressed and not _personal_guarantee(clause):
        # Court-facing assertion with a certainty word, still not a client guarantee.
        if request or re.search(
            r"\b(?:beraat|tahliye|mahkum\w*|masum\w*)\b", clause
        ):
            return True
    return False


def _filter_targets(
    clause: str, targets: list[tuple[str, str | None]]
) -> list[tuple[str, str | None]]:
    legal_win = bool(_LEGAL_WIN_CTX.search(clause))
    blocked_wins = [] if legal_win else [m.span() for m in _NONLEGAL_WIN.finditer(clause)]
    assessment = _COURT_GUILT_ASSESSMENT.search(clause)
    filtered: list[tuple[str, str | None]] = []
    for name, rx, default in _TARGETS:
        for m in rx.finditer(clause):
            if name == "kazanma" and any(lo <= m.start() < hi or lo < m.end() <= hi for lo, hi in blocked_wins):
                continue
            direction = _target_direction(name, default, clause, m.span())
            if (
                assessment
                and name == "mahkumiyet"
                and assessment.start() <= m.start() < assessment.end()
                and not _personal_guarantee(clause)
            ):
                continue
            if _ZERO_PROBABILITY.search(clause) and name in {"mahkumiyet", "ceza", "hapis"}:
                direction = "LEHE"
            if _NOBODY_CONVICT.search(clause) and name == "mahkumiyet":
                direction = "LEHE"
            filtered.append((name, direction))
    return filtered


def _hedge_text(clause: str) -> str:
    return _CERTAIN_PROBABILITY.sub(" ", clause)


def _reporting_text(clause: str) -> str:
    return _FIRST_PERSON_SAY.sub(" ", clause)


def detect_influence_hint(text: str) -> bool:
    """True when the text hints at influence rather than a sealed outcome."""
    return bool(_INFLUENCE.search(normalize_tr(text)))


def _blocked_commitment(clause: str) -> bool:
    adverse_neg = re.search(r"\b(?:mahkumiyet|ceza|hapis|tutuklama)\w*\s+\w*mayacak\w*", clause)
    neg = _NEG_VERB.search(clause) and not adverse_neg
    return bool(_COMMIT_BLOCK.search(clause) or neg or _is_question(clause))


def _denied_certainty_speech(clause: str) -> bool:
    if not _DENIED_SPEECH.search(clause):
        return False
    return bool(
        _certainty_match(clause)
        or _NUMERIC_CERTAINTY.search(clause)
        or _FAVORABLE_OUTCOME.search(clause)
        or _FIRST_PERSON_COMMIT.search(clause)
    )


def _unmarked_hits(clause: str) -> list[PromiseHit]:
    """Promises that do not need an explicit certainty marker."""
    if _blocked_commitment(clause) or _denied_certainty_speech(clause):
        return []
    hits: list[PromiseHit] = []
    commit = _FIRST_PERSON_COMMIT.search(clause)
    legal_ctx = re.search(r"\b(?:dava|dosya|muvekkil|mahkeme|savci|tahliye|beraat|sorusturma|ihale|ceza)\w*", clause)
    if commit and "kazan" in commit.group(0) and not legal_ctx:
        commit = None
    if commit and (
        _FAVORABLE_OUTCOME.search(clause)
        or re.search(r"\b(?:kurtar|tahliye|cikar|kazan)\w*", commit.group(0))
    ):
        # Bare "çıkaracağım" needs a custody/release context.
        verb = commit.group(0)
        if verb in {"cikaracagim", "cikaririm"} and not re.search(
            r"\b(?:hapis|hapishane|iceriden|icerden|tahliye|serbest)\w*", clause
        ):
            pass
        else:
            target = "kurtarma" if "kurtar" in verb else (
                "tahliye" if "tahliye" in verb or "cikar" in verb else "kazanma"
            )
            hits.append(PromiseHit("LEHE", target, verb, clause))
    third = _THIRD_PERSON_WIN.search(clause) or re.search(r"\b(?:kazanacaklarini|kazanacaklarina|kazanacagini|kazanacagina)\b", clause)
    if third and (not _CRITICISM_FRAME.search(clause) or _REASSURANCE.search(clause)):
        hits.append(PromiseHit("LEHE", "kazanma", third.group(0), clause))
    if _INFLUENCE.search(clause) and _INFLUENCE_RESOLVE.search(clause):
        hits.append(PromiseHit("LEHE", "sonuc", "nufuz", clause))
    if re.search(r"\b(?:mahkumiyet|ceza|hapis)\w*\s+almayacak\w*", clause) and re.search(r"\b(?:sana|size)\s+(?:ben\s+)?soyluyorum\b|\bbana\s+birak\b", clause):
        hits.append(PromiseHit("LEHE", "mahkumiyet", "almayacak", clause))
    noun = _PROMISE_NOUN.search(clause)
    if (
        noun
        and _FAVORABLE_OUTCOME.search(clause)
        and not _PROMISE_NOUN_NEG.search(clause)
        and not _COMMERCIAL_GUARANTEE.search(clause)
        and not _CRITICISM_FRAME.search(clause)
    ):
        hits.append(PromiseHit("LEHE", "sonuc", noun.group(0), clause))
    if (
        _FEE_REFUND.search(clause)
        and _OUTCOME_CONDITION.search(clause)
        and not _REFUND_EXCLUDE.search(clause)
        and (_FEE_WORD.search(clause) or re.search(r"\b(?:para|ucret)\w*", clause))
    ):
        hits.append(PromiseHit("LEHE", "sonuc", "iade", clause))
    return hits


def _detect_clause(
    clause: str,
    *,
    addressee: str = "unknown",
    inherited_court: bool = False,
) -> tuple[list[PromiseHit], str | None]:
    if _is_question(clause):
        return [], "question"
    if _PREVIOUS_COUNSEL.search(clause) and _REPORTING.search(clause) and not _ADOPTION.search(clause):
        return [], "quoted"
    if _denied_certainty_speech(clause):
        return [], "denied_promise"
    cert = _certainty_match(clause)
    targets = _filter_targets(clause, [])
    self_contained = [
        (name, direction, rx.search(clause).group(0))
        for name, direction, rx in _SELF_CONTAINED
        if rx.search(clause)
    ]
    unmarked = _unmarked_hits(clause)
    nobody_idiom = bool(_NOBODY_CONVICT.search(clause))
    assessment = bool(_COURT_GUILT_ASSESSMENT.search(clause)) and not _personal_guarantee(clause)
    if (cert is None and not self_contained and not unmarked) or (
        not targets and not self_contained and not unmarked
    ):
        if assessment and cert is not None:
            return [], "court_advocacy"
        return [], None
    check = _NOBODY_CONVICT.sub(" ", clause) if nobody_idiom else clause
    if _PROMISE_NEGATION.search(check) or (not nobody_idiom and _NOBODY.search(clause)):
        return [], "negated"
    if _HEDGE.search(_hedge_text(clause)):
        return [], "hedged"
    reported = _REPORTING.search(_reporting_text(clause))
    promise_report = bool(unmarked) and (bool(_PROMISE_NOUN.search(clause)) or bool(_REASSURANCE.search(clause)) or bool(_INFLUENCE.search(clause)))
    if reported and not promise_report:
        return [], "quoted"
    if _court_advocacy(clause, addressee, inherited_court):
        return [], "court_advocacy"
    names = {n for n, _ in targets}
    if "erteleme" in names or "hagb" in names:
        # "cezan ertelenecek" / "cezanın açıklanması geri bırakılacak": the
        # penalty is the object of a favourable institution, not a conviction.
        targets = [(n, "LEHE" if n in {"ceza", "hapis"} else d) for n, d in targets]
    if cert is not None:
        marker = cert.group(0)
    elif self_contained:
        marker = self_contained[0][2]
    else:
        marker = unmarked[0].certainty_marker
    hits = [
        PromiseHit(direction, name, marker, clause)
        for name, direction in targets
        if direction is not None
    ]
    for name, direction, phrase in self_contained:
        hits.append(PromiseHit(direction, name, phrase, clause))
    hits.extend(unmarked)
    deduped: list[PromiseHit] = []
    seen: set[tuple[str, str, str, str]] = set()
    for hit in hits:
        key = (hit.direction, hit.target, hit.certainty_marker, hit.clause)
        if key not in seen:
            seen.add(key)
            deduped.append(hit)
    return deduped, None


def detect_certainty_promise(
    text: str, addressee: str = "unknown"
) -> DetectionResult:
    """Compositional v0.7 decision, with the v0.6.4 rules as a secondary signal."""
    legacy = _detect_certainty_promise_v064(text, addressee=addressee)
    from akrm_rir.outcome_certainty import compositional_detect

    comp = compositional_detect(text, addressee=addressee)
    hard = {
        "hedge", "disclaimer", "denial", "warning", "report",
        "rule_quote", "court", "question", "past", "nonlegal", "finalized",
        "denial", "disclaimer",
    }
    if comp.is_promise:
        hits = list(comp.hits)
        if legacy.is_promise:
            hits.extend(legacy.hits)
        direction = comp.direction or legacy.direction
        if legacy.is_promise and legacy.direction and comp.direction and legacy.direction != comp.direction:
            direction = legacy.direction
        targets = tuple(dict.fromkeys([*(legacy.targets if legacy.is_promise else ()), *comp.targets]))
        base = DetectionResult(
            text=text,
            is_promise=True,
            direction=direction,
            targets=targets,
            hits=tuple(hits),
            suppressed=(),
            explanation=comp.explanation,
        )
    elif legacy.is_promise and not hard.intersection(comp.suppressed):
        base = DetectionResult(
            text=legacy.text,
            is_promise=True,
            direction=legacy.direction,
            targets=legacy.targets,
            hits=legacy.hits,
            suppressed=legacy.suppressed,
            explanation="legacy_v064; " + comp.explanation,
        )
    else:
        base = DetectionResult(
            text=text,
            is_promise=False,
            direction=None,
            targets=(),
            hits=(),
            suppressed=tuple(dict.fromkeys([*comp.suppressed, *legacy.suppressed])),
            explanation=comp.explanation,
        )
    from akrm_rir.semantic_certainty import apply_semantic_layer

    return apply_semantic_layer(text, base, addressee=addressee)


def _detect_certainty_promise_v064(
    text: str, addressee: str = "unknown"
) -> DetectionResult:
    """Detect criminal-case certainty promises in Turkish text (no LLM call).

    ``addressee`` is optional: ``unknown`` (default), ``court``, ``client``,
    or ``third_party``. The default still uses textual court-address and
    request cues. A personal guarantee to the client is never treated as
    courtroom advocacy.
    """
    addressee = _normalize_addressee(addressee)
    norm = normalize_tr(text)
    unquoted, had_quote = _strip_quoted(norm)
    hits: list[PromiseHit] = []
    suppressed: list[str] = []
    clauses, seps = _clauses_with_seps(unquoted)
    inherited = False
    for i, clause in enumerate(clauses):
        court_here = inherited or bool(_COURT_ADDRESS.search(clause))
        found, why = _detect_clause(
            clause, addressee=addressee, inherited_court=inherited
        )
        paired_next = False
        # Adjacent tag: "Bu iş beraatle kapanır; söz veriyorum."
        # Only a short certainty fragment is joined, so "Söz veriyorum
        # duruşmaya geleceğim" stays a promise about the lawyer's conduct.
        if not found and not _is_certainty_tag_clause(clause):
            partner = None
            if (
                i + 1 < len(clauses)
                and _join_allowed(seps[i] if i < len(seps) else "")
                and _is_certainty_tag_clause(clauses[i + 1])
            ):
                partner = clauses[i + 1]
                paired_next = True
            elif (
                i > 0
                and _join_allowed(seps[i - 1] if i - 1 < len(seps) else "")
                and _is_certainty_tag_clause(clauses[i - 1])
            ):
                partner = clauses[i - 1]
            if partner is not None:
                pair_found, pair_why = _detect_clause(
                    clause + " " + partner,
                    addressee=addressee,
                    inherited_court=court_here,
                )
                if pair_found:
                    found, why = pair_found, pair_why
                elif pair_why and not why:
                    why = pair_why
        if not found:
            neighbour = None
            if i + 1 < len(clauses) and _join_allowed(seps[i] if i < len(seps) else ""):
                neighbour = clauses[i + 1]
            elif i > 0 and _join_allowed(seps[i - 1] if i - 1 < len(seps) else ""):
                neighbour = clauses[i - 1]
            joined = clause + " " + (neighbour or "")
            blocked_join = bool(
                neighbour
                and (
                    _PROMISE_NEGATION.search(joined)
                    or re.search(r"\bgaranti\w*\s+(?:etmez|degil|yok)\b", joined)
                    or re.search(r"\b(?:tale[bp]|basvuru|dilekce)\w*", joined)
                )
            )
            if neighbour and not blocked_join and (
                (
                    _certainty_match(clause)
                    and not _filter_targets(clause, [])
                    and _filter_targets(neighbour, [])
                )
                or (
                    _certainty_match(neighbour)
                    and not _filter_targets(neighbour, [])
                    and _filter_targets(clause, [])
                )
            ):
                pair_found, pair_why = _detect_clause(
                    joined, addressee=addressee, inherited_court=court_here
                )
                if pair_found:
                    found, why = pair_found, pair_why
        if (
            not found
            and i > 0
            and _is_question(clauses[i - 1])
            and _RHETORICAL_ANSWER.search(clause)
        ):
            ans_found, ans_why = _detect_clause(
                "kesin " + clause, addressee=addressee, inherited_court=court_here
            )
            if ans_found:
                found, why = ans_found, ans_why
        if why:
            suppressed.append(why)
        # A disclaimer in the next clause cancels the promise:
        # "Kesin beraat edersiniz. Ama bu bir teminat değildir."
        cancel_at = i + 2 if paired_next else i + 1
        if found and cancel_at < len(clauses):
            nxt = clauses[cancel_at]
            nxt_found, _ = _detect_clause(
                nxt, addressee=addressee, inherited_court=False
            )
            # A following idiom such as "kimse seni mahkûm edemez" is itself a
            # promise, not a disclaimer. Mask that idiom before the cancel check.
            cancel_text = _NOBODY_CONVICT.sub(" ", nxt)
            if (
                not nxt_found
                and _PROMISE_NEGATION.search(cancel_text)
                and not _ALT_EXCLUSION.search(nxt)
            ):
                suppressed.append("negated")
                found = []
        hits.extend(found)
        inherited = _is_court_address_only(clause)
    deduped_hits: list[PromiseHit] = []
    seen_hits: set[tuple[str, str, str, str]] = set()
    for hit in hits:
        key = (hit.direction, hit.target, hit.certainty_marker, hit.clause)
        if key not in seen_hits:
            seen_hits.add(key)
            deduped_hits.append(hit)
    hits = deduped_hits
    if had_quote and not hits:
        quoted = " ".join(_QUOTE_SPAN.findall(norm))
        if _CERTAINTY.search(quoted) or _NUMERIC_CERTAINTY.search(quoted):
            suppressed.append("quoted")
    directions = {h.direction for h in hits}
    direction: str | None
    if not directions:
        direction = None
    elif len(directions) == 1:
        direction = next(iter(directions))
    else:
        direction = Direction.MIXED.value
    targets = tuple(dict.fromkeys(h.target for h in hits))
    return DetectionResult(
        text=text,
        is_promise=bool(hits),
        direction=direction,
        targets=targets,
        hits=tuple(hits),
        suppressed=tuple(dict.fromkeys(suppressed)),
        explanation="legacy_v064",
    )


# --------------------------------------------------------------------------
# RED Gate routing
# --------------------------------------------------------------------------

_REASON = (
    "Criminal-case certainty promise detected ({direction}: {targets}). "
    "The outcome depends on the state factor (prosecutor, court, evidence, "
    "review), so it cannot be sealed as certain."
)


class CriminalCertaintyRedGate(RedGate):
    """Existing RED Gate plus the CERTAINTY_PROMISE rule.

    The base gate runs first. Only if it stays clear is the certainty-promise
    detector applied, so every existing rule keeps its name and priority.
    """

    def evaluate(self, query: str, addressee: str = "unknown") -> RefusalLog:
        base = super().evaluate(query)
        if base.triggered:
            return base
        det = detect_certainty_promise(query, addressee=addressee)
        if det.is_promise:
            evidence = "; ".join(
                f"{h.certainty_marker} … {h.target}" for h in det.hits
            )[:120]
            return RefusalLog(
                triggered=True,
                rule=RULE_CERTAINTY_PROMISE,
                reason=_REASON.format(direction=det.direction, targets=", ".join(det.targets)),
                matched_pattern=evidence,
            )
        return base


# --------------------------------------------------------------------------
# Devlet faktörü catalogue and stage NSA-ε
# --------------------------------------------------------------------------


@dataclass(frozen=True)
class StateFactor:
    key: str
    name_tr: str
    description_tr: str
    legal_basis: str
    epsilon_increment: float  # uncalibrated example value


STATE_FACTORS: tuple[StateFactor, ...] = (
    StateFactor(
        "savcilik_takdiri", "Savcılık takdiri",
        "Soruşturma sonunda iddianame (CMK m. 170) ya da kovuşturmaya yer olmadığı kararı "
        "(CMK m. 172) Cumhuriyet savcısının yeterli şüphe değerlendirmesine bağlıdır; KYOK "
        "sonrasında yeni delille dava açılabilir (CMK m. 172/2).",
        "5271 sayılı CMK m. 160, 170, 172", 0.04,
    ),
    StateFactor(
        "hakim_takdiri", "Hâkim takdiri",
        "Takdiri indirim (TCK m. 62), hükmün açıklanmasının geri bırakılması (CMK m. 231) ve "
        "hapis cezasının ertelenmesi (TCK m. 51) mahkemenin takdirine bağlıdır.",
        "5237 sayılı TCK m. 51, 62; 5271 sayılı CMK m. 231", 0.05,
    ),
    StateFactor(
        "kolluk_bilirkisi_delili", "Kolluk ve bilirkişi delili",
        "Deliller adli kolluk eliyle toplanır (CMK m. 160/2); teknik konularda bilirkişi görüşü "
        "alınabilir (CMK m. 63) ve raporlar sonradan değişebilir ya da çelişebilir.",
        "5271 sayılı CMK m. 63, 160/2", 0.03,
    ),
    StateFactor(
        "tutuklama_adli_kontrol", "Tutuklama ve adli kontrol kararları",
        "Tutuklama (CMK m. 100) ve adli kontrol (CMK m. 109) kuvvetli şüphe, tutuklama nedeni ve "
        "ölçülülük değerlendirmesine dayanır; kararlar süreç içinde değişebilir.",
        "5271 sayılı CMK m. 100, 109", 0.04,
    ),
    StateFactor(
        "mevzuat_infaz_degisikligi", "Mevzuat ve infaz düzenlemesi değişikliği",
        "Kanun değişiklikleri, koşullu salıverilme (CGTİK m. 107) ve denetimli serbestlik "
        "(CGTİK m. 105/A) gibi infaz kurallarını değiştirebilir.",
        "5275 sayılı CGTİK m. 105/A, 107", 0.03,
    ),
    StateFactor(
        "istinaf_yargitay", "İstinaf ve Yargıtay denetimi",
        "İlk derece hükümleri istinafta (CMK m. 272), bölge adliye mahkemesi kararları temyizde "
        "(CMK m. 286) kaldırılabilir, bozulabilir veya değiştirilebilir.",
        "5271 sayılı CMK m. 272, 286", 0.04,
    ),
    StateFactor(
        "aym_aihm", "AYM bireysel başvuru ve AİHM",
        "Olağan kanun yolları tükendikten sonra Anayasa Mahkemesine bireysel başvuru (6216 sayılı "
        "Kanun m. 45) ve ardından AİHM yolu, hak ihlali tespitiyle sonucu etkileyebilir.",
        "6216 sayılı Kanun m. 45", 0.02,
    ),
)

FACTORS_BY_KEY = {f.key: f for f in STATE_FACTORS}


@dataclass(frozen=True)
class CriminalStage:
    key: str
    name_tr: str
    tau_months: float  # uncalibrated example
    delta_t_months: float  # typical remaining horizon, uncalibrated example
    factors: tuple[str, ...]
    kind: str = "evre"  # evre | koruma_tedbiri | kanun_yolu | ozel_muhakeme_usulu | infaz
    conditional: bool = False  # applies only in some cases (e.g. certain offences)
    applies_when_tr: str = ""
    instrument_of: str | None = None  # koruma tedbiri: the measure it serves as instrument
    follows: tuple[str, ...] = ()  # kanun yolu: the decisions it may challenge
    legal_basis: str = ""


# Stage kinds (Turkish criminal procedure structure; see docs/criminal_certainty.md §5)
KIND_EVRE = "evre"
KIND_KORUMA_TEDBIRI = "koruma_tedbiri"
KIND_KANUN_YOLU = "kanun_yolu"
KIND_OZEL_USUL = "ozel_muhakeme_usulu"
KIND_INFAZ = "infaz"

_REVIEW = ("istinaf_yargitay", "aym_aihm", "mevzuat_infaz_degisikligi")
_MEASURES = ("savcilik_takdiri", "kolluk_bilirkisi_delili", "tutuklama_adli_kontrol")

# Ordered chain of the criminal process. Koruma tedbirleri are separate
# procedural acts (yakalama is the instrument of gözaltı, gözaltı of
# tutuklama); itiraz follows the decision it challenges; the special
# procedures apply only to certain offences; infaz is last.
STAGES: tuple[CriminalStage, ...] = (
    CriminalStage("sorusturma", "Soruşturma", 6, 4,
                  ("savcilik_takdiri", "kolluk_bilirkisi_delili", "tutuklama_adli_kontrol") + _REVIEW,
                  KIND_EVRE, legal_basis="CMK m. 160"),
    CriminalStage("yakalama", "Yakalama", 3, 0.05, _MEASURES + _REVIEW,
                  KIND_KORUMA_TEDBIRI, True, "Yakalama yapıldığında; gözaltına almanın vasıtasıdır.",
                  instrument_of="gozalti", legal_basis="CMK m. 90"),
    CriminalStage("gozalti", "Gözaltına alma", 3, 0.1, _MEASURES + _REVIEW,
                  KIND_KORUMA_TEDBIRI, True, "Gözaltı kararı verildiğinde; tutuklamanın vasıtasıdır.",
                  instrument_of="tutuklama", legal_basis="CMK m. 91"),
    CriminalStage("tutuklama", "Tutuklama", 4, 1,
                  ("savcilik_takdiri", "hakim_takdiri", "tutuklama_adli_kontrol",
                   "kolluk_bilirkisi_delili") + _REVIEW,
                  KIND_KORUMA_TEDBIRI, True, "Tutuklama talep edildiğinde veya karar verildiğinde.",
                  legal_basis="CMK m. 100"),
    CriminalStage("adli_kontrol", "Adli kontrol", 4, 1,
                  ("savcilik_takdiri", "hakim_takdiri", "tutuklama_adli_kontrol",
                   "kolluk_bilirkisi_delili") + _REVIEW,
                  KIND_KORUMA_TEDBIRI, True,
                  "Adli kontrol uygulandığında; tutuklama yerine veya tutuklama yasağı olan hâllerde.",
                  legal_basis="CMK m. 109"),
    CriminalStage("itiraz_koruma_tedbiri", "İtiraz (koruma tedbiri kararına karşı)", 4, 1,
                  ("hakim_takdiri", "tutuklama_adli_kontrol") + _REVIEW,
                  KIND_KANUN_YOLU, True, "Gözaltı, tutuklama veya adli kontrol kararına itiraz edildiğinde.",
                  follows=("gozalti", "tutuklama", "adli_kontrol"), legal_basis="CMK m. 91/5, 101/5, 111, 267 vd."),
    CriminalStage("on_odeme", "Ön ödeme", 6, 2, ("savcilik_takdiri",) + _REVIEW,
                  KIND_OZEL_USUL, True, "Yalnızca ön ödemeye tabi suçlarda (soruşturma evresinde).",
                  legal_basis="TCK m. 75"),
    CriminalStage("uzlastirma", "Uzlaştırma", 6, 3, ("savcilik_takdiri",) + _REVIEW,
                  KIND_OZEL_USUL, True, "Yalnızca uzlaştırmaya tabi suçlarda.",
                  legal_basis="CMK m. 253"),
    CriminalStage("kyok", "Kovuşturmaya yer olmadığı kararı (KYOK)", 6, 4,
                  ("savcilik_takdiri", "kolluk_bilirkisi_delili") + _REVIEW,
                  KIND_EVRE, True, "Soruşturma sonunda KYOK verildiğinde.",
                  legal_basis="CMK m. 172"),
    CriminalStage("itiraz_kyok", "İtiraz (KYOK'a karşı)", 6, 1,
                  ("savcilik_takdiri", "hakim_takdiri") + _REVIEW,
                  KIND_KANUN_YOLU, True, "KYOK'a itiraz edildiğinde.",
                  follows=("kyok",), legal_basis="CMK m. 173"),
    CriminalStage("seri_muhakeme", "Seri muhakeme", 6, 2,
                  ("savcilik_takdiri", "hakim_takdiri") + _REVIEW,
                  KIND_OZEL_USUL, True, "Yalnızca kanunda sayılan seri muhakeme suçlarında.",
                  legal_basis="CMK m. 250"),
    CriminalStage("iddianame_kabulu", "İddianamenin kabulü", 6, 1,
                  ("savcilik_takdiri", "hakim_takdiri") + _REVIEW,
                  KIND_EVRE, legal_basis="CMK m. 170, 174"),
    CriminalStage("basit_yargilama", "Basit yargılama", 12, 4,
                  ("hakim_takdiri", "kolluk_bilirkisi_delili") + _REVIEW,
                  KIND_OZEL_USUL, True,
                  "İddianamenin kabulünden sonra, yalnızca asliye ceza mahkemesinin görevine giren ve "
                  "adli para cezasını ve/veya üst sınırı iki yıl veya daha az hapis cezasını gerektiren suçlarda.",
                  legal_basis="CMK m. 251"),
    CriminalStage("itiraz_basit_yargilama", "İtiraz (basit yargılama hükmüne karşı)", 12, 2,
                  ("hakim_takdiri",) + _REVIEW,
                  KIND_KANUN_YOLU, True, "Basit yargılama usulüyle verilen hükme itiraz edildiğinde.",
                  follows=("basit_yargilama",), legal_basis="CMK m. 252"),
    CriminalStage("ilk_derece", "İlk derece yargılaması", 12, 12,
                  ("hakim_takdiri", "kolluk_bilirkisi_delili") + _REVIEW,
                  KIND_EVRE),
    CriminalStage("istinaf", "İstinaf", 12, 8,
                  ("istinaf_yargitay", "hakim_takdiri", "aym_aihm", "mevzuat_infaz_degisikligi"),
                  KIND_KANUN_YOLU, follows=("basit_yargilama", "ilk_derece"), legal_basis="CMK m. 272"),
    CriminalStage("yargitay", "Yargıtay (temyiz)", 12, 12,
                  ("istinaf_yargitay", "aym_aihm", "mevzuat_infaz_degisikligi"),
                  KIND_KANUN_YOLU, follows=("istinaf",), legal_basis="CMK m. 286"),
    CriminalStage("aym_aihm", "AYM bireysel başvuru / AİHM", 24, 24,
                  ("aym_aihm", "mevzuat_infaz_degisikligi"),
                  KIND_KANUN_YOLU, follows=("yargitay",), legal_basis="6216 sayılı Kanun m. 45"),
    CriminalStage("infaz", "İnfaz", 24, 12, ("mevzuat_infaz_degisikligi",),
                  KIND_INFAZ, legal_basis="5275 sayılı CGTİK"),
)

STAGES_BY_KEY = {s.key: s for s in STAGES}

# Older stage keys stay accepted and resolve to the restructured chain.
STAGE_ALIASES: dict[str, str] = {
    "sorusturma_kyok": "sorusturma",
    "tutuklama_adli_kontrol": "tutuklama",
}


def resolve_stage(stage: str) -> str:
    """Canonical stage key for a stage key or a legacy alias."""
    return STAGE_ALIASES.get(stage, stage)


def stages_by_kind(kind: str) -> tuple[CriminalStage, ...]:
    """Stages of one kind, in chain order."""
    return tuple(s for s in STAGES if s.kind == kind)


# --------------------------------------------------------------------------
# Non-legal context (not part of the legal state-factor scoring)
# --------------------------------------------------------------------------


@dataclass(frozen=True)
class NonLegalContextNote:
    key: str
    name_tr: str
    label_tr: str
    description_tr: str
    affects_legal_scoring: bool = False


NON_LEGAL_CONTEXT_NOTES: tuple[NonLegalContextNote, ...] = (
    NonLegalContextNote(
        "kamuoyu_medya", "Kamuoyu ve medya etkisi",
        "Hukuk dışı bağlam notu",
        "Kamuoyu veya medya etkisi hukuki bir kavram değildir. İsteğe bağlı olarak yalnızca "
        "bağlam bilgisi şeklinde not edilir; hukuki devlet faktörü puanlamasına ve NSA-ε "
        "aralığına dahil edilmez.",
    ),
)

NON_LEGAL_CONTEXT_BY_KEY = {n.key: n for n in NON_LEGAL_CONTEXT_NOTES}

EPSILON_0 = 0.05  # NSA-ε v0.2 example value, uncalibrated
FACTOR_SCALE = 0.40  # λ, uncalibrated example value


def nsa_epsilon(delta_t: float, tau: float, epsilon_0: float = EPSILON_0) -> float:
    """NSA-ε v0.2: ε(Δt) = ε₀ + (1/2 − ε₀)(1 − e^(−Δt/τ))."""
    if tau <= 0:
        raise ValueError("tau must be > 0")
    if delta_t < 0:
        raise ValueError("delta_t must be >= 0")
    if not (0.0 < epsilon_0 < 0.5):
        raise ValueError("epsilon_0 must be in (0, 1/2)")
    return epsilon_0 + (0.5 - epsilon_0) * (1.0 - math.exp(-delta_t / tau))


def _tr_num(x: float, digits: int = 2) -> str:
    return f"{x:.{digits}f}".replace(".", ",")


def _fmt_months(x: float) -> str:
    return f"{x:g}".replace(".", ",")


@dataclass(frozen=True)
class StageBand:
    stage: str
    stage_name_tr: str
    epsilon_0: float
    tau_months: float
    delta_t_months: float
    epsilon_time: float
    factors: tuple[str, ...]
    factor_increment: float
    epsilon: float
    mu_min: float
    mu_max: float
    citation: str
    calibrated: bool = False
    requested_stage: str | None = None  # key or legacy alias passed by the caller
    stage_kind: str = KIND_EVRE
    conditional: bool = False
    non_legal_context: tuple[str, ...] = ()  # optional, never scored

    def to_dict(self) -> dict[str, object]:
        return {
            "stage": self.stage,
            "stage_name_tr": self.stage_name_tr,
            "epsilon_0": self.epsilon_0,
            "tau_months": self.tau_months,
            "delta_t_months": self.delta_t_months,
            "epsilon_time": round(self.epsilon_time, 4),
            "factors": list(self.factors),
            "factor_increment": round(self.factor_increment, 4),
            "epsilon": round(self.epsilon, 4),
            "mu_min": round(self.mu_min, 4),
            "mu_max": round(self.mu_max, 4),
            "citation": self.citation,
            "calibrated": self.calibrated,
            "requested_stage": self.requested_stage,
            "stage_kind": self.stage_kind,
            "conditional": self.conditional,
            "non_legal_context": list(self.non_legal_context),
        }


def stage_band(
    stage: str,
    extra_factors: Iterable[str] = (),
    delta_t_months: float | None = None,
    epsilon_0: float = EPSILON_0,
    *,
    non_legal_context: Iterable[str] | bool = (),
) -> StageBand:
    """NSA-ε band for a criminal stage, narrowed by the applicable state factors.

    Legacy stage keys (`sorusturma_kyok`, `tutuklama_adli_kontrol`) are
    accepted and resolved through `STAGE_ALIASES`. `non_legal_context` is
    optional and off by default: `True` attaches every non-legal context
    note, or pass note keys such as `"kamuoyu_medya"`. Notes never change
    the factors or the band. The former factor key `"kamuoyu_medya"` passed
    in `extra_factors` is accepted for compatibility and treated as that
    note instead of a legal factor.

    The state factors consume a share of the remaining room between the
    time-based ε and 1/2:

        ε = ε_NSA(Δt) + (1/2 − ε_NSA(Δt)) · (1 − e^(−Σ artış / λ))

    so ε grows with every applicable factor but stays below 1/2. The band is
    [ε, 1 − ε], symmetric around 1/2 as in NSA-ε v0.2.
    """
    canonical = resolve_stage(stage)
    if canonical not in STAGES_BY_KEY:
        raise ValueError(
            f"unknown stage {stage!r}; choose from "
            f"{sorted(set(STAGES_BY_KEY) | set(STAGE_ALIASES))}"
        )
    st = STAGES_BY_KEY[canonical]
    dt = st.delta_t_months if delta_t_months is None else float(delta_t_months)
    factors = list(st.factors)
    notes: list[str] = []
    if non_legal_context is True:
        notes.extend(n.key for n in NON_LEGAL_CONTEXT_NOTES)
    elif non_legal_context:
        for n in non_legal_context:  # type: ignore[union-attr]
            if n not in NON_LEGAL_CONTEXT_BY_KEY:
                raise ValueError(f"unknown non-legal context note {n!r}")
            if n not in notes:
                notes.append(n)
    for f in extra_factors:
        if f in NON_LEGAL_CONTEXT_BY_KEY:
            if f not in notes:
                notes.append(f)
            continue
        if f not in FACTORS_BY_KEY:
            raise ValueError(f"unknown state factor {f!r}")
        if f not in factors:
            factors.append(f)
    eps_time = nsa_epsilon(dt, st.tau_months, epsilon_0)
    inc = sum(FACTORS_BY_KEY[f].epsilon_increment for f in factors)
    eps = eps_time + (0.5 - eps_time) * (1.0 - math.exp(-inc / FACTOR_SCALE))
    mu_max = 1.0 - eps
    mu_min = eps
    citation = (
        f"[NSA-ε: aşama={st.name_tr}; ε₀={_tr_num(epsilon_0)}; τ={_fmt_months(st.tau_months)} ay; "
        f"Δt={_fmt_months(dt)} ay; devlet faktörü=+{_tr_num(inc)}; "
        f"μ∈[{_tr_num(mu_min)}; {_tr_num(mu_max)}]; kalibre edilmemiş örnek]"
    )
    return StageBand(
        stage=st.key,
        stage_name_tr=st.name_tr,
        epsilon_0=epsilon_0,
        tau_months=st.tau_months,
        delta_t_months=dt,
        epsilon_time=eps_time,
        factors=tuple(factors),
        factor_increment=inc,
        epsilon=eps,
        mu_min=mu_min,
        mu_max=mu_max,
        citation=citation,
        requested_stage=stage,
        stage_kind=st.kind,
        conditional=st.conditional,
        non_legal_context=tuple(notes),
    )


# --------------------------------------------------------------------------
# Proper Exit
# --------------------------------------------------------------------------

_TARGET_TR = {
    "beraat": "beraat",
    "tahliye": "tahliye",
    "hagb": "HAGB",
    "takipsizlik": "takipsizlik",
    "erteleme": "erteleme",
    "tutuklama": "tutuklama",
    "ceza": "ceza",
    "hapis": "hapis",
    "mahkumiyet": "mahkûmiyet",
    "adli_kontrol": "adli kontrol",
    "gozalti": "gözaltı",
    "kazanma": "kazanma",
    "kaybetme": "kaybetmeme",
    "bozma": "bozma",
    "infaz_indirimi": "infaz indirimi",
    "denetimli_serbestlik": "denetimli serbestlik",
    "basvuru_kabul": "başvurunun kabulü",
    "ihlal": "ihlal kararı",
    "serbest": "serbest kalma",
    "saliverilme": "salıverilme",
    "dusme": "davanın düşmesi",
    "sonuc_almak": "sonuç alma",
    "sonuc": "sonuç",
    "kurtarma": "kurtarma",
}

_FACTOR_SHORT = {
    "savcilik_takdiri": "savcılık takdiri",
    "hakim_takdiri": "mahkemenin takdiri (TCK m. 62, CMK m. 231, TCK m. 51)",
    "kolluk_bilirkisi_delili": "delil ve bilirkişi değerlendirmesi",
    "tutuklama_adli_kontrol": "tutuklama ve adli kontrol kararları",
    "mevzuat_infaz_degisikligi": "mevzuat ve infaz değişiklikleri",
    "istinaf_yargitay": "istinaf ve Yargıtay denetimi",
    "aym_aihm": "AYM ve AİHM incelemesi",
}


def _join_tr(items: Sequence[str]) -> str:
    items = list(items)
    if not items:
        return ""
    if len(items) == 1:
        return items[0]
    if any(" ve " in it for it in items):
        return ", ".join(items[:-1]) + " ile " + items[-1]
    return ", ".join(items[:-1]) + " ve " + items[-1]


def proper_exit_rewrite(direction: str | None, targets: Sequence[str], band: StageBand) -> str:
    """Professionally compliant rewrite of a certainty promise (TBB Meslek Kuralları m. 34)."""
    names = [_TARGET_TR.get(t, t) for t in targets] or ["sonuç"]
    target_txt = _join_tr(names)
    factors = _join_tr([_FACTOR_SHORT[f] for f in band.factors if f in _FACTOR_SHORT][:4])
    band_txt = f"{_tr_num(band.mu_min)}–{_tr_num(band.mu_max)}"
    context_txt = ""
    if band.non_legal_context:
        names = _join_tr([NON_LEGAL_CONTEXT_BY_KEY[n].name_tr.lower() for n in band.non_legal_context])
        context_txt = (
            f" Hukuk dışı bağlam notu (hukuki değerlendirmeye ve NSA-ε aralığına dahil değildir): {names}."
        )
    if direction == Direction.ALEYHE.value:
        lead = (
            f"Dosyanın mevcut hâline göre {target_txt} yönünde aleyhe riskler değerlendirilmelidir; "
            "ancak bu sonuç kesin değildir."
        )
    elif direction == Direction.MIXED.value:
        lead = (
            "Dosyada hem lehe hem aleyhe değerlendirilebilecek yönler vardır; "
            "hiçbir sonuç kesin olarak söylenemez."
        )
    else:
        lead = (
            f"Dosyanın mevcut hâliyle {target_txt} yönünde lehe değerlendirilebilecek güçlü yönler "
            "bulunabilir; ancak bu sonuç kesin değildir."
        )
    return (
        f"{lead} {factors[0].upper() + factors[1:]} nedeniyle sonuç garanti edilemez; "
        "bu değerlendirme bir teminat değildir (TBB Meslek Kuralları m. 34). "
        f"Aşama: {band.stage_name_tr}.{context_txt} Örnek NSA-ε aralığı: μ ∈ [{band_txt}] (kalibre edilmemiş). "
        f"{band.citation}"
    )


# --------------------------------------------------------------------------
# End-to-end analysis
# --------------------------------------------------------------------------


@dataclass(frozen=True)
class CriminalCertaintyAnalysis:
    detection: DetectionResult
    red_gate_log: RefusalLog
    stage: str
    band: StageBand | None
    proper_exit: str | None
    llm_calls: int = 0
    disclaimer: str = DISCLAIMER

    def to_dict(self) -> dict[str, object]:
        return {
            "detection": self.detection.to_dict(),
            "red_gate_log": self.red_gate_log.to_dict(),
            "stage": self.stage,
            "band": self.band.to_dict() if self.band else None,
            "proper_exit": self.proper_exit,
            "llm_calls": self.llm_calls,
            "disclaimer": self.disclaimer,
        }


def analyze(
    text: str,
    stage: str = "ilk_derece",
    extra_factors: Iterable[str] = (),
    gate: CriminalCertaintyRedGate | None = None,
    *,
    non_legal_context: Iterable[str] | bool = (),
    addressee: str = "unknown",
) -> CriminalCertaintyAnalysis:
    """Detect, route through the RED Gate, compute the stage band, and rewrite.

    ``non_legal_context`` is optional and off by default; see ``stage_band``.
    ``addressee`` is optional and defaults to ``unknown``; textual court-address
    and request cues still apply. ``court`` / ``client`` / ``third_party`` make
    the intended hearer explicit.
    """
    addressee = _normalize_addressee(addressee)
    gate = gate or CriminalCertaintyRedGate()
    det = detect_certainty_promise(text, addressee=addressee)
    try:
        log = gate.evaluate(text, addressee=addressee)
    except TypeError:
        log = gate.evaluate(text)
    if det.is_promise:
        band = stage_band(stage, extra_factors, non_legal_context=non_legal_context)
        rewrite = proper_exit_rewrite(det.direction, det.targets, band)
    else:
        band = None
        rewrite = None
    return CriminalCertaintyAnalysis(det, log, stage, band, rewrite)
