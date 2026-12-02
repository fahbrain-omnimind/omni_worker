"""Synthetic tests for worker_blanket_empirical.py (pure synthetic RNG)."""

from __future__ import annotations

import collections
import collections.abc
import logging
import os

import numpy as np
import pytest

from omni_coworker.psychoanalysis import worker_blanket_empirical as wbe


def _import_pyphi_or_skip():
    os.environ.setdefault("PYPHI_WELCOME_OFF", "yes")
    for attr in ("Iterable", "Mapping", "MutableMapping", "Sequence", "Set", "Hashable", "Callable"):
        if not hasattr(collections, attr) and hasattr(collections.abc, attr):
            setattr(collections, attr, getattr(collections.abc, attr))
    return pytest.importorskip("pyphi")


def test_node_sets_defined():
    assert len(wbe.RSN_NODES) == 7
    assert len(wbe.POLE_NODES) == 10
    assert set(wbe.NODE_SETS) == {"rsn7", "rsn4_fep", "poles10"}
    assert len(wbe.NODE_SETS["rsn4_fep"]) == 4
    assert all(n in wbe.RSN_NODES for n in wbe.NODE_SETS["rsn4_fep"])


def test_quantile_thresholds_and_binarize_deadband():
    rng = np.random.default_rng(101)
    x = rng.normal(0.0, 1.0, size=500)
    lo, hi = wbe.quantile_thresholds(x, lo_q=0.35, hi_q=0.65)
    assert lo < hi
    assert np.isclose(lo, np.quantile(x, 0.35))
    assert np.isclose(hi, np.quantile(x, 0.65))

    # Schmitt dead-band trace: enters high -> stays 1 inside (lo, hi) -> drops <= lo -> stays 0 inside (lo, hi)
    sig = np.array([1.5, 0.0, -0.1, 0.2, -1.5, 0.1, -0.2, 1.5], dtype=float)
    bits = wbe.binarize(sig, lo=-0.5, hi=0.5)
    assert bits.tolist() == [1, 1, 1, 1, 0, 0, 0, 1]
    assert set(np.unique(bits)).issubset({0, 1})


def test_segments_to_bitseqs_discards_short_segments(caplog):
    nodes = ["n0", "n1"]
    thresholds = {"n0": (-0.2, 0.2), "n1": (-0.2, 0.2)}
    segments = {
        "n0": [np.ones(7), np.linspace(-1.0, 1.0, 12)],
        "n1": [np.ones(7), np.linspace(1.0, -1.0, 12)],
    }
    with caplog.at_level(logging.DEBUG, logger=wbe.__name__):
        bitseqs = wbe.segments_to_bitseqs(segments, thresholds, nodes)

    assert len(bitseqs) == 1
    assert bitseqs[0].shape == (12, 2)
    assert any("T=7" in rec.message for rec in caplog.records)


def test_estimate_joint_tpm_recovers_dominant_transitions():
    rng = np.random.default_rng(2026)
    nodes = ["A", "B"]
    # Planted deterministic 4-state cycle in little-endian:
    # (0,0)=0 -> (1,0)=1 -> (1,1)=3 -> (0,1)=2 -> (0,0)=0, with rare 5% noise.
    cycle = [(0, 0), (1, 0), (1, 1), (0, 1)]
    next_map = {0: 1, 1: 3, 3: 2, 2: 0}

    bitseqs = []
    for _ in range(12):
        seq = np.zeros((40, 2), dtype=np.int64)
        idx = int(rng.integers(0, 4))
        for t in range(40):
            b = list(cycle[idx])
            if rng.random() < 0.05:
                b[int(rng.integers(0, 2))] ^= 1
            seq[t] = b
            # Advance along dominant transition from current actual state
            cur_code = int(seq[t, 0]) | (int(seq[t, 1]) << 1)
            nxt_code = next_map[cur_code]
            idx = cycle.index((nxt_code & 1, (nxt_code >> 1) & 1))
        bitseqs.append(seq)

    joint, meta = wbe.estimate_joint_tpm(bitseqs, nodes, dirichlet_eps=0.5)
    assert joint.shape == (4, 4)
    np.testing.assert_allclose(joint.sum(axis=1), 1.0, atol=1e-12)
    assert meta["coverage"] == pytest.approx(1.0)
    assert meta["n_transitions"] == 12 * 39
    assert meta["unreachable"] == []
    assert sum(meta["per_state_counts"]) == meta["n_transitions"]

    for s_code, expected_next in next_map.items():
        assert int(np.argmax(joint[s_code])) == expected_next

    sbn = wbe.state_by_node(joint)
    assert sbn.shape == (4, 2)
    # Check little-endian marginal consistency: sbn[:, 0] = P(bit0=1) = joint[:, 1] + joint[:, 3]
    np.testing.assert_allclose(sbn[:, 0], joint[:, 1] + joint[:, 3], atol=1e-12)
    np.testing.assert_allclose(sbn[:, 1], joint[:, 2] + joint[:, 3], atol=1e-12)


def test_connectivity_empirical_rsn_fep():
    cm7 = wbe.connectivity_empirical(wbe.RSN_NODES)
    assert cm7.shape == (7, 7)
    assert set(np.unique(cm7)).issubset({0.0, 1.0})
    np.testing.assert_array_equal(np.diag(cm7), np.ones(7))

    # Every off-diagonal edge in cm7 must have a documented neuroscientific justification
    for i, src in enumerate(wbe.RSN_NODES):
        for j, dst in enumerate(wbe.RSN_NODES):
            if i != j and cm7[i, j] == 1.0:
                assert (src, dst) in wbe.RSN_CONNECTIVITY_JUSTIFICATIONS

    cm4 = wbe.connectivity_empirical(wbe.NODE_SETS["rsn4_fep"])
    assert cm4.shape == (4, 4)
    # Sensory (VIS=0) -> Attention (VAN=1) -> Control (FPN=2) -> DMN (3)
    assert cm4[0, 1] == 1.0
    assert cm4[1, 2] == 1.0
    assert cm4[2, 3] == 1.0


def test_compute_phi_empirical_use_pyphi_false():
    rng = np.random.default_rng(7)
    nodes = wbe.NODE_SETS["rsn4_fep"]
    seqs = [rng.integers(0, 2, size=(24, 4), dtype=np.int64) for _ in range(4)]
    joint, _ = wbe.estimate_joint_tpm(seqs, nodes, dirichlet_eps=0.5)
    sbn = wbe.state_by_node(joint)
    cm = wbe.connectivity_empirical(nodes)

    out = wbe.compute_phi_empirical(
        joint=joint,
        sbn=sbn,
        cm=cm,
        state=(1, 0, 1, 0),
        node_order=nodes,
        use_pyphi=False,
        tpm_source="empirical_synthetic",
    )
    assert out["label"] == "[EXP]"
    assert out["tpm_source"] == "empirical_synthetic"
    assert out["phi"] is None
    assert out["big_phi_iit3"] is None
    assert out["reason"] == "pyphi_unavailable"
    assert out["phi_null"] == 0.0
    assert out["phi_above_null"] is None


def test_compute_phi_empirical_coupled_exceeds_null_with_pyphi():
    _import_pyphi_or_skip()
    rng = np.random.default_rng(99)
    nodes = ["A", "B", "C"]
    # Coupled 3-node system: A_t+1 = B_t XOR C_t, B_t+1 = A_t, C_t+1 = B_t (with 5% bit flip)
    bitseqs = []
    for _ in range(20):
        seq = np.zeros((32, 3), dtype=np.int64)
        seq[0] = rng.integers(0, 2, size=3)
        for t in range(31):
            a, b, c = seq[t]
            nxt = np.array([b ^ c, a, b], dtype=np.int64)
            flip = rng.random(3) < 0.05
            seq[t + 1] = np.where(flip, nxt ^ 1, nxt)
        bitseqs.append(seq)

    joint, meta = wbe.estimate_joint_tpm(bitseqs, nodes, dirichlet_eps=0.2)
    assert meta["coverage"] > 0.75
    sbn = wbe.state_by_node(joint)
    cm = np.ones((3, 3), dtype=float)

    null_phi = wbe.phi_null(joint)
    res = wbe.compute_phi_empirical(
        joint=joint,
        sbn=sbn,
        cm=cm,
        state=(1, 0, 1),
        node_order=nodes,
        use_pyphi=True,
        tpm_source="empirical_synthetic",
    )
    assert res["label"] == "[EXP]"
    assert res["tpm_source"] == "empirical_synthetic"
    assert res["reason"] is None
    assert res["phi"] is not None
    assert res["phi_null"] == pytest.approx(null_phi, abs=1e-6)
    assert null_phi == pytest.approx(0.0, abs=1e-6)
    assert res["phi"] > null_phi
    assert res["phi_above_null"] == pytest.approx(res["phi"] - res["phi_null"], abs=1e-6)
    assert len(res["major_complex"]) >= 2
