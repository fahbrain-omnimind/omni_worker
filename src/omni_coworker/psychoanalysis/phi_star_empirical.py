"""phi_star_empirical.py — Gaussian Φ* (Oizumi et al. 2016) over continuous covariance.

English: reference NumPy implementation of the continuous Gaussian integrated
information Φ* (Oizumi, Amari, Hashimoto & Tokoro, 2016) computed directly from
a continuous covariance matrix of z-scored signals. No binarisation, no TPM,
no exponential ceiling — pure covariance algebra on the continuous signal.

This module is the Python **reference layer**: the Rust binding developed by
another agent must reproduce it exactly, and the parity is exercised
automatically by `tests/test_phi_star_parity.py` (numpy reference) plus
`tests/test_phi_star_empirical.py` (self-contained contract tests).

Epistemic status (`AGENTS.md` / OW-MATH-001):
    [EXP] outputs here are deterministic, machine-verified and tagged as an
          empirical proxy measure (never as an IIT-3.0 computation).
    [DADO] Φ* is derived from the covariance matrix via the closed-form
          log-determinant formula below; the null distribution is
          deterministically generated (no RNG).
    [LIMITE] Φ* gaussiano assumes linearity and Gaussianity — it is a proxy
          for IIT-3.0, not the exact measure; a finite window biases the
          covariance estimate.

pt-BR: implementação de referência NumPy do Φ* gaussiano a partir da matriz
    de covariância de sinais z-scored. Sem binarização, TPM ou teto
    exponencial. Camada de referência: o binding Rust deve ser idêntico.

API:
    zscore, covariance_matrix, phi_star_gaussian, phi_star_mip,
    surrogate_null_phi_star, compute_phi_star_report
"""
from __future__ import annotations

import logging
from collections.abc import Mapping, Sequence
from datetime import UTC, datetime
from typing import Any

import numpy as np

logger = logging.getLogger(__name__)

# Contract constants (idempotent vs the Rust binding)
_EPS = 1e-6
_MIN_SAMPLES = 30


# --------------------------------------------------------------------------
# helpers
# --------------------------------------------------------------------------
def _logdet(m: np.ndarray) -> float:
    """Log-determinant of *m*; NaN when singular / non-PD / non-finite.

    Uses Cholesky (`np.linalg.cholesky`) — parity with the Rust binding,
    which also fails on non-PD. `slogdet` is NOT sufficient: it reports a
    positive sign for non-PD matrices with an even number of negative
    eigenvalues (e.g. ``-I_4``).
    """
    if m.size == 0:
        return float("nan")
    try:
        L = np.linalg.cholesky(m)
    except np.linalg.LinAlgError:
        return float("nan")
    d = np.diag(L)
    if not np.all(np.isfinite(d)) or np.any(d <= 0.0):
        return float("nan")
    return float(2.0 * np.sum(np.log(d)))


def _jsonable(v: Any) -> Any:
    """Convert numpy / native scalars to JSON-ready Python scalars.

    NaN/Infinity would serialise to non-standard JSON (`NaN`/`Infinity`),
    so they are rendered as `null` — the parquet schema only accepts
    numeric or null cells.
    """
    if isinstance(v, np.integer):
        return int(v)
    if isinstance(v, np.floating):
        v = float(v)
    if isinstance(v, float) and not np.isfinite(v):
        return None
    return v


def _cut_str(names: Sequence[str], idx: Sequence[int]) -> str:
    """Render a bipartition as 'A=a+b+c|B=x+y', using node names."""
    a = [names[i] for i in idx]
    b = [nm for i, nm in enumerate(names) if i not in set(idx)]
    return f"A={'+'.join(a)}|B={'+'.join(b)}"


def _cut_indices(names: Sequence[str], idx: Sequence[int]) -> str:
    """Render a bipartition as 'A=[0,1]|B=[2,3]', using node indices (JSON)."""
    a = [int(i) for i in idx]
    b = [int(i) for i in range(len(names)) if i not in set(a)]
    return f"A=[{','.join(map(str, a))}]|B=[{','.join(map(str, b))}]"


# --------------------------------------------------------------------------
# core API
# --------------------------------------------------------------------------
def zscore(series: Mapping[str, Sequence[float]]) -> dict[str, np.ndarray]:
    """Z-score every column to mean 0 / unit variance (population std).

    [DADO] each column → mean 0, std 1. Columns whose std is 0 **or** that
    contain any NaN/Inf are returned as *all-NaN columns* and are marked
    for drop by `covariance_matrix` (the Gaussian Φ* model is undefined for
    degenerate or non-finite inputs).

    Raises ValueError if a column is not 1-D.
    """
    out: dict[str, np.ndarray] = {}
    for name, col in series.items():
        arr = np.asarray(col, dtype=float)
        if arr.ndim != 1:
            raise ValueError(
                f"series '{name}' must be a 1-D sequence, got ndim={arr.ndim}"
            )
        if not np.all(np.isfinite(arr)):
            out[name] = np.full(arr.shape, np.nan, dtype=float)
            continue
        sd = float(np.std(arr))
        if sd == 0.0 or not np.isfinite(sd):  # NOSONAR - exact zero/literal sentinel, not a measured-value equality
            out[name] = np.full(arr.shape, np.nan, dtype=float)
        else:
            out[name] = (arr - float(np.mean(arr))) / sd
    return out


def covariance_matrix(
    series: Mapping[str, Sequence[float]], min_samples: int = 30
) -> tuple[list[str], np.ndarray]:
    """Empirical covariance of aligned continuous (optionally z-scored) columns.

    English:
        * callers must pass cleaned series with **equal length** — no row-NaN
          alignment is performed (contract: "drop NaN rows? NÃO");
        * zero-variance and non-finite columns are dropped;
        * returns `(names, cov)` where `cov` is the sample covariance of the
          centred kept columns.

    Raises ValueError when:
        * any column has a different length from the others;
        * the aligned matrix has fewer than *min_samples* rows;
        * fewer than 2 valid columns (nodes) remain after cleaning.
    """
    if not isinstance(series, Mapping):
        raise TypeError(
            f"series must be a Mapping of name -> 1-D sequence, got {type(series).__name__}"
        )

    cols: list[np.ndarray] = []
    names: list[str] = []
    for name, col in series.items():
        arr = np.asarray(col, dtype=float)
        if arr.ndim != 1:
            raise ValueError(f"series '{name}' must be 1-D")
        if arr.shape[0] == 0:
            raise ValueError(f"series '{name}' is empty")
        cols.append(arr)
        names.append(name)

    if len({c.shape[0] for c in cols}) != 1:
        raise ValueError(
            "all series must have the same number of samples (no row alignment)"
        )

    t = cols[0].shape[0]
    if t < min_samples:
        raise ValueError(f"aligned matrix has {t} samples < min_samples={min_samples}")

    kept_names: list[str] = []
    kept: list[np.ndarray] = []
    for name, arr in zip(names, cols):
        if not np.all(np.isfinite(arr)):
            logger.debug("covariance_matrix: dropping non-finite column '%s'", name)
            continue
        sd = float(np.std(arr))
        if sd == 0.0:  # NOSONAR - exact zero/literal sentinel, not a measured-value equality
            logger.debug("covariance_matrix: dropping zero-variance column '%s'", name)
            continue
        kept_names.append(name)
        kept.append(arr)

    if len(kept_names) < 2:
        raise ValueError(
            f"fewer than 2 valid columns (nodes) after cleaning: {len(kept_names)}"
        )

    x = np.column_stack(kept)
    x = x - x.mean(axis=0)
    cov = (x.T @ x) / (x.shape[0] - 1)
    return kept_names, cov


def phi_star_gaussian(cov: np.ndarray, side_a: Sequence[int]) -> float:
    """Gaussian Φ* of a continuous z-scored covariance matrix for a bipartition.

    English: closed-form Φ* (Oizumi et al. 2016)

        Σ'   = Σ + 1e-6 · I_n
        Φ*   = 0.5 * ( logdet(Σ'_AA) + logdet(Σ'_BB) − logdet(Σ') )

    [DADO] computed from the covariance matrix; [LIMITE] assumes linearity and
    Gaussianity — a proxy, not IIT-3.0.

    Accepts a numpy array **or** a nested list as `cov`.

    Returns NaN (never raises) when the shape is wrong, `side_a` is inconsistent
    (out of range, duplicates) or any logdet is non-finite (degenerate /
    non-PD Σ', e.g. a non-PD input keeps a negative eigenvalue after the
    1e-6 regulariser).
    """
    m = np.asarray(cov, dtype=float)
    if m.ndim != 2 or m.shape[0] != m.shape[1] or m.shape[0] == 0:
        return float("nan")

    n = m.shape[0]
    a = np.asarray(side_a, dtype=int).ravel()
    if (
        a.size == 0
        or a.size >= n
        or np.any(a < 0)
        or np.any(a >= n)
        or np.unique(a).size != a.size
    ):
        return float("nan")

    idx_a = np.sort(a)
    idx_b = np.setdiff1d(np.arange(n), idx_a, assume_unique=False)

    try:
        mp = m + _EPS * np.eye(n, dtype=float)
        ld_a = _logdet(mp[np.ix_(idx_a, idx_a)])
        ld_b = _logdet(mp[np.ix_(idx_b, idx_b)])
        ld_ab = _logdet(mp)
    except np.linalg.LinAlgError:  # degenerate / non-finite input → NaN
        return float("nan")

    if not (np.isfinite(ld_a) and np.isfinite(ld_b) and np.isfinite(ld_ab)):
        return float("nan")

    return float(0.5 * (ld_a + ld_b - ld_ab))


def phi_star_mip(cov: np.ndarray) -> tuple[float, list[int]]:
    """Minimum Information Partition over bipartitions with node 0 in A.

    English: exhaustive search over all bipartitions A | B (A non-empty,
    B non-empty, node 0 ∈ A) of the covariance matrix; returns the minimum
    Φ* and the index list of A. The evaluated complex is the whole system
    (`major_complex` = all nodes) — the MIP is only the cut that minimises
    Φ*.

    [LIMITE] exhaustive: O(2^(n-1)); n > 10 raises ValueError (feasibility).

    Returns (NaN, []) when every bipartition is degenerate.

    Raises ValueError for structural errors (non-square, n < 2, n > 10) —
    symmetric with the Rust `Err` → `PyValueError` path.
    """
    m = np.asarray(cov, dtype=float)
    if m.ndim != 2 or m.shape[0] != m.shape[1]:
        raise ValueError("cov must be a square 2-D matrix")

    n = m.shape[0]
    if n > 10:
        raise ValueError(f"phi_star_mip requires n <= 10, got n={n}")
    if n < 2:
        raise ValueError(f"phi_star_mip requires n >= 2, got n={n}")

    best_phi = float("inf")
    best_a: list[int] = []

    # A = {0} ∪ S, S ranges over all subsets of {1..n-1} except the full
    # set (which would leave B empty). mask 0 (S = ∅) → A = {0},
    # B = all-minus-0 is valid.
    for mask in range((1 << (n - 1)) - 1):
        a = [0]
        for i in range(n - 1):
            if mask & (1 << i):
                a.append(i + 1)
        phi = phi_star_gaussian(m, a)
        # degenerate (NaN) bipartition is skipped
        if not np.isfinite(phi):
            continue
        if phi < best_phi:
            best_phi = phi
            best_a = a

    if best_a == []:
        return float("nan"), []
    return best_phi, best_a


def surrogate_null_phi_star(
    series: Mapping[str, Sequence[float]], k: int = 16
) -> tuple[float, float]:
    """Deterministic circular-shift surrogate null for Gaussian Φ*.

    English: for each replica r in 0..k-1 every column is shifted
    circularly by the same offset per node:

        step   = max(1, T // (n * k))
        offset = ((i + 1) * (r + 1) * step) % T

    rolling **all** nodes preserves the marginal autocorrelation of each
    node but destroys the cross-temporal alignment → every replica has
    Φ* ≈ 0 while the original has Φ* > 0. No RNG: fully deterministic.

    Returns (mean, std) of the k surrogate Φ* values.
    """
    names, _cov0 = covariance_matrix(series, min_samples=_MIN_SAMPLES)
    z = zscore(series)
    t = len(next(iter(z.values()))) if z else 0
    n = len(names)
    if n == 0 or k <= 0:
        return float("nan"), float("nan")

    step = max(1, t // (n * k))
    vals: list[float] = []

    for r in range(k):
        shifted: dict[str, np.ndarray] = {}
        for i, name in enumerate(names):
            offset = ((i + 1) * (r + 1) * step) % t
            shifted[name] = np.roll(z[name], offset)
        _, cov_r = covariance_matrix(shifted, min_samples=_MIN_SAMPLES)  # type: ignore[reportArgumentType]
        phi, _ = phi_star_mip(cov_r)
        vals.append(float(phi) if np.isfinite(phi) else float("nan"))

    vals = [v for v in vals if np.isfinite(v)]
    if not vals:
        return float("nan"), float("nan")
    return float(np.mean(vals)), float(np.std(vals))


def compute_phi_star_report(
    series: Mapping[str, Sequence[float]],
    *,
    layer: str,
    windows: tuple[int, int] | None = None,
    null_k: int = 16,
) -> dict[str, Any]:
    """Full Gaussian Φ* report, JSON-ready (schema consumed by
    `blanket_snapshot._walk_phi_nodes`).

    English pipeline:
        1. z-score every column (zero-variance / non-finite → all-NaN,
           marked for drop);
        2. empirical covariance over the aligned samples;
        3. per window (size, step): covariance over complete samples only,
           Φ* MIP and the circular-shift surrogate null (`null_k` replicas);
        4. aggregation into `overall`.

    Each window carries `major_complex`: *all* node names (the evaluated
    complex is the whole system — the MIP is the cut). `mip_cut` renders
    that cut with node names ("A=a+b|B=c+d").

    [LIMITE] Φ* gaussiano assumes linearity/Gaussianity — proxy, not IIT-3.0;
    finite windows bias the covariance estimate.

    [LIMITE] windows with < min_samples samples (or a degenerate covariance)
    are silently skipped. <2 valid windows → `windows: []` and
    `overall.phi_mean` = null with `reason`.
    """
    if windows is None:
        windows = (480, 240)
    if not isinstance(windows, (tuple, list)) or len(windows) != 2:
        raise ValueError("windows must be (size, step)")
    size, step = int(windows[0]), int(windows[1])
    if size <= 0 or step <= 0:
        raise ValueError("windows size and step must be positive")

    generated_at = datetime.now(UTC).isoformat()

    # ---- cleaning / alignment (same path as the Rust reference) ---------
    z = zscore(series)
    if not z:
        return _empty_report(generated_at, layer, "empty series")
    try:
        names, cov = covariance_matrix(z, min_samples=_MIN_SAMPLES)  # type: ignore[reportArgumentType]
    except ValueError as exc:
        return _empty_report(generated_at, layer, str(exc))

    t = len(next(iter(z.values())))
    dropped = [nm for nm in z if nm not in set(names)]
    mip_phi, mip_a = phi_star_mip(cov)

    # ---- per-window analysis ----------------------------------------------
    window_list: list[dict[str, Any]] = []
    phi_vals: list[float] = []
    null_vals: list[float] = []
    above_vals: list[float] = []

    for i0 in range(0, t - size + 1, step):
        i1 = i0 + size
        try:
            _wnames, wcov = covariance_matrix(  # type: ignore[reportArgumentType]
                {nm: z[nm][i0:i1] for nm in names}, min_samples=_MIN_SAMPLES
            )
            phi, mip_a = phi_star_mip(wcov)
            phi_null = surrogate_null_phi_star(  # type: ignore[reportArgumentType]
                {nm: z[nm][i0:i1] for nm in names}, k=null_k
            )[0]
        except ValueError:
            # window too small / degenerate → skip (contract)
            continue
        if not (np.isfinite(phi) and np.isfinite(phi_null)):
            continue
        above = 1.0 if phi > phi_null else 0.0

        window_list.append(
            {
                "window": [i0, i1],
                "phi": _jsonable(phi),
                "phi_null": _jsonable(phi_null),
                "phi_above_null": float(above),
                "mip_cut": _cut_str(_wnames, mip_a),
                "major_complex": list(_wnames),
                "n_nodes": len(_wnames),
            }
        )
        phi_vals.append(float(phi))
        null_vals.append(float(phi_null))
        above_vals.append(float(above))

    # ---- overall aggregation -------------------------------------------------
    n_valid = len(window_list)
    reason = None
    if n_valid < 2:
        reason = (
            f"fewer than 2 valid windows (requested size={size}, step={step}, "
            f"samples={t})"
        )

    overall = {
        "phi_mean": _jsonable(float(np.mean(phi_vals))) if phi_vals else None,
        "phi_null_mean": _jsonable(float(np.mean(null_vals))) if null_vals else None,
        "phi_above_null_mean": _jsonable(
            float(np.mean(above_vals))
        ) if above_vals else None,
        "mip_cut": _cut_str(names, mip_a) if np.isfinite(mip_phi) else None,
        "major_complex": list(names),
        "n_windows": n_valid,
        "phi_star_mip_full": _jsonable(mip_phi) if np.isfinite(mip_phi) else None,
        "cut_full": _cut_indices(names, mip_a) if mip_a else None,
    }
    if reason is not None:
        overall["reason"] = reason

    return {
        "generated_at": generated_at,
        "label": "[EXP]",
        "measure": "phi_star_gaussiano",
        "tpm_source": "continuous_covariance_empirical",
        "layer": layer,
        "nodes": list(names),
        "n_samples": int(t),
        "dropped_zero_variance": dropped,
        "windows": window_list,
        "overall": overall,
    }


def _empty_report(generated_at: str, layer: str, reason: str) -> dict[str, Any]:
    """Graceful empty report when the input cannot be aligned/cleaned."""
    return {
        "generated_at": generated_at,
        "label": "[EXP]",
        "measure": "phi_star_gaussiano",
        "tpm_source": "continuous_covariance_empirical",
        "layer": layer,
        "nodes": [],
        "n_samples": 0,
        "dropped_zero_variance": [],
        "windows": [],
        "overall": {
            "phi_mean": None,
            "phi_null_mean": None,
            "phi_above_null_mean": None,
            "mip_cut": None,
            "major_complex": [],
            "n_windows": 0,
            "phi_star_mip_full": None,
            "cut_full": None,
            "reason": reason,
        },
    }
