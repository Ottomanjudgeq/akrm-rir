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
