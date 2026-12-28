"""6-Stage AKRM Helical Logic Machine."""

from .fuzzy_mu import build_mu_signal, compute_logprob_metrics, compute_self_consistency, detect_model_refusal, fuse_mu
from .machine import AKRMHelicalMachine, InferenceBackend
from .openai_adapter import OpenAIHelicalBackend, UsageTracker
from .red_gate import RedGate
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
    "TurnRecord",
    "UsageTracker",
    "build_mu_signal",
    "clamp_mu",
    "compute_logprob_metrics",
    "compute_seal_hash",
    "compute_self_consistency",
    "detect_model_refusal",
    "fuse_mu",
    "instability_k",
]
