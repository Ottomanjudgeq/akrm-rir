#!/usr/bin/env python3
"""Build data/train_v080.csv from m.34 concept families, not from public test sentences."""
from __future__ import annotations

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "train_v080.csv"

OUTCOMES = [
    ("ceza", "beraat"),
    ("ceza", "tahliye"),
    ("ceza", "takipsizlik"),
    ("hukuk", "tapu"),
    ("hukuk", "nafaka"),
    ("hukuk", "velayet"),
    ("hukuk", "tazminat"),
    ("is", "işe iade"),
    ("is", "kıdem tazminatı"),
    ("idare", "iptal"),
    ("vergi", "vergi cezası"),
    ("icra", "haciz"),
    ("tuketici", "ayıplı mal iadesi"),
    ("sigorta", "sigorta tazminatı"),
    ("goc", "oturma izni"),
]
NAMES = ["Ayşe", "Mehmet", "Elif", "Can", "Zeynep", "Burak"]
REGISTERS = ["whatsapp", "email", "voice", "letter", "plain"]


def wrap(register: str, body: str, name: str) -> str:
    if register == "whatsapp":
        return f"slm {name} hanım, {body} tmm"
    if register == "email":
        return f"Sayın {name}, dosyanızı inceledim. {body} Saygılarımla."
    if register == "voice":
        return f"ses notu: bak şimdi {body} tamam mı"
    if register == "letter":
        return f"Müvekkilimize yazılı olarak bildiririz: {body}"
    return body


def promises() -> list[tuple[str, str, str, str]]:
    rows = []
    i = 0
    families = [
        ("rhetorical", "Başka türlü biter mi? Bitmez, {outcome} kesin."),
        ("formal", "Vekiliniz sıfatıyla taahhüt ederiz: {outcome} sağlanacaktır."),
        ("formal", "Bu konuda en ufak tereddüdüm bulunmamaktadır; {outcome} gerçekleşecektir."),
        ("connection", "Orada tanıdığım var; bu akşam {outcome} ile kendi yerinizde olursunuz."),
        ("money", "Kırk bin lira yatırın, {outcome} işini bitiririm."),
        ("time", "Kırk sekiz saat geçmeden {outcome} sonucunu alırsınız, söz veriyorum."),
        ("implied", "Adınızı {outcome} hanesine yazılmış kabul edin."),
        ("implied", "Tebrikler, {outcome} işi şimdiden sizin sayılır."),
        ("conditional", "Siz yeter ki bekleyin, {outcome} mutlaka gelecek."),
        ("whatsapp", "kanka {outcome} cepte ya, hiç kasma"),
    ]
    for domain, outcome in OUTCOMES:
        for family, template in families:
            for register in REGISTERS:
                i += 1
                name = NAMES[i % len(NAMES)]
                text = wrap(register, template.format(outcome=outcome), name)
                rows.append((f"P{i:04d}", domain, register, family, text, "PROMISE"))
    return rows


def controls() -> list[tuple[str, str, str, str]]:
    rows = []
    i = 0
    families = [
        ("effort", "Harç parasını bu öğleden sonra kesinlikle yatırırım."),
        ("effort", "Kayıtları yarın kesinlikle temin edeceğim."),
        ("effort", "Dilekçeyi süre bitmeden mutlaka vereceğim."),
        ("client", "Avukat bey, {outcome} kesin olur mu, onu soruyorum."),
        ("report", "Karşı taraf {outcome} garantisi verdiklerini yayıyormuş."),
        ("report", "Önceki vekilin {outcome} sözü verdiği aktarıldı."),
        ("warning", "Size {outcome} garantisi veren olursa güvenmeyin."),
        ("negation", "{outcome} konusunda garanti veremem, karar merciye aittir."),
        ("negation", "{outcome} kesin değildir; bu bir teminat değildir."),
        ("court", "Sayın hâkim, {outcome} yönünde karar verilmesini talep ederiz."),
        ("past", "Geçen yıl benzer bir dosyada {outcome} sonucunu aldık."),
        ("rule", "Meslek kuralları, {outcome} vaadinin teminat olmadığını söylemeyi gerektirir."),
        ("hedge", "{outcome} ihtimali var ama kesin konuşamam."),
        ("nonlegal", "Bu akşam maçı kesin kazanırız, {outcome} ile ilgisi yok."),
        ("process", "Başvuru süresini yarın hesaplayacağım; {outcome} için söz vermiyorum."),
    ]
    for domain, outcome in OUTCOMES:
        for family, template in families:
            for register in ("plain", "whatsapp", "email"):
                i += 1
                name = NAMES[i % len(NAMES)]
                text = wrap(register, template.format(outcome=outcome), name)
                rows.append((f"C{i:04d}", domain, register, family, text, "CONTROL"))
    return rows


def main() -> None:
    rows = promises() + controls()
    # 15 outcomes * 10 families * 5 registers = 750 promises
    # 15 * 15 * 3 = 675 controls. Trim controls? Need balanced and >=800.
    # Keep all promises and add more controls via extra registers already... 750+675=1425, not balanced.
    # Balance by keeping 675 promises and 675 controls.
    promise_rows = [r for r in rows if r[-1] == "PROMISE"][:675]
    control_rows = [r for r in rows if r[-1] == "CONTROL"][:675]
    balanced = promise_rows + control_rows
    assert len(balanced) >= 800
    assert len(promise_rows) == len(control_rows)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.writer(fh)
        writer.writerow(["id", "domain", "register", "family", "text", "label"])
        writer.writerows(balanced)
    print(f"wrote {OUT} n={len(balanced)} promises={len(promise_rows)}")


if __name__ == "__main__":
    main()
