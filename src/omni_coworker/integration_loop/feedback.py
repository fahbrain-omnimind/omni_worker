"""integration_loop.feedback — canonical façade for feedback modulation consumers.

English: `kernel_daemon.scheduler` and external consumers historically import
`latest_modulation` from this module. The implementation lives in
`consumer.py`; this module makes that indirection explicit instead of relying
on a silent ImportError fallback.

pt-BR: fachada canônica para consumidores da modulação feedback.loop; a
implementação vive em `consumer.py` e é reexportada aqui.
"""

from __future__ import annotations

from .consumer import (
    DEFAULT_MAX_AGE_S,
    MODULATION_FILE,
    latest_modulation,
    modulation_path,
    write_modulation,
)

__all__ = [
    "DEFAULT_MAX_AGE_S",
    "MODULATION_FILE",
    "latest_modulation",
    "modulation_path",
    "write_modulation",
]
