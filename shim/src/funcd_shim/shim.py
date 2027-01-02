"""The funcd Python runtime shim (stdlib ``http.server``).

Loads the function artifact, resolves ``handle(context, event)`` (the materialization shape-gate),
and serves the runtime-shim HTTP contract — byte-for-byte identical to the Node shim (ADR-0030 §1,
ADR-0037), so the platform stays language-blind:

    POST /                 CloudEvent -> handler -> response
                           (dict/list->200 JSON, None->204, raise->500 {error}, bad JSON->400)
    GET  /health/readiness once the handler resolved, funcd's dependency check (funcd ADR-0215):
                           200 when it passes, else 503 {kind, binding, reason, message}
    GET  /health/liveness  200 while up, 503 ``stuck call`` while a call still runs 11 s after its
                           deadline (funcd ADR-0226); never calls funcd

funcd checks each call's input and result against the Function's contract (funcd ADR-0303), so the
shim checks neither.

Env: ``FUNCD_ARTIFACT`` (local .py path, required), ``FUNCD_HANDLER`` (export, default ``handle``);
``FUNCD_PORT`` (container: bind ``0.0.0.0:PORT``) else ``FUNCD_PORTFILE`` (process: bind
``127.0.0.1:0`` and write the chosen port). Exit 2 = missing artifact; exit 3 = shape-gate failure.

The shim needs only the standard library; pydantic runs only at build.
"""

from __future__ import annotations

import http.client
import io
import os
import re
import signal
import sys
import threading
import time
from collections.abc import Mapping, Sequence
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import TYPE_CHECKING, Any

from . import invcontext, jsonwire, runtime
from .addon import AddonClient
from .blob import BlobClient
from .config import ConfigClient
from .deadline import deadline_from, stuck
from .funclog import install_log_capture, open_channel
from .invoke import MEMBER_HEADER, local_api
from .invoke import invoke as _invoke
from .job import JobClient, read_approval
from .kv import KVClient
from .lake import LakeClient
from .principal import principal_from
from .secret import SecretClient
from .sql import SQLClient
from .tracespan import InvocationSpan, parse_links
from .types import CloudEvent, FunctionContext, Handler, RunInfo
from .workflow import WorkflowClient

if TYPE_CHECKING:
    from .funclog import _Channel
    from .types import Approval, Preview, Principal


class _Context:
    """The FunctionContext passed to every handler invocation (ADR-0010 logging)."""

    def __init__(self, channel: _Channel | None = None) -> None:
        self._channel = channel  # ADR-0165: where context.invoke writes its CLIENT span

    def log(self, *args: object) -> None:
        print(*args, flush=True)

    def invoke(self, alias: str, payload: Any) -> Any:
        return _invoke(alias, payload, channel=self._channel)

    @property
    def kv(self) -> KVClient:
        return KVClient()

    @property
    def blob(self) -> BlobClient:
        return BlobClient()

    @property
    def sql(self) -> SQLClient:
        return SQLClient()

    @property
    def config(self) -> ConfigClient:
        return ConfigClient()

    @property
    def secret(self) -> SecretClient:
        return SecretClient()

    @property
    def lake(self) -> LakeClient:
        return LakeClient()

    @property
    def addon(self) -> AddonClient:
        return AddonClient(channel=self._channel)

    @property
    def job(self) -> JobClient:
        return JobClient()

    @property
    def workflow(self) -> WorkflowClient:
        return WorkflowClient()

    def remaining_ms(self) -> int | None:
        return invcontext.remaining_ms()

    @property
    def principal(self) -> Principal | None:
        return invcontext.principal()


DEPENDENCY_CHECK_BUDGET = 0.05
"""funcd's DependencyCheckBudget (ADR-0215): the one bound on a dependency check, half funcd's probeTimeout,
so a ``Timeout`` report reaches funcd's probe."""


_TOKEN = rb"[!#$%&'*+.^_`|~0-9A-Za-z-]+"
_QUOTED = rb'"(?:[\t \x21\x23-\x5b\x5d-\x7e\x80-\xff]|\\[\t \x21-\x7e\x80-\xff])*"'
_CHUNK_LINE = re.compile(rb"([0-9A-Fa-f]+)(?:;%b(?:=(?:%b|%b))?)*\r\n" % (_TOKEN, _TOKEN, _QUOTED))
"""A chunk's size and extensions, with no whitespace, which Node's HTTP parser refuses (RFC 9112 §7.1.1)."""
_TRAILER_LINE = re.compile(rb"(%b):[\t \x21-\x7e\x80-\xff]*\r\n" % _TOKEN)
_TRAILER_REFUSED = (b"content-length", b"transfer-encoding")
_MAX_CHUNK_LINE = 16384
"""The longest chunk or trailer line, CRLF included: Node's parser refuses longer extensions and headers."""
_CHUNK_READ = 65536


def socket_report(reason: str, message: str) -> dict[str, str]:
    return {"kind": "socket", "binding": "", "reason": reason, "message": message}


def _ask_dependencies(member: str | None, timeout: float) -> bytes | None:
    conn = local_api(timeout)
    if conn is None:
        return None
    try:
        conn.request("GET", "/health/dependencies", headers={MEMBER_HEADER: member} if member else {})
        resp = conn.getresponse()
        body = resp.read()
    except TimeoutError:
        return jsonwire.encode(socket_report("Timeout", f"funcd did not answer within {timeout:g}s"))
    except (OSError, http.client.HTTPException) as err:
        return jsonwire.encode(socket_report("Unreachable", f"{type(err).__name__}: {err}"))
    finally:
        conn.close()
    if resp.status in (200, 404):
        return None
    if resp.status == 503:
        try:
            report = jsonwire.decode(body)
        except ValueError:
            report = None
        if isinstance(report, dict):
            return body
        return jsonwire.encode(
            socket_report("Unreachable", "GET /health/dependencies answered 503 without a report")
        )
    return jsonwire.encode(socket_report("Unreachable", f"GET /health/dependencies answered {resp.status}"))


def check_dependencies(
    members: Sequence[str | None], budget: float = DEPENDENCY_CHECK_BUDGET
) -> dict[str | None, bytes]:
    """Ask funcd's ``GET /health/dependencies`` over the local API for each of *members* at once,
    under one overall *budget* (funcd ADR-0215 Decision 4); None is the solo shim, a name a pool member.

    Returns the JSON report readiness answers with 503 for each member whose check fails. 200 passes, and so
    do 404 and no socket: a funcd without the endpoint. A 503 report is relayed as funcd wrote it; any other
    answer, a socket error or no answer within *budget* is kind ``socket``."""
    if local_api() is None:
        return {}
    deadline = time.monotonic() + budget
    answers: dict[str | None, bytes | None] = {}

    def ask(member: str | None) -> None:
        answers[member] = _ask_dependencies(member, budget)

    threads = [threading.Thread(target=ask, args=(member,), daemon=True) for member in members]
    for thread in threads:
        thread.start()
    reports: dict[str | None, bytes] = {}
    for member, thread in zip(members, threads, strict=True):
        thread.join(max(0.0, deadline - time.monotonic()))
        if thread.is_alive():
            reports[member] = jsonwire.encode(
                socket_report("Timeout", f"funcd did not answer within {budget:g}s")
            )
        elif (report := answers[member]) is not None:
            reports[member] = report
    return reports


def _read_chunked(rfile: io.BufferedIOBase) -> bytes | None:
    """Read a chunked body through its trailer section, discarding extensions and trailers, or return None
    when a line is not what Node's HTTP parser takes (RFC 9112 §7.1). Read piece by piece, a body allocates
    what has arrived, whatever size it declared."""
    body = bytearray()
    while True:
        chunk = _CHUNK_LINE.fullmatch(rfile.readline(_MAX_CHUNK_LINE))
        if chunk is None or (size := int(chunk[1], 16)) >= 1 << 64:
            return None
        if size == 0:
            break
        while size:
            piece = rfile.read(min(size, _CHUNK_READ))
            if not piece:
                return None
            body += piece
            size -= len(piece)
        if rfile.read(2) != b"\r\n":
            return None
    while (line := rfile.readline(_MAX_CHUNK_LINE)) != b"\r\n":
        trailer = _TRAILER_LINE.fullmatch(line)
        if trailer is None or trailer[1].lower() in _TRAILER_REFUSED:
            return None
    return bytes(body)


def read_body(request: BaseHTTPRequestHandler) -> bytes | None:
    """Read the request body its Content-Length or its chunked coding frames (none: empty), so the next
    request on the connection starts where this one ends. Other framing answers 400, closes and returns None:
    a Content-Length that is not one 1*DIGIT value and a broken chunked body leave it unrecoverable (RFC 9112
    §6.3), as Node's HTTP parser says too; a coding other than chunked is one the shim cannot read, and both
    framings at once say two things."""
    if not request.headers:  # http.server's stand-in for a request with no version: it has no body
        return b""
    codings = [value for value in request.headers.get_all("transfer-encoding") or [] if value.strip(" \t")]
    lengths = request.headers.get_all("content-length")
    if codings:
        body = None
        if not lengths and len(codings) == 1 and codings[0].strip(" \t").lower() == "chunked":
            body = _read_chunked(request.rfile)
        if body is None:
            request.send_error(400, "invalid Transfer-Encoding")
        return body
    lengths = lengths or ["0"]
    length = lengths[0].strip(" \t")
    if len(lengths) > 1 or not (length.isascii() and length.isdigit()):
        request.send_error(400, "invalid Content-Length")
        return None
    return request.rfile.read(int(length))


class _RequestHeaders(http.client.HTTPMessage):
    """A request's header lines. ``email`` reads a ``multipart`` type's parameters while it parses, to find
    the parts, and it raises on some well-formed ones. A head has no parts, and the shim reads only raw
    values."""

    def get_content_type(self) -> str:
        return "text/plain"


class _JobContext(_Context):
    """A Job worker's context (funcd ADR-0347, ADR-0348): the FunctionContext plus the call's run and, in the
    run's call, the approval it runs under."""

    def __init__(self, channel: _Channel | None, run: RunInfo, approval: Approval | None) -> None:
        super().__init__(channel)
        self._run = run
        self._approval = approval

    @property
    def run(self) -> RunInfo:
        return self._run

    @property
    def approval(self) -> Approval | None:
        return self._approval


PREVIEW_EVENT = "funcd.job.preview"
"""The event type of a run's preview call (funcd ADR-0348)."""


def job_run_from(env: Mapping[str, str]) -> dict[str, str] | None:
    """A Job worker's run from its env (funcd ADR-0347), without the call's phase; ``None`` for a Function's
    worker."""
    name = env.get("FUNCD_JOB_RUN")
    if not name:
        return None
    return {
        "name": name,
        "job": env.get("FUNCD_JOB", ""),
        "revision": env.get("FUNCD_JOB_REVISION", ""),
        "started_by": env.get("FUNCD_JOB_STARTED_BY", ""),
    }


def with_phase(job: Mapping[str, str], event: CloudEvent[Any]) -> RunInfo:
    """The run of one call: the phase is ``preview`` for an event of type ``funcd.job.preview`` (funcd
    ADR-0348), else ``run``."""
    return RunInfo(
        name=job["name"],
        job=job["job"],
        revision=job["revision"],
        phase="preview" if event.get("type") == PREVIEW_EVENT else "run",
        started_by=job["started_by"],
    )


def make_request_handler(
    handler: Handler,
    channel: _Channel | None = None,
    fn_name: str = "invoke",
    preview: Preview | None = None,
) -> type[BaseHTTPRequestHandler]:
    """Build the ``BaseHTTPRequestHandler`` class that serves the contract around *handler*, and a Job
    module's *preview*.

    ADR-0101: when *channel* is set, each invocation emits an auto SERVER span on it (adopting the
    incoming ``traceparent`` or minting a root); *fn_name* names the span.
    """
    context: FunctionContext = _Context(channel)
    job = job_run_from(os.environ)

    def call(event: CloudEvent[Any]) -> Any:
        """How a call reaches the module (funcd ADR-0347, ADR-0348): a Function's call and a Job's run call
        the handler, the run with the approval funcd recorded; a Job's preview call calls the module's
        preview, or answers the run's input when the module has none."""
        if job is None:
            return runtime.call_handler(handler, context, event)
        if event.get("type") == PREVIEW_EVENT:
            if preview is None:
                return event.get("data")
            return runtime.call_handler(preview, _JobContext(channel, with_phase(job, event), None), event)
        return runtime.call_handler(
            handler, _JobContext(channel, with_phase(job, event), read_approval()), event
        )

    class ShimHandler(BaseHTTPRequestHandler):
        # HTTP/1.1 → keep-alive: reuse the TCP connection across requests instead of closing after
        # each (the HTTP/1.0 default), which otherwise forces a handshake per request and piles up
        # TIME_WAIT under load. Safe here because every response carries Content-Length. This also
        # lets the gateway/activator upstream pool (ADR-0041) actually reuse connections to the shim.
        protocol_version = "HTTP/1.1"
        # The headers and the body are two writes on a kept-alive connection: without TCP_NODELAY the body
        # waits for the client's delayed ACK of the headers, about 40 ms on Linux.
        disable_nagle_algorithm = True
        MessageClass = _RequestHeaders

        # Quieten the default stderr access log; the platform owns logging (ADR-0010).
        def log_message(self, fmt: str, *args: Any) -> None:  # noqa: A002 - stdlib signature
            return

        def _send_json(self, status: int, body: dict[str, Any]) -> None:
            self._send_encoded(status, jsonwire.encode(body))

        def _send_encoded(self, status: int, payload: bytes) -> None:
            self.send_response(status)
            self.send_header("content-type", "application/json")
            self.send_header("content-length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)

        def _send_text(self, status: int, text: str) -> None:
            payload = text.encode()
            self.send_response(status)
            self.send_header("content-type", "text/plain; charset=utf-8")
            self.send_header("content-length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)

        def _send_empty(self, status: int) -> None:
            self.send_response(status)
            self.send_header("content-length", "0")
            self.end_headers()

        def do_GET(self) -> None:  # noqa: N802 - stdlib signature
            # funcd forwards a GET with an envelope body (funcd ADR-0134, ADR-0181): drain it first, as
            # do_POST does.
            if read_body(self) is None:
                return
            if self.path == "/health/liveness":
                if stuck():
                    self._send_text(503, "stuck call")
                else:
                    self._send_text(200, "ok")
            elif self.path == "/health/readiness":
                report = check_dependencies([None]).get(None)
                if report is None:
                    self._send_text(200, "ready")
                else:
                    self._send_encoded(503, report)
            else:
                self._send_empty(404)

        def do_POST(self) -> None:  # noqa: N802 - stdlib signature
            received = time.monotonic()
            # Drain the request body FIRST, before any early return — with HTTP/1.1 keep-alive an
            # unread body would desync the next request on the connection.
            raw = read_body(self)
            if raw is None:
                return
            if self.path != "/":
                self._send_empty(404)
                return
            try:
                event: CloudEvent[Any] = jsonwire.decode(raw) if raw else CloudEvent()
            except ValueError:
                self._send_text(400, "invalid CloudEvent JSON")
                return
            if not isinstance(event, dict):
                # Valid JSON that is not an object (null, an array, a scalar) is no CloudEvent envelope:
                # reject it as the Node shim does, before `event.get` raises outside any handler.
                self._send_text(400, "request body must be a JSON object (CloudEvent envelope)")
                return
            # ADR-0101: a real invocation begins → its SERVER span (adopts traceparent or mints a root);
            # the handler runs inside the span's context so its logs correlate.
            # ADR-0105: a workflow step is dispatched with the span-id to USE + its fan-in links.
            with InvocationSpan(
                channel,
                fn_name,
                self.headers.get("traceparent"),
                self.headers.get("X-Funcd-Span-Id"),
                parse_links(self.headers.get("X-Funcd-Span-Links")),
                deadline=deadline_from(self.headers, received),
                principal=principal_from(self.headers),
            ) as span:
                try:
                    result = call(event)
                except BaseException as err:  # noqa: BLE001 - user handler errors, SystemExit too, become 500
                    span.fail(str(err))
                    self._send_json(500, {"error": str(err)})
                    return
                if result is None:
                    self._send_empty(204)
                    return
                try:
                    payload = jsonwire.encode(result)
                except Exception as err:  # noqa: BLE001 - a result with no JSON form is a handler failure
                    span.fail(str(err))
                    self._send_json(500, {"error": str(err)})
                    return
                self._send_encoded(200, payload)

    return ShimHandler


def exit_on_sigterm() -> None:
    """As PID 1, in a container, exit at once with 143 (128 + SIGTERM) on SIGTERM: the kernel drops a
    signal that PID 1 has no handler for, so funcd's stop waited out its grace and killed the worker.
    Elsewhere the default action ends the shim by the signal, as before. os._exit, so a stuck call's
    thread cannot hold up the exit."""
    if os.getpid() == 1:
        signal.signal(signal.SIGTERM, lambda signum, frame: os._exit(128 + signum))


def main(argv: list[str] | None = None) -> int:
    """Load the artifact, resolve the handler, and serve. Returns the process
    exit code (0 only if the server is interrupted cleanly)."""
    exit_on_sigterm()
    # Path B log capture (ADR-0081) + traces (ADR-0101): open the telemetry channel ONCE and share it
    # between log capture and the per-invocation span (a second connect would double-capture). Install
    # BEFORE the handler loads so the first logging.* is captured. No-op unless FUNCD_LOG_FD/SOCK is set.
    # The shim's own messages use print(... stderr), not logging, so they are never captured.
    # ADR-0168: print() reaches funcd's stdout reader line by line, not when a block buffer fills.
    if isinstance(sys.stdout, io.TextIOWrapper):
        sys.stdout.reconfigure(line_buffering=True)
    channel = open_channel()
    install_log_capture(channel)

    artifact = os.environ.get("FUNCD_ARTIFACT")
    handler_name = os.environ.get("FUNCD_HANDLER", "handle")
    fixed_port = int(os.environ["FUNCD_PORT"]) if os.environ.get("FUNCD_PORT") else 0
    port_file = os.environ.get("FUNCD_PORTFILE")

    if not artifact:
        print("funcd-shim: FUNCD_ARTIFACT is required", file=sys.stderr)
        return 2

    try:
        module = runtime.load_module(artifact)
        handler = runtime.resolve_handler(module, handler_name)
        preview = runtime.resolve_preview(module)
    except runtime.ShapeError as err:
        print(f"funcd-shim: shape error: {err}", file=sys.stderr)
        return 3  # materialization shape-gate failure (ADR-0030 §3)

    hostname = "0.0.0.0" if fixed_port > 0 else "127.0.0.1"  # noqa: S104 - container bind is intentional
    fn_name = os.environ.get("FUNCD_FUNCTION", "invoke")
    server = ThreadingHTTPServer(
        (hostname, fixed_port), make_request_handler(handler, channel, fn_name, preview)
    )
    bound_port = server.server_address[1]
    if port_file:
        with open(port_file, "w", encoding="utf-8") as fh:
            fh.write(str(bound_port))
    print(f"funcd-shim: listening on {hostname}:{bound_port}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
