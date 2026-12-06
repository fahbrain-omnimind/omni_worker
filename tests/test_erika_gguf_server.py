"""Hermetic tests for server.erika_gguf_server helpers."""

from __future__ import annotations

import subprocess

from omni_coworker.server import erika_gguf_server as egs


def test_query_vram_gb_returns_used_and_total(monkeypatch):
    monkeypatch.setattr(
        subprocess,
        "check_output",
        lambda *a, **k: "20480, 23034\n",
    )
    used, total = egs._query_vram_gb()
    assert used == 20.0
    assert total == 22.49
    assert total > used
