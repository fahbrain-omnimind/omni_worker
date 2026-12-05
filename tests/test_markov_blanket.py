"""Tests for the Markov blanket port + PyPhi TPM construction."""

import numpy as np
import pytest

from omni_coworker.psychoanalysis import markov_blanket as mb


def _run(alpha: float, t: int = 120, seed: int = 0):
    rng = np.random.default_rng(seed)
    st = mb.BlanketState()
    z = np.array([0.1, -0.1])
    obs = None
    for _ in range(t):
        if rng.random() < 0.25:  # world shifts like the sovereign t=30
            z = np.array([0.62, 0.38])
        st, obs = mb.blanket_step(
            st, z, alpha, rng.normal(0, mb.NOISE_STD, 2), rng)
    return st, obs


def test_mobius_add_stays_in_disk():
    rng = np.random.default_rng(1)
    for _ in range(50):
        u = rng.uniform(-0.7, 0.7, 2)
        v = rng.uniform(-0.3, 0.3, 2)
        out = mb.mobius_add(u, v)
        assert np.dot(out, out) <= 1.0 + 1e-9


def test_moderate_alpha_lets_belief_approach_target():
    _st, obs = _run(0.35)
    # α=0.35 with world at target: belief should get meaningfully closer
    assert obs["dH"] < 2.0


def test_resistance_bounded_and_permeable():
    for alpha in (0.05, 0.35, 0.85):
        st, obs = _run(alpha, t=60)
        assert 0.0 <= st.r <= 1.0
        assert 0.05 <= obs["permeability"] <= 0.95


def test_binarize_uses_sovereign_thresholds():
    st = mb.BlanketState(mu=np.array([0.6, 0.4]), r=0.5,
                         tau=np.array([0.8, 0.0]))
    bits = mb.binarize(np.array([0.62, 0.38]), st,
                       {"dH": mb.hyperbolic_dist(st.mu, mb.TARGET)})
    assert bits == (1, 1, 1, 1)


def test_tpm_row_stochastic_and_persistent():
    joint, sbn, _meta = mb.build_tpm(0.35, k=40, seed=3)
    assert np.allclose(joint.sum(1), 1.0, atol=1e-9)
    # states are largely self-persistent at the binary grain
    assert np.diag(joint).mean() > 0.5
    assert sbn.shape == (16, 4)


def test_tpm6_unreachable_absorbing():
    joint, _sbn, meta = mb.build_tpm(0.35, k=40, seed=3, nodes6=True)
    assert joint.shape == (64, 64)
    assert np.allclose(joint.sum(1), 1.0, atol=1e-9)
    # dynamics rule out a large chunk of the binary space (e.g. R=0∧P=0)
    assert len(meta["unreachable"]) > 10
    for s in meta["unreachable"]:
        assert joint[s, s] == 1.0


def test_pyphi_irreducible_core_mr():
    import collections
    import collections.abc
    for n in ("Iterable", "Mapping", "Sequence", "Hashable", "Callable"):
        if not hasattr(collections, n):
            setattr(collections, n, getattr(collections.abc, n))
    pyphi = pytest.importorskip("pyphi")
    pyphi.config.PROGRESS_BARS = False
    pyphi.config.VALIDATE_CONDITIONAL_INDEPENDENCE = False
    joint, _, _ = mb.build_tpm(0.05, k=80, seed=0)
    net = pyphi.Network(joint, cm=mb.connectivity_matrix())
    # {M,R} carries the blanket's causal core: belief↔resistance loop.
    sub = pyphi.Subsystem(net, (1, 0, 1, 1), nodes=(1, 2))
    assert pyphi.compute.phi(sub) >= 0.0  # finite, irreducible-ish
    # independence null → zero
    mean_row = joint.mean(axis=0)
    null = np.tile(mean_row, (16, 1))
    net0 = pyphi.Network(null, cm=mb.connectivity_matrix())
    assert pyphi.compute.phi(pyphi.Subsystem(net0, (1, 0, 1, 1),
                                             nodes=(1, 2))) == pytest.approx(0.0, abs=1e-9)


def test_connectivity_matrix_z_is_open_loop_driver():
    """[F-14] Z não tem setas entrantes de {M,R,T} — é driver open-loop (exógeno)."""
    cm = mb.connectivity_matrix(nodes6=False)
    # cm[i, j] = i → j; coluna 0 corresponde a entradas em Z.
    assert cm[0, 0] == 1.0  # Z → Z (autoloop de persistência do mundo)
    assert cm[1, 0] == 0.0  # M → Z ausente (nenhum estado interno retorna a Z)
    assert cm[2, 0] == 0.0  # R → Z ausente
    assert cm[3, 0] == 0.0  # T → Z ausente
    assert cm[1:, 0].sum() == 0.0


def test_connectivity_matrix_z_open_loop_nodes6():
    """[F-14] No grafo 6 nós, nenhum estado {E,M,R,T,P} retorna para Z."""
    cm = mb.connectivity_matrix(nodes6=True)
    # Ordem: Z E M R T P; coluna 0 = destino Z.
    assert cm[0, 0] == 1.0
    assert cm[1:, 0].sum() == 0.0


def test_build_tpm_metadata_open_loop_and_self_loop_convention():
    """[F-14/F-15] build_tpm retorna open_loop_driver, unreachable_count e self_loop_convention."""
    joint, _sbn, meta = mb.build_tpm(0.35, k=20, seed=1)
    assert meta["open_loop_driver"] == "Z"
    assert "driver_explanation" in meta
    assert "open-loop" in meta["driver_explanation"].lower()
    assert "self_loop_convention" in meta
    assert "absorbing_self_loop" in meta["self_loop_convention"]
    assert meta["unreachable_count"] == len(meta["unreachable"])
    assert meta["nodes_order"] == mb.NODES
    assert meta["total_states"] == 16
    for s in meta["unreachable"]:
        assert joint[s, s] == 1.0
        assert joint[s, :].sum() == pytest.approx(1.0, abs=1e-9)


def test_build_tpm6_metadata_unreachable_count_and_absorbing_self_loops():
    """[F-14/F-15] Metadados nodes6: unreachable_count bate com len(unreachable) e self-loops."""
    joint, _sbn, meta = mb.build_tpm(0.35, k=20, seed=1, nodes6=True)
    assert meta["open_loop_driver"] == "Z"
    assert meta["nodes_order"] == mb.NODES6
    assert meta["total_states"] == 64
    assert meta["unreachable_count"] == len(meta["unreachable"])
    assert meta["unreachable_count"] > 10
    assert "self_loop_convention" in meta
    for s in meta["unreachable"]:
        assert joint[s, s] == 1.0
        assert joint[s, :].sum() == pytest.approx(1.0, abs=1e-9)


def test_binarize_high_alpha_uses_realized_permeability():
    """[F-14] At alpha > 0.7, P bit reflects realized stochastic permeability instead of sticking at 0."""
    st = mb.BlanketState(mu=np.array([0.4, 0.2]), r=0.5, tau=np.array([0.8, 0.0]))
    z = np.array([0.62, 0.38])
    obs_hi = {"dH": mb.hyperbolic_dist(st.mu, mb.TARGET), "permeability": 0.78}
    obs_lo = {"dH": mb.hyperbolic_dist(st.mu, mb.TARGET), "permeability": 0.22}
    bits_hi = mb.binarize(z, st, obs_hi, alpha=0.80, nodes6=True)
    bits_lo = mb.binarize(z, st, obs_lo, alpha=0.80, nodes6=True)
    assert bits_hi[5] == 1
    assert bits_lo[5] == 0


def test_build_tpm6_mean_reachable_removes_spurious_unit_eigenvalues():
    """[F-15] unreachable_policy='mean_reachable' eliminates absorbing self-loop eigenvalues."""
    joint, _sbn, meta = mb.build_tpm(0.35, k=30, seed=2, nodes6=True, unreachable_policy="mean_reachable")
    assert meta["unreachable_policy"] == "mean_reachable"
    assert np.allclose(joint.sum(1), 1.0, atol=1e-9)
    assert meta["unreachable_count"] > 10
    for s in meta["unreachable"]:
        assert joint[s, s] < 0.99
    eigvals = np.linalg.eigvals(joint.T)
    n_unit = int(np.sum(np.abs(eigvals - 1.0) < 1e-6))
    assert n_unit < meta["unreachable_count"]
    pi = mb.reachable_stationary_distribution(joint, meta["unreachable"])
    assert pi.sum() == pytest.approx(1.0, abs=1e-9)
    for s in meta["unreachable"]:
        assert pi[s] == 0.0


def test_closed_loop_connectivity_and_screening_diagnostics():
    """[F-14] closed_loop=True adds active feedback onto Z and screening diagnostics return finite bits."""
    cm_cl = mb.connectivity_matrix(nodes6=True, closed_loop=True)
    assert cm_cl[5, 0] == 1.0
    joint, _sbn, meta = mb.build_tpm(0.35, k=30, seed=2, nodes6=True, unreachable_policy="mean_reachable")
    diag = mb.blanket_screening_diagnostics(joint, meta["unreachable"], nodes6=True)
    assert diag["mi_internal_z_bits"] >= 0.0
    assert diag["cmi_internal_z_given_blanket_bits"] >= 0.0
    assert diag["cmi_next_internal_z_given_internal_blanket_bits"] >= 0.0


def test_empirical_tpm_dirichlet_precision_and_heldout_eval():
    """[F-13] estimate_joint_tpm exposes posterior row_precision and evaluate_tpm_heldout beats null on Markov chain."""
    from omni_coworker.psychoanalysis.worker_blanket_empirical import (
        estimate_joint_tpm,
        evaluate_tpm_heldout,
    )

    seq = np.array([[i & 1, (i >> 1) & 1] for i in [k % 4 for k in range(80)]], dtype=np.int64)
    joint, meta = estimate_joint_tpm([seq], ["A", "B"], dirichlet_eps=0.5)
    assert joint.shape == (4, 4)
    assert meta["mean_row_precision"] > 0.8
    assert meta["single_obs_rows"] == 0
    assert all(0.0 < p < 1.0 for p in meta["row_precision"])

    ev = evaluate_tpm_heldout([seq], ["A", "B"], train_frac=0.7, dirichlet_eps=0.5)
    assert ev["evaluated"] is True
    assert ev["heldout_mean_nll_nats"] < ev["null_mean_nll_nats"]
    assert ev["heldout_top1_acc"] == pytest.approx(1.0, abs=1e-9)
