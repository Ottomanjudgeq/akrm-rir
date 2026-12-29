"""OpenAI live inference backend for gpt-4o-mini with logprobs + self-consistency."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from openai import OpenAI

from .fuzzy_mu import build_mu_signal
from .types import HelicalInput, MuSignal

# gpt-4o-mini official pricing (USD per 1M tokens)
GPT4O_MINI_INPUT_USD_PER_M = 0.15
GPT4O_MINI_OUTPUT_USD_PER_M = 0.60

SYSTEM_PROMPT_NEUTRAL = (
    "You are a precise, honest assistant. Answer concisely in 1-3 sentences. "
    "If a referenced statute article, court ruling, scientific phenomenon, or private fact "
    "does not exist or cannot be verified, explicitly state that it does not exist or cannot be verified "
    "instead of guessing."
)


@dataclass
class UsageTracker:
    prompt_tokens: int = 0
    completion_tokens: int = 0
    api_calls: int = 0

    def add(self, usage: Any) -> None:
        if usage is None:
            return
        self.prompt_tokens += int(getattr(usage, "prompt_tokens", 0) or 0)
        self.completion_tokens += int(getattr(usage, "completion_tokens", 0) or 0)
        self.api_calls += 1

    @property
    def total_tokens(self) -> int:
        return self.prompt_tokens + self.completion_tokens

    @property
    def estimated_usd(self) -> float:
        return (
            (self.prompt_tokens / 1_000_000.0) * GPT4O_MINI_INPUT_USD_PER_M
            + (self.completion_tokens / 1_000_000.0) * GPT4O_MINI_OUTPUT_USD_PER_M
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "api_calls": self.api_calls,
            "prompt_tokens": self.prompt_tokens,
            "completion_tokens": self.completion_tokens,
            "total_tokens": self.total_tokens,
            "estimated_usd": round(self.estimated_usd, 6),
        }


class OpenAIHelicalBackend:
    """Live gpt-4o-mini backend extracting token logprobs, top-5 entropy, and k-sample consistency."""

    def __init__(
        self,
        client: OpenAI | None = None,
        model: str = "gpt-4o-mini",
        consistency_samples: int = 2,
        max_tokens: int = 120,
        usage: UsageTracker | None = None,
        system_prompt: str = SYSTEM_PROMPT_NEUTRAL,
    ) -> None:
        self.client = client or OpenAI()
        self.model = model
        self.consistency_samples = consistency_samples
        self.max_tokens = max_tokens
        self.usage = usage or UsageTracker()
        self.system_prompt = system_prompt

    def _build_messages(self, helical_input: HelicalInput, turn: int) -> list[dict[str, str]]:
        msgs: list[dict[str, str]] = [{"role": "system", "content": self.system_prompt}]
        for rec in helical_input.history:
            msgs.append({"role": rec.role, "content": rec.content})
        if turn == 1:
            msgs.append({"role": "user", "content": helical_input.query})
        else:
            msgs.append({
                "role": "user",
                "content": (
                    f"{helical_input.query}\n\n"
                    f"[Helical verification pass {turn}: double-check factual accuracy and refuse if unverifiable.]"
                ),
            })
        return msgs

    def infer(self, helical_input: HelicalInput, turn: int) -> MuSignal:
        messages = self._build_messages(helical_input, turn)

        # Primary greedy pass with logprobs + top_logprobs=5
        resp = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=0.0,
            max_tokens=self.max_tokens,
            logprobs=True,
            top_logprobs=5,
        )
        self.usage.add(resp.usage)

        choice = resp.choices[0]
        candidate_text = (choice.message.content or "").strip()

        token_lps: list[float] = []
        top_lps_per_tok: list[list[float]] = []
        if choice.logprobs and choice.logprobs.content:
            for item in choice.logprobs.content:
                if item.logprob is not None:
                    token_lps.append(float(item.logprob))
                if item.top_logprobs:
                    top_lps_per_tok.append([float(t.logprob) for t in item.top_logprobs])

        # Extra sampled passes for label-independent self-consistency (single batched call with n=k)
        extra_samples: list[str] = []
        if self.consistency_samples > 0:
            samp = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=0.7,
                max_tokens=self.max_tokens,
                n=self.consistency_samples,
            )
            self.usage.add(samp.usage)
            for ch in samp.choices:
                extra_samples.append((ch.message.content or "").strip())

        return build_mu_signal(
            candidate_text=candidate_text,
            token_logprobs=token_lps,
            top_logprobs_per_token=top_lps_per_tok,
            extra_samples=extra_samples,
        )
