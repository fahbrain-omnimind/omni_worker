"""Tests for src/omni_coworker/security/paths.py (path/URL/DB confinement).

pt-BR: testes de contenção de caminhos/URLs e SQLite somente leitura.
"""

from __future__ import annotations

import sqlite3
from pathlib import Path

import pytest

from omni_coworker.security.paths import (
    confine_path,
    open_readonly_sqlite,
    private_file,
    runtime_dir,
    safe_http_url,
)


def test_confine_path_allows_cwd_relative(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.chdir(tmp_path)
    assert confine_path("out/result.json") == (tmp_path / "out/result.json").resolve()


def test_confine_path_allows_repo_and_state(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.chdir(tmp_path)
    repo = Path(__file__).resolve().parents[1]
    assert confine_path(repo / "pyproject.toml") == (repo / "pyproject.toml").resolve()


def test_confine_path_rejects_escape(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.chdir(tmp_path)
    with pytest.raises(ValueError, match="outside allowed roots"):
        confine_path("/etc/passwd")


def test_confine_path_allows_default_parent(tmp_path: Path) -> None:
    default = tmp_path / "workspace" / "out"
    assert confine_path(tmp_path / "workspace" / "other.txt", default=default) == (
        tmp_path / "workspace" / "other.txt"
    ).resolve()


def test_confine_path_rejects_symlink_escape(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.chdir(tmp_path)
    link = tmp_path / "link"
    try:
        link.symlink_to("/etc", target_is_directory=True)
    except (OSError, NotImplementedError):
        pytest.skip("symlinks unavailable")
    with pytest.raises(ValueError, match="outside allowed roots"):
        confine_path(link / "passwd")


def test_open_readonly_sqlite_sets_query_only(tmp_path: Path) -> None:
    db = tmp_path / "test.db"
    con = open_readonly_sqlite(db)
    try:
        assert con.execute("PRAGMA query_only").fetchone()[0] == 1
        with pytest.raises(sqlite3.OperationalError):
            con.execute("CREATE TABLE x(x)")
    finally:
        con.close()


def test_runtime_dir_is_private_and_under_state(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setenv("OMNI_STATE_DIR", str(tmp_path))
    target = runtime_dir("abc")
    assert target == (tmp_path / "runtime" / "abc").resolve()
    assert (target.stat().st_mode & 0o777) == 0o700


def test_private_file_is_0600(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setenv("OMNI_STATE_DIR", str(tmp_path))
    path = private_file("x.env")
    assert path == (tmp_path / "runtime" / "x.env").resolve()
    assert (path.stat().st_mode & 0o777) == 0o600


def test_safe_http_url_allows_loopback() -> None:
    assert safe_http_url("http://127.0.0.1:8099/v1/chat/completions")


def test_safe_http_url_allows_explicit_allowlist() -> None:
    assert safe_http_url("https://example.com/api", allowed_hosts={"example.com"})


def test_safe_http_url_rejects_metadata_and_unknown_hosts() -> None:
    with pytest.raises(ValueError, match="host not allowed"):
        safe_http_url("http://169.254.169.254/latest/meta-data/")
    with pytest.raises(ValueError, match="host not allowed"):
        safe_http_url("http://example.com/api")


def test_safe_http_url_rejects_non_http() -> None:
    with pytest.raises(ValueError, match="scheme"):
        safe_http_url("file:///etc/passwd")