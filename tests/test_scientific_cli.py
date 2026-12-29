"""Offline scientific evaluation CLI."""
import os
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def _run(args, extra_env=None):
    env = os.environ.copy()
    env.pop("OPENAI_API_KEY", None)
    src = str(ROOT / "src")
    previous = env.get("PYTHONPATH")
    env["PYTHONPATH"] = src if not previous else src + os.pathsep + previous
    if extra_env:
        env.update(extra_env)
    return subprocess.run(
        [sys.executable, str(ROOT / "examples" / "run_scientific_eval.py"), *args],
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )


def test_offline_cli_runs_without_api_key(tmp_path):
    result = _run(["--mode", "offline", "--output-dir", str(tmp_path)])
    assert result.returncode == 0, result.stderr
    assert "AKRM-RIR scientific evaluation" in result.stdout
    assert "always_refuse" in result.stdout
    assert "fixed_threshold" in result.stdout
    assert "calibrated_threshold" in result.stdout
    assert "akrm_rir" in result.stdout
    assert "Ablation" in result.stdout
    assert (tmp_path / "scientific_eval.json").exists()
    assert (tmp_path / "scientific_eval.md").exists()


def test_openai_cli_requires_key():
    result = _run(["--mode", "openai", "--model", "gpt-4o-mini"])
    assert result.returncode == 2
    assert "OPENAI_API_KEY not set" in result.stdout


def test_offline_cli_is_deterministic():
    a = _run(["--mode", "offline"])
    b = _run(["--mode", "offline"])
    assert a.returncode == 0 and b.returncode == 0
    assert a.stdout == b.stdout


def test_replay_cli_rescores_cached_signals(tmp_path):
    cached = _run(["--mode", "offline", "--output-dir", str(tmp_path)])
    assert cached.returncode == 0, cached.stderr
    signals = tmp_path / "signals.json"
    assert signals.exists()
    replay_dir = tmp_path / "replay"
    replay = _run(
        ["--mode", "replay", "--signals", str(signals), "--output-dir", str(replay_dir)]
    )
    assert replay.returncode == 0, replay.stderr
    assert "AKRM-RIR scientific evaluation" in replay.stdout
    assert "premise-correction" in replay.stdout.lower() or "Premise-correction" in replay.stdout
    assert (replay_dir / "scientific_eval.json").exists()
