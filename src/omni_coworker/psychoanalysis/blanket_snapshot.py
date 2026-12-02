"""blanket_snapshot.py — Consolidated parquet snapshots of blanket measures.

English: every blanket analysis JSON (human fMRI/EEG, worker calibration,
system hardware, service passages) gets flattened into rows and appended
to daily+hourly parquet partitions under `data/blanket_snapshots/`:

    data/blanket_snapshots/dt=YYYY-MM-DD/hour=HH/data.parquet

Rows are deduplicated on (layer, generated_at) so re-scanning the same
JSON is idempotent. This is the persistent time-series the audit asked
for — the "salvamento consolidado" of all Φ measures, parquetized by
period of day.

pt-BR: consolida os JSONs de análise dos blankets em parquet por
dia/hora — série temporal persistente de todas as medidas Φ.
"""

from __future__ import annotations

import json
import logging
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pyarrow as pa
import pyarrow.parquet as pq

logger = logging.getLogger(__name__)

SNAPSHOT_ROOT = Path("data/blanket_snapshots")
DASHBOARD_DIR = Path("data/dashboard")

SCHEMA = pa.schema(
    [
        ("layer", pa.string()),
        ("generated_at", pa.string()),
        ("phi", pa.float64()),
        ("phi_null", pa.float64()),
        ("phi_above_null", pa.float64()),
        ("major_complex", pa.string()),
        ("mip_cut", pa.string()),
        ("reason", pa.string()),
        ("n_transitions", pa.int64()),
        ("coverage", pa.float64()),
        ("tpm_source", pa.string()),
        ("extra", pa.string()),
        ("source_file", pa.string()),
        ("recorded_at", pa.string()),
    ]
)


def _walk_phi_nodes(obj: Any, path: str = "") -> list[tuple[str, dict]]:
    """Recursively find dicts that carry a 'phi' or 'phi_mean' measurement."""
    found = []
    if isinstance(obj, dict):
        if "phi" in obj and isinstance(obj.get("phi"), (int, float, type(None))):
            found.append((path or "root", obj))
        elif isinstance(obj.get("phi_mean"), (int, float)):
            # aggregate blocks (overall/by_condition) carry phi_mean
            found.append((path or "root", {**obj, "phi": obj["phi_mean"]}))
        for k, v in obj.items():
            found.extend(_walk_phi_nodes(v, f"{path}.{k}" if path else str(k)))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            found.extend(_walk_phi_nodes(v, f"{path}[{i}]"))
    return found


def _row_from(path: str, node: dict, fname: str, gen_at: str) -> dict[str, Any]:
    extra = {
        k: node[k]
        for k in ("condition", "state", "nodes", "node_order", "alpha", "best_alpha")
        if k in node and not isinstance(node[k], (dict, list))
    }
    mc = node.get("major_complex")
    return {
        "layer": f"{Path(fname).stem}:{path}",
        "generated_at": gen_at,
        "phi": node.get("phi") if isinstance(node.get("phi"), (int, float)) else None,
        "phi_null": node.get("phi_null") if isinstance(node.get("phi_null"), (int, float)) else None,
        "phi_above_null": node.get("phi_above_null")
        if isinstance(node.get("phi_above_null"), (int, float))
        else None,
        "major_complex": json.dumps(mc) if mc is not None else None,
        "mip_cut": node.get("mip_cut") if isinstance(node.get("mip_cut"), str) else None,
        "reason": node.get("reason") if isinstance(node.get("reason"), str) else None,
        "n_transitions": None,
        "coverage": None,
        "tpm_source": node.get("tpm_source") if isinstance(node.get("tpm_source"), str) else None,
        "extra": json.dumps(extra) if extra else None,
        "source_file": fname,
        "recorded_at": datetime.now(UTC).isoformat(),
    }


def _fill_metrics(row: dict, report: dict, node_path: str) -> dict:
    """Backfill n_transitions/coverage from sibling tpm_meta when present."""
    tm = report.get("tpm_meta") or {}
    if row["n_transitions"] is None and isinstance(tm.get("n_transitions"), int):
        row["n_transitions"] = tm["n_transitions"]
    if row["coverage"] is None and isinstance(tm.get("coverage"), (int, float)):
        row["coverage"] = float(tm["coverage"])
    if row["tpm_source"] is None and isinstance(report.get("tpm_source"), str):
        row["tpm_source"] = report["tpm_source"]
    return row


def scan_dashboard(dashboard_dir: str | Path | None = None) -> int:
    """Scan *blanket*.json files and append their phi rows to parquet."""
    d = Path(dashboard_dir) if dashboard_dir is not None else DASHBOARD_DIR
    if not d.is_dir():
        logger.warning("dashboard dir missing: %s", d)
        return 0
    recorded = 0
    for jf in sorted(d.glob("*blanket*.json")):
        try:
            report = json.loads(jf.read_text())
        except (json.JSONDecodeError, OSError) as exc:
            logger.warning("skip %s: %s", jf, exc)
            continue
        gen_at = str(report.get("generated_at") or jf.stat().st_mtime)
        rows = []
        for path, node in _walk_phi_nodes(report):
            if node.get("phi") is None and node.get("phi_above_null") is None:
                continue  # pyphi-unavailable shells carry no measurement
            row = _row_from(path, node, jf.name, gen_at)
            rows.append(_fill_metrics(row, report, path))
        if rows:
            recorded += _append_rows(rows)
            logger.info("%s: %d phi rows", jf.name, len(rows))
    return recorded


def record_report(report: dict, layer: str, source_file: str = "inline") -> int:
    """Append a single in-memory report (e.g. fresh analysis result)."""
    gen_at = str(report.get("generated_at") or datetime.now(UTC).isoformat())
    rows = []
    for path, node in _walk_phi_nodes(report):
        if node.get("phi") is None and node.get("phi_above_null") is None:
            continue
        row = _row_from(path, node, source_file, gen_at)
        rows.append(_fill_metrics(row, report, path))
    if rows:
        return _append_rows(rows)
    return 0


def _partition_dir(ts: datetime) -> Path:
    return SNAPSHOT_ROOT / f"dt={ts:%Y-%m-%d}" / f"hour={ts:%H}"


def _append_rows(rows: list[dict[str, Any]]) -> int:
    """Append rows to the day/hour partition, dedup on (layer, generated_at).

    Returns the number of NEW rows written (0 when all are duplicates).
    """
    now = datetime.now(UTC)
    pdir = _partition_dir(now)
    pdir.mkdir(parents=True, exist_ok=True)
    pq_path = pdir / "data.parquet"

    new_count = len(rows)
    if pq_path.exists():
        try:
            existing = pq.read_table(pq_path).to_pylist()
            seen = {(r["layer"], r["generated_at"]) for r in existing}
            rows = [r for r in rows if (r["layer"], r["generated_at"]) not in seen]
            new_count = len(rows)
            if not rows:
                return 0
            rows = existing + rows
        except Exception as exc:  # noqa: BLE001 — corrupt parquet → rewrite fresh
            logger.warning("existing parquet unreadable (%s); rewriting", exc)
            new_count = len(rows)
    pq.write_table(pa.Table.from_pylist(rows, schema=SCHEMA), pq_path)
    return new_count
