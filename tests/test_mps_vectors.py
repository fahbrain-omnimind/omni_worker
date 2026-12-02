"""Tests for soul.mps_vectors sanitized npz exposure."""

from __future__ import annotations

import numpy as np

from omni_coworker.soul import mps_vectors as mv


def _write_npz(tmp_path, name="vec.npz", kind="vectors"):
    if kind == "vectors":
        rng = np.random.default_rng(0)
        vecs = rng.normal(size=(6, 32)).astype(np.float16)
        np.savez(tmp_path / name, vectors=vecs, model="m", ts="t",
                 run_id="", turn="", task="")
    else:
        rng = np.random.default_rng(0)
        traj = rng.normal(size=(4, 6, 32)).astype(np.float16)
        np.savez(tmp_path / name, traj=traj, steps=np.arange(4),
                 n_tokens=32, model="m", ts="t", run_id="", turn="", task="")
    return tmp_path / name


def test_summarize_vectors_metrics(tmp_path, monkeypatch):
    f = _write_npz(tmp_path)
    out = mv.summarize_vectors(f)
    assert out["status"] == "ok"
    assert out["shape"] == [6, 32]
    assert out["n_layers"] == 6 and out["hidden"] == 32
    assert out["norm_mean"] is not None and out["norm_mean"] > 0
    assert -1.0 <= (out["adjacent_cos_mean"] or 0) <= 1.0
    assert -1.0 <= (out["endpoint_cos"] or 0) <= 1.0
    assert out["eff_rank"] is not None and 0 < out["eff_rank"] <= 6
    assert out["eff_rank_ratio"] is not None
    # no raw tensors leak into the summary
    assert "vectors" not in out and "traj" not in out


def test_summarize_steps_metrics(tmp_path):
    f = _write_npz(tmp_path, name="step.npz", kind="steps")
    out = mv.summarize_steps(f)
    assert out["status"] == "ok"
    assert out["n_steps"] == 4
    assert out["speed_mean"] is not None and out["speed_mean"] > 0
    assert out["path_length"] is not None and out["path_length"] > 0
    assert out["drift_ratio"] is not None and 0 <= out["drift_ratio"] <= 1.0
    assert -1.0 <= (out["endpoint_cos"] or 0) <= 1.0


def test_degenerate_inputs(tmp_path):
    bad = tmp_path / "bad.npz"
    np.savez(bad, vectors=np.zeros((2, 8), dtype=np.float16), model="m")
    out = mv.summarize_vectors(bad)
    # zero vectors → cosine None-safe, norms 0, status still ok or degenerate
    assert out["status"] in ("ok", "degenerate")
    one = tmp_path / "one.npz"
    np.savez(one, vectors=np.zeros((1, 8), dtype=np.float16), model="m")
    assert mv.summarize_vectors(one)["status"] == "degenerate"


def test_missing_dir_returns_empty(tmp_path, monkeypatch):
    monkeypatch.setenv("OMNI_STATE_DIR", str(tmp_path / "nonexistent"))
    assert mv.list_vectors(4) == []
    assert mv.list_steps(4) == []
    assert mv.manifest_status()["status"] == "absent"
