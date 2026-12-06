"""Tests for the local d15 ephemeris sensor and host_state extras."""

from __future__ import annotations

import json
import math
import sqlite3
import time
from datetime import UTC, datetime

import pytest

from omni_coworker.kernel_hooks import astro_d15, host_state
from omni_coworker.orchestration import swap_scheduler

DT = datetime(2026, 12, 6, 0, 0, tzinfo=UTC)


def test_d15_sector_boundaries():
    assert astro_d15.d15_sector(0.0) == 1
    assert astro_d15.d15_sector(23.999) == 1
    assert astro_d15.d15_sector(24.0) == 2
    assert astro_d15.d15_sector(359.999) == 15
    assert astro_d15.d15_sector(360.0) == 1


def test_geocentric_longitudes_regression():
    # Geometric J2000 longitudes from the JPL/Standish elements.
    # JPL Horizons ObsEcLon (ecliptic of date) differs by the equinox
    # precession (~0.36° at 2026) — verified against Horizons for all
    # seven planets, residual ≤ 0.02° after that correction.
    expected = {
        "Mercury": 239.093,
        "Venus": 210.704,
        "Mars": 153.334,
        "Jupiter": 146.596,
        "Saturn": 7.652,
        "Uranus": 62.873,
        "Neptune": 1.239,
    }
    got = astro_d15.geocentric_longitudes(DT)
    for name, lon in expected.items():
        diff = abs((got[name] - lon + 180.0) % 360.0 - 180.0)
        assert diff < 0.05, f"{name}: {got[name]:.3f} vs {lon:.3f}"


def test_unexpected_shifts_semantics():
    assert astro_d15.unexpected_d15_shifts(0, DT) == []
    assert astro_d15.unexpected_d15_shifts(24, DT) == []
    assert "Mars" in astro_d15.unexpected_d15_shifts(720, DT)
    assert all(n in astro_d15.PLANETS
               for n in astro_d15.unexpected_d15_shifts(720, DT))


@pytest.fixture
def state_dir(tmp_path, monkeypatch):
    monkeypatch.setenv("OMNI_STATE_DIR", str(tmp_path))
    return tmp_path


def test_swap_evictions_counts_window(state_dir):
    now = 1_800_000_000.0
    payload = {"events": [
        {"t": now - 10, "evt": "evicted"},
        {"t": now - 20, "evt": "externally_unloaded"},
        {"t": now - 7200, "evt": "evicted"},
        {"t": now - 10, "evt": "reloaded"},
        "malformed",
    ]}
    (state_dir / "swap_scheduler_state.json").write_text(
        json.dumps(payload), encoding="utf-8")
    assert host_state._swap_evictions(now - 3600) == 2


def test_swap_scheduler_persists_and_reloads_events(state_dir):
    s = swap_scheduler.SwapScheduler()
    s.state["events"].append({"t": time.time(), "evt": "evicted"})
    s._persist()
    raw = json.loads(
        (state_dir / "swap_scheduler_state.json").read_text(encoding="utf-8"))
    assert raw["events"][0]["evt"] == "evicted"
    reloaded = swap_scheduler.SwapScheduler()
    assert reloaded.state["events"][0]["evt"] == "evicted"


def test_swap_scheduler_single_instance_lock(state_dir):
    first = swap_scheduler.SwapScheduler()
    second = swap_scheduler.SwapScheduler()
    assert first._acquire_lock() is True
    assert second._acquire_lock() is False
    first._release_lock()
    assert second._acquire_lock() is True
    second._release_lock()


def test_memtrias_episodes_counts_unforgotten(state_dir, monkeypatch):
    monkeypatch.setattr(host_state, "_in_pytest", lambda: False)
    con = sqlite3.connect(state_dir / "memtrias.sqlite")
    con.execute("CREATE TABLE memories (id INTEGER, forgotten INTEGER)")
    con.executemany(
        "INSERT INTO memories VALUES (?, ?)", [(1, 0), (2, 0), (3, 1)])
    con.commit()
    con.close()
    assert host_state._memtrias_significant_episodes() == 2.0


def test_network_and_collectors_guarded_under_pytest():
    assert host_state._gc_freed_mb() == 0.0
    assert host_state._d15_unexpected_shifts() == 0.0
    assert math.isfinite(host_state._memtrias_significant_episodes())


def test_vagus_gpu_throttle_independent_from_host_sedative(state_dir):
    con = sqlite3.connect(state_dir / "shared_workspace.sqlite")
    con.execute("CREATE TABLE events (ts REAL, topic TEXT, payload_json TEXT, provenance_json TEXT)")
    now = time.time()
    con.execute(
        "INSERT INTO events VALUES (?, ?, ?, ?)",
        (now, "kernel.homeostasis",
         json.dumps({"host_state": "optimal", "gpu_state": "critical", "gpu_pressure": True, "action": "monitor"}),
         "{}"),
    )
    con.commit()
    con.close()
    assert host_state._vagus_sedative(now - 60) == 0.0
    assert host_state._vagus_gpu_throttle(now - 60) == 1.0