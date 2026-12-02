// SPDX-License-Identifier: Apache-2.0
// See LICENSE for additional Licensed under the Apache License, Version 2.0.
//! PyO3 bindings for Gaussian Φ* (`crate::phi_star`).
//!
//! Exposes flattened row-major `n × n` covariance entry points
//! (`phi_star_gaussian_py`, `phi_star_mip_py`) and `register(m)` for
//! inclusion in the `omnimind_kernel_compute` Python extension module.

use ndarray::ArrayView2;
use pyo3::exceptions::PyValueError;
use pyo3::prelude::*;

use crate::phi_star::{gaussian_phi_star, gaussian_phi_star_mip};

fn to_cov_view(cov: &[f64], n: usize) -> PyResult<ArrayView2<'_, f64>> {
    let expected = n
        .checked_mul(n)
        .ok_or_else(|| PyValueError::new_err("matrix dimension n*n overflowed usize"))?;
    if cov.len() != expected {
        return Err(PyValueError::new_err(format!(
            "cov length {} does not match n*n ({}*{}={})",
            cov.len(),
            n,
            n,
            expected
        )));
    }
    ArrayView2::from_shape((n, n), cov)
        .map_err(|e| PyValueError::new_err(format!("invalid covariance shape ({n}, {n}): {e}")))
}

/// Compute Gaussian Φ* (Oizumi et al. 2016) for an explicit bipartition.
///
/// Args:
///     cov (list[float]): Flattened row-major ``n x n`` covariance matrix
///         with ``len(cov) == n * n``.
///     n (int): Number of nodes (matrix dimension).
///     side_a (list[int]): Zero-based node indices belonging to side A;
///         the complement forms side B. Negative indices yield NaN.
///
/// Returns:
///     float: Gaussian Φ* in nats, or ``nan`` if the covariance matrix
///     (after ``1e-6 * I`` ridge) is non-positive-definite or ``side_a``
///     is not a valid proper subset of ``range(n)``.
///
/// Raises:
///     ValueError: If ``len(cov) != n * n``.
#[pyfunction]
pub fn phi_star_gaussian_py(cov: Vec<f64>, n: usize, side_a: Vec<isize>) -> PyResult<f64> {
    let view = to_cov_view(&cov, n)?;
    if side_a.iter().any(|&i| i < 0) {
        return Ok(f64::NAN);
    }
    let side_a: Vec<usize> = side_a.into_iter().map(|i| i as usize).collect();
    Ok(gaussian_phi_star(&view, &side_a))
}

/// Compute the Minimum Information Partition (MIP) Gaussian Φ* over all
/// non-trivial bipartitions with node 0 fixed in side A.
///
/// Args:
///     cov (list[float]): Flattened row-major ``n x n`` covariance matrix
///         with ``len(cov) == n * n``.
///     n (int): Number of nodes (``2 <= n <= 10``).
///
/// Returns:
///     tuple[float, list[int]]: ``(best_phi, side_a)`` achieving minimum Φ*.
///
/// Raises:
///     ValueError: If ``len(cov) != n * n`` or the core MIP solver fails
///         (e.g., ``n < 2``, ``n > 10``, or invalid input).
#[pyfunction]
pub fn phi_star_mip_py(cov: Vec<f64>, n: usize) -> PyResult<(f64, Vec<usize>)> {
    let view = to_cov_view(&cov, n)?;
    gaussian_phi_star_mip(&view).map_err(PyValueError::new_err)
}

/// Register the Gaussian Φ* PyO3 functions into the module.
pub fn register(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_function(wrap_pyfunction!(phi_star_gaussian_py, m)?)?;
    m.add_function(wrap_pyfunction!(phi_star_mip_py, m)?)?;
    Ok(())
}
