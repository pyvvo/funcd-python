"""The funcd Python function programming model (typed authoring contract).

A function module exports ``handle(context, event)``; the runtime shim invokes it once per
CloudEvent. Authors ``from funcd_shim import Handler, CloudEvent, FunctionContext`` for a typed
handler signature checked by ``mypy --strict`` — the same contract the shim enforces at runtime
(ADR-0049), mirroring ``@funcd/shim-nodejs``'s ``types.ts``.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, Literal, NotRequired, Protocol, TypedDict, runtime_checkable

if TYPE_CHECKING:
    from .addon import AddonClient
    from .blob import BlobClient
    from .config import ConfigClient
    from .job import JobClient
    from .kv import KVClient
    from .lake import LakeClient
    from .secret import SecretClient
    from .sql import SQLClient
    from .workflow import WorkflowClient

#: Json — the explicit "arbitrary JSON value" contract type (ADR-0058). Declare ``FuncInput``/
#: ``FuncOutput = Json``, or a field ``payload: Json``, when the shape is genuinely unknown; the
#: generated contract is the empty schema ``{}`` (accepts any JSON). Python has no ``unknown``, so
#: this aliases ``Any`` — but the named ``Json`` documents the intent (arbitrary JSON).
type Json = Any


class CloudEvent[T](TypedDict, total=False):
    """A CloudEvent — the normalized trigger envelope (ADR-0023). Generic in the payload type, so
    an author writes ``event: CloudEvent[FuncInput]`` and ``event["data"]`` is typed as ``FuncInput``
    (a TypedDict) — type-checked AND runtime-honest (the runtime value is a plain dict). All fields
    optional at the type level so a handler can read what it needs."""

    id: str
    source: str
    type: str
    specversion: str
    time: str
    datacontenttype: str
    subject: str
    data: T


class Principal(TypedDict):
    """Who signed in to a call, as ``FunctionContext.principal`` holds it."""

    provider: str
    id: str
    name: NotRequired[str]
    claims: dict[str, Any]


@runtime_checkable
class FunctionContext(Protocol):
    """The per-invocation context the shim passes to the handler."""

    def log(self, *args: object) -> None:
        """Prints the arguments, separated by spaces, as one line on standard output, which funcd keeps as a
        log line at level INFO."""
        ...

    def invoke(self, alias: str, payload: Any) -> Any:
        """Calls the function that the link named ``alias`` targets, and returns its result parsed from
        JSON, or ``None`` when it returns nothing. The target's ``event["data"]`` is ``payload``, except that
        a dict with a top-level ``"data"`` or ``"specversion"`` key is taken as the whole CloudEvent, so
        ``event["data"]`` is only its ``"data"`` value: send such a dict inside an envelope, as
        ``{"specversion": "1.0", "data": payload}``. The link's timeout, 30 seconds by default, bounds the
        call. Fails with the HTTP status 403 when the function declares no link named ``alias``, 409 when the
        target serves HTTP, 422 when ``payload`` does not match the target's contract, and the target's
        status when its handler fails, such as 500."""
        ...

    @property
    def kv(self) -> KVClient:
        """The key-value tables that the function binds, by alias: read, write and list their keys."""
        ...

    @property
    def blob(self) -> BlobClient:
        """The Bucket prefixes that the function binds, by alias: read, write, delete and list their
        objects, whose keys are relative to the binding's prefix."""
        ...

    @property
    def sql(self) -> SQLClient:
        """The SQL databases that the function binds, by alias: ``query`` reads rows, ``query_values`` keeps
        every column of a join, and ``execute`` writes in one transaction. A call fails with the HTTP status
        503 while the database's engine is not Ready, or when a statement runs past funcd's SQL call timeout,
        30 seconds by default."""
        ...

    @property
    def config(self) -> ConfigClient:
        """The keys of the ConfigMaps that the function binds, with the values that the worker got when it
        started. A key that starts with ``FUNCD_`` is left out, since funcd reserves that prefix. A key that a
        bound Secret also holds is left out too, and ``ctx.secret`` reads the Secret's value. While funcd's S3
        gateway runs, a function that binds a Bucket reads the ``AWS_ACCESS_KEY_ID`` and
        ``AWS_SECRET_ACCESS_KEY`` that funcd issues it, in place of a ConfigMap's."""
        ...

    @property
    def secret(self) -> SecretClient:
        """The Secrets that the function binds. ``get`` and ``list`` read their keys and values at each call,
        with no cache, so a changed Secret shows at the next read; a key that starts with ``FUNCD_`` is never
        read: ``get`` returns ``None`` for it, and ``list`` leaves it out. ``put`` and ``delete`` change one
        key of a bound Secret that the function may write, as the Secret's owner or through a writer role such
        as Secret Data Writer."""
        ...

    @property
    def lake(self) -> LakeClient:
        """The Lakes that the function binds, by alias: the address of each Lake's gateway, and the token
        that the gateway accepts from the function."""
        ...

    @property
    def addon(self) -> AddonClient:
        """The add-on objects that the function binds, by alias: ``fetch`` sends an HTTP request to an
        object's engine through funcd, which checks the binding and the path as the object's edge entry does,
        and returns the engine's answer whatever its status."""
        ...

    @property
    def job(self) -> JobClient:
        """The Jobs that the function binds, by alias: ``start`` starts a run of one with an input, ``get``
        reads a run back, and ``cancel`` cancels it."""
        ...

    @property
    def workflow(self) -> WorkflowClient:
        """Runs of a Workflow: ``start`` starts one that carries its own steps, which call only the Functions
        that the function links to, or one of a Workflow that the function binds; ``get`` reads it back,
        ``items`` pages through a step's items, and ``cancel`` cancels it."""
        ...

    def remaining_ms(self) -> int | None:
        """The whole milliseconds left before the call's deadline, 0 once it has passed, or ``None`` when
        the call has none."""
        ...

    @property
    def principal(self) -> Principal | None:
        """Who signed in to the call, when funcd's edge signed a user in with an OpenID Connect provider:
        ``"provider"`` is the name of the OIDCProvider, ``"id"`` the user's subject (the ``sub`` claim),
        ``"name"`` the first of the claims ``name``, ``preferred_username`` and ``email`` that is not empty,
        and ``"claims"`` the payload of the token that signed the user in, the ID token of a browser session
        or the Bearer token of an API call. ``None`` when nobody signed in."""
        ...


class RunInfo(TypedDict):
    """A Job run's facts (funcd ADR-0347): the run, its Job and the revision it pinned, the call's phase and
    who started the run."""

    name: str
    job: str
    revision: str
    phase: Literal["run", "preview"]
    """``"run"``, or ``"preview"`` in a run's preview call (funcd ADR-0348)."""
    started_by: str


class Approval(TypedDict):
    """An approval of a run's preview (funcd ADR-0348): who approved it, the digest the approval names, and
    the document of that preview."""

    approved_by: str
    digest: str
    preview: Json


class JobRunState(TypedDict):
    """A run of a Job, as ``context.job.get`` reads it (funcd ADR-0349)."""

    name: str
    phase: str
    """``Pending``, ``Previewing``, ``AwaitingApproval``, ``Running``, ``Succeeded``, ``Failed``,
    ``Cancelled`` or ``Rejected``."""
    reason: str
    """Why the run is in its phase, empty while it runs."""
    started_at: str | None
    """When the run started running, an RFC 3339 time; ``None`` before."""
    ended_at: str | None
    """When the run ended, an RFC 3339 time; ``None`` before."""
    result: Json
    """The handler's answer once the run Succeeded, else ``None``."""


class WorkflowItemCounts(TypedDict):
    """How many items of a ``forEach`` step succeeded and failed, out of how many (funcd ADR-0382)."""

    done: int
    failed: int
    total: int


class WorkflowStepState(TypedDict):
    """A step of a run, as ``context.workflow.get`` reads it (funcd ADR-0381)."""

    name: str
    phase: str
    """``Pending``, ``Running``, ``Succeeded``, ``Failed``, ``Skipped`` or ``Cancelled``."""
    attempts: int
    """The calls made to the step's Function; 0 for a builtin and for a step with ``forEach``."""
    started_at: str | None
    """When the step started, an RFC 3339 time; ``None`` before."""
    ended_at: str | None
    """When the step ended, an RFC 3339 time; ``None`` before."""
    error: str
    """Why the step failed or was cancelled, empty otherwise."""
    items: WorkflowItemCounts | None
    """The counts of a step with ``forEach``, a few seconds old at most while it runs; ``None`` for any other
    step."""


class WorkflowRunState(TypedDict):
    """A run of a Workflow, or of its own steps, as ``context.workflow.get`` reads it (funcd ADR-0381)."""

    name: str
    phase: str
    """``Pending``, ``Running``, ``Paused``, ``Succeeded``, ``Failed`` or ``Cancelled``."""
    reason: str
    """Why the run waits or failed, such as ``StepFailed``; empty otherwise."""
    message: str
    """The reason in full, empty when there is none."""
    steps: list[WorkflowStepState]


class WorkflowItem(TypedDict):
    """An item that a ``forEach`` step called, as ``context.workflow.items`` reads it (funcd ADR-0382)."""

    index: int
    """The item's place in the list, from 0."""
    item: Json
    phase: str
    """``Running``, ``Succeeded``, ``Failed`` or ``Cancelled``."""
    attempts: int
    started_at: str | None
    ended_at: str | None
    error: str


class WorkflowItemPage(TypedDict):
    """A page of a ``forEach`` step's items, by index (funcd ADR-0382)."""

    items: list[WorkflowItem]
    next: int | None
    """The ``start`` of the next page, ``None`` on the last one."""


@runtime_checkable
class JobContext(FunctionContext, Protocol):
    """The context a Job's handler and its preview get (funcd ADR-0347, ADR-0348): the FunctionContext plus
    its run and, in the run's call, the approval it runs under."""

    @property
    def run(self) -> RunInfo:
        """The run this call belongs to."""
        ...

    @property
    def approval(self) -> Approval | None:
        """The person's approval of the preview that this run runs: who approved it, the preview's digest and
        its document. ``None`` in the preview call, and for a run of a Job with ``approval.bypass``."""
        ...


class Preview(Protocol):
    """A Job module's optional ``preview`` export (funcd ADR-0348): called in a run's preview call, before a
    person approves the run, it returns what the run would change, as JSON. A module with none previews its
    run's input."""

    def __call__(self, context: JobContext, event: CloudEvent[Any]) -> Json: ...


class DeadlineExceeded(BaseException):
    """Raised in a handler's thread after its deadline (ADR-0226). Catch it only to clean up."""

    def __init__(self, *args: object) -> None:
        # PyThreadState_SetAsyncExc raises the class without arguments, and a raise answers with its message.
        super().__init__(*(args or ("deadline exceeded",)))


class Handler(Protocol):
    """A function handler: receives the context + CloudEvent, returns a response (or ``None``).

    A returned ``dict``/``list`` becomes the HTTP 200 JSON body; ``None`` → 204; a raised
    exception → 500.
    """

    def __call__(self, context: FunctionContext, event: CloudEvent[Any]) -> Any: ...
