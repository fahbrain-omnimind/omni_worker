"""Regression tests for psychoanalysis.service_blanket (audit 2026-12-02).

Synthetic kernel.cycle/feedback.loop/soul.dodeca fixtures; asserts node
extraction, per-node-subset masking, forward-fill of dodeca only, and
the compute_service_phi contract (use_pyphi=False).
"""

from __future__ import annotations

import json
import sqlite3

import numpy as np

from omni_coworker.psychoanalysis import service_blanket as sv


def _mk_db(path, n_cycles=50, seed=0, with_affect=True):
    rng = np.random.default_rng(seed)
    db = sqlite3.connect(str(path))
    db.execute(
        "CREATE TABLE events(ts REAL NOT NULL, topic TEXT NOT NULL, payload_json TEXT NOT NULL)"
    )
    t = 1000.0
    for i in range(n_cycles):
        t += 60.0
        cycle = {"cycle_id": i}
        if with_affect:
            cycle["affect"] = {
                "analyst": {
                    "status": "ok",
                    "n_activations": 8,
                    "attention_entropy_mean": float(rng.uniform(1, 4)),
                    "hidden_norm_mean": float(rng.uniform(50, 200)),
                },
                "executor": {
                    "status": "ok",
                    "n_activations": 8,
                    "attention_entropy_mean": float(rng.uniform(1, 4)),
                    "hidden_norm_mean": float(rng.uniform(50, 200)),
                },
            }
        db.execute("INSERT INTO events VALUES (?,?,?)", (t, "kernel.cycle", json.dumps(cycle)))
        db.execute(
            "INSERT INTO events VALUES (?,?,?)",
            (
                t,
                "feedback.loop",
                json.dumps(
                    {
                        "pred_err": float(rng.uniform(0, 0.3)),
                        "meaning_score": 0.7,
                        "qualia_arousal": float(rng.uniform(0, 1)),
                    }
                ),
            ),
        )
        if i % 10 == 0:
            db.execute(
                "INSERT INTO events VALUES (?,?,?)",
                (
                    t,
                    "soul.dodeca",
                    json.dumps(
                        {
                            "houses": {
                                f"S{j:02d}": {"axis": "x", "value": float(rng.uniform(-1, 1))}
                                for j in range(1, 16)
                            }
                        }
                    ),
                ),
            )
    db.commit()
    db.close()
    return str(path)


def test_extract_service_series(tmp_path):
    db = _mk_db(tmp_path / "w.sqlite", n_cycles=30)
    cycles, series, _valid = sv.extract_service_series(db)
    assert len(cycles) == 30
    for n in sv.SERVICE_NODES:
        assert len(series[n]) == 30
    # dodeca published every 10 cycles → forward-filled → all finite
    assert all(np.isfinite(v) for v in series["dodeca_energy"])


def test_no_affect_excludes_cycles(tmp_path):
    db = _mk_db(tmp_path / "w.sqlite", n_cycles=30, with_affect=False)
    bitseqs, _th, meta = sv.build_service_bitseqs(db, nodes=sv.SERVICE_PHI_NODES)
    assert bitseqs == []
    assert "error" in meta


def test_build_service_bitseqs_contract(tmp_path):
    db = _mk_db(tmp_path / "w.sqlite", n_cycles=60, seed=1)
    bitseqs, _thresholds, meta = sv.build_service_bitseqs(db, nodes=sv.SERVICE_PHI_NODES)
    assert len(bitseqs) == 1
    bits = bitseqs[0]
    assert bits.shape[1] == len(sv.SERVICE_PHI_NODES)
    assert set(np.unique(bits)).issubset({0, 1})
    assert meta["n_cycles"] == 60


def test_compute_service_phi_contract(tmp_path):
    db = _mk_db(tmp_path / "w.sqlite", n_cycles=80, seed=2)
    report = sv.compute_service_phi(db_path=db, use_pyphi=False)
    assert report["label"] == "[EXP]"
    assert report["tpm_source"] == "empirical_service"
    assert report["nodes"] == sv.SERVICE_PHI_NODES
    phi = report["phi"]
    assert phi["reason"] == "pyphi_unavailable"
    assert phi["tpm_source"] == "empirical_service"
    assert report["tpm_meta"]["n_transitions"] == report["cycles_meta"]["n_cycles"] - 1
