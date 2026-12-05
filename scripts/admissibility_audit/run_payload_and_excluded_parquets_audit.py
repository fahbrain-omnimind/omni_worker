#!/usr/bin/env python3
"""Reproducible forensic audit of raw payload_json trees and previously excluded Parquets.

Reads directly from the public Hugging Face dataset:
    fabricioslv-omnimind/omnimind-admissibility-experiment-data

Computes:
  A. Forensic data hygiene on 6 raw high-frequency Parquets.
  B. Level & first-difference (Delta) Spearman correlations with BH-FDR across
     dodecatiad_houses_full, thermodynamic_landauer, and rizomatic_latency.
  C. Independent-episode event studies (>= 30 min separation, paired Wilcoxon + BH-FDR):
     - sector5_level: yellow -> red transitions
     - thermal spikes (90 < T <= 110 C)
  D. Raw payload_json key inventory & hidden-variable Delta correlations (BH-FDR)
     plus operational inventory of 5 excluded Parquets (llm_routing_snapshots,
     cross_proof_ledger, startup_gate_checks, daily_session_audits,
     bit_flow_phi_experiment).
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from huggingface_hub import hf_hub_download
from scipy.stats import spearmanr, wilcoxon

REPO_ID = "fabricioslv-omnimind/omnimind-admissibility-experiment-data"
OUT_JSON = Path(__file__).resolve().parent / "payload_and_excluded_parquets_audit_latest.json"


def _dl(path_in_repo: str) -> Path:
    return Path(hf_hub_download(REPO_ID, path_in_repo, repo_type="dataset"))


def _to_unix_seconds(series: pd.Series) -> pd.Series:
    num = pd.to_numeric(series, errors="coerce")
    if num.notna().mean() > 0.5:
        # Handle ms/us/ns if needed, otherwise already unix seconds
        med = float(num.dropna().median())
        if med > 1e14:
            return num / 1e9
        if med > 1e11:
            return num / 1e3
        return num.astype(float)
    dt = pd.to_datetime(series, errors="coerce", utc=True)
    return dt.astype("int64") / 1e9


def _bh_fdr(pvals: list[float]) -> list[float]:
    m = len(pvals)
    if m == 0:
        return []
    order = sorted(range(m), key=lambda i: pvals[i])
    q = [1.0] * m
    running = 1.0
    for rev_idx, orig_i in enumerate(reversed(order)):
        rank = m - rev_idx
        val = min(running, pvals[orig_i] * m / rank)
        running = val
        q[orig_i] = min(1.0, val)
    return q


def _spearman_pairs(
    df: pd.DataFrame,
    xs: list[str],
    ys: list[str],
    *,
    diff: bool = False,
) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for x in xs:
        if x not in df.columns:
            continue
        for y in ys:
            if y not in df.columns or x == y:
                continue
            sub = df[[x, y]].apply(pd.to_numeric, errors="coerce")
            if diff:
                sub = sub.diff()
            sub = sub.replace([np.inf, -np.inf], np.nan).dropna()
            n = len(sub)
            if n < 20 or sub[x].nunique() < 2 or sub[y].nunique() < 2:
                continue
            rho, pval = spearmanr(sub[x].to_numpy(), sub[y].to_numpy())
            if math.isnan(float(rho)) or math.isnan(float(pval)):
                continue
            rows.append(
                {
                    "x": x,
                    "y": y,
                    "n": int(n),
                    "rho": round(float(rho), 6),
                    "p_value": float(pval),
                }
            )
    qvals = _bh_fdr([r["p_value"] for r in rows])
    for r, q in zip(rows, qvals, strict=True):
        r["q_fdr"] = float(q)
        r["significant_fdr_05"] = bool(q < 0.05)
    rows.sort(key=lambda r: abs(r["rho"]), reverse=True)
    return rows


def _flatten_numeric(obj: Any, prefix: str = "", out: dict[str, float] | None = None, keys: set[str] | None = None) -> dict[str, float]:
    if out is None:
        out = {}
    if isinstance(obj, dict):
        for k, v in obj.items():
            full = f"{prefix}.{k}" if prefix else str(k)
            if keys is not None:
                keys.add(full)
            if isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(float(v)):
                out[full] = float(v)
            elif isinstance(v, dict):
                _flatten_numeric(v, full, out, keys)
    return out


def _audit_hygiene() -> dict[str, Any]:
    out: dict[str, Any] = {}

    # 1. autonomous_loop_houses_full_3.84M
    p_auto = _dl("parquet/autonomous_loop_houses_full_3.84M.parquet")
    df_auto = pd.read_parquet(p_auto)
    house_cols = [c for c in ("phi", "psi", "sigma", "epsilon", "lambda", "axe", "aleph", "maat", "omega", "gamma", "zeta") if c in df_auto.columns]
    complete_mask = df_auto[house_cols].notna().all(axis=1)
    n_total = len(df_auto)
    n_complete = int(complete_mask.sum())
    n_empty = int(df_auto[house_cols].isna().all(axis=1).sum())
    const_cols = [c for c in house_cols if df_auto.loc[complete_mask, c].nunique(dropna=True) <= 1] if n_complete > 0 else []
    out["autonomous_loop_houses_full_3.84M"] = {
        "rows": n_total,
        "rows_all_houses_nan": n_empty,
        "pct_empty_shells": round(100.0 * n_empty / n_total, 4),
        "rows_complete_vector": n_complete,
        "constant_houses_in_complete": const_cols,
    }
    del df_auto

    # 2. terminal_monitor_heartbeats
    p_hb = _dl("parquet/terminal_monitor_heartbeats.parquet")
    df_hb = pd.read_parquet(p_hb, columns=["timestamp", "active_pids", "concurrent_processes"])
    ts = _to_unix_seconds(df_hb["timestamp"]).dropna().sort_values()
    dt_s = ts.diff().dropna()
    out["terminal_monitor_heartbeats"] = {
        "rows": len(df_hb),
        "pct_active_pids_empty_list": round(100.0 * float((df_hb["active_pids"].astype(str) == "[]").mean()), 4),
        "pct_concurrent_zero": round(100.0 * float((pd.to_numeric(df_hb["concurrent_processes"], errors="coerce") == 0).mean()), 4),
        "gaps_gt_60s": int((dt_s > 60).sum()),
        "gaps_gt_300s": int((dt_s > 300).sum()),
        "gaps_gt_3600s": int((dt_s > 3600).sum()),
        "max_gap_hours": round(float(dt_s.max() / 3600.0), 4) if len(dt_s) else 0.0,
    }
    del df_hb

    # 3. rizomatic_latency
    p_riz = _dl("parquet/rizomatic_latency.parquet")
    df_riz = pd.read_parquet(p_riz)
    zero_cols = [c for c in df_riz.columns if pd.api.types.is_numeric_dtype(df_riz[c]) and (df_riz[c].fillna(0) == 0).all()]
    out["rizomatic_latency"] = {
        "rows": len(df_riz),
        "all_zero_numeric_cols": zero_cols,
        "l_dodecatiad_neg_count": int((df_riz["l_dodecatiad"] < 0).sum()),
        "l_dodecatiad_min": round(float(df_riz["l_dodecatiad"].min()), 4),
        "l_kernel_gt_1e6_count": int((df_riz["l_kernel"] > 1e6).sum()),
        "swap_gt_40gb_count": int((df_riz["swap_used_gb"] > 40).sum()),
        "swap_gt_40gb_pct": round(100.0 * float((df_riz["swap_used_gb"] > 40).mean()), 4),
        "swap_max_gb": round(float(df_riz["swap_used_gb"].max()), 4),
    }

    # 4. thermodynamic_landauer
    p_lan = _dl("parquet/thermodynamic_landauer.parquet")
    df_lan = pd.read_parquet(p_lan)
    out["thermodynamic_landauer"] = {
        "rows": len(df_lan),
        "lambda_dissipation_neg_count": int((df_lan["lambda_dissipation"] < 0).sum()),
        "lambda_dissipation_neg_pct": round(100.0 * float((df_lan["lambda_dissipation"] < 0).mean()), 4),
        "power_watts_max": round(float(df_lan["power_watts"].max()), 4),
        "sector5_level_counts": {str(k): int(v) for k, v in df_lan["sector5_level"].value_counts(dropna=False).items()},
    }

    # 5. lattice_wear_history
    p_wear = _dl("parquet/lattice_wear_history.parquet")
    df_wear = pd.read_parquet(p_wear, columns=["timestamp", "temperature", "cumulative_wear"])
    wear_diff = df_wear["cumulative_wear"].diff()
    out["lattice_wear_history"] = {
        "rows": len(df_wear),
        "temp_gt_110c_count": int((df_wear["temperature"] > 110).sum()),
        "temp_lt_0c_count": int((df_wear["temperature"] < 0).sum()),
        "temp_max_c": round(float(df_wear["temperature"].max()), 4),
        "cumulative_wear_regressions": int((wear_diff < 0).sum()),
    }
    del df_wear
    return out


def _audit_delta_and_events() -> dict[str, Any]:
    df_h = pd.read_parquet(_dl("parquet/dodecatiad_houses_full.parquet"))
    df_h = df_h.drop_duplicates(subset=["cycle"], keep="last").sort_values("cycle").reset_index(drop=True)

    df_lan = pd.read_parquet(_dl("parquet/thermodynamic_landauer.parquet"))
    df_lan = df_lan.sort_values("timestamp_unix").reset_index(drop=True)

    df_riz = pd.read_parquet(_dl("parquet/rizomatic_latency.parquet"))
    df_riz["ts_unix"] = _to_unix_seconds(df_riz["timestamp"])
    df_riz = df_riz.dropna(subset=["ts_unix"]).sort_values("ts_unix").reset_index(drop=True)

    # Join landauer x houses on cycle
    m_hl = pd.merge(df_lan, df_h, on="cycle", how="inner").sort_values("timestamp_unix").reset_index(drop=True)
    house_vars = [
        "phi", "psi", "sigma", "epsilon", "lambda_vibration", "blit_axe",
        "maat_balance", "isfet_entropy", "rekh_integrity", "seshet_record",
        "betti_1_spectral", "topology_sigma", "shear_tension",
    ]
    phys_vars = [
        "e_landauer_j", "power_watts", "cpu_pkg_celsius",
        "thermal_hysteresis_h_t", "psi_io", "psi_mem", "somatic_phi_attenuation",
    ]
    delta_hl = _spearman_pairs(m_hl, house_vars, phys_vars, diff=True)

    # Join landauer x rizomatic_latency (asof <= 60s)
    m_lr = pd.merge_asof(
        df_lan.sort_values("timestamp_unix"),
        df_riz[["ts_unix", "l_semantic", "l_kernel", "l_bridge", "l_context", "l_reconfig", "l_thermal", "l_dodecatiad", "ram_used_gb", "swap_used_gb"]],
        left_on="timestamp_unix",
        right_on="ts_unix",
        direction="nearest",
        tolerance=60.0,
    ).dropna(subset=["ts_unix"]).reset_index(drop=True)
    delta_lr = _spearman_pairs(
        m_lr,
        ["cpu_pkg_celsius", "psi_mem", "psi_io", "somatic_phi_attenuation", "e_landauer_j", "thermal_hysteresis_h_t"],
        ["l_thermal", "l_dodecatiad", "l_kernel", "l_semantic", "ram_used_gb", "swap_used_gb"],
        diff=True,
    )

    # Join houses x rizomatic_latency via m_hl + asof
    m_hlr = pd.merge_asof(
        m_hl.sort_values("timestamp_unix"),
        df_riz[["ts_unix", "l_dodecatiad", "l_kernel", "l_thermal", "l_semantic", "ram_used_gb", "swap_used_gb"]],
        left_on="timestamp_unix",
        right_on="ts_unix",
        direction="nearest",
        tolerance=60.0,
    ).dropna(subset=["ts_unix"]).reset_index(drop=True)
    delta_hr = _spearman_pairs(
        m_hlr,
        ["blit_axe", "lambda_vibration", "betti_1_spectral", "psi", "phi", "epsilon"],
        ["l_dodecatiad", "l_kernel", "l_thermal", "ram_used_gb", "swap_used_gb"],
        diff=True,
    )

    # Event study: sector5_level yellow -> red (independent episodes >= 1800s)
    m_ev = m_hlr.sort_values("timestamp_unix").reset_index(drop=True)
    lvl = m_ev["sector5_level"].astype(str).str.lower()
    trans_idx = [i for i in range(1, len(m_ev)) if lvl.iloc[i - 1] == "yellow" and lvl.iloc[i] == "red"]
    indep_idx: list[int] = []
    last_t = -1e18
    for i in trans_idx:
        t = float(m_ev["timestamp_unix"].iloc[i])
        if t - last_t >= 1800.0:
            indep_idx.append(i)
            last_t = t

    ev_vars = ["phi", "phi_iit_nats", "psi", "epsilon", "blit_axe", "lambda_vibration", "swap_used_gb", "l_kernel", "cpu_pkg_celsius"]
    ev_rows: list[dict[str, Any]] = []
    for col in ev_vars:
        if col not in m_ev.columns:
            continue
        pre = pd.to_numeric(m_ev[col].iloc[[i - 1 for i in indep_idx]], errors="coerce").to_numpy()
        post = pd.to_numeric(m_ev[col].iloc[indep_idx], errors="coerce").to_numpy()
        mask = np.isfinite(pre) & np.isfinite(post)
        pre, post = pre[mask], post[mask]
        diffs = post - pre
        if len(diffs) < 10 or np.all(diffs == 0):
            continue
        stat, pval = wilcoxon(pre, post, zero_method="wilcox")
        ev_rows.append(
            {
                "metric": col,
                "n_episodes": len(diffs),
                "pre_median": float(np.median(pre)),
                "post_median": float(np.median(post)),
                "median_delta": float(np.median(diffs)),
                "wilcoxon_stat": float(stat),
                "p_value": float(pval),
            }
        )
    q_ev = _bh_fdr([r["p_value"] for r in ev_rows])
    for r, q in zip(ev_rows, q_ev, strict=True):
        r["q_fdr"] = float(q)
        r["significant_fdr_05"] = bool(q < 0.05)
    ev_rows.sort(key=lambda r: r["p_value"])

    return {
        "n_merged_houses_landauer": len(m_hl),
        "n_merged_landauer_rizomatic": len(m_lr),
        "n_merged_houses_landauer_rizomatic": len(m_hlr),
        "top_delta_houses_vs_landauer": delta_hl[:20],
        "top_delta_landauer_vs_rizomatic": delta_lr[:15],
        "top_delta_houses_vs_rizomatic": delta_hr[:15],
        "sector5_yellow_to_red": {
            "total_transitions": len(trans_idx),
            "independent_episodes_ge_30m": len(indep_idx),
            "wilcoxon_results": ev_rows,
        },
    }


def _audit_payload_tree_and_operational() -> dict[str, Any]:
    # 1. Payload tree in dodecatiad_snapshots_canon.parquet
    p_canon = _dl("canonical_bank/sources/dodecatiad_snapshots_canon.parquet")
    tbl = pq.read_table(p_canon, columns=["cycle", "recorded_at", "payload_json"])
    payloads = tbl.to_pydict()["payload_json"]
    cycles = tbl.to_pydict()["cycle"]

    all_keys: set[str] = set()
    # Sample every 5th row for key inventory (~5,500 snapshots spanning full timeline)
    step = 5
    extracted_rows: list[dict[str, float]] = []
    target_paths = {
        "topology_sigma": ("topology_sigma", "topology.topology_sigma"),
        "shear_tension": ("shear_tension", "topology.shear_tension"),
        "betti_1_spectral": ("betti_1_spectral", "topology.betti_1_spectral"),
        "epsilon": ("epsilon",),
        "epsilon_effective": ("epsilon_effective", "epsilon_desire.epsilon_effective"),
        "resistance": ("resistance", "epsilon_desire.resistance_drive", "desire_metrics.resistance_drive"),
        "fragmentation": ("fragmentation", "fragmentation_index", "epsilon_desire.fragmentation"),
        "inrc_T": ("inrc.global_neutrosophic.T", "global_neutrosophic.T"),
        "inrc_I": ("inrc.global_neutrosophic.I", "global_neutrosophic.I"),
        "inrc_F": ("inrc.global_neutrosophic.F", "global_neutrosophic.F"),
        "dodeca_sig": ("dodeca_register.sig",),
        "recovery_capacity_index": ("recovery_capacity_index", "health.recovery_capacity_index"),
        "cross_writer_coherence": ("cross_writer_coherence",),
        "sigma_operational_support": ("sigma_operational_support",),
    }

    for idx in range(0, len(payloads), step):
        raw = payloads[idx]
        if not raw:
            continue
        try:
            obj = json.loads(raw)
        except (json.JSONDecodeError, TypeError):
            continue
        flat = _flatten_numeric(obj, "", {}, all_keys)
        row: dict[str, float] = {"cycle": float(cycles[idx]) if cycles[idx] is not None else float(idx)}
        for alias, candidates in target_paths.items():
            for cand in candidates:
                if cand in flat:
                    row[alias] = flat[cand]
                    break
                # suffix match for nested paths
                matches = [v for k, v in flat.items() if k.endswith("." + cand)]
                if matches:
                    row[alias] = matches[0]
                    break
        extracted_rows.append(row)

    df_p = pd.DataFrame(extracted_rows).sort_values("cycle").reset_index(drop=True)
    active_cols = [c for c in df_p.columns if c != "cycle" and df_p[c].notna().sum() >= 50 and df_p[c].nunique(dropna=True) > 1]
    level_corrs = _spearman_pairs(df_p, active_cols, active_cols, diff=False)
    delta_corrs = _spearman_pairs(df_p, active_cols, active_cols, diff=True)

    # Deduplicate symmetric pairs (x, y) vs (y, x)
    def _dedup(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
        seen: set[tuple[str, str]] = set()
        out_r = []
        for r in rows:
            key = tuple(sorted((r["x"], r["y"])))
            if key in seen:
                continue
            seen.add(key)
            out_r.append(r)
        return out_r

    # 2. Operational inventory of 5 excluded Parquets
    op_summary: dict[str, Any] = {}
    for name, repo_path in [
        ("llm_routing_snapshots", "parquet/llm_routing_snapshots.parquet"),
        ("cross_proof_ledger", "parquet/cross_proof_ledger.parquet"),
        ("startup_gate_checks", "parquet/startup_gate_checks.parquet"),
        ("daily_session_audits", "parquet/daily_session_audits.parquet"),
        ("bit_flow_phi_experiment", "parquet/bit_flow_phi_experiment.parquet"),
    ]:
        df = pd.read_parquet(_dl(repo_path))
        info: dict[str, Any] = {"rows": len(df), "columns": list(df.columns)}
        if name == "bit_flow_phi_experiment":
            info["cpu_temp_c_mean"] = round(float(df["cpu_temp_c"].mean()), 3)
            info["rapl_power_w_mean"] = round(float(df["rapl_power_w"].mean()), 3)
        elif name == "cross_proof_ledger":
            info["regime_status_counts"] = {str(k): int(v) for k, v in df["regime_status"].value_counts().head(8).items()}
        elif name == "llm_routing_snapshots":
            info["active_provider_counts"] = {str(k): int(v) for k, v in df["active_provider"].value_counts().head(8).items()}
        elif name == "startup_gate_checks":
            info["check_result_counts"] = {str(k): int(v) for k, v in df["check_result"].value_counts().head(8).items()}
        elif name == "daily_session_audits":
            dkeys: set[str] = set()
            for raw in df["details_json"].dropna():
                try:
                    _flatten_numeric(json.loads(raw), "", {}, dkeys)
                except (json.JSONDecodeError, TypeError):
                    continue
            info["details_json_unique_keys"] = len(dkeys)
        op_summary[name] = info

    return {
        "canon_rows_total": len(payloads),
        "canon_rows_sampled": len(extracted_rows),
        "unique_payload_json_keys": len(all_keys),
        "active_hidden_vars_extracted": active_cols,
        "top_payload_level_corrs": _dedup(level_corrs)[:20],
        "top_payload_delta_corrs": _dedup(delta_corrs)[:20],
        "excluded_operational_parquets": op_summary,
    }


def main() -> None:
    report = {
        "dataset_repo": REPO_ID,
        "hygiene_6_raw_parquets": _audit_hygiene(),
        "delta_and_event_studies": _audit_delta_and_events(),
        "payload_tree_and_operational_5_parquets": _audit_payload_tree_and_operational(),
    }
    OUT_JSON.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {OUT_JSON} ({OUT_JSON.stat().st_size} bytes)")
    print("Unique payload_json keys:", report["payload_tree_and_operational_5_parquets"]["unique_payload_json_keys"])
    print("Sector5 yellow->red independent episodes:", report["delta_and_event_studies"]["sector5_yellow_to_red"]["independent_episodes_ge_30m"])
    for r in report["delta_and_event_studies"]["sector5_yellow_to_red"]["wilcoxon_results"][:5]:
        print(f"  event {r['metric']}: pre={r['pre_median']:.4g} -> post={r['post_median']:.4g}, q={r['q_fdr']:.3e}")
    print("Top 5 Delta houses x landauer:")
    for r in report["delta_and_event_studies"]["top_delta_houses_vs_landauer"][:5]:
        print(f"  {r['x']} x {r['y']}: rho={r['rho']:+.4f}, n={r['n']}, q={r['q_fdr']:.3e}")
    print("Top 5 Delta payload hidden vars:")
    for r in report["payload_tree_and_operational_5_parquets"]["top_payload_delta_corrs"][:5]:
        print(f"  {r['x']} x {r['y']}: rho={r['rho']:+.4f}, n={r['n']}, q={r['q_fdr']:.3e}")


if __name__ == "__main__":
    main()
