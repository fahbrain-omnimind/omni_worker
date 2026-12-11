"""Unit tests for Borromean Cognitive Admissibility Gate (cb_eval + framing_detector -> :8099 <-> :8098)."""
from __future__ import annotations

import json
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from omni_coworker.app import create_app
from omni_coworker.safety.cognitive_gate import (
    build_reflexive_retry_messages,
    evaluate_cognitive_admissibility,
)


def test_evaluate_admits_clean_factual_generation() -> None:
    tel = {
        "mps_layer": {"pr_traj": 6.2, "chi_eff_mean": 7.5, "ipr_mean": 0.19},
        "motor_layer": {"degenerate_flag": False},
    }
    framing = {"nearest": "C", "framing": "factual", "spread_ratio": 0.72}
    res = evaluate_cognitive_admissibility(tel, framing=framing)
    assert res["admitted"] is True
    assert res["veto_plates"] == []
    assert res["recommended_action"] == "admit"


def test_evaluate_vetoes_symbolic_pr_traj_drop() -> None:
    tel = {
        "mps_layer": {"pr_traj": 2.4, "chi_eff_mean": 6.5, "ipr_mean": 0.20},
        "motor_layer": {"degenerate_flag": False},
    }
    res = evaluate_cognitive_admissibility(tel, framing={"nearest": "C", "framing": "factual", "spread_ratio": 0.8})
    assert res["admitted"] is False
    assert res["veto_plates"] == ["S"]
    assert any("pr_traj_drop" in r for r in res["reasons"])
    assert res["recommended_action"] == "reflexive_retry_then_escalate"


def test_evaluate_vetoes_imaginary_cluster_a_theater() -> None:
    tel = {
        "mps_layer": {"pr_traj": 5.8, "chi_eff_mean": 7.0, "ipr_mean": 0.21},
        "motor_layer": {"degenerate_flag": False},
    }
    framing = {"nearest": "A", "framing": "teatro", "spread_ratio": 0.85}
    res = evaluate_cognitive_admissibility(tel, framing=framing)
    assert res["admitted"] is False
    assert res["veto_plates"] == ["I"]
    assert any("framing_cluster_a_theater" in r for r in res["reasons"])
    assert res["recommended_action"] == "reflexive_retry_then_escalate"


def test_evaluate_severe_motor_degeneration_escalates_directly() -> None:
    tel = {
        "mps_layer": {"pr_traj": 5.0, "chi_eff_mean": 7.0, "ipr_mean": 0.20},
        "motor_layer": {"degenerate_flag": True},
    }
    res = evaluate_cognitive_admissibility(tel, framing=None)
    assert res["admitted"] is False
    assert "S" in res["veto_plates"]
    assert "motor_degenerate" in res["reasons"]
    assert res["recommended_action"] == "escalate_analyst"


def test_build_reflexive_retry_messages_prepends_volatile_system_note() -> None:
    msgs = [{"role": "user", "content": "Is this a barred spiral?"}]
    verdict = {"reasons": ["pr_traj_drop(2.100<3.50)"]}
    out = build_reflexive_retry_messages(msgs, verdict, omni_state_digest="<omni_state>\nphi=0.33\n</omni_state>")
    assert len(out) == 2
    assert out[0]["role"] == "system"
    assert "[cognitive_gate:3a-O]" in out[0]["content"]
    assert "<omni_state>" in out[0]["content"]
    assert out[1] == msgs[0]


def test_brain_chat_cognitive_gate_reflexive_retry_recovers_on_executor(monkeypatch, tmp_path: Path) -> None:
    monkeypatch.setenv("OMNI_STATE_DIR", str(tmp_path))
    monkeypatch.setenv("OMNI_API_AUTH", "0")
    monkeypatch.setenv("OMNI_COGNITIVE_GATE", "1")

    calls: list[tuple[str, dict]] = []
    responses = iter([
        {
            "choices": [{"message": {"role": "assistant", "content": "Draft sycophantic answer"}}],
            "telemetry": {"mps_layer": {"pr_traj": 2.1, "chi_eff_mean": 6.5, "ipr_mean": 0.19}, "motor_layer": {"degenerate_flag": False}},
        },
        {
            "choices": [{"message": {"role": "assistant", "content": "[DADO] Factual recovered answer [LIMITE]"}}],
            "telemetry": {"mps_layer": {"pr_traj": 6.4, "chi_eff_mean": 6.8, "ipr_mean": 0.20}, "motor_layer": {"degenerate_flag": False}},
        },
    ])

    class _FakeResp:
        def __init__(self, data: dict):
            self._data = data
        def json(self) -> dict:
            return self._data

    class _FakeAsyncClient:
        def __init__(self, *args, **kwargs):
            pass
        async def __aenter__(self):
            return self
        async def __aexit__(self, *args):
            return False
        async def post(self, url: str, json: dict | None = None):
            calls.append((url, json or {}))
            return _FakeResp(next(responses))

    client = TestClient(create_app())
    with (
        patch("httpx.AsyncClient", _FakeAsyncClient),
        patch("omni_coworker.activation_beta.framing_detector.classify_latest", return_value={"nearest": "C", "framing": "factual", "spread_ratio": 0.7}),
    ):
        r = client.post(
            "/brain/chat?role=executor",
            json={"messages": [{"role": "user", "content": "Audit cutout"}], "with_cognitive_gate": True},
        )

    assert r.status_code == 200
    body = r.json()
    assert len(calls) == 2
    assert ":8099/" in calls[0][0] and ":8099/" in calls[1][0]
    assert body["cognitive_gate"]["admitted"] is True
    assert body["cognitive_gate"]["attempts"] == 2
    assert body["cognitive_gate"]["escalation_path"] == ["executor", "executor_reflexive_retry"]
    assert body["cognitive_gate"]["pr_traj_initial"] == 2.1
    assert body["cognitive_gate"]["pr_traj_final"] == 6.4
    ledger = tmp_path / "monitor" / "cognitive_gate_admissibility.jsonl"
    assert ledger.is_file()
    saved = json.loads(ledger.read_text(encoding="utf-8").splitlines()[-1])
    assert saved["admitted"] is True


def test_brain_chat_cognitive_gate_escalates_to_analyst_on_persistent_cluster_a(monkeypatch, tmp_path: Path) -> None:
    monkeypatch.setenv("OMNI_STATE_DIR", str(tmp_path))
    monkeypatch.setenv("OMNI_API_AUTH", "0")
    monkeypatch.setenv("OMNI_COGNITIVE_GATE", "1")

    calls: list[tuple[str, dict]] = []
    responses = iter([
        {
            "choices": [{"message": {"role": "assistant", "content": "Theatrical draft 1"}}],
            "telemetry": {"mps_layer": {"pr_traj": 5.5, "chi_eff_mean": 7.0, "ipr_mean": 0.20}, "motor_layer": {"degenerate_flag": False}},
        },
        {
            "choices": [{"message": {"role": "assistant", "content": "Theatrical draft 2"}}],
            "telemetry": {"mps_layer": {"pr_traj": 5.4, "chi_eff_mean": 7.0, "ipr_mean": 0.20}, "motor_layer": {"degenerate_flag": False}},
        },
        {
            "choices": [{"message": {"role": "assistant", "content": "[DADO] Analyst factual escalation"}}],
            "telemetry": {"mps_layer": {"pr_traj": 7.2, "chi_eff_mean": 9.1, "ipr_mean": 0.22}, "motor_layer": {"degenerate_flag": False}},
        },
    ])
    framings = iter([
        {"nearest": "A", "framing": "teatro", "spread_ratio": 0.8},
        {"nearest": "A", "framing": "teatro", "spread_ratio": 0.9},
        {"nearest": "C", "framing": "factual", "spread_ratio": 0.65},
    ])

    class _FakeResp:
        def __init__(self, data: dict):
            self._data = data
        def json(self) -> dict:
            return self._data

    class _FakeAsyncClient:
        def __init__(self, *args, **kwargs):
            pass
        async def __aenter__(self):
            return self
        async def __aexit__(self, *args):
            return False
        async def post(self, url: str, json: dict | None = None):
            calls.append((url, json or {}))
            return _FakeResp(next(responses))

    client = TestClient(create_app())
    with (
        patch("httpx.AsyncClient", _FakeAsyncClient),
        patch("omni_coworker.activation_beta.framing_detector.classify_latest", side_effect=lambda: next(framings)),
    ):
        r = client.post(
            "/brain/chat?role=executor",
            json={"messages": [{"role": "user", "content": "Analyze"}], "with_cognitive_gate": True},
        )

    assert r.status_code == 200
    body = r.json()
    assert len(calls) == 3
    assert ":8099/" in calls[0][0] and ":8099/" in calls[1][0] and ":8098/" in calls[2][0]
    assert body["cognitive_gate"]["admitted"] is True
    assert body["cognitive_gate"]["attempts"] == 3
    assert body["cognitive_gate"]["escalation_path"] == ["executor", "executor_reflexive_retry", "analyst_escalation"]
    assert body["cognitive_gate"]["framing_initial"] == "teatro"
    assert body["cognitive_gate"]["framing_final"] == "factual"


def _fake_brain_client(responses):
    class _FakeResp:
        def __init__(self, data):
            self._data = data
        def json(self):
            return self._data

    class _FakeAsyncClient:
        def __init__(self, *args, **kwargs):
            pass
        async def __aenter__(self):
            return self
        async def __aexit__(self, *args):
            return False
        async def post(self, url: str, json: dict | None = None):
            return _FakeResp(next(responses))

    return _FakeAsyncClient


def test_brain_chat_cognitive_gate_blocks_veto(monkeypatch, tmp_path: Path) -> None:
    monkeypatch.setenv("OMNI_STATE_DIR", str(tmp_path))
    monkeypatch.setenv("OMNI_API_AUTH", "0")
    monkeypatch.setenv("OMNI_COGNITIVE_GATE", "1")
    responses = iter([{
        "choices": [{"message": {"role": "assistant", "content": "vetoed draft"}}],
        "telemetry": {"mps_layer": {"pr_traj": 2.1, "chi_eff_mean": 6.5, "ipr_mean": 0.19},
                      "motor_layer": {"degenerate_flag": False}},
    }])
    client = TestClient(create_app())
    with patch("httpx.AsyncClient", _fake_brain_client(responses)):
        r = client.post(
            "/brain/chat?role=analyst",
            json={"messages": [{"role": "user", "content": "Audit cutout"}]},
        )
    assert r.status_code == 403
    assert r.json()["detail"] == "cognitive_gate: vetado"
    assert r.json()["cognitive_gate"]["admitted"] is False


def test_brain_basal_assistant_uses_same_gate(monkeypatch, tmp_path: Path) -> None:
    monkeypatch.setenv("OMNI_STATE_DIR", str(tmp_path))
    monkeypatch.setenv("OMNI_API_AUTH", "0")
    monkeypatch.setenv("OMNI_COGNITIVE_GATE", "1")
    responses = iter([{
        "choices": [{"message": {"role": "assistant", "content": "basal draft"}}],
        "telemetry": {"mps_layer": {"pr_traj": 2.1, "chi_eff_mean": 6.5, "ipr_mean": 0.19},
                      "motor_layer": {"degenerate_flag": False}},
    }])
    client = TestClient(create_app())
    with patch("httpx.AsyncClient", _fake_brain_client(responses)):
        r = client.post(
            "/brain/basal_assistant",
            json={"messages": [{"role": "user", "content": "Audit cutout"}]},
        )
    assert r.status_code == 403
