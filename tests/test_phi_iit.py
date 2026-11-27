"""Hermetic tests for IIT 3.0 (PyPhi) over the 4-node Markov blanket."""

from omni_coworker.kernel_daemon.phi_iit import compute_iit3_from_blanket


def test_compute_iit3_from_blanket_returns_major_complex_and_mip():
    res = compute_iit3_from_blanket(alpha=0.5, state=(1, 1, 0, 1), k=200, seed=42)
    assert res["label"] == "[EXP]"
    assert res["big_phi_iit3"] >= 0.0
    assert len(res["major_complex"]) >= 1
    assert res["mip_cut"] is not None
