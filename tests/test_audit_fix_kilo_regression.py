"""Anti-regression tests for audit fixes — slice K (kilo).

Covers: external_cli_agent circuit-breaker persistence logging +
in-memory authority when disk writes fail, host_state silent-zero
conversion, collect_kernel_bundle fail-open logging, and
spiking_glial._raw_signal logging.
"""

from __future__ import annotations

import logging
import stat
import tempfile
from pathlib import Path

from omni_coworker.activation_beta.spiking_glial import _raw_signal
from omni_coworker.agents import external_cli_agent as eca
from omni_coworker.agents.external_cli_agent import (
    CLICircuitBreaker,
    _cb_save,
    _cb_state_path,
)
from omni_coworker.kernel_hooks.host_state import _f, collect_kernel_bundle

_ECA_LOGGER = "omni_coworker.agents.external_cli_agent"
_HS_LOGGER = "omni_coworker.kernel_hooks.host_state"
_SG_LOGGER = "omni_coworker.activation_beta.spiking_glial"


def _boom(*_a, **_k):
    raise RuntimeError("boom")


# ── CLICircuitBreaker: memória autoritativa quando persistência falha ───────


def test_record_failure_persist_fail_accumulates_in_memory(caplog, tmp_path, monkeypatch):
    monkeypatch.setattr(eca, "_cb_save", _boom)
    cb = CLICircuitBreaker("kilo-fail", state_dir=tmp_path, threshold=2)
    with caplog.at_level(logging.ERROR, logger=_ECA_LOGGER):
        cb.record_failure()
        cb.record_failure()
    assert cb._failures == 2
    assert cb._state == "open"
    assert cb._persist_failed is True
    assert "cb state persist failed" in caplog.text


def test_record_success_persist_fail_still_closes(caplog, tmp_path, monkeypatch):
    cb = CLICircuitBreaker("kilo-ok", state_dir=tmp_path)
    cb._failures = 4
    cb._state = "half_open"
    cb._save()  # persiste estado real no disco
    monkeypatch.setattr(eca, "_cb_save", _boom)
    with caplog.at_level(logging.ERROR, logger=_ECA_LOGGER):
        cb.record_success()
    assert cb._state == "closed"
    assert cb._failures == 0
    assert cb._persist_failed is True
    assert "cb state persist failed" in caplog.text


def test_reset_persist_fail_still_resets(caplog, tmp_path, monkeypatch):
    cb = CLICircuitBreaker("kilo-reset", state_dir=tmp_path)
    cb._failures = 3
    cb._state = "open"
    cb._save()  # persiste estado real no disco
    monkeypatch.setattr(eca, "_cb_save", _boom)
    with caplog.at_level(logging.ERROR, logger=_ECA_LOGGER):
        cb.reset()
    assert cb._state == "closed"
    assert cb._failures == 0
    assert cb._persist_failed is True
    assert "cb state persist failed" in caplog.text


def test_persist_recovers_clears_flag(tmp_path, monkeypatch):
    calls = {"n": 0}

    def flaky(_path, _data):
        calls["n"] += 1
        if calls["n"] == 1:
            raise RuntimeError("boom")

    monkeypatch.setattr(eca, "_cb_save", flaky)
    cb = CLICircuitBreaker("kilo-recover", state_dir=tmp_path)
    cb.record_failure()
    assert cb._persist_failed is True
    cb.record_failure()
    assert cb._persist_failed is False
    assert cb._failures == 2


def test_cb_state_path_mkdir_failure_falls_back_to_private_tmp(
    caplog, monkeypatch, tmp_path
):
    # Falha de mkdir cai em diretório privado/único (0700) sob o temp dir,
    # não no caminho fixo previsível /tmp/cli_circuit_breaker.json.
    monkeypatch.setattr(tempfile, "tempdir", str(tmp_path))
    monkeypatch.setattr(Path, "mkdir", _boom)
    with caplog.at_level(logging.ERROR, logger=_ECA_LOGGER):
        p = _cb_state_path(Path("/nonexistent-base-xyz"))
    assert p.name == "cli_circuit_breaker.json"
    assert p.parent.name.startswith("omni_cb_")
    assert p.parent.parent == tmp_path
    assert stat.S_IMODE(p.parent.stat().st_mode) == 0o700
    assert "cb state dir unavailable" in caplog.text


def test_cb_save_logs_and_fail_closed(monkeypatch, caplog, tmp_path):
    target = tmp_path / "sub" / "state.json"
    monkeypatch.setattr(Path, "write_text", _boom)
    with caplog.at_level(logging.ERROR, logger=_ECA_LOGGER):
        _cb_save(target, {"x": 1})
    assert "cb state save failed" in caplog.text

    monkeypatch.setenv("OMNI_GATE_FAIL_CLOSED", "1")
    try:
        _cb_save(target, {"x": 1})
    except RuntimeError:
        pass
    else:  # pragma: no cover - só se OMNI_GATE_FAIL_CLOSED for honrado
        raise AssertionError("expected RuntimeError under fail-closed")


# ── host_state ──────────────────────────────────────────────────────────────


def test_host_state_f_invalid_logs_and_defaults(caplog):
    with caplog.at_level(logging.DEBUG, logger=_HS_LOGGER):
        assert _f("not-a-float", 1.5) == 1.5
        assert _f(None, 0.25) == 0.25
    assert "host_state._f failed" in caplog.text


def test_collect_kernel_bundle_exception_logs(caplog, monkeypatch):
    import omni_coworker.shared_workspace as sw

    class _BoomBus:
        @staticmethod
        def latest(_topic):
            raise RuntimeError("bus down")

    monkeypatch.setattr(sw, "bus", _BoomBus)
    with caplog.at_level(logging.DEBUG, logger=_HS_LOGGER):
        assert collect_kernel_bundle() == {}
    assert "kernel.cycle bundle unavailable" in caplog.text


# ── spiking_glial ───────────────────────────────────────────────────────────


def test_raw_signal_non_floatable_logs(caplog):
    class Bad:
        def __float__(self):
            raise TypeError("no float")

    with caplog.at_level(logging.DEBUG, logger=_SG_LOGGER):
        assert _raw_signal(Bad()) == 0.0
    assert "spiking_glial._raw_signal failed" in caplog.text
