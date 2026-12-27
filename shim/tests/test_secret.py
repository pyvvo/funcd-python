"""Scenario tests for context.secret on funcd's local API (funcd ADR-0249, ADR-0327, ADR-0379): its reads
and writes over a fake funcd that binds Secret api-keys (STRIPE_KEY sk, MODE prod) and ConfigMap app-settings
(MODE dev, so funcd lists no MODE in FUNCD_CONFIG_KEYS), and the Store connections."""

from __future__ import annotations

import json
from collections.abc import Callable, Iterator
from typing import cast

import pytest
from fakeapi import DependencyAPI

from funcd_shim.config import ConfigClient
from funcd_shim.secret import SecretClient


def _value(v: str) -> tuple[int, bytes]:
    return 200, json.dumps({"value": v}).encode()


@pytest.fixture
def api(dependency_api: DependencyAPI, monkeypatch: pytest.MonkeyPatch) -> Iterator[DependencyAPI]:
    monkeypatch.setenv("FUNCD_INVOKE_SOCKET", dependency_api.path)
    dependency_api.routes["/secret"] = (200, json.dumps({"keys": ["MODE", "STRIPE_KEY"]}).encode())
    dependency_api.routes["/secret/STRIPE_KEY"] = _value("sk")
    dependency_api.routes["/secret/MODE"] = _value("prod")
    dependency_api.replies["-"] = (404, b'{"title":"Not Found"}')
    yield dependency_api


def test_secret_read_from_funcd(api: DependencyAPI) -> None:
    # scenario: secret-read-from-funcd — get returns a bound value and list the sorted keys, read on every
    # call.
    secret = SecretClient()
    assert secret.get("STRIPE_KEY") == "sk"
    assert secret.list() == ["MODE", "STRIPE_KEY"]
    api.routes["/secret/STRIPE_KEY"] = _value("sk2")
    assert secret.get("STRIPE_KEY") == "sk2", "no cache: the next read sees the change"
    assert api.calls == ["GET /secret/STRIPE_KEY -", "GET /secret -", "GET /secret/STRIPE_KEY -"]


def test_secret_unbound(api: DependencyAPI) -> None:
    # scenario: secret-unbound — a key no bound Secret holds reads as None.
    assert SecretClient().get("NOPE") is None


def test_secret_shadows_config(api: DependencyAPI) -> None:
    # scenario: secret-shadows-config — a key a bound Secret holds reads only through secret.
    assert SecretClient().get("MODE") == "prod"
    assert ConfigClient({"FUNCD_CONFIG_KEYS": "LOG_LEVEL", "LOG_LEVEL": "debug"}).get("MODE") is None


def test_a_failed_check_raises(api: DependencyAPI) -> None:
    api.routes["/secret/STRIPE_KEY"] = (403, b'{"title":"Forbidden"}')
    api.routes["/secret"] = (403, b'{"title":"Forbidden"}')
    with pytest.raises(RuntimeError, match=r"context\.secret\.get failed: 403"):
        SecretClient().get("STRIPE_KEY")
    with pytest.raises(RuntimeError, match=r"context\.secret\.list failed: 403"):
        SecretClient().list()


def test_a_pool_member_names_itself_and_a_key_is_path_encoded(api: DependencyAPI) -> None:
    api.routes["/secret/a%2Fb"] = _value("v")
    assert SecretClient("member-a").get("a/b") == "v"
    assert api.calls == ["GET /secret/a%2Fb member-a"]


def test_secret_owner_writes(api: DependencyAPI) -> None:
    # scenario: secret-owner-writes — put sends the value of one key of a named Secret, and delete removes it.
    api.routes["/secret/oauth/TOKEN"] = (204, b"")
    api.routes["/secret/o%2Fauth/A%2FB"] = (204, b"")
    secret = SecretClient("member-a")
    secret.put("oauth", "TOKEN", "t2")
    secret.delete("oauth", "TOKEN")
    secret.put("o/auth", "A/B", "v")
    assert api.calls == [
        "PUT /secret/oauth/TOKEN member-a",
        "DELETE /secret/oauth/TOKEN member-a",
        "PUT /secret/o%2Fauth/A%2FB member-a",
    ]
    assert api.bodies == [b'{"value": "t2"}', b"", b'{"value": "v"}']


def test_a_refused_write_raises(api: DependencyAPI) -> None:
    api.routes["/secret/oauth/TOKEN"] = (403, b'{"title":"Forbidden"}')
    with pytest.raises(RuntimeError, match=r"context\.secret\.put failed: 403"):
        SecretClient().put("oauth", "TOKEN", "t2")
    with pytest.raises(RuntimeError, match=r"context\.secret\.delete failed: 403"):
        SecretClient().delete("oauth", "TOKEN")


def test_store_entry_round_trip(api: DependencyAPI) -> None:
    # scenario: store-entry-round-trip — get and list name the Store, and a key with a slash is one key.
    api.routes["/secret/connections/lea%2Fdrive%2Fs42"] = _value("t1")
    lea = (200, json.dumps({"keys": ["lea/drive/s42", "lea/mail/s7"]}).encode())
    api.routes["/secret?binding=connections&prefix=lea%2F"] = lea
    api.routes["/secret?binding=connections&prefix="] = lea
    secret = SecretClient("member-a")
    assert secret.get("connections", "lea/drive/s42") == "t1"
    assert secret.list("connections", "lea/") == ["lea/drive/s42", "lea/mail/s7"]
    assert secret.list("connections") == ["lea/drive/s42", "lea/mail/s7"]
    assert api.calls == [
        "GET /secret/connections/lea%2Fdrive%2Fs42 member-a",
        "GET /secret?binding=connections&prefix=lea%2F member-a",
        "GET /secret?binding=connections&prefix= member-a",
    ]


def test_missing_is_not_failed(api: DependencyAPI) -> None:
    # scenario: missing-is-not-failed — only a key that does not exist reads as None.
    assert SecretClient().get("connections", "lea/drive/s42") is None


CALLS: list[tuple[str, Callable[[SecretClient], object]]] = [
    ("get", lambda s: s.get("connections", "a")),
    ("list", lambda s: s.list("connections", "a")),
    ("put", lambda s: s.put("connections", "a", "v")),
    ("delete", lambda s: s.delete("connections", "a")),
]


@pytest.mark.parametrize("status", [403, 503])
@pytest.mark.parametrize(("verb", "call"), CALLS, ids=[verb for verb, _ in CALLS])
def test_a_failed_call_on_a_named_secret_raises(
    api: DependencyAPI, status: int, verb: str, call: Callable[[SecretClient], object]
) -> None:
    refused = (status, b'{"detail":"EncryptionKeyMissing"}')
    api.routes["/secret/connections/a"] = refused
    api.routes["/secret?binding=connections&prefix=a"] = refused
    with pytest.raises(
        RuntimeError, match=rf"context\.secret\.{verb} failed: {status} .*EncryptionKeyMissing"
    ):
        call(SecretClient())


def test_an_argument_that_is_no_str_raises_before_any_request(api: DependencyAPI) -> None:
    # A key left None by mistake reads no other key.
    secret = SecretClient()
    missing = cast("str", None)
    with pytest.raises(TypeError, match=r"context\.secret\.get: the key must be a str, got NoneType"):
        secret.get("connections", missing)
    with pytest.raises(TypeError, match=r"context\.secret\.get: the key must be a str"):
        secret.get(missing)
    with pytest.raises(TypeError, match=r"context\.secret\.list: the binding must be a str"):
        secret.list(missing)
    with pytest.raises(TypeError, match=r"context\.secret\.put: the value must be a str"):
        secret.put("connections", "a", missing)
    with pytest.raises(TypeError, match=r"context\.secret\.delete: the key must be a str"):
        secret.delete("connections", missing)
    assert api.calls == []
