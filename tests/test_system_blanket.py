"""Regression tests for psychoanalysis.system_blanket (audit 2026-12-02).

Synthetic sqlite fixtures mirror the kernel.soma / kernel.metastability /
kernel.workspace / kernel.cycle event schema; asserts node extraction,
alignment, quantile binarization, and the compute_system_phi contract
(use_pyphi=False path — no PyPhi dependency in CI).
"""

from __future__ import annotations

import json
import sqlite3

import numpy as np

from omni_coworker.psychoanalysis import system_blanket as sb


def _mk_db(path, n_cycles=40, seed=0):
    rng = np.random.default_rng(seed)
    db = sqlite3.connect(str(path))
    db.execute(
        "CREATE TABLE events(ts REAL NOT NULL, topic TEXT NOT NULL, payload_json TEXT NOT NULL)"
    )
    t = 1000.0
    for i in range(n_cycles):
        t += 60.0
        db.execute(
            "INSERT INTO events VALUES (?,?,?)",
            (t, "kernel.cycle", json.dumps({"cycle_id": i})),
        )
        db.execute(
            "INSERT INTO events VALUES (?,?,?)",
            (
                t,
                "kernel.soma",
                json.dumps(
                    {
                        "cpu_percent": float(rng.uniform(5, 95)),
                        "ram_percent": float(rng.uniform(5, 95)),
                        "disk_percent": float(rng.uniform(5, 95)),
                        "gpu_vram_used_gb": float(rng.uniform(1, 40)),
                        "gpu_vram_total_gb": 42.95,
                        "gpu_temp_c": float(rng.uniform(30, 80)),
                    }
                ),
            ),
        )
        db.execute(
            "INSERT INTO events VALUES (?,?,?)",
            (
                t,
                "kernel.metastability",
                json.dumps(
                    {
                        "coherence_now": float(rng.uniform(0, 1)),
                        "m_t": {"pressure_load": float(rng.uniform(0, 1))},
                    }
                ),
            ),
        )
        db.execute(
            "INSERT INTO events VALUES (?,?,?)",
            (
                t,
                "kernel.workspace",
                json.dumps({"synergy_proxy": float(rng.uniform(-1, 1))}),
            ),
        )
    db.commit()
    db.close()
    return str(path)


def test_extract_node_series_alignment(tmp_path):
    db = _mk_db(tmp_path / "w.sqlite", n_cycles=30)
    cycles, series, valid = sb.extract_node_series(db)
    assert len(cycles) == 30
    assert all(len(series[n]) == 30 for n in sb.SYSTEM_NODES)
    assert sum(valid) == 30
    # vram is a fraction in [0,1]
    assert all(0 <= v <= 1 for v in series["hw_vram"])


def test_build_system_bitseqs_contract(tmp_path):
    db = _mk_db(tmp_path / "w.sqlite", n_cycles=40)
    bitseqs, thresholds, _meta = sb.build_system_bitseqs(db)
    assert len(bitseqs) == 1
    bits = bitseqs[0]
    assert bits.shape == (40, len(sb.SYSTEM_NODES))
    assert set(np.unique(bits)).issubset({0, 1})
    assert set(thresholds) == set(sb.SYSTEM_NODES)
    # random uniform data → roughly balanced bits
    assert 0.2 < bits.mean() < 0.8


def test_build_system_bitseqs_node_subset(tmp_path):
    db = _mk_db(tmp_path / "w.sqlite", n_cycles=30)
    bitseqs, thresholds, _meta = sb.build_system_bitseqs(db, nodes=sb.SYSTEM_PHI_NODES)
    assert bitseqs[0].shape == (30, len(sb.SYSTEM_PHI_NODES))
    assert set(thresholds) == set(sb.SYSTEM_PHI_NODES)


def test_compute_system_phi_contract(tmp_path):
    db = _mk_db(tmp_path / "w.sqlite", n_cycles=60, seed=1)
    report = sb.compute_system_phi(db_path=db, use_pyphi=False)
    assert report["label"] == "[EXP]"
    assert report["tpm_source"] == "empirical_system"
    assert report["nodes"] == sb.SYSTEM_PHI_NODES
    phi = report["phi"]
    assert phi["tpm_source"] == "empirical_system"
    assert phi["reason"] == "pyphi_unavailable"
    assert phi["phi"] is None
    assert report["tpm_meta"]["n_transitions"] == 59


def test_compute_system_phi_empty_db(tmp_path):
    db = sqlite3.connect(str(tmp_path / "e.sqlite"))
    db.execute(
        "CREATE TABLE events(ts REAL NOT NULL, topic TEXT NOT NULL, payload_json TEXT NOT NULL)"
    )
    db.commit()
    db.close()
    report = sb.compute_system_phi(db_path=str(tmp_path / "e.sqlite"), use_pyphi=False)
    assert "error" in report
