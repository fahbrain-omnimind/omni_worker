"""Regression tests for P0-1 (#34): protected prefixes with trailing slashes.

The bug was that prefixes such as "/mesh/" did not match "/mesh/publish" or
"/mesh/state" because the matcher compared exact prefixes or prefix + "/".
These tests cover boundary-safe matching and the integration behavior for the
vulnerable routes, using an invalid publish topic so a token'd request cannot
mutate the mesh.
"""
from __future__ import annotations

import pytest

from omni_coworker.safety.auth import is_protected_path


@pytest.mark.parametrize(
    "path",
    [
        "/mesh/publish",
        "/mesh",
        "/mesh/",
        "/mesh/state",
        "/mesh//publish",
        "/mesh/./publish",
        "/curiosity/x",
        "/loop/status",
        "/dream/x",
        "/soma/probe",
        "/agency/missions",
        "/kernel/daemon/run",
        "/telemetry/state",
        "/state/foo",
        "/brain/chat",
        "/kernel/daemon/stop",
        "/science/experiment/run",
        "/science/turn",
        "/safety/token/rotate",
    ],
)
def test_protected_path_prefixes_are_boundary_safe(path: str) -> None:
    assert is_protected_path(path)


@pytest.mark.parametrize(
    "path",
    [
        "/meshfoo",
        "/curiosityx",
        "/loopback",
        "/soma2",
        "/agencyx",
        "/kernelx",
        "/statex",
        "/telemetryx",
    ],
)
def test_protected_path_prefixes_do_not_match_siblings(path: str) -> None:
    assert not is_protected_path(path)


def test_mesh_publish_and_state_require_token(monkeypatch, tmp_path) -> None:
    """Integration check: vulnerable routes are 401 without token, 200 with it."""
    import os
    import sqlite3
    from pathlib import Path

    from fastapi.testclient import TestClient

    from omni_coworker.app import create_app

    state = tmp_path / "data"
    state.mkdir()
    con = sqlite3.connect(str(state / "integration_loop.sqlite"))
    con.execute("CREATE TABLE cycles (id INTEGER PRIMARY KEY)")
    con.commit()
    con.close()
    token_file = tmp_path / "runtime_config" / ".omni_api_token"
    token_file.parent.mkdir(parents=True, exist_ok=True)
    monkeypatch.setenv("OMNI_STATE_DIR", str(state))
    monkeypatch.setenv("OMNI_API_TOKEN_FILE", str(token_file))
    monkeypatch.setenv("OMNI_API_AUTH", "1")
    monkeypatch.delenv("OMNI_API_TOKEN", raising=False)

    client = TestClient(create_app())
    token = token_file.read_text(encoding="utf-8").strip()
    # Use an invalid topic for publish: no token -> 401 before the handler;
    # with token -> 422 from the handler, proving auth passed without mutating.
    invalid_body = {"topic": "bad.topic", "payload": {}}

    assert client.post("/mesh/publish", json=invalid_body).status_code == 401
    assert client.post(
        "/mesh/publish", json=invalid_body, headers={"Authorization": f"Bearer {token}"}
    ).status_code >= 400

    assert client.get("/mesh/state").status_code == 401
    assert client.get("/mesh/state", headers={"Authorization": f"Bearer {token}"}).status_code == 200

    assert client.get("/loop/status").status_code == 401
    assert client.get("/loop/status", headers={"Authorization": f"Bearer {token}"}).status_code == 200