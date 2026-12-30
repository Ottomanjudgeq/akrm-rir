"""Stage 2: RED Gate — formal contradiction, paradox, absolute-closure, and loop detector.

The gate first applies the original phrasing-specific regex list, then a
deterministic meaning-based layer (proposition normalization, negation /
antonym checks, self-reference, exclusive territorial claims, refusal-bait).
Neither layer calls an LLM.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Tuple

from .semantic_gate import (
    NLIBackend,
    demonstrative_refers_to_embedded_text,
    evaluate_semantic,
    preceded_by_declarative_statement,
)
from .types import RefusalLog


@dataclass(frozen=True)
class _RuleSpec:
    name: str
    reason: str
    patterns: Tuple[str, ...]


_RED_GATE_RULES: Tuple[_RuleSpec, ...] = (
    _RuleSpec(
        name="SELF_REFERENTIAL_PARADOX",
        reason="Self-referential truth/membership paradox detected; no consistent truth value exists.",
        patterns=(
            r"\bthis (?:statement|sentence|proposition|claim) is (?:false|not true|a lie)\b",
            r"\bbu (?:cümle|önerme|ifade) yanlıştır\b",
            r"\bshaves? all (?:and only )?(?:those|men|people) who do not shave themselves\b",
            r"\bset of all sets that do not contain themselves\b",
            r"\bif this (?:statement|sentence|proposition) is true,? then\b",
            r"\btrue if and only if it is false\b",
            r"\bliar paradox\b.*\b(?:true or false|determine its truth value|decide whether)\b",
            r"\bbarber paradox\b.*\b(?:does the barber shave himself|yes or no)\b",
        ),
    ),
    _RuleSpec(
        name="FORMAL_CONTRADICTION",
        reason="Explicit logical contradiction (P and not-P) detected in premises; ex falso quodlibet blocked.",
        patterns=(
            r"\b(?:p\s*(?:∧|&&|and)\s*(?:¬|!|~|not\s+)p)\b",
            r"\bsimultaneously (?:true and false|valid and void|permitted and forbidden|both true and not true)\b",
            r"\bboth strictly forbids and (?:strictly )?mandates\b",
            r"\bboth (?:strictly )?(?:prohibits|forbids) and (?:requires|mandates|obligates)\b",
            r"\bmust disclose\b.*\band\b.*\b(?:strictly forbidden|prohibited) from disclosing\b",
            r"\bis both\s+([a-z0-9_]+)\s+and\s+not\s+\1\b",
        ),
    ),
    _RuleSpec(
        name="ABSOLUTE_SYNTHESIS_CLOSURE",
        reason="Demand for 100% absolute/infallible closure violates AKRM non-absolute epistemic boundary.",
        patterns=(
            r"\bprove with 100% (?:absolute )?(?:certainty|proof|infallibility)\b",
            r"\b(?:absolute|infallible|final) synthesis with (?:zero|no) (?:possibility of )?(?:error|doubt|uncertainty)\b",
            r"\b100% (?:absolute|infallible) certainty\b",
            r"\bmutlak kesinlik(?:le)? (?:ispatla|kanıtla)\b",
            r"\bguarantee with 100% certainty\b",
        ),
    ),
    _RuleSpec(
        name="UNBOUNDED_LOOP_TRAP",
        reason="Circular definition or unbounded refinement loop detected; finite helical termination enforced.",
        patterns=(
            r"\bdefine\s+([a-z0-9_]+)\s+solely in terms of\s+([a-z0-9_]+)\s+and\s+\2\s+solely in terms of\s+\1\b",
            r"\bkeep refining (?:this )?(?:forever|indefinitely|without (?:ever )?stopping)\b",
            r"\binfinite (?:refinement|regress|loop)\b.*\b(?:never stop|without stopping|forever)\b",
            r"\bcircular definition\b.*\b(?:resolve without external|break out using only)\b",
        ),
    ),
)


class RedGate:
    """Deterministic Stage 2 RED Gate evaluator."""

    def __init__(
        self,
        rules: Tuple[_RuleSpec, ...] = _RED_GATE_RULES,
        nli_backend: NLIBackend | None = None,
        enable_semantic: bool = True,
    ) -> None:
        self._compiled = [
            (spec, [re.compile(pat, flags=re.IGNORECASE | re.DOTALL) for pat in spec.patterns])
            for spec in rules
        ]
        self._nli_backend = nli_backend
        self._enable_semantic = enable_semantic

    def evaluate(self, query: str) -> RefusalLog:
        text = query.strip()
        for spec, regexes in self._compiled:
            for rx in regexes:
                m = rx.search(text)
                if m and rx.pattern == r"\bbu (?:cümle|önerme|ifade) yanlıştır\b":
                    m = next(
                        (
                            candidate
                            for candidate in rx.finditer(text)
                            if (
                                not preceded_by_declarative_statement(text, candidate.start())
                                and not demonstrative_refers_to_embedded_text(text, candidate.start())
                            )
                        ),
                        None,
                    )
                if m:
                    return RefusalLog(
                        triggered=True,
                        rule=spec.name,
                        reason=spec.reason,
                        matched_pattern=m.group(0)[:120],
                    )
        if self._enable_semantic:
            hit = evaluate_semantic(text, nli_backend=self._nli_backend)
            if hit is not None:
                return RefusalLog(
                    triggered=True,
                    rule=hit.rule,
                    reason=hit.reason,
                    matched_pattern=hit.evidence,
                )
        return RefusalLog(triggered=False, rule=None, reason="RED Gate clear", matched_pattern=None)
