#!/usr/bin/env python3
"""Reproduce Granger causality experiment (Hardware Pressures -> Phi_soma / Regulatory Response) on L4 VM.

Aligns 60s-cadence telemetry from:
  - data/somatic_probes.sqlite (psi_io, psi_cpu, psi_mem, vram_ratio, gpu_temp_c, gpu_power_w, cpu_percent, load_per_core)
  - data/shared_workspace.sqlite (kernel.soul: phi/psi/sigma/epsilon; kernel.phi_meta: phi_meta/pressure_load/phi_effective_bits_s; kernel.metastability: c_soma/s_meta)
  - data/monitor/erika_torch_activations.jsonl (event-driven cb_eval: chi_eff_mean, ipr_mean, pr_traj)

Computes pairwise Pearson r and OLS Granger F-test (lags 1..max_lag) with Benjamini-Hochberg FDR correction.
"""
from __future__ import annotations

import argparse
import json
import sqlite3
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

import numpy as np
from scipy.stats import f as f_dist
from scipy.stats import pearsonr

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
DATA_DIR = REPO_ROOT / "data"
DEFAULT_OUT = str(DATA_DIR / "cosmo_exports" / "granger_soma_l4_results.json")

if str(REPO_ROOT / "src") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "src"))

from omni_coworker.security.paths import confine_path


def _parse_iso_ts(ts_str: str) -> float | None:
    try:
        return datetime.fromisoformat(ts_str).timestamp()
    except ValueError:
        return None


def _bucket_60s(ts: float) -> int:
    return round(ts / 60.0) * 60


def load_somatic_series(db_path: Path) -> dict[int, dict[str, float]]:
    """Load 60s hardware pressure channels from somatic_probes.sqlite."""
    out: dict[int, dict[str, float]] = {}
    if not db_path.is_file():
        return out
    conn = sqlite3.connect(db_path)
    try:
        rows = conn.execute("SELECT ts, cpu, ram_used_gb, ram_total_gb, load1, extra_json FROM probes ORDER BY id ASC").fetchall()
    finally:
        conn.close()
    for ts_str, cpu, ram_used, ram_total, load1, extra_raw in rows:
        ts = _parse_iso_ts(str(ts_str))
        if ts is None:
            continue
        extra = json.loads(extra_raw) if extra_raw else {}
        psi_io = float((((extra.get("psi") or {}).get("io") or {}).get("some") or {}).get("avg10") or 0.0)
        psi_cpu = float((((extra.get("psi") or {}).get("cpu") or {}).get("some") or {}).get("avg10") or 0.0)
        psi_mem = float((((extra.get("psi") or {}).get("memory") or {}).get("some") or {}).get("avg10") or 0.0)
        gpus = (extra.get("gpu") or {}).get("gpus") or []
        g0 = gpus[0] if gpus else {}
        vram_tot = float(g0.get("vram_total_gb") or 0.0)
        vram_used = float(g0.get("vram_used_gb") or 0.0)
        vram_ratio = (vram_used / vram_tot) if vram_tot > 0 else 0.0
        out[_bucket_60s(ts)] = {
            "psi_io": psi_io,
            "psi_cpu": psi_cpu,
            "psi_mem": psi_mem,
            "cpu_percent": float(cpu or 0.0),
            "ram_ratio": (float(ram_used or 0.0) / float(ram_total)) if ram_total else 0.0,
            "load_per_core": float(extra.get("load_per_core") or load1 or 0.0),
            "vram_ratio": vram_ratio,
            "gpu_temp_c": float(g0.get("temp_c") or 0.0),
            "gpu_power_w": float(g0.get("power_w") or 0.0),
            "gpu_util": float(g0.get("util_percent") or 0.0),
        }
    return out


def load_workspace_series(db_path: Path) -> dict[int, dict[str, float]]:
    """Load 60s regulatory response channels from shared_workspace.sqlite."""
    out: dict[int, dict[str, float]] = {}
    if not db_path.is_file():
        return out
    conn = sqlite3.connect(db_path)
    try:
        rows = conn.execute(
            "SELECT ts, topic, payload_json FROM events WHERE topic IN ('kernel.soul','kernel.phi_meta','kernel.metastability') ORDER BY ts ASC"
        ).fetchall()
    finally:
        conn.close()
    for ts, topic, payload_raw in rows:
        b = _bucket_60s(float(ts))
        rec = out.setdefault(b, {})
        p = json.loads(payload_raw) if payload_raw else {}
        if topic == "kernel.soul":
            for k in ("phi", "psi", "sigma", "epsilon"):
                if p.get(k) is not None:
                    rec[f"soul_{k}"] = float(p[k])
        elif topic == "kernel.phi_meta":
            for k in ("phi_meta", "pressure_load", "cohesion"):
                if p.get(k) is not None:
                    rec[k] = float(p[k])
            if p.get("phi_effective_bits_s") is not None:
                rec["phi_effective_bits_s"] = float(p["phi_effective_bits_s"])
        elif topic == "kernel.metastability":
            c_soma = (p.get("c_soma") or {}).get("c_soma")
            if c_soma is not None:
                rec["c_soma"] = float(c_soma)
            if p.get("s_meta") is not None:
                rec["s_meta"] = float(p["s_meta"])
    return out


def load_cb_eval_series(jsonl_path: Path) -> dict[int, dict[str, float]]:
    """Aggregate event-driven cb_eval MPS metrics into 60s buckets."""
    buckets: dict[int, list[dict[str, float]]] = {}
    if not jsonl_path.is_file():
        return {}
    with open(jsonl_path, encoding="utf-8") as fh:
        for line in fh:
            if not line.strip():
                continue
            try:
                d = json.loads(line)
            except json.JSONDecodeError:
                continue
            mps = d.get("mps_layer") or {}
            if mps.get("chi_eff_mean") is None:
                continue
            ts = _parse_iso_ts(str(d.get("ts") or ""))
            if ts is None:
                continue
            buckets.setdefault(_bucket_60s(ts), []).append({
                "chi_eff_mean": float(mps["chi_eff_mean"]),
                "ipr_mean": float(mps.get("ipr_mean") or 0.0),
                "pr_traj": float(mps.get("pr_traj") or 0.0),
            })
    out: dict[int, dict[str, float]] = {}
    for b, items in buckets.items():
        out[b] = {k: float(np.mean([it[k] for it in items])) for k in items[0]}
    return out


def granger_f_test(x: np.ndarray, y: np.ndarray, lag: int = 2) -> dict[str, Any]:
    """OLS Granger causality test: does lagged X improve prediction of Y beyond lagged Y?"""
    n = len(y)
    if n <= 2 * lag + 5 or np.std(x) < 1e-12 or np.std(y) < 1e-12:
        return {"n": n, "lag": lag, "f_stat": None, "p_value": None, "pearson_r": None}

    y_target = y[lag:]
    # Restricted: [1, y_{t-1}, ..., y_{t-lag}]
    y_lags = np.column_stack([y[lag - k - 1 : n - k - 1] for k in range(lag)])
    x_lags = np.column_stack([x[lag - k - 1 : n - k - 1] for k in range(lag)])

    ones = np.ones((len(y_target), 1))
    xr = np.hstack([ones, y_lags])
    xu = np.hstack([ones, y_lags, x_lags])

    beta_r, *_ = np.linalg.lstsq(xr, y_target, rcond=None)
    beta_u, *_ = np.linalg.lstsq(xu, y_target, rcond=None)
    rss_r = float(np.sum((y_target - xr @ beta_r) ** 2))
    rss_u = float(np.sum((y_target - xu @ beta_u) ** 2))

    df1 = lag
    df2 = len(y_target) - xu.shape[1]
    if df2 <= 0 or rss_u <= 1e-15 or rss_r < rss_u:
        return {"n": len(y_target), "lag": lag, "f_stat": 0.0, "p_value": 1.0, "pearson_r": round(float(pearsonr(x, y)[0]), 4)}

    f_stat = ((rss_r - rss_u) / df1) / (rss_u / df2)
    p_val = float(f_dist.sf(f_stat, df1, df2))
    r_val, _ = pearsonr(x, y)
    return {
        "n": len(y_target),
        "lag": lag,
        "f_stat": round(float(f_stat), 4),
        "p_value": round(p_val, 8),
        "pearson_r": round(float(r_val), 4),
    }


def _bh_fdr(pvals: list[float]) -> list[float]:
    m = len(pvals)
    if m == 0:
        return []
    order = np.argsort(pvals)
    qvals = np.empty(m, dtype=float)
    prev = 1.0
    for rank in range(m - 1, -1, -1):
        idx = int(order[rank])
        q = min(prev, pvals[idx] * m / (rank + 1))
        qvals[idx] = q
        prev = q
    return [round(float(q), 8) for q in qvals]


def run_analysis(lag: int = 2, max_gap_buckets: int = 1) -> dict[str, Any]:
    soma = load_somatic_series(DATA_DIR / "somatic_probes.sqlite")
    ws = load_workspace_series(DATA_DIR / "shared_workspace.sqlite")
    cb = load_cb_eval_series(DATA_DIR / "monitor" / "erika_torch_activations.jsonl")

    common_ts = sorted(set(soma) & set(ws))
    x_cols = ["psi_io", "vram_ratio", "gpu_temp_c", "cpu_percent", "load_per_core", "gpu_power_w"]
    y_cols = ["c_soma", "soul_phi", "soul_epsilon", "soul_psi", "soul_sigma", "phi_meta", "pressure_load"]

    # Build contiguous-enough aligned matrix on 60s grid
    rows = []
    for t in common_ts:
        s, w = soma[t], ws[t]
        if all(k in s for k in x_cols) and all(k in w for k in y_cols):
            c = cb.get(t, {})
            rows.append((t, s, w, c))

    results: list[dict[str, Any]] = []
    for xk in x_cols:
        x_arr = np.array([r[1][xk] for r in rows], dtype=float)
        for yk in y_cols:
            y_arr = np.array([r[2][yk] for r in rows], dtype=float)
            res = granger_f_test(x_arr, y_arr, lag=lag)
            if res["p_value"] is not None:
                results.append({"cause": xk, "effect": yk, **res})

    # Also test cb_eval subset where both hardware & cb_eval exist
    cb_rows = [r for r in rows if "chi_eff_mean" in r[3]]
    if len(cb_rows) >= 2 * lag + 8:
        for xk in x_cols:
            x_arr = np.array([r[1][xk] for r in cb_rows], dtype=float)
            for yk in ("chi_eff_mean", "ipr_mean", "pr_traj"):
                y_arr = np.array([r[3][yk] for r in cb_rows], dtype=float)
                res = granger_f_test(x_arr, y_arr, lag=lag)
                if res["p_value"] is not None:
                    results.append({"cause": xk, "effect": f"cb_eval.{yk}", **res})

    qvals = _bh_fdr([r["p_value"] for r in results])
    for r, q in zip(results, qvals, strict=True):
        r["q_fdr"] = q
        r["significant_fdr_05"] = bool(q < 0.05)

    results.sort(key=lambda r: (r["q_fdr"], -(r["f_stat"] or 0.0)))
    return {
        "aligned_60s_points": len(rows),
        "cb_eval_aligned_points": len(cb_rows),
        "lag_minutes": lag,
        "tests_run": len(results),
        "significant_pairs": [r for r in results if r["significant_fdr_05"]],
        "top_15": results[:15],
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--lag", type=int, default=2, help="VAR lag in 60s steps (default: 2)")
    ap.add_argument("--out", default=DEFAULT_OUT)
    args = ap.parse_args()

    try:
        out_path = confine_path(
            Path(args.out),
            default=DEFAULT_OUT,
        )
    except ValueError as exc:
        print(f"Erro: {exc}", file=sys.stderr)
        return 2

    report = run_analysis(lag=args.lag)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

    print(f"Aligned 60s points: {report['aligned_60s_points']} | cb_eval aligned: {report['cb_eval_aligned_points']} | lag={args.lag}m")
    print(f"Significant (BH-FDR < 0.05): {len(report['significant_pairs'])} / {report['tests_run']}")
    for r in report["top_15"]:
        sig = "*" if r["significant_fdr_05"] else " "
        print(f" {sig} {r['cause']:<14} -> {r['effect']:<20} r={r['pearson_r']:>7}  F={r['f_stat']:>8}  p={r['p_value']:<10}  q={r['q_fdr']:<10} (n={r['n']})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
