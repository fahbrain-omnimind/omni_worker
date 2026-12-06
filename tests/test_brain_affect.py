"""Hermetic tests for brain.affect."""

from __future__ import annotations

import numpy as np

from omni_coworker.brain.affect import derive_affect


def test_derive_affect_none_returns_zeros():
    assert derive_affect() == {"phi": 0.0, "psi": 0.0, "sigma": 0.0, "epsilon": 0.0}


def test_derive_affect_computes_from_hidden_and_attention():
    hs = np.full((2, 100), 10.0)  # norm per row = 100.0
    att = np.array([[0.25, 0.25, 0.25, 0.25]])  # entropy = ln(4) ~= 1.386
    out = derive_affect(hidden_states=hs, attentions=att)
    assert 0.0 < out["phi"] < 1.0
    assert 0.0 < out["psi"] < 1.0
    assert abs(out["sigma"] - 100.0 / 300.0) < 1e-3
    assert out["epsilon"] > 0.05
