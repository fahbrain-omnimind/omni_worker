#!/usr/bin/env python3
"""Stream-parquetize sovereign_gemelo_runtime_retired_20261206.sqlite into 3 ZSTD Parquet tables
and compute a complete analytical synthesis without loading the 7.73 GB DB into RAM.
"""
from __future__ import annotations

from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import sqlite3
import time
from typing import Any

import pyarrow as pa
import pyarrow.parquet as pq

DB_PATH = Path("/content/omni_worker/data/gemelo_retired_20261206/extracted/sovereign_gemelo_runtime_retired_20261206.sqlite")
OUT_DIR = Path("/content/omni_worker/data/gemelo_retired_20261206/parquet")
OUT_DIR.mkdir(parents=True, exist_ok=True)

CHUNK_SIZE = 500

TOP_FLOAT_KEYS = (
    "phi", "phi_transcendent", "psi", "maat", "entropy", "resonance",
    "omega_raw", "gamma_raw", "dominant_affect_score",
)
TOP_INT_KEYS = (
    "active_lexemes_n", "body_representative_lexemes_n",
)
TOP_STR_KEYS = (
    "subject_process_id", "contract_mode", "observer_mode", "body_activity_status",
    "pressure_status", "sovereign_authority_mode", "dominant_affect_token",
)
HOUSE_FLOAT_KEYS = (
    "phi", "phi_iit_normalized", "phi_iit_nats", "phi_iit_nats_capped", "phi_transcendent",
    "phi_composite_effective", "phi_star_geometric", "quantum_phi_composite",
    "psi", "sigma", "sigma_operational_support", "topology_sigma", "topology_omega",
    "epsilon", "epsilon_effective", "epsilon_desire", "epsilon_resistance", "epsilon_novelty",
    "lambda_vibration", "blit_axe", "axe_vitality_100", "plitogenic_contradiction",
    "aleph_resonance", "maat_balance", "omega_teleology", "gamma_flow", "zeta_void",
    "isfet_entropy", "rekh_integrity", "seshet_record",
    "phase_lock", "lattice_cohesion", "shear_tension", "temporal_delta",
    "cn_composite_score", "hnos_resonance",
    "arbitrator_soma_mean_temp_c", "arbitrator_ina_peak_temp_c",
    "betti_0", "betti_1_spectral",
)
HOUSE_STR_KEYS = (
    "phi_source", "psi_source", "sigma_source", "epsilon_source",
    "epsilon_role_state", "sigma_operational_state", "cn_status", "cn_reason",
    "qbf_cn_status",
)
SUBBLOCK_KEYS = (
    "dodecatiad", "kernel_basal_pulse", "witness_incremental_preview",
    "mesh_operator_inference_surface", "quantum_runtime", "organic_memory_budget",
    "temporal_internal_scale", "body_representative_lexemes", "transport_headers",
    "active_lexemes", "proxy_mediator_runtime",
)


def _to_float(v: Any) -> float | None:
    if isinstance(v, bool) or v is None:
        return None
    if isinstance(v, (int, float)):
        f = float(v)
        return f if math.isfinite(f) else None
    return None


def _to_int(v: Any) -> int | None:
    if isinstance(v, bool) or v is None:
        return None
    if isinstance(v, int):
        return v
    if isinstance(v, float) and math.isfinite(v):
        return int(v)
    return None


def _to_str(v: Any) -> str | None:
    if v is None:
        return None
    return str(v)


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> None:
    t0 = time.time()
    con = sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True)
    cur = con.cursor()
    total_rows = cur.execute("SELECT COUNT(*) FROM sovereign_gemelo_runtime_snapshots").fetchone()[0]

    # Define schemas
    raw_schema = pa.schema([
        ("id", pa.int64()),
        ("recorded_at", pa.float64()),
        ("cycle", pa.int64()),
        ("integration_cycle", pa.int64()),
        ("writer_source", pa.string()),
        ("writer_role", pa.string()),
        ("status", pa.string()),
        ("pressure_level", pa.string()),
        ("bootstrap_stage", pa.string()),
        ("phi_iit_normalized", pa.float64()),
        ("phi_iit_nats", pa.float64()),
        ("sigma", pa.float64()),
        ("epsilon", pa.float64()),
        ("payload_json", pa.large_string()),
    ])

    flat_fields = [
        ("id", pa.int64()),
        ("recorded_at", pa.float64()),
        ("recorded_utc", pa.string()),
        ("cycle", pa.int64()),
        ("integration_cycle", pa.int64()),
        ("writer_source", pa.string()),
        ("writer_role", pa.string()),
        ("status", pa.string()),
        ("pressure_level", pa.string()),
        ("bootstrap_stage", pa.string()),
        ("col_phi_iit_normalized", pa.float64()),
        ("col_phi_iit_nats", pa.float64()),
        ("col_sigma", pa.float64()),
        ("col_epsilon", pa.float64()),
        ("payload_bytes", pa.int64()),
        ("payload_n_keys", pa.int32()),
        ("omni3_ipc_connected", pa.bool_()),
        ("pyphi_canonical_ibits", pa.float64()),
        ("pyphi_canonical_status", pa.string()),
    ]
    for k in TOP_FLOAT_KEYS:
        flat_fields.append((f"top_{k}", pa.float64()))
    for k in TOP_INT_KEYS:
        flat_fields.append((f"top_{k}", pa.int64()))
    for k in TOP_STR_KEYS:
        flat_fields.append((f"top_{k}", pa.string()))
    for k in HOUSE_FLOAT_KEYS:
        flat_fields.append((f"h_{k}", pa.float64()))
    for k in HOUSE_STR_KEYS:
        flat_fields.append((f"h_{k}", pa.string()))
    flat_schema = pa.schema(flat_fields)

    sub_fields = [
        ("id", pa.int64()),
        ("recorded_at", pa.float64()),
        ("payload_bytes", pa.int64()),
        ("payload_n_keys", pa.int32()),
    ]
    for k in SUBBLOCK_KEYS:
        sub_fields.append((f"bytes_{k}", pa.int32()))
    sub_schema = pa.schema(sub_fields)

    p_raw = OUT_DIR / "sovereign_gemelo_raw_full.parquet"
    p_flat = OUT_DIR / "sovereign_gemelo_scalars_and_houses.parquet"
    p_sub = OUT_DIR / "sovereign_gemelo_subblocks_manifest.parquet"

    w_raw = pq.ParquetWriter(p_raw, raw_schema, compression="zstd")
    w_flat = pq.ParquetWriter(p_flat, flat_schema, compression="zstd")
    w_sub = pq.ParquetWriter(p_sub, sub_schema, compression="zstd")

    # Running summary accumulators
    affect_ctr: Counter[str] = Counter()
    cn_status_ctr: Counter[str] = Counter()
    pyphi_status_ctr: Counter[str] = Counter()
    eps_role_ctr: Counter[str] = Counter()
    daily_ctr: Counter[str] = Counter()
    n_keys_ctr: Counter[int] = Counter()
    json_errors = 0
    prev_ts: float | None = None
    gaps_gt_300 = 0
    gaps_gt_3600 = 0
    max_gap_s = 0.0
    sub_present: Counter[str] = Counter()
    temp_vals: list[float] = []
    phi_vals: list[float] = []
    psi_vals: list[float] = []
    pl_vals: list[float] = []
    coh_vals: list[float] = []
    pyphi_vals: list[float] = []

    cur.execute("""
        SELECT id, recorded_at, cycle, integration_cycle, writer_source, writer_role,
               status, pressure_level, bootstrap_stage,
               phi_iit_normalized, phi_iit_nats, sigma, epsilon, payload_json
        FROM sovereign_gemelo_runtime_snapshots
        ORDER BY id ASC
    """)

    processed = 0
    while True:
        rows = cur.fetchmany(CHUNK_SIZE)
        if not rows:
            break

        raw_cols = {f.name: [] for f in raw_schema}
        flat_cols = {f.name: [] for f in flat_schema}
        sub_cols = {f.name: [] for f in sub_schema}

        for r in rows:
            (rid, rec_at, cyc, int_cyc, w_src, w_role, st, p_lvl, b_stg,
             c_phi_n, c_phi_nats, c_sig, c_eps, pjson) = r

            raw_cols["id"].append(rid)
            raw_cols["recorded_at"].append(rec_at)
            raw_cols["cycle"].append(cyc)
            raw_cols["integration_cycle"].append(int_cyc)
            raw_cols["writer_source"].append(w_src)
            raw_cols["writer_role"].append(w_role)
            raw_cols["status"].append(st)
            raw_cols["pressure_level"].append(p_lvl)
            raw_cols["bootstrap_stage"].append(b_stg)
            raw_cols["phi_iit_normalized"].append(c_phi_n)
            raw_cols["phi_iit_nats"].append(c_phi_nats)
            raw_cols["sigma"].append(c_sig)
            raw_cols["epsilon"].append(c_eps)
            raw_cols["payload_json"].append(pjson)

            if rec_at is not None:
                iso = datetime.fromtimestamp(rec_at, timezone.utc).isoformat()
                daily_ctr[iso[:10]] += 1
                if prev_ts is not None:
                    dt = rec_at - prev_ts
                    if dt > 300.0:
                        gaps_gt_300 += 1
                    if dt > 3600.0:
                        gaps_gt_3600 += 1
                    if dt > max_gap_s:
                        max_gap_s = dt
                prev_ts = rec_at
            else:
                iso = None

            pbytes = len(pjson) if isinstance(pjson, str) else 0
            try:
                d = json.loads(pjson) if isinstance(pjson, str) else {}
                if not isinstance(d, dict):
                    d = {}
            except Exception:
                json_errors += 1
                d = {}

            n_keys = len(d)
            n_keys_ctr[n_keys] += 1
            dod = d.get("dodecatiad") if isinstance(d.get("dodecatiad"), dict) else {}
            houses = dod.get("houses") if isinstance(dod.get("houses"), dict) else {}

            flat_cols["id"].append(rid)
            flat_cols["recorded_at"].append(rec_at)
            flat_cols["recorded_utc"].append(iso)
            flat_cols["cycle"].append(cyc)
            flat_cols["integration_cycle"].append(int_cyc)
            flat_cols["writer_source"].append(w_src)
            flat_cols["writer_role"].append(w_role)
            flat_cols["status"].append(st)
            flat_cols["pressure_level"].append(p_lvl)
            flat_cols["bootstrap_stage"].append(b_stg)
            flat_cols["col_phi_iit_normalized"].append(_to_float(c_phi_n))
            flat_cols["col_phi_iit_nats"].append(_to_float(c_phi_nats))
            flat_cols["col_sigma"].append(_to_float(c_sig))
            flat_cols["col_epsilon"].append(_to_float(c_eps))
            flat_cols["payload_bytes"].append(pbytes)
            flat_cols["payload_n_keys"].append(n_keys)
            ipc = d.get("omni3_ipc_connected")
            flat_cols["omni3_ipc_connected"].append(bool(ipc) if isinstance(ipc, bool) else None)
            pyphi_ib = _to_float(dod.get("phi_pyphi_canonical_ibits"))
            flat_cols["pyphi_canonical_ibits"].append(pyphi_ib)
            if pyphi_ib is not None:
                pyphi_vals.append(pyphi_ib)
            pyphi_st = _to_str(dod.get("pyphi_canonical_status"))
            flat_cols["pyphi_canonical_status"].append(pyphi_st)
            if pyphi_st:
                pyphi_status_ctr[pyphi_st] += 1

            for k in TOP_FLOAT_KEYS:
                flat_cols[f"top_{k}"].append(_to_float(d.get(k)))
            for k in TOP_INT_KEYS:
                flat_cols[f"top_{k}"].append(_to_int(d.get(k)))
            for k in TOP_STR_KEYS:
                val = _to_str(d.get(k))
                flat_cols[f"top_{k}"].append(val)
                if k == "dominant_affect_token" and val:
                    affect_ctr[val] += 1

            for k in HOUSE_FLOAT_KEYS:
                fv = _to_float(houses.get(k))
                flat_cols[f"h_{k}"].append(fv)
                if k == "arbitrator_soma_mean_temp_c" and fv is not None:
                    temp_vals.append(fv)
                elif k == "phi_iit_normalized" and fv is not None:
                    phi_vals.append(fv)
                elif k == "psi" and fv is not None:
                    psi_vals.append(fv)
                elif k == "phase_lock" and fv is not None:
                    pl_vals.append(fv)
                elif k == "lattice_cohesion" and fv is not None:
                    coh_vals.append(fv)

            for k in HOUSE_STR_KEYS:
                sv = _to_str(houses.get(k))
                flat_cols[f"h_{k}"].append(sv)
                if k == "cn_status" and sv:
                    cn_status_ctr[sv] += 1
                elif k == "epsilon_role_state" and sv:
                    eps_role_ctr[sv] += 1

            sub_cols["id"].append(rid)
            sub_cols["recorded_at"].append(rec_at)
            sub_cols["payload_bytes"].append(pbytes)
            sub_cols["payload_n_keys"].append(n_keys)
            for k in SUBBLOCK_KEYS:
                if k in d and d[k] is not None:
                    sub_present[k] += 1
                    sub_cols[f"bytes_{k}"].append(len(json.dumps(d[k], separators=(",", ":"))))
                else:
                    sub_cols[f"bytes_{k}"].append(0)

        w_raw.write_table(pa.Table.from_pydict(raw_cols, schema=raw_schema))
        w_flat.write_table(pa.Table.from_pydict(flat_cols, schema=flat_schema))
        w_sub.write_table(pa.Table.from_pydict(sub_cols, schema=sub_schema))

        processed += len(rows)
        if processed % 5000 == 0 or processed == total_rows:
            print(f"[parquetize] {processed}/{total_rows} rows ({time.time() - t0:.1f}s)", flush=True)

    w_raw.close()
    w_flat.close()
    w_sub.close()
    con.close()

    def _qstats(arr: list[float]) -> dict[str, Any]:
        if not arr:
            return {"n": 0}
        s = sorted(arr)
        n = len(s)
        return {
            "n": n,
            "min": round(s[0], 6),
            "p10": round(s[int(0.10 * (n - 1))], 6),
            "p50": round(s[n // 2], 6),
            "p90": round(s[int(0.90 * (n - 1))], 6),
            "max": round(s[-1], 6),
            "mean": round(sum(s) / n, 6),
        }

    summary = {
        "source_sqlite": str(DB_PATH),
        "source_size_bytes": DB_PATH.stat().st_size,
        "total_rows": total_rows,
        "json_parse_errors": json_errors,
        "elapsed_s": round(time.time() - t0, 2),
        "gaps": {"gt_300s": gaps_gt_300, "gt_3600s": gaps_gt_3600, "max_gap_s": round(max_gap_s, 1)},
        "days_covered": len(daily_ctr),
        "daily_counts": dict(sorted(daily_ctr.items())),
        "payload_n_keys_top": dict(n_keys_ctr.most_common(10)),
        "subblock_presence": dict(sub_present),
        "dominant_affect_top15": dict(affect_ctr.most_common(15)),
        "cn_status_counts": dict(cn_status_ctr),
        "pyphi_canonical_status_counts": dict(pyphi_status_ctr),
        "epsilon_role_state_counts": dict(eps_role_ctr),
        "distributions": {
            "h_arbitrator_soma_mean_temp_c": _qstats(temp_vals),
            "h_phi_iit_normalized": _qstats(phi_vals),
            "h_psi": _qstats(psi_vals),
            "h_phase_lock": _qstats(pl_vals),
            "h_lattice_cohesion": _qstats(coh_vals),
            "pyphi_canonical_ibits": _qstats(pyphi_vals),
        },
        "parquets": {
            p.name: {
                "size_bytes": p.stat().st_size,
                "size_mb": round(p.stat().st_size / 1e6, 2),
                "sha256": _sha256(p),
                "num_rows": pq.read_metadata(p).num_rows,
                "num_columns": pq.read_metadata(p).num_columns,
            }
            for p in (p_raw, p_flat, p_sub)
        },
    }
    (OUT_DIR / "summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print("DONE!", json.dumps(summary["parquets"], indent=2))


if __name__ == "__main__":
    main()
