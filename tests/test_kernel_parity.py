"""Rust <-> Python parity and contract gate for all 6 compiled kernel crates."""

from __future__ import annotations

import math

import pytest


def test_kernel_compute_maat_and_phi_parity():
    kc = pytest.importorskip("omnimind_kernel_compute")
    from omni_coworker.kernel_hooks.compute import maat_balance

    for phi_a, psi, eps in [(0.7, 0.5, 0.2), (0.0, 0.0, 1.0), (1.0, 1.0, 0.0), (0.62, 0.41, 0.35)]:
        rust_v = float(kc.compute_maat_balance(phi_a, psi, eps))
        phi_ref = max(0.0, float(phi_a))
        psi_ref = max(0.0, min(1.0, float(psi)))
        eps_ref = max(0.0, min(1.0, float(eps)))
        dyad = max(0.0, min(1.0, (psi_ref + eps_ref) / 2.0))
        py_v = max(0.0, min(1.0, 1.0 - min(1.0, abs(phi_ref - dyad) / max(1.0, phi_ref))))
        hook_v = maat_balance(phi_a, psi, eps)
        assert abs(rust_v - py_v) <= 1e-12
        assert abs(hook_v - rust_v) <= 1e-12

    assert abs(float(kc.clamp_phi_nats(-1.0)) - 0.0) <= 1e-12
    assert abs(float(kc.clamp_phi_nats(1_000_000.0)) - 774480.0) <= 1e-12
    assert 0.0 <= float(kc.normalize_phi(0.06)) <= 1.0


def test_metrics_cosine_and_sarannya_parity():
    met = pytest.importorskip("omnimind_metrics")
    a = [1.0, 2.0, 3.0, -1.5]
    b = [0.5, -1.0, 2.0, 0.5]
    rust_cos = float(met.cosine_similarity(a, b))
    dot = sum(x * y for x, y in zip(a, b, strict=True))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    py_cos = dot / (na * nb)
    assert abs(rust_cos - py_cos) <= 1e-6

    t, i_val, f = 0.7, 0.2, 0.1
    rust_sar = float(met.calculate_sarannya_entropy(t, i_val, f))
    py_sar = 1.0 - ((t - f) ** 2) * (1.0 - i_val)
    assert abs(rust_sar - py_sar) <= 1e-6


def test_freud10d_entropic_expectation_kuramoto_contracts():
    fr = pytest.importorskip("omnimind_freud10d")
    em = pytest.importorskip("omnimind_entropic_memory")
    ex = pytest.importorskip("omnimind_expectation_rs")
    ku = pytest.importorskip("omnimind_sovereign_kuramoto")

    app = fr.Freud10DApparatus()
    vals = fr.freudian_values_from_state(app.state_vector())
    assert isinstance(vals, dict)
    for key in ("phi", "psi", "sigma", "epsilon", "omega", "lambda_", "zeta"):
        assert key in vals
        assert math.isfinite(float(vals[key]))

    mem_state = em.state_from_age(12.0, 24.0, 0.4, 3)
    assert isinstance(mem_state, dict)
    assert "retention_priority" in mem_state

    h = ex.health()
    assert h is True
    pred = ex.predict([0.01] * 256)
    assert len(pred) == 256
    assert all(math.isfinite(float(v)) for v in pred)

    solver = ku.SovereignKuramotoSolver(
        [1.0, 1.1, 0.9, 1.05, 0.95, 1.02],
        [0.2] * 36,
        [0.0, 0.2, 0.4, 0.6, 0.8, 1.0],
    )
    solver.run(10, 0.05)
    r_pair = float(solver.order_parameter_pair())
    assert 0.0 <= r_pair <= 1.0 + 1e-9
