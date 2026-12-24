"""Bambuddy queue route: FINISH is ready only with a fresh plate-clear approval for the exact job."""

import datetime as dt
import uuid
from pathlib import Path
from typing import Any, cast

import pytest
from printlab import bambuddy, core, queue_sender, workbench
from test_prepared import setup  # noqa: F401 -- pytest fixture
from test_queue_sender import queue_setup, start_once  # noqa: F401 -- pytest fixture
from test_workflow import SimulatedBambuddy, ready, workspace  # noqa: F401 -- pytest fixture


class Device(SimulatedBambuddy):
    def __init__(self, **live: Any) -> None:
        super().__init__()
        self.live = live

    def get(self, path: str) -> Any:  # pyrefly: ignore[missing-override-decorator] -- typing.override needs 3.12
        result = super().get(path)
        if path.startswith("printers/"):
            result.update(self.live)
        return result


def dry_run(**live: Any) -> dict[str, Any]:
    device = Device(**live)
    result = bambuddy.submit("P001", "Jtest", client_factory=lambda **kw: device)
    assert device.writes == []
    return result


def aged(minutes: int) -> str:
    return (dt.datetime.now(dt.UTC) - dt.timedelta(minutes=minutes)).isoformat()


@pytest.mark.parametrize("state", ["IDLE", "FINISH"])
def test_idle_or_finish_with_fresh_plate_clear_is_ready(workspace: tuple[Path, Path], state: str) -> None:
    core.approve("P001", "Jtest", "确认打印；板已清空", True)
    assert dry_run(state=state)["ready"] is True


def test_finish_without_approval_is_blocked(workspace: tuple[Path, Path]) -> None:
    with pytest.raises(core.WorkflowError, match="not approved"):
        dry_run(state="FINISH")


@pytest.mark.parametrize("field", ["approved_at", "plate_clear_confirmed_at"])
def test_finish_with_expired_plate_clear_is_blocked(workspace: tuple[Path, Path], field: str) -> None:
    _, jd = workspace
    approval = core.approve("P001", "Jtest", "确认打印；板已清空", True)
    core.write_json(jd / "approval.json", {**approval, field: aged(31)})
    with pytest.raises(core.WorkflowError, match="expired"):
        dry_run(state="FINISH")


def test_finish_with_plate_clear_false_is_blocked(workspace: tuple[Path, Path]) -> None:
    _, jd = workspace
    approval = core.approve("P001", "Jtest", "确认打印；板已清空", True)
    core.write_json(jd / "approval.json", {**approval, "plate_clear": False})
    with pytest.raises(core.WorkflowError, match="approval"):
        dry_run(state="FINISH")


@pytest.mark.parametrize(
    "live",
    [
        {"state": "FINISH", "awaiting_plate_clear": True},
        {"state": "FAILED"},
        {"state": "CANCELLED"},
        {"state": "RUNNING"},
        {"state": "PAUSE"},
        {"state": "FINISH", "last_ams_update": 0},
    ],
)
def test_queue_route_other_gates_stay_strict(workspace: tuple[Path, Path], live: dict[str, Any]) -> None:
    core.approve("P001", "Jtest", "确认打印；板已清空", True)
    with pytest.raises(core.WorkflowError):
        dry_run(**live)


def test_validate_ready_default_still_rejects_finish(workspace: tuple[Path, Path]) -> None:
    _, jd = workspace
    with pytest.raises(core.WorkflowError, match="IDLE"):
        bambuddy.validate_ready(
            {**ready(), "state": "FINISH"}, cast("dict[str, Any]", core.read_json(jd / "job.json"))["mapping"]
        )


def test_workbench_queue_starts_from_finish_after_plate_clear(queue_setup: tuple[Any, Any, Path]) -> None:
    client, base, directory = queue_setup
    base.live["state"] = "FINISH"
    operation = start_once()
    assert operation["state"] == "observed", operation
    assert client.posts == ["library/files", "queue/", "queue/9/start"]
    assert cast("dict[str, Any]", core.read_json(directory / "approval.json"))["plate_clear"] is True


@pytest.mark.parametrize("state", ["RUNNING", "PAUSE", "FAILED", "PREPARE"])
def test_queue_capability_blocks_busy_states_with_existing_text(queue_setup: tuple[Any, Any, Path], state: str) -> None:
    client, base, _ = queue_setup
    base.live["state"] = state
    report = workbench.check("P001", "Jone")
    assert not report["ready"]
    assert "队列通道需要设备就绪为 IDLE" in cast("str", queue_sender.capability(report)["message"])
    assert client.posts == []


def test_workbench_finish_awaiting_bambuddy_plate_clear_never_uploads(queue_setup: tuple[Any, Any, Path]) -> None:
    client, base, directory = queue_setup
    base.live.update(state="FINISH", awaiting_plate_clear=True)
    report = workbench.check("P001", "Jone", owner="owner")
    if report["ready"]:
        operation = workbench.start(
            "P001",
            "Jone",
            owner="owner",
            check_token=report["check_token"],
            plate_clear=True,
            request_id=str(uuid.uuid4()),
            launch=workbench._run,
        )
        assert workbench.operation(operation["id"], "owner")["state"] == "blocked"
    assert client.posts == []
    assert not (directory / "dispatch.json").exists()
