"""6-Stage AKRM Helical Logic Machine."""

from .fuzzy_mu import build_mu_signal, compute_logprob_metrics, compute_self_consistency, detect_model_refusal, fuse_mu
from .machine import AKRMHelicalMachine, InferenceBackend
from .red_gate import RedGate
from .semantic_gate import SemanticHit, evaluate_semantic
from .types import (
    MU_MAX,
    MU_MIN,
    Decision,
    HelicalConfig,
    HelicalInput,
    MuSignal,
    RefusalLog,
    SealedOutput,
    TurnRecord,
    clamp_mu,
    compute_seal_hash,
    instability_k,
)

__all__ = [
    "AKRMHelicalMachine",
    "Decision",
    "HelicalConfig",
    "HelicalInput",
    "InferenceBackend",
    "MU_MAX",
    "MU_MIN",
    "MuSignal",
    "OpenAIHelicalBackend",
    "RedGate",
    "RefusalLog",
    "SealedOutput",
    "SemanticHit",
    "TurnRecord",
    "UsageTracker",
    "build_mu_signal",
    "clamp_mu",
    "compute_logprob_metrics",
    "compute_seal_hash",
    "compute_self_consistency",
    "detect_model_refusal",
    "evaluate_semantic",
    "fuse_mu",
    "instability_k",
]


def __getattr__(name: str):
    # Keep the live OpenAI adapter optional so offline tests can import the
    # package without installing the openai extra.
    if name in {"OpenAIHelicalBackend", "UsageTracker"}:
        from .openai_adapter import OpenAIHelicalBackend, UsageTracker

        return {"OpenAIHelicalBackend": OpenAIHelicalBackend, "UsageTracker": UsageTracker}[name]
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
