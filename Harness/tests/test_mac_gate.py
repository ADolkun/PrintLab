"""The `gate` job of desktop.yml: a push that no Mac picked up is cancelled, anything else wrong fails."""

import json
import os
import shutil
import subprocess
import sys
import textwrap
from pathlib import Path

import pytest

WORKFLOW = Path(__file__).resolve().parents[2] / ".github/workflows/desktop.yml"
MAC = "verify (macos-latest, 3.13, Runtime/venv/bin/python)"
WINDOWS = "verify (windows-2025, 3.13, Runtime/venv/Scripts/python.exe)"


def gate_script() -> str:
    gate = WORKFLOW.read_text(encoding="utf-8").partition("\n  gate:\n")[2]
    return textwrap.dedent(gate.partition("        run: |\n")[2])


@pytest.mark.skipif(sys.platform == "win32", reason="the gate is a bash script and runs on Linux")
@pytest.mark.parametrize(
    ("jobs", "cancels"),
    [
        ([(MAC, "cancelled", 0), (WINDOWS, "success", 7), ("gate", None, 8)], True),
        ([(MAC, "cancelled", 0), (WINDOWS, "failure", 7)], False),
        # A Mac job that ran and hit its time limit.
        ([(MAC, "cancelled", 9), (WINDOWS, "success", 7)], False),
        ([(MAC, "failure", 9), (WINDOWS, "success", 7)], False),
        ([(WINDOWS, "cancelled", 0)], False),
        ([], False),
    ],
)
def test_gate_cancels_only_for_a_missing_mac(
    tmp_path: Path, jobs: list[tuple[str, str | None, int]], *, cancels: bool
) -> None:
    listed = [{"name": name, "conclusion": conclusion, "runner_id": runner} for name, conclusion, runner in jobs]
    (tmp_path / "jobs.json").write_text(json.dumps({"jobs": listed}), encoding="utf-8")
    calls = tmp_path / "calls"
    fakes = {
        # The real filter, on a canned answer: `gh api --paginate URL --jq FILTER`.
        "gh": f'if [ "$1" = api ]; then jq -r "$5" "{tmp_path}/jobs.json"; else echo "$@" >> "{calls}"; fi',
        "sleep": ":",
    }
    for name, body in fakes.items():
        (tmp_path / name).write_text(f"#!/bin/sh\n{body}\n", encoding="utf-8")
        (tmp_path / name).chmod(0o755)
    bash = shutil.which("bash")
    assert bash
    env = {
        "PATH": f"{tmp_path}{os.pathsep}{os.environ['PATH']}",
        "GITHUB_RUN_ID": "7",
        "GITHUB_RUN_ATTEMPT": "1",
        "GITHUB_REPOSITORY": "owner/repo",
    }

    done = subprocess.run([bash, "-e", "-c", gate_script()], env=env, check=False, capture_output=True)

    assert done.returncode == 1
    called = calls.read_text(encoding="utf-8") if calls.exists() else ""
    assert called == ("run cancel 7 --repo owner/repo\n" if cancels else "")
