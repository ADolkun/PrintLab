"""The Mac jobs of `check`: what selects the tests, and when the two slow checks leave early."""

import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
posix = pytest.mark.skipif(sys.platform == "win32", reason="the jobs are shell scripts that only a Mac runs in full")


@pytest.mark.parametrize("job", ["studio", "browser"])
def test_slow_check_is_in_check_and_tagged_for_landing(job: str) -> None:
    check = (ROOT / "lefthook.yml").read_text(encoding="utf-8").partition("\ncheck:\n")[2].partition("\npre-push:\n")[0]

    assert f"      tags: [macos]\n      run: sh scripts/mac_check.sh {job}\n" in check


@posix
@pytest.mark.parametrize(
    "asks", ["sys.platform == 'darwin'", 'platform.system() != "Darwin"', 'sys.platform.startswith("darwin")']
)
def test_a_new_mac_test_file_is_picked_up(tmp_path: Path, asks: str) -> None:
    selection = re.search(r"files=\$\((grep .*)\) \|\|", (ROOT / "lefthook.yml").read_text(encoding="utf-8"))
    assert selection
    (tmp_path / "Harness/tests").mkdir(parents=True)
    (tmp_path / "Harness/tests/test_new.py").write_text(f"MAC = {asks}\n", encoding="utf-8")
    (tmp_path / "Harness/tests/test_other.py").write_text("OTHER = 1\n", encoding="utf-8")
    sh = shutil.which("sh")
    assert sh

    done = subprocess.run([sh, "-c", selection[1]], cwd=tmp_path, check=True, capture_output=True, text=True)

    assert done.stdout.split() == ["Harness/tests/test_new.py"]


@posix
@pytest.mark.parametrize(
    ("job", "changed", "commit", "base", "runs"),
    [
        ("studio", None, False, True, False),
        ("studio", "README.md", True, True, False),
        ("studio", "Harness/tests/test_x.py", True, True, False),
        ("studio", "Harness/printlab/core.py", True, True, True),
        ("studio", "scripts/requirements.lock", False, True, True),
        ("studio", "scripts/init_workspace.py", True, True, True),
        ("studio", "Harness/studio/package-lock.json", True, True, True),
        ("studio", "config/profile.md.example", True, True, True),
        ("studio", "Harness/printlab/new.py", False, True, True),
        ("studio", None, False, False, True),
        ("studio", "scripts/inspector-dependencies/package-lock.json", True, True, True),
        ("browser", "scripts/inspector-dependencies/package-lock.json", True, True, True),
        ("browser", "Harness/studio/package-lock.json", True, True, True),
        ("browser", "README.md", True, True, False),
        ("browser", "scripts/verify_studio_install.py", True, True, False),
        ("browser", "Harness/studio/src/App.jsx", True, True, True),
        ("browser", "Harness/tests/test_prepared.py", True, True, True),
        ("browser", "scripts/verify_prepared_browser.py", True, True, True),
        ("browser", None, False, False, True),
    ],
)
def test_runs_unless_nothing_it_depends_on_changed(
    tmp_path: Path, job: str, changed: str | None, *, commit: bool, base: bool, runs: bool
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

    done = subprocess.run(
        [sh, str(ROOT / "scripts/mac_check.sh"), job], cwd=repo, env=env, check=False, capture_output=True, text=True
    )

    assert ("setup-ran" in done.stdout) is runs, done.stdout + done.stderr
    assert ("skipped: nothing it depends on" in done.stdout) is not runs
    assert done.returncode == (1 if runs else 0)


def test_dependabot_pull_requests_get_the_mac_job_the_landing_asks_for() -> None:
    workflow = (ROOT / ".github/workflows/stack-intel.yml").read_text(encoding="utf-8")
    mac, check = workflow.partition("\n  macos:\n")[2].split("\n  check:\n")
    # The author: `github.actor` is whoever last updated the branch.
    author = "github.event.pull_request.user.login == 'dependabot[bot]'"

    # The landing script looks for the job by this name.
    assert mac.startswith(f"    name: macOS tests\n    if: {author}\n")
    assert "lefthook run check --tag macos " in mac
    assert check.startswith("    needs: macos\n    if: always()\n")
    assert f"if: always() && {author} && needs.macos.result != 'success'\n" in check


def test_the_mac_job_runs_these_four() -> None:
    config = (ROOT / "lefthook.yml").read_text(encoding="utf-8")

    assert re.findall(r"- name: (\S+)\n      tags: \[macos\]\n", config) == [
        "macos-tests",
        "macos-swift-helper",
        "macos-studio-package",
        "macos-browser-send",
    ]
