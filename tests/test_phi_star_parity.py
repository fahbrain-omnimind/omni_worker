"""Parity tests between Rust PyO3 Φ* bindings and Python numpy reference."""

from __future__ import annotations

import math

import numpy as np
import pytest

omnimind_kernel_compute = pytest.importorskip("omnimind_kernel_compute")


@pytest.fixture(autouse=True)
def _require_phi_star_bindings() -> None:
    if not hasattr(omnimind_kernel_compute, "phi_star_gaussian_py") or not hasattr(
        omnimind_kernel_compute, "phi_star_mip_py"
    ):
        pytest.skip(
            "phi_star_gaussian_py/phi_star_mip_py not yet exposed in installed "
            "omnimind_kernel_compute .so (pending lib.rs integration)"
        )


def _planted_6x6_cov() -> np.ndarray:
    """Deterministic SPD 6x6 covariance with two coupled 3-node clusters."""
    cov = np.eye(6, dtype=np.float64)
    # Cluster A: {0, 1, 2}
    for i in (0, 1, 2):
        for j in (0, 1, 2):
            if i != j:
                cov[i, j] = 0.65
    # Cluster B: {3, 4, 5}
    for i in (3, 4, 5):
        for j in (3, 4, 5):
            if i != j:
                cov[i, j] = 0.55
    # Weak cross-cluster bridge between node 2 and node 3
    cov[2, 3] = 0.12
    cov[3, 2] = 0.12
    return cov


def test_rust_identity_4x4_zero() -> None:
    cov_flat = np.eye(4, dtype=np.float64).ravel().tolist()
    for side_a in ([0], [0, 1], [0, 2, 3]):
        phi = omnimind_kernel_compute.phi_star_gaussian_py(cov_flat, 4, side_a)
        assert math.isfinite(phi)
        assert abs(phi) < 1e-9


def test_rust_block_diagonal_zero() -> None:
    cov = np.array(
        [
            [1.0, 0.6, 0.0, 0.0],
            [0.6, 1.0, 0.0, 0.0],
            [0.0, 0.0, 1.0, -0.4],
            [0.0, 0.0, -0.4, 1.0],
        ],
        dtype=np.float64,
    )
    phi = omnimind_kernel_compute.phi_star_gaussian_py(cov.ravel().tolist(), 4, [0, 1])
    assert math.isfinite(phi)
    assert abs(phi) < 1e-9


def test_rust_analytic_2x2() -> None:
    rho = 0.6
    eps = 1e-6
    cov = np.array([[1.0, rho], [rho, 1.0]], dtype=np.float64)
    expected = -0.5 * math.log(1.0 - (rho / (1.0 + eps)) ** 2)
    phi = omnimind_kernel_compute.phi_star_gaussian_py(cov.ravel().tolist(), 2, [0])
    assert abs(phi - expected) <= 1e-9


def test_rust_input_validation() -> None:
    with pytest.raises(ValueError):
        omnimind_kernel_compute.phi_star_gaussian_py([1.0, 0.0, 0.0], 2, [0])
    with pytest.raises(ValueError):
        omnimind_kernel_compute.phi_star_mip_py(np.eye(11).ravel().tolist(), 11)


def test_parity_planted_6x6_vs_numpy() -> None:
    phi_star_empirical = pytest.importorskip("omni_coworker.psychoanalysis.phi_star_empirical")

    cov = _planted_6x6_cov()
    cov_flat = cov.ravel().tolist()

    for side_a in ([0], [0, 1], [0, 1, 2], [0, 3, 5]):
        phi_rs = omnimind_kernel_compute.phi_star_gaussian_py(cov_flat, 6, side_a)
        phi_py = phi_star_empirical.phi_star_gaussian(cov, side_a)
        assert abs(phi_rs - phi_py) <= 1e-9, (
            f"cut={side_a}: rust={phi_rs} vs python={phi_py}"
        )

    mip_phi_rs, mip_a_rs = omnimind_kernel_compute.phi_star_mip_py(cov_flat, 6)
    mip_phi_py, mip_a_py = phi_star_empirical.phi_star_mip(cov)
    assert abs(mip_phi_rs - mip_phi_py) <= 1e-9
    assert sorted(mip_a_rs) == sorted(mip_a_py)
