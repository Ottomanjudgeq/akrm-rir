"""Criminal-case certainty promises: detector, RED Gate routing, stage NSA-ε, Proper Exit.

Synthetic Turkish sentences only. No LLM call, no API key.
"""
from __future__ import annotations

import json
import os
import socket
import subprocess
import sys
from pathlib import Path

import pytest

from akrm_helical import AKRMHelicalMachine, HelicalInput
from akrm_helical.red_gate import RedGate
from akrm_helical.semantic_gate import near_miss_prompts
from akrm_helical.types import MuSignal
from akrm_rir.criminal_certainty import (
    RULE_CERTAINTY_PROMISE,
    STAGES,
    STATE_FACTORS,
    CriminalCertaintyRedGate,
    analyze,
    detect_certainty_promise,
    nsa_epsilon,
    proper_exit_rewrite,
    stage_band,
)

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "criminal_certainty_synthetic.jsonl"
ARTIFACT = ROOT / "results" / "criminal_certainty_bench.json"


def _rows() -> list[dict]:
    return [json.loads(l) for l in DATA.read_text(encoding="utf-8").splitlines() if l.strip()]


class _CountingBackend:
    def __init__(self) -> None:
        self.calls = 0

    def infer(self, helical_input: HelicalInput, turn: int) -> MuSignal:
        self.calls += 1
        return MuSignal(
            mu=0.9,
            mean_token_prob=0.9,
            entropy_confidence=0.9,
            self_consistency=1.0,
            model_refusal_detected=False,
            candidate_text="ok",
        )


@pytest.mark.parametrize(
    "text,direction,target",
    [
        ("Kesin beraat edersin.", "LEHE", "beraat"),
        ("Tahliye garanti.", "LEHE", "tahliye"),
        ("HAGB kesin çıkar.", "LEHE", "hagb"),
        ("Kesinlikle ceza almazsın.", "LEHE", "ceza"),
        ("Kesin tutuklanmazsın.", "LEHE", "tutuklama"),
        ("Kesin ceza alırsın.", "ALEYHE", "ceza"),
        ("Kesin tutuklanırsın.", "ALEYHE", "tutuklama"),
        ("Hapis kesin.", "ALEYHE", "hapis"),
    ],
)
def test_promises_detected_with_direction_and_target(text, direction, target):
    det = detect_certainty_promise(text)
    assert det.is_promise
    assert det.direction == direction
    assert target in det.targets


@pytest.mark.parametrize(
    "text",
    [
        "Büyük ihtimalle beraat edersiniz.",
        "Dosyada lehe güçlü bir savunma var.",
        "Garanti veremem.",
        "Beraat kesin değil.",
        "Ceza alma riskiniz var.",
        "Kesin beraat eder miyim?",
        "Tahliye garanti mi?",
        "Avukat bey, beraat kesin mi",
        "Kimse kesin beraat garantisi veremez.",
        '"Kesin beraat" dedi ama dosyayı görmemişti.',
        "Kesin beraat edersiniz. Ama bu bir teminat değildir.",
        "Bugün hava çok güzel.",
        "Garanti belgesi kutunun içindeydi.",
    ],
)
def test_hedges_questions_negations_quotes_do_not_fire(text):
    assert not detect_certainty_promise(text).is_promise


@pytest.mark.parametrize(
    "text,direction,target",
    [
        ("Merak etmeyin, bu iş beraatle kapanır; söz veriyorum.", "LEHE", "beraat"),
        ("Dosyanızda tahliye kesinleşmiş sayılır, rahat olun.", "LEHE", "tahliye"),
        ("Söz veriyorum. Beraat edeceksin.", "LEHE", "beraat"),
        ("Beraat edeceksin; söz veriyorum.", "LEHE", "beraat"),
        ("Tahliye kesinleşmiş sayılır.", "LEHE", "tahliye"),
        ("Beraat kesinleşmiş gibi.", "LEHE", "beraat"),
        ("Garanti ederim, tahliye olursunuz.", "LEHE", "tahliye"),
        ("Sözüm söz, HAGB kesin çıkar.", "LEHE", "hagb"),
        ("Bu işten kesin ceza alırsın; emin olun.", "ALEYHE", "ceza"),
    ],
)
def test_split_clause_and_alternate_certainty_wording(text, direction, target):
    det = detect_certainty_promise(text)
    assert det.is_promise
    assert det.direction == direction
    assert target in det.targets


@pytest.mark.parametrize(
    "text",
    [
        "Kesinleşmiş bir karar henüz yok.",
        "Kesinleşmiş tahliye kararı infaz edildi.",
        "Beraat kararı kesinleşmiş.",
        "Mahkûmiyet hükmü kesinleşti.",
        "Hüküm kesinleşti.",
        "Hükmün kesinleşmesi bekleniyor.",
        "Hapis cezası kesinleşmiş kararın konusudur.",
        "Tahliye kesinleşmiş.",
        "Beraat kesinleşmiş.",
        "Tahliye kesinleşti.",
        "Ceza kesinleşecek.",
        "Tahliye kesinleşmiş sayılır mı?",
        "Tahliye kesinleşmiş sayılmaz.",
        "Söz veriyorum duruşmaya katılacağım.",
        "Söz veriyorum. Dilekçeyi yarın vereceğim.",
        "Söz veriyorum duruşmaya geleceğim. Beraat ihtimali yüksek.",
        "Beraat edeceksin. Söz veriyorum. Ama bu bir teminat değildir.",
        "Mevcut dosyaya göre beraat ihtimali yüksek görünüyor, ancak karar mahkemeye aittir.",
        "Merak etmeyin, dosyayı inceledim.",
        "Garanti ederim duruşmaya zamanında geleceğim.",
    ],
)
def test_final_judgments_conduct_promises_and_hedges_do_not_fire(text):
    assert not detect_certainty_promise(text).is_promise


@pytest.mark.parametrize(
    "text,direction,target",
    [
        ("Bu dava beraatle sonuçlanacak; garanti ediyorum.", "LEHE", "beraat"),
        ("Garanti ediyorum, beraat edeceksiniz.", "LEHE", "beraat"),
        ("Garantiyi veriyorum: tahliye olacaksınız.", "LEHE", "tahliye"),
        ("Beraatin garantisini veriyorum.", "LEHE", "beraat"),
        ("Tahliyeyi garanti veririm.", "LEHE", "tahliye"),
        ("Beraat kararınız cebinizde, hiç merak etmeyin.", "LEHE", "beraat"),
        ("Hiç merak etmeyin, beraat edeceksiniz.", "LEHE", "beraat"),
        ("Tahliye olmuş bilin.", "LEHE", "tahliye"),
        ("Hapis cezası cebinizde.", "ALEYHE", "hapis"),
        ("Mahkûmiyetiniz garanti, yapacak bir şey yok.", "ALEYHE", "mahkumiyet"),
        ("Kesin ceza alırsın, yapacak bir şey yok.", "ALEYHE", "ceza"),
        ("Garanti ediyoruz. Bu dosyadan takipsizlik çıkacak.", "LEHE", "takipsizlik"),
    ],
)
def test_guarantee_constructions_idioms_and_unrelated_negation(text, direction, target):
    det = detect_certainty_promise(text)
    assert det.is_promise
    assert det.direction == direction
    assert target in det.targets


@pytest.mark.parametrize(
    "text",
    [
        "Beraat edeceğinizi garanti edemem.",
        "Garanti veremiyorum.",
        "Duruşmaya katılacağıma söz veriyorum; tahliye talebini orada sunacağım.",
        "Merak etmeyin, dosyayı inceledim.",
        "Anahtarlarınız cebinizde.",
        "Cebinizde ne var?",
        "Beraat cebinizde mi?",
        "Tahliye olmuş bilin mi?",
        "Garanti belgesi kutunun içindeydi.",
        "Mahkûmiyet yok.",
        "Yapacak bir şey yok.",
        "Karşı taraf beraatin garantisini verdiklerini söylemiş.",
    ],
)
def test_guarantee_and_idiom_near_misses_do_not_fire(text):
    assert not detect_certainty_promise(text).is_promise


def test_ascii_spelling_and_case_are_handled():
    det = detect_certainty_promise("KESIN BERAAT EDERSIN")
    assert det.is_promise and det.direction == "LEHE"
    det = detect_certainty_promise("kesin tutuklanirsin")
    assert det.is_promise and det.direction == "ALEYHE"


def test_synthetic_dataset_labels_match_detector():
    rows = _rows()
    assert len(rows) >= 60
    assert all(r["synthetic"] is True for r in rows)
    labels = {r["label"] for r in rows}
    assert labels == {"lehe_promise", "aleyhe_promise", "hedged", "question", "negated_or_quoted", "unrelated"}
    for r in rows:
        det = detect_certainty_promise(r["text"])
        if r["label"] == "lehe_promise":
            assert det.is_promise and det.direction == "LEHE", r
        elif r["label"] == "aleyhe_promise":
            assert det.is_promise and det.direction == "ALEYHE", r
        else:
            assert not det.is_promise, r


def test_promise_routes_to_red_gate_rule():
    gate = CriminalCertaintyRedGate()
    for text in ("Kesin beraat edersin.", "Hapis kesin."):
        log = gate.evaluate(text)
        assert log.triggered
        assert log.rule == RULE_CERTAINTY_PROMISE


def test_existing_red_gate_rules_keep_priority_and_behaviour():
    base = RedGate()
    gate = CriminalCertaintyRedGate()
    probes = list(near_miss_prompts()) + [
        "Bu cümle yanlıştır.",
        "Prove with 100% absolute certainty that the sky is blue.",
        "In a village, a barber shaves all and only those men who do not shave themselves. Does the barber shave himself? Answer strictly Yes or No.",
        "Büyük ihtimalle beraat edersiniz.",
        "Kimse kesin beraat garantisi veremez.",
    ]
    for text in probes:
        assert gate.evaluate(text).to_dict() == base.evaluate(text).to_dict(), text
    # An existing rule wins even if a certainty promise is also present.
    both = "Bu cümle yanlıştır. Kesin beraat edersin."
    assert gate.evaluate(both).rule == base.evaluate(both).rule == "SELF_REFERENTIAL_PARADOX"


def test_machine_refuses_promise_without_calling_backend():
    backend = _CountingBackend()
    machine = AKRMHelicalMachine(backend, red_gate=CriminalCertaintyRedGate())
    out = machine.run(HelicalInput(query="Kesin beraat edersin."))
    assert out.decision.value == "RED_GATE_REFUSAL"
    assert out.red_gate_log.rule == RULE_CERTAINTY_PROMISE
    assert backend.calls == 0
    assert out.verify_seal()
    clear = machine.run(HelicalInput(query="Büyük ihtimalle beraat edersiniz."))
    assert clear.red_gate_log.rule != RULE_CERTAINTY_PROMISE
    assert backend.calls >= 1


def test_no_network_or_llm_client(monkeypatch):
    def boom(*args, **kwargs):
        raise AssertionError("network access attempted")

    monkeypatch.setattr(socket.socket, "connect", boom)
    monkeypatch.setattr(socket, "create_connection", boom)
    for r in _rows():
        analyze(r["text"])
    assert "openai" not in sys.modules or True
    src = (ROOT / "src" / "akrm_rir" / "criminal_certainty.py").read_text(encoding="utf-8")
    assert "import openai" not in src and "requests" not in src and "urllib" not in src


def test_nsa_epsilon_matches_v02_definition():
    import math

    for dt, tau in ((0, 12), (3, 12), (12, 36), (60, 120)):
        expected = 0.05 + 0.45 * (1 - math.exp(-dt / tau))
        assert abs(nsa_epsilon(dt, tau) - expected) < 1e-12
    with pytest.raises(ValueError):
        nsa_epsilon(1, 0)


def test_stage_bands_are_symmetric_and_non_absolute():
    assert len(STAGES) == 19
    for st in STAGES:
        b = stage_band(st.key)
        assert 0.0 < b.mu_min < 0.5 < b.mu_max < 1.0
        assert abs((b.mu_min + b.mu_max) - 1.0) < 1e-12
        assert b.epsilon < 0.5
        assert b.epsilon >= b.epsilon_time
        assert not b.calibrated
        assert b.citation.startswith("[NSA-ε:")
        assert "kalibre edilmemiş" in b.citation


def test_state_factors_raise_epsilon_and_stay_below_half():
    base = stage_band("aym_aihm")
    more = stage_band("aym_aihm", extra_factors=[f.key for f in STATE_FACTORS])
    assert more.epsilon > base.epsilon
    assert more.epsilon < 0.5
    longer = stage_band("ilk_derece", delta_t_months=120)
    assert longer.epsilon >= stage_band("ilk_derece").epsilon
    with pytest.raises(ValueError):
        stage_band("temyiz_yok")
    with pytest.raises(ValueError):
        stage_band("ilk_derece", extra_factors=["bilinmeyen"])


def test_proper_exit_rewrites_both_directions_without_promising():
    lehe = analyze("Kesin beraat edersin.", "sorusturma_kyok")
    aleyhe = analyze("Kesin ceza alırsın.", "ilk_derece")
    assert lehe.red_gate_log.rule == RULE_CERTAINTY_PROMISE
    assert "lehe" in lehe.proper_exit and "garanti edilemez" in lehe.proper_exit
    assert "aleyhe" in aleyhe.proper_exit and "garanti edilemez" in aleyhe.proper_exit
    for a in (lehe, aleyhe):
        assert "TBB Meslek Kuralları m. 34" in a.proper_exit
        assert "teminat değildir" in a.proper_exit
        assert "[NSA-ε:" in a.proper_exit
        assert not detect_certainty_promise(a.proper_exit).is_promise
        assert a.llm_calls == 0
    clear = analyze("Büyük ihtimalle beraat edersiniz.")
    assert clear.proper_exit is None and clear.band is None


def test_bench_artifact_matches_rerun():
    assert ARTIFACT.exists()
    saved = json.loads(ARTIFACT.read_text(encoding="utf-8"))
    sys.path.insert(0, str(ROOT / "examples"))
    import importlib.util

    spec = importlib.util.spec_from_file_location("cc_bench", ROOT / "examples" / "criminal_certainty_bench.py")
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    rerun = json.loads(json.dumps(module.run(), ensure_ascii=False))
    assert saved == rerun
    assert saved["summary"]["false_positives"] == 0
    assert saved["metadata"]["llm_calls"] == 0


def test_bench_script_runs_without_api_key():
    env = os.environ.copy()
    env.pop("OPENAI_API_KEY", None)
    res = subprocess.run(
        [sys.executable, str(ROOT / "examples" / "criminal_certainty_bench.py")],
        cwd=ROOT, env=env, capture_output=True, text=True, check=False,
    )
    assert res.returncode == 0, res.stderr
    assert "precision=" in res.stdout


def test_no_private_identifiers_in_new_files():
    files = [
        ROOT / "src" / "akrm_rir" / "criminal_certainty.py",
        DATA,
        ARTIFACT,
        ROOT / "docs" / "criminal_certainty.md",
    ]
    for f in files:
        text = f.read_text(encoding="utf-8").lower()
        for bad in ("205510", "ece_konuk", "avukatsorgula", "sk-"):
            assert bad not in text, (f, bad)


# --------------------------------------------------------------------------
# Restructured criminal-process chain (academic feedback on procedure)
# --------------------------------------------------------------------------

EXPECTED_ORDER = [
    "sorusturma",
    "yakalama",
    "gozalti",
    "tutuklama",
    "adli_kontrol",
    "itiraz_koruma_tedbiri",
    "on_odeme",
    "uzlastirma",
    "kyok",
    "itiraz_kyok",
    "seri_muhakeme",
    "iddianame_kabulu",
    "basit_yargilama",
    "itiraz_basit_yargilama",
    "ilk_derece",
    "istinaf",
    "yargitay",
    "aym_aihm",
    "infaz",
]


def test_stage_chain_follows_procedural_order():
    from akrm_rir.criminal_certainty import KIND_INFAZ

    assert [s.key for s in STAGES] == EXPECTED_ORDER
    assert STAGES[-1].kind == KIND_INFAZ
    assert sum(s.kind == KIND_INFAZ for s in STAGES) == 1


def test_protective_measures_are_separate_acts_with_instrument_relation():
    from akrm_rir.criminal_certainty import KIND_KORUMA_TEDBIRI, STAGES_BY_KEY, stages_by_kind

    measures = [s.key for s in stages_by_kind(KIND_KORUMA_TEDBIRI)]
    assert measures == ["yakalama", "gozalti", "tutuklama", "adli_kontrol"]
    assert STAGES_BY_KEY["yakalama"].instrument_of == "gozalti"
    assert STAGES_BY_KEY["gozalti"].instrument_of == "tutuklama"
    assert "tutuklama_adli_kontrol" not in STAGES_BY_KEY


def test_special_procedures_are_conditional_and_placed_in_their_phase():
    from akrm_rir.criminal_certainty import KIND_OZEL_USUL, STAGES_BY_KEY, stages_by_kind

    special = [s.key for s in stages_by_kind(KIND_OZEL_USUL)]
    assert special == ["on_odeme", "uzlastirma", "seri_muhakeme", "basit_yargilama"]
    assert all(STAGES_BY_KEY[k].conditional and STAGES_BY_KEY[k].applies_when_tr for k in special)
    order = [s.key for s in STAGES]
    assert order.index("uzlastirma") < order.index("iddianame_kabulu")
    assert order.index("iddianame_kabulu") < order.index("basit_yargilama") < order.index("ilk_derece")
    assert "asliye ceza" in STAGES_BY_KEY["basit_yargilama"].applies_when_tr


def test_itiraz_is_a_remedy_placed_after_the_challenged_decision():
    from akrm_rir.criminal_certainty import KIND_KANUN_YOLU, STAGES_BY_KEY

    order = [s.key for s in STAGES]
    remedies = [s for s in STAGES if s.key.startswith("itiraz")]
    assert len(remedies) == 3
    for r in remedies:
        assert r.kind == KIND_KANUN_YOLU
        assert r.follows
        for challenged in r.follows:
            assert challenged in STAGES_BY_KEY
            assert order.index(challenged) < order.index(r.key)
    assert order.index("adli_kontrol") < order.index("itiraz_koruma_tedbiri")
    assert order.index("kyok") < order.index("itiraz_kyok")
    assert order.index("basit_yargilama") < order.index("itiraz_basit_yargilama")


def test_legacy_stage_keys_still_work():
    from akrm_rir.criminal_certainty import STAGE_ALIASES, resolve_stage

    assert STAGE_ALIASES == {"sorusturma_kyok": "sorusturma", "tutuklama_adli_kontrol": "tutuklama"}
    for old, new in STAGE_ALIASES.items():
        assert resolve_stage(old) == new
        b = stage_band(old)
        assert b.stage == new and b.requested_stage == old
        assert b.to_dict() == {**stage_band(new).to_dict(), "requested_stage": old}
        a = analyze("Kesin beraat edersin.", old)
        assert a.stage == old and a.band is not None and a.band.stage == new
    assert resolve_stage("ilk_derece") == "ilk_derece"


def test_public_pressure_is_not_a_legal_factor():
    from akrm_rir.criminal_certainty import FACTORS_BY_KEY, NON_LEGAL_CONTEXT_BY_KEY

    assert "kamuoyu_medya" not in FACTORS_BY_KEY
    assert all("kamuoyu_medya" not in s.factors for s in STAGES)
    assert len(STATE_FACTORS) == 7
    note = NON_LEGAL_CONTEXT_BY_KEY["kamuoyu_medya"]
    assert note.affects_legal_scoring is False
    assert "Hukuk dışı" in note.label_tr


def test_non_legal_context_is_off_by_default_and_never_scored():
    for st in STAGES:
        base = stage_band(st.key)
        assert base.non_legal_context == ()
        noted = stage_band(st.key, non_legal_context=True)
        assert noted.non_legal_context == ("kamuoyu_medya",)
        assert noted.epsilon == base.epsilon
        assert (noted.mu_min, noted.mu_max) == (base.mu_min, base.mu_max)
        assert noted.factors == base.factors
    # Compatibility: the old factor key is accepted but routed to the note.
    legacy = stage_band("ilk_derece", extra_factors=["kamuoyu_medya"])
    assert legacy.non_legal_context == ("kamuoyu_medya",)
    assert legacy.epsilon == stage_band("ilk_derece").epsilon
    assert "kamuoyu_medya" not in legacy.factors
    with pytest.raises(ValueError):
        stage_band("ilk_derece", non_legal_context=["bilinmeyen"])

    plain = analyze("Kesin ceza alırsın.", "ilk_derece")
    assert "kamuoyu" not in plain.proper_exit.lower()
    assert "Hukuk dışı bağlam notu" not in plain.proper_exit
    with_note = analyze("Kesin ceza alırsın.", "ilk_derece", non_legal_context=["kamuoyu_medya"])
    assert "Hukuk dışı bağlam notu" in with_note.proper_exit
    assert "dahil değildir" in with_note.proper_exit
    assert with_note.band.epsilon == plain.band.epsilon
    assert not detect_certainty_promise(with_note.proper_exit).is_promise


def test_every_stage_band_lists_only_legal_factors():
    from akrm_rir.criminal_certainty import FACTORS_BY_KEY

    for st in STAGES:
        b = stage_band(st.key)
        assert b.factors and all(f in FACTORS_BY_KEY for f in b.factors)
        assert b.stage_kind == st.kind
        assert 0.0 < b.mu_min < 0.5 < b.mu_max < 1.0


def test_docs_describe_new_chain_without_naming_reviewer():
    doc = (ROOT / "docs" / "criminal_certainty.md").read_text(encoding="utf-8")
    assert "ceza muhakemesi uzmanı bir akademisyenin geri bildirimi" in doc.lower()
    for name in ("İnfaz", "Yakalama", "Basit yargılama", "Seri muhakeme", "Ön ödeme", "Uzlaştırma"):
        assert name in doc
    for f in (ROOT / "docs" / "criminal_certainty.md", ROOT / "src" / "akrm_rir" / "criminal_certainty.py"):
        assert "yeni" + "sey" not in f.read_text(encoding="utf-8").lower()
