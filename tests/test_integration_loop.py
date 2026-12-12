"""Tests for integration_loop stages/store/modulator/loop."""

from __future__ import annotations

import numpy as np
import pytest

from omni_coworker.integration_loop import loop as _loop
from omni_coworker.integration_loop import modulator, stages, store
from omni_coworker.integration_loop.schema import STAGES, CycleResult, ModuleState
from omni_coworker.shared_workspace import bus
from omni_coworker.shared_workspace import store as mesh_store


@pytest.fixture(autouse=True)
def _fresh(tmp_path, monkeypatch):
    monkeypatch.setenv("OMNI_STATE_DIR", str(tmp_path))
    mesh_store._reset(); bus._reset(); store._reset()
    _loop._STATE.update({"cycles": 0, "errors": 0, "last_cycle": None,
                        "last_modulation": None, "last_ts": None})
    yield
    bus._reset(); mesh_store._reset(); store._reset()


def _ctx(rng_seed=1):
    return {"bundle": {
        "models": {"gemma-e4b": {"prompt_tokens_mean": 100, "gen_tokens_mean": 50,
                                 "gen_tokens_max": 60, "attention_entropy_mean": 2.0,
                                 "hidden_norm_mean": 75.0, "hidden_norm_std": 3.0,
                                 "last_layer_norm_mean": 80.0, "n_records": 2}},
        "affect": {"analyst": {"attention_entropy_mean": 1.9}},
        "soul": {"phi": 0.27, "psi": 0.82, "sigma": 0.30, "epsilon": 0.6},
        "soma": {"cpu_percent": 40.0, "ram_percent": 55.0,
                 "gpu_vram_used_gb": 17.0, "gpu_util_percent": 12},
        "mesh_topics": ["kernel.cycle"]},
        "rng": np.random.default_rng(rng_seed), "history": [],
        "feat_stats": {}}


def test_stages_pipeline():
    ctx = _ctx()
    s = stages.sensory_input(ctx)
    assert len(s.embedding) == stages.DIM and s.metadata["norm"] >= 0
    x = np.asarray(s.embedding)
    q = stages.qualia(ctx, x)
    assert -1 <= q.metadata["valence"] <= 1 and 0 <= q.metadata["arousal"] <= 1
    n = stages.narrative(ctx, x)
    assert len(n.embedding) == stages.DIM
    ctx["meaning_hit"] = {"score": 0.8, "name": "foo.py"}
    m = stages.meaning_maker(ctx, np.asarray(n.embedding))
    assert 0 <= m.metadata["meaning_score"] <= 1
    e = stages.expectation(ctx, x)
    assert e.metadata["pred_err"] is None  # história < 3
    fb = stages.sensory_feedback("c1", {"meaning_maker": m, "expectation": e})
    assert fb.metadata["closed"] is True


def test_expectation_with_history():
    rng = np.random.default_rng(0)
    hist = [list(rng.normal(size=stages.DIM)) for _ in range(5)]
    ctx = {"history": hist}
    x = rng.normal(size=stages.DIM)
    e = stages.expectation(ctx, x)
    assert e.metadata["pred_err"] is not None and e.metadata["pred_err"] >= 0


def test_modulator_rules():
    ss = {"meaning_maker": ModuleState("meaning_maker", metadata={"meaning_score": 0.8}),
          "expectation": ModuleState("expectation", metadata={"pred_err": 0.1}),
          "qualia": ModuleState("qualia", metadata={"valence": 0.1, "arousal": 0.3})}
    c = CycleResult("c1", 0.0, ss, 0.1)
    mod = modulator.derive_modulation(c, {"soul": {"phi": 0.3}, "soma": {}})
    assert mod.recommendation == "executor" and mod.swap_threshold_delta == -0.02
    ss["expectation"].metadata["pred_err"] = 0.9
    mod2 = modulator.derive_modulation(c, {})
    assert mod2.recommendation == "analyst" and mod2.swap_threshold_delta == 0.03


def test_run_once_persists_and_publishes():
    payload = _loop.run_once()
    assert payload["status"] in ("ok", "partial")
    assert set(STAGES) <= set((payload.get("stage_states") or {}).keys())
    assert store.get_cycle(payload["cycle_id"]) is not None
    assert bus.latest("feedback.loop") is not None
    m = payload["modulation"]
    assert m["recommendation"] in ("analyst", "executor", "balanced")


def test_run_once_attaches_pattern_watch():
    """OW-P3: pattern_watch roda por ciclo e é persistido no payload.

    O resumo é observabilidade (nenhuma atuação); falha no analisador não
    pode quebrar o ciclo.
    """
    _loop._PATTERN_FAILURES.clear()
    _loop._PATTERN_CYCLES.clear()
    payload = _loop.run_once()
    pw = payload["pattern_watch"]
    assert pw["cycles"] > 0
    assert pw["stage_failures"] >= 0
    assert isinstance(pw["repetitive_patterns"], int)
    assert isinstance(pw["anomalies"], int)
    assert isinstance(pw["flagged"], bool)
    # ciclo sintético saudável não é marcado por repetição de falhas
    assert pw["flagged"] is False


def test_pattern_watch_flags_chronic_cycle_failures():
    """OW-P3: falha crônica de estágio é sinalizada pelo ring de ciclos."""
    from omni_coworker.integration_loop import stages

    _loop._PATTERN_FAILURES.clear()
    _loop._PATTERN_CYCLES.clear()
    original = stages.meaning_maker

    def boom(*a, **k):
        raise RuntimeError("chronic")

    stages.meaning_maker = boom
    try:
        last = None
        for _ in range(6):
            last = _loop.run_once()
    finally:
        stages.meaning_maker = original
    assert last is not None
    assert last["status"] in ("partial", "error")
    assert last["pattern_watch"]["flagged"] is True
    assert last["pattern_watch"]["anomalies"] >= 1


def test_loop_api(auth_client):
    c, token = auth_client
    headers = {"Authorization": f"Bearer {token}"}
    r = c.get("/loop/status", headers=headers)
    assert r.status_code == 200
    r = c.post("/loop/run", headers=headers)
    assert r.status_code == 200 and r.json()["cycle_id"].startswith("cyc-")
    cid = r.json()["cycle_id"]
    assert c.get(f"/loop/cycle/{cid}", headers=headers).status_code == 200
    assert c.get("/loop/modulation", headers=headers).status_code == 200


def test_modulator_attractor_and_smeta_event_triggered_routing(monkeypatch):
    monkeypatch.setattr(modulator, "_LOW_SMETA_STREAK", 0)
    ss = {"meaning_maker": ModuleState("meaning_maker", metadata={"meaning_score": 0.8}),
          "expectation": ModuleState("expectation", metadata={"pred_err": 0.1}),
          "qualia": ModuleState("qualia", metadata={"valence": 0.1, "arousal": 0.2})}
    c = CycleResult("c_cfc", 0.0, ss, 0.1)
    # 1) High attractor_score -> immediate verify routing to analyst (flat and per-model)
    mod_att = modulator.derive_modulation(c, {"attractor": {"attractor_score": 0.42}})
    assert mod_att.recommendation == "analyst"
    assert mod_att.prompt_suffix == "[regime:verify]"
    mod_pm = modulator.derive_modulation(
        c,
        {"attractor": {"google/gemma-4-26B": {"attractor_score": 0.21},
                       "google/gemma-4-E4B": {"attractor_score": 0.40}}},
    )
    assert mod_pm.recommendation == "analyst"
    assert mod_pm.prompt_suffix == "[regime:verify]"

    # 2) Low s_meta requires 3 consecutive cycles (DETC hysteresis)
    monkeypatch.setattr(modulator, "_LOW_SMETA_STREAK", 0)
    m1 = modulator.derive_modulation(c, {"metastability": {"s_meta": 0.01}})
    m2 = modulator.derive_modulation(c, {"metastability": {"s_meta": 0.01}})
    assert m1.recommendation == "executor" and m2.recommendation == "executor"
    m3 = modulator.derive_modulation(c, {"metastability": {"s_meta": 0.01}})
    assert m3.recommendation == "analyst" and m3.prompt_suffix == "[regime:verify]"

    # 3) gpu_state='critical' on executor applies gpu_throttle suffix without analyst routing
    monkeypatch.setattr(modulator, "_LOW_SMETA_STREAK", 0)
    mg = modulator.derive_modulation(c, {"homeostasis": {"gpu_state": "critical"}})
    assert mg.recommendation == "executor"
    assert mg.prompt_suffix == "[regime:execute:gpu_throttle]"
