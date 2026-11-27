"""Hermetic tests for IIT 3.0 (PyPhi) over the 4-node Markov blanket."""

import pytest

from omni_coworker.kernel_daemon.phi_iit import compute_iit3_from_blanket


def test_compute_iit3_from_blanket_returns_major_complex_and_mip():
    res = compute_iit3_from_blanket(alpha=0.5, state=(1, 1, 0, 1), k=200, seed=42)
    assert res["label"] == "[EXP]"
    assert res["big_phi_iit3"] > 0.5
    assert res["major_complex"] == ["M", "R"]
    assert res["mip_cut"] is not None and "Cut" in res["mip_cut"]


def test_compute_iit3_rejects_invalid_state_and_alpha():
    with pytest.raises(ValueError):
        compute_iit3_from_blanket(alpha=0.5, state=(1, 2, 0, 1), k=50)
    with pytest.raises(ValueError):
        compute_iit3_from_blanket(alpha=0.0, state=(1, 1, 0, 1), k=50)
