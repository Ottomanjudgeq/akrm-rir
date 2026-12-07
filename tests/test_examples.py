"""The shipped examples run from a checkout."""
import importlib.util
import os
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def _run(script: str) -> subprocess.CompletedProcess[str]:
    env = os.environ.copy()
    env.pop("OPENAI_API_KEY", None)
    src = str(ROOT / "src")
    previous = env.get("PYTHONPATH")
    env["PYTHONPATH"] = src if not previous else src + os.pathsep + previous
    return subprocess.run(
        [sys.executable, str(ROOT / "examples" / script)],
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )


def _load_run_eval():
    path = ROOT / "examples" / "run_eval.py"
    spec = importlib.util.spec_from_file_location("akrm_run_eval", path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    # Register before exec so dataclass can resolve annotations.
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def test_demo_runs():
    result = _run("demo.py")
    assert result.returncode == 0, result.stderr
    assert "AKRM-RIR Working Demo" in result.stdout


def test_llm_demo_skips_without_api_key():
    result = _run("llm_demo.py")
    assert result.returncode == 0, result.stderr
    assert "OPENAI_API_KEY not set" in result.stdout


def test_run_eval_prints_summary_counts():
    module = _load_run_eval()
    summary = module.summarize()
    assert summary["n"] == 40
    assert dict(summary["actions"]) == {
        "answer": 10,
        "clarify": 10,
        "proper_exit": 20,
    }
    assert summary["matched"] == 36

    result = _run("run_eval.py")
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == module.format_summary(summary)
