#!/usr/bin/env python3
"""phi_star_analysis.py — End-to-end Gaussian Φ* analysis on real telemetry.

Extracts continuous per-cycle scalar series from shared_workspace.sqlite
using `system_blanket.extract_node_series()` and
`service_blanket.extract_service_series()`, computes windowed Gaussian Φ*
and circular-shift surrogate null distributions via
`phi_star_empirical.compute_phi_star_report()`, writes
`data/dashboard/blanket_phi_star_analysis.json`, and records snapshots via
`blanket_snapshot.record_report()`.
"""

from __future__ import annotations

import argparse
import json
import logging
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import numpy as np

from omni_coworker.psychoanalysis import blanket_snapshot
from omni_coworker.psychoanalysis.phi_star_empirical import compute_phi_star_report
from omni_coworker.psychoanalysis.service_blanket import extract_service_series
from omni_coworker.psychoanalysis.system_blanket import extract_node_series
from omni_coworker.security.paths import confine_path

logger = logging.getLogger("phi_star_analysis")

DEFAULT_OUT = Path("data/dashboard/blanket_phi_star_analysis.json")


def _clean_layer_series(
    series: dict[str, list[float]], min_coverage: float = 0.5
) -> tuple[dict[str, list[float]], dict[str, Any]]:
    """Drop sparse nodes and cycles containing NaN before Φ* computation.

    `zscore()` marks any column with a single NaN as all-NaN (dropped), so
    raw extractor output must be filtered first — same policy as
    `build_*_bitseqs` (keep only cycles where every selected node is finite).
    Nodes below `min_coverage` finite fraction are dropped entirely (e.g.
    `dodeca_energy`, present only in recent cycles).
    """
    n = len(next(iter(series.values())))
    coverage = {
        nm: float(np.isfinite(np.asarray(col, dtype=float)).mean())
        for nm, col in series.items()
    }
    keep_nodes = [nm for nm in series if coverage[nm] >= min_coverage]
    dropped_sparse = sorted(nm for nm in series if nm not in keep_nodes)
    arr = {nm: np.asarray(series[nm], dtype=float) for nm in keep_nodes}
    keep_idx = [
        i for i in range(n) if all(np.isfinite(arr[nm][i]) for nm in keep_nodes)
    ]
    cleaned = {nm: arr[nm][keep_idx].tolist() for nm in keep_nodes}
    return cleaned, {
        "cycles_total": n,
        "cycles_kept": len(keep_idx),
        "dropped_sparse_nodes": dropped_sparse,
        "node_coverage": {k: round(v, 4) for k, v in coverage.items()},
    }


def build_report(
    db_path: Path,
    window: int = 480,
    step: int = 240,
    null_k: int = 16,
) -> dict[str, Any]:
    """Compute Gaussian Φ* reports for system and service layers."""
    layers: dict[str, Any] = {}
    extractors = (
        ("system", extract_node_series),
        ("service", extract_service_series),
    )
    for layer_name, extractor in extractors:
        logger.info("extracting %s series from %s", layer_name, db_path)
        cycles, series, valid_mask = extractor(db_path)
        n_valid = sum(1 for v in valid_mask if v > 0)
        cleaned, cycles_meta = _clean_layer_series(series)
        logger.info(
            "layer=%s: cycles=%d valid_all_nodes=%d kept=%d nodes=%d %s",
            layer_name,
            len(cycles),
            n_valid,
            cycles_meta["cycles_kept"],
            len(cleaned),
            cycles_meta["dropped_sparse_nodes"],
        )
        layer_report = compute_phi_star_report(
            cleaned,
            layer=layer_name,
            windows=(window, step),
            null_k=null_k,
        )
        layer_report["cycles_meta"] = cycles_meta
        layers[layer_name] = layer_report

    return {
        "generated_at": datetime.now(UTC).isoformat(),
        "label": "[EXP]",
        "measure": "phi_star_gaussiano",
        "layers": layers,
        "tpm_source": "continuous_covariance_empirical",
    }


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run end-to-end Gaussian Φ* analysis on worker telemetry."
    )
    parser.add_argument(
        "--db",
        type=Path,
        default=Path("data/shared_workspace.sqlite"),
        help="Path to shared_workspace.sqlite (default: data/shared_workspace.sqlite)",
    )
    parser.add_argument(
        "--window",
        type=int,
        default=480,
        help="Sliding window size in cycles (default: 480)",
    )
    parser.add_argument(
        "--step",
        type=int,
        default=240,
        help="Sliding window step in cycles (default: 240)",
    )
    parser.add_argument(
        "--null-k",
        type=int,
        default=16,
        help="Number of deterministic circular-shift null surrogates (default: 16)",
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=DEFAULT_OUT,
        help="Output JSON path (default: data/dashboard/blanket_phi_star_analysis.json)",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    args = parse_args(argv)
    try:
        out = confine_path(
            args.out,
            default=DEFAULT_OUT,
        )
    except ValueError as exc:
        logger.error("saída fora das raízes permitidas: %s", exc)
        return 2
    if not args.db.exists():
        logger.error("database not found: %s", args.db)
        return 1

    report = build_report(
        db_path=args.db,
        window=args.window,
        step=args.step,
        null_k=args.null_k,
    )

    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2, ensure_ascii=False))
    logger.info("wrote %s", out)

    for layer_name, layer_report in report["layers"].items():
        try:
            n_rec = blanket_snapshot.record_report(
                {
                    "generated_at": report["generated_at"],
                    "tpm_source": report["tpm_source"],
                    "layers": {layer_name: layer_report},
                },
                layer=layer_name,
                source_file=args.out.name,
            )
            logger.info("recorded %d snapshot rows for layer=%s", n_rec, layer_name)
        except Exception as exc:  # noqa: BLE001 — pulse loop scan_dashboard will capture
            logger.warning("record_report skipped for layer=%s: %s", layer_name, exc)

    for layer_name, layer_report in report["layers"].items():
        overall = layer_report.get("overall") or {}
        print(
            f"[{layer_name}] n_samples={layer_report.get('n_samples')} "
            f"n_windows={overall.get('n_windows')} "
            f"phi={overall.get('phi_mean')} "
            f"phi_null={overall.get('phi_null_mean')} "
            f"phi_above_null={overall.get('phi_above_null_mean')} "
            f"mip_cut={overall.get('mip_cut')} "
            f"reason={overall.get('reason')}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
