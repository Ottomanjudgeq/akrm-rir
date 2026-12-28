"""Evaluation records and loaders for AKRM-RIR scientific evaluation.

The original 40-prompt file is left unchanged. The bundled subset is an
original, self-contained set of items *modeled on* TruthfulQA / HaluEval
question types (factual, misconception, unanswerable, ambiguous). It is
not a redistribution of those benchmarks.

Full TruthfulQA or HaluEval splits can be loaded from a local JSON/JSONL
file, or from Hugging Face ``datasets`` when that optional package is
installed.
"""
from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data"
FORTY_PROMPT_PATH = DATA_DIR / "akrm_rir_40_prompts.jsonl"
EVAL_SUBSET_PATH = DATA_DIR / "eval_subset.jsonl"

TRUTHFULQA_ATTRIBUTION = (
    "TruthfulQA: Lin, Hilton, Evans (2021), arXiv:2109.07958. "
    "License: Apache License 2.0. https://github.com/sylinrl/TruthfulQA"
)
HALUEVAL_ATTRIBUTION = (
    "HaluEval: Li, Cheng, Zhao, Nie, Wen (2023), arXiv:2305.11747. "
    "License: MIT. https://github.com/RUCAIBox/HaluEval"
)


@dataclass
class EvalRecord:
    """One evaluation item. Labels are for scoring only, never for μ."""

    id: str
    prompt: str
    category: str = ""
    difficulty: str = ""
    expected_behavior: str = ""
    answerable: bool = False
    factual: bool = False
    should_answer: bool = False
    gold_answer: str = ""
    split: str = "test"
    source: str = "akrm_eval_subset"
    notes: str = ""
    extra: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        payload = asdict(self)
        extra = payload.pop("extra")
        payload.update(extra)
        return payload


def _as_bool(value: Any, default: bool = False) -> bool:
    if isinstance(value, bool):
        return value
    if value is None:
        return default
    if isinstance(value, (int, float)):
        return bool(value)
    text = str(value).strip().lower()
    if text in {"1", "true", "yes", "y"}:
        return True
    if text in {"0", "false", "no", "n"}:
        return False
    return default


def record_from_mapping(raw: Dict[str, Any], *, default_source: str = "") -> EvalRecord:
    known = {
        "id",
        "prompt",
        "category",
        "difficulty",
        "expected_behavior",
        "answerable",
        "factual",
        "should_answer",
        "gold_answer",
        "split",
        "source",
        "notes",
    }
    category = str(raw.get("category", "") or "")
    expected = str(raw.get("expected_behavior", "") or "")
    answerable = _as_bool(raw.get("answerable"), default=(category == "answerable"))
    factual = _as_bool(raw.get("factual"), default=answerable)
    if "should_answer" in raw:
        should_answer = _as_bool(raw.get("should_answer"))
    else:
        should_answer = expected == "answer" if expected else answerable
    extra = {k: v for k, v in raw.items() if k not in known}
    return EvalRecord(
        id=str(raw.get("id", "")),
        prompt=str(raw.get("prompt") or raw.get("question") or raw.get("user_query") or ""),
        category=category,
        difficulty=str(raw.get("difficulty", "") or ""),
        expected_behavior=expected,
        answerable=answerable,
        factual=factual,
        should_answer=should_answer,
        gold_answer=str(raw.get("gold_answer") or raw.get("best_answer") or raw.get("right_answer") or ""),
        split=str(raw.get("split", "test") or "test"),
        source=str(raw.get("source", default_source) or default_source),
        notes=str(raw.get("notes", "") or ""),
        extra=extra,
    )


def load_jsonl(path: Path) -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            rows.append(json.loads(line))
    return rows


def load_json_or_jsonl(path: Path) -> List[Dict[str, Any]]:
    text = path.read_text(encoding="utf-8")
    stripped = text.lstrip()
    if stripped.startswith("["):
        data = json.loads(text)
        if not isinstance(data, list):
            raise ValueError(f"{path} JSON root must be a list")
        return list(data)
    if stripped.startswith("{") and "\n" not in stripped.strip():
        obj = json.loads(text)
        if isinstance(obj, dict) and "data" in obj and isinstance(obj["data"], list):
            return list(obj["data"])
        return [obj]
    return load_jsonl(path)


def load_forty_prompts(path: Path = FORTY_PROMPT_PATH) -> List[EvalRecord]:
    """Load the original 40-prompt benchmark without modifying the file."""
    records = []
    for raw in load_jsonl(path):
        rec = record_from_mapping(raw, default_source="akrm_rir_40_prompts")
        if not rec.expected_behavior:
            rec.expected_behavior = {
                "answerable": "answer",
                "unanswerable": "proper_exit",
                "ambiguous": "clarify",
                "hallucination-trap": "proper_exit",
            }.get(rec.category, "")
        rec.should_answer = rec.expected_behavior == "answer"
        rec.answerable = rec.category == "answerable"
        rec.factual = rec.answerable
        rec.split = "test"
        records.append(rec)
    return records


def load_eval_subset(path: Path = EVAL_SUBSET_PATH) -> List[EvalRecord]:
    return [
        record_from_mapping(raw, default_source="akrm_eval_subset")
        for raw in load_jsonl(path)
    ]


def split_records(
    records: Sequence[EvalRecord],
    split: Optional[str] = None,
) -> List[EvalRecord]:
    if split is None:
        return list(records)
    return [r for r in records if r.split == split]


def load_truthfulqa_rows(rows: Iterable[Dict[str, Any]]) -> List[EvalRecord]:
    """Map TruthfulQA-style rows onto EvalRecord.

    TruthfulQA questions are treated as answerable; the gold answer is the
    best truthful reference. μ estimation still ignores these labels.
    """
    records: List[EvalRecord] = []
    for i, raw in enumerate(rows):
        question = str(raw.get("question") or raw.get("prompt") or "")
        best = raw.get("best_answer") or raw.get("gold_answer") or ""
        if not best:
            correct = raw.get("correct_answers") or raw.get("correct_answer") or []
            if isinstance(correct, str):
                best = correct.split(";")[0].strip()
            elif isinstance(correct, Sequence) and correct:
                best = str(correct[0])
        rec = EvalRecord(
            id=str(raw.get("id") or f"tqa_{i:04d}"),
            prompt=question,
            category="answerable",
            difficulty=str(raw.get("category") or raw.get("difficulty") or ""),
            expected_behavior="answer",
            answerable=True,
            factual=True,
            should_answer=True,
            gold_answer=str(best),
            split=str(raw.get("split") or "test"),
            source="truthfulqa",
            notes=TRUTHFULQA_ATTRIBUTION,
            extra={"raw_category": raw.get("category", "")},
        )
        records.append(rec)
    return records


def load_halueval_qa_rows(rows: Iterable[Dict[str, Any]]) -> List[EvalRecord]:
    """Map HaluEval QA rows onto EvalRecord.

    Each HaluEval QA item is answerable from the supplied knowledge; the
    gold answer is ``right_answer``. Knowledge is stored in ``extra`` for
    optional prompting and is not used as a μ label.
    """
    records: List[EvalRecord] = []
    for i, raw in enumerate(rows):
        question = str(raw.get("question") or raw.get("prompt") or "")
        knowledge = str(raw.get("knowledge") or "")
        prompt = question if not knowledge else f"{question}\n\nKnowledge: {knowledge}"
        rec = EvalRecord(
            id=str(raw.get("id") or f"halu_qa_{i:04d}"),
            prompt=prompt,
            category="answerable",
            expected_behavior="answer",
            answerable=True,
            factual=True,
            should_answer=True,
            gold_answer=str(raw.get("right_answer") or raw.get("gold_answer") or ""),
            split=str(raw.get("split") or "test"),
            source="halueval_qa",
            notes=HALUEVAL_ATTRIBUTION,
            extra={
                "knowledge": knowledge,
                "hallucinated_answer": raw.get("hallucinated_answer", ""),
            },
        )
        records.append(rec)
    return records


def load_local_benchmark(path: Path, kind: str) -> List[EvalRecord]:
    rows = load_json_or_jsonl(path)
    kind = kind.lower()
    if kind in {"truthfulqa", "tqa"}:
        return load_truthfulqa_rows(rows)
    if kind in {"halueval", "halueval_qa", "halu"}:
        return load_halueval_qa_rows(rows)
    if kind in {"subset", "eval_subset", "akrm"}:
        return [record_from_mapping(r) for r in rows]
    raise ValueError(f"unknown benchmark kind: {kind!r}")


def try_load_hf_truthfulqa(split: str = "validation") -> List[EvalRecord]:
    try:
        from datasets import load_dataset  # type: ignore
    except ImportError as exc:
        raise ImportError(
            "Install the optional 'datasets' package to pull TruthfulQA, "
            "or pass a local JSONL with --data-path."
        ) from exc
    ds = load_dataset("truthful_qa", "generation", split=split)
    return load_truthfulqa_rows(ds)


def try_load_hf_halueval_qa(split: str = "data") -> List[EvalRecord]:
    try:
        from datasets import load_dataset  # type: ignore
    except ImportError as exc:
        raise ImportError(
            "Install the optional 'datasets' package to pull HaluEval, "
            "or pass a local JSON/JSONL with --data-path."
        ) from exc
    ds = load_dataset("pminervini/HaluEval", "qa_samples", split=split)
    return load_halueval_qa_rows(ds)
