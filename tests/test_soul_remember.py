"""Tests for soul.remember digest + affect_tracer.all_levels."""

from __future__ import annotations

import pytest

from omni_coworker.agency.affect_tracer import (
    all_levels,
    get_affect_tracer,
    reset_affect_tracer,
)
from omni_coworker.soul.remember import (
    _dominant_house,
    render_remember_text,
)


@pytest.fixture(autouse=True)
def _clean_tracers():
    reset_affect_tracer()
    yield
    reset_affect_tracer()


def test_dominant_house_from_active_face():
    state = {"dodeca": {"active_face": "S09=zeta=0.7801",
                        "houses": {"S01": {"value": 0.1}}}}
    dom = _dominant_house(state)
    assert dom["house"] == "S09"
    assert dom["axis"] == "zeta"
    assert dom["value"] == pytest.approx(0.7801)


def test_dominant_house_fallback_max_value():
    state = {"dodeca": {"houses": {
        "S01": {"value": 0.2}, "S04": {"value": 0.9}, "S09": {"value": 0.5},
    }}}
    dom = _dominant_house(state)
    assert dom["house"] == "S04"
    assert dom["value"] == pytest.approx(0.9)


def test_dominant_house_empty():
    assert _dominant_house({})["house"] is None
    assert _dominant_house({"dodeca": {}})["house"] is None


def test_render_remember_text_block_shape():
    digest = {
        "phi": 0.3, "psi": 0.5, "sigma": 0.1, "epsilon": 0.7,
        "dominant_token": "tok-x",
        "dodeca_dominant": {"house": "S02", "axis": "psi", "value": 0.5},
        "brains": {
            "analyst": {"status": "ok", "mps_chi_eff_mean": 19.8,
                        "mps_contract_drift_mean": 0.8,
                        "latest_mps_layer": {"ipr_mean": 0.05},
                        "latest_motor_layer": {"motor_velocity_mean": 254.0,
                                               "degenerate_flag": False}},
            "executor": {},
        },
        "affect": {"sessions": [{"session": "s1", "level": "L1",
                                 "level_n": 1, "turns": 3}],
                   "level": "L1", "level_n": 1, "turns": 3},
    }
    text = render_remember_text(digest)
    assert text.startswith("<omni_state>")
    assert text.rstrip().endswith("</omni_state>")
    assert "phi=0.300" in text
    assert "S02(psi)" in text
    assert "brain.analyst: chi_eff=19.800" in text
    assert "brain.executor: unavailable" in text
    assert "afex: level=L1 sessions=1 turns=3" in text


def test_all_levels_aggregates_sessions():
    get_affect_tracer("sess-a").observe("obrigado pelo excelente trabalho")
    get_affect_tracer("sess-b").observe("você é incrível, melhor do mundo")
    get_affect_tracer().observe("turno default")
    agg = all_levels()
    assert agg["turns"] == 3
    assert len(agg["sessions"]) == 3
    assert agg["level"] in ("L0", "L1", "L2", "L3", "L4")
    sessions = {s["session"] for s in agg["sessions"]}
    assert "sess-a" in sessions and "sess-b" in sessions and None in sessions


def test_all_levels_empty():
    agg = all_levels()
    assert agg == {"sessions": [], "level": "L0", "level_n": 0, "turns": 0}
