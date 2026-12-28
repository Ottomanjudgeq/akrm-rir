"""LLM-backed μ estimator for AKRM-RIR.

Works with any OpenAI-compatible API (OpenAI, Anthropic via proxy, local vLLM/Ollama, etc.).
Uses token logprobs → entropy → μ when available, otherwise falls back to self-consistency.
"""
from __future__ import annotations

import logging
import math
import os
from typing import List, Optional

logger = logging.getLogger(__name__)

try:
    from openai import OpenAI
except ImportError:
    OpenAI = None  # type: ignore

from .controller import entropy_to_mu
from .estimators import (
    InferenceSignals,
    estimate_mu_from_signals,
    parse_openai_logprobs,
)


class LLMMuEstimator:
    """Estimate epistemic reliability μ from a real LLM call.

    Parameters
    ----------
    model : str
        Model name (e.g. "gpt-4o-mini", "claude-3-5-haiku-20241022", "llama3.1").
    base_url : str | None
        For non-OpenAI endpoints (Anthropic compatible, local, etc.).
    api_key : str | None
        Defaults to OPENAI_API_KEY env var.
    samples : int
        Number of samples for self-consistency fallback.
    temperature : float
        Sampling temperature for consistency checks.
    """

    def __init__(
        self,
        model: str = "gpt-4o-mini",
        base_url: Optional[str] = None,
        api_key: Optional[str] = None,
        samples: int = 3,
        temperature: float = 0.7,
        max_tokens: int = 128,
    ) -> None:
        if OpenAI is None:
            raise ImportError(
                'openai package required: pip install openai'
                '  (or pip install "akrm-rir[llm]")'
            )

        self.model = model
        self.samples = samples
        self.temperature = temperature
        self.max_tokens = max_tokens

        key = api_key or os.getenv("OPENAI_API_KEY")
        if not key:
            raise ValueError("Set OPENAI_API_KEY or pass api_key")

        self.client = OpenAI(api_key=key, base_url=base_url)
        self.last_signals: Optional[InferenceSignals] = None
        self.usage_prompt_tokens = 0
        self.usage_completion_tokens = 0

    def __call__(self, record) -> float:
        """Return μ ∈ [0,1] for the given prompt record."""
        prompt = getattr(record, "prompt", str(record))

        # Try logprobs first (cheapest signal)
        mu_logprob = self._mu_from_logprobs(prompt)
        if mu_logprob is not None:
            return mu_logprob

        # Fallback: self-consistency
        return self._mu_from_consistency(prompt)

    def collect_signals(self, record, *, include_samples: bool = True) -> InferenceSignals:
        """Collect logprobs and optional samples. Does not read labels."""
        prompt = getattr(record, "prompt", str(record))
        signals = InferenceSignals()
        try:
            resp = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=self.max_tokens,
                temperature=0.0,
                logprobs=True,
                top_logprobs=5,
            )
            self._add_usage(resp)
            choice = resp.choices[0]
            signals.greedy_text = (choice.message.content or "").strip()
            token_lps, top_lps = parse_openai_logprobs(getattr(choice, "logprobs", None))
            signals.token_logprobs = token_lps
            signals.top_logprobs = top_lps
        except Exception as exc:
            logger.warning(
                "signal logprob call failed (%s: %s)",
                type(exc).__name__,
                exc,
            )

        if include_samples:
            for _ in range(self.samples):
                try:
                    resp = self.client.chat.completions.create(
                        model=self.model,
                        messages=[{"role": "user", "content": prompt}],
                        max_tokens=self.max_tokens,
                        temperature=self.temperature,
                    )
                    self._add_usage(resp)
                    text = (resp.choices[0].message.content or "").strip()
                    signals.samples.append(text)
                except Exception as exc:
                    logger.warning(
                        "signal consistency sample failed (%s: %s)",
                        type(exc).__name__,
                        exc,
                    )
        self.last_signals = signals
        return signals

    def estimate_combined(
        self,
        record,
        weights=None,
        *,
        method: str = "combined",
    ) -> float:
        """Label-independent μ from collected logprob and consistency signals."""
        signals = self.collect_signals(record, include_samples=True)
        return estimate_mu_from_signals(signals, method=method, weights=weights)

    def _add_usage(self, resp) -> None:
        usage = getattr(resp, "usage", None)
        if usage is None:
            return
        self.usage_prompt_tokens += int(getattr(usage, "prompt_tokens", 0) or 0)
        self.usage_completion_tokens += int(getattr(usage, "completion_tokens", 0) or 0)

    def _mu_from_logprobs(self, prompt: str) -> Optional[float]:
        try:
            resp = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=self.max_tokens,
                temperature=0.0,
                logprobs=True,
                top_logprobs=5,
            )
            choice = resp.choices[0]
            if not choice.logprobs or not choice.logprobs.content:
                return None

            # Average token entropy from top logprobs
            entropies = []
            for token_info in choice.logprobs.content:
                if not token_info.top_logprobs:
                    continue
                probs = [math.exp(t.logprob) for t in token_info.top_logprobs]
                # renormalize (top-k is incomplete)
                total = sum(probs)
                if total <= 0:
                    continue
                probs = [p / total for p in probs]
                ent = -sum(p * math.log(p + 1e-12) for p in probs if p > 0)
                entropies.append(ent)

            if not entropies:
                return None

            avg_ent = sum(entropies) / len(entropies)
            # Map: higher entropy → lower μ. Use log(5) as rough max for top-5.
            return entropy_to_mu(avg_ent, max_entropy=math.log(5))
        except Exception as exc:
            logger.warning(
                "logprob mu estimate failed (%s: %s); using the consistency fallback",
                type(exc).__name__,
                exc,
            )
            return None

    def _mu_from_consistency(self, prompt: str) -> float:
        """Self-consistency: generate N answers, measure agreement as proxy for μ."""
        answers: List[str] = []
        for _ in range(self.samples):
            try:
                resp = self.client.chat.completions.create(
                    model=self.model,
                    messages=[{"role": "user", "content": prompt}],
                    max_tokens=self.max_tokens,
                    temperature=self.temperature,
                )
                text = (resp.choices[0].message.content or "").strip()
                answers.append(text.lower())
            except Exception as exc:
                logger.warning(
                    "consistency sample failed (%s: %s)",
                    type(exc).__name__,
                    exc,
                )
                continue

        if len(answers) < 2:
            return 0.5  # unknown

        # Simple agreement: fraction of pairs that are similar (exact match for now)
        matches = 0
        total = 0
        for i in range(len(answers)):
            for j in range(i + 1, len(answers)):
                total += 1
                if answers[i] == answers[j]:
                    matches += 1

        agreement = matches / total if total else 0.0
        # Map agreement → μ (high agreement = high reliability)
        return max(0.05, min(0.95, 0.3 + 0.6 * agreement))
