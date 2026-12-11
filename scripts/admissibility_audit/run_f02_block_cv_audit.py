#!/usr/bin/env python3
"""Audit [F-02] epoch_predictability_f02:
1. Random 5-fold CV vs Contiguous 5-fold Block-CV on epoch_id.
2. Non-linear cycle models (B-spline, binned cycle) + 12 houses and residual predictability.
3. Prediction of near_ah (within +/-50 cycles of A_h) under Random CV vs Contiguous Block-CV.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

CACHE_DIR = Path.home() / ".cache" / "omnimind_public_repro"
SNAP_PATH = CACHE_DIR / "dodecatiad_snapshots_canon.parquet"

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


def ridge_oof(X: np.ndarray, y: np.ndarray, folds: list[np.ndarray], alpha: float = 1.0) -> tuple[np.ndarray, list[float]]:
    oof = np.empty_like(y, dtype=float)
    fold_r2s = []
    for f_i in range(len(folds)):
        te_idx = folds[f_i]
        tr_idx = np.concatenate([folds[j] for j in range(len(folds)) if j != f_i])
        X_tr, y_tr = X[tr_idx], y[tr_idx]
        X_te, y_te = X[te_idx], y[te_idx]
        mu = X_tr.mean(axis=0)
        sd = X_tr.std(axis=0)
        sd = np.where(sd > 1e-12, sd, 1.0)
        X_tr_d = np.column_stack([np.ones(len(X_tr)), (X_tr - mu) / sd])
        X_te_d = np.column_stack([np.ones(len(X_te)), (X_te - mu) / sd])
        reg = alpha * np.eye(X_tr_d.shape[1])
        reg[0, 0] = 0.0
        beta = np.linalg.solve(X_tr_d.T @ X_tr_d + reg, X_tr_d.T @ y_tr)
        pred = X_te_d @ beta
        oof[te_idx] = pred
        v_te = float(np.var(y_te))
        if v_te > 1e-12:
            fold_r2s.append(round(1.0 - float(np.mean((y_te - pred) ** 2)) / v_te, 5))
        else:
            fold_r2s.append(float("nan"))
    return oof, fold_r2s


def r2_mse(y: np.ndarray, pred: np.ndarray) -> float:
    # Standard R^2 = 1 - MSE / Var(y)
    v = float(np.var(y))
    return 1.0 - float(np.mean((y - pred) ** 2)) / v if v > 0 else 0.0


def r2_var_resid(y: np.ndarray, pred: np.ndarray) -> float:
    # Formula used in run_12_houses_full_scan.py: 1 - Var(y - pred) / Var(y)
    v = float(np.var(y))
    return 1.0 - float(np.var(y - pred)) / v if v > 0 else 0.0


def make_piecewise_linear_basis(c: np.ndarray, knots: np.ndarray) -> np.ndarray:
    """Linear spline basis: c and max(0, c - k) for each interior knot."""
    cols = [c]
    for k in knots:
        cols.append(np.maximum(0.0, c - k))
    return np.column_stack(cols)


def make_binned_basis(c: np.ndarray, edges: np.ndarray) -> np.ndarray:
    """One-hot bin indicator basis for cycle."""
    idx = np.clip(np.digitize(c, edges) - 1, 0, len(edges) - 2)
    B = np.zeros((len(c), len(edges) - 1), dtype=float)
    B[np.arange(len(c)), idx] = 1.0
    return B


def auc_roc(y_true: np.ndarray, scores: np.ndarray) -> float:
    pos = y_true == 1
    neg = y_true == 0
    n_pos = int(pos.sum())
    n_neg = int(neg.sum())
    if n_pos == 0 or n_neg == 0:
        return float("nan")
    ranks = stats.rankdata(scores)
    u = float(ranks[pos].sum()) - n_pos * (n_pos + 1) / 2.0
    return u / (n_pos * n_neg)


def average_precision(y_true: np.ndarray, scores: np.ndarray) -> float:
    n_pos = int((y_true == 1).sum())
    if n_pos == 0:
        return float("nan")
    order = np.argsort(-scores, kind="mergesort")
    y_sorted = y_true[order]
    tp = np.cumsum(y_sorted == 1)
    prec = tp / np.arange(1, len(y_sorted) + 1)
    return float(prec[y_sorted == 1].sum() / n_pos)


def logistic_ridge_oof(X: np.ndarray, y: np.ndarray, folds: list[np.ndarray], C: float = 1.0) -> tuple[np.ndarray, list[float]]:
    from sklearn.linear_model import LogisticRegression
    from sklearn.preprocessing import StandardScaler

    oof = np.empty_like(y, dtype=float)
    fold_aucs = []
    for f_i in range(len(folds)):
        te_idx = folds[f_i]
        tr_idx = np.concatenate([folds[j] for j in range(len(folds)) if j != f_i])
        X_tr, y_tr = X[tr_idx], y[tr_idx]
        X_te, y_te = X[te_idx], y[te_idx]
        if len(np.unique(y_tr)) < 2:
            oof[te_idx] = float(y_tr.mean())
            fold_aucs.append(float("nan"))
            continue
        scaler = StandardScaler()
        X_tr_s = scaler.fit_transform(X_tr)
        X_te_s = scaler.transform(X_te)
        clf = LogisticRegression(C=C, max_iter=1000, class_weight="balanced")
        clf.fit(X_tr_s, y_tr)
        probs = clf.predict_proba(X_te_s)[:, 1]
        oof[te_idx] = probs
        fold_aucs.append(round(auc_roc(y_te, probs), 5))
    return oof, fold_aucs


def main() -> None:
    snap = pd.read_parquet(
        SNAP_PATH,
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

    sub = hdf[HOUSES_12 + ["cycle", "ts"]].dropna().reset_index(drop=True)
    is_cycle_sorted = bool(sub["cycle"].is_monotonic_increasing)
    is_ts_sorted = bool(sub["ts"].is_monotonic_increasing)

    # Sort by (ts, cycle) for strict temporal contiguous block-CV
    sub_sorted = sub.sort_values(["ts", "cycle"]).reset_index(drop=True)
    epoch_edges = sorted(AH_CYCLES)
    for df in (sub, sub_sorted):
        df["epoch_id"] = np.searchsorted(epoch_edges, df["cycle"].to_numpy(), side="right").astype(float)
        near_ah = np.zeros(len(df), dtype=int)
        c_arr = df["cycle"].to_numpy()
        for ac in AH_CYCLES:
            near_ah[(c_arr >= ac - AH_WINDOW) & (c_arr <= ac + AH_WINDOW)] = 1
        df["near_ah"] = near_ah

    n = len(sub_sorted)
    y_ep = sub_sorted["epoch_id"].to_numpy()
    y_ah = sub_sorted["near_ah"].to_numpy()
    c = sub_sorted["cycle"].to_numpy()
    X_houses = sub_sorted[HOUSES_12].to_numpy()

    # Check constant houses
    house_stds = {h: float(sub_sorted[h].std()) for h in HOUSES_12}
    const_houses = [h for h, s in house_stds.items() if s < 1e-12]

    # Build folds
    rng = np.random.default_rng(42)
    random_folds = list(np.array_split(rng.permutation(n), 5))
    bounds = np.linspace(0, n, 6, dtype=int)
    block_folds = [np.arange(bounds[i], bounds[i + 1]) for i in range(5)]

    # Inspect block folds composition
    block_fold_info = []
    for i, idx in enumerate(block_folds):
        ep_vals = y_ep[idx]
        c_vals = c[idx]
        ah_vals = y_ah[idx]
        block_fold_info.append({
            "fold": i,
            "n": len(idx),
            "cycle_min": float(c_vals.min()),
            "cycle_max": float(c_vals.max()),
            "epoch_min": int(ep_vals.min()),
            "epoch_max": int(ep_vals.max()),
            "unique_epochs": sorted(int(x) for x in np.unique(ep_vals)),
            "near_ah_count": int(ah_vals.sum()),
            "near_ah_rate": round(float(ah_vals.mean()), 5),
        })

    # Part A: Linear cycle vs 12 houses vs cycle+12 houses on epoch_id
    # Random CV vs Contiguous Block-CV
    feature_sets_a = {
        "cycle_only": c[:, None],
        "12_houses_only": X_houses,
        "cycle_plus_12_houses": np.column_stack([c, X_houses]),
    }

    part_a = {}
    for split_name, folds in [("random_5fold_cv", random_folds), ("contiguous_5fold_block_cv", block_folds)]:
        part_a[split_name] = {}
        for name, X in feature_sets_a.items():
            oof, fold_r2s = ridge_oof(X, y_ep, folds, alpha=1.0)
            part_a[split_name][name] = {
                "r2_mse": round(r2_mse(y_ep, oof), 5),
                "r2_var_resid_script_formula": round(r2_var_resid(y_ep, oof), 5),
                "rmse": round(float(np.sqrt(np.mean((y_ep - oof) ** 2))), 5),
                "mae": round(float(np.mean(np.abs(y_ep - oof))), 5),
                "per_fold_r2": fold_r2s,
            }

    # Part B1: Non-linear cycle models (piecewise-linear splines & quantile bins) + 12 houses on epoch_id
    # Note: to avoid leakage, knots/edges are computed on full range or per-fold; let's use fixed quantile knots on c
    # AND also test strict per-fold spline (using sklearn SplineTransformer inside CV).
    from sklearn.preprocessing import KBinsDiscretizer, SplineTransformer

    def eval_nonlinear_cycle_cv(folds: list[np.ndarray], mode: str, n_param: int, include_houses: bool) -> dict:
        oof = np.empty_like(y_ep, dtype=float)
        oof_cycle_only = np.empty_like(y_ep, dtype=float)
        oof_resid_pred = np.empty_like(y_ep, dtype=float)
        for f_i in range(len(folds)):
            te_idx = folds[f_i]
            tr_idx = np.concatenate([folds[j] for j in range(len(folds)) if j != f_i])
            c_tr, c_te = c[tr_idx][:, None], c[te_idx][:, None]
            y_tr = y_ep[tr_idx]

            # S6709: SplineTransformer/KBinsDiscretizer are deterministic (no random_state;
            # spline/quantile edges are derived from the fold data). CV folds use the
            # seeded np.random.default_rng(42) from the enclosing scope.
            if mode == "bspline":
                trf = SplineTransformer(n_knots=n_param, degree=3, extrapolation="linear")
                B_tr = trf.fit_transform(c_tr)
                B_te = trf.transform(c_te)
            elif mode == "qbins":
                trf = KBinsDiscretizer(n_bins=n_param, encode="onehot-dense", strategy="quantile")  # NOSONAR - S6709 false positive: deterministic quantile transformer, no RNG.
                B_tr = trf.fit_transform(c_tr)
                B_te = trf.transform(c_te)
            else:
                raise ValueError(mode)

            # Fit cycle-only nonlinear model
            mu_b = B_tr.mean(axis=0)
            sd_b = np.where(B_tr.std(axis=0) > 1e-12, B_tr.std(axis=0), 1.0)
            B_tr_d = np.column_stack([np.ones(len(B_tr)), (B_tr - mu_b) / sd_b])
            B_te_d = np.column_stack([np.ones(len(B_te)), (B_te - mu_b) / sd_b])
            reg_b = np.eye(B_tr_d.shape[1])
            reg_b[0, 0] = 0.0
            beta_b = np.linalg.solve(B_tr_d.T @ B_tr_d + reg_b, B_tr_d.T @ y_tr)
            pred_c_tr = B_tr_d @ beta_b
            pred_c_te = B_te_d @ beta_b
            oof_cycle_only[te_idx] = pred_c_te

            if include_houses:
                X_tr_full = np.hstack([B_tr, X_houses[tr_idx]])
                X_te_full = np.hstack([B_te, X_houses[te_idx]])
                mu = X_tr_full.mean(axis=0)
                sd = np.where(X_tr_full.std(axis=0) > 1e-12, X_tr_full.std(axis=0), 1.0)
                X_tr_d = np.column_stack([np.ones(len(X_tr_full)), (X_tr_full - mu) / sd])
                X_te_d = np.column_stack([np.ones(len(X_te_full)), (X_te_full - mu) / sd])
                reg = np.eye(X_tr_d.shape[1])
                reg[0, 0] = 0.0
                beta = np.linalg.solve(X_tr_d.T @ X_tr_d + reg, X_tr_d.T @ y_tr)
                oof[te_idx] = X_te_d @ beta

                # Two-stage residual test: predict train residuals (y_tr - pred_c_tr) from 12 houses
                res_tr = y_tr - pred_c_tr
                H_tr, H_te = X_houses[tr_idx], X_houses[te_idx]
                mu_h = H_tr.mean(axis=0)
                sd_h = np.where(H_tr.std(axis=0) > 1e-12, H_tr.std(axis=0), 1.0)
                H_tr_d = np.column_stack([np.ones(len(H_tr)), (H_tr - mu_h) / sd_h])
                H_te_d = np.column_stack([np.ones(len(H_te)), (H_te - mu_h) / sd_h])
                reg_h = np.eye(H_tr_d.shape[1])
                reg_h[0, 0] = 0.0
                beta_h = np.linalg.solve(H_tr_d.T @ H_tr_d + reg_h, H_tr_d.T @ res_tr)
                oof_resid_pred[te_idx] = H_te_d @ beta_h
            else:
                oof[te_idx] = pred_c_te

        res = {
            "r2_mse": round(r2_mse(y_ep, oof), 5),
            "r2_var_resid": round(r2_var_resid(y_ep, oof), 5),
            "rmse": round(float(np.sqrt(np.mean((y_ep - oof) ** 2))), 5),
        }
        if include_houses:
            resid_true = y_ep - oof_cycle_only
            res["resid_r2_mse_from_12_houses"] = round(r2_mse(resid_true, oof_resid_pred), 5)
            res["resid_rmse_before"] = round(float(np.sqrt(np.mean(resid_true ** 2))), 5)
            res["resid_rmse_after"] = round(float(np.sqrt(np.mean((resid_true - oof_resid_pred) ** 2))), 5)
        return res

    part_b_nonlinear = {}
    for split_name, folds in [("random_5fold_cv", random_folds), ("contiguous_5fold_block_cv", block_folds)]:
        part_b_nonlinear[split_name] = {}
        for mode, n_param in [("bspline", 10), ("bspline", 25), ("qbins", 20), ("qbins", 50)]:
            k_base = f"{mode}_{n_param}_cycle_only"
            k_plus = f"{mode}_{n_param}_cycle_plus_12_houses"
            part_b_nonlinear[split_name][k_base] = eval_nonlinear_cycle_cv(folds, mode, n_param, False)
            part_b_nonlinear[split_name][k_plus] = eval_nonlinear_cycle_cv(folds, mode, n_param, True)

    # Part B2: Predicting near_ah (binary, +/-50 cycles around A_h)
    # Using LogisticRegression (balanced) and Ridge, with cycle_only, bspline(cycle), 12_houses_only, cycle+12_houses, bspline(cycle)+12_houses
    # Note: spline basis built per-fold inside a helper
    def eval_near_ah_cv(folds: list[np.ndarray], feature_mode: str) -> dict:
        from sklearn.linear_model import LogisticRegression
        from sklearn.preprocessing import StandardScaler

        oof_prob = np.empty(n, dtype=float)
        oof_ridge = np.empty(n, dtype=float)
        fold_aucs = []
        for f_i in range(len(folds)):
            te_idx = folds[f_i]
            tr_idx = np.concatenate([folds[j] for j in range(len(folds)) if j != f_i])
            y_tr, y_te = y_ah[tr_idx], y_ah[te_idx]

            if feature_mode == "cycle_only":
                X_tr, X_te = c[tr_idx][:, None], c[te_idx][:, None]
            elif feature_mode == "12_houses_only":
                X_tr, X_te = X_houses[tr_idx], X_houses[te_idx]
            elif feature_mode == "cycle_plus_12_houses":
                X_tr = np.column_stack([c[tr_idx], X_houses[tr_idx]])
                X_te = np.column_stack([c[te_idx], X_houses[te_idx]])
            elif feature_mode == "bspline15_cycle_only":
                trf = SplineTransformer(n_knots=15, degree=3, extrapolation="linear")
                X_tr = trf.fit_transform(c[tr_idx][:, None])
                X_te = trf.transform(c[te_idx][:, None])
            elif feature_mode == "bspline15_cycle_plus_12_houses":
                trf = SplineTransformer(n_knots=15, degree=3, extrapolation="linear")
                B_tr = trf.fit_transform(c[tr_idx][:, None])
                B_te = trf.transform(c[te_idx][:, None])
                X_tr = np.hstack([B_tr, X_houses[tr_idx]])
                X_te = np.hstack([B_te, X_houses[te_idx]])
            else:
                raise ValueError(feature_mode)

            scaler = StandardScaler()
            X_tr_s = scaler.fit_transform(X_tr)
            X_te_s = scaler.transform(X_te)

            clf = LogisticRegression(C=1.0, max_iter=1000, class_weight="balanced")
            clf.fit(X_tr_s, y_tr)
            probs = clf.predict_proba(X_te_s)[:, 1]
            oof_prob[te_idx] = probs
            fold_aucs.append(round(auc_roc(y_te, probs), 5))

            # Also ridge R^2 for comparison
            X_tr_d = np.column_stack([np.ones(len(X_tr_s)), X_tr_s])
            X_te_d = np.column_stack([np.ones(len(X_te_s)), X_te_s])
            reg = np.eye(X_tr_d.shape[1])
            reg[0, 0] = 0.0
            beta = np.linalg.solve(X_tr_d.T @ X_tr_d + reg, X_tr_d.T @ y_tr.astype(float))
            oof_ridge[te_idx] = X_te_d @ beta

        return {
            "oof_roc_auc": round(auc_roc(y_ah, oof_prob), 5),
            "oof_pr_auc": round(average_precision(y_ah, oof_prob), 5),
            "per_fold_roc_auc": fold_aucs,
            "ridge_r2_mse": round(r2_mse(y_ah.astype(float), oof_ridge), 5),
        }

    part_b_near_ah = {}
    for split_name, folds in [("random_5fold_cv", random_folds), ("contiguous_5fold_block_cv", block_folds)]:
        part_b_near_ah[split_name] = {}
        for fmode in [
            "cycle_only",
            "bspline15_cycle_only",
            "12_houses_only",
            "cycle_plus_12_houses",
            "bspline15_cycle_plus_12_houses",
        ]:
            part_b_near_ah[split_name][fmode] = eval_near_ah_cv(folds, fmode)

    # Also check permutation / raw order vs sorted order for random CV parity with run_12_houses_full_scan.py
    out = {
        "dataset_summary": {
            "n_total_parquet": len(snap),
            "n_complete_12houses_cycle_ts": int(n),
            "is_raw_cycle_monotonic": is_cycle_sorted,
            "is_raw_ts_monotonic": is_ts_sorted,
            "cycle_min": float(c.min()),
            "cycle_max": float(c.max()),
            "n_near_ah_rows": int(y_ah.sum()),
            "near_ah_base_rate": round(float(y_ah.mean()), 5),
            "constant_houses": const_houses,
            "epoch_value_counts": {int(k): int(v) for k, v in zip(*np.unique(y_ep, return_counts=True))},
        },
        "contiguous_block_folds_info": block_fold_info,
        "part_a_epoch_id_linear": part_a,
        "part_b1_epoch_id_nonlinear_cycle_and_residuals": part_b_nonlinear,
        "part_b2_near_ah_prediction": part_b_near_ah,
    }
    Path("f02_block_cv_audit_latest.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
