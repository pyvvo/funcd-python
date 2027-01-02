"""funcd Python runtime shim + the typed authoring contract.

Function authors import the contract types::

    from funcd_shim import Handler, CloudEvent, FunctionContext

    def handle(context: FunctionContext, event: CloudEvent) -> dict:
        ...

The shim entrypoint is ``python -m funcd_shim`` (see :mod:`funcd_shim.shim`). It serves the
runtime-shim HTTP contract; funcd checks each call against the Function's contract (funcd ADR-0303).
"""

from __future__ import annotations

from .job import JobError
from .types import (
    Approval,
    CloudEvent,
    DeadlineExceeded,
    FunctionContext,
    Handler,
    JobContext,
    JobRunState,
    Json,
    Preview,
    Principal,
    RunInfo,
    WorkflowItem,
    WorkflowItemCounts,
    WorkflowItemPage,
    WorkflowRunState,
    WorkflowStepState,
)
from .workflow import WorkflowError

__all__ = [
    "Approval",
    "CloudEvent",
    "DeadlineExceeded",
    "FunctionContext",
    "Handler",
    "JobContext",
    "JobError",
    "JobRunState",
    "Json",
    "Preview",
    "Principal",
    "RunInfo",
    "WorkflowError",
    "WorkflowItem",
    "WorkflowItemCounts",
    "WorkflowItemPage",
    "WorkflowRunState",
    "WorkflowStepState",
]
