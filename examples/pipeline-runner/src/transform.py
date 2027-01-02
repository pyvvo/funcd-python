"""pytransform: the Function that each step of a run of pypipelines calls. The step's params give the
operation, and the step before it, or the run input, gives the text."""

from collections.abc import Callable
from typing import TypedDict

from funcd_shim import CloudEvent, FunctionContext


class TransformInput(TypedDict):
    text: str
    operation: str


class TransformOutput(TypedDict):
    text: str


OPERATIONS: dict[str, Callable[[str], str]] = {
    "upper": str.upper,
    "reverse": lambda text: text[::-1],
    "trim": str.strip,
}


def handle(context: FunctionContext, event: CloudEvent[TransformInput]) -> TransformOutput:
    data = event["data"]
    return {"text": OPERATIONS[data["operation"]](data["text"])}
