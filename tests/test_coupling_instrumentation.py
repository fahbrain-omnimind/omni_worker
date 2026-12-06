"""Unit tests for coupling snapshot instrumentation, attractor scale normalization,
DETC telemetry fields, and GGUF per-record attention_entropy_last.
"""
from __future__ import annotations

from collections import deque

from omni_coworker.activation_beta.attractor import _model_features
from omni_coworker.integration_loop.modulator import derive_modulation
from omni_coworker.integration_loop.schema import CycleResult, ModuleState
from omni_coworker.kernel_daemon.scheduler import _build_coupling_snapshot


def test_attractor_scale_normalized_prevents_high_norm_ceiling():
    """Models with high layer norms (~120, e.g. E4B) and ~10 norm drift should not peg at 0.4."""
    w: deque = deque(maxlen=32)
    for i in range(8):
        val = 120.0 + (10.0 if i % 2 else 0.0)
        w.append({
            "layers": [{"norm": val}, {"norm": val + 2.0}],
            "attention_entropy_last": 2.5,
        })
    feat = _model_features(w)
    assert feat is not None
    assert feat["drift_scale"] > 25.0
    assert feat["attractor_score"] < 0.25
    assert feat["entropy_collapse"] == 0.0


def test_attractor_preserves_floor_scale_for_low_norm_models():
    w: deque = deque(maxlen=32)
    for i in range(6):
        val = 10.0 + (10.0 if i % 2 else 0.0)
        w.append({"layers": [{"norm": val}]})
    feat = _model_features(w)
    assert feat is not None
    assert feat["drift_scale"] == 10.0
    assert feat["attractor_score"] == 0.4


def test_modulator_exposes_detc_telemetry_fields():
    cyc = CycleResult(
        cycle_id="c1",
        ts=1000.0,
        duration_s=0.1,
        stage_states={
            "meaning_maker": ModuleState(module_name="meaning_maker", metadata={"meaning_score": 0.75}),
            "expectation": ModuleState(module_name="expectation", metadata={"pred_err": 0.1}),
            "qualia": ModuleState(module_name="qualia", metadata={"valence": 0.5, "arousal": 0.2}),
        },
    )
    bundle = {
        "soma": {"cpu_percent": 15.0, "ram_percent": 30.0},
        "homeostasis": {"gpu_state": "critical"},
        "attractor": {"m1": {"attractor_score": 0.15}},
        "metastability": {"s_meta": 0.08},
    }
    mod = derive_modulation(cyc, bundle)
    assert mod.recommendation == "executor"
    assert mod.prompt_suffix == "[regime:execute:gpu_throttle]"
    assert mod.verify_trigger is False
    assert mod.verify_reason == ""
    assert mod.max_attractor_score == 0.15

    bundle_high = {**bundle, "attractor": {"m1": {"attractor_score": 0.42}}}
    mod2 = derive_modulation(cyc, bundle_high)
    assert mod2.verify_trigger is True
    assert mod2.verify_reason == "attractor"
    assert mod2.prompt_suffix == "[regime:verify]"
    assert mod2.max_attractor_score == 0.42


def test_build_coupling_snapshot_structure(monkeypatch):
    monkeypatch.setattr(
        "omni_coworker.kernel_hooks.host_state.build_host_state",
        lambda soma, affect, bundle: {
            "vagus_gpu_throttle": 0.85,
            "vagus_sedative_modulator": 0.0,
        },
    )
    bundle = {
        "soma": {"gpu_vram_used_gb": 18.0, "gpu_vram_total_gb": 22.5, "gpu_temp_c": 68.0, "cpu_percent": 20.0, "ram_percent": 40.0},
        "homeostasis": {"state": "optimal", "host_state": "optimal", "gpu_state": "warning", "gpu_pressure": True, "action": "monitor"},
        "attractor": {"e4b": {"attractor_score": 0.18, "entropy_collapse": 0.05, "norm_drift_mean": 9.2}},
        "metastability": {"s_meta": 0.05},
        "affect": {"analyst": {"attention_entropy_mean": 2.4, "entropy_source": "layer_norm_spectrum"}},
        "modulation": {"recommendation": "executor", "swap_threshold_delta": 0.05, "prompt_suffix": "[regime:execute]", "verify_trigger": False, "verify_reason": "", "low_smeta_streak": 0},
    }
    snap = _build_coupling_snapshot(bundle, 12345.0)
    assert snap["ts"] == 12345.0
    assert snap["soma"]["vram_ratio"] == 0.8
    assert snap["vagus"]["vagus_gpu_throttle"] == 0.85
    assert snap["saturation"]["attractor_ceiling"] is False
    assert snap["saturation"]["s_meta_low"] is False
    assert snap["saturation"]["vagus_gpu_saturated"] is False
    assert snap["saturation"]["entropy_missing"] is False
