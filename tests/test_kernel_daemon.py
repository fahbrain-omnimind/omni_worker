"""Tests for kernel_daemon collector/features/feedback/scheduler."""

from __future__ import annotations

import json
from datetime import UTC, datetime

import pytest

from omni_coworker.kernel_daemon import collector, features, scheduler
from omni_coworker.shared_workspace import bus, store


@pytest.fixture(autouse=True)
def _fresh(tmp_path, monkeypatch):
    monkeypatch.setenv("OMNI_STATE_DIR", str(tmp_path))
    store._reset(); bus._reset()
    features._PREV.clear()
    scheduler._STATE.update({"cycles": 0, "errors": 0, "last_bundle": None,
                            "last_ts": None, "last_duration_s": None})
    yield
    bus._reset(); store._reset(); features._PREV.clear()


def _write_log(path, records):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a") as fh:
        fh.writelines(json.dumps(r) + "\n" for r in records)


def test_tail_incremental(tmp_path):
    log = tmp_path / "act.jsonl"
    _write_log(log, [{"ts": "1", "model": "m1", "gen_tokens": 10}])
    collector.reset_offset(log)
    assert len(collector._read_new_activations(log)) == 1
    assert collector._read_new_activations(log) == []  # offset consumed
    _write_log(log, [{"ts": "2", "model": "m1", "gen_tokens": 20}])
    assert len(collector._read_new_activations(log)) == 1


def test_aggregate_bundle():
    raw = {
        "ts": 1.0,
        "activations": [
            {"model": "gemma-e4b", "prompt_tokens": 100, "gen_tokens": 50,
             "attention_entropy_last": 1.9,
             "layers": [{"layer": 0, "norm": 70.0}, {"layer": 41, "norm": 80.0}]},
            {"model": "gemma-e4b", "prompt_tokens": 120, "gen_tokens": 60,
             "attention_entropy_last": 2.1,
             "layers": [{"layer": 0, "norm": 72.0}, {"layer": 41, "norm": 82.0}]},
        ],
        "affect": {"analyst": {"attention_entropy_mean": 1.9}, "executor": None},
        "soul": {"phi": 0.27, "psi": 0.82, "sigma": 0.30, "epsilon": 0.6},
        "soma": {"cpu_percent": 40.0, "ram_percent": 55.0,
                "gpu": {"gpus": [{"vram_used_gb": 17.0, "util_percent": 12}]}},
        "mesh": {"soul.phi": {}},
    }
    b = features.aggregate(raw)
    m = b["models"]["gemma-e4b"]
    assert m["n_records"] == 2 and m["gen_tokens_max"] == 60
    assert m["attention_entropy_mean"] == 2.0
    assert b["soma"]["gpu_vram_used_gb"] == 17.0
    assert b["mesh_topics"] == ["soul.phi"]
    # second call → drift computed vs first
    b2 = features.aggregate(raw)
    assert b2["drift"]["gemma-e4b"]["attention_entropy_mean"] == 0.0


def test_run_cycle_publishes(tmp_path, monkeypatch):
    log = tmp_path / "act.jsonl"
    _write_log(log, [{"ts": "1", "model": "m", "gen_tokens": 5,
                     "layers": [{"layer": 0, "norm": 1.0}]}])
    monkeypatch.setattr(collector, "ACTIVATIONS_LOG", log)
    bundle = scheduler.run_cycle()
    assert "kernel.cycle" in (bundle.get("published_topics") or [])
    assert bus.latest("kernel.cycle") is not None
    assert store.latest_per_topic().get("kernel.drift") is not None


def test_run_cycle_transcendent_dodecatiad(tmp_path, monkeypatch):
    pytest.importorskip("omnimind_kernel_compute")
    log = tmp_path / "act.jsonl"
    _write_log(log, [{"ts": datetime.now(UTC).isoformat(), "model": "m",
                      "gen_tokens": 5,
                      "mps_layer": {"chi_eff_mean": 9.1, "pr_traj": 3.5,
                                    "svd_entropy_mean": 2.05,
                                    "contract_drift": 1.01}}])
    monkeypatch.setattr(collector, "ACTIVATIONS_LOG", log)
    bundle = scheduler.run_cycle()
    td = bundle.get("transcendent_dodecatiad")
    assert td is not None, "transcendent_dodecatiad ausente no tick"
    assert len(td["d12_vec"]) == 12 and len(td["d13_vec"]) == 13
    assert "sinthome" in td["houses"]
    assert bus.latest("kernel.transcendent_dodecatiad") is not None


def test_status_endpoint(tmp_path):
    from fastapi.testclient import TestClient

    from omni_coworker.app import create_app
    c = TestClient(create_app())
    r = c.get("/kernel/daemon")
    assert r.status_code == 200 and "interval_s" in r.json()


def test_self_review_idle(monkeypatch):
    from omni_coworker.agency import dream

    monkeypatch.setattr(
        "omni_coworker.agents._llm.brain_chat",
        lambda *a, **k: '{"coupling_score": 0.81, "tensions": ["vram high"], "suggestion": "add headroom"}',
    )
    bundle = {
        "transcendent_dodecatiad": {
            "phi_coupled_nats": 3.9, "eta_furo": 0.55,
            "cross_version_discordance": 0.01, "negative_structuredness": 0.05,
            "houses": {"phi": 0.4, "sigma": 0.3, "zeta": 0.2},
            "chassis": {"pressure_level": "elevated", "vram_used_frac": 0.88},
        },
        "freud10d": {"tension": 0.2, "pleasure": 0.1},
    }
    sr = dream.self_review(idle_seconds=200.0, bundle=bundle)
    assert sr["source"] == "brain:analyst"
    assert sr["coupling_score"] == 0.81
    assert sr["tensions"] == ["vram high"]
    assert sr["suggestion"] == "add headroom"


def test_self_review_no_brain(monkeypatch):
    from omni_coworker.agency import dream

    def _boom(*a, **k):
        raise RuntimeError("brain down")

    monkeypatch.setattr("omni_coworker.agents._llm.brain_chat", _boom)
    sr = dream.self_review(idle_seconds=300.0, bundle={})
    assert sr["source"] == "unavailable"
    assert sr["coupling_score"] is None


def test_cli_mesh_register_and_supervise(tmp_path, monkeypatch):
    monkeypatch.setenv("OMNI_STATE_DIR", str(tmp_path))
    from omni_coworker.agency import cli_mesh

    cli_mesh.register_activity("devin", 4242, "code review", {"pr": 7})
    active = cli_mesh.active_clis(window_s=300.0)
    assert any(r["cli"] == "devin" and r["pid"] == 4242 for r in active)

    monkeypatch.setattr(
        "omni_coworker.agents._llm.brain_chat",
        lambda *a, **k: '{"verdict": "pass", "integrity_score": 0.9, "epistemic_flags": [], "bibliography_refs": ["acervo:42"], "notes": "ok"}',
    )
    v = cli_mesh.supervise("devin", 4242, "code review", {"pr": 7})
    assert v["source"] == "brain:analyst"
    assert v["verdict"] == "pass"
    assert v["bibliography_refs"] == ["acervo:42"]


def test_cli_supervision_in_tick(tmp_path, monkeypatch):
    monkeypatch.setenv("OMNI_STATE_DIR", str(tmp_path))
    monkeypatch.setenv("OMNI_CLI_SUPERVISION", "1")
    from omni_coworker.agency import cli_mesh

    cli_mesh.register_activity("agy", 999, "documentation review")
    monkeypatch.setattr(
        "omni_coworker.agents._llm.brain_chat",
        lambda *a, **k: '{"verdict": "warn", "integrity_score": 0.5, "epistemic_flags": ["undeclared LIMITE"], "bibliography_refs": [], "notes": "check"}',
    )
    bundle = scheduler.run_cycle()
    sv = bundle.get("cli_supervision")
    assert sv, "cli_supervision ausente no tick"
    assert sv[0]["cli"] == "agy" and sv[0]["verdict"] == "warn"


def test_body_vector_current_and_publish(tmp_path, monkeypatch):
    pytest.importorskip("omnimind_kernel_compute")
    monkeypatch.setenv("OMNI_STATE_DIR", str(tmp_path))
    from omni_coworker.agency import body_vector

    bv = body_vector.current_body_vector({})
    assert "chassis" in bv and "dodecatiad" in bv
    assert "dendritic_morphology" in bv and "per_model_mps" in bv
    assert "pressure_level" in bv["chassis"]
    published = body_vector.publish_body_vector({})
    assert published["ts"] > 0
    assert bus.latest("mesh.body_vector") is not None


def test_body_vector_in_tick(tmp_path, monkeypatch):
    log = tmp_path / "act.jsonl"
    _write_log(log, [{"ts": datetime.now(UTC).isoformat(), "model": "m",
                      "gen_tokens": 5,
                      "mps_layer": {"chi_eff_mean": 9.1, "pr_traj": 3.5,
                                    "svd_entropy_mean": 2.05}}])
    monkeypatch.setattr(collector, "ACTIVATIONS_LOG", log)
    from omni_coworker.agency import body_vector as _bvmod

    monkeypatch.setattr(_bvmod, "_ACTIVATIONS_LOG", log)
    bundle = scheduler.run_cycle()
    bv = bundle.get("body_vector")
    assert bv is not None, "body_vector ausente no tick"
    mps = (bv.get("per_model_mps") or {}).get("m") or {}
    assert mps.get("pr_traj") == 3.5 and mps.get("chi_eff_mean") == 9.1
    assert bus.latest("kernel.body_vector") is not None


def test_idle_seconds_iso_ts_and_no_evidence(monkeypatch):
    monkeypatch.setattr(scheduler, "_LAST_ACT_TS", None)
    iso = datetime.now(UTC).isoformat()
    idle = scheduler._idle_seconds({"activations": [{"ts": iso}]})
    assert 0.0 <= idle < 10.0
    idle2 = scheduler._idle_seconds({"activations": []})
    assert idle2 >= idle
    monkeypatch.setattr(scheduler, "_LAST_ACT_TS", None)
    assert scheduler._idle_seconds({"activations": [{"ts": "1"}]}) == 0.0
    assert scheduler._idle_seconds({"activations": []}) == 0.0


def test_self_review_due_cooldown(monkeypatch):
    monkeypatch.setattr(scheduler, "_LAST_SELF_REVIEW_TS", 0.0)
    assert scheduler._self_review_due(200.0) is True
    assert scheduler._self_review_due(200.0) is False
    assert scheduler._self_review_due(10.0) is False


def test_status_returns_locked_snapshot_while_cycle_lock_held(monkeypatch):
    monkeypatch.setitem(scheduler._STATE, "cycles", 7)
    monkeypatch.setitem(scheduler._STATE, "last_bundle", {"published_topics": ["a"]})
    # status() must not deadlock even if _CYCLE_LOCK is held by another thread
    assert scheduler._CYCLE_LOCK.acquire(blocking=False)
    try:
        st = scheduler.status()
        assert st["cycles"] == 7
        assert st["last_bundle_topics"] == ["a"]
    finally:
        scheduler._CYCLE_LOCK.release()


def test_rehydrate_state_from_store_restores_continuity(monkeypatch):
    from omni_coworker.shared_workspace import store

    monkeypatch.setitem(scheduler._STATE, "last_bundle", None)
    monkeypatch.setitem(scheduler._STATE, "last_ts", None)
    monkeypatch.setitem(scheduler._STATE, "cycles", 0)
    monkeypatch.setattr(
        store,
        "history",
        lambda topic, n=1: [{"ts": 1234.5, "payload": {"ts": 1234.5, "duration_s": 2.1, "published_topics": ["kernel.cycle"]}}]
        if topic == "kernel.cycle" else [],
    )
    monkeypatch.setattr(store, "count", lambda topic: 8108 if topic == "kernel.cycle" else 0, raising=False)
    ok = scheduler._rehydrate_state_from_store()
    assert ok is True
    assert scheduler._STATE["cycles"] == 8108
    assert scheduler._STATE["last_ts"] == 1234.5
    assert scheduler._STATE["last_bundle"]["published_topics"] == ["kernel.cycle"]
