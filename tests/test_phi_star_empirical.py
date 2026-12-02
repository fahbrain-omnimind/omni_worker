"""test_phi_star_empirical.py — self-contained contract tests for
omni_coworker.psychoanalysis.phi_star_empirical (pure synthetic NumPy).

No external data; deterministic seeds. The only dependency is numpy (+pytest).
"""
from __future__ import annotations

import math

import numpy as np
import pytest

from omni_coworker.psychoanalysis.phi_star_empirical import (
    compute_phi_star_report,
    covariance_matrix,
    phi_star_gaussian,
    phi_star_mip,
    surrogate_null_phi_star,
    zscore,
)


# ---------------------------------------------------------------- 1. identity
def test_identity_cut_zero():
    # Σ = I → Σ' = I + eps·I → every logdet cancels → Φ* = 0 for any cut
    cov = np.eye(4)
    for side in ([0], [0, 1], [0, 2, 3]):
        assert math.isclose(phi_star_gaussian(cov, side), 0.0, abs_tol=1e-12)


def test_block_diagonal_zero():
    # Σ' block-diagonal for a cut that separates the blocks → Φ* = 0
    cov = np.array(
        [
            [1.0, 0.9, 0.0, 0.0],
            [0.9, 1.0, 0.0, 0.0],
            [0.0, 0.0, 1.0, 0.8],
            [0.0, 0.0, 0.8, 1.0],
        ]
    )
    assert math.isclose(phi_star_gaussian(cov, [0, 1]), 0.0, abs_tol=1e-12)
    # A={0,2}|B={1,3} mixes blocks → Φ* > 0
    assert phi_star_gaussian(cov, [0, 2]) > 0.0


# ------------------------------------------------------------ 2. analytic 2×2
def test_analytic_2x2_correlation():
    # Σ = [[1, ρ],[ρ, 1]]; Σ' = Σ + eps·I → det(Σ') = (1+eps)² − ρ²
    # Φ* = 0.5*(2·log(1+eps) − log((1+eps)² − ρ²))
    #    = −0.5·log(1 − (ρ/(1+eps))²)
    rho = 0.6
    eps = 1e-6
    cov = np.array([[1.0, rho], [rho, 1.0]])
    expected = -0.5 * math.log(1.0 - (rho / (1.0 + eps)) ** 2)
    assert math.isclose(phi_star_gaussian(cov, [0]), expected, abs_tol=1e-12)


def test_phi_star_gaussian_accepts_list_input():
    # list as well as ndarray (contract: "cov entrada pode ser array ou lista")
    cov = [[1.0, 0.5], [0.5, 1.0]]
    expected = -0.5 * math.log(1.0 - (0.5 / (1.0 + 1e-6)) ** 2)
    assert math.isclose(phi_star_gaussian(cov, [0]), expected, abs_tol=1e-12)  # type: ignore[reportArgumentType]


# ------------------------------------------------------------ 3. planted MIP
def test_phi_star_mip_planted_4x4():
    # Two 2-node blocks (ρ=0.8) → the MIP separates them, Φ* = 0
    cov = np.array(
        [
            [1.0, 0.8, 0.0, 0.0],
            [0.8, 1.0, 0.0, 0.0],
            [0.0, 0.0, 1.0, 0.8],
            [0.0, 0.0, 0.8, 1.0],
        ]
    )
    phi, cut = phi_star_mip(cov)
    assert math.isclose(phi, 0.0, abs_tol=1e-12)
    assert sorted(cut) == [0, 1]  # node 0 ∈ A, separates the two blocks


def test_phi_star_mip_rejects_n_gt_10():
    with pytest.raises(ValueError):
        phi_star_mip(np.eye(11))


def test_phi_star_mip_rejects_structural_errors():
    # canonical parity with Rust Err → PyValueError
    with pytest.raises(ValueError):
        phi_star_mip(np.eye(1))  # n < 2
    with pytest.raises(ValueError):
        phi_star_mip(np.zeros((0, 0)))  # n = 0
    with pytest.raises(ValueError):
        phi_star_mip(np.ones((2, 3)))  # non-square


def test_phi_star_mip_n3_node_in_a_regression():
    # Regression: `range(1 << (n-1) - 1)` evaluated as 2^(n-2) and skipped
    # every cut with node n-1 in A. Here the MIP is {0,2}|{1} (mask=2).
    cov = np.array(
        [
            [1.0, 0.0, 0.8],
            [0.0, 1.0, 0.0],
            [0.8, 0.0, 1.0],
        ]
    )
    phi, cut = phi_star_mip(cov)
    assert math.isclose(phi, 0.0, abs_tol=1e-9)
    assert sorted(cut) == [0, 2]


def test_phi_star_gaussian_full_side_a_is_nan():
    # len(side_a) == n leaves B empty → invalid cut → NaN (not 0.0)
    cov = np.eye(3)
    assert math.isnan(phi_star_gaussian(cov, [0, 1, 2]))
    assert math.isnan(phi_star_gaussian(np.array([[1.0]]), [0]))


def test_non_pd_even_negative_eigenvalues_nan():
    # -I_4 is non-PD with an even number of negative eigenvalues —
    # slogdet reports det>0, Cholesky correctly rejects it.
    cov = -np.eye(4)
    assert math.isnan(phi_star_gaussian(cov, [0, 1]))
    phi, cut = phi_star_mip(cov)
    assert math.isnan(phi)
    assert cut == []


# ---------------------------------------------------------- 4. surrogate null
def test_surrogate_null_deterministic_and_strict():
    rng = np.random.default_rng(2026)
    t = 500
    base = rng.normal(0.0, 1.0, t)
    # strongly coupled pair → Φ* substantially positive
    x = np.column_stack([base, base * 3.0 + rng.normal(0, 0.05, t)])
    series = {f"n{i}": x[:, i] for i in range(2)}

    _names, cov = covariance_matrix(series)  # type: ignore[reportArgumentType]
    phi = phi_star_mip(cov)[0]
    assert phi > 0.0

    null1 = surrogate_null_phi_star(series, k=8)  # type: ignore[reportArgumentType]
    null2 = surrogate_null_phi_star(series, k=8)  # type: ignore[reportArgumentType]
    assert null1 == null2  # deterministic — no RNG anywhere
    assert null1[0] < phi  # null destroys cross-temporal alignment


# -------------------------------------------------------------- 5. report
def test_compute_phi_star_report_schema():
    rng = np.random.default_rng(7)
    t = 600
    base = rng.normal(0, 1, t)
    x = np.column_stack(
        [
            base,
            base * 0.9 + rng.normal(0, 0.1, t),
            base * 0.8 + rng.normal(0, 0.1, t),
            rng.normal(0, 1, t),  # independent module
        ]
    )
    series = {f"n{i}": x[:, i] for i in range(4)}

    report = compute_phi_star_report(series, layer="system", windows=(200, 100), null_k=4)  # type: ignore[reportArgumentType]

    assert report["label"] == "[EXP]"
    assert report["measure"] == "phi_star_gaussiano"
    assert report["tpm_source"] == "continuous_covariance_empirical"
    assert report["layer"] == "system"
    assert report["nodes"] == ["n0", "n1", "n2", "n3"]
    assert report["n_samples"] == t
    assert isinstance(report["dropped_zero_variance"], list)

    # sliding windows of size 200 / step 100 → 5 windows
    assert len(report["windows"]) == 5
    for w in report["windows"]:
        assert set(w) == {
            "window", "phi", "phi_null", "phi_above_null",
            "mip_cut", "major_complex", "n_nodes",
        }
        assert isinstance(w["phi_above_null"], float)
        assert w["phi_above_null"] in (0.0, 1.0)  # int → not bool (schema passthrough)
        assert w["major_complex"] == ["n0", "n1", "n2", "n3"]
        assert isinstance(w["mip_cut"], str) and "|" in w["mip_cut"]
        assert w["window"] == [w["window"][0], w["window"][0] + 200]

    o = report["overall"]
    assert set(o) >= {
        "phi_mean", "phi_null_mean", "phi_above_null_mean", "mip_cut",
        "major_complex", "n_windows", "phi_star_mip_full", "cut_full",
    }
    assert o["n_windows"] == 5
    assert isinstance(o["phi_mean"], float)
    assert isinstance(o["phi_above_null_mean"], float)
    assert 0.0 <= o["phi_above_null_mean"] <= 1.0
    # full-data MIP over the complete covariance
    assert o["phi_star_mip_full"] is not None and math.isfinite(o["phi_star_mip_full"])


def test_compute_phi_star_report_short_input_graceful():
    # insufficient samples → no windows, null aggregates, reason present
    series = {f"n{i}": [1.0, 2.0, 3.0] for i in range(3)}
    report = compute_phi_star_report(series, layer="system", windows=(200, 240))
    assert report["windows"] == []
    assert report["overall"]["phi_mean"] is None
    assert "reason" in report["overall"]


def test_covariance_matrix_zero_variance_dropped():
    rng = np.random.default_rng(0)
    t = 100
    # zero-variance column dropped; the two valid columns are independent
    series = {
        "a": [1.0] * t,
        "b": rng.normal(0.0, 1.0, t),
        "c": rng.normal(0.0, 1.0, t),
    }
    names, cov = covariance_matrix(series)
    assert names == ["b", "c"]  # 'a' dropped (zero variance)
    assert cov.shape == (2, 2)
    assert np.linalg.matrix_rank(cov) == 2


# -------------------------------------------------------------- 6. degenerate
def test_degenerate_covariance_returns_nan():
    # non-PD input → Σ' keeps a negative eigenvalue → logdet sign < 0 → NaN
    cov = np.array([[1.0, 2.0], [2.0, 1.0]])
    assert math.isnan(phi_star_gaussian(cov, [0]))
    phi, cut = phi_star_mip(cov)
    assert math.isnan(phi)
    assert cut == []

    # PSD (rank-deficient) input becomes PD after the 1e-6 regulariser → finite
    rank_one = np.array([[1.0, 1.0], [1.0, 1.0]])
    assert math.isfinite(phi_star_gaussian(rank_one, [0]))


def test_zscore_degenerate_and_nan_columns():
    series = {
        "a": [1.0, 1.0, 1.0],
        "b": [1.0, 2.0, 3.0],
        "c": [float("nan"), 2.0, 3.0],
    }
    out = zscore(series)
    assert np.isnan(out["a"]).all()          # zero variance → NaN column
    assert np.isnan(out["c"]).all()          # NaN input → NaN column
    assert np.isclose(out["b"].mean(), 0.0)
    assert math.isclose(float(np.std(out["b"])), 1.0)


def test_covariance_matrix_validation():
    with pytest.raises(ValueError):
        covariance_matrix({"a": [1.0, 2.0], "b": [1.0, 2.0, 3.0]})  # unequal length

    with pytest.raises(ValueError):
        # only one column has variance → fewer than 2 nodes
        covariance_matrix(
            {"a": [1.0, 2.0, 3.0], "b": [5.0, 5.0, 5.0], "c": [9.0, 9.0, 9.0]}
        )

    # wrong-shape covariance input → NaN, never exception
    assert math.isnan(phi_star_gaussian(np.eye(3), []))
    assert math.isnan(phi_star_gaussian(np.eye(3), [0, 1, 2, 3]))
    assert math.isnan(phi_star_gaussian(np.eye(3), [0, 0]))
    assert math.isnan(phi_star_gaussian(np.ones((2, 2, 2)), [0]))
