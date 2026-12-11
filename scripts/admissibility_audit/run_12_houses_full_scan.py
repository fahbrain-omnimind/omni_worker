#!/usr/bin/env python3
"""Data-driven empirical scan across all 12 Dodecatíade houses (no 4D cherry-picking).

Extracts all 12 canonical houses from payload_json in dodecatiad_snapshots_canon.parquet
(using log1p(phi) / phi_transcendent_log10 / phi_iit_nats rather than clamped phi_normalized),
computes:
  1. Full 12-house descriptive stats & inter-house Spearman correlations.
  2. Correlations of ALL 12 houses with phase_lock_score, temperature, near_ah,
     and Linux physical stress (cpu_pkg_celsius, memory_full_avg10, io_some_avg10).
  3. 12-house vs 4D-projection predictive comparison (cross-validated R^2 / accuracy
     for A_h epoch and phase_lock_score).
"""

from __future__ import annotations

import argparse
import json
import math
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
OUT_JSON = Path(__file__).resolve().parent / "d12_full_houses_empirical_scan_latest.json"

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT / "src") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "src"))

from omni_coworker.security.paths import confine_path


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

AH_CYCLES = [
    27762, 27845, 27853, 27869, 27872, 27894, 28156,
    28560, 28901, 33857, 35189, 35193, 49294, 68361,
]
AH_WINDOW = 50

HOUSES_12 = [
    "phi_log10",
    "psi",
    "sigma",
    "epsilon",
    "lambda_vibration",
    "blit_axe",
    "aleph_resonance",
    "plitogenic_contradiction",
    "maat_balance",
    "omega_teleology",
    "gamma_flow",
    "zeta_void",
]


def _extract_house_row(payload_raw: str | None, phi_fallback: float, phi_nats: float) -> dict:
    if not payload_raw:
        return {}
    try:
        d = json.loads(payload_raw)
    except (ValueError, TypeError):
        return {}
    h = d.get("houses") if isinstance(d.get("houses"), dict) else {}
    pf = d.get("phi_frameworks") if isinstance(d.get("phi_frameworks"), dict) else {}

    def _f(*vals) -> float | None:
        for v in vals:
            if v is not None:
                try:
                    fv = float(v)
                    if math.isfinite(fv):
                        return fv
                except (TypeError, ValueError):
                    pass
        return None

    phi_raw = _f(h.get("phi"), d.get("phi"), phi_fallback)
    # Single consistent scale across all rows (no mixing phi_transcendent_log10 vs log10(phi_raw))
    phi_log10 = math.log10(max(1.0, phi_raw)) if phi_raw is not None else None
    return {
        "phi_log10": phi_log10,
        "phi_iit_nats": _f(pf.get("phi_iit_nats"), d.get("phi_iit_nats"), phi_nats),
        "psi": _f(h.get("psi"), d.get("psi")),
        "sigma": _f(h.get("sigma"), d.get("sigma")),
        "epsilon": _f(h.get("epsilon"), d.get("epsilon")),
        "lambda_vibration": _f(h.get("lambda_vibration"), d.get("lambda_vibration"), d.get("lambda")),
        "blit_axe": _f(h.get("blit_axe"), d.get("blit_axe"), d.get("axe")),
        "aleph_resonance": _f(h.get("aleph_resonance"), d.get("aleph_resonance"), d.get("aleph")),
        "plitogenic_contradiction": _f(
            h.get("plitogenic_contradiction"),
            d.get("plitogenic_contradiction"),
            d.get("plit_contradiction"),
        ),
        "maat_balance": _f(h.get("maat_balance"), d.get("maat_balance"), d.get("maat"), d.get("mu")),
        "omega_teleology": _f(h.get("omega_teleology"), d.get("omega_teleology"), d.get("omega")),
        "gamma_flow": _f(h.get("gamma_flow"), d.get("gamma_flow"), d.get("gamma")),
        "zeta_void": _f(h.get("zeta_void"), d.get("zeta_void"), d.get("zeta")),
    }


def _safe_spearman(x: np.ndarray, y: np.ndarray) -> dict | None:
    mask = np.isfinite(x) & np.isfinite(y)
    if mask.sum() < 20:
        return None
    xv, yv = x[mask], y[mask]
    if np.std(xv) < 1e-12 or np.std(yv) < 1e-12:
        return {"rho": 0.0, "p": 1.0, "n": int(mask.sum()), "note": "constant_series"}
    rho, p = stats.spearmanr(xv, yv)
    return {"rho": round(float(rho), 4), "p": float(f"{p:.3e}"), "n": int(mask.sum())}


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Reproducible 12-house empirical scan from public Hugging Face dataset."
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
    mlh_path = resolve_parquet("multi_lattice_history_canon.parquet", cache_dir, args.force_download)

    snap = pd.read_parquet(
        snap_path,
        columns=["recorded_at", "cycle", "phi", "phi_value_nats", "payload_json"],
    )
    rows = [
        _extract_house_row(pj, pf, pn)
        for pj, pf, pn in zip(snap["payload_json"], snap["phi"], snap["phi_value_nats"])
    ]
    hdf = pd.DataFrame(rows)
    hdf["cycle"] = pd.to_numeric(snap["cycle"], errors="coerce")
    ts_s = pd.to_numeric(snap["recorded_at"], errors="coerce")
    if ts_s.isna().all():
        ts_s = pd.to_datetime(snap["recorded_at"], utc=True, errors="coerce").astype("int64") / 1e9
    hdf["ts"] = ts_s

    # Near A_h indicator
    hdf["near_ah"] = 0
    for ac in AH_CYCLES:
        hdf.loc[(hdf["cycle"] >= ac - AH_WINDOW) & (hdf["cycle"] <= ac + AH_WINDOW), "near_ah"] = 1

    # Summary stats for all 12 houses
    house_stats = {}
    for col in HOUSES_12 + ["phi_iit_nats"]:
        s = hdf[col].dropna()
        if len(s) == 0:
            continue
        house_stats[col] = {
            "n": len(s),
            "mean": round(float(s.mean()), 4),
            "std": round(float(s.std()), 4),
            "min": round(float(s.min()), 4),
            "median": round(float(s.median()), 4),
            "max": round(float(s.max()), 4),
        }

    # Merge with hysteresis (phase_lock_score, temperature) via nearest timestamp (<=120s)
    hyst = pd.read_parquet(
        hyst_path,
        columns=["timestamp", "phase_lock_score", "temperature"],
    )
    hyst["ts"] = pd.to_numeric(hyst["timestamp"], errors="coerce")
    hyst = hyst.dropna(subset=["ts"]).sort_values("ts")
    hdf_sorted = hdf.dropna(subset=["ts"]).sort_values("ts")
    merged_hyst = pd.merge_asof(hdf_sorted, hyst, on="ts", direction="nearest", tolerance=120.0)

    # Merge with multi_lattice_history (physical Linux metrics) via nearest timestamp (<=120s)
    mlh = pd.read_parquet(
        mlh_path,
        columns=["timestamp", "cpu_pkg_celsius", "memory_full_avg10", "io_some_avg10", "L_multilattice_var"],
    )
    mlh["ts"] = pd.to_numeric(mlh["timestamp"], errors="coerce")
    if mlh["ts"].isna().all():
        mlh["ts"] = pd.to_datetime(mlh["timestamp"], utc=True, errors="coerce").astype("int64") / 1e9
    mlh = mlh.dropna(subset=["ts"]).sort_values("ts")
    merged_all = pd.merge_asof(merged_hyst, mlh, on="ts", direction="nearest", tolerance=120.0, suffixes=("", "_mlh"))

    targets = ["phase_lock_score", "temperature", "near_ah", "cpu_pkg_celsius", "memory_full_avg10", "io_some_avg10"]
    correlations_vs_targets: dict[str, list[dict]] = {}
    for tgt in targets:
        items = []
        y = merged_all[tgt].to_numpy(dtype=float)
        for col in HOUSES_12 + ["phi_iit_nats"]:
            x = merged_all[col].to_numpy(dtype=float)
            res = _safe_spearman(x, y)
            if res is not None:
                items.append({"house": col, **res})
        items.sort(key=lambda r: abs(r["rho"]), reverse=True)
        correlations_vs_targets[tgt] = items

    # Inter-house top positive & negative correlations
    inter_house_pairs = []
    for i, c1 in enumerate(HOUSES_12):
        for c2 in HOUSES_12[i + 1 :]:
            res = _safe_spearman(
                merged_all[c1].to_numpy(dtype=float),
                merged_all[c2].to_numpy(dtype=float),
            )
            if res is not None and abs(res["rho"]) > 0.0:
                inter_house_pairs.append({"pair": f"{c1} ~ {c2}", **res})
    inter_house_pairs.sort(key=lambda r: r["rho"], reverse=True)

    # 12-house vs 4D contiguous 5-fold block cross-validated R^2 on phase_lock_score
    cols_4d = ["phi_log10", "psi", "sigma", "epsilon"]
    sub = merged_all[HOUSES_12 + ["phase_lock_score"]].dropna().reset_index(drop=True)
    r2_comparison = {}
    if len(sub) >= 100:
        y_pls = sub["phase_lock_score"].to_numpy()
        y_var = float(np.var(y_pls))
        n_folds = 5
        fold_bounds = np.linspace(0, len(sub), n_folds + 1, dtype=int)
        for label, cols in [("4D_projection", cols_4d), ("12_houses", HOUSES_12)]:
            X = sub[cols].to_numpy()
            # In-sample reference
            mu_all = X.mean(axis=0)
            sd_all = np.where(X.std(axis=0) > 1e-12, X.std(axis=0), 1.0)
            X_all_std = np.column_stack([np.ones(len(X)), (X - mu_all) / sd_all])
            beta_all, *_ = np.linalg.lstsq(X_all_std, y_pls, rcond=None)
            r2_in = 1.0 - float(np.var(y_pls - (X_all_std @ beta_all)) / y_var) if y_var > 0 else 0.0

            # 5-fold contiguous block CV (out-of-sample)
            oof_preds = np.empty_like(y_pls)
            for f_idx in range(n_folds):
                lo, hi = int(fold_bounds[f_idx]), int(fold_bounds[f_idx + 1])
                test_mask = np.zeros(len(sub), dtype=bool)
                test_mask[lo:hi] = True
                train_mask = ~test_mask
                X_tr, y_tr = X[train_mask], y_pls[train_mask]
                X_te = X[test_mask]
                mu = X_tr.mean(axis=0)
                sd = np.where(X_tr.std(axis=0) > 1e-12, X_tr.std(axis=0), 1.0)
                X_tr_d = np.column_stack([np.ones(len(X_tr)), (X_tr - mu) / sd])
                X_te_d = np.column_stack([np.ones(len(X_te)), (X_te - mu) / sd])
                # Ridge (lambda=1.0) for numerical stability on correlated/constant houses
                reg = np.eye(X_tr_d.shape[1])
                reg[0, 0] = 0.0
                beta = np.linalg.solve(X_tr_d.T @ X_tr_d + reg, X_tr_d.T @ y_tr)
                oof_preds[test_mask] = X_te_d @ beta
            r2_cv = 1.0 - float(np.var(y_pls - oof_preds) / y_var) if y_var > 0 else 0.0
            r2_comparison[label] = {
                "n": len(sub),
                "in_sample_r2": round(r2_in, 5),
                "block_cv5_r2": round(r2_cv, 5),
            }

    # [F-02] Test whether 12-house observables predict A_h epoch index (0..14)
    # beyond cycle index alone (stratified 5-fold CV R^2 on epoch_id).
    epoch_edges = sorted(AH_CYCLES)
    sub_ep = hdf[HOUSES_12 + ["cycle"]].dropna().reset_index(drop=True)
    sub_ep["epoch_id"] = np.searchsorted(epoch_edges, sub_ep["cycle"].to_numpy(), side="right").astype(float)
    epoch_predictability = {}
    if len(sub_ep) >= 100:
        y_ep = sub_ep["epoch_id"].to_numpy()
        y_ep_var = float(np.var(y_ep))
        rng_ep = np.random.default_rng(42)
        perm_idx = rng_ep.permutation(len(sub_ep))
        folds = np.array_split(perm_idx, 5)
        for label, cols in [
            ("cycle_only", ["cycle"]),
            ("12_houses_only", HOUSES_12),
            ("cycle_plus_12_houses", ["cycle"] + HOUSES_12),
        ]:
            X = sub_ep[cols].to_numpy()
            oof = np.empty_like(y_ep)
            for f_i in range(5):
                te_idx = folds[f_i]
                tr_idx = np.concatenate([folds[j] for j in range(5) if j != f_i])
                X_tr, y_tr = X[tr_idx], y_ep[tr_idx]
                X_te = X[te_idx]
                mu = X_tr.mean(axis=0)
                sd = np.where(X_tr.std(axis=0) > 1e-12, X_tr.std(axis=0), 1.0)
                X_tr_d = np.column_stack([np.ones(len(X_tr)), (X_tr - mu) / sd])
                X_te_d = np.column_stack([np.ones(len(X_te)), (X_te - mu) / sd])
                reg = np.eye(X_tr_d.shape[1])
                reg[0, 0] = 0.0
                beta = np.linalg.solve(X_tr_d.T @ X_tr_d + reg, X_tr_d.T @ y_tr)
                oof[te_idx] = X_te_d @ beta
            r2_ep = 1.0 - float(np.var(y_ep - oof) / y_ep_var) if y_ep_var > 0 else 0.0
            epoch_predictability[label] = {"n": len(sub_ep), "cv5_r2_epoch": round(r2_ep, 5)}

    out = {
        "n_snapshots": len(hdf),
        "house_stats": house_stats,
        "correlations_vs_targets": correlations_vs_targets,
        "top_positive_inter_house": inter_house_pairs[:10],
        "top_negative_inter_house": sorted(inter_house_pairs, key=lambda r: r["rho"])[:10],
        "r2_4d_vs_12_houses": r2_comparison,
        "epoch_predictability_f02": epoch_predictability,
    }
    OUT_JSON.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    raise SystemExit(main())
