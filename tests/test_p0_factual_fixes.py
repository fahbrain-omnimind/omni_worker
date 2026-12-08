"""P0 factual-fix regression contracts (2026-12-08 audit)."""

from __future__ import annotations

import time

import numpy as np
import pytest


def test_feedback_facade_reexports_consumer_latest_modulation(tmp_path, monkeypatch):
    """scheduler's integration_loop.feedback import path must be a real module."""
    monkeypatch.setenv("OMNI_STATE_DIR", str(tmp_path))
    from omni_coworker.integration_loop import consumer, feedback

    assert feedback.latest_modulation is consumer.latest_modulation
    payload = {"ts": time.time(), "cycle_id": "cyc-feedback-p0",
               "recommendation": "executor"}
    consumer.write_modulation(payload)
    assert feedback.latest_modulation()["cycle_id"] == "cyc-feedback-p0"


def test_scheduler_coupling_snapshot_uses_feedback_facade(tmp_path, monkeypatch):
    monkeypatch.setenv("OMNI_STATE_DIR", str(tmp_path))
    from omni_coworker.integration_loop.consumer import write_modulation
    from omni_coworker.kernel_daemon.scheduler import _build_coupling_snapshot

    write_modulation({"ts": time.time(), "cycle_id": "cyc-scheduler-p0",
                      "recommendation": "executor", "swap_threshold_delta": -0.02,
                      "prompt_suffix": "[regime:execute]"})
    snap = _build_coupling_snapshot({}, time.time())
    assert snap["modulation"]["recommendation"] == "executor"
    assert snap["modulation"]["swap_threshold_delta"] == -0.02


def test_phi_meta_pairwise_mi_binary_series_exact():
    from omni_coworker.kernel_daemon.phi_meta import _pairwise_mi

    identical_a = [True, False, True, False]
    identical_b = [True, False, True, False]
    independent = [True, True, False, False]
    assert _pairwise_mi(identical_a, identical_b) == pytest.approx(1.0)
    assert _pairwise_mi(identical_a, independent) == pytest.approx(0.0, abs=1e-12)


def test_phi_meta_integration_uses_pair_joint_entropy_not_system_entropy():
    """Correlated pair must retain MI even when a third independent flag raises H(system)."""
    from omni_coworker.kernel_daemon import phi_meta

    phi_meta._reset()
    try:
        out = None
        for i in range(8):
            phase = i % 4
            affect_present = phase in (0, 2)
            mesh_active = phase in (0, 1)
            bundle = {
                "models": {},
                "affect": ({"analyst": {"x": 1}, "executor": {"x": 1}}
                           if affect_present else {}),
                "soma": {"cpu_percent": 10},
                "soul": {"phi": 0.0},
                "homeostasis": {"state": "critical"},
                "mesh_topics": ["kernel.cycle"] if mesh_active else [],
            }
            out = phi_meta.update(bundle)
        # Only affect_analyst/affect_executor are correlated (MI=1); all other
        # pairs are independent or constant, so mean over C(8,2)=28 pairs is 1/28.
        assert out["integration"] == pytest.approx(round(1.0 / 28.0, 4))
    finally:
        phi_meta._reset()


def _homeostasis_soma(cpu=10, ram=30, disk=20, vram_used=21.5, vram_total=23):
    return {"cpu_percent": cpu, "ram_percent": ram,
            "disk": {"percent": disk},
            "gpu": {"gpus": [{"vram_used_gb": vram_used,
                              "vram_total_gb": vram_total}]}}


def _assert_gpu_throttle_contract(out):
    gpu_throttle = out["gpu_throttle"]
    assert gpu_throttle["recommended"] is True
    assert gpu_throttle["recommendation"] == "reduce_gpu_executor_load"
    assert gpu_throttle["actual"] is False
    assert gpu_throttle["actuator"] == "swap_scheduler"
    assert out["throttle_actual"] is False
    assert out["throttle_recommendation"] is False


def test_homeostasis_gpu_throttle_fallback_branch():
    from omni_coworker.kernel_daemon.homeostasis import HomeostaticController

    out = HomeostaticController().regulate(_homeostasis_soma())
    assert out["compute_backend"] == "python_fallback"
    assert out["gpu_state"] == "critical"
    _assert_gpu_throttle_contract(out)


def test_homeostasis_gpu_throttle_rust_branch(monkeypatch):
    pytest.importorskip("omnimind_kernel_compute")
    import omnimind_kernel_compute as kc

    from omni_coworker.kernel_daemon.homeostasis import HomeostaticController

    monkeypatch.setattr(
        kc,
        "compute_homeostasis",
        lambda metrics: {"host_state": "optimal", "gpu_state": "critical"},
        raising=False,
    )
    out = HomeostaticController().regulate(_homeostasis_soma())
    assert out["compute_backend"] == "rust"
    assert out["state"] == "optimal"
    assert out["gpu_state"] == "critical"
    _assert_gpu_throttle_contract(out)


def test_qualia_projection_frozen_across_cycle_rngs():
    from omni_coworker.integration_loop import stages

    bundle = {
        "affect": {"analyst": {"attention_entropy_mean": 1.9,
                               "hidden_norm_mean": 70.0},
                   "executor": {"attention_entropy_mean": 2.1}},
        "soul": {"phi": 0.27, "psi": 0.82, "sigma": 0.30, "epsilon": 0.6},
    }
    x = np.linspace(-0.5, 0.5, stages.DIM)
    ctx1 = {"bundle": bundle, "rng": np.random.default_rng(1)}
    ctx2 = {"bundle": bundle, "rng": np.random.default_rng(999999)}
    q1 = stages.qualia(ctx1, x)
    q2 = stages.qualia(ctx2, x)
    assert q1.embedding == q2.embedding
    assert q1.metadata["projection_seed"] == stages.QUALIA_PROJECTION_SEED
    assert q1.metadata["projection_version"] == stages.QUALIA_PROJECTION_VERSION
    assert q1.metadata["projection_sha256"] == stages.QUALIA_PROJECTION_SHA256


def test_body_vector_metadata_contract():
    from omni_coworker.agency import body_vector

    bv = body_vector.current_body_vector({})
    for key in ("axis_family", "sector_map_version", "units", "scale",
                "producer", "contract_version"):
        assert key in bv
    assert bv["axis_family"] == body_vector.DODECATIAD_AXIS_FAMILY
    assert bv["sector_map_version"] == body_vector.TRANSCENDENT_SECTOR_MAP_VERSION
    assert bv["producer"] == body_vector.BODY_VECTOR_PRODUCER
    assert isinstance(bv["units"], dict) and bv["units"]

    td = bv["dodecatiad"]
    for key in ("axis_family", "sector_map_version", "sector_map", "units",
                "scale", "producer"):
        assert key in td
    assert td["axis_family"] == body_vector.DODECATIAD_AXIS_FAMILY
    assert td["sector_map_version"] == body_vector.TRANSCENDENT_SECTOR_MAP_VERSION
    assert tuple(td["sector_map"]) == body_vector.TRANSCENDENT_SECTOR_MAP_V1


def test_body_vector_rust_house_order_matches_contract():
    pytest.importorskip("omnimind_kernel_compute")
    from omni_coworker.agency import body_vector

    td = body_vector.current_body_vector({})["dodecatiad"]
    assert tuple((td.get("houses") or {}).keys()) == body_vector.TRANSCENDENT_SECTOR_MAP_V1
    assert td["producer"] == body_vector.RUST_DODECATIAD_PRODUCER
