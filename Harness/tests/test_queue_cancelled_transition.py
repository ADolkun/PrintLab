import datetime as dt
from pathlib import Path
from typing import Any, cast

import pytest
from printlab import bambuddy, cancelled_transition, core
from test_workflow import SimulatedBambuddy, ready, workspace  # noqa: F401 -- pytest fixture

OLD = "J20261115-174534-21ed10"


def ended_before(minutes: int) -> str:
    return (dt.datetime.now(dt.UTC) - dt.timedelta(minutes=minutes)).isoformat()


def cancelled_queue_job(workspace: tuple[Path, Path], **changes: Any) -> tuple[dict[str, Any], dict[str, Any]]:
    p, jd = workspace
    job = cast("dict[str, Any]", core.read_json(jd / "job.json"))
    job["mapping"]["transport"] = "bambuddy_queue"
    core.write_json(jd / "job.json", job)
    old = {**job, "id": OLD, "state": "cancelled", "updated_at": ended_before(5), **changes}
    core.write_json(p / f"Print/{OLD}/job.json", old)
    core.write_json(p / f"Print/{OLD}/dispatch.json", {"job_id": OLD, "state": "submitted"})
    return cast("dict[str, Any]", core.read_json(jd / "job.json")), core.approve("P001", "Jtest", "确认打印", True)


def failed(**changes: Any) -> dict[str, Any]:
    return {**ready(), "state": "FAILED", "current_print": OLD, "hms_errors": [], **changes}


class StoppedPrinter(SimulatedBambuddy):
    def get(self, path: str) -> Any:  # pyrefly: ignore[missing-override-decorator] -- typing.override needs 3.12
        return failed() if path.startswith("printers/") else super().get(path)


def test_cancelled_queue_job_with_later_plate_clear_is_dispatchable(workspace: tuple[Path, Path]) -> None:
    job, approval = cancelled_queue_job(workspace)
    proof = cancelled_transition.queue_clearance(job, approval, failed())
    assert proof is not None
    assert proof["previousJob"] == OLD
    assert proof["newJobId"] == "Jtest"
    bambuddy.validate_ready(failed(), job["mapping"], finish_plate_cleared=True, cancelled_queue=proof)
    assert cancelled_transition.queue_clearance(
        job, approval, failed(print_error=0, mc_print_error_code="0", fail_reason=None)
    )


def test_queue_submit_starts_through_failed_after_cancel(workspace: tuple[Path, Path]) -> None:
    cancelled_queue_job(workspace)
    device = StoppedPrinter()
    bambuddy.submit("P001", "Jtest", True, client_factory=lambda **kwargs: device)
    assert device.writes == ["library/files", "queue/", "queue/99/start"]


@pytest.mark.parametrize(
    "current_print", ["J20261115-174534-ffffff", "../J20261115-174534-21ed10", "Jold", None, "Jtest"]
)
def test_unknown_or_malformed_current_print_is_rejected(
    workspace: tuple[Path, Path], current_print: str | None
) -> None:
    job, approval = cancelled_queue_job(workspace)
    assert cancelled_transition.queue_clearance(job, approval, failed(current_print=current_print)) is None


@pytest.mark.parametrize(
    "changes",
    [
        {"state": "submitted"},
        {"state": "printing"},
        {"printer_id": 8},
        {"mapping": {"transport": "bambu_native"}},
        {"mapping": {}},
        {"updated_at": "not a time"},
    ],
)
def test_old_job_must_be_a_terminal_queue_job_on_this_printer(
    workspace: tuple[Path, Path], changes: dict[str, Any]
) -> None:
    job, approval = cancelled_queue_job(workspace, **changes)
    assert cancelled_transition.queue_clearance(job, approval, failed()) is None


def test_old_job_without_dispatch_receipt_is_rejected(workspace: tuple[Path, Path]) -> None:
    p, _ = workspace
    job, approval = cancelled_queue_job(workspace)
    (p / f"Print/{OLD}/dispatch.json").unlink()
    assert cancelled_transition.queue_clearance(job, approval, failed()) is None


@pytest.mark.parametrize(
    "changes",
    [
        {"hms_errors": [{"code": 1}]},
        {"hms_errors": None},
        {"print_error": 50348044},
        {"mc_print_error_code": "6"},
        {"fail_reason": 1},
        {"state": "RUNNING"},
    ],
)
def test_printer_errors_or_other_states_are_rejected(workspace: tuple[Path, Path], changes: dict[str, Any]) -> None:
    job, approval = cancelled_queue_job(workspace)
    assert cancelled_transition.queue_clearance(job, approval, failed(**changes)) is None


def test_plate_clear_must_follow_the_cancel(workspace: tuple[Path, Path]) -> None:
    job, approval = cancelled_queue_job(workspace)
    approval["plate_clear_confirmed_at"] = ended_before(10)
    assert cancelled_transition.queue_clearance(job, approval, failed()) is None
    _, jd = workspace
    core.write_json(jd / "approval.json", approval)
    with pytest.raises(core.WorkflowError, match="must report IDLE"):
        bambuddy.submit("P001", "Jtest", False, client_factory=lambda **kwargs: StoppedPrinter())
    for bad in [{**approval, "plate_clear": False}, {**approval, "job_id": OLD}, {**approval, "revoked": True}, None]:
        assert cancelled_transition.queue_clearance(job, bad, failed()) is None


def test_failed_without_queue_proof_keeps_existing_errors(workspace: tuple[Path, Path]) -> None:
    job, approval = cancelled_queue_job(workspace)
    mapping = job["mapping"]
    with pytest.raises(core.WorkflowError, match="must report IDLE"):
        bambuddy.validate_ready(failed(), mapping, finish_plate_cleared=True)
    proof = cancelled_transition.queue_clearance(job, approval, failed())
    with pytest.raises(core.WorkflowError, match="must report IDLE"):
        bambuddy.validate_ready(
            failed(current_print="J20261115-174534-ffffff"), mapping, finish_plate_cleared=True, cancelled_queue=proof
        )
    with pytest.raises(core.WorkflowError, match="verified cancellation evidence"):
        bambuddy.validate_ready(failed(), mapping, cleared_finished=True, cancelled_queue=proof)


def test_idle_and_finish_behaviour_unchanged(workspace: tuple[Path, Path]) -> None:
    job, _ = cancelled_queue_job(workspace)
    mapping = job["mapping"]
    bambuddy.validate_ready(ready(), mapping)
    bambuddy.validate_ready({**ready(), "state": "FINISH"}, mapping, finish_plate_cleared=True)
    with pytest.raises(core.WorkflowError, match="must report IDLE"):
        bambuddy.validate_ready({**ready(), "state": "FINISH"}, mapping)
    with pytest.raises(core.WorkflowError, match="plate-clear acknowledgment"):
        bambuddy.validate_ready(
            {**ready(), "state": "FINISH", "awaiting_plate_clear": True}, mapping, finish_plate_cleared=True
        )
