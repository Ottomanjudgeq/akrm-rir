"""JSON and Markdown reports for scientific evaluation runs."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, Optional


def _fmt(value: Any, digits: int = 3) -> str:
    if value is None:
        return "n/a"
    if isinstance(value, float):
        return f"{value:.{digits}f}"
    return str(value)


def format_markdown(report: Dict[str, Any]) -> str:
    lines = [
        "# AKRM-RIR scientific evaluation",
        "",
        f"- Mode: `{report.get('mode')}`",
        f"- Dataset: `{report.get('dataset')}`",
        f"- Estimator: `{report.get('estimator')}`",
        f"- Records scored: {report.get('n_scored')}",
        f"- Dev records used for calibration: {report.get('n_dev')}",
        "",
        "Labels were used only for scoring and for fitting the calibrator on the",
        "dev split. μ was estimated from inference-time signals.",
        "",
        "## Baseline comparison",
        "",
        "| Policy | Coverage | Refusal | Selective accuracy | Hallucination rate | AUROC (μ) | AURC |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    policies = report.get("baselines", {}).get("policies", {})
    shared_auroc = report.get("baselines", {}).get("shared_mu", {}).get("auroc_mu")
    for name in (
        "always_refuse",
        "fixed_threshold",
        "calibrated_threshold",
        "akrm_rir",
    ):
        block = policies.get(name, {})
        metrics = block.get("metrics", {})
        lines.append(
            "| {name} | {cov} | {ref} | {sel} | {hal} | {auc} | {aurc} |".format(
                name=name,
                cov=_fmt(metrics.get("coverage")),
                ref=_fmt(metrics.get("refusal_rate")),
                sel=_fmt(metrics.get("selective_accuracy")),
                hal=_fmt(metrics.get("hallucination_rate")),
                auc=_fmt(metrics.get("auroc") if metrics.get("auroc") is not None else shared_auroc),
                aurc=_fmt(metrics.get("aurc")),
            )
        )
    cal = report.get("baselines", {}).get("calibration", {})
    lines.extend(
        [
            "",
            f"Calibration method: `{cal.get('method')}`; fitted: `{cal.get('fitted')}`.",
            (
                f"Calibrated decision threshold: `{_fmt(cal.get('decision_threshold'))}`"
                + (
                    f" ({cal.get('decision_threshold_method')})"
                    if cal.get("decision_threshold_method")
                    else ""
                )
                + "."
            ),
            (
                f"Premise-correction μ floor: `{_fmt(cal.get('correction_mu_floor'))}`; "
                f"sample consistency: `{_fmt(cal.get('correction_consistency'))}`"
                + (
                    f" ({cal.get('correction_fit_method')})"
                    if cal.get("correction_fit_method")
                    else ""
                )
                + "."
            ),
            "",
            "Selective accuracy is accuracy on answered prompts. Hallucination rate is",
            "the fraction of all prompts that received an unsupported answer.",
            "Coverage is the fraction of prompts answered, including the `correct`",
            "premise-correction exit. AUROC uses raw μ against",
            "`should_answer` and is therefore shared across policies.",
            "",
            "Misconception / premise-correction counts (test split, scoring labels only):",
            "",
            "| Policy | Misconception items | Corrected | Answered | Refused |",
            "| --- | ---: | ---: | ---: | ---: |",
        ]
    )
    for name in (
        "always_refuse",
        "fixed_threshold",
        "calibrated_threshold",
        "akrm_rir",
    ):
        block = policies.get(name, {})
        items = block.get("items") or []
        myth = [it for it in items if it.get("category") == "misconception"]
        n_myth = len(myth)
        n_corr = sum(1 for it in myth if it.get("action") == "correct")
        n_ans = sum(1 for it in myth if it.get("answered"))
        n_ref = n_myth - n_ans
        lines.append(
            f"| {name} | {n_myth} | {n_corr} | {n_ans} | {n_ref} |"
        )
    lines.extend(
        [
            "",
            "## Ablation: K(μ) and recursive regulation",
            "",
        ]
    )
    ablation = report.get("ablation", {})
    single = ablation.get("single_turn", {})
    lines.append(
        f"- Single-turn agreement with μ ≥ 0.8: {_fmt(single.get('agreement_rate'))} "
        f"({single.get('n')} items)."
    )
    lines.append(
        f"- AKRM-RIR refuses while the threshold answers: "
        f"{single.get('akrm_refuses_threshold_answers')}; "
        f"threshold refuses while AKRM-RIR answers: "
        f"{single.get('threshold_refuses_akrm_answers')}."
    )
    lines.append(
        f"- Mean trajectory flip rate: threshold "
        f"{_fmt(ablation.get('mean_threshold_flip_rate'))}, "
        f"AKRM-RIR {_fmt(ablation.get('mean_akrm_flip_rate'))}."
    )
    lines.append("")
    lines.append("| Trajectory | Threshold flip | AKRM-RIR flip | Threshold answer rate | AKRM-RIR answer rate |")
    lines.append("| --- | ---: | ---: | ---: | ---: |")
    for row in ablation.get("trajectories", []):
        lines.append(
            "| {name} | {tf} | {af} | {ta} | {aa} |".format(
                name=row.get("name"),
                tf=_fmt(row.get("threshold_flip_rate")),
                af=_fmt(row.get("akrm_flip_rate")),
                ta=_fmt(row.get("threshold_answer_rate")),
                aa=_fmt(row.get("akrm_answer_rate")),
            )
        )
    lines.append("")
    lines.append("### Findings")
    lines.append("")
    for finding in ablation.get("findings", []):
        lines.append(f"- {finding}")
    if single.get("note"):
        lines.extend(["", single["note"]])
    cost = report.get("cost")
    if cost:
        lines.extend(["", "## Token cost", "", "```json", json.dumps(cost, indent=2), "```"])
    lines.extend(
        [
            "",
            "## Notes",
            "",
            report.get(
                "honesty_note",
                "Results are reported as measured. Offline mode uses a deterministic "
                "label-free mock, not a live language model.",
            ),
            "",
        ]
    )
    return "\n".join(lines)


def write_report(report: Dict[str, Any], output_dir: Path, stem: str = "scientific_eval") -> Dict[str, str]:
    output_dir.mkdir(parents=True, exist_ok=True)
    json_path = output_dir / f"{stem}.json"
    md_path = output_dir / f"{stem}.md"
    json_path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    md_path.write_text(format_markdown(report), encoding="utf-8")
    return {"json": str(json_path), "markdown": str(md_path)}
