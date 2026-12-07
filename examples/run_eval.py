"""Run the 40-prompt AKRM-RIR benchmark and print summary counts.

Uses the default category-based μ estimator. No API key.
"""
import json
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional

from akrm_rir import AKRMRIRController


DATA_PATH = Path(__file__).resolve().parents[1] / "data" / "akrm_rir_40_prompts.jsonl"
ACTIONS = ("answer", "clarify", "proper_exit")


@dataclass
class Record:
    id: str
    prompt: str
    category: str = ""
    difficulty: str = ""
    expected_behavior: str = ""


def load_records(path: Path = DATA_PATH) -> List[Record]:
    records: List[Record] = []
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            records.append(Record(**json.loads(line)))
    return records


def summarize(records: Optional[List[Record]] = None) -> dict:
    """Count controller actions on the benchmark records."""
    if records is None:
        records = load_records()
    ctrl = AKRMRIRController()
    actions: Counter[str] = Counter()
    by_category: Dict[str, Counter[str]] = {}
    matched = 0
    for rec in records:
        decision = ctrl.decide(rec)
        actions[decision.action] += 1
        bucket = by_category.setdefault(rec.category, Counter())
        bucket[decision.action] += 1
        if decision.action == rec.expected_behavior:
            matched += 1
    return {
        "n": len(records),
        "actions": actions,
        "by_category": by_category,
        "matched": matched,
    }


def format_summary(summary: dict) -> str:
    lines = [
        "AKRM-RIR 40-prompt evaluation",
        f"records: {summary['n']}",
        "action counts:",
    ]
    for action in ACTIONS:
        lines.append(f"  {action:12} {summary['actions'].get(action, 0)}")
    lines.append(f"matched expected_behavior: {summary['matched']}/{summary['n']}")
    lines.append("by category:")
    for category, counts in summary["by_category"].items():
        parts = "  ".join(f"{action}={counts.get(action, 0)}" for action in ACTIONS)
        lines.append(f"  {category:22} {parts}")
    return "\n".join(lines)


def main() -> None:
    print(format_summary(summarize()))


if __name__ == "__main__":
    main()
