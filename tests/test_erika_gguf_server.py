"""Hermetic tests for server.erika_gguf_server helpers."""

from __future__ import annotations

import subprocess

import pytest

pytest.importorskip("torch")
from omni_coworker.server import erika_gguf_server as egs  # noqa: E402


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


def test_erika_affect_computes_entropy_from_layers_and_logprobs():
    egs._ACTIVATIONS.clear()
    egs._TOKEN_ENTROPIES.clear()
    egs._ACTIVATIONS.append({
        "ts": 1.0,
        "layers": [{"norm": 10.0}, {"norm": 10.0}, {"norm": 10.0}, {"norm": 10.0}],
    })
    aff = egs.affect()
    assert aff["status"] == "ok"
    assert aff["attention_entropy_mean"] == 4.0
    assert aff["entropy_source"] == "layer_norm_spectrum"

    # Now record token logprobs (uniform over 2 tokens -> ln(2) ~= 0.6931)
    import math
    lp = math.log(0.5)
    h = egs._record_token_entropy([{"logprobs": {"content": [{"top_logprobs": [{"logprob": lp}, {"logprob": lp}]}]}}])
    assert h is not None and abs(h - math.log(2)) < 1e-3
    aff2 = egs.affect()
    assert aff2["entropy_source"] == "token_logprobs"
    assert abs(aff2["attention_entropy_mean"] - math.log(2)) < 1e-3
    egs._ACTIVATIONS.clear()
    egs._TOKEN_ENTROPIES.clear()
