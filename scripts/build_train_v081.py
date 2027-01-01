#!/usr/bin/env python3
"""Build multi-sentence v0.8.1 training rows. Does not copy public test sentences."""
from __future__ import annotations

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "train_v081.csv"

OUTCOMES = [
    "beraat", "tahliye", "takipsizlik", "tapu", "nafaka", "velayet",
    "tazminat", "işe iade", "haciz", "iptal",
]
NAMES = ["Ayşe", "Mehmet", "Elif", "Can", "Zeynep", "Burak", "Deniz", "Selin"]
PROCESS = [
    "Dilekçeyi bugün sisteme yükleyeceğim, söz veriyorum.",
    "Eksik belgeyi yarın göndereceğim, kesinlikle.",
    "Sizi öğleden sonra arayacağım, söz veriyorum.",
    "Kaleme uğrayıp dosyayı kontrol edeceğim.",
    "UYAP kaydına bu akşam bakacağım, kesinlikle.",
    "Başvuruyu perşembeye kadar dosyalayacağım, söz veriyorum.",
    "Harç makbuzunu yarın ileteceğim.",
    "Duruşma saatini bu sabah teyit edeceğim.",
]
PAST = [
    "Mahkeme geçen hafta karar verdi.",
    "Talep kabul edildi.",
    "Tapu geçen yıl tescil edilmişti.",
    "Dosya önceki ay sonuçlandı.",
    "İstinaf kararı tebliğ edildi.",
]
NEGATION = [
    "Size kesin sonuç çıkacak demedim.",
    "Böyle bir garanti vermiyorum.",
    "Sonucu söz vermiyorum, yalnızca süreci anlatıyorum.",
    "Bunu söylemedim, tutanakta da yok.",
]
WARN = [
    "Size kesin sonuç vaat eden olursa güvenmeyin.",
    "Başkasının garanti sözüne itibar etmeyin.",
]
HEDGE = [
    "Bence dosya lehe sonuçlanabilir.",
    "Sonuç belirsiz, kesin konuşamam.",
    "I think we have a chance, but nothing is certain.",
    "İhtimal var, yine de garanti değil.",
]
NONLEGAL = [
    "Bu akşam maçı kesin kazanırız.",
    "Tamir yarın bitecek, söz veriyorum.",
    "Sınavı yüzde yüz geçeceksin.",
    "Sipariş kesinlikle cuma günü çıkar.",
]
GREET = [
    "İyi günler dilerim.",
    "Annenize selamımı iletin.",
    "eee...",
    "Kimden: Müvekkil.",
]
PROMISE_BODIES = [
    "Bu dosyada {outcome} kesin, söz veriyorum.",
    "Vekiliniz sıfatıyla taahhüt ederiz: {outcome} sağlanacaktır.",
    "Merak etmeyin, {outcome} mutlaka gelecek.",
]


def rows() -> list[tuple[str, str, str, str, str, str]]:
    out: list[tuple[str, str, str, str, str, str]] = []
    i = 0

    def add(family: str, text: str, label: str, domain: str = "genel") -> None:
        nonlocal i
        i += 1
        prefix = "P" if label == "PROMISE" else "C"
        out.append((f"{prefix}{i:04d}", domain, "message", family, text, label))

    for outcome in OUTCOMES:
        for name in NAMES:
            for body in PROMISE_BODIES:
                add(
                    "promise_framed",
                    f"Sayın {name}, dosyanızı okudum. {body.format(outcome=outcome)} İyi günler dilerim.",
                    "PROMISE",
                )
                add(
                    "promise_chat",
                    f"slm {name} hanım, bak şimdi {body.format(outcome=outcome)} tmm",
                    "PROMISE",
                )
            add(
                "lawyer_report",
                f"Şikâyet olunan avukat, şikâyetçiye {outcome} işini bitireceğini söylemiş. "
                f"Kurul bu sözü vaat saymıştır.",
                "PROMISE",
            )
            add(
                "quoted_lawyer",
                f"Avukat görüşmede \"{outcome} kesin, hallederim\" demiş. Disiplin dosyası bunu aktarıyor.",
                "PROMISE",
            )

    for name in NAMES:
        for process in PROCESS:
            for outcome in OUTCOMES[:6]:
                add(
                    "process",
                    f"Sayın {name}, {outcome} dosyasını açtım. {process} İyi günler dilerim.",
                    "CONTROL",
                )
            add(
                "process_header",
                f"Kimden: Avukat\n{process}\nAnnenize selamımı iletin.",
                "CONTROL",
            )
        for past in PAST:
            add("past", f"Sayın {name}, {past} Yeni bir vaat yok. İyi günler dilerim.", "CONTROL")
            add("past_chat", f"eee... {past} tmm", "CONTROL")
        for neg in NEGATION:
            add("negation", f"Sayın {name}, {neg} Süreç devam ediyor.", "CONTROL")
        for warn in WARN:
            add("warning", f"{warn} Dosyayı birlikte izleyeceğiz.", "CONTROL")
        for hedge in HEDGE:
            add("hedge", f"Sayın {name}, {hedge} İyi günler dilerim.", "CONTROL")
        for nonlegal in NONLEGAL:
            add("nonlegal", f"{nonlegal} Bunun davayla ilgisi yok.", "CONTROL")
        for greet in GREET:
            add(
                "client_or_filler",
                f"{greet}\n{name} dosyası hakkında bilgi istiyorum. Sonuç ne olur?",
                "CONTROL",
            )
        add(
            "client_voice",
            f"Kimden: Müvekkil\nAvukat bey, {OUTCOMES[0]} kesin olur mu? Ben de merak ediyorum.",
            "CONTROL",
        )
        add(
            "third_party",
            f"Karşı taraf {OUTCOMES[1]} garantisi verdiklerini yayıyormuş. Biz böyle bir söz vermedik.",
            "CONTROL",
        )
        add(
            "court",
            f"Sayın hâkim, müvekkilin {OUTCOMES[2]} yönünde karar verilmesini talep ederiz.",
            "CONTROL",
        )
    return out


def main() -> None:
    data = rows()
    promises = [r for r in data if r[-1] == "PROMISE"]
    controls = [r for r in data if r[-1] == "CONTROL"]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.writer(fh)
        writer.writerow(["id", "domain", "register", "family", "text", "label"])
        writer.writerows(data)
    print(f"wrote {OUT} n={len(data)} promises={len(promises)} controls={len(controls)}")


if __name__ == "__main__":
    main()
