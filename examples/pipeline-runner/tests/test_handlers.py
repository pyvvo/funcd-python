"""The author's unit tests, with no platform: pypipelines turns operations into steps, and pytransform
applies one."""

from typing import Any, cast

from funcd_shim import CloudEvent, FunctionContext, WorkflowRunState

import pipelines
import transform


class _Workflow:
    def __init__(self) -> None:
        self.starts: list[tuple[Any, Any, str | None]] = []

    def start(self, what: Any, input: Any = None, name: str | None = None) -> str:  # noqa: A002 - the shim's name
        self.starts.append((what, input, name))
        return name or "pypipelines-x1y2"

    def get(self, run: str) -> WorkflowRunState:
        return {"name": run, "phase": "Running", "reason": "", "message": "", "steps": []}


class _Ctx:
    def __init__(self) -> None:
        self.workflow = _Workflow()


def _event[T](data: T) -> CloudEvent[T]:
    return {"id": "1", "source": "s", "type": "t", "data": data}


def test_pypipelines_starts_a_run_with_one_step_per_operation_and_reads_it_back() -> None:
    ctx = _Ctx()
    data: pipelines.PipelineInput = {"id": "7", "text": "abc", "operations": ["upper", "reverse"]}
    assert pipelines.handle(cast(FunctionContext, ctx), _event(data)) == {
        "run": "pytext-7",
        "phase": "Running",
    }
    steps = [
        {"name": "1-upper", "function": {"ref": "pytransform"}, "params": {"operation": "upper"}},
        {"name": "2-reverse", "function": {"ref": "pytransform"}, "params": {"operation": "reverse"}},
    ]
    assert ctx.workflow.starts == [({"steps": steps}, {"text": "abc"}, "pytext-7")]


def test_pytransform_applies_one_operation() -> None:
    ctx = cast(FunctionContext, _Ctx())
    assert transform.handle(ctx, _event({"text": " ab ", "operation": "trim"})) == {"text": "ab"}
    assert transform.handle(ctx, _event({"text": "ab", "operation": "reverse"})) == {"text": "ba"}
