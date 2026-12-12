"""Autonomous, rotatable, DB-bound API authentication for omni_worker.

English:
  Generates a fresh ephemeral Bearer token per VM boot (stored with 0600 perms
  outside git/public backups), binds its SHA-256 digest to a lightweight
  fingerprint of the restored SQLite state, supports live mid-session rotation,
  and honors manual operator overrides (OMNI_API_TOKEN or OMNI_API_AUTH=0).

pt-BR:
  Gera automaticamente um token efêmero por boot da VM (salvo com permissão
  0600 fora do git/backups públicos), amarra o SHA-256 da sessão ao fingerprint
  dos bancos SQLite restaurados, permite rotação em runtime e respeita override
  manual do operador (OMNI_API_TOKEN ou OMNI_API_AUTH=0).
"""
from __future__ import annotations

import hashlib
import hmac
import os
import posixpath
import secrets
import sqlite3
import threading
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

PROTECTED_PATH_PREFIXES: tuple[str, ...] = (
    "/brain/chat",
    "/brain/basal_assistant",
    "/brain/unload",
    "/brain/reload",
    "/brain/adapter",
    "/kernel/daemon/run",
    "/kernel/daemon/stop",
    "/science/experiment/run",
    "/science/turn",
    "/safety/token/rotate",
    "/mesh/",
    "/curiosity/",
    "/loop/",
    "/dream/",
    "/soma/",
    "/agency/",
    "/kernel/",
    "/telemetry/",
    "/state/",
)


def _state_dir() -> Path:
    return Path(os.getenv("OMNI_STATE_DIR", "data"))


def _default_token_file() -> Path:
    override = os.getenv("OMNI_API_TOKEN_FILE")
    if override:
        return Path(override)
    return _state_dir().parent / "runtime_config" / ".omni_api_token"


def compute_db_fingerprint(state_dir: Path | None = None) -> str:
    """Compute a fast SHA-256 fingerprint of the restored SQLite databases."""
    base = state_dir or _state_dir()
    h = hashlib.sha256()
    found = 0
    for name in ("integration_loop.sqlite", "shared_workspace.sqlite", "node.db", "memtrias.sqlite"):
        p = base / name
        if not p.is_file():
            continue
        found += 1
        st = p.stat()
        schema_ver = -1
        try:
            con = sqlite3.connect(f"file:{p}?mode=ro", uri=True)
            row = con.execute("PRAGMA schema_version").fetchone()
            schema_ver = int(row[0]) if row else -1
            con.close()
        except sqlite3.Error:
            schema_ver = -1
        h.update(f"{name}:{st.st_size}:{schema_ver}|".encode())
    h.update(f"count={found}".encode())
    return h.hexdigest()


class AutonomousTokenManager:
    """Thread-safe autonomous/manual token manager with runtime rotation & DB audit binding."""

    def __init__(
        self,
        *,
        enabled: bool | None = None,
        token_file: Path | None = None,
        state_dir: Path | None = None,
        manual_token: str | None = None,
    ) -> None:
        self._lock = threading.Lock()
        self._state_dir = state_dir or _state_dir()
        self._token_file = token_file or _default_token_file()

        env_auth = os.getenv("OMNI_API_AUTH")
        env_tok = manual_token if manual_token is not None else os.getenv("OMNI_API_TOKEN")

        if enabled is not None:
            self.enabled = bool(enabled)
        elif env_auth is not None:
            self.enabled = env_auth.strip() not in ("0", "false", "False", "off", "OFF", "")
        else:
            # Enabled automatically whenever a manual token is provided;
            # production entrypoints (cli.serve / restore_env --scope public) set OMNI_API_AUTH=1.
            self.enabled = bool(env_tok)

        self.session_id = secrets.token_hex(8)
        self.created_utc = datetime.now(UTC).isoformat()
        self.last_rotated_utc: str | None = None
        self.rotated_count = 0
        self.source = "disabled"
        self.db_fingerprint = compute_db_fingerprint(self._state_dir)
        self._token: str | None = None

        if self.enabled:
            if env_tok:
                self._token = env_tok.strip()
                self.source = "env_manual"
            else:
                self._token = secrets.token_urlsafe(32)
                self.source = "autonomous_ephemeral"
                self._write_token_file(self._token)
            self._record_session_audit()

    def _write_token_file(self, token: str) -> None:
        self._token_file.parent.mkdir(parents=True, exist_ok=True)
        tmp = self._token_file.with_suffix(".tmp")
        fd = os.open(str(tmp), os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        try:
            os.write(fd, (token + "\n").encode("utf-8"))
        finally:
            os.close(fd)
        os.chmod(tmp, 0o600)
        os.replace(tmp, self._token_file)
        os.chmod(self._token_file, 0o600)

    def _token_sha256(self) -> str | None:
        if not self._token:
            return None
        return hashlib.sha256(self._token.encode("utf-8")).hexdigest()

    def _record_session_audit(self) -> None:
        """Persist only the token SHA-256 hash + DB fingerprint (never plaintext token)."""
        try:
            self._state_dir.mkdir(parents=True, exist_ok=True)
            db_path = self._state_dir / "api_auth_audit.sqlite"
            con = sqlite3.connect(str(db_path))
            con.execute(
                """
                CREATE TABLE IF NOT EXISTS api_auth_sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    ts_utc TEXT NOT NULL,
                    session_id TEXT NOT NULL,
                    source TEXT NOT NULL,
                    token_sha256 TEXT NOT NULL,
                    db_fingerprint TEXT NOT NULL,
                    rotated_count INTEGER NOT NULL
                )
                """
            )
            con.execute(
                """
                INSERT INTO api_auth_sessions
                    (ts_utc, session_id, source, token_sha256, db_fingerprint, rotated_count)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    datetime.now(UTC).isoformat(),
                    self.session_id,
                    self.source,
                    self._token_sha256() or "",
                    self.db_fingerprint,
                    self.rotated_count,
                ),
            )
            con.commit()
            con.close()
        except (OSError, sqlite3.Error):
            pass

    def verify(self, candidate: str | None) -> bool:
        """Constant-time token verification."""
        with self._lock:
            if not self.enabled:
                return True
            if not self._token or not candidate:
                return False
            return hmac.compare_digest(self._token, candidate.strip())

    def rotate(self, new_token: str | None = None) -> dict[str, Any]:
        """Rotate the active session token in-place (autonomous or manual override)."""
        with self._lock:
            if new_token and new_token.strip():
                self._token = new_token.strip()
                self.source = "manual_rotated"
            else:
                self._token = secrets.token_urlsafe(32)
                self.source = "autonomous_rotated"
                self._write_token_file(self._token)
            self.rotated_count += 1
            self.last_rotated_utc = datetime.now(UTC).isoformat()
            self.db_fingerprint = compute_db_fingerprint(self._state_dir)
            self._record_session_audit()
            return {
                "status": "rotated",
                "session_id": self.session_id,
                "source": self.source,
                "rotated_count": self.rotated_count,
                "last_rotated_utc": self.last_rotated_utc,
                "db_fingerprint": self.db_fingerprint,
                "token_sha256_prefix": (self._token_sha256() or "")[:12],
                "token_file": str(self._token_file) if self.source.startswith("autonomous") else None,
            }

    def status(self) -> dict[str, Any]:
        """Return safe non-secret metadata about the auth state."""
        with self._lock:
            sha = self._token_sha256()
            return {
                "enabled": self.enabled,
                "source": self.source,
                "session_id": self.session_id,
                "created_utc": self.created_utc,
                "last_rotated_utc": self.last_rotated_utc,
                "rotated_count": self.rotated_count,
                "db_fingerprint": self.db_fingerprint,
                "token_sha256_prefix": sha[:12] if sha else None,
                "token_file": str(self._token_file) if self.source.startswith("autonomous") else None,
                "protected_prefixes": list(PROTECTED_PATH_PREFIXES),
            }


def _normalize_path(path: str) -> str:
    """Normalize an API path for prefix matching.

    Collapses duplicate slashes, resolves '.'/'..' segments, keeps a leading
    slash and maps the root to '/'. This is used only for authorization
    matching, not for routing.
    """
    p = (path or "/").strip()
    if not p.startswith("/"):
        p = "/" + p
    p = posixpath.normpath(p)
    if not p.startswith("/"):
        p = "/" + p
    if p.startswith("//"):
        p = "/" + p.lstrip("/")
    return p or "/"


def is_protected_path(path: str) -> bool:
    """Return True when path falls under a protected prefix.

    Prefixes may be written with or without a trailing slash; the previous
    implementation compared `path == prefix` and `path.startswith(prefix + "/")`,
    which left `/mesh/publish`, `/mesh/state`, etc. unprotected when the prefix
    was `/mesh/`.
    """
    norm = _normalize_path(path)
    return any(
        norm == _normalize_path(p) or norm.startswith(_normalize_path(p) + "/")
        for p in PROTECTED_PATH_PREFIXES
    )


def extract_bearer_token(headers: Any) -> str | None:
    auth_hdr = headers.get("authorization") or headers.get("Authorization")
    if isinstance(auth_hdr, str) and auth_hdr.lower().startswith("bearer "):
        return auth_hdr[7:].strip()
    x_tok = headers.get("x-omni-token") or headers.get("X-Omni-Token")
    if isinstance(x_tok, str) and x_tok.strip():
        return x_tok.strip()
    return None
