"""Anti-regression tests for Group A silent-failure fixes."""

from __future__ import annotations

import logging
import sys
import types
from pathlib import Path

import pytest


def test_compute_affect_state_logs_and_narrow_except(monkeypatch, caplog):
    from omni_coworker.kernel_hooks import compute

    class FakeKernel:
        @staticmethod
        def compute_affect_vector_28d(_host):
            raise RuntimeError("ffi panic")

    monkeypatch.setattr(compute, "KERNEL_AVAILABLE", True)
    monkeypatch.setattr(compute, "omnimind_kernel_compute", FakeKernel)

    with caplog.at_level(logging.ERROR, logger=compute.__name__):
        assert compute.affect_state({}) is None
    assert "kernel compute_affect_vector_28d failed" in caplog.text

    class UnexpectedKernel:
        @staticmethod
        def compute_affect_vector_28d(_host):
            raise KeyError("unexpected bug")

    monkeypatch.setattr(compute, "omnimind_kernel_compute", UnexpectedKernel)
    with pytest.raises(KeyError):
        compute.affect_state({})


def test_collector_logs_silent_failures(monkeypatch, tmp_path, caplog):
    from omni_coworker.kernel_daemon import collector

    log_file = tmp_path / "acts.jsonl"
    log_file.write_text('{"x": 1}\n', encoding="utf-8")
    off_file = log_file.with_suffix(".jsonl.offset")
    off_file.write_text("not_an_int", encoding="utf-8")

    with caplog.at_level(logging.WARNING, logger=collector.__name__):
        recs = collector._read_new_activations(log_file)
    assert len(recs) == 1
    assert "offset file read failed, resetting to 0" in caplog.text

    caplog.clear()
    fake_httpx = types.SimpleNamespace(
        get=lambda *_a, **_kw: (_ for _ in ()).throw(RuntimeError("conn refused"))
    )
    monkeypatch.setitem(sys.modules, "httpx", fake_httpx)
    with caplog.at_level(logging.WARNING, logger=collector.__name__):
        assert collector._http_json("http://127.0.0.1:9999/erika/affect") is None
    assert "brain affect http failed" in caplog.text

    caplog.clear()
    monkeypatch.setattr(
        "omni_coworker.brain.server._base_for_role",
        lambda _r: (_ for _ in ()).throw(RuntimeError("bad role")),
    )
    with caplog.at_level(logging.WARNING, logger=collector.__name__):
        assert collector._brain_affect("analyst") is None
    assert "brain affect fetch failed" in caplog.text

    caplog.clear()
    monkeypatch.setattr(
        "omni_coworker.soul.api._compute_state",
        lambda: (_ for _ in ()).throw(RuntimeError("soul down")),
    )
    monkeypatch.setitem(
        sys.modules,
        "omni_coworker.soma.probe",
        types.SimpleNamespace(
            probe_recorded=lambda: (_ for _ in ()).throw(RuntimeError("soma down"))
        ),
    )
    monkeypatch.setattr(
        "omni_coworker.shared_workspace.bus.snapshot",
        lambda: (_ for _ in ()).throw(RuntimeError("bus down")),
    )
    monkeypatch.setattr(collector, "_brain_affect", lambda _r: None)
    with caplog.at_level(logging.WARNING, logger=collector.__name__):
        out = collector.collect_cycle(log_file)
    assert out["soul"] is None
    assert out["soma"] is None
    assert out["mesh"] is None
    assert "soul._compute_state failed" in caplog.text
    assert "soma.probe_recorded failed" in caplog.text
    assert "bus.snapshot failed" in caplog.text


def test_feedback_publish_logs_bus_and_http_failures(monkeypatch, caplog):
    from omni_coworker.kernel_daemon import feedback

    monkeypatch.setattr(
        "omni_coworker.shared_workspace.bus.publish",
        lambda *_a, **_kw: (_ for _ in ()).throw(RuntimeError("bus error")),
    )
    fake_httpx = types.SimpleNamespace(
        post=lambda *_a, **_kw: (_ for _ in ()).throw(OSError("http down"))
    )
    monkeypatch.setitem(sys.modules, "httpx", fake_httpx)

    with caplog.at_level(logging.WARNING, logger=feedback.__name__):
        assert feedback._publish("kernel.cycle", {"a": 1}) is False
    assert "bus.publish failed for kernel.cycle" in caplog.text
    assert "mesh publish http failed for kernel.cycle" in caplog.text


def test_ignition_hook_logs_and_stays_unhooked(monkeypatch, caplog):
    from omni_coworker.kernel_daemon import ignition

    monkeypatch.setattr(ignition, "_HOOKED", False)
    monkeypatch.setattr(
        "omni_coworker.shared_workspace.bus.subscribe",
        lambda *_a, **_kw: (_ for _ in ()).throw(RuntimeError("subscribe boom")),
    )
    with caplog.at_level(logging.ERROR, logger=ignition.__name__):
        ignition._hook()
    assert ignition._HOOKED is False
    assert "bus.subscribe failed in ignition._hook" in caplog.text


def test_scheduler_run_cycle_logs_subsystem_failures(monkeypatch, caplog):
    from omni_coworker.kernel_daemon import scheduler

    monkeypatch.setattr(
        "omni_coworker.kernel_daemon.collector.collect_cycle",
        lambda: {"ts": 1.0, "activations": [], "affect": {}, "soul": {"phi": 0.5, "psi": 0.5}, "soma": {}, "mesh": {}},
    )
    monkeypatch.setattr(
        "omni_coworker.kernel_daemon.features.aggregate",
        lambda raw: {**raw, "producing": False},
    )
    monkeypatch.setattr(
        "omni_coworker.kernel_daemon.feedback._publish",
        lambda *_a, **_kw: True,
    )
    monkeypatch.setattr(
        "omni_coworker.kernel_daemon.feedback.publish_feedback",
        lambda _b: ["kernel.cycle"],
    )
    monkeypatch.setattr(
        "omni_coworker.activation_beta.attractor.rehydrate",
        lambda: (_ for _ in ()).throw(RuntimeError("attractor fail")),
    )
    monkeypatch.setattr(
        "omni_coworker.psychology.desire_engine.DesireEngine.compute",
        lambda *_a, **_kw: (_ for _ in ()).throw(RuntimeError("desire fail")),
    )
    monkeypatch.setattr(
        "omni_coworker.kernel_daemon.phi_meta.update",
        lambda _b: (_ for _ in ()).throw(RuntimeError("phi_meta fail")),
    )
    monkeypatch.setattr(
        "omni_coworker.kernel_daemon.phi_iit.compute_iit3_cached",
        lambda **_kw: (_ for _ in ()).throw(RuntimeError("phi_iit fail")),
    )
    monkeypatch.setattr(
        "omni_coworker.kernel_daemon.regime.cycle",
        lambda _b: (_ for _ in ()).throw(RuntimeError("regime fail")),
    )
    monkeypatch.setattr(
        "omni_coworker.kernel_daemon.metastability.cycle",
        lambda _b: (_ for _ in ()).throw(RuntimeError("meta fail")),
    )
    monkeypatch.setattr(
        "omni_coworker.kernel_hooks.compute.freud10d_cycle",
        lambda _p: (_ for _ in ()).throw(RuntimeError("freud fail")),
    )
    monkeypatch.setattr(
        "omni_coworker.activation_beta.dendritic_scan.scan_latest",
        lambda: (_ for _ in ()).throw(RuntimeError("dendritic fail")),
    )
    monkeypatch.setattr(
        "omni_coworker.kernel_daemon.ignition.cycle",
        lambda _b: (_ for _ in ()).throw(RuntimeError("ignition fail")),
    )

    records: list[str] = []

    class _Capture(logging.Handler):
        def emit(self, record: logging.LogRecord) -> None:
            records.append(self.format(record))

    sched_logger = logging.getLogger(scheduler.__name__)
    handler = _Capture()
    sched_logger.addHandler(handler)
    try:
        bundle = scheduler.run_cycle()
    finally:
        sched_logger.removeHandler(handler)
    assert "published_topics" in bundle
    joined = "\n".join(records)
    for expected in (
        "attractor/phi_layer failed",
        "desire_engine failed",
        "phi_meta failed",
        "phi_iit failed",
        "regime.cycle failed",
        "metastability.cycle failed",
        "freud10d failed",
        "dendritic_scan failed",
        "ignition.cycle failed",
    ):
        assert expected in joined


def test_adapters_logs_failures(monkeypatch, caplog):
    from omni_coworker.integration_loop import adapters

    monkeypatch.setattr(
        "omni_coworker.shared_workspace.bus.latest",
        lambda _t: (_ for _ in ()).throw(RuntimeError("bus down")),
    )
    monkeypatch.setattr(
        "omni_coworker.kernel_daemon.collector.collect_cycle",
        lambda: (_ for _ in ()).throw(RuntimeError("collector down")),
    )
    monkeypatch.setattr(
        "omni_coworker.store.code_index.search",
        lambda *_a, **_kw: (_ for _ in ()).throw(RuntimeError("faiss down")),
    )

    with caplog.at_level(logging.WARNING, logger=adapters.__name__):
        assert adapters.collect_sensory() == {}
        assert adapters.collect_meaning_context("hello") == {}
    assert "kernel.cycle unavailable from bus" in caplog.text
    assert "collect_cycle fallback failed" in caplog.text
    assert "code_index search failed" in caplog.text


def test_bion_bridge_logs_failures(monkeypatch, caplog):
    from omni_coworker.integration_loop import bion_bridge

    monkeypatch.setattr(
        bion_bridge,
        "BetaElement",
        lambda **_kw: (_ for _ in ()).throw(ValueError("bad beta")),
    )
    with caplog.at_level(logging.WARNING, logger=bion_bridge.__name__):
        res = bion_bridge.metabolize({"bundle": {}}, arousal=0.2)
    assert res["metabolized"] is False
    assert "BetaElement creation failed" in caplog.text

    caplog.clear()
    monkeypatch.undo()

    class BrokenContainer:
        @staticmethod
        def contain(_beta):
            raise RuntimeError("contain boom")

    monkeypatch.setattr(bion_bridge, "_container", lambda _u: BrokenContainer())
    with caplog.at_level(logging.WARNING, logger=bion_bridge.__name__):
        res = bion_bridge.metabolize(
            {"bundle": {"attractor": {"m": {"attractor_score": 0.9}}}},
            arousal=0.2,
        )
    assert res["beta_unmetabolized"] is True
    assert "Bion container.contain failed" in caplog.text
    assert "attractor_bridge failed" in caplog.text


def test_consumer_logs_write_and_read_failures(monkeypatch, tmp_path, caplog):
    from omni_coworker.integration_loop import consumer

    monkeypatch.setenv("OMNI_STATE_DIR", str(tmp_path))
    monkeypatch.setattr(
        Path,
        "write_text",
        lambda *_a, **_kw: (_ for _ in ()).throw(OSError("disk full")),
    )
    with caplog.at_level(logging.WARNING, logger=consumer.__name__):
        consumer.write_modulation({"ts": 1.0})
    assert "modulation snapshot write failed" in caplog.text

    caplog.clear()
    monkeypatch.undo()
    monkeypatch.setenv("OMNI_STATE_DIR", str(tmp_path))
    with caplog.at_level(logging.WARNING, logger=consumer.__name__):
        assert consumer.latest_modulation() is None
    assert "modulation read failed" in caplog.text


def test_loop_logs_publish_and_witness_failures(monkeypatch, tmp_path, caplog):
    from omni_coworker.integration_loop import loop
    from omni_coworker.orchestration.governance import CircuitBreaker, QuarantineSystem

    monkeypatch.setenv("OMNI_STATE_DIR", str(tmp_path))
    monkeypatch.setattr(
        "omni_coworker.shared_workspace.bus.publish",
        lambda *_a, **_kw: (_ for _ in ()).throw(RuntimeError("pub fail")),
    )
    fake_mod = types.SimpleNamespace(to_dict=lambda: {"ok": True})
    with caplog.at_level(logging.WARNING, logger=loop.__name__):
        assert loop._publish_modulation(fake_mod) is False
    assert "modulation publish failed" in caplog.text

    caplog.clear()
    quar = QuarantineSystem()
    gov = {
        "quarantine": quar,
        "bus": None,
        "breakers": {"s_reg": CircuitBreaker(failure_threshold=1, recovery_timeout=60.0, name="s_reg")},
    }
    monkeypatch.setattr(
        "omni_coworker.agency.witness.witness_event",
        lambda *_a, **_kw: (_ for _ in ()).throw(OSError("witness down")),
    )
    with caplog.at_level(logging.ERROR, logger=loop.__name__):
        out, err = loop._run_stage(gov, "s_reg", lambda: (_ for _ in ()).throw(RuntimeError("stage boom")))
    assert out is None
    assert err == "RuntimeError"
    assert "witness_event stage_quarantined failed" in caplog.text


def test_modulator_logs_resource_posture_failures(monkeypatch, caplog):
    from omni_coworker.integration_loop import modulator
    from omni_coworker.integration_loop.schema import CycleResult

    class BadPosture:
        @staticmethod
        def to_dict():
            raise RuntimeError("bad posture")

    monkeypatch.setattr(
        "omni_coworker.psychoanalysis.plasticity_resource.assess_worker_bundle",
        lambda _b: (_ for _ in ()).throw(RuntimeError("assess fail")),
    )
    cycle = CycleResult(cycle_id="c1", ts=1.0, status="ok", stage_states={}, duration_s=0.0)
    with caplog.at_level(logging.WARNING, logger=modulator.__name__):
        assert modulator._resource_postures(cycle, {"resource_postures": [BadPosture()]}) == []
    assert "resource_posture.to_dict failed" in caplog.text
    assert "resource_postures extraction failed" in caplog.text

    caplog.clear()
    monkeypatch.setattr(
        modulator,
        "_resource_postures",
        lambda *_a, **_kw: (_ for _ in ()).throw(RuntimeError("postures boom")),
    )
    with caplog.at_level(logging.ERROR, logger=modulator.__name__):
        mod = modulator.derive_modulation(cycle, {})
    assert mod.cycle_id == "c1"
    assert "resource_postures failed" in caplog.text


def test_store_logs_sqlite_and_jsonl_failures(monkeypatch, tmp_path, caplog):
    from omni_coworker.integration_loop import store

    store._reset()
    monkeypatch.setenv("OMNI_STATE_DIR", str(tmp_path))
    monkeypatch.setattr(
        store,
        "_con",
        lambda: (_ for _ in ()).throw(RuntimeError("sqlite locked")),
    )
    monkeypatch.setattr(
        store,
        "_jsonl_path",
        lambda: (_ for _ in ()).throw(OSError("disk full")),
    )
    with caplog.at_level(logging.WARNING, logger=store.__name__):
        store.append_cycle({"cycle_id": "c_err", "ts": 1.0, "status": "ok"})
        store._reset()
        assert store.history(5) == []
        assert store.get_cycle("c_err") is None
    assert "store.persist sqlite failed" in caplog.text
    assert "jsonl append failed" in caplog.text
    assert "sqlite history backfill failed" in caplog.text
    assert "sqlite get_cycle failed for c_err" in caplog.text
