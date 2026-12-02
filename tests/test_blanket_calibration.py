"""Regression tests for psychoanalysis.blanket_calibration (audit 2026-12-02).

Covers: event loading, gap-based segmentation, BE→LE TPM reindexing,
weighted TV alpha scoring, node degeneracy diagnostics, and the full
calibrate() path on a synthetic sqlite db (use_pyphi=False).
"""

from __future__ import annotations

import json
import sqlite3

import numpy as np

from omni_coworker.psychoanalysis import blanket_calibration as bc
from omni_coworker.psychoanalysis.worker_blanket_empirical import (
    estimate_joint_tpm,
)


def _mk_db(path, events):
    db = sqlite3.connect(str(path))
    db.execute(
        "CREATE TABLE events(ts REAL NOT NULL, topic TEXT NOT NULL, payload_json TEXT NOT NULL)"
    )
    for ts, state, alpha in events:
        payload = json.dumps(
            {"state": state, "alpha": alpha, "big_phi_iit3": 0.5, "label": "[EXP]"}
        )
        db.execute(
            "INSERT INTO events VALUES (?,?,?)", (ts, "kernel.phi_iit", payload)
        )
    db.commit()
    db.close()
    return str(path)


def _synthetic_events(n=120, seed=0, gap_at=None):
    rng = np.random.default_rng(seed)
    events = []
    state = [1, 1, 0, 1]
    t = 1000.0
    for i in range(n):
        if gap_at is not None and i == gap_at:
            t += 1000.0  # daemon restart gap
        # weakly persistent chain so transitions exist
        for j in range(4):
            if rng.random() < 0.15:
                state[j] ^= 1
        events.append((t, list(state), 0.54))
        t += 13.0
    return events


def test_load_iit_events_filters_bad_rows(tmp_path):
    events = _synthetic_events(10)
    db = _mk_db(tmp_path / "w.sqlite", events)
    # inject malformed + wrong-length rows
    conn = sqlite3.connect(db)
    conn.execute(
        "INSERT INTO events VALUES (?,?,?)",
        (9999.0, "kernel.phi_iit", "{bad json"),
    )
    conn.execute(
        "INSERT INTO events VALUES (?,?,?)",
        (9999.1, "kernel.phi_iit", json.dumps({"state": [1, 0], "alpha": 0.5})),
    )
    conn.execute(
        "INSERT INTO events VALUES (?,?,?)",
        (9999.2, "kernel.phi_iit", json.dumps({"state": [2, 0, 1, 1], "alpha": 0.5})),
    )
    conn.commit()
    conn.close()
    loaded = bc.load_iit_events(db)
    assert len(loaded) == 10
    assert all(len(e["state"]) == 4 for e in loaded)


def test_split_segments_on_gap(tmp_path):
    events = _synthetic_events(20, gap_at=10)
    segs = bc.split_segments(
        [{"ts": t, "state": s, "alpha": a} for t, s, a in events]
    )
    assert len(segs) == 2
    assert sum(len(s) for s in segs) == 20


def test_events_to_bitseqs_shape(tmp_path):
    events = _synthetic_events(8)
    segs = bc.split_segments(
        [{"ts": t, "state": s, "alpha": a} for t, s, a in events]
    )
    bitseqs = bc.events_to_bitseqs(segs)
    assert len(bitseqs) == 1
    assert bitseqs[0].shape == (8, 4)
    assert set(np.unique(bitseqs[0])).issubset({0, 1})


def test_bitreverse_perm_involution():
    perm = bc._bitreverse_perm(4)
    assert np.array_equal(perm[perm], np.arange(16))
    # node0 (Z) maps BE MSB -> LE bit0
    assert perm[0b1000] == 0b0001


def test_reindex_tpm_le_stationary_invariant():
    """Reindexing must preserve the stationary distribution."""
    rng = np.random.default_rng(1)
    joint_be = rng.random((16, 16)) + 0.05
    joint_be /= joint_be.sum(axis=1, keepdims=True)
    joint_le = bc.reindex_tpm_le(joint_be, 4)
    # joint_le must also be row-stochastic
    assert np.allclose(joint_le.sum(axis=1), 1.0)
    pi_be = bc.stationary_distribution(joint_be)
    pi_le = bc.stationary_distribution(joint_le)
    perm = bc._bitreverse_perm(4)
    assert np.allclose(pi_le, pi_be[perm], atol=1e-6)


def test_node_diagnostics_exposes_degeneracy():
    """A TPM where M is always 1 must show M flip_rate ~ 0 while other
    nodes flip every step."""
    a = np.array([1, 1, 0, 1])
    b = np.array([0, 1, 1, 0])  # only M stays 1; Z,R,T flip
    seq = np.empty((201, 4), dtype=np.int64)
    seq[0::2] = a
    seq[1::2] = b
    joint, _ = estimate_joint_tpm([seq], bc.NODE_ORDER, dirichlet_eps=0.05)
    diag = bc.node_diagnostics(joint, 4)
    assert diag["nodes"]["M"]["flip_rate"] < 0.05
    assert diag["stationary"]["M"] > 0.95
    assert diag["nodes"]["Z"]["flip_rate"] > 0.5


def test_calibrate_end_to_end_synthetic(tmp_path):
    events = _synthetic_events(160, seed=3)
    db = _mk_db(tmp_path / "w.sqlite", events)
    report = bc.calibrate(db_path=db, use_pyphi=False, alpha_grid=[0.54], k=30)
    assert report["label"] == "[EXP]"
    assert report["tpm_source"] == "empirical_worker_iit"
    assert report["n_transitions"] > 100
    assert report["best_alpha"] == 0.54
    assert 0.0 <= report["best_tv"] <= 1.0
    phi = report["phi_empirical_last_state"]
    assert phi["tpm_source"] == "empirical_worker_iit"
    assert phi["reason"] == "pyphi_unavailable"
    assert phi["phi"] is None


def test_calibrate_empty_db(tmp_path):
    db = _mk_db(tmp_path / "empty.sqlite", [])
    report = bc.calibrate(db_path=db, use_pyphi=False)
    assert "error" in report
