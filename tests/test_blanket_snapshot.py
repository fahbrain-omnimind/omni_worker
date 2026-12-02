"""Regression tests for psychoanalysis.blanket_snapshot (audit 2026-12-02).

Synthetic dashboard JSONs → parquet partitions; asserts phi extraction
(direct + phi_mean aggregates), dedup idempotency, and partition layout.
"""

from __future__ import annotations

import json
from pathlib import Path

import pyarrow.parquet as pq
import pytest

from omni_coworker.psychoanalysis import blanket_snapshot as bs


@pytest.fixture()
def dashboard(tmp_path, monkeypatch):
    d = tmp_path / "dashboard"
    d.mkdir()
    monkeypatch.setattr(bs, "DASHBOARD_DIR", d)
    monkeypatch.setattr(bs, "SNAPSHOT_ROOT", tmp_path / "snapshots")
    return d


def _write(d: Path, name: str, report: dict) -> None:
    (d / name).write_text(json.dumps(report))


def test_scan_extracts_phi_and_aggregates(dashboard):
    _write(
        dashboard,
        "blanket_layer_a.json",
        {
            "generated_at": "2026-12-02T00:00:00+00:00",
            "tpm_source": "empirical_x",
            "tpm_meta": {"n_transitions": 100, "coverage": 0.9},
            "phi": {
                "phi": 0.4,
                "phi_null": 0.0,
                "phi_above_null": 0.4,
                "major_complex": ["a", "b"],
                "tpm_source": "empirical_x",
            },
            "overall": {"phi_mean": 0.35, "phi_std": 0.01},
        },
    )
    n = bs.scan_dashboard()
    assert n == 2
    parts = list((dashboard.parent / "snapshots").rglob("data.parquet"))
    assert len(parts) == 1
    rows = pq.read_table(parts[0]).to_pylist()
    assert {r["phi"] for r in rows} == {0.4, 0.35}
    direct = next(r for r in rows if r["phi"] == 0.4)
    assert direct["n_transitions"] == 100
    assert direct["coverage"] == 0.9
    assert "empirical_x" in (direct["tpm_source"] or "")


def test_scan_idempotent_dedup(dashboard):
    _write(
        dashboard,
        "blanket_layer_b.json",
        {"generated_at": "t1", "phi": {"phi": 0.1, "phi_null": 0.0}},
    )
    assert bs.scan_dashboard() == 1
    assert bs.scan_dashboard() == 0  # same generated_at → dedup
    parts = list((dashboard.parent / "snapshots").rglob("data.parquet"))
    assert pq.read_table(parts[0]).num_rows == 1


def test_scan_skips_pyphi_unavailable_shells(dashboard):
    _write(
        dashboard,
        "blanket_layer_c.json",
        {"generated_at": "t2", "phi": {"phi": None, "reason": "pyphi_unavailable"}},
    )
    assert bs.scan_dashboard() == 0


def test_partition_layout(dashboard):
    _write(
        dashboard,
        "blanket_layer_d.json",
        {"generated_at": "t3", "phi": {"phi": 0.2}},
    )
    bs.scan_dashboard()
    parts = list((dashboard.parent / "snapshots").rglob("data.parquet"))
    assert "dt=" in str(parts[0]) and "hour=" in str(parts[0])
