"""The Mac Studio check of `check`: it runs unless git shows that nothing it depends on changed."""

import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SKIPPED = "Mac Studio check skipped"


def test_job_is_in_check_and_tagged_for_landing() -> None:
    check = (ROOT / "lefthook.yml").read_text(encoding="utf-8").partition("\ncheck:\n")[2].partition("\npre-push:\n")[0]

    assert "- name: macos-studio-package\n      tags: [macos]\n      run: sh scripts/mac_studio_check.sh\n" in check


@pytest.mark.skipif(sys.platform == "win32", reason="the job is a shell script that only a Mac runs in full")
@pytest.mark.parametrize(
    ("changed", "commit", "base", "runs"),
    [
        (None, False, True, False),
        ("README.md", True, True, False),
        ("Harness/tests/test_x.py", True, True, False),
        ("Harness/printlab/core.py", True, True, True),
        ("scripts/requirements.lock", False, True, True),
        ("Harness/printlab/new.py", False, True, True),
        (None, False, False, True),
    ],
)
def test_runs_unless_nothing_it_depends_on_changed(
    tmp_path: Path, changed: str | None, *, commit: bool, base: bool, runs: bool
) -> None:
    repo, fakes = tmp_path / "repo", tmp_path / "bin"
    env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
    env["PATH"] = f"{fakes}{os.pathsep}{env['PATH']}"
    fakes.mkdir()
    for name, body in (("uname", "echo Darwin"), ("uv", "echo python3")):
        (fakes / name).write_text(f"#!/bin/sh\n{body}\n", encoding="utf-8")
        (fakes / name).chmod(0o755)
    git = shutil.which("git")
    sh = shutil.which("sh")
    assert git
    assert sh

    def write(path: str, text: str) -> None:
        (repo / path).parent.mkdir(parents=True, exist_ok=True)
        (repo / path).write_text(text, encoding="utf-8")

    def run_git(*args: str) -> None:
        identity = ["-c", "user.name=t", "-c", "user.email=t@localhost", "-c", "commit.gpgsign=false"]
        subprocess.run([git, "-c", "core.hooksPath=/dev/null", *identity, *args], cwd=repo, env=env, check=True)

    # The stub setup says that the check went on, and stops it there.
    write("scripts/setup.sh", "echo setup-ran\nexit 7\n")
    for path in ("README.md", "scripts/requirements.lock", "Harness/printlab/core.py", "Harness/tests/test_x.py"):
        write(path, "old\n")
    run_git("init", "-q")
    run_git("add", "-A")
    run_git("commit", "-qm", "base")
    if base:
        run_git("update-ref", "refs/remotes/origin/printlab", "HEAD")
    if changed:
        write(changed, "new\n")
    if commit:
        run_git("add", "-A")
        run_git("commit", "-qm", "change")

    script = str(ROOT / "scripts/mac_studio_check.sh")
    done = subprocess.run([sh, script], cwd=repo, env=env, check=False, capture_output=True, text=True)

    assert ("setup-ran" in done.stdout) is runs, done.stdout + done.stderr
    assert (SKIPPED in done.stdout) is not runs
    assert done.returncode == (1 if runs else 0)
