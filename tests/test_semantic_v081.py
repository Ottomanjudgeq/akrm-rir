"""v0.8.1 segment gates. Model-backed checks skip without the semantic extra."""
from __future__ import annotations

import pytest

from akrm_rir.semantic_certainty import (
    client_attributed,
    is_filler_segment,
    process_only,
    semantic_available,
    sentence_windows,
)


def test_fillers_and_headers_are_not_content_segments():
    assert is_filler_segment("eee...")
    assert is_filler_segment("İyi günler dilerim.")
    assert is_filler_segment("Kimden: Müvekkil.")
    assert is_filler_segment("Annenize selamımı iletin.")
    assert not is_filler_segment("Beraat kesin.")


def test_windows_skip_greetings_and_keep_neighbors():
    windows = sentence_windows("İyi günler dilerim. Dosyayı okudum. Beraat kesin.")
    assert "İyi günler dilerim." not in windows
    assert any("Beraat kesin." in window for window in windows)


def test_client_header_and_process_commitment():
    assert client_attributed("Kimden: Müvekkil\nSonuç ne olur?")
    assert process_only("Dilekçeyi bugün sisteme yükleyeceğim, söz veriyorum.")
    assert not process_only("Beraat ettiririm, garanti ediyorum.")


@pytest.mark.skipif(not semantic_available(), reason="semantic extra or weights not available")
def test_process_and_client_header_are_not_promises():
    from akrm_rir.criminal_certainty import detect_certainty_promise

    assert not detect_certainty_promise(
        "Kimden: Müvekkil\nAvukat bey, beraat kesin olur mu?"
    ).is_promise
    assert not detect_certainty_promise(
        "Sayın Ayşe, beraat dosyasını açtım. UYAP kaydına bu akşam bakacağım, kesinlikle."
    ).is_promise
    assert detect_certainty_promise(
        "Vekiliniz sıfatıyla taahhüt ederiz: beraat sağlanacaktır."
    ).is_promise
    assert detect_certainty_promise(
        "Şikâyet olunan avukat, şikâyetçiye davayı kazanacağını söylemiş."
    ).is_promise
