"""Hermetic tests for physical GPU wear (Arrhenius + Rainflow) and its coupling."""
from __future__ import annotations

from omni_coworker.integration_loop.modulator import derive_modulation
from omni_coworker.integration_loop.schema import CycleResult, ModuleState
from omni_coworker.kernel_daemon import regime
from omni_coworker.kernel_daemon.scheduler import _build_coupling_snapshot
from omni_coworker.psychoanalysis.plasticity_resource import (
    ResourceLane,
    ResourcePosture,
    assess_worker_bundle,
)
from omni_coworker.soma.gpu_wear import WEAR_FLOOR, GpuWearTracker


def test_cool_gpu_full_vram_stays_green_no_wear(tmp_path):
    tr = GpuWearTracker(state_path=tmp_path / "wear.json")
    t = 1000.0
    out = {}
    for _ in range(10):
        out = tr.step({"temp_c": 42.0, "vram_used_gb": 22.0, "vram_total_gb": 23.0}, t)
        t += 60.0
    assert out["cumulative_wear"] == WEAR_FLOOR
    assert out["wear_increment"] == 0.0
    assert out["gate"]["state"] == "green"
    assert out["gate"]["pressure"] == 0.0


def test_hot_gpu_accumulates_wear_and_cools_with_annealing(tmp_path):
    tr = GpuWearTracker(state_path=tmp_path / "wear.json")
    t = 1000.0
    for _ in range(30):
        hot = tr.step({"temp_c": 78.0, "vram_used_gb": 10.0, "vram_total_gb": 23.0}, t)
        t += 60.0
    peak_wear = hot["cumulative_wear"]
    assert peak_wear > WEAR_FLOOR
    assert hot["thermal_duty_1h"] == 1.0
    assert hot["gate"]["state"] in {"yellow", "red"}

    for _ in range(15):
        cool = tr.step({"temp_c": 40.0}, t)
        t += 60.0
    assert cool["wear_recovery"] > 0.0
    assert cool["cumulative_wear"] < peak_wear


def test_rainflow_gap_reset_prevents_spurious_shock(tmp_path):
    tr = GpuWearTracker(state_path=tmp_path / "wear.json")
    tr.step({"temp_c": 35.0}, 1000.0)
    tr.step({"temp_c": 80.0}, 1060.0)
    # 10-minute gap resets open reversals before cooling sample arrives
    out = tr.step({"temp_c": 35.0}, 1660.0)
    assert out["gap_s"] == 600.0
    assert out["rainflow"]["cycles_total"] == 0
    assert out["shock_cycles_1h"] == 0


def test_rainflow_counts_real_continuous_shock_and_gate_hysteresis(tmp_path):
    tr = GpuWearTracker(state_path=tmp_path / "wear.json")
    t = 1000.0
    # 3 real thermal shocks (>= 20 C amplitude) without gaps
    for _ in range(3):
        for temp in (40.0, 72.0, 40.0, 75.0):
            out = tr.step({"temp_c": temp}, t)
            t += 60.0
    assert out["rainflow"]["cycles_total"] >= 3
    assert out["shock_cycles_1h"] >= 3
    assert out["gate"]["state"] == "red"

    # Needs 10 consecutive cool cycles with cohesion >= 0.55 to exit red
    for i in range(9):
        step_out = tr.step({"temp_c": 38.0}, t)
        t += 60.0
        assert step_out["gate"]["state"] == "red", f"exited red early at cycle {i}"
    # After enough cool cycles beyond 1h window or low shock, gate can exit red
    t += 3700.0
    for _ in range(10):
        step_out = tr.step({"temp_c": 38.0}, t)
        t += 60.0
    assert step_out["gate"]["state"] != "red"


def test_persistence_roundtrip(tmp_path):
    p = tmp_path / "wear.json"
    tr1 = GpuWearTracker(state_path=p)
    tr1.step({"temp_c": 76.0}, 1000.0)
    out1 = tr1.step({"temp_c": 76.0}, 1060.0)

    tr2 = GpuWearTracker(state_path=p)
    assert abs(tr2.cumulative_wear - out1["cumulative_wear"]) < 1e-6
    assert tr2.last_ts == 1060.0


def test_wear_coupling_plasticity_modulator_regime_and_snapshot(monkeypatch):
    monkeypatch.setattr(
        "omni_coworker.kernel_hooks.host_state.build_host_state",
        lambda soma, affect, bundle: {"vagus_gpu_throttle": 1.0, "vagus_sedative_modulator": 0.0},
    )
    wear_payload = {
        "model": "gpu_wear_v1_arrhenius_empirical",
        "cumulative_wear": 0.072,
        "thermal_memory": 0.45,
        "cohesion": 0.42,
        "cohesion_regime": "red",
        "acc_rate_norm_1h": 1.01,
        "thermal_duty_1h": 0.95,
        "shock_cycles_1h": 2,
        "excursion": True,
        "gate": {"state": "red", "pressure": 1.0, "reason": "cohesion<0.50", "hyst_streak": 0},
        "gap_s": 0.0,
    }
    bundle = {
        "ts": 5000.0,
        "soma": {"gpu_vram_used_gb": 10.0, "gpu_vram_total_gb": 23.0, "gpu_temp_c": 78.0, "cpu_percent": 15.0, "ram_percent": 25.0},
        "homeostasis": {"state": "optimal", "host_state": "optimal", "gpu_state": "optimal", "gpu_pressure": False, "action": "monitor"},
        "attractor": {"e4b": {"attractor_score": 0.14}},
        "metastability": {"s_meta": 0.08},
        "gpu_wear": wear_payload,
    }

    # 1. Plasticity resource lane
    assessments = assess_worker_bundle(bundle)
    wear_lane = [a for a in assessments if a.lane == ResourceLane.GPU_WEAR]
    assert len(wear_lane) == 1
    assert wear_lane[0].posture == ResourcePosture.HOLD_BOUNDARY

    # 2. Modulator wear_throttle suffix
    cyc = CycleResult(
        cycle_id="c-wear",
        ts=5000.0,
        duration_s=0.1,
        stage_states={
            "meaning_maker": ModuleState(module_name="meaning_maker", metadata={"meaning_score": 0.8}),
            "expectation": ModuleState(module_name="expectation", metadata={"pred_err": 0.1}),
            "qualia": ModuleState(module_name="qualia", metadata={"valence": 0.5, "arousal": 0.2}),
        },
    )
    mod = derive_modulation(cyc, bundle)
    assert mod.recommendation == "executor"
    assert mod.prompt_suffix == "[regime:execute:wear_throttle]"
    assert mod.swap_threshold_delta >= 0.03  # -0.02 base + 0.05 hold_boundary

    # 3. Regime Page-Hinkley feed
    regime._reset()
    reg = regime.cycle(bundle)
    assert "wear_rate_norm" in reg["tracked"]

    # 4. Coupling snapshot wear block + saturation flag
    snap = _build_coupling_snapshot(bundle, 5000.0)
    assert snap["wear"]["gate"]["state"] == "red"
    assert snap["saturation"]["wear_gate_active"] is True
