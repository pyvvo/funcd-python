"""``context.secret``: the keys and values of a function's bound Secrets, read from funcd over the worker-node
local API on every call (funcd ADR-0249), checked by funcd, with no cache. No secret sits in the worker's
environment. A call that names no Secret reads the config Secrets; one that names a Secret reads that one,
config or Store, and only a Store takes a write (funcd ADR-0379)."""

from __future__ import annotations

import json
from typing import Final, cast, overload
from urllib.parse import quote

from .invoke import MEMBER_HEADER, local_api

# The default of an argument that names no Secret or no key. None is no such default: a key that a handler
# leaves None by mistake must fail, not read another one.
_UNNAMED: Final = cast("str", object())


def _text(verb: str, what: str, value: object) -> str:
    if not isinstance(value, str):
        raise TypeError(f"context.secret.{verb}: {what} must be a str, got {type(value).__name__}")
    return value


def _key_path(verb: str, binding: str, key: str) -> str:
    """The path of one key of one Secret; a key is one path segment, "/" included."""
    named = quote(_text(verb, "the binding", binding), safe="")
    return f"/secret/{named}/{quote(_text(verb, 'the key', key), safe='')}"


class SecretClient:
    """A function's bound Secrets, read at each call. A config Secret holds what a person wrote; a Secret of
    type Store holds the keys that functions write. A key that does not exist reads as ``None``, and every
    other failure raises."""

    def __init__(self, member: str | None = None) -> None:
        # In a pool, every request names the calling member; funcd checks it against the pool.
        self._headers = {MEMBER_HEADER: member} if member else {}

    def _request(self, method: str, path: str, body: bytes | None = None) -> tuple[int, bytes]:
        """One request on the local API socket: its status and body."""
        conn = local_api()
        if conn is None:
            raise RuntimeError(
                "context.secret: worker-node local API socket unavailable (FUNCD_INVOKE_SOCKET unset)"
            )
        headers = dict(self._headers)
        if body is not None:
            headers["Content-Type"] = "application/json"
        try:
            conn.request(method, path, body=body, headers=headers)
            resp = conn.getresponse()
            data = resp.read()
        finally:
            conn.close()
        return resp.status, data

    def _get(self, verb: str, path: str, *, missing_ok: bool) -> bytes | None:
        """GET path; a 404 is None when missing_ok, and any other non-200 raises, as the KV client does."""
        status, data = self._request("GET", path)
        if status == 404 and missing_ok:
            return None
        if status != 200:
            raise RuntimeError(f"context.secret.{verb} failed: {status} {data.decode('utf-8', 'replace')}")
        return data

    def _write(self, verb: str, method: str, binding: str, key: str, body: bytes | None = None) -> None:
        """A write of one key of the Store binding; any status but 2xx raises, as the KV client does."""
        status, data = self._request(method, _key_path(verb, binding, key), body)
        if not 200 <= status < 300:
            raise RuntimeError(f"context.secret.{verb} failed: {status} {data.decode('utf-8', 'replace')}")

    @overload
    def get(self, key: str) -> str | None: ...
    @overload
    def get(self, binding: str, key: str, /) -> str | None: ...
    def get(self, key: str, named_key: str = _UNNAMED) -> str | None:
        """With one argument, the key's value among the bound config Secrets, or ``None`` when none of them
        holds it or the key starts with ``FUNCD_``; when two Secrets hold the key, the later one in
        ``spec.bindings.secret`` wins. With two, the value of ``key`` in the bound Secret ``binding``, or
        ``None`` when that Secret holds no such key: a key of a Store is read only so. Fails with the
        HTTP status 403 when a Secret it reads does not exist or is not bound, or when a Policy forbids the
        function to read it, and 503 when a Store is not Ready, with its reason."""
        if named_key is _UNNAMED:
            path = f"/secret/{quote(_text('get', 'the key', key), safe='')}"
        else:
            path = _key_path("get", key, named_key)
        data = self._get("get", path, missing_ok=True)
        return None if data is None else cast("str", json.loads(data)["value"])

    @overload
    def list(self) -> list[str]: ...
    @overload
    def list(self, binding: str, prefix: str = "") -> list[str]: ...
    def list(self, binding: str = _UNNAMED, prefix: str = "") -> list[str]:
        """With no argument, the keys that the bound config Secrets hold, sorted, except a key that starts
        with ``FUNCD_``. With one or two, the keys of the bound Secret ``binding`` that start with ``prefix``,
        sorted. Fails as ``get`` does."""
        path = "/secret"
        if binding is not _UNNAMED:
            named = quote(_text("list", "the binding", binding), safe="")
            path = f"/secret?binding={named}&prefix={quote(_text('list', 'the prefix', prefix), safe='')}"
        data = cast("bytes", self._get("list", path, missing_ok=False))
        return cast("list[str]", json.loads(data)["keys"])

    def put(self, binding: str, key: str, value: str) -> None:
        """Writes key in the Store ``binding``, which the function binds and may write: its owner, or a
        principal a writer role names. Every function that binds the Store reads the value at its next
        read. Fails with the HTTP status 403 when the function does not bind the Secret or may not write it,
        when the Secret does not exist, or when it is a config Secret, which only a person changes; 400 when
        the value is not text; 413 when the key or the value passes the Store's limits, 507 when the Store
        passes its quota, and 503 when the Store is not Ready."""
        body = json.dumps({"value": _text("put", "the value", value)}).encode()
        self._write("put", "PUT", binding, key, body)

    def delete(self, binding: str, key: str) -> None:
        """Removes key from the Store ``binding``, which the function binds and may write, as for ``put``; a
        key that the Store does not hold is no error. Fails with the HTTP statuses 403 and 503
        as ``put`` does."""
        self._write("delete", "DELETE", binding, key)
