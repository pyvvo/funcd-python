"""pypipelines: a Function that turns the operations of its event, which a user chose, into the steps of a
run, and starts it (funcd ADR-0381).

No Workflow is declared: the run carries its steps, which call only the Function that pypipelines links to.
The run is named after the event's id, so a start sent again returns the run that the first start made.
``PipelineInput`` and ``PipelineOutput`` are its input and output, which ``pypipelines.contract.yaml``
states as the artifact's contract.
"""

from typing import TypedDict

from funcd_shim import CloudEvent, FunctionContext


# region types
class PipelineInput(TypedDict):
    """The id names the run, the first step gets the text, and the operations are upper, reverse or trim."""

    id: str
    text: str
    operations: list[str]


class PipelineOutput(TypedDict):
    """The name of the run, and its phase when the function read it back."""

    run: str
    phase: str


# endregion types


# region handler
def handle(context: FunctionContext, event: CloudEvent[PipelineInput]) -> PipelineOutput:
    data = event["data"]
    steps = [
        {
            "name": f"{i}-{operation}",
            "function": {"ref": "pytransform"},
            "params": {"operation": operation},
        }
        for i, operation in enumerate(data["operations"], start=1)
    ]
    run = context.workflow.start({"steps": steps}, {"text": data["text"]}, f"pytext-{data['id']}")
    return {"run": run, "phase": context.workflow.get(run)["phase"]}


# endregion handler
