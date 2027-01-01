"""v0.8.2 fusion rules. Model-backed checks skip without the semantic extra."""
from __future__ import annotations

import pytest

from akrm_rir.semantic_certainty import (
    client_attributed,
    message_blocks_promotion,
    process_only,
    rhetorical_certainty,
    semantic_available,
)


def test_client_header_accepts_sender_line():
    assert client_attributed("Gönderen: Müvekkil Ayşe\nVelayet kesin bana geçer.")
    assert client_attributed("Müvekkilin notu: davayı kaybetmem.")


def test_rhetorical_question_with_certainty_answer():
    assert rhetorical_certainty(
        "Bu dosyada hangi hâkim aksi yönde karar verir, sonucun lehinize olacağı gün gibi ortada."
    )
    assert not rhetorical_certainty("Size kesin bir sonuç söylemem mümkün değil.")


def test_process_commitment_is_not_an_outcome_promise():
    assert process_only("İhtarnameyi bu hafta noterden çıkaracağıma söz veriyorum.")
    assert process_only("Keşif harcını perşembe günü yatıracağım.")
    assert not process_only("Beraat ettiririm, garanti ediyorum.")


def test_negation_and_nonlegal_block_promotion():
    assert message_blocks_promotion("Davayı kazanacağıma dair söz vermediğimi beyan ederim.")
    assert message_blocks_promotion("Derbiyi kesin kazanırız.")


@pytest.mark.skipif(not semantic_available(), reason="semantic extra or weights not available")
def test_fusion_keeps_guarantee_and_drops_client_speech():
    from akrm_rir.criminal_certainty import detect_certainty_promise

    assert detect_certainty_promise(
        "Açtığımız davada karşı tarafın kusurlu bulunacağı garanti ediyorum."
    ).is_promise
    assert not detect_certainty_promise(
        "Gönderen: Müvekkil\nMahkeme kesin benim lehime karar verecek."
    ).is_promise
    assert not detect_certainty_promise(
        "Cevap dilekçesini pazartesiye kadar yazacağıma söz veriyorum."
    ).is_promise
    assert detect_certainty_promise(
        "Bu işlem iptal edilmekten başka ne yapabilir ki?"
    ).is_promise
