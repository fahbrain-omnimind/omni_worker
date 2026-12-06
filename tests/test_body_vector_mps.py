"""Hermetic tests for agency.body_vector._per_model_mps live merge."""

from __future__ import annotations

from omni_coworker.agency import body_vector


def test_per_model_mps_prefers_newer_live_brain_activation(monkeypatch):
    monkeypatch.setattr(
        body_vector,
        "_tail_lines",
        lambda n=300: [
            {
                "model": "google/gemma-4-26B",
                "ts": "2026-12-05T23:32:54+00:00",
                "mps_layer": {"chi_eff_mean": 15.0, "pr_traj": 4.5},
            }
        ],
    )
    monkeypatch.setattr(
        body_vector,
        "_live_brain_activations",
        lambda: [
            {
                "model": "google/gemma-4-26B",
                "ts": "2026-12-06T14:59:52+00:00",
                "mps_layer": {"chi_eff_mean": 15.77, "pr_traj": 4.97},
            }
        ],
    )
    res = body_vector._per_model_mps()
    assert res["google/gemma-4-26B"]["ts"] == "2026-12-06T14:59:52+00:00"
    assert res["google/gemma-4-26B"]["chi_eff_mean"] == 15.77
