"""rerun-missing-mac.yml: re-runs what failed for want of a Mac, and leaves every other red run alone."""

import json
import os
import re
import shutil
import subprocess
import sys
import textwrap
from pathlib import Path

import pytest

WORKFLOWS = Path(__file__).resolve().parents[2] / ".github/workflows"
RERUN = (WORKFLOWS / "rerun-missing-mac.yml").read_text(encoding="utf-8")
NO_MAC = "The job was not acquired by Runner of type hosted even after multiple attempts"
SUPERSEDED = "Canceling since a higher priority waiting request for Desktop VM verification-printlab exists"
STOPPED = "The run was canceled by @owner."
TIMED_OUT = "The job has exceeded the maximum execution time of 20m0s"
SHA = "a" * 40
NEWER = "b" * 40

Job = dict[str, object]


def job(label: str, conclusion: str, *failed_steps: str) -> Job:
    steps = [{"name": "Set up job", "conclusion": "success"}]
    steps += [{"name": name, "conclusion": "failure"} for name in failed_steps]
    return {"id": 7 if "macos" in label else 8, "labels": [label], "conclusion": conclusion, "steps": steps}


def pull(state: str = "open", author: str = "dependabot[bot]", head: str = SHA) -> dict[str, object]:
    return {"state": state, "user": {"login": author}, "head": {"sha": head}}


def mac_step() -> str:
    """The step of `check` that fails because the Mac job did, by its name in the workflow."""
    step = re.search(r"- name: (.*)\n        if: always\(\) && .*needs\.macos\.result", workflow("stack-intel.yml"))
    assert step
    return step[1]


def workflow(name: str) -> str:
    return (WORKFLOWS / name).read_text(encoding="utf-8")


MAC = job("macos-latest", "cancelled")
WINDOWS = job("windows-2025", "success")
CHECK = job("ubuntu-24.04-arm", "failure", mac_step())


def decide(
    tmp_path: Path,
    jobs: list[Job],
    *,
    note: str = NO_MAC,
    head: str = SHA,
    pulls: list[dict[str, object]] | None = None,
    attempt: int = 1,
    rerun_refused_as: str | None = None,
) -> tuple[subprocess.CompletedProcess[str], bool]:
    """Run the workflow's script on canned answers; also say whether it asked for the re-run."""
    answers = {
        f"actions/runs/5/attempts/{attempt}/jobs": {"jobs": jobs},
        "check-runs/7/annotations": [{"message": "Due to capacity constraints"}, {"message": note}],
        "commits/heads/printlab": {"sha": head},
        f"commits/{SHA}/pulls": pulls or [],
    }
    if rerun_refused_as:
        answers["actions/runs/5"] = {"status": rerun_refused_as}
    for path, answer in answers.items():
        file = tmp_path / "repos/owner/repo" / path / "answer.json"
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(json.dumps(answer), encoding="utf-8")
    calls = tmp_path / "calls"
    gh = tmp_path / "gh"
    # The real filters, on those answers: `gh api [--paginate] PATH --jq FILTER`.
    gh.write_text(
        f"""#!/bin/sh
if [ "$1" = run ]; then echo "$*" >> "{calls}"; exit {0 if rerun_refused_as is None else 1}; fi
[ "$2" != --paginate ] || shift
jq -r "$4" "{tmp_path}/$2/answer.json" || exit 1
""",
        encoding="utf-8",
    )
    gh.chmod(0o755)
    bash = shutil.which("bash")
    assert bash
    limit = re.search(r"MAX_ATTEMPTS: (\d+)", RERUN)
    assert limit
    env = {
        "PATH": f"{tmp_path}{os.pathsep}{os.environ['PATH']}",
        "GH_REPO": "owner/repo",
        "RUN": "5",
        "ATTEMPT": str(attempt),
        "EVENT": "push" if pulls is None else "pull_request",
        "SHA": SHA,
        "MAX_ATTEMPTS": limit[1],
    }
    script = textwrap.dedent(RERUN.partition("        run: |\n")[2])

    done = subprocess.run([bash, "-e", "-c", script], env=env, check=False, capture_output=True, text=True)

    called = calls.read_text(encoding="utf-8") if calls.exists() else ""
    assert called in ("", "run rerun 5 --failed\n")
    return done, bool(called)


posix = pytest.mark.skipif(sys.platform == "win32", reason="the workflow is a bash script and runs on Linux")


@posix
@pytest.mark.parametrize(
    ("jobs", "note", "reruns"),
    [
        ([MAC, WINDOWS], NO_MAC, True),
        ([MAC, WINDOWS, job("ubuntu-24.04-arm", "skipped")], NO_MAC, True),
        ([MAC, job("windows-2025", "failure", "Run tests")], NO_MAC, False),
        ([MAC, job("windows-2025", "cancelled")], NO_MAC, False),
        ([job("macos-latest", "failure", "Run tests"), WINDOWS], "Process completed with exit code 1.", False),
        ([job("macos-latest", "cancelled", "Run tests"), WINDOWS], TIMED_OUT, False),
        ([MAC, WINDOWS], SUPERSEDED, False),
        ([MAC, WINDOWS], STOPPED, False),
        ([WINDOWS], NO_MAC, False),
    ],
)
def test_a_push_is_rerun_only_for_a_missing_mac(tmp_path: Path, jobs: list[Job], note: str, *, reruns: bool) -> None:
    done, rerun = decide(tmp_path, jobs, note=note)

    assert (done.returncode, rerun) == (0, reruns), done.stdout + done.stderr


@posix
@pytest.mark.parametrize(
    ("check", "pulls", "reruns"),
    [
        (CHECK, [pull()], True),
        (job("ubuntu-24.04-arm", "failure", "Check", mac_step()), [pull()], False),
        (job("ubuntu-24.04-arm", "failure"), [pull()], False),
        (CHECK, [pull(state="closed")], False),
        (CHECK, [pull(head=NEWER)], False),
        (CHECK, [pull(author="somebody")], False),
        (CHECK, [], False),
    ],
)
def test_a_pull_request_is_rerun_only_while_it_is_dependabots_and_open(
    tmp_path: Path, check: Job, pulls: list[dict[str, object]], *, reruns: bool
) -> None:
    done, rerun = decide(tmp_path, [MAC, check], pulls=pulls)

    assert (done.returncode, rerun) == (0, reruns), done.stdout + done.stderr


@posix
def test_an_older_commit_is_left_alone(tmp_path: Path) -> None:
    done, rerun = decide(tmp_path, [MAC, WINDOWS], head=NEWER)

    assert (done.returncode, rerun) == (0, False), done.stdout + done.stderr


@posix
def test_the_twentieth_attempt_is_the_last(tmp_path: Path) -> None:
    nineteenth, nineteenth_rerun = decide(tmp_path / "nineteenth", [MAC, WINDOWS], attempt=19)
    twentieth, twentieth_rerun = decide(tmp_path / "twentieth", [MAC, WINDOWS], attempt=20)

    assert (nineteenth.returncode, nineteenth_rerun) == (0, True)
    assert (twentieth.returncode, twentieth_rerun) == (0, False)
    assert "::warning::No Mac came in 20 attempts" in twentieth.stdout


@posix
@pytest.mark.parametrize(
    ("status", "code"),
    [("queued", 0), ("in_progress", 0), ("completed", 1), pytest.param("", 1, id="the status call fails too")],
)
def test_a_refused_rerun_fails_unless_somebody_else_started_it(tmp_path: Path, status: str, code: int) -> None:
    done, rerun = decide(tmp_path, [MAC, WINDOWS], rerun_refused_as=status)

    assert (done.returncode, rerun) == (code, True), done.stdout + done.stderr


def test_it_follows_the_two_workflows_with_a_mac_job() -> None:
    names = [
        re.search(r"^name: (.*)$", workflow(path.name), re.MULTILINE)
        for path in sorted(WORKFLOWS.glob("*.yml"))
        if "macos-latest" in workflow(path.name)
    ]

    assert f"    workflows: [{', '.join(name[1] for name in names if name)}]\n" in RERUN


def test_it_starts_on_a_finished_red_run_and_reads_that_run() -> None:
    for line in (
        "    types: [completed]",
        "    branches: [printlab, 'dependabot/**']",
        "    if: github.event.workflow_run.conclusion != 'success'",
        "          RUN: ${{ github.event.workflow_run.id }}",
        "          ATTEMPT: ${{ github.event.workflow_run.run_attempt }}",
        "          EVENT: ${{ github.event.workflow_run.event }}",
        "          SHA: ${{ github.event.workflow_run.head_sha }}",
    ):
        assert f"\n{line}\n" in RERUN


def test_its_token_can_only_rerun() -> None:
    assert "\npermissions: {}\n" in RERUN
    assert re.findall(r"    permissions:\n((?:      .*\n)+?)    \S", RERUN) == ["      actions: write\n"]
