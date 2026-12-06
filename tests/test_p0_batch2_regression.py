"""Hermetic regression tests for P0 batch 2: state_guard WAL, bion rate-limit, trust lock."""

from __future__ import annotations

import logging
import sqlite3
import threading
from datetime import UTC, datetime

from omni_coworker.orchestration import governance
from omni_coworker.psychoanalysis.beta_element import BetaElement
from omni_coworker.psychoanalysis.bion_alpha_function import BionAlphaFunction
from omni_coworker.store import state_guard


def test_state_guard_snapshot_excludes_wal_and_uses_sqlite_backup(tmp_path, monkeypatch):
    state_dir = tmp_path / "data"
    state_dir.mkdir()
    db_path = state_dir / "shared_workspace.sqlite"
    with sqlite3.connect(db_path) as con:
        con.execute("PRAGMA journal_mode=WAL")
        con.execute("CREATE TABLE t(x INT)")
        con.execute("INSERT INTO t VALUES (42)")
        con.commit()
    # Create a volatile -wal/-shm file that must be excluded from copytree
    (state_dir / "transient.sqlite-wal").write_bytes(b"transient")
    (state_dir / "transient.sqlite-shm").write_bytes(b"transient")
    monkeypatch.setenv("OMNI_STATE_DIR", str(state_dir))

    stage = tmp_path / "stage"
    state_guard._copy_state_tree_safe(state_dir, stage)
    assert not (stage / "transient.sqlite-wal").exists()
    assert not (stage / "transient.sqlite-shm").exists()
    with sqlite3.connect(stage / "shared_workspace.sqlite") as con:
        assert con.execute("SELECT x FROM t").fetchall() == [(42,)]


def test_bion_alpha_rate_limits_unprocessable_warning(caplog):
    fn = BionAlphaFunction(transformation_rate=0.7, tolerance_threshold=0.6)
    fn._unproc_warn_interval_s = 300.0
    beta = BetaElement(raw_data="x", timestamp=datetime.now(UTC), emotional_charge=0.98)
    with caplog.at_level(logging.WARNING):
        fn.transform(beta)
        fn.transform(beta)
        fn.transform(beta)
    warns = [r for r in caplog.records if r.levelno == logging.WARNING and "BetaElement" in r.message]
    assert len(warns) == 1


def test_get_trust_system_thread_safe(tmp_path, monkeypatch):
    monkeypatch.setenv("OMNI_STATE_DIR", str(tmp_path))
    monkeypatch.setattr(governance, "_SHARED_TRUST", None)
    results = []
    barrier = threading.Barrier(6)

    def worker():
        barrier.wait()
        ts = governance.get_trust_system()
        ts.record_event("loop.cycle.completed", "integration_loop")
        results.append(id(ts))

    threads = [threading.Thread(target=worker) for _ in range(6)]
    for t in threads:
        t.start()
    for t in threads:
        t.join(timeout=5)
    assert len(set(results)) == 1
    assert governance.get_trust_system().get_trust("integration_loop") > 0.5
