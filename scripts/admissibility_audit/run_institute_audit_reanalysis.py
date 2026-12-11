#!/usr/bin/env python3
"""Reanalysis addressing Active Inference Institute audit notes [F-04..F-08].

Reproducible directly from the public Hugging Face dataset:
  fabricioslv-omnimind/omnimind-admissibility-experiment-data

1. [F-04] Audits raw `phi` scale vs clamped `phi_normalized`.
2. [F-05] Recomputes matching validation (psi, sigma diffs) using quantile bins
   of `log10(max(1.0, phi))` and `epsilon` (no saturated `phi_normalized`).
3. [F-06..F-08] Runs 2,500 cluster-preserving circular-shift permutations for
   `phase_lock_score` around the 8 merged A_h episodes (14 events +/- 50 cycles),
   using standard weighted pooled SD for Cohen's d and uncontaminated controls
   for the episode-level paired t-test.
"""

from __future__ import annotations

import argparse
import json
import sys
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

HF_BASE_URL = (
    "https://huggingface.co/datasets/fabricioslv-omnimind/"
    "omnimind-admissibility-experiment-data/resolve/main/canonical_bank/sources"
)
DEFAULT_CACHE_DIR = Path.home() / ".cache" / "omnimind_public_repro"
OUT_JSON = Path(__file__).resolve().parent / "institute_audit_reanalysis_latest.json"

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT / "src") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "src"))

from omni_coworker.security.paths import confine_path

AH_CYCLES = [
    27762, 27845, 27853, 27869, 27872, 27894, 28156,
    28560, 28901, 33857, 35189, 35193, 49294, 68361,
]
AH_WINDOW = 50


def resolve_parquet(filename: str, cache_dir: Path, force_download: bool = False) -> Path:
    """Resolve parquet from local cache or download directly from public Hugging Face URL."""
    # cache_dir is confined by main() via confine_path(default=DEFAULT_CACHE_DIR).
    cache_dir.mkdir(parents=True, exist_ok=True)  # NOSONAR - caller-confined cache_dir; mkdir is not the write sink
    target = cache_dir / filename
    if target.exists() and not force_download:
        return target
    url = f"{HF_BASE_URL}/{filename}"
    req = urllib.request.Request(url, headers={"User-Agent": "OmniMind-PublicRepro/1.0"})
    with urllib.request.urlopen(req, timeout=120) as resp:
        target.write_bytes(resp.read())
    return target


def audit_phi_outliers(snap: pd.DataFrame) -> dict:
    phi = pd.to_numeric(snap["phi"], errors="coerce").dropna()
    phi_norm = pd.to_numeric(snap["phi_normalized"], errors="coerce").dropna()
    return {
        "n_rows": len(phi),
        "phi_min": float(phi.min()),
        "phi_median": float(phi.median()),
        "phi_p99": float(np.percentile(phi, 99)),
        "phi_max": float(phi.max()),
        "n_gt_1e6": int((phi > 1e6).sum()),
        "n_gt_1e12": int((phi > 1e12).sum()),
        "phi_normalized_clamped_1_count": int((phi_norm >= 1.0 - 1e-12).sum()),
    }


def recompute_matching_validation(snap: pd.DataFrame, seed: int = 42) -> dict:
    rng = np.random.default_rng(seed)
    df = snap[["cycle", "phi", "psi", "sigma", "epsilon"]].dropna().copy()
    df["phi_log10"] = np.log10(np.maximum(1.0, pd.to_numeric(df["phi"], errors="coerce")))
    df = df.dropna(subset=["phi_log10", "psi", "sigma", "epsilon"]).reset_index(drop=True)
    results = {}
    for n_bins in (5, 10, 20, 50):
        # Quantile rank bins on phi_log10 and epsilon to avoid clamped saturation
        b_phi = pd.qcut(df["phi_log10"].rank(method="first"), q=n_bins, labels=False).to_numpy()
        b_eps = pd.qcut(df["epsilon"].rank(method="first"), q=n_bins, labels=False).to_numpy()
        df["_sig"] = list(zip(b_phi.tolist(), b_eps.tolist()))
        grouped = df.groupby("_sig", sort=False)
        psi_diffs = []
        sig_diffs = []
        for _, grp in grouped:
            if len(grp) < 2:
                continue
            idx = grp.index.to_numpy()
            if len(idx) > 20:
                idx = rng.choice(idx, size=20, replace=False)
            p_vals = df.loc[idx, "psi"].to_numpy()
            s_vals = df.loc[idx, "sigma"].to_numpy()
            for i in range(len(idx)):
                for j in range(i + 1, len(idx)):
                    psi_diffs.append(abs(float(p_vals[i] - p_vals[j])))
                    sig_diffs.append(abs(float(s_vals[i] - s_vals[j])))
                    if len(psi_diffs) >= 2500:
                        break
                if len(psi_diffs) >= 2500:
                    break
            if len(psi_diffs) >= 2500:
                break
        results[str(n_bins)] = {
            "n_pairs": len(psi_diffs),
            "psi_diff_mean": round(float(np.mean(psi_diffs)), 6) if psi_diffs else 0.0,
            "psi_diff_std": round(float(np.std(psi_diffs)), 6) if psi_diffs else 0.0,
            "sigma_diff_mean": round(float(np.mean(sig_diffs)), 6) if sig_diffs else 0.0,
            "sigma_diff_std": round(float(np.std(sig_diffs)), 6) if sig_diffs else 0.0,
        }

    idx_a = rng.integers(0, len(df), size=1000)
    idx_b = rng.integers(0, len(df), size=1000)
    bp_psi = np.abs(df["psi"].to_numpy()[idx_a] - df["psi"].to_numpy()[idx_b])
    bp_sig = np.abs(df["sigma"].to_numpy()[idx_a] - df["sigma"].to_numpy()[idx_b])
    results["baseline_random"] = {
        "n_pairs": 1000,
        "psi_diff_mean": round(float(np.mean(bp_psi)), 6),
        "psi_diff_std": round(float(np.std(bp_psi)), 6),
        "sigma_diff_mean": round(float(np.mean(bp_sig)), 6),
        "sigma_diff_std": round(float(np.std(bp_sig)), 6),
    }
    return results


def merge_episodes(cycles: list[int], window: int = AH_WINDOW) -> list[tuple[int, int]]:
    intervals = sorted((c - window, c + window) for c in cycles)
    merged: list[tuple[int, int]] = []
    for lo, hi in intervals:
        if not merged or lo > merged[-1][1]:
            merged.append((lo, hi))
        else:
            merged[-1] = (merged[-1][0], max(merged[-1][1], hi))
    return merged


def run_event_cluster_permutations(
    snap: pd.DataFrame,
    hyst_path: Path,
    n_perms: int = 2500,
    seed: int = 42,
) -> dict:
    ts_s = pd.to_numeric(snap["recorded_at"], errors="coerce")
    if ts_s.isna().all():
        ts_s = pd.to_datetime(snap["recorded_at"], utc=True, errors="coerce").astype("int64") / 1e9
    s_df = pd.DataFrame({"ts": ts_s, "cycle": pd.to_numeric(snap["cycle"], errors="coerce")}).dropna()
    s_df = s_df.sort_values("ts").drop_duplicates("ts")
    unique_ts = s_df["ts"].to_numpy()
    unique_cyc = s_df["cycle"].to_numpy()

    h = pd.read_parquet(hyst_path)
    ts_h = pd.to_numeric(h["timestamp"], errors="coerce").to_numpy()
    valid_h = (ts_h >= unique_ts.min()) & (ts_h <= unique_ts.max())
    cyc_h = np.full_like(ts_h, np.nan, dtype=float)
    cyc_h[valid_h] = np.interp(ts_h[valid_h], unique_ts, unique_cyc)

    h["cycle_interp"] = cyc_h
    clean_h = h.dropna(subset=["phase_lock_score", "cycle_interp"]).copy()
    cyc_arr = clean_h["cycle_interp"].to_numpy()
    pls_arr = clean_h["phase_lock_score"].to_numpy()

    episodes = merge_episodes(AH_CYCLES, AH_WINDOW)

    def _cohen_d_pooled(near_mask: np.ndarray) -> float:
        near = pls_arr[near_mask]
        far = pls_arr[~near_mask]
        n1, n2 = len(near), len(far)
        if n1 < 2 or n2 < 2:
            return 0.0
        v1 = float(np.var(near, ddof=1))
        v2 = float(np.var(far, ddof=1))
        pooled = np.sqrt(((n1 - 1) * v1 + (n2 - 1) * v2) / (n1 + n2 - 2))
        return float((near.mean() - far.mean()) / pooled) if pooled > 0 else 0.0

    obs_mask = np.zeros(len(cyc_arr), dtype=bool)
    for lo, hi in episodes:
        obs_mask |= (cyc_arr >= lo) & (cyc_arr <= hi)
    obs_d = _cohen_d_pooled(obs_mask)

    # Uncontaminated controls: only use far (~obs_mask) rows in nearest clean window >= hi + 200
    ep_means, ctrl_means = [], []
    for lo, hi in episodes:
        span = hi - lo
        ev = pls_arr[(cyc_arr >= lo) & (cyc_arr <= hi)]
        c_start = hi + 200
        # Advance c_start if it overlaps any A_h episode
        while any(not (c_start + span < e_lo or c_start > e_hi) for e_lo, e_hi in episodes):
            c_start += 50
        ct = pls_arr[(~obs_mask) & (cyc_arr >= c_start) & (cyc_arr <= c_start + span)]
        if len(ev) > 0 and len(ct) > 0:
            ep_means.append(float(ev.mean()))
            ctrl_means.append(float(ct.mean()))
    t_ep, p_ep = stats.ttest_rel(ep_means, ctrl_means)

    c_min = float(cyc_arr.min())
    c_max = float(cyc_arr.max())
    c_span = c_max - c_min
    rng = np.random.default_rng(seed)
    perm_ds = np.empty(n_perms, dtype=float)
    for i in range(n_perms):
        shift = float(rng.uniform(0.0, c_span))
        shifted_cycs = c_min + ((cyc_arr - c_min + shift) % c_span)
        m = np.zeros(len(cyc_arr), dtype=bool)
        for lo, hi in episodes:
            m |= (shifted_cycs >= lo) & (shifted_cycs <= hi)
        perm_ds[i] = _cohen_d_pooled(m)

    p_perm_two = float((np.sum(np.abs(perm_ds) >= abs(obs_d)) + 1) / (n_perms + 1))
    p_perm_one = float((np.sum(perm_ds >= obs_d) + 1) / (n_perms + 1))

    return {
        "n_ah_events": len(AH_CYCLES),
        "n_merged_episodes": len(episodes),
        "merged_episodes": [list(ep) for ep in episodes],
        "n_rows": len(pls_arr),
        "observed_cohen_d_pooled": round(obs_d, 6),
        "uncontaminated_control_episodes_n": len(ep_means),
        "merged_episode_paired_t": round(float(t_ep), 4),
        "merged_episode_paired_p": round(float(p_ep), 4),
        "n_permutations": n_perms,
        "perm_d_mean": round(float(perm_ds.mean()), 6),
        "perm_d_std": round(float(perm_ds.std()), 6),
        "perm_d_p95": round(float(np.percentile(perm_ds, 95)), 6),
        "perm_p_one_sided": round(p_perm_one, 6),
        "perm_p_two_sided": round(p_perm_two, 6),
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Reproducible Institute audit reanalysis from public Hugging Face dataset."
    )
    parser.add_argument("--cache-dir", type=Path, default=DEFAULT_CACHE_DIR)
    parser.add_argument("--force-download", action="store_true")
    args = parser.parse_args()

    try:
        cache_dir = confine_path(args.cache_dir, default=DEFAULT_CACHE_DIR)
    except ValueError as exc:
        print(f"Erro: {exc}", file=sys.stderr)
        return 2

    snap_path = resolve_parquet("dodecatiad_snapshots_canon.parquet", cache_dir, args.force_download)
    hyst_path = resolve_parquet("hysteresis_full_canon.parquet", cache_dir, args.force_download)
    snap = pd.read_parquet(snap_path)

    out = {
        "phi_audit": audit_phi_outliers(snap),
        "matching_validation_fixed": recompute_matching_validation(snap),
        "event_cluster_permutations": run_event_cluster_permutations(snap, hyst_path, n_perms=2500),
    }
    OUT_JSON.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    raise SystemExit(main())
