"""``context.workflow``: a function starts a run that carries its own steps, or a run of a Workflow that it
binds, reads it back, pages through a step's items and cancels it, over the worker-node local API (funcd
ADR-0381, ADR-0382), under ``/workflow``. The steps act with the function's own links, which funcd checks at
the start and again before each call. Stdlib-only, synchronous."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING, Any, Literal, cast
from urllib.parse import quote, urlencode

from .job import _parsed, _problem, _request

if TYPE_CHECKING:
    from collections.abc import Mapping

    from .types import WorkflowItem, WorkflowItemPage, WorkflowRunState, WorkflowStepState


class WorkflowError(RuntimeError):
    """A start, a check, a read or a cancel of a run that funcd refused: ``status`` is its HTTP status, and
    ``problem`` funcd's problem document (RFC 9457), whose ``detail`` names the step and the mistake when
    funcd refused the steps."""

    def __init__(self, call: str, status: int, problem: dict[str, Any]) -> None:
        super().__init__(f"{call} failed: {status} {problem.get('detail', '')}")
        self.status = status
        self.problem = problem


class WorkflowClient:
    """The runs that a function starts from its code."""

    def __init__(self, member: str | None = None) -> None:
        # In a pool, every request names the calling member; funcd checks it against the pool.
        self._member = member

    def _send(
        self, call: str, method: str, path: str, body: Mapping[str, Any] | None = None
    ) -> tuple[int, bytes]:
        sent = None if body is None else json.dumps(body).encode()
        status, data = _request("context.workflow", method, f"/workflow{path}", self._member, sent)
        if not 200 <= status < 300:
            raise WorkflowError(call, status, _problem(data))
        return status, data

    def start(
        self,
        what: str | Mapping[str, Any],
        input: Any = None,  # noqa: A002 - the ADR's name
        name: str | None = None,
    ) -> str:
        """Starts a run and returns its name at once, without waiting for the run. ``what`` is the alias of a
        Workflow that the function binds, or a mapping with the ``steps`` that the run carries and, if wanted,
        their ``timeout`` and ``onFailure``, in the form of a Workflow's manifest: the steps call only
        Functions that the function links to, and funcd checks them as it checks a Workflow's. ``input`` is
        the run's input, which the first step receives. Without ``name``, funcd names the run, and a start
        sent again starts a second run; with ``name``, a start sent again with the same steps and input
        returns that run, so a function that is called more than once for one event names the run from the
        event's id. Raises ``WorkflowError``: 403 when no binding has the alias, when a step calls a Function
        that the function does not link to, or when a Policy forbids it; 404 when the Workflow or a step's
        Function does not exist; 409 when another run holds the name; 413 when the input or the steps pass
        ``workflow.payloadLimit``; 422 when the steps or the input are wrong, with the step and the mistake in
        ``problem["detail"]``; and 503 when a step's Function is not ready yet."""
        call = (
            f'context.workflow.start("{what}")' if isinstance(what, str) else "context.workflow.start(steps)"
        )
        body: dict[str, Any] = {"alias": what} if isinstance(what, str) else dict(what)
        if input is not None:
            body["input"] = input
        if name is not None:
            body["name"] = name
        status, data = self._send(call, "POST", "/runs", body)
        return cast("str", _parsed(call, status, data)["run"])

    def check(self, what: Mapping[str, Any], input: Any = None) -> None:  # noqa: A002 - the ADR's name
        """Checks steps, and the input when given, as ``start`` does, and starts nothing. Raises the
        ``WorkflowError`` that ``start`` would raise."""
        body = dict(what)
        if input is not None:
            body["input"] = input
        self._send("context.workflow.check(steps)", "POST", "/check", body)

    def get(self, run: str) -> WorkflowRunState:
        """Reads ``run``: its phase, why it waits or failed, and each of its steps. The run is one that the
        function started with its own steps, or a run of a Workflow that it binds. Raises ``WorkflowError``:
        403 when a Policy forbids it, and 404 for any other run, or for one that funcd removed after
        ``workflow.retention``."""
        call = f'context.workflow.get("{run}")'
        status, data = self._send(call, "GET", f"/runs/{quote(run, safe='')}")
        got = _parsed(call, status, data)
        return {
            "name": got["name"],
            "phase": got["phase"],
            "reason": got.get("reason", ""),
            "message": got.get("message", ""),
            "steps": [_step(s) for s in got.get("steps", [])],
        }

    def cancel(self, run: str) -> None:
        """Cancels ``run``, one that ``get`` reads, without waiting for its end: nothing more starts, and the
        calls in flight are closed, though one may have done its work. A run that has ended is left as it is.
        Raises as ``get`` does."""
        self._send(f'context.workflow.cancel("{run}")', "POST", f"/runs/{quote(run, safe='')}/cancel")

    def items(
        self,
        run: str,
        step: str,
        *,
        phase: Literal["Running", "Succeeded", "Failed", "Cancelled"] | None = None,
        start: int = 0,
        limit: int | None = None,
    ) -> WorkflowItemPage:
        """Reads the items that the ``forEach`` ``step`` of ``run`` called, by index: those of one ``phase``,
        or all, from the index ``start``, and at most ``limit`` of them, 100 by default and 1000 at most.
        Raises as ``get`` does, and with 404 when the run has no such step."""
        query: dict[str, Any] = {"step": step}
        if phase is not None:
            query["phase"] = phase
        if start:
            query["from"] = start
        if limit is not None:
            query["limit"] = limit
        call = f'context.workflow.items("{run}", "{step}")'
        status, data = self._send(call, "GET", f"/runs/{quote(run, safe='')}/items?{urlencode(query)}")
        got = _parsed(call, status, data)
        return {"items": [_item(i) for i in got["items"]], "next": got.get("next")}


def _step(got: dict[str, Any]) -> WorkflowStepState:
    return {
        "name": got["name"],
        "phase": got["phase"],
        "attempts": got.get("attempts", 0),
        "started_at": got.get("startedAt"),
        "ended_at": got.get("endedAt"),
        "error": got.get("error", ""),
        "items": got.get("items"),
    }


def _item(got: dict[str, Any]) -> WorkflowItem:
    return {
        "index": got["index"],
        "item": got.get("item"),
        "phase": got["phase"],
        "attempts": got.get("attempts", 0),
        "started_at": got.get("startedAt"),
        "ended_at": got.get("endedAt"),
        "error": got.get("error", ""),
    }
