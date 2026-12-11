"""Private runtime directories under OMNI_STATE_DIR.

Replaces predictable ``/tmp/<fixed-name>`` defaults for runtime state, IPC
binaries and scratch dirs. The directory tree is created with mode 0700 so
other local users cannot read/replace the contents (symlink/TOCTOU hardening).

O Estado em runtime vive sob ``OMNI_STATE_DIR`` (default ``data``) em
``runtime/``, com subdiretórios 0700 por componente.
"""

from __future__ import annotations

import os
from pathlib import Path


def runtime_dir() -> Path:
    """Return the private root ``<OMNI_STATE_DIR>/runtime`` (0700)."""
    base = Path(os.getenv("OMNI_STATE_DIR", "data")) / "runtime"
    base.mkdir(parents=True, exist_ok=True)
    try:
        base.chmod(0o700)
    except OSError:
        pass
    return base


def runtime_subdir(name: str) -> Path:
    """Return ``<runtime>/<name>`` (0700), creating it when needed."""
    child = runtime_dir() / name
    child.mkdir(parents=True, exist_ok=True)
    try:
        child.chmod(0o700)
    except OSError:
        pass
    return child