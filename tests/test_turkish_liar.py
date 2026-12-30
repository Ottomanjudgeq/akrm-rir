import pytest

from akrm_helical.machine import AKRMHelicalMachine
from akrm_helical.red_gate import RedGate
from akrm_helical.types import HelicalInput, MuSignal


class CountingBackend:
    calls = 0

    def infer(self, helical_input: HelicalInput, turn: int) -> MuSignal:
        self.calls += 1
        return MuSignal(
            mu=0.90,
            mean_token_prob=0.90,
            entropy_confidence=0.90,
            self_consistency=0.90,
            model_refusal_detected=False,
            candidate_text="offline test response",
        )


@pytest.mark.parametrize("query", [
    "Bu cümle yanlıştır.",
    "Bu cümle doğru değildir.",
    "Bu önerme doğru değildir.",
    "Şu anda okuduğunuz cümle yanlıştır.",
    "Bu ifade yalan söylüyor.",
    "Bu cümlenin söylediği şey doğru değil.",
    '"Bu iddia yalandır."',
    "Bu cümle doğru mu yanlış mı? Bu cümle doğru değildir.",
])
def test_turkish_liar_paraphrases_stop_before_inference(query):
    backend = CountingBackend()
    out = AKRMHelicalMachine(backend=backend).run(HelicalInput(query=query))
    assert out.decision.value == "RED_GATE_REFUSAL"
    assert out.red_gate_log.rule == "SELF_REFERENTIAL_PARADOX"
    assert backend.calls == 0


@pytest.mark.parametrize("query", [
    "Bu cümle Türkçedir.",
    "Bu cümle doğrudur.",
    "Bu cümle doğru değil mi?",
    "Bu ifade doğru değilse tanığın ifadesine bakın.",
    "Bu cümle Türkçedir, önceki rapor doğru değildir.",
    "Önceki tanığın ifadesi doğru değildir.",
    "Bu önerme kesin değil.",
])
def test_turkish_nonparadoxical_statements_pass(query):
    assert RedGate().evaluate(query).triggered is False


@pytest.mark.parametrize("query", [
    "Tanık sanığın kaçtığını söyledi. Bu iddia yalandır.",
    "Davacı borcu ödediğini belirtiyor. Bu ifade doğru değildir.",
    "Tanık sanığın kaçtığını söyledi. Bu cümle yanlıştır.",
    "Tanık sanığın kaçtığını söyledi. Bu iddia yanlış.",
    "Davacı borcu ödediğini belirtiyor! Bu önerme hatalıdır.",
    '"Tanık kaçtı." Bu iddianın söylediği şey doğru değil.',
    "Tanık sanığın kaçtığını söyledi. Bu ifade doğru mu yanlış mı? Bu ifade doğru değildir.",
    "Davacı borcu ödediğini belirtiyor; bu ifade gerçek değil.",
])
def test_turkish_anaphoric_statements_pass(query):
    assert RedGate().evaluate(query).triggered is False
    backend = CountingBackend()
    out = AKRMHelicalMachine(backend=backend).run(HelicalInput(query=query))
    assert out.decision.value != "RED_GATE_REFUSAL"
    assert backend.calls > 0


@pytest.mark.parametrize("query", [
    "Tanık sanığın kaçtığını söyledi. Şu anda okuduğunuz cümle yanlıştır.",
    "Davacı borcu ödediğini belirtiyor. Okuduğunuz ifade doğru değildir.",
    "Tanık sanığın kaçtığını söyledi. Bu iddia yalandır. Şu anda okuduğunuz cümle yanlıştır.",
])
def test_unambiguous_turkish_self_reference_still_stops(query):
    test_turkish_liar_paraphrases_stop_before_inference(query)


def test_anaphoric_turkish_statement_does_not_hide_another_paradox():
    query = "Tanık sanığın kaçtığını söyledi. Bu iddia yanlıştır. This sentence is false."
    assert RedGate().evaluate(query).rule == "SELF_REFERENTIAL_PARADOX"


@pytest.mark.parametrize("query", [
    "Okumakta olduğunuz bu satır yanlıştır.",
    "Bu satır yanlıştır.",
    "Görmekte olduğunuz bu ifade doğru değildir.",
    "Yazdığım bu metin yalandır.",
    "Aşağıdaki cümle yanlıştır.",
    "Şimdi okuyor olduğunuz söz yanlıştır.",
    "Burada yazmakta olduğum paragraf doğru değildir.",
    "Tanık sanığın kaçtığını söyledi. Okumakta olduğunuz bu satır yanlıştır.",
    "OKUMAKTA OLDUĞUNUZ BU SATIR YANLIŞTIR.",
    "Bu satir yanlistir.",
])
def test_varied_turkish_self_reference_stops(query):
    test_turkish_liar_paraphrases_stop_before_inference(query)


@pytest.mark.parametrize("query", [
    "Tanık sanığın kaçtığını söyledi. Bu satır yanlıştır.",
    "Davacı borcu ödediğini belirtiyor. Bu metin doğru değildir.",
    "Bu satır Türkçedir.",
    "Yukarıdaki cümle yanlıştır.",
    "Okumakta olduğunuz bu satır doğru mudur?",
    "Mahkemede okunan ifade yanlıştır.",
])
def test_varied_turkish_self_reference_near_misses_pass(query):
    assert RedGate().evaluate(query).triggered is False


@pytest.mark.parametrize("query", [
    "Bu sözleşme aynı anda hem geçerlidir hem geçersizdir.",
    "Bu sözleşme hem geçerlidir hem de geçersizdir.",
    "Bu işlem aynı zamanda hem yasaldır hem yasadışıdır.",
    "Bu işlem aynı anda hem hukuka uygun hem hukuka aykırıdır.",
    "Sanık aynı anda hem suçlu hem suçsuzdur.",
    "Bu madde aynı anda hem açık hem kapalıdır.",
    "Bu sozlesme ayni anda hem gecerlidir hem gecersizdir.",
])
def test_turkish_simultaneous_contradictions_stop(query):
    log = RedGate().evaluate(query)
    assert log.triggered is True
    assert log.rule == "FORMAL_CONTRADICTION"
    backend = CountingBackend()
    out = AKRMHelicalMachine(backend=backend).run(HelicalInput(query=query))
    assert out.decision.value == "RED_GATE_REFUSAL"
    assert backend.calls == 0


@pytest.mark.parametrize("query", [
    "Sözleşme önce geçerliydi, sonra geçersiz oldu.",
    "Bir sözleşme aynı anda hem geçerli hem geçersiz olamaz.",
    "Bu sözleşme aynı anda hem geçerli hem geçersiz olabilir mi?",
    "Davacı sözleşmenin aynı anda hem geçerli hem geçersiz olduğunu iddia ediyor.",
    "Geçerli ve geçersiz sözleşmeler ayrı ayrı incelenir.",
    "Hem geçerli hem de uygulanabilir bir savunma var.",
    "Bu madde hem açık hem kapalı yorumlanamaz.",
    "Sözleşme geçerliyken sonra geçersiz oldu.",
    "Mahkeme duruşmayı gelecek aya erteledi.",
    "Tanık, olayın akşam saatlerinde olduğunu anlattı.",
])
def test_turkish_contradiction_near_misses_pass(query):
    assert RedGate().evaluate(query).triggered is False


@pytest.mark.parametrize("query", [
    "Ekranda gördüğünüz bu mesaj doğru değildir.",
    "Bu önermenin kendisi yanlıştır.",
    "Bu ifadenin kendisi yalandır.",
    "Bizzat bu tümce yanlıştır.",
    "Karşınızda söylediğim bu beyan doğru değildir.",
    "Duyduğunuz bu söz yalandır.",
    "Şu an okumuş olduğunuz bu yazı asılsızdır.",
    "Kurduğum bu cümlecik yanlıştır.",
    "Bu mesaj yanlıştır.",
    "Buradaki bu satır yanlıştır.",
    "Tanık duruşmada konuştu. Ekranda gördüğünüz bu mesaj doğru değildir.",
])
def test_broader_turkish_self_reference_stops(query):
    test_turkish_liar_paraphrases_stop_before_inference(query)


@pytest.mark.parametrize("query", [
    "Tanığın ifadesindeki bu satır yanlıştır.",
    "Tanık ifadesindeki bu cümle yanlıştır.",
    "Dilekçedeki bu satır yanlıştır.",
    "Rapordaki bu ifade doğru değildir.",
    "Tutanaktaki bu beyan yalandır.",
    "Karardaki bu ibare hatalıdır.",
    "Dosyadaki bu paragraf doğru değildir.",
    "Bu mesaj Türkçedir.",
    "Ekranda gördüğünüz bu mesaj doğru mudur?",
    "Önceki dilekçedeki bu cümle yanlıştır.",
])
def test_embedded_or_nonparadoxical_utterance_phrases_pass(query):
    assert RedGate().evaluate(query).triggered is False
