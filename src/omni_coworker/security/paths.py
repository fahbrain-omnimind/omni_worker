"""Path/URL/DB confinement helpers for CLI entry points.

English:
    * :func:`confine_path` resolves a user-supplied path and rejects escapes
      from the allowed roots (cwd, repo root, ``OMNI_STATE_DIR``, the argparse
      default's parent, and optional extras).  This closes CWE-22 path traversal
      in scripts that take ``--out``/``--stage-dir``/``--file`` style arguments.
    * :func:`open_readonly_sqlite` opens SQLite read-only without building a
      URI from the raw path, avoiding ``file:...?mode=ro`` parameter injection
      (``?``/``#`` in the path).  See CWE-909/CWE-134 patterns flagged by
      Sonar S8706.
    * :func:`safe_http_url` allows only http/https and either loopback (the
      local lab daemons) or an explicit host allowlist (``OMNI_HTTP_ALLOWED_HOSTS``),
      closing SSRF in helpers that forward a user/base URL.

pt-BR:
    * :func:`confine_path` resolve um caminho vindo de CLI e rejeita saídas das
      raízes permitidas (cwd, repo, ``OMNI_STATE_DIR``, temp, defaults/extras),
      fechando path traversal (CWE-22) em scripts com ``--out``/``--stage-dir``.
    * :func:`open_readonly_sqlite` abre SQLite somente leitura sem montar URI
      com o caminho cru, evitando injeção de parâmetros em ``file:...?mode=ro``.
    * :func:`safe_http_url` aceita só http/https e loopback (daemons locais) ou
      hosts explícitos (``OMNI_HTTP_ALLOWED_HOSTS``), fechando SSRF.
"""

from __future__ import annotations

import os
import sqlite3
from collections.abc import Iterable
from pathlib import Path
from urllib.parse import urlsplit

REPO_ROOT = Path(__file__).resolve().parents[3]


def _state_dir() -> Path:
    # Read at call time so tests/CLIs can repoint OMNI_STATE_DIR dynamically.
    return Path(os.getenv("OMNI_STATE_DIR", "data")).resolve()


def _dedup(paths: Iterable[Path]) -> list[Path]:
    seen: set[Path] = set()
    out: list[Path] = []
    for path in paths:
        if path not in seen:
            seen.add(path)
            out.append(path)
    return out


def _roots(extra: Iterable[str | Path] = ()) -> list[Path]:
    roots = [Path.cwd().resolve(), REPO_ROOT, _state_dir()]
    roots.extend(Path(p).expanduser().resolve() for p in extra)
    return _dedup(roots)


def confine_path(
    value: str | Path,
    *,
    default: str | Path | None = None,
    extra_roots: Iterable[str | Path] = (),
) -> Path:
    """Resolve ``value`` and confine it to the allowed roots.

    Relative paths resolve against cwd.  ``default`` (typically the argparse
    default) is added as an allowed root so experiment defaults that live
    outside the checkout keep working while LLM-supplied overrides are
    contained.  Raises :class:`ValueError` when the resolved path escapes
    every root.
    """

    path = Path(value).expanduser()
    if not path.is_absolute():
        path = Path.cwd() / path
    resolved = path.resolve()
    roots = _roots(extra_roots)
    if default is not None:
        default_path = Path(default).expanduser()
        if not default_path.is_absolute():
            default_path = Path.cwd() / default_path
        resolved_default = default_path.resolve()
        roots.append(resolved_default)
        roots.append(resolved_default.parent)
    if not any(resolved == root or root in resolved.parents for root in roots):
        raise ValueError(
            "path outside allowed roots "
            f"({resolved}); allowed: {', '.join(str(root) for root in roots)}. "
            "Use a path under cwd/repo/OMNI_STATE_DIR/temp or pass an explicit "
            "allowed root via extra_roots."
        )
    return resolved


def _ensure_private_dir(path: Path) -> Path:
    """Create/force a 0700 directory (publicly writable-safe)."""
    path.mkdir(mode=0o700, parents=True, exist_ok=True)
    try:
        os.chmod(path, 0o700)
    except OSError:
        pass
    return path


def runtime_dir(subdir: str | None = None) -> Path:
    """Return a private 0700 dir under ``OMNI_STATE_DIR/runtime`` (or data/runtime).

    Replaces predictable /tmp paths for artifacts/env files that must not be
    readable/writable by other local users (S5443).
    """

    base = _ensure_private_dir(
        Path(os.getenv("OMNI_STATE_DIR", REPO_ROOT / "data")).resolve() / "runtime"
    )
    return _ensure_private_dir(base / subdir) if subdir else base


def private_file(name: str, directory: Path | None = None) -> Path:
    """Return ``directory/name`` (default runtime dir), creating it 0600."""

    target_dir = directory or runtime_dir()
    path = target_dir / name
    fd = os.open(path, os.O_CREAT | os.O_WRONLY | os.O_APPEND, 0o600)
    os.close(fd)
    try:
        os.chmod(path, 0o600)
    except OSError:
        pass
    return path


def open_readonly_sqlite(path: str | Path) -> sqlite3.Connection:
    """Open ``path`` read-only without a URI built from the raw string."""

    # Low-level primitive: callers must pass a path confined by confine_path
    # (CLI entry points). Plain path connect (no URI) + query_only.
    con = sqlite3.connect(str(path))  # NOSONAR - caller-confined path; no URI injection
    con.execute("PRAGMA query_only = ON")
    return con


def safe_http_url(url: str, *, allowed_hosts: Iterable[str] = ()) -> str:
    """Validate an outbound URL (http/https + loopback/allowlist).

    Non-loopback hosts require ``allowed_hosts`` or ``OMNI_HTTP_ALLOWED_HOSTS``
    (comma-separated).  Returns the unchanged URL when valid.
    """

    parts = urlsplit(url)
    if parts.scheme not in {"http", "https"}:
        raise ValueError(f"unsupported URL scheme: {parts.scheme!r}")
    host = (parts.hostname or "").lower()
    loopback = host in {"127.0.0.1", "localhost", "::1"}
    allowed = {item.strip().lower() for item in allowed_hosts if item.strip()}
    allowed.update(
        item.strip().lower()
        for item in os.getenv("OMNI_HTTP_ALLOWED_HOSTS", "").split(",")
        if item.strip()
    )
    if not loopback and host not in allowed:
        raise ValueError(
            f"URL host not allowed: {host!r} "
            "(set OMNI_HTTP_ALLOWED_HOSTS to permit an explicit host)"
        )
    return url