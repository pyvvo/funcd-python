"""context.workflow (funcd ADR-0381, ADR-0382): ``start`` sends ``POST /workflow/runs`` with an alias or the
run's own steps, ``check`` sends them to ``/workflow/check``, ``get``, ``cancel`` and ``items`` use the run's
path, and funcd's refusal raises a WorkflowError."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING, Any

import pytest

from funcd_shim.workflow import WorkflowClient, WorkflowError

if TYPE_CHECKING:
    from collections.abc import Callable

    from fakeapi import DependencyAPI

STEPS = [{"name": "a", "function": {"ref": "run-step"}, "params": {"process": "list"}}]


@pytest.fixture
def api(dependency_api: DependencyAPI, monkeypatch: pytest.MonkeyPatch) -> DependencyAPI:
    monkeypatch.setenv("FUNCD_INVOKE_SOCKET", dependency_api.path)
    return dependency_api


def test_start_sends_an_alias_or_the_steps(api: DependencyAPI) -> None:
    api.routes["/workflow/runs"] = (201, b'{"run": "scan-1"}')
    workflow = WorkflowClient("api")
    assert workflow.start("nightly", {"day": "mon"}, "scan-1") == "scan-1"
    own = {"steps": STEPS, "timeout": "2h", "onFailure": "a"}
    assert workflow.start(own, {"video": "a.mp4"}) == "scan-1"
    assert workflow.start("nightly") == "scan-1"
    assert api.calls == ["POST /workflow/runs api"] * 3
    assert [json.loads(b) for b in api.bodies] == [
        {"alias": "nightly", "input": {"day": "mon"}, "name": "scan-1"},
        {**own, "input": {"video": "a.mp4"}},
        {"alias": "nightly"},
    ]


def test_check_sends_the_steps_and_answers_nothing(api: DependencyAPI) -> None:
    api.routes["/workflow/check"] = (204, b"")
    WorkflowClient().check({"steps": STEPS}, {"video": "a.mp4"})
    assert json.loads(api.bodies[0]) == {"steps": STEPS, "input": {"video": "a.mp4"}}


def test_get_and_items_read_in_snake_case_and_cancel_answers_nothing(api: DependencyAPI) -> None:
    step = {
        "name": "models",
        "phase": "Running",
        "startedAt": "2027-01-02T09:00:00Z",
        "items": {"done": 1, "failed": 0, "total": 3},
    }
    api.routes["/workflow/runs/scan-1"] = (
        200,
        json.dumps({"name": "scan-1", "phase": "Running", "steps": [step]}).encode(),
    )
    api.routes["/workflow/runs/scan-1/cancel"] = (204, b"")
    page = {
        "items": [
            {"index": 4, "item": "chair-07", "phase": "Failed", "attempts": 3, "error": "returned 503"}
        ],
        "next": 5,
    }
    api.routes["/workflow/runs/scan-1/items?step=models&phase=Failed&from=4&limit=1"] = (
        200,
        json.dumps(page).encode(),
    )
    api.routes["/workflow/runs/scan-1/items?step=models"] = (200, b'{"items": [], "next": null}')
    workflow = WorkflowClient()
    assert workflow.get("scan-1") == {
        "name": "scan-1",
        "phase": "Running",
        "reason": "",
        "message": "",
        "steps": [
            {
                "name": "models",
                "phase": "Running",
                "attempts": 0,
                "started_at": "2027-01-02T09:00:00Z",
                "ended_at": None,
                "error": "",
                "items": {"done": 1, "failed": 0, "total": 3},
            }
        ],
    }
    workflow.cancel("scan-1")
    assert workflow.items("scan-1", "models", phase="Failed", start=4, limit=1) == {
        "items": [
            {
                "index": 4,
                "item": "chair-07",
                "phase": "Failed",
                "attempts": 3,
                "started_at": None,
                "ended_at": None,
                "error": "returned 503",
            }
        ],
        "next": 5,
    }
    assert workflow.items("scan-1", "models") == {"items": [], "next": None}


@pytest.mark.parametrize(
    ("path", "call"),
    [
        ("/workflow/runs", lambda w: w.start({"steps": STEPS})),
        ("/workflow/check", lambda w: w.check({"steps": STEPS})),
        ("/workflow/runs/x", lambda w: w.get("x")),
        ("/workflow/runs/x/cancel", lambda w: w.cancel("x")),
        ("/workflow/runs/x/items?step=a", lambda w: w.items("x", "a")),
    ],
)
def test_a_refusal_says_what_is_wrong(
    api: DependencyAPI, path: str, call: Callable[[WorkflowClient], Any]
) -> None:
    detail = 'workflow.check: WhenTypeError: step "b" when: unknown field "missing"'
    api.routes[path] = (
        422,
        json.dumps({"title": "Unprocessable Entity", "status": 422, "detail": detail}).encode(),
    )
    with pytest.raises(
        WorkflowError, match=r"^context\.workflow\.\w+\(.*\) failed: 422 workflow\.check: WhenTypeError"
    ) as err:
        call(WorkflowClient())
    assert err.value.status == 422
    assert err.value.problem["detail"] == detail
