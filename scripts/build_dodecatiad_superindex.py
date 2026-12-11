#!/usr/bin/env python3
"""Zero-Download Upstream Dodecatiad Topological Super-Index Engine (v1.0.0-pilot).

Streams Parquet files directly from Hugging Face via HTTP Range requests
(`HfFileSystem` + `pyarrow.parquet.ParquetFile`) in constant RAM (<250 MB)
and emits a compact topological super-index in Dodecatiad language
(`D12 / D13 / D15 / D27 / Q19` + `SVNS (T, I, F, C)` + `TensorSketcher 8192D`)
respecting `dodecatiad_translation_contract_v1`:
  - raw_payload_is_primary_evidence = True
  - single_truth_mode = False
  - index_identity_across_versions_forbidden = True
  - strict visibility boundary (private repos NEVER written to public catalog)

Designed to evolve incrementally:
  - `--pilot` runs Phase 1 across 5 representative public datasets + T1/T2/T3 tests
  - `--repos <repo1> <repo2> ...` appends/updates specific datasets
  - `--layer-depth` (1=file-level, 2=row-group-level) supports finer progressive scans
  - `--upload-repo fabricioslv/omnimind-dodecatiad-topological-superindex` pushes upstream
"""

from __future__ import annotations

import argparse
import hashlib
import json
import logging
import math
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from huggingface_hub import HfApi, HfFileSystem
from scipy.stats import ks_2samp, mannwhitneyu

logger = logging.getLogger(__name__)

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT / "src") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "src"))

from omni_coworker.security.paths import confine_path

ENGINE_VERSION = "1.1.0-phase2"
CONTRACT_VERSION = "dodecatiad_translation_contract_v1"

DEFAULT_SCHEMA_INV = Path("/content/omni_worker/data/hf_parquet_schemas_20261206.json")
DEFAULT_OUT_DIR = Path("/content/omni_worker/data/dodecatiad_superindex_pilot")


def classify_repo(repo_id: str, cols: list[str]) -> tuple[str, str]:
    """Deterministic family + epistemic_class classifier aligned with dodecatiad_translation_contract_v1."""
    r = repo_id.lower()
    c_str = " ".join(c.lower() for c in cols)
    if any(k in r for k in ("audio", "gwosc", "gravitational-wave")):
        return "waveform_strain_acoustic", "B_homomorphic_structural"
    if any(k in r for k in ("lhc", "40mhz", "quantum-anomaly")):
        return "hep_particle_cascade", "A_native_physical"
    if any(k in r for k in ("gaia", "desi", "sdss", "rubin", "euclid", "mars-")):
        return "astro_catalog_sky", "B_homomorphic_structural"
    if any(k in r for k in ("eeg", "fmri", "mri", "meg", "bican", "bha2", "allen", "organoid", "linnarsson", "barseq", "visium", "fci-rat", "spimquant", "neuro-bio")):
        return "neuro_timeseries_fmri_eeg", "A_native_physical"
    if any(k in r for k in ("384d", "neuro-nano", "vetorizado")) or "embedding" in c_str or "vector_384" in c_str:
        return "vector_embeddings_384d", "C_structural_formal_projection"
    if any(k in r for k in ("admissibility", "dodecatiad", "retired-bodies", "colab-baseline")):
        return "sovereign_runtime_telemetry", "A_native_physical"
    if any(k in r for k in ("gwas", "dengue", "nanocarrier", "pbpk", "biohub", "multimorbidity", "chimera")):
        return "bio_genomics_structural", "B_homomorphic_structural"
    if any(k in r for k in ("geo", "zenodo")):
        return "geo_spatial", "C_structural_formal_projection"
    return "tabular_general", "C_structural_formal_projection"

D12_DIM = 12
D13_DIM = 13
D15_DIM = 15
D27_DIM = 27
Q19_DIM = 19
Q19_P1 = 17
Q19_P2 = 19

PILOT_REPOS: list[tuple[str, str, str]] = [
    ("fabricioslv/omnimind-cosmophysics-audio-parquets", "waveform_strain_acoustic", "B_homomorphic_structural"),
    ("fabricioslv/omnimind-rem-eeg-parquets", "neuro_timeseries_fmri_eeg", "A_native_physical"),
    ("fabricioslv/omnimind-gaia-dr4-milkyway", "astro_catalog_sky", "B_homomorphic_structural"),
    ("fabricioslv/unsupervised-new-physics-40mhz", "hep_particle_cascade", "A_native_physical"),
    ("fabricioslv/omnimind-public-bio-neuro-384d", "vector_embeddings_384d", "C_structural_formal_projection"),
]

_Q19_W_CACHE: np.ndarray | None = None


def _q19_matrix() -> np.ndarray:
    """Exact twin-prime harmonic matrix W (19 x 42), p1=17, p2=19 (parity with clic_tfds_adapter.py)."""
    global _Q19_W_CACHE
    if _Q19_W_CACHE is None:
        i_norm = np.arange(Q19_DIM, dtype=np.float64).reshape(-1, 1) / Q19_DIM
        j_norm = np.arange(D15_DIM + D27_DIM, dtype=np.float64).reshape(1, -1) / (D15_DIM + D27_DIM)
        _Q19_W_CACHE = np.sin(2.0 * math.pi * (Q19_P1 * i_norm + Q19_P2 * j_norm))
    return _Q19_W_CACHE


def project_q19(d15: np.ndarray, d27: np.ndarray) -> np.ndarray:
    """Twin-prime projection from D15 (15) + D27 (27) = 42D -> L1-normalized Q19 (19D)."""
    d_concat = np.concatenate([np.asarray(d15, dtype=np.float64), np.asarray(d27, dtype=np.float64)])
    q19_unnorm = _q19_matrix() @ d_concat
    q19_state = np.abs(q19_unnorm)
    return q19_state / (float(q19_state.sum()) + 1e-10)


class NumpyTensorSketcher:
    """CPU-pure deterministic 8192D FFT circular-convolution TensorSketcher (seed=42, NumPy parity)."""

    def __init__(self, dim: int = 8192, seed: int = 42) -> None:
        self.dim = dim
        rng = np.random.default_rng(seed)
        self.dims = {"d13": D13_DIM, "d15": D15_DIM, "d27": D27_DIM, "q19": Q19_DIM}
        self.hashes: dict[str, np.ndarray] = {}
        self.signs: dict[str, np.ndarray] = {}
        for name, size in self.dims.items():
            self.hashes[name] = rng.integers(0, dim, size=size)
            self.signs[name] = (rng.integers(0, 2, size=size) * 2 - 1).astype(np.float32)

    def _sketch_one(self, vec: np.ndarray, name: str) -> np.ndarray:
        out = np.zeros(self.dim, dtype=np.float32)
        v = np.asarray(vec, dtype=np.float32)[: self.dims[name]]
        if v.size < self.dims[name]:
            v = np.pad(v, (0, self.dims[name] - v.size))
        np.add.at(out, self.hashes[name], self.signs[name] * v)
        return out

    def compress(self, d13: np.ndarray, d15: np.ndarray, d27: np.ndarray, q19: np.ndarray) -> np.ndarray:
        fft_prod = None
        for name, vec in (("d13", d13), ("d15", d15), ("d27", d27), ("q19", q19)):
            f_s = np.fft.rfft(self._sketch_one(vec, name))
            fft_prod = f_s if fft_prod is None else (fft_prod * f_s)
        return np.fft.irfft(fft_prod, n=self.dim).astype(np.float32)


def _extract_numeric_matrix(df: pd.DataFrame, max_cols: int = 64) -> tuple[np.ndarray, float]:
    """Extract a clean (N, D) float64 matrix from tabular or list-embedding columns + missing fraction."""
    # Check for list/array embedding columns first (e.g., 384D vectors)
    for col in df.columns:
        if any(k in col.lower() for k in ("embedding", "vector")):
            first = df[col].dropna().iloc[0] if not df[col].dropna().empty else None
            if isinstance(first, (list, np.ndarray)) and len(first) >= 8:
                arr = np.vstack([np.asarray(x, dtype=np.float64) for x in df[col].dropna().iloc[:512]])
                arr = np.nan_to_num(arr, nan=0.0, posinf=0.0, neginf=0.0)
                return arr[:, : min(arr.shape[1], max_cols)], 0.0

    num_df = df.select_dtypes(include=[np.number])
    if num_df.shape[1] == 0:
        # Fallback: hash-length features from text columns
        lens = np.column_stack([df[c].astype(str).str.len().to_numpy(dtype=np.float64) for c in df.columns[:min(12, len(df.columns))]])
        return lens, 0.0

    num_df = num_df.iloc[:, :max_cols]
    total_cells = max(1, num_df.size)
    missing_frac = float(num_df.isna().sum().sum()) / float(total_cells)
    arr = num_df.to_numpy(dtype=np.float64, copy=True)
    arr = np.nan_to_num(arr, nan=0.0, posinf=0.0, neginf=0.0)
    return arr, missing_frac


def compute_dodecatiad_signature(
    mat: np.ndarray,
    missing_frac: float,
    sketcher: NumpyTensorSketcher,
) -> dict[str, Any]:
    """Compute D12/D13/D15/D27/Q19 + SVNS (T,I,F,C) + spectral entropy + PR + 8192D sketch summary."""
    n_rows, n_cols = mat.shape
    # Standardize columns robustly
    med = np.median(mat, axis=0)
    iqr = np.percentile(mat, 75, axis=0) - np.percentile(mat, 25, axis=0)
    std = np.std(mat, axis=0)
    scale = np.where(iqr > 1e-9, iqr, np.where(std > 1e-9, std, 1.0))
    z = np.clip((mat - med) / scale, -10.0, 10.0)

    # SVD spectral profile for D12 (12D) + PR + spectral entropy
    z_centered = z - np.mean(z, axis=0, keepdims=True)
    _, s_vals, _ = np.linalg.svd(z_centered, full_matrices=False)
    eig = (s_vals ** 2) + 1e-15
    p_eig = eig / float(eig.sum())
    pr_effective = float(1.0 / np.sum(p_eig ** 2))
    spectral_entropy = float(-np.sum(p_eig * np.log2(p_eig)) / max(1.0, math.log2(len(p_eig))))

    # D12: 12-bin normalized spectral/energy profile
    if len(p_eig) >= D12_DIM:
        bins = np.array_split(p_eig, D12_DIM)
        d12 = np.array([float(b.sum()) for b in bins], dtype=np.float64)
    else:
        d12 = np.pad(p_eig, (0, D12_DIM - len(p_eig)))
    d12 = d12 / (float(d12.sum()) + 1e-12)

    # Boundary coordinate for D13: tail/outlier energy fraction (|z| > 3)
    outlier_frac = float(np.mean(np.abs(z) > 3.0))
    d13 = np.concatenate([d12, [outlier_frac]])

    # 3 lateral/dispersion coordinates for D15:
    #   [col_corr_abs_mean, kurtosis_squash, row_energy_asymmetry]
    if n_cols >= 2:
        corr = np.corrcoef(z_centered, rowvar=False)
        corr = np.nan_to_num(corr, nan=0.0)
        off_diag = np.abs(corr[~np.eye(n_cols, dtype=bool)])
        col_corr_mean = float(np.mean(off_diag)) if off_diag.size else 0.0
    else:
        col_corr_mean = 0.0
    kurt = float(np.mean(z ** 4))
    kurt_squash = float(math.tanh(kurt / 10.0))
    row_energy = np.mean(z ** 2, axis=1)
    half = max(1, n_rows // 2)
    e1 = float(np.mean(row_energy[:half]))
    e2 = float(np.mean(row_energy[half:])) if n_rows > 1 else e1
    asym = abs(e1 - e2) / (e1 + e2 + 1e-9)
    d15 = np.concatenate([d12, [col_corr_mean, kurt_squash, asym]])

    # 15 temporal/positional envelope sectors for D27 (12 + 15 = 27)
    splits = np.array_split(row_energy, 15)
    phi15 = np.array([float(np.mean(sp)) if len(sp) > 0 else 0.0 for sp in splits], dtype=np.float64)
    phi15 = phi15 / (float(phi15.sum()) + 1e-12)
    d27 = np.concatenate([d12, phi15])

    # Q19 twin-prime projection
    q19 = project_q19(d15, d27)

    # SVNS (T, I, F, C=min(T,F)):
    #   T = structural coherence (1 - missing_frac) * (1 - 0.5*spectral_entropy)
    #   I = indeterminacy (spectral_entropy * 0.7 + missing_frac * 0.3)
    #   F = anomaly/conflict pressure (outlier_frac * 0.6 + asym * 0.4)
    svns_t = float(np.clip((1.0 - missing_frac) * (1.0 - 0.5 * spectral_entropy), 0.0, 1.0))
    svns_i = float(np.clip(0.7 * spectral_entropy + 0.3 * missing_frac, 0.0, 1.0))
    svns_f = float(np.clip(0.6 * outlier_frac + 0.4 * asym, 0.0, 1.0))
    svns_c = float(min(svns_t, svns_f))

    # TensorSketcher 8192D
    sketch = sketcher.compress(d13, d15, d27, q19)
    sketch_sha = hashlib.sha256(np.round(sketch, 5).tobytes()).hexdigest()

    # Explicit Negative (M_-): what the low-rank / single-version reading leaves unread
    top4_energy = float(np.sum(p_eig[: min(4, len(p_eig))]))
    residual_energy_unexplained = float(np.clip(1.0 - top4_energy, 0.0, 1.0))
    # Cross-version discordance between spectral D12 (resampled to 15) and temporal phi15
    d12_15 = np.interp(np.linspace(0, 1, 15), np.linspace(0, 1, D12_DIM), d12)
    d12_15 = d12_15 / (float(d12_15.sum()) + 1e-12)
    cross_version_discordance = float(0.5 * np.sum(np.abs(d12_15 - phi15)))
    # Structured negative: high unexplained energy yet low entropy (not white noise!)
    negative_structuredness = float(residual_energy_unexplained * (1.0 - spectral_entropy))

    return {
        "d12_vec": d12.astype(np.float32).tolist(),
        "d13_vec": d13.astype(np.float32).tolist(),
        "d15_vec": d15.astype(np.float32).tolist(),
        "d27_vec": d27.astype(np.float32).tolist(),
        "q19_vec": q19.astype(np.float32).tolist(),
        "svns_T": round(svns_t, 5),
        "svns_I": round(svns_i, 5),
        "svns_F": round(svns_f, 5),
        "svns_C": round(svns_c, 5),
        "spectral_entropy": round(spectral_entropy, 5),
        "pr_effective": round(pr_effective, 4),
        "residual_energy_unexplained": round(residual_energy_unexplained, 5),
        "cross_version_discordance": round(cross_version_discordance, 5),
        "negative_structuredness": round(negative_structuredness, 5),
        "sketch_8192_sha256": sketch_sha,
        "sketch_norm": round(float(np.linalg.norm(sketch)), 5),
        "sketch_std": round(float(np.std(sketch)), 6),
        "_sketch_raw": sketch,
    }


def scan_repo_streaming(
    fs: HfFileSystem,
    api: HfApi,
    repo_id: str,
    payload_family: str,
    epistemic_class: str,
    sketcher: NumpyTensorSketcher,
    max_files: int = 8,
    max_rows_per_file: int = 2048,
    layer_depth: int = 1,
    allow_private: bool = False,
    skip_keys: set[tuple[str, str, int]] | None = None,
) -> list[dict[str, Any]]:
    info = api.dataset_info(repo_id)
    is_private = bool(getattr(info, "private", False))
    if is_private and not allow_private:
        raise PermissionError(f"Refusing to index private dataset {repo_id} into public super-index!")

    tree = list(api.list_repo_tree(repo_id, repo_type="dataset", recursive=True))
    pq_files = [f for f in tree if hasattr(f, "path") and f.path.endswith(".parquet")]
    if len(pq_files) > max_files:
        idxs = np.linspace(0, len(pq_files) - 1, max_files, dtype=int)
        pq_files = [pq_files[i] for i in idxs]

    rows_out: list[dict[str, Any]] = []
    for fobj in pq_files:
        fpath = fobj.path
        try:
            with fs.open(f"datasets/{repo_id}/{fpath}", "rb") as fh:
                pf = pq.ParquetFile(fh)
                num_rows = pf.metadata.num_rows
                num_cols = len(pf.schema_arrow.names)
                n_rgs = pf.metadata.num_row_groups
                if num_rows == 0 or num_cols == 0 or n_rgs == 0:
                    continue
                schema_sig = "|".join(f"{n}:{t}" for n, t in zip(pf.schema_arrow.names, pf.schema_arrow.types))
                schema_sha = hashlib.sha256(schema_sig.encode("utf-8")).hexdigest()[:16]
                # Layer 1: first batch (fast); Layer 2: up to 3 stratified row-groups (start, mid, end)
                if layer_depth >= 2 and n_rgs >= 3:
                    rg_idxs = sorted({0, n_rgs // 2, n_rgs - 1})
                else:
                    rg_idxs = [0]

                # Column-pruned HTTP Range projection (avoids downloading 16,384-col wide files!)
                all_names = list(pf.schema_arrow.names)
                if len(all_names) > 64:
                    col_idxs = np.linspace(0, len(all_names) - 1, 64, dtype=int)
                    sel_cols = [all_names[i] for i in sorted(set(col_idxs.tolist()))]
                else:
                    sel_cols = all_names

                for rg_idx in rg_idxs:
                    if skip_keys and (repo_id, fpath, rg_idx) in skip_keys:
                        continue
                    if rg_idx == 0:
                        batch_iter = pf.iter_batches(batch_size=min(max_rows_per_file, num_rows), columns=sel_cols)
                        tbl = next(batch_iter)
                        df = tbl.to_pandas()
                    else:
                        tbl = pf.read_row_group(rg_idx, columns=sel_cols)
                        if tbl.num_rows > max_rows_per_file:
                            tbl = tbl.slice(0, max_rows_per_file)
                        df = tbl.to_pandas()
                    mat, missing_frac = _extract_numeric_matrix(df)
                    if mat.shape[0] < 2 or mat.shape[1] < 1:
                        continue
                    sig = compute_dodecatiad_signature(mat, missing_frac, sketcher)
                    rows_out.append({
                        "engine_version": ENGINE_VERSION,
                        "contract_version": CONTRACT_VERSION,
                        "layer_depth": layer_depth,
                        "row_group_idx": rg_idx,
                        "indexed_utc": datetime.now(UTC).isoformat(),
                        "repo_id": repo_id,
                        "visibility": "private" if is_private else "public",
                        "file_path": fpath,
                        "payload_family": payload_family,
                        "epistemic_class": epistemic_class,
                        "num_rows_total": int(num_rows),
                        "num_rows_sampled": int(mat.shape[0]),
                        "num_cols": int(num_cols),
                        "schema_sha256": schema_sha,
                        "raw_hf_uri": f"hf://datasets/{repo_id}/{fpath}",
                        **sig,
                    })
                    print(f"  [OK] {repo_id}/{fpath} [rg={rg_idx}] (rows={num_rows}, sampled={mat.shape[0]}, PR={sig['pr_effective']:.2f}, H={sig['spectral_entropy']:.3f})", flush=True)
        except (OSError, json.JSONDecodeError, KeyError, ValueError) as exc:
            logger.warning("Failed to process %s/%s: %s", repo_id, fpath, exc)
            print(f"  [WARN] {repo_id}/{fpath}: {exc}", flush=True)
    return rows_out


def _cos_sim(a: np.ndarray, b: np.ndarray) -> float:
    na, nb = float(np.linalg.norm(a)), float(np.linalg.norm(b))
    if na < 1e-12 or nb < 1e-12:
        return 0.0
    return float(np.dot(a, b) / (na * nb))


def run_falsifiable_tests(records: list[dict[str, Any]], seed: int = 42) -> dict[str, Any]:
    """Run T1 (Domain Separability), T2 (Q19 Real vs Column-Permuted Null), T3 (TensorSketcher Non-Collapse)."""
    rng = np.random.default_rng(seed)

    # T1: Same-family vs cross-family cosine similarity on D15 + Q19
    same_q19, diff_q19 = [], []
    same_d15, diff_d15 = [], []
    for i in range(len(records)):
        for j in range(i + 1, len(records)):
            c_q = _cos_sim(np.asarray(records[i]["q19_vec"]), np.asarray(records[j]["q19_vec"]))
            c_d = _cos_sim(np.asarray(records[i]["d15_vec"]), np.asarray(records[j]["d15_vec"]))
            if records[i]["payload_family"] == records[j]["payload_family"]:
                same_q19.append(c_q)
                same_d15.append(c_d)
            else:
                diff_q19.append(c_q)
                diff_d15.append(c_d)

    u_q19, p_q19 = mannwhitneyu(same_q19, diff_q19, alternative="greater") if (same_q19 and diff_q19) else (0.0, 1.0)
    u_d15, p_d15 = mannwhitneyu(same_d15, diff_d15, alternative="greater") if (same_d15 and diff_d15) else (0.0, 1.0)

    # T2: Q19 Real vs Permuted D15⊕D27 Null (KS test on entropy & L1 divergence)
    real_q19_ent = []
    null_q19_ent = []
    l1_divs = []
    for r in records:
        q_real = np.asarray(r["q19_vec"], dtype=np.float64)
        real_q19_ent.append(float(-np.sum(q_real * np.log2(q_real + 1e-12))))
        d15 = np.asarray(r["d15_vec"], dtype=np.float64)
        d27 = np.asarray(r["d27_vec"], dtype=np.float64)
        d_perm = rng.permutation(np.concatenate([d15, d27]))
        q_null = project_q19(d_perm[:D15_DIM], d_perm[D15_DIM:])
        null_q19_ent.append(float(-np.sum(q_null * np.log2(q_null + 1e-12))))
        l1_divs.append(float(np.sum(np.abs(q_real - q_null))))
    ks_stat, ks_p = ks_2samp(real_q19_ent, null_q19_ent)

    # T3: TensorSketcher 8192D Non-Collapse
    sketches = [r["_sketch_raw"] for r in records]
    unique_hashes = len({r["sketch_8192_sha256"] for r in records})
    sk_cos = [_cos_sim(sketches[i], sketches[j]) for i in range(len(sketches)) for j in range(i + 1, len(sketches))]
    norms = [float(np.linalg.norm(s)) for s in sketches]

    return {
        "n_files_indexed": len(records),
        "n_families": len({r["payload_family"] for r in records}),
        "T1_domain_separability": {
            "d15_same_family_cos_mean": round(float(np.mean(same_d15)), 5) if same_d15 else None,
            "d15_diff_family_cos_mean": round(float(np.mean(diff_d15)), 5) if diff_d15 else None,
            "d15_mwu_u": float(u_d15),
            "d15_mwu_p": float(p_d15),
            "q19_same_family_cos_mean": round(float(np.mean(same_q19)), 5) if same_q19 else None,
            "q19_diff_family_cos_mean": round(float(np.mean(diff_q19)), 5) if diff_q19 else None,
            "q19_mwu_u": float(u_q19),
            "q19_mwu_p": float(p_q19),
            "verdict": "PASS" if (p_d15 < 0.01 or p_q19 < 0.01) else "INCONCLUSIVE",
        },
        "T2_q19_real_vs_permuted_null": {
            "real_q19_entropy_mean": round(float(np.mean(real_q19_ent)), 5),
            "null_q19_entropy_mean": round(float(np.mean(null_q19_ent)), 5),
            "mean_l1_divergence": round(float(np.mean(l1_divs)), 5),
            "ks_stat": round(float(ks_stat), 5),
            "ks_p": float(ks_p),
            "verdict": "PASS" if float(np.mean(l1_divs)) > 0.10 else "COLLAPSE_WARNING",
        },
        "T3_tensor_sketcher_8192d_non_collapse": {
            "unique_hashes": unique_hashes,
            "total_records": len(records),
            "pairwise_cos_mean": round(float(np.mean(sk_cos)), 5) if sk_cos else None,
            "pairwise_cos_max": round(float(np.max(sk_cos)), 5) if sk_cos else None,
            "norm_min": round(float(np.min(norms)), 5),
            "norm_max": round(float(np.max(norms)), 5),
            "verdict": "PASS" if (unique_hashes == len(records) and float(np.min(norms)) > 0.0 and (not sk_cos or float(np.mean(sk_cos)) < 0.95)) else "COLLAPSE_WARNING",
        },
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Dodecatiad Topological Super-Index Engine (Zero-Download Upstream)")
    ap.add_argument("--pilot", action="store_true", help="Run Phase 1 Pilot across 5 representative public datasets")
    ap.add_argument("--phase2-public", action="store_true", help="Run Phase 2 across all 46 public HF Parquet datasets")
    ap.add_argument("--schema-inv", type=Path, default=DEFAULT_SCHEMA_INV, help="HF Parquet schema inventory JSON")
    ap.add_argument("--layer-depth", type=int, default=1, choices=(1, 2), help="1=file-level, 2=stratified row-groups")
    ap.add_argument("--max-files", type=int, default=4, help="Max Parquet files sampled per repo")
    ap.add_argument("--max-rows", type=int, default=2048, help="Max rows streamed per Parquet file")
    ap.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR)
    ap.add_argument("--upload-repo", type=str, default="", help="Optional HF dataset repo to publish public super-index")
    args = ap.parse_args()

    try:
        out_dir = confine_path(args.out_dir, default=DEFAULT_OUT_DIR)
    except ValueError as exc:
        print(f"Erro: {exc}", file=sys.stderr)
        return 2
    out_dir.mkdir(parents=True, exist_ok=True)
    fs = HfFileSystem()
    api = HfApi()
    sketcher = NumpyTensorSketcher(dim=8192, seed=42)

    if args.phase2_public:
        try:
            schema_inv = confine_path(args.schema_inv, default=DEFAULT_SCHEMA_INV)
        except ValueError as exc:
            print(f"Erro: {exc}", file=sys.stderr)
            return 2
        inv = json.loads(schema_inv.read_text(encoding="utf-8"))
        targets = []
        for item in inv:
            if item.get("private"):
                continue
            s = item.get("sample_schema") or {}
            if s.get("num_rows", 0) < 2 or s.get("num_cols", 0) < 1:
                continue
            cols = [c[0] for c in (s.get("cols_head") or [])]
            fam, ep = classify_repo(item["id"], cols)
            targets.append((item["id"], fam, ep))
        print(f"[PHASE 2] Targeting {len(targets)} public HF Parquet datasets (layer_depth={args.layer_depth}, max_files={args.max_files})", flush=True)
    else:
        targets = PILOT_REPOS

    all_records: list[dict[str, Any]] = []
    for repo_id, fam, ep_cls in targets:
        print(f"\n>>> Streaming {repo_id} [{fam} | {ep_cls}]", flush=True)
        recs = scan_repo_streaming(
            fs, api, repo_id, fam, ep_cls, sketcher,
            max_files=args.max_files, max_rows_per_file=args.max_rows,
            layer_depth=args.layer_depth, allow_private=False,
        )
        all_records.extend(recs)

    tests = run_falsifiable_tests(all_records)
    tests_name = "phase2_public_falsifiable_tests_20261206.json" if args.phase2_public else "pilot_falsifiable_tests_20261206.json"
    tests_path = out_dir / tests_name
    tests_path.write_text(json.dumps(tests, indent=2, ensure_ascii=False), encoding="utf-8")

    # Strip raw numpy sketch before Parquet serialization
    clean_records = [{k: v for k, v in r.items() if k != "_sketch_raw"} for r in all_records]
    df_out = pd.DataFrame(clean_records)
    pq_path = out_dir / "superindex_catalog.parquet"
    df_out.to_parquet(pq_path, index=False, compression="zstd")
    print(f"\n[DONE] Saved {len(df_out)} super-index rows across {df_out['repo_id'].nunique()} repos -> {pq_path} ({pq_path.stat().st_size} bytes)")
    print(json.dumps(tests, indent=2))

    if args.upload_repo:
        api.create_repo(repo_id=args.upload_repo, repo_type="dataset", private=False, exist_ok=True)
        for p in (pq_path, tests_path):
            api.upload_file(
                path_or_fileobj=str(p),
                path_in_repo=p.name,
                repo_id=args.upload_repo,
                repo_type="dataset",
                commit_message=f"feat(superindex): upload {p.name} ({ENGINE_VERSION}, {len(df_out)} rows, {df_out['repo_id'].nunique()} public repos)",
            )
        print(f"[HF] Uploaded public super-index to https://huggingface.co/datasets/{args.upload_repo}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
