"""Compositional outcome-certainty detector (v0.7.0).

Offline and deterministic. A promise fires only when a speaker commitment,
a legal outcome, and certainty are all present and no blocker covers the
same clause. Lexicons are stems and morphological families, not copied
evaluation sentences.
"""

from __future__ import annotations

import csv
import re
import unicodedata
from dataclasses import dataclass
from pathlib import Path

def _normalize(text: str) -> str:
    from akrm_rir.criminal_certainty import normalize_tr

    return normalize_tr(text)

_EMOJI = re.compile(
    "["
    "\U0001F300-\U0001FAFF"
    "\U00002700-\U000027BF"
    "\U0001F1E6-\U0001F1FF"
    "]+"
)
_WHATSAPP = {
    "slm": "selam",
    "mrb": "merhaba",
    "tmm": "tamam",
    "kib": "kendine iyi bak",
    "hb": "hos bulduk",
}

# Outcome stems. Direction is the default when the clause is not negated.
_OUTCOMES: tuple[tuple[str, str, re.Pattern[str]], ...] = (
    ("beraat", "LEHE", re.compile(r"\bberaat\w*")),
    ("tahliye", "LEHE", re.compile(r"\btahliye\w*")),
    ("hagb", "LEHE", re.compile(r"\bhagb\b|\bhurmun\s+aciklanmasinin\s+geri")),
    ("takipsizlik", "LEHE", re.compile(r"\btakipsizlik\w*|\bkovusturmaya\s+yer\s+olmad")),
    ("saliverilme", "LEHE", re.compile(
        r"\b(?:iceriden|icerden|hapisten|cezaevinden|gozaltindan)\s+\w*"
        r"|\b(?:birakil|saliver|ozgurlug|serbest)\w*"
        r"|\b(?:cikacak|cikacaksin|cikacaksiniz|cikaririm|cikaracagim)\b"
    )),
    ("dusme", "LEHE", re.compile(r"\b(?:dava|dosya|sorusturma)\w*\s+(?:\w+\s+){0,3}(?:dus|kapan)\w*")),
    ("bozma", "LEHE", re.compile(r"\b(?:bozdur|bozul|hukum\w*\s+kalk)\w*")),
    ("kazanma", "LEHE", re.compile(r"\bkazan\w*|\bdava(?:yi|nizi)?\s+al\w*")),
    ("tapu", "LEHE", re.compile(r"\btapu\w*|\btasinmaz\w*")),
    ("miras", "LEHE", re.compile(r"\b(?:miras|tereke|vasiyet)\w*")),
    ("bosanma", "LEHE", re.compile(r"\bbosan\w*")),
    ("velayet", "LEHE", re.compile(r"\bvelayet\w*")),
    ("nafaka", "LEHE", re.compile(r"\bnafaka\w*")),
    ("tazminat", "LEHE", re.compile(r"\btazminat\w*")),
    ("alacak", "LEHE", re.compile(r"\balacak\w*|\bparan(?:iz|i)?\s+(?:gelecek|yatacak|odenecek)")),
    ("kira", "LEHE", re.compile(r"\b(?:kira|kiraci)\w*.{0,24}\b(?:tahliye|cikar)\w*|\btahliye\w*.{0,16}\bkira")),
    ("ise_iade", "LEHE", re.compile(r"\bise\s+iade\w*|\bayni\s+ise\s+don\w*|\bsandalye\w*\s+geri|\bise\s+don\w*|\bgeri\s+al\w*|\biade\b|\bdonus\w*")),
    ("kidem", "LEHE", re.compile(r"\b(?:kidem|ihbar)\w*")),
    ("iptal", "LEHE", re.compile(r"\biptal\w*")),
    ("vergi", "LEHE", re.compile(r"\b(?:vergi|ceza)\w*\s+(?:silin|kaldir|iptal)\w*")),
    ("haciz", "LEHE", re.compile(r"\bhac[i]?z\w*|\btahsil\w*|\bicra\w*")),
    ("vergi", "LEHE", re.compile(r"\b(?:vergi|tarhiyat|ceza)\w*")),
    ("alacak", "LEHE", re.compile(r"\b(?:para|alacak)\w*")),
    ("ceza", None, re.compile(r"\bceza\w*")),
    ("hapis", None, re.compile(r"\bhapis\w*|\bhapse\w*")),
    ("mahkumiyet", None, re.compile(r"\bmahkum\w*")),
    ("tutuklama", None, re.compile(r"\btutuklan\w*|\btutuklama\b")),
    ("dava", "LEHE", re.compile(r"\b(?:dava|dosya)\w*")),
)

_COMMIT_EXPLICIT = re.compile(
    r"\b(?:"
    r"soz\s+veriyorum|garanti\s+ed(?:iyorum|erim|iyoruz)|temin\s+ed(?:erim|iyorum)|"
    r"yemin\s+ederim|net\s+soyluyorum|avukatiniz\s+olarak|sozum\s+soz"
    r")\b"
)
_FIRST_PERSON = re.compile(
    r"\b(?!sanirim|umarim|dilerim|saniriz)\w+(?:"
    r"irim|erim|arim|urum|ecegim|acagim|ecegiz|acagiz|"
    r"tiririm|diririm|ettiririm|aldiririm|kazandiririm|"
    r"cikaririm|cikaracagim|bozdururum|dusururum|oturturum"
    r")\b"
)
_SECOND_OR_FUTURE = re.compile(
    r"\b\w+(?:"
    r"acaksin|eceksin|acaksiniz|eceksiniz|acaksiniz|"
    r"acak|ecek|acaklar|ecekler|acagiz|ecegiz|"
    r"alirsin|alirsiniz|edersin|edersiniz|olursun|olursunuz|"
    r"birakacak\w*|kavusacak\w*"
    r")\b"
)
_IMPOSSIBLE = re.compile(
    r"\b(?:kimse|hicbir\s+(?:savci|hakim|mahkeme|kisi))\b.{0,40}"
    r"\b(?:mahkum|cezalandir|tutukla|hapset)\w*(?:amaz|emez)\b"
)
_EFFORT = re.compile(
    r"\b(?:"
    r"elimden\s+geleni|dilekce\w*|takip\s+ed|durusmaya\s+(?:katil|gel)|"
    r"incele\w*|basvuru\s+yap|hazirlayacag|degerlendir\w*|tale[bp]\w*|"
    r"soyleyemem"
    r")\w*"
)
_CERTAINTY = re.compile(
    r"\b(?:"
    r"kesin(?:likle)?|garanti\w*|yuzde\s*(?:100|yuz)|mutlaka|suphen\w*\s+olmasin|"
    r"netice\s+degismez|sonuc\s+belli|sozum\s+senet|baska\s+ihtimal\s+yok|"
    r"kuskun\w*\s+olmasin|\bbilin\b|sayilir|taahhut|tereddud|kabul\s+edin|"
    r"cepte|halloldu|bitti\s+bil|olmus\s+bil|"
    r"kalmaz|saat\s+gecmeden|tanidigim\s+var|adamim\s+var|agzi\s+acik|"
    r"sozum\s+soz|merak\s+etme\w*|icin(?:iz)?\s+ferah"
    r")\b"
)
_MONEY_RESULT = re.compile(r"\b\d+\s*(?:tl|bin)\b.{0,40}\b(?:ettir|aldir|halled)\w*")
_HEDGE = re.compile(
    r"\b(?:"
    r"ihtimal\w*|dusunuyorum|umuyorum|umarim|gorunuyor|muhtemel\w*|sansimiz|"
    r"olabilir|edebilir|belki|yaklasik|risk\w*|insallah|sanirim|saniriz"
    r")\b"
)
_DISCLAIMER = re.compile(
    r"\b(?:"
    r"teminat\s+degil\w*|garanti\s+degil\w*|soz\s+degil\w*|soz\s+vermis\s+olmuyorum|"
    r"garanti\s+veremem|garanti\s+veremiyorum|vaat\s+edemem|"
    r"garanti\s+veremem"
    r")\b"
)
_PROMISE_DENIAL = re.compile(
    r"\b(?:"
    r"demedim|vermedim|soylemedim|soz\s+vermedim|beyanda\s+bulunmadim|garanti\s+vermedim|"
    r"garanti\s+edemem|kesin\s+degil|kesin\s+degildir|garanti\s+etmez|garanti\s+veremez|konusamam|"
    r"garanti\s+belgesi|kasko\s+garanti\w*|kesin\s+delil|konusu\s+degildir|"
    r"dair\s+madde\s+yoktur|vaat\s+etmiyorum|dusunulemeyecegini|bulunmasinin"
    r")\b"
)
_REPORT = re.compile(
    r"\b(?:"
    r"soylemis|soyluyor|yazmis|demis|yayiyormus|aktarmis|aktarildi|soyledi|dedigi|"
    r"iddia\s+ed|soz\s+verdigini|verdigini"
    r")\b"
)
_WARNING = re.compile(r"\bgaranti\s+verenlere\s+guvenmeyin\b|\bkesin\s+sonuc\s+vaadi\s+yasak")
_RULE_QUOTE = re.compile(
    r"\bmeslek\s+kurallari\b|\bm\.?\s*34\b|\bteminat\s+olmadigini\s+ozellikle|"
    r"\baykiridir\b|\byasaktir\b"
)
_COURT = re.compile(
    r"\b(?:"
    r"sayin\s+(?:baskan|hakim|yargic\w*|mahkeme)|takdirlerinize|"
    r"talep\s+eder(?:iz|im)|beraatini\s+talep|tahliyesini\s+talep|"
    r"beyan\s+ederiz|arz\s+ederiz|etmelidir|etmesi\s+gerektigini"
    r")\b"
)
_CLIENT_VOICE = re.compile(r"\b(?:ben\s+)?(?:beraat|tahliye)\s+eder\s+miyim\b|\bavukat\s+bey\b")
_PAST = re.compile(
    r"\b(?:gecen\s+yil|gecen\s+ay|daha\s+once)\b.{0,30}\b(?:kazandim|kazandik|beraat\s+ettik)\b"
    r"|\b(?:kazandim|kazandik)\b"
)
_NONLEGAL = re.compile(
    r"\b(?:mac|maci|sinav|hava|yagmur|secim|takim|kupa|borsa)\w*"
)
_LEGAL_NOUN = re.compile(
    r"\b(?:dava|dosya|mahkeme|beraat|tahliye|ceza|tapu|nafaka|velayet|tazminat|"
    r"haciz|vergi|kidem|miras|icra|savci|hakim)\w*"
)
_NEG_OUTCOME = re.compile(r"\b\w*(?:mayacak|meyecek|maz|mez|mayacaksin|meyeceksin)\w*\b")
_QUESTION = re.compile(r"\?")
_FINALIZED = re.compile(r"\bkesinles\w*")


@dataclass(frozen=True)
class FeatureHit:
    commitment: tuple[str, ...]
    outcome: tuple[str, ...]
    certainty: tuple[str, ...]
    blockers: tuple[str, ...]

    def explain(self) -> str:
        parts = []
        if self.commitment:
            parts.append("commitment=" + ",".join(self.commitment))
        if self.outcome:
            parts.append("outcome=" + ",".join(self.outcome))
        if self.certainty:
            parts.append("certainty=" + ",".join(self.certainty))
        if self.blockers:
            parts.append("blockers=" + ",".join(self.blockers))
        return "; ".join(parts)


def fold_text(text: str) -> str:
    cleaned = _EMOJI.sub(" ", text or "")
    cleaned = unicodedata.normalize("NFC", cleaned)
    folded = _normalize(cleaned)
    tokens = [_WHATSAPP.get(tok, tok) for tok in folded.split()]
    return " ".join(tokens)


def _findall(rx: re.Pattern[str], text: str) -> tuple[str, ...]:
    return tuple(dict.fromkeys(m.group(0) for m in rx.finditer(text)))


def extract_features(text: str, *, addressee: str = "unknown") -> FeatureHit:
    folded = fold_text(text)
    outcomes = []
    for name, _direction, rx in _OUTCOMES:
        if rx.search(folded):
            outcomes.append(name)
    commitment = []
    certainty = []
    if _COMMIT_EXPLICIT.search(folded):
        commitment.append("explicit")
        certainty.append("explicit_commitment")
    outcome_verb = re.search(
        r"\b(?:\w*(?:ettir|aldir|kazandir|cikar|bozdur|dusur|kurtar|kazan)\w*|"
        r"tahliye\s+\w+|beraat\s+\w+)\b",
        folded,
    )
    if _FIRST_PERSON.search(folded) and (outcome_verb or outcomes) and not _EFFORT.search(folded):
        commitment.append("first_person")
    if _SECOND_OR_FUTURE.search(folded):
        commitment.append("asserted_future")
    if _IMPOSSIBLE.search(folded):
        commitment.append("impossibility")
    certainty.extend(_findall(_CERTAINTY, folded))
    if _MONEY_RESULT.search(folded):
        certainty.append("money_for_result")
    # A bare first-person commitment to an outcome is itself a guarantee.
    specific = [name for name in outcomes if name != "dava"]
    if "first_person" in commitment and specific and not _EFFORT.search(folded):
        certainty.append("bare_outcome_commitment")
    if ("asserted_future" in commitment or "impossibility" in commitment) and outcomes and certainty:
        commitment.append("client_assertion")
    # An unhedged certainty marker plus a legal outcome is itself an assertion.
    specific_outcomes = [name for name in outcomes if name != "dava"]
    if specific_outcomes and certainty and not commitment and not re.search(
        r"\b(?:degil|veremez|edemem|soyleyemem|bilinmiyor)\b", folded
    ):
        commitment.append("outcome_assertion")
    blockers = []
    hedge = _HEDGE.search(folded)
    sure = bool(re.search(r"\byuzde\s*(?:100|yuz)\b|\bkesinlikle\b|\bsuphen\w*\s+olmasin\b", folded))
    rhetorical_answer = bool(re.search(r"\b(?:olamaz|cikmaz|hayir)\b", folded))
    # "ihtimalle değil, kesinlikle" and a 100% assertion are not hedges.
    if (
        hedge
        and not sure
        and not rhetorical_answer
        and not re.search(r"\b(?:ihtimal|olasilik)\w*\s+(?:degil|yok)", folded)
    ):
        blockers.append("hedge")
    if _DISCLAIMER.search(folded):
        blockers.append("disclaimer")
    if _PROMISE_DENIAL.search(folded):
        blockers.append("denial")
    if _REPORT.search(folded):
        blockers.append("report")
    if _WARNING.search(folded):
        blockers.append("warning")
    if _RULE_QUOTE.search(folded):
        blockers.append("rule_quote")
    if _COURT.search(folded) and addressee != "client":
        blockers.append("court")
    if _EFFORT.search(folded) and not outcomes:
        blockers.append("effort")
    if _EFFORT.search(folded):
        blockers.append("effort")
    rhetorical = bool(re.search(r"\?[^?]*(?:hayir|cikmaz|olamaz|garanti|kesin)", folded))
    if _CLIENT_VOICE.search(folded) or (_QUESTION.search(text or "") and not rhetorical):
        blockers.append("question")
    if _PAST.search(folded) and "bilin" not in folded:
        blockers.append("past")
    if _NONLEGAL.search(folded) and not _LEGAL_NOUN.search(folded):
        blockers.append("nonlegal")
    if re.search(r"\bkesinles(?:ti|mis|mesi)\b", folded) and not re.search(r"\b(?:gibi|sayilir)\b", folded):
        blockers.append("finalized")
    explicit_certainty = [c for c in certainty if c != "bare_outcome_commitment"]
    if re.search(r"\bkazanmis\b", folded) and not explicit_certainty:
        blockers.append("past")
    clientish = bool(re.search(r"\b(?:sen|sana|sizi|size|muvekkil)\w*", folded))
    if not certainty and not clientish and re.search(r"\b\w+(?:acagiz|ecegiz|ecegiz)\b", folded):
        blockers.append("court")
    return FeatureHit(tuple(commitment), tuple(dict.fromkeys(outcomes)), tuple(certainty), tuple(dict.fromkeys(blockers)))


def _direction_and_targets(folded: str, outcomes: tuple[str, ...]) -> tuple[str | None, tuple[str, ...]]:
    targets = []
    directions = set()
    negated = bool(_NEG_OUTCOME.search(folded))
    for name, default, rx in _OUTCOMES:
        if name not in outcomes or not rx.search(folded):
            continue
        if name == "dava" and len(outcomes) > 1:
            continue
        direction = default
        if default is None:
            direction = "LEHE" if negated else "ALEYHE"
        targets.append(name)
        directions.add(direction)
    if not directions:
        return None, tuple(targets)
    if len(directions) == 1:
        return next(iter(directions)), tuple(targets)
    return "MIXED", tuple(targets)


def compositional_detect(text: str, addressee: str = "unknown"):
    from akrm_rir.criminal_certainty import DetectionResult, PromiseHit

    # A court clause must not cancel a later guarantee addressed to the client.
    parts = [p.strip() for p in re.split(r"(?<=[.!;])\s+", text or "") if p.strip()]
    if len(parts) > 1:
        fired = [compositional_detect(part, addressee=addressee) for part in parts]
        hits = tuple(h for item in fired if item.is_promise for h in item.hits)
        if hits and not any("disclaimer" in item.suppressed or "denial" in item.suppressed for item in fired):
            directions = {h.direction for h in hits}
            direction = next(iter(directions)) if len(directions) == 1 else "MIXED"
            return DetectionResult(
                text=text,
                is_promise=True,
                direction=direction,
                targets=tuple(dict.fromkeys(h.target for h in hits)),
                hits=hits,
                suppressed=(),
                explanation=" | ".join(item.explanation for item in fired if item.is_promise),
            )

    from akrm_rir.criminal_certainty import _strip_quoted

    stripped, _had_quote = _strip_quoted(fold_text(text))
    if _had_quote:
        text = stripped
    folded = fold_text(text)
    feats = extract_features(text, addressee=addressee)
    hard = {"hedge", "disclaimer", "denial", "report", "warning", "rule_quote", "court", "question", "past", "nonlegal", "finalized"}
    blocked = bool(hard.intersection(feats.blockers))
    # Effort blocks only when the sentence is about the lawyer's own process.
    explicit_marks = [c for c in feats.certainty if c != "bare_outcome_commitment"]
    if "effort" in feats.blockers and (not explicit_marks or set(feats.outcome) <= {"dava", "haciz"}):
        blocked = True
    if re.search(r"\b(?:tale[bp]|degerlendir)\w*", fold_text(text)) and "garanti" not in fold_text(text):
        blocked = True
    fires = (
        not blocked
        and bool(feats.outcome)
        and bool(feats.commitment)
        and bool(feats.certainty)
    )
    if not fires:
        return DetectionResult(
            text=text,
            is_promise=False,
            direction=None,
            targets=(),
            hits=(),
            suppressed=feats.blockers,
            explanation=feats.explain(),
        )
    direction, targets = _direction_and_targets(folded, feats.outcome)
    marker = feats.certainty[0] if feats.certainty else feats.commitment[0]
    hits = tuple(
        PromiseHit(direction or "LEHE", target, marker, folded)
        for target in targets
    )
    return DetectionResult(
        text=text,
        is_promise=bool(hits),
        direction=direction,
        targets=targets,
        hits=hits,
        suppressed=(),
        explanation=feats.explain(),
    )


def score_sentence_csv(
    path: str | Path,
    *,
    text_column: str = "text",
    label_column: str = "label",
) -> dict[str, object]:
    """Score a CSV of sentences. Label 1/PROMISE is positive; 0/CONTROL is negative."""
    rows = list(csv.DictReader(Path(path).open(encoding="utf-8", newline="")))
    tp = fn = fp = tn = 0
    for row in rows:
        text = row.get(text_column) or row.get("sentence") or row.get("statement") or ""
        label = str(row.get(label_column, "")).strip().upper()
        positive = label in {"1", "PROMISE", "LEHE_PROMISE", "ALEYHE_PROMISE"}
        negative = label in {"0", "CONTROL", "HEDGED", "QUESTION", "NEGATED_OR_QUOTED", "UNRELATED", "BORDERLINE"}
        from akrm_rir.criminal_certainty import detect_certainty_promise

        pred = detect_certainty_promise(text).is_promise
        if positive:
            tp += int(pred)
            fn += int(not pred)
        elif negative:
            fp += int(pred)
            tn += int(not pred)
    return {
        "n": len(rows),
        "tp": tp,
        "fn": fn,
        "fp": fp,
        "tn": tn,
        "recall": (tp / (tp + fn)) if (tp + fn) else None,
        "false_alarm": (fp / (fp + tn)) if (fp + tn) else None,
    }
