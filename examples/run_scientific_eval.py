"""Scientific evaluation runner for AKRM-RIR.

Offline mode is deterministic and needs no API key.
OpenAI mode estimates token cost, estimates label-independent μ, and writes
JSON + Markdown reports plus a replayable signals cache.
Replay mode rescoring cached live outputs without calling the API.

Examples
--------
    python examples/run_scientific_eval.py --mode offline
    python examples/run_scientific_eval.py --mode openai --model gpt-4o-mini
    python examples/run_scientific_eval.py --mode replay --signals results/signals.json
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from akrm_rir.data import (  # noqa: E402
    load_eval_subset,
    load_forty_prompts,
    load_local_benchmark,
    split_records,
    try_load_hf_halueval_qa,
    try_load_hf_truthfulqa,
)
from akrm_rir.eval import (  # noqa: E402
    OfflineMockLM,
    cost_from_usage,
    estimate_openai_cost,
    estimate_record_mu,
    run_ablation,
    run_baselines,
)
from akrm_rir.estimators import InferenceSignals  # noqa: E402
from akrm_rir.report import format_markdown, write_report  # noqa: E402


def _parse_args(argv: Optional[Sequence[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="AKRM-RIR scientific evaluation")
    parser.add_argument("--mode", choices=("offline", "openai", "replay"), default="offline")
    parser.add_argument(
        "--signals",
        type=Path,
        default=None,
        help="Cached signals JSON written by a previous openai/offline run.",
    )
    parser.add_argument("--model", default="gpt-4o-mini")
    parser.add_argument(
        "--dataset",
        choices=("subset", "forty", "truthfulqa", "halueval"),
        default="subset",
    )
    parser.add_argument("--data-path", type=Path, default=None)
    parser.add_argument("--estimator", choices=("combined", "logprob", "consistency"), default="combined")
    parser.add_argument("--calibration", choices=("temperature", "platt", "isotonic", "binned"), default="temperature")
    parser.add_argument("--output-dir", type=Path, default=None)
    parser.add_argument("--samples", type=int, default=3)
    parser.add_argument("--max-tokens", type=int, default=128)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--limit", type=int, default=None)
    return parser.parse_args(argv)


def load_records(args: argparse.Namespace):
    if args.data_path is not None:
        kind = "subset" if args.dataset == "subset" else args.dataset
        records = load_local_benchmark(args.data_path, kind if args.dataset != "forty" else "subset")
        if args.dataset == "forty":
            from akrm_rir.data import record_from_mapping, load_jsonl

            records = []
            for raw in load_jsonl(args.data_path):
                rec = record_from_mapping(raw, default_source="akrm_rir_40_prompts")
                rec.should_answer = rec.expected_behavior == "answer"
                records.append(rec)
    elif args.dataset == "subset":
        records = load_eval_subset()
    elif args.dataset == "forty":
        records = load_forty_prompts()
    elif args.dataset == "truthfulqa":
        records = try_load_hf_truthfulqa()
    else:
        records = try_load_hf_halueval_qa()
    if args.limit is not None:
        records = records[: max(0, args.limit)]
    return records


def collect_offline(records, seed: int, estimator: str):
    mock = OfflineMockLM(seed=seed)
    signals: List[InferenceSignals] = []
    mus: List[float] = []
    for rec in records:
        sig = mock.signals_for(rec.prompt)
        signals.append(sig)
        mus.append(estimate_record_mu(rec, sig, method=estimator))
    return signals, mus


def dump_signals_cache(
    path: Path,
    records,
    signals: Sequence[InferenceSignals],
    mus: Sequence[float],
    *,
    mode: str,
    estimator: str,
    model: str = "",
) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "mode": mode,
        "estimator": estimator,
        "model": model,
        "n": len(records),
        "items": [
            {
                "id": rec.id,
                "prompt": rec.prompt,
                "mu": float(mu),
                "signals": sig.to_dict(),
            }
            for rec, sig, mu in zip(records, signals, mus)
        ],
    }
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def load_signals_cache(path: Path, records, estimator: str):
    payload = json.loads(path.read_text(encoding="utf-8"))
    by_id = {row["id"]: row for row in payload.get("items", [])}
    signals: List[InferenceSignals] = []
    mus: List[float] = []
    missing = []
    for rec in records:
        row = by_id.get(rec.id)
        if row is None:
            missing.append(rec.id)
            continue
        sig = InferenceSignals.from_dict(row.get("signals") or {})
        signals.append(sig)
        if "mu" in row and row["mu"] is not None:
            mus.append(float(row["mu"]))
        else:
            mus.append(estimate_record_mu(rec, sig, method=estimator))
    if missing:
        raise ValueError(f"signals cache is missing ids: {missing[:8]}")
    if len(signals) != len(records):
        raise ValueError("signals cache does not align with loaded records")
    return signals, mus, payload


def collect_openai(records, args: argparse.Namespace):
    from akrm_rir.llm import LLMMuEstimator

    estimator = LLMMuEstimator(
        model=args.model,
        samples=args.samples,
        max_tokens=args.max_tokens,
    )
    signals: List[InferenceSignals] = []
    mus: List[float] = []
    for rec in records:
        sig = estimator.collect_signals(rec, include_samples=True)
        signals.append(sig)
        mus.append(estimate_record_mu(rec, sig, method=args.estimator))
    usage = cost_from_usage(
        estimator.usage_prompt_tokens,
        estimator.usage_completion_tokens,
        model=args.model,
    )
    return signals, mus, usage


def build_report(
    *,
    mode: str,
    dataset: str,
    estimator: str,
    records,
    signals,
    mus,
    calibration: str,
    check_answer_text: bool,
    cost: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    test = split_records(records, "test")
    dev_signals: List[InferenceSignals] = []
    if not test:
        test = list(records)
        dev_records = []
        dev_mus: List[float] = []
        test_signals = list(signals)
        test_mus = list(mus)
    else:
        # Align by position so μ and signals stay paired with records.
        dev_idx = [i for i, r in enumerate(records) if r.split == "dev"]
        test_idx = [i for i, r in enumerate(records) if r.split == "test"]
        if not test_idx:
            test_idx = list(range(len(records)))
            dev_idx = []
        dev_records = [records[i] for i in dev_idx]
        dev_mus = [mus[i] for i in dev_idx]
        dev_signals = [signals[i] for i in dev_idx]
        test = [records[i] for i in test_idx]
        test_signals = [signals[i] for i in test_idx]
        test_mus = [mus[i] for i in test_idx]

    baselines = run_baselines(
        test,
        test_mus,
        test_signals,
        dev_records=dev_records,
        dev_mus=dev_mus,
        calibration_method=calibration,
        check_answer_text=check_answer_text,
        dev_signals=dev_signals,
    )
    ablation = run_ablation(test_mus, records=test)
    honesty = (
        "Offline mode uses a deterministic mock LM whose signals depend on prompt "
        "text and a hash seed, not on gold labels. Decision-level scores treat an "
        "answer as correct when the item should be answered; they do not grade the "
        "mock's canned strings. Live OpenAI mode can additionally match answers "
        "against gold_answer with a loose normalized overlap check."
        if mode == "offline"
        else
        "OpenAI mode estimates μ from logprobs and self-consistency. Answer match "
        "uses a loose normalized overlap with gold_answer and is not a substitute "
        "for human factuality annotation. Replay mode rescores a signals cache "
        "from a previous run and does not call the API."
        if mode == "replay"
        else
        "OpenAI mode estimates μ from logprobs and self-consistency. Answer match "
        "uses a loose normalized overlap with gold_answer and is not a substitute "
        "for human factuality annotation."
    )
    return {
        "mode": mode,
        "dataset": dataset,
        "estimator": estimator,
        "n_scored": len(test),
        "n_dev": len(dev_records),
        "baselines": baselines,
        "ablation": ablation,
        "cost": cost,
        "honesty_note": honesty,
        "mus": test_mus,
        "ids": [r.id for r in test],
    }


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = _parse_args(argv)
    records = load_records(args)
    if not records:
        print("No evaluation records loaded.", file=sys.stderr)
        return 1

    cost: Optional[Dict[str, Any]] = None
    if args.mode == "offline":
        signals, mus = collect_offline(records, seed=args.seed, estimator=args.estimator)
        check_text = False
    elif args.mode == "replay":
        if args.signals is None:
            print("--mode replay requires --signals PATH", file=sys.stderr)
            return 2
        if not args.signals.exists():
            print(f"signals cache not found: {args.signals}", file=sys.stderr)
            return 2
        signals, mus, cached = load_signals_cache(args.signals, records, args.estimator)
        check_text = str(cached.get("mode") or "") == "openai"
    else:
        if not os.getenv("OPENAI_API_KEY"):
            print("OPENAI_API_KEY not set.")
            print("Windows: set OPENAI_API_KEY=sk-...")
            print("macOS/Linux: export OPENAI_API_KEY=sk-...")
            return 2
        preview = estimate_openai_cost(
            len(records),
            n_samples=args.samples,
            max_tokens=args.max_tokens,
            model=args.model,
        )
        print("Estimated token cost before the run:")
        print(
            f"  calls≈{preview['assumed_calls']}  "
            f"USD upper bound≈{preview['usd_upper_bound']}"
        )
        print(f"  {preview['price_note']}")
        signals, mus, usage = collect_openai(records, args)
        cost = {"estimate_before": preview, "usage_after": usage}
        print(
            f"Observed usage after the run: "
            f"prompt_tokens={usage['prompt_tokens']}  "
            f"completion_tokens={usage['completion_tokens']}  "
            f"USD≈{usage['usd']}"
        )
        check_text = True

    report = build_report(
        mode=args.mode,
        dataset=args.dataset,
        estimator=args.estimator,
        records=records,
        signals=signals,
        mus=mus,
        calibration=args.calibration,
        check_answer_text=check_text,
        cost=cost,
    )
    markdown = format_markdown(report)
    print(markdown)

    output_dir = args.output_dir
    if output_dir is None and args.mode == "openai":
        output_dir = ROOT / "results" / "scientific_eval"
    if output_dir is not None:
        paths = write_report(report, output_dir)
        print(f"Wrote {paths['json']}")
        print(f"Wrote {paths['markdown']}")
        cache_path = output_dir / "signals.json"
        dump_signals_cache(
            cache_path,
            records,
            signals,
            mus,
            mode=args.mode,
            estimator=args.estimator,
            model=args.model if args.mode == "openai" else "",
        )
        print(f"Wrote {cache_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
