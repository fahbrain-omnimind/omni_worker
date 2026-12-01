"""Anti-regression tests for Grupo D (audit, orchestration) & Grupo C (activation_beta, brain)."""

from __future__ import annotations

import logging
from pathlib import Path

import numpy as np
import pytest

from omni_coworker.activation_beta import (
    attractor,
    dendritic_scan,
    framing_detector,
    hidden_spectral,
)
from omni_coworker.audit.immutable_audit import ImmutableAuditSystem
from omni_coworker.orchestration.agent_orchestrator import AgentOrchestrator


def test_immutable_audit_lock_and_security_log_raise_on_error(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    audit = ImmutableAuditSystem(log_dir=tmp_path)
    # Remove lock_file and make lock_file.touch fail -> must raise OSError, never pass silently
    audit.lock_file.unlink(missing_ok=True)
    monkeypatch.setattr(Path, "touch", lambda *a, **kw: (_ for _ in ()).throw(PermissionError("denied")))
    with pytest.raises(PermissionError), audit._acquire_audit_lock():
        pass

    # Security log write failure must raise OSError, never pass silently
    monkeypatch.setattr("builtins.open", lambda *a, **kw: (_ for _ in ()).throw(OSError("disk full")))
    with pytest.raises(OSError):
        audit._log_security_event("test_event")


def test_orchestrator_run_audit_computes_honest_modularity_scalability(tmp_path: Path) -> None:
    # Create a tiny package with 1 valid file and 1 broken-import file (no tests)
    (tmp_path / "good.py").write_text("import os\n", encoding="utf-8")
    (tmp_path / "bad.py").write_text("import nonexistent_pkg_xyz_123\n", encoding="utf-8")
    orch = AgentOrchestrator()
    res = orch.run_audit(str(tmp_path))
    checks = res["checks"]
    # Must NOT return hardcoded 0.9 / passed=True when imports are broken
    assert checks["modularity"]["score"] < 0.7
    assert checks["modularity"]["passed"] is False
    assert checks["scalability"]["score"] != 0.9
    assert checks["scalability"]["passed"] is False


def test_activation_beta_errors_are_logged_not_silent(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    caplog.set_level(logging.DEBUG)

    # attractor.rehydrate logs warning on read error
    attractor.reset()
    from omni_coworker.kernel_daemon import collector as kd_collector

    (tmp_path / "dir_not_file").mkdir()
    monkeypatch.setattr(kd_collector, "ACTIVATIONS_LOG", tmp_path / "dir_not_file")
    attractor.rehydrate()
    assert any("attractor.rehydrate failed" in r.message for r in caplog.records)

    # framing_detector._load and classify_latest log on failure
    framing_detector._cache = None
    monkeypatch.setattr(framing_detector, "_CENTROIDS_PATH", str(tmp_path / "missing_centroids.npz"))
    assert framing_detector._load() is None
    assert any("centroids load failed" in r.message for r in caplog.records)

    bad_step_dir = tmp_path / "steps"
    bad_step_dir.mkdir()
    (bad_step_dir / "bad.npz").write_text("corrupt", encoding="utf-8")
    assert framing_detector.classify_latest(str(bad_step_dir)) is None
    assert any("classify_latest failed" in r.message for r in caplog.records)

    # dendritic_scan.scan_latest logs on corrupt npz
    assert dendritic_scan.scan_latest(str(bad_step_dir)) is None
    assert any("scan_file failed" in r.message for r in caplog.records)

    # hidden_spectral._eff_rank logs on mismatched layer
    assert hidden_spectral._eff_rank([np.zeros((2, 4)), np.zeros((2, 5))], 0) is None
    assert any("_eff_rank failed" in r.message for r in caplog.records)
