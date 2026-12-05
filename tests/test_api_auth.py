"""Tests for autonomous rotatable DB-bound API authentication ([F-17])."""
from __future__ import annotations

import os
import sqlite3
import stat
from pathlib import Path

from fastapi.testclient import TestClient

from omni_coworker.app import create_app


def test_autonomous_token_boot_db_binding_and_rotation(monkeypatch, tmp_path: Path) -> None:
    state_dir = tmp_path / "data"
    state_dir.mkdir()
    # Create a real SQLite state DB to bind fingerprint against
    con = sqlite3.connect(str(state_dir / "integration_loop.sqlite"))
    con.execute("CREATE TABLE cycles (id INTEGER PRIMARY KEY)")
    con.commit()
    con.close()

    token_file = tmp_path / "runtime_config" / ".omni_api_token"
    monkeypatch.setenv("OMNI_STATE_DIR", str(state_dir))
    monkeypatch.setenv("OMNI_API_TOKEN_FILE", str(token_file))
    monkeypatch.setenv("OMNI_API_AUTH", "1")
    monkeypatch.delenv("OMNI_API_TOKEN", raising=False)

    app = create_app()
    client = TestClient(app)

    # Token file created autonomously with 0600 permissions
    assert token_file.is_file()
    mode = stat.S_IMODE(os.stat(token_file).st_mode)
    assert mode == 0o600
    tok1 = token_file.read_text(encoding="utf-8").strip()
    assert len(tok1) >= 32

    # Auth status exposes metadata only, never the plaintext token
    st = client.get("/safety/auth/status").json()
    assert st["enabled"] is True
    assert st["source"] == "autonomous_ephemeral"
    assert len(st["db_fingerprint"]) == 64
    assert tok1 not in str(st)

    # Audit SQLite records only SHA-256 hash + DB fingerprint (never plaintext token)
    audit_db = state_dir / "api_auth_audit.sqlite"
    assert audit_db.is_file()
    con = sqlite3.connect(str(audit_db))
    rows = con.execute("SELECT source, token_sha256, db_fingerprint, rotated_count FROM api_auth_sessions").fetchall()
    con.close()
    assert len(rows) == 1
    assert rows[0][0] == "autonomous_ephemeral"
    assert rows[0][1] != tok1 and len(rows[0][1]) == 64
    assert rows[0][2] == st["db_fingerprint"]
    assert rows[0][3] == 0

    # Protected route blocks unauthenticated requests
    r_unauth = client.post("/science/turn", json={"session_id": "t1", "input": "hi", "output": "ok"})
    assert r_unauth.status_code == 401

    # Protected route accepts Bearer token
    r_ok = client.post(
        "/science/turn",
        json={"session_id": "t1", "input": "hi", "output": "ok"},
        headers={"Authorization": f"Bearer {tok1}"},
    )
    assert r_ok.status_code == 200

    # Mid-session autonomous rotation invalidates old token and issues a new 0600 token
    r_rot = client.post("/safety/token/rotate", json={}, headers={"X-Omni-Token": tok1})
    assert r_rot.status_code == 200
    rot_body = r_rot.json()
    assert rot_body["rotated_count"] == 1
    assert rot_body["source"] == "autonomous_rotated"
    tok2 = token_file.read_text(encoding="utf-8").strip()
    assert tok2 != tok1 and len(tok2) >= 32

    # Old token is rejected, new token is accepted
    assert client.post("/science/turn", json={"input": "x"}, headers={"Authorization": f"Bearer {tok1}"}).status_code == 401
    assert client.post("/science/turn", json={"input": "x"}, headers={"Authorization": f"Bearer {tok2}"}).status_code == 200


def test_manual_token_override_and_explicit_disable(monkeypatch, tmp_path: Path) -> None:
    monkeypatch.setenv("OMNI_STATE_DIR", str(tmp_path / "data"))
    monkeypatch.setenv("OMNI_API_TOKEN_FILE", str(tmp_path / ".tok"))
    monkeypatch.setenv("OMNI_API_TOKEN", "operator-chosen-secret-123")
    monkeypatch.delenv("OMNI_API_AUTH", raising=False)

    client = TestClient(create_app())
    assert client.get("/safety/auth/status").json()["source"] == "env_manual"
    assert client.post("/science/turn", json={"input": "a"}).status_code == 401
    assert client.post(
        "/science/turn",
        json={"input": "a"},
        headers={"Authorization": "Bearer operator-chosen-secret-123"},
    ).status_code == 200

    # Explicit disable via OMNI_API_AUTH=0
    monkeypatch.setenv("OMNI_API_AUTH", "0")
    client_open = TestClient(create_app())
    assert client_open.get("/safety/auth/status").json()["enabled"] is False
    assert client_open.post("/science/turn", json={"input": "a"}).status_code == 200
