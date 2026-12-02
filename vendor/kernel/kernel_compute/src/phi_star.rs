// SPDX-License-Identifier: Apache-2.0
// See LICENSE for additional Licensed under the Apache License, Version 2.0.
/// Gaussian Φ* (Phi-star) implementation for IIT 4.0.
///
/// Implements the Gaussian Φ* metric from Oizumi et al. (2016) as the
/// cheap online metric — O(n³) linear algebra, no exponential ceiling of PyPhi.
///
/// Given covariance matrix Σ (n×n) of continuous z-scored signals and a
/// bipartition side_a (indices of nodes in side A; side B = complement):
///
/// Σ'   = Σ + 1e-6 · I_n            (ridge on FULL matrix before extracting submatrices)
/// Σ'_AA = principal submatrix of Σ' on indices A
/// Σ'_BB = principal submatrix of Σ' on indices B
///
/// phi_star(Σ, A) = 0.5 * ( logdet(Σ'_AA) + logdet(Σ'_BB) − logdet(Σ') )
///
/// This equals the Gaussian mutual information across the cut (≥ 0; = 0 iff independent).
/// logdet uses manual Cholesky decomposition (no external linalg deps).
/// If det ≤ 0 or not PD → returns f64::NAN (no panic, caller decides).

use ndarray::{Array2, ArrayView2};

const RIDGE: f64 = 1e-6;

/// Computes log-determinant of a symmetric positive-definite matrix using
/// Cholesky decomposition. Returns NaN if matrix is not PD.
fn logdet_cholesky(mat: &ArrayView2<f64>) -> f64 {
    let n = mat.nrows();
    if n == 0 || n != mat.ncols() {
        return f64::NAN;
    }

    // Copy to owned matrix for in-place Cholesky
    let mut l = mat.to_owned();

    // Manual Cholesky decomposition: A = L * L^T
    for j in 0..n {
        // Diagonal element
        let mut sum = l[[j, j]];
        for k in 0..j {
            let val = l[[j, k]];
            sum -= val * val;
        }
        if !sum.is_finite() || sum <= 0.0 {
            return f64::NAN;
        }
        l[[j, j]] = sum.sqrt();

        // Off-diagonal elements
        for i in (j + 1)..n {
            let mut sum = l[[i, j]];
            for k in 0..j {
                sum -= l[[i, k]] * l[[j, k]];
            }
            l[[i, j]] = sum / l[[j, j]];
        }
    }

    // logdet = 2 * sum(log(diag(L)))
    let mut logdet = 0.0;
    for i in 0..n {
        logdet += 2.0 * l[[i, i]].ln();
    }
    if logdet.is_finite() {
        logdet
    } else {
        f64::NAN
    }
}

/// Extracts principal submatrix from a symmetric matrix given indices.
fn principal_submatrix(mat: &ArrayView2<f64>, indices: &[usize]) -> Array2<f64> {
    let k = indices.len();
    let mut sub = Array2::zeros((k, k));
    for (i, &row_idx) in indices.iter().enumerate() {
        for (j, &col_idx) in indices.iter().enumerate() {
            sub[[i, j]] = mat[[row_idx, col_idx]];
        }
    }
    sub
}

/// Φ* for an explicit bipartition. Returns NaN if covariance is degenerate.
///
/// # Arguments
/// * `cov` - Square covariance matrix (n×n) of z-scored continuous signals
/// * `side_a` - Indices of nodes in side A (non-empty, proper subset of [0, n))
///
/// # Returns
/// * Φ* value in nats, or NaN if the covariance matrix (with ridge) is not PD
pub fn gaussian_phi_star(cov: &ArrayView2<f64>, side_a: &[usize]) -> f64 {
    let n = cov.nrows();
    if n == 0 || n != cov.ncols() {
        return f64::NAN;
    }
    if side_a.is_empty() || side_a.len() >= n {
        return f64::NAN;
    }

    // Validate side_a indices
    let mut seen = vec![false; n];
    for &idx in side_a {
        if idx >= n || seen[idx] {
            return f64::NAN;
        }
        seen[idx] = true;
    }

    // Build side_b (complement)
    let side_b: Vec<usize> = (0..n).filter(|&i| !seen[i]).collect();

    // Add ridge to full covariance matrix
    let mut cov_ridge = cov.to_owned();
    for i in 0..n {
        cov_ridge[[i, i]] += RIDGE;
    }

    let cov_ridge_view = cov_ridge.view();

    // Extract submatrices
    let sub_aa = principal_submatrix(&cov_ridge_view, side_a);
    let sub_bb = principal_submatrix(&cov_ridge_view, &side_b);

    // Compute log-determinants
    let logdet_aa = logdet_cholesky(&sub_aa.view());
    let logdet_bb = logdet_cholesky(&sub_bb.view());
    let logdet_full = logdet_cholesky(&cov_ridge_view);

    if logdet_aa.is_nan() || logdet_bb.is_nan() || logdet_full.is_nan() {
        return f64::NAN;
    }

    0.5 * (logdet_aa + logdet_bb - logdet_full)
}

/// Φ* of the Minimum Information Partition (MIP): minimum over all non-trivial
/// bipartitions with node 0 fixed in side A (avoids A|B ≡ B|A).
///
/// # Returns
/// * `Ok((best_value, side_a_indices))` — best Φ* and the side A indices achieving it
/// * `Err(String)` if n > 10 or n < 2
///
/// Enumerates 2^(n−1)−1 bipartitions (bitmask, node 0 always in A).
/// n > 10 → Err (prohibitive cost by contract).
/// Deterministic: same input → same output (tie-breaking by smaller bitmask).
pub fn gaussian_phi_star_mip(
    cov: &ArrayView2<f64>,
) -> Result<(f64, Vec<usize>), String> {
    let n = cov.nrows();
    if n != cov.ncols() {
        return Err("Covariance matrix must be square".to_string());
    }
    if n < 2 {
        return Err("Need at least 2 nodes for bipartition".to_string());
    }
    if n > 10 {
        return Err("n > 10: MIP enumeration cost prohibitive".to_string());
    }

    // Pre-compute ridge-augmented covariance
    let mut cov_ridge = cov.to_owned();
    for i in 0..n {
        cov_ridge[[i, i]] += RIDGE;
    }
    let cov_ridge_view = cov_ridge.view();

    // Full-matrix logdet is partition-independent; if it is degenerate no
    // bipartition can produce a valid Φ*.
    let logdet_full = logdet_cholesky(&cov_ridge_view);
    if logdet_full.is_nan() {
        return Ok((f64::NAN, vec![]));
    }

    let total_masks = 1usize << (n - 1); // node 0 fixed in A
    let mut best_phi = f64::INFINITY;
    let mut best_mask = usize::MAX;

    // Enumerate all 2^(n-1)-1 non-trivial bipartitions: mask bit (i-1)
    // corresponds to node i (node 0 always in A). mask=0 → A={0};
    // mask=total_masks-1 would leave B empty and is excluded by the range.
    for mask in 0..total_masks - 1 {
        // Build side_a (node 0 + masked nodes) and side_b (unmasked nodes 1..n)
        let mut side_a = Vec::with_capacity(n);
        side_a.push(0);
        let mut side_b = Vec::with_capacity(n - 1);
        for i in 1..n {
            if mask & (1 << (i - 1)) != 0 {
                side_a.push(i);
            } else {
                side_b.push(i);
            }
        }

        let sub_aa = principal_submatrix(&cov_ridge_view, &side_a);
        let sub_bb = principal_submatrix(&cov_ridge_view, &side_b);

        let logdet_aa = logdet_cholesky(&sub_aa.view());
        let logdet_bb = logdet_cholesky(&sub_bb.view());

        if logdet_aa.is_nan() || logdet_bb.is_nan() {
            continue; // Skip degenerate partitions
        }

        let phi = 0.5 * (logdet_aa + logdet_bb - logdet_full);

        // Deterministic tie-breaking: smaller mask wins
        if phi < best_phi || (phi == best_phi && mask < best_mask) {
            best_phi = phi;
            best_mask = mask;
        }
    }

    if !best_phi.is_finite() {
        // Every partition degenerate → canonical (NaN, []) per contract
        return Ok((f64::NAN, vec![]));
    }

    // Reconstruct best side_a from best_mask
    let mut best_side_a = vec![0];
    for i in 1..n {
        if best_mask & (1 << (i - 1)) != 0 {
            best_side_a.push(i);
        }
    }

    Ok((best_phi, best_side_a))
}

#[cfg(test)]
mod tests {
    use super::*;
    use ndarray::arr2;

    #[test]
    fn test_identity_covariance_zero_phi() {
        // cov = I_n → phi_star = 0 for any cut (within 1e-9)
        for n in 2..6 {
            let cov = Array2::eye(n);
            let side_a = vec![0];
            let phi = gaussian_phi_star(&cov.view(), &side_a);
            assert!((phi - 0.0).abs() < 1e-9, "n={n}, phi={phi}");
        }
    }

    #[test]
    fn test_block_diagonal_aligned_cut() {
        // Block-diagonal covariance → phi_star ≈ 0 for cuts aligned to blocks
        // Two independent 2-node blocks: [[1, 0.5], [0.5, 1]] ⊕ [[1, 0.5], [0.5, 1]]
        let cov = arr2(&[
            [1.0, 0.5, 0.0, 0.0],
            [0.5, 1.0, 0.0, 0.0],
            [0.0, 0.0, 1.0, 0.5],
            [0.0, 0.0, 0.5, 1.0],
        ]);
        // Cut separating the two blocks: A={0,1}, B={2,3}
        let side_a = vec![0, 1];
        let phi = gaussian_phi_star(&cov.view(), &side_a);
        assert!((phi - 0.0).abs() < 1e-9, "phi={phi}");
    }

    #[test]
    fn test_equicorrelation_analytic() {
        // Equicorrelation matrix with ρ between two groups
        // Group A: 2 nodes, Group B: 2 nodes, ρ within groups, 0 between
        // Σ = [[1, ρ, 0, 0], [ρ, 1, 0, 0], [0, 0, 1, ρ], [0, 0, ρ, 1]]
        // For cut A={0,1}, B={2,3}: Σ_AA = [[1,ρ],[ρ,1]], Σ_BB = same, Σ_full = blockdiag
        // logdet(Σ_AA) = log(1-ρ²), logdet(Σ_BB) = log(1-ρ²), logdet(Σ) = 2*log(1-ρ²)
        // phi* = 0.5 * (log(1-ρ²) + log(1-ρ²) - 2*log(1-ρ²)) = 0
        let rho = 0.3;
        let cov = arr2(&[
            [1.0, rho, 0.0, 0.0],
            [rho, 1.0, 0.0, 0.0],
            [0.0, 0.0, 1.0, rho],
            [0.0, 0.0, rho, 1.0],
        ]);
        let side_a = vec![0, 1];
        let phi = gaussian_phi_star(&cov.view(), &side_a);
        assert!((phi - 0.0).abs() < 1e-9, "phi={phi}");

        // Now test cross-group correlation: ρ between groups, 0 within
        // Σ = [[1, 0, ρ, ρ], [0, 1, ρ, ρ], [ρ, ρ, 1, 0], [ρ, ρ, 0, 1]]
        // For cut A={0,1}, B={2,3} with cross-correlation:
        // Σ_AA = I₂, Σ_BB = I₂, Σ_full has cross terms
        // Expected phi* = 0.5 * (0 + 0 - logdet(Σ_full))
        // logdet(Σ_full) for this matrix with ρ=0.3:
        // Using block matrix determinant formula for [[I, ρJ], [ρJ, I]] where J = ones(2,2)
        // det = det(I - ρ² J J) = det(I - 2ρ² J) ... simpler: eigenvalues
        // Actually for this specific structure, we can derive:
        // But let's just test it produces a reasonable positive value
        let rho = 0.3;
        let cov_cross = arr2(&[
            [1.0, 0.0, rho, rho],
            [0.0, 1.0, rho, rho],
            [rho, rho, 1.0, 0.0],
            [rho, rho, 0.0, 1.0],
        ]);
        let phi_cross = gaussian_phi_star(&cov_cross.view(), &side_a);
        assert!(phi_cross > 0.0, "Cross-group correlation should yield positive phi*");
        assert!(phi_cross.is_finite(), "phi* should be finite");
    }

    #[test]
    fn test_mip_small_matrix() {
        // 4×4 matrix with known MIP
        // Two pairs with internal correlation, no cross-correlation
        let cov = arr2(&[
            [1.0, 0.8, 0.0, 0.0],
            [0.8, 1.0, 0.0, 0.0],
            [0.0, 0.0, 1.0, 0.8],
            [0.0, 0.0, 0.8, 1.0],
        ]);
        let result = gaussian_phi_star_mip(&cov.view());
        assert!(result.is_ok());
        let (phi, side_a) = result.unwrap();
        // MIP should be the cut separating the two correlated pairs: A={0,1} or A={2,3}
        // But node 0 fixed in A, so A={0,1}
        assert!((phi - 0.0).abs() < 1e-9, "MIP phi should be ~0, got {phi}");
        assert_eq!(side_a, vec![0, 1], "Expected side_a=[0,1], got {side_a:?}");
    }

    #[test]
    fn test_mip_n_gt_10_error() {
        let cov = Array2::eye(11);
        let result = gaussian_phi_star_mip(&cov.view());
        assert!(result.is_err());
        assert!(result.unwrap_err().contains("n > 10"));
    }

    #[test]
    fn test_mip_n_lt_2_error() {
        let cov = Array2::eye(1);
        let result = gaussian_phi_star_mip(&cov.view());
        assert!(result.is_err());
        assert!(result.unwrap_err().contains("at least 2"));
    }

    #[test]
    fn test_non_square_covariance() {
        let cov = arr2(&[[1.0, 0.5], [0.5, 1.0], [0.0, 0.0]]); // 3×2
        let phi = gaussian_phi_star(&cov.view(), &[0]);
        assert!(phi.is_nan(), "Non-square covariance should return NaN");
    }

    #[test]
    fn test_degenerate_covariance_nan() {
        // Singular covariance (rank 1)
        let cov = arr2(&[
            [1.0, 1.0, 1.0],
            [1.0, 1.0, 1.0],
            [1.0, 1.0, 1.0],
        ]);
        let phi = gaussian_phi_star(&cov.view(), &[0]);
        // With ridge 1e-6, the matrix becomes PD, so phi should be finite
        // But if we test without ridge conceptually... actually ridge makes it PD
        assert!(phi.is_finite(), "Degenerate cov with ridge should be finite");

        // Test truly non-PD (negative eigenvalue) - but covariance should be PSD
        // Let's test with a matrix that has negative eigenvalue
        let cov_bad = arr2(&[
            [1.0, 2.0],
            [2.0, 1.0],
        ]);
        // This has eigenvalues 3 and -1, not a valid covariance
        let phi_bad = gaussian_phi_star(&cov_bad.view(), &[0]);
        // With ridge, diagonal becomes 1+1e-6, still not PD (eigvals ~3+1e-6, -1+1e-6)
        // Cholesky will fail and return NaN
        assert!(phi_bad.is_nan(), "Non-PD matrix should return NaN");
    }

    #[test]
    fn test_invalid_side_a() {
        let cov = Array2::eye(4);
        // Empty side_a
        let phi = gaussian_phi_star(&cov.view(), &[]);
        assert!(phi.is_nan());
        // Full side_a
        let phi = gaussian_phi_star(&cov.view(), &[0, 1, 2, 3]);
        assert!(phi.is_nan());
        // Out of bounds
        let phi = gaussian_phi_star(&cov.view(), &[0, 4]);
        assert!(phi.is_nan());
        // Duplicates
        let phi = gaussian_phi_star(&cov.view(), &[0, 0]);
        assert!(phi.is_nan());
    }

    #[test]
    fn test_logdet_cholesky_known() {
        // 2x2 matrix with known determinant
        // [[a, b], [b, a]] has det = a² - b²
        // logdet = 2 * log(a - b) + 2 * log(a + b)? No, Cholesky:
        // L = [[sqrt(a), 0], [b/sqrt(a), sqrt(a - b²/a)]]
        // diag(L) = [sqrt(a), sqrt(a - b²/a)]
        // logdet = 2 * (0.5*log(a) + 0.5*log(a - b²/a)) = log(a * (a - b²/a)) = log(a² - b²)
        let mat = arr2(&[[4.0, 1.0], [1.0, 4.0]]);
        let logdet = logdet_cholesky(&mat.view());
        let expected = (4.0 * 4.0 - 1.0 * 1.0_f64).ln(); // log(15)
        assert!((logdet - expected).abs() < 1e-12, "logdet={logdet}, expected={expected}");
    }

    #[test]
    fn test_deterministic_mip_tiebreaking() {
        // Matrix where multiple cuts give same phi*
        // Identity matrix: all cuts give phi* = 0
        let cov = Array2::eye(4);
        let result = gaussian_phi_star_mip(&cov.view()).unwrap();
        let (phi, side_a) = result;
        assert!((phi - 0.0).abs() < 1e-9);
        // mask=0 → A={0} is the smallest mask and wins the tie-break
        assert_eq!(side_a, vec![0]);
    }

    #[test]
    fn test_mip_n2_single_cut() {
        // n=2 has exactly one bipartition: {0}|{1}
        let cov = arr2(&[[1.0, 0.6], [0.6, 1.0]]);
        let (phi, side_a) = gaussian_phi_star_mip(&cov.view()).unwrap();
        assert!(phi.is_finite() && phi > 0.0);
        assert_eq!(side_a, vec![0]);
    }

    #[test]
    fn test_mip_all_degenerate_returns_nan_empty() {
        // All-NaN covariance → no valid partition → canonical (NaN, [])
        let cov = Array2::from_elem((3, 3), f64::NAN);
        let (phi, side_a) = gaussian_phi_star_mip(&cov.view()).unwrap();
        assert!(phi.is_nan());
        assert!(side_a.is_empty());
    }
}