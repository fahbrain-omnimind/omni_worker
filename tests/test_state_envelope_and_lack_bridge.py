"""Hermetic tests for StateEnvelope v1 and lack_bridge P0 adapter."""

from __future__ import annotations

import pytest

from omni_coworker.psychology.lack_bridge import (
    observables_from_bundle,
    step_bundle_lack_graph,
    telemetry_from_bundle,
)
from omni_coworker.psychology.state_envelope import (
    DEFAULT_STATUTE,
    SCHEMA_V1,
    StateEnvelope,
)


def test_state_envelope_schema_and_statute():
    env = StateEnvelope(domain="lack_graph", state={"scalar_lack": 0.5}, confidence=1.5)
    d = env.to_dict()
    assert d["schema"] == SCHEMA_V1
    assert d["statute"] == DEFAULT_STATUTE
    assert d["confidence"] == 1.0
    assert d["absent_fields"] == []

    with pytest.raises(ValueError):
        StateEnvelope(domain="x", state={}, schema="invalid/v9")


def test_observables_from_bundle_epistemic_negative():
    obs = observables_from_bundle({})
    assert obs == {}

    obs2 = observables_from_bundle(
        {
            "freud10d": {"tension": 0.6},
            "trauma": {"cleaved": True},
            "homeostasis": {"state": "optimal"},
        }
    )
    assert obs2["freud_tension"] == 0.6
    assert obs2["ferenczi_is_cleaved"] is True
    assert obs2["regime"] == "optimal"
    assert "lacan_subject_division" not in obs2


def test_step_bundle_lack_graph_produces_valid_envelope():
    state, env = step_bundle_lack_graph(
        {
            "freud10d": {"tension": 0.72},
            "dendritic": {"morphology_score": 0.84, "contract_drift": 0.05},
            "sovereign_kuramoto": {"kuramoto_r_triad": 0.89},
        }
    )
    d = env.to_dict()
    assert d["schema"] == SCHEMA_V1
    assert d["domain"] == "lack_graph"
    assert d["state"]["scalar_lack"] == pytest.approx(state.scalar_lack, abs=1e-4)
    assert "nucleus.lacan" in d["absent_fields"]
    assert "bio.quantum_zz" in d["absent_fields"]
    assert d["provenance"]["banach_contractive"] is True
    assert 0.0 < d["confidence"] < 1.0
    tel = telemetry_from_bundle({"dendritic": {"morphology_score": 0.84}})
    assert tel.morphology_score == 0.84
