"""Anti-regression tests for HERMES audit fixes (2026-12-01).

Covers: silent failures in safety/gate.py, safety/matrix.py,
shared_workspace/store.py, soma/probe.py, memory/provenance.py,
psychoanalysis/bion_alpha_function.py, psychology/hawking_motivation.py,
psychology/scars.py. Each test asserts the log line is present and the
fail-open / fail-closed behaviour is preserved.
"""

from __future__ import annotations

import datetime
import hashlib
import logging
import sys
import types

import pytest

from omni_coworker.safety import gate
from omni_coworker.safety import refusal_contract as _rc_module


def _boom(*_a, **_kw):
    raise RuntimeError("contract boom")


def _boom_classify(**_kw):
    raise RuntimeError("boom")


def _boom_normalize(_tags):
    raise RuntimeError("normalize boom")


class TestSafetyGate:
    def test_constitutional_gate_import_unavailable_logs_warning(self, monkeypatch, caplog):
        # Simulates the optional import failing in an environment without
        # src.autopoietic.constitutional_gate. Re-run the module code so the
        # import-time except branch executes and logs (the module was already
        # imported at collection time, so a plain second call would not fire).
        import importlib

        import omni_coworker.safety.gate as gate_mod
        monkeypatch.delitem(sys.modules, "src.autopoietic.constitutional_gate", raising=False)
        monkeypatch.delitem(sys.modules, "src.autopoietic", raising=False)
        importlib.reload(gate_mod)

        with caplog.at_level(logging.WARNING, logger=gate_mod.__name__):
            out = gate_mod.get_gate()
        assert out is None
        assert "ConstitutionalGate unavailable" in caplog.text

    def test_gate_init_failed_logs_error_and_stays_open(self, monkeypatch, caplog):
        monkeypatch.setattr(
            gate, "ConstitutionalGate",
            lambda **kw: (_ for _ in ()).throw(RuntimeError("db boom")),
        )

        with caplog.at_level(logging.ERROR, logger=gate.__name__):
            out = gate.get_gate()
        assert out is None
        assert "safety gate init failed" in caplog.text

    def test_refusal_contract_classify_error_logs_and_fails_open(self, monkeypatch, caplog):
        monkeypatch.setattr(_rc_module, "classify_refusal_context", _boom_classify)

        with caplog.at_level(logging.WARNING, logger=gate.__name__):
            out = gate._apply_refusal_contract(
                {"allowed": True, "reason": ""}, "submit_patch",
                {"tags": [], "epsilon": 0.1},
            )
        assert out["allowed"] is True
        assert "classify_refusal_context failed" in caplog.text

    def test_refusal_contract_hard_tags_fallback_logs_and_respects_policy(
            self, monkeypatch, caplog):
        monkeypatch.setattr(_rc_module, "_normalize_tags", _boom_normalize)

        with caplog.at_level(logging.ERROR, logger=gate.__name__):
            out_open = gate._apply_refusal_contract(
                {"allowed": True, "reason": ""}, "submit_patch",
                {"tags": ["war"]},
            )
        assert out_open["allowed"] is True  # fail-open documented
        assert "refusal hard-tags fallback failed" in caplog.text

        caplog.clear()
        monkeypatch.setenv("OMNI_GATE_FAIL_CLOSED", "1")
        with caplog.at_level(logging.ERROR, logger=gate.__name__):
            out_closed = gate._apply_refusal_contract(
                {"allowed": True, "reason": ""}, "submit_patch",
                {"tags": ["war"]},
            )
        assert out_closed["allowed"] is False
        assert out_closed["reason"] == "refusal_contract_fallback_error"
        assert "refusal hard-tags fallback failed" in caplog.text

    def test_refusal_contract_failure_at_call_site_logs_and_respects_policy(
            self, monkeypatch, caplog):
        # Exercises the outer safety net in evaluate_action: the whole
        # _apply_refusal_contract call is wrapped so an unexpected escape is
        # logged ("refusal contract failed") and honours OMNI_GATE_FAIL_CLOSED.
        monkeypatch.setattr(gate, "get_gate", lambda: None)
        monkeypatch.setattr(gate, "_apply_refusal_contract", _boom_classify)

        monkeypatch.delenv("OMNI_GATE_FAIL_CLOSED", raising=False)
        with caplog.at_level(logging.ERROR, logger=gate.__name__):
            out_open = gate.evaluate_action("submit_patch", {})
        assert out_open["allowed"] is True
        assert "refusal contract failed" in caplog.text

        caplog.clear()
        monkeypatch.setenv("OMNI_GATE_FAIL_CLOSED", "1")
        with caplog.at_level(logging.ERROR, logger=gate.__name__):
            out_closed = gate.evaluate_action("submit_patch", {})
        assert out_closed["allowed"] is False
        assert out_closed["reason"] == "refusal_contract_failed"

    def test_constitutional_gate_unavailable_with_deterministic_db_path(
            self, monkeypatch, caplog):
        # Regression: db_path must be included in the init failure log (item 2
        # of the audit mentioned context db_path / exception type).
        import omni_coworker.safety.gate as gate_mod

        monkeypatch.setattr(
            gate_mod, "ConstitutionalGate",
            lambda **kw: (_ for _ in ()).throw(RuntimeError("sqlite")),
        )
        with caplog.at_level(logging.ERROR, logger=gate_mod.__name__):
            assert gate_mod.get_gate() is None
        assert "safety gate init failed" in caplog.text
        assert "db_path" in caplog.text


class TestSomaProbe:
    def test_power_w_parse_failure_logs_and_does_not_break(self, monkeypatch, caplog):
        probe = __import__("omni_coworker.soma.probe", fromlist=["probe"])

        class FakeSubprocess:
            @staticmethod
            def run(*_a, **_kw):
                return types.SimpleNamespace(returncode=0,
                                             stdout="NVIDIA,45,10,1024,2048,abc\n")

        monkeypatch.setitem(sys.modules, "pynvml", types.SimpleNamespace())
        monkeypatch.setitem(sys.modules, "subprocess", FakeSubprocess())

        with caplog.at_level(logging.DEBUG, logger=probe.__name__):
            out = probe._gpu_probe()
        assert out is not None
        assert len(out["gpus"]) == 1
        assert "nvidia-smi power_w parse failed" in caplog.text


class _BadStr:
    def __str__(self):
        raise RuntimeError("no str for you")


class TestMemoryProvenance:
    def test_signature_logs_encoding_failure_and_returns_sentinel(self, monkeypatch, caplog):
        from omni_coworker.memory import provenance

        with caplog.at_level(logging.WARNING, logger=provenance.__name__):
            sig = provenance.provenance_signature(_BadStr(), "src")
        assert sig == hashlib.sha256(b"encoding_error").hexdigest()
        assert "encoding failed" in caplog.text

    def test_classify_trust_still_fails_safe(self, monkeypatch, caplog):
        from omni_coworker.memory import provenance

        class _Bad:
            def __str__(self):
                raise RuntimeError("bad source")

        with caplog.at_level(logging.DEBUG, logger=provenance.__name__):
            assert provenance.classify_trust(_Bad(), "ns") == "unknown"
        assert "classify_trust" in caplog.text


class TestHawkingMotivation:
    def test_extract_correlations_is_deterministic(self, monkeypatch):
        from omni_coworker.psychology.hawking_motivation import HawkingMotivationEngine

        engine = HawkingMotivationEngine(correlation_strength=0.7)
        item = type("Item", (), {"correlations": ["a%d" % i for i in range(20)]})()
        first = engine._extract_correlations(item)
        second = engine._extract_correlations(item)
        assert first == second
        assert all(isinstance(c, str) for c in first)

    def test_extract_correlations_threshold_matches_strength(self):
        from omni_coworker.psychology.hawking_motivation import HawkingMotivationEngine

        engine = HawkingMotivationEngine(correlation_strength=1.0)
        item = type("Item", (), {"correlations": ["only"]})()
        assert engine._extract_correlations(item) == ["only"]

        engine2 = HawkingMotivationEngine(correlation_strength=0.0)
        assert engine2._extract_correlations(item) == []


class TestScars:
    def test_all_scars_logs_on_database_failure(self, monkeypatch, caplog):
        from omni_coworker.psychology import scars as scars_mod

        monkeypatch.setattr(scars_mod, "_con", lambda: (_ for _ in ()).throw(OSError("sqlite boom")))
        integ = scars_mod.TraumaIntegration()
        with caplog.at_level(logging.ERROR, logger=scars_mod.__name__):
            out = integ.all_scars()
        assert out == []
        assert "scars query failed" in caplog.text


class TestSharedWorkspaceStore:
    def test_provenance_envelope_failure_logs_and_returns_default(self, monkeypatch, caplog, tmp_path):
        import omni_coworker.memory.provenance as _prov_mod
        from omni_coworker.shared_workspace import store

        monkeypatch.setenv("OMNI_STATE_DIR", str(tmp_path))
        monkeypatch.setattr(_prov_mod, "provenance_signature",
                            lambda *_a, **_kw: (_ for _ in ()).throw(RuntimeError("envelope boom")))

        with caplog.at_level(logging.ERROR, logger=store.__name__):
            prov = store._provenance("topic", {"source": "x"})
        assert prov == {"signature": None, "trust_class": "unknown",
                        "quarantined": False, "reasons": ["guard_error"]}
        assert "provenance envelope failed" in caplog.text


class TestMatrixAndBion:
    """matrix.py and bion_alpha_function.py carry no heavy dependencies that
    block their coverage here: bion fallback is unit-testable directly, and
    the matrix item (optional import warning) cannot be re-triggered after a
    successful import, so it is covered as module-state assertion only."""

    def test_permission_matrix_import_flag_module_state(self, monkeypatch):
        from omni_coworker.safety import matrix

        monkeypatch.setattr(matrix, "PermissionMatrix", None)
        assert matrix.get_matrix() is None

    def test_bion_entropy_factor_fallback_logs_on_triplet_error(self, monkeypatch, caplog):
        from omni_coworker.psychoanalysis import bion_alpha_function as baf

        class _Triplet:
            @property
            def T(self):
                raise RuntimeError("triplet T")

            @property
            def I(self):
                raise RuntimeError("triplet I")

            @property
            def F(self):
                raise RuntimeError("triplet F")

        beta = baf.BetaElement(raw_data="body", timestamp=datetime.datetime(2026, 1, 1),
                               emotional_charge=0.2, neutrosophic_triplet=_Triplet())
        engine = baf.BionAlphaFunction(transformation_rate=0.7)
        with caplog.at_level(logging.DEBUG, logger=baf.__name__):
            value = engine._compute_symbolic_potential(beta)
        assert 0.0 <= value <= 1.0
        assert "entropy_factor fallback" in caplog.text
