"""Real physical and neurobiological noise streams (no PRNG fallback).

Provides zero-mean, unit-variance real perturbation vectors backed by:
1. ``neuro``: Human/animal REM EEG LFP & spectral residuals from
   ``staging/rem_parquets/rem_eeg_1hz_states.parquet``.
2. ``soma``: Live Linux kernel Pressure Stall Information (``/proc/pressure/*``),
   CPU stat counters (``/proc/stat``), and nanosecond clock jitter.

Raises ``RealNoiseError`` if no real source can be read; never silently falls
back to pseudo-random number generators.
"""

from __future__ import annotations

import os
import time
from pathlib import Path

import numpy as np

from .probe import _psi_probe

_REPO_ROOT = Path(__file__).resolve().parents[3]
_DEFAULT_REM_PARQUET = _REPO_ROOT / "staging" / "rem_parquets" / "rem_eeg_1hz_states.parquet"
_NEURO_CACHE: np.ndarray | None = None


class RealNoiseError(RuntimeError):
    """Raised when a real physical or neurobiological noise source is unavailable."""


def _load_neuro_matrix(parquet_path: Path | None = None) -> np.ndarray:
    """Load and standardize real REM EEG LFP/spectral series into a 1-D pool."""
    global _NEURO_CACHE
    if parquet_path is None and _NEURO_CACHE is not None:
        return _NEURO_CACHE

    path = parquet_path or Path(os.environ.get("OMNI_REAL_NOISE_PARQUET", str(_DEFAULT_REM_PARQUET)))
    if not path.exists():
        raise RealNoiseError(f"Real neuro noise parquet not found: {path}")

    import pyarrow.parquet as pq

    cols = ["lfp_mean", "lfp_std", "p_delta", "p_theta", "p_alpha", "p_beta", "p_gamma"]
    table = pq.read_table(path, columns=cols)
    arr = np.column_stack([table[c].to_numpy(zero_copy_only=False).astype(np.float64) for c in cols])
    # Log-compress spectral power columns (indices 2..6) before standardization.
    arr[:, 2:] = np.log1p(np.maximum(arr[:, 2:], 0.0))
    # First-difference along time to extract innovations (zero-mean fluctuations).
    diff = np.diff(arr, axis=0)
    mask = np.all(np.isfinite(diff), axis=1)
    diff = diff[mask]
    if diff.size == 0:
        raise RealNoiseError(f"Real neuro noise parquet produced no finite innovations: {path}")

    mean = np.mean(diff, axis=0, keepdims=True)
    std = np.std(diff, axis=0, keepdims=True)
    std = np.where(std > 1e-12, std, 1.0)
    standardized = np.clip((diff - mean) / std, -5.0, 5.0).ravel()

    if parquet_path is None:
        _NEURO_CACHE = standardized
    return standardized


def _sample_soma_block(size: int) -> np.ndarray:
    """Read live Linux somatic counters (PSI + /proc/stat + clock jitter)."""
    psi = _psi_probe()
    proc_stat_path = Path("/proc/stat")
    if not psi and not proc_stat_path.exists():
        raise RealNoiseError("Neither /proc/pressure/* nor /proc/stat is readable for soma noise")

    raw_vals: list[float] = []
    if psi:
        for domain in ("cpu", "io", "memory"):
            dom_data = psi.get(domain, {})
            for kind in ("some", "full"):
                metrics = dom_data.get(kind, {})
                for key in ("avg10", "avg60", "total"):
                    if key in metrics:
                        raw_vals.append(float(metrics[key]))

    if proc_stat_path.exists():
        first_line = proc_stat_path.read_text(encoding="utf-8", errors="ignore").splitlines()[0]
        for tok in first_line.split()[1:]:
            if tok.isdigit():
                raw_vals.append(float(tok))

    # Measure real nanosecond scheduler/hardware timing jitter across brief reads.
    prev = time.perf_counter_ns()
    jitters: list[float] = []
    target_jitters = max(size, 32)
    for _ in range(target_jitters):
        now = time.perf_counter_ns()
        jitters.append(float(now - prev))
        prev = now

    combined = np.array(jitters, dtype=np.float64)
    if raw_vals:
        # Modulate jitter innovations by live kernel counter hash phases (no PRNG).
        phase = sum((i + 1) * v for i, v in enumerate(raw_vals))
        idx = np.arange(len(combined), dtype=np.float64)
        combined = combined + 0.05 * np.std(combined) * np.sin(idx + (phase % 6.283185307179586))

    std = float(np.std(combined))
    if std <= 1e-12:
        combined = np.diff(np.concatenate([combined, combined[:1]]))
        std = float(np.std(combined)) or 1.0
    return np.clip((combined - float(np.mean(combined))) / std, -5.0, 5.0)


class RealNoiseStream:
    """Streaming real-world perturbation generator (neuro or host soma)."""

    def __init__(self, source: str = "auto", parquet_path: Path | None = None) -> None:
        if source not in ("auto", "neuro", "soma"):
            raise ValueError(f"Unknown real noise source: {source!r}")

        self.provenance: str
        if source == "neuro":
            self._pool = _load_neuro_matrix(parquet_path)
            self.provenance = "neuro:rem_eeg_1hz"
        elif source == "soma":
            self._pool = _sample_soma_block(4096)
            self.provenance = "soma:psi_proc"
        else:
            try:
                self._pool = _load_neuro_matrix(parquet_path)
                self.provenance = "neuro:rem_eeg_1hz"
            except RealNoiseError:
                self._pool = _sample_soma_block(4096)
                self.provenance = "soma:psi_proc"

        # Anchor starting offset to live nanosecond clock modulo pool length.
        self._cursor = time.perf_counter_ns() % len(self._pool)

    def next_vector(self, dim: int, scale: float = 1.0) -> np.ndarray:
        """Return a real perturbation vector of shape ``(dim,)`` scaled by ``scale``."""
        if dim <= 0:
            return np.empty(0, dtype=np.float64)
        n = len(self._pool)
        if dim <= n - self._cursor:
            chunk = self._pool[self._cursor : self._cursor + dim]
            self._cursor = (self._cursor + dim) % n
        else:
            indices = (np.arange(dim) + self._cursor) % n
            chunk = self._pool[indices]
            self._cursor = int((self._cursor + dim) % n)
        return chunk * float(scale)

    def next_list(self, dim: int, scale: float = 1.0) -> list[float]:
        """Return ``next_vector(dim, scale)`` as a Python list of floats."""
        return [float(x) for x in self.next_vector(dim, scale)]

    def sample_scalar(self, scale: float = 1.0) -> float:
        """Return a single real scalar sample scaled by ``scale``."""
        val = float(self._pool[self._cursor])
        self._cursor = (self._cursor + 1) % len(self._pool)
        return val * float(scale)
