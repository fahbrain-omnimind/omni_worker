"""Test bootstrap for omni_worker (standalone).

English: Adds src/ to sys.path so `omni_coworker` imports without install.
pt-BR: Adiciona src/ ao sys.path para importar `omni_coworker` sem instalar.
"""

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT))


@pytest.fixture
def auth_client(tmp_path, monkeypatch):
    """TestClient with a bootstrapped autonomous token for protected routes."""
    import sqlite3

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
    return client, token