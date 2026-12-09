"""Anti-regression tests for AGY audit silent-failure fixes (Fatias A)."""

from __future__ import annotations

import json
import logging
import sqlite3
import sys
import types

import pytest

# ── 1. orchestration/governance.py ───────────────────────────────────────────


def test_governance_trust_load_preserves_memory_and_logs(tmp_path, monkeypatch, caplog):
    from omni_coworker.orchestration import governance

    monkeypatch.setenv("OMNI_STATE_DIR", str(tmp_path))
    ts = governance.TrustSystem()
    ts._scores = {"AgentA": 0.85}

    # Corrupt JSON on disk → _load fails, logs error, preserves in-memory scores
    ts._scores_path.write_text("{bad json", encoding="utf-8")
    with caplog.at_level(logging.ERROR, logger=governance.__name__):
        ts._load()
    assert "trust scores load failed" in caplog.text
    assert ts._scores == {"AgentA": 0.85}

    # When empty and both JSON + node_db fail → stays {} and logs
    caplog.clear()
    ts_empty = governance.TrustSystem()
    ts_empty._scores = {}
    ts_empty._scores_path.write_text("{bad json", encoding="utf-8")
    with caplog.at_level(logging.ERROR, logger=governance.__name__):
        ts_empty._load()
    assert "trust scores load failed" in caplog.text
    assert ts_empty._scores == {}


def test_governance_trust_and_quarantine_save_log_on_failure(tmp_path, monkeypatch, caplog):
    from omni_coworker.orchestration import governance

    # Unwritable OMNI_STATE_DIR (regular file)
    bad = tmp_path / "not_a_dir"
    bad.write_text("x", encoding="utf-8")
    monkeypatch.setenv("OMNI_STATE_DIR", str(bad))

    ts = governance.TrustSystem()
    with caplog.at_level(logging.ERROR, logger=governance.__name__):
        ts.set_trust("CodeAgent", 0.75)
    assert "trust scores save failed" in caplog.text
    assert ts.get_trust("CodeAgent") == pytest.approx(0.75)

    caplog.clear()
    qs = governance.QuarantineSystem()
    with caplog.at_level(logging.ERROR, logger=governance.__name__):
        qs.quarantine("comp-1", "test reason")
    assert "quarantine persist failed" in caplog.text
    assert qs.is_quarantined("comp-1")


def test_governance_circuit_breaker_read_store_logs_corrupt_json(tmp_path, monkeypatch, caplog):
    from omni_coworker.orchestration import governance

    monkeypatch.setenv("OMNI_STATE_DIR", str(tmp_path))
    store = tmp_path / "circuit_breakers.json"
    store.write_text("{not valid json", encoding="utf-8")

    with caplog.at_level(logging.ERROR, logger=governance.__name__):
        data = governance.CircuitBreaker._read_store()
    assert data == {}
    assert "circuit breaker store read failed" in caplog.text


# ── 2. orchestration/swap_scheduler.py ───────────────────────────────────────


def test_swap_scheduler_logs_modulation_health_and_post_failures(monkeypatch, caplog, tmp_path):
    from omni_coworker.orchestration import swap_scheduler as ss

    monkeypatch.setenv("OMNI_STATE_DIR", str(tmp_path))
    # Make latest_modulation raise and _executor_activations raise
    fake_consumer = types.SimpleNamespace(
        latest_modulation=lambda: (_ for _ in ()).throw(RuntimeError("mod boom"))
    )
    monkeypatch.setitem(sys.modules, "omni_coworker.integration_loop.consumer", fake_consumer)
    monkeypatch.setattr(ss, "_vram_ratio", lambda: 0.95)
    monkeypatch.setattr(
        ss, "_executor_activations", lambda: (_ for _ in ()).throw(RuntimeError("health boom"))
    )

    class _FailClient:
        def post(self, *_a, **_kw):
            raise OSError("conn refused")

        def __enter__(self):
            return self

        def __exit__(self, *_a):
            return False

    monkeypatch.setattr("httpx.Client", lambda *_a, **_kw: _FailClient())

    sched = ss.SwapScheduler()
    with caplog.at_level(logging.DEBUG, logger=ss.__name__):
        st = sched.tick()
    assert st["modulation"] is None
    assert st["executor"] == "unloaded"
    assert "modulation failed: mod boom" in caplog.text
    assert "executor health check failed" in caplog.text

    # POST /erika/unload failing → ok=False + warning
    caplog.clear()
    sched2 = ss.SwapScheduler()
    monkeypatch.setattr(ss, "_executor_activations", lambda: 0)
    with caplog.at_level(logging.WARNING, logger=ss.__name__):
        st2 = sched2.tick()
    assert st2["executor"] == "loaded"
    assert "erika unload POST failed" in caplog.text

    # POST /erika/reload failing → ok=False + warning
    caplog.clear()
    sched2.state["executor"] = "unloaded"
    monkeypatch.setattr(ss, "_vram_ratio", lambda: 0.5)
    with caplog.at_level(logging.WARNING, logger=ss.__name__):
        st3 = sched2.tick()
    assert st3["executor"] == "unloaded"
    assert "erika reload POST failed" in caplog.text


# ── 3. server/erika_torch_server.py ──────────────────────────────────────────


def test_erika_torch_server_telemetry_and_attention_log_on_failure(tmp_path, monkeypatch, caplog):
    pytest.importorskip("torch")  # erika_torch_server requires torch (GPU VM only)
    monkeypatch.setenv("ERIKA_ACTIVATIONS_LOG", str(tmp_path / "acts.jsonl"))
    from omni_coworker.server import erika_torch_server as ets

    monkeypatch.setattr(ets, "ACTIVATIONS_LOG", tmp_path / "acts.jsonl")

    # _summarize_attention with bad tensor-like object
    with caplog.at_level(logging.ERROR, logger="erika_torch"):
        res_attn = ets._summarize_attention(([object()],))
    assert res_attn == {}
    assert "attention summary failed" in caplog.text

    # _compute_motor_and_mps_telemetry with invalid hidden_states
    caplog.clear()
    with caplog.at_level(logging.ERROR, logger="erika_torch"):
        motor, mps = ets._compute_motor_and_mps_telemetry(([object()],), "hello")
    assert motor["motor_hidden_norm"] == 0.0
    assert mps["chi_eff_mean"] == 1.0
    assert "motor/mps telemetry failed" in caplog.text


def test_erika_torch_server_prompt_hidden_logs_debug_on_failure(tmp_path, monkeypatch, caplog):
    torch = pytest.importorskip("torch")  # erika_torch_server requires torch (GPU VM only)

    monkeypatch.setenv("ERIKA_ACTIVATIONS_LOG", str(tmp_path / "acts.jsonl"))
    monkeypatch.setenv("OMNI_ACT_PROMPT_HIDDEN", "1")
    from omni_coworker.server import erika_torch_server as ets

    monkeypatch.setattr(ets, "ACTIVATIONS_LOG", tmp_path / "acts.jsonl")
    monkeypatch.setattr(ets, "_MODEL_ID", "fake-model")
    monkeypatch.setattr(ets, "_VEC_ON", False)

    class _FakeGen:
        sequences = torch.tensor([[1, 2, 3]])
        hidden_states = None
        attentions = None

    class _FakeModel:
        device = "cpu"

        def generate(self, *_a, **_kw):
            return _FakeGen()

        def __call__(self, *_a, **_kw):
            raise RuntimeError("prompt hidden boom")

    class _FakeTok:
        eos_token_id = 0

        def decode(self, *_a, **_kw):
            return "ok"

    monkeypatch.setattr(ets, "_MODEL", _FakeModel())
    monkeypatch.setattr(ets, "_TOKENIZER", _FakeTok())

    with caplog.at_level(logging.DEBUG, logger="erika_torch"):
        text, act = ets._generate(torch.tensor([[1, 2]]), max_new=4, temperature=0.0, top_p=1.0)
    assert text == "ok"
    assert "prompt_hidden_file" not in act
    assert "prompt_hidden capture failed" in caplog.text


# ── 4. narrative/life_story.py ───────────────────────────────────────────────


def test_life_story_persist_failure_returns_false_and_logs(tmp_path, monkeypatch, caplog):
    from omni_coworker.narrative import life_story as ls_mod

    monkeypatch.setenv("OMNI_STATE_DIR", str(tmp_path))
    ls = ls_mod.LifeStory()

    monkeypatch.setattr(
        ls_mod, "_con", lambda: (_ for _ in ()).throw(sqlite3.OperationalError("disk full"))
    )
    ev = ls_mod.NarrativeEvent(
        original_event="orig",
        retroactive_signifier="sig",
        resignification="resig",
        narrative_charge="charge",
        open_ended="open",
    )
    with caplog.at_level(logging.ERROR, logger=ls_mod.__name__):
        ok = ls._persist(ev)
    assert ok is False
    assert "Failed to persist narrative event" in caplog.text


def test_life_story_load_corrupt_json_logs_distinguishable_error(tmp_path, monkeypatch, caplog):
    from omni_coworker.narrative import life_story as ls_mod

    monkeypatch.setenv("OMNI_STATE_DIR", str(tmp_path))
    db_path = tmp_path / "narrative.sqlite"
    con = sqlite3.connect(db_path)
    con.execute("CREATE TABLE narrative_events(id INTEGER PRIMARY KEY AUTOINCREMENT, ts TEXT, data TEXT)")
    con.execute("INSERT INTO narrative_events(ts, data) VALUES (?, ?)", ("2026-01-01", "{corrupt json"))
    con.commit()
    con.close()

    with caplog.at_level(logging.ERROR, logger=ls_mod.__name__):
        ls = ls_mod.LifeStory()
    assert ls.narrative_events == []
    assert "life story load failed: corrupt JSON" in caplog.text
    assert json.JSONDecodeError.__name__ in caplog.text


# ── 5. psychology/desire_engine.py ───────────────────────────────────────────


def test_desire_engine_compute_logs_warning_on_broken_comparison(caplog):
    from omni_coworker.psychology import desire_engine as de_mod

    engine = de_mod.DesireEngine()
    with caplog.at_level(logging.WARNING, logger=de_mod.__name__):
        desire = engine.compute(target={"goal": 1}, current="not_a_dict", goals=["g1"])
    assert desire.intensity == 0.0
    assert desire.vector == {"g1": 0.0}
    assert "desire compute failed:" in caplog.text
