#!/usr/bin/env python3
"""Uniformize campaign provenance: writes `manifest.json` into each `data/<campaign>` dir.

Only measured facts are recorded ([DADO]): subdir inventories, case counts from
results.json / *.jsonl records, file mtimes, rubric fields where a prior manifest
recorded them. Anything not recorded on disk is marked "NAO LOCALIZADO" — the
manifest never infers rubric/seed/mode from directory names.

Usage:
    .venv/bin/python scripts/build_campaign_manifests.py            # write all
    .venv/bin/python scripts/build_campaign_manifests.py --dry-run  # print only
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import UTC, datetime
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
DATA = REPO / "data"

CAMPAIGN_GLOBS = ("cosmo_*", "music_experiment*", "psicodiagnostico_v")


def _utc(ts: float) -> str:
    return datetime.fromtimestamp(ts, UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def _count_cases(path: Path) -> int | None:
    """Cases in a results.json ({total_cases|records|cases}) or a *.jsonl.

    NOTE: batch-level manifest.json holds case DEFINITIONS, not results — it is
    deliberately not a counting source (would double-count against checkpoints).
    """
    try:
        if path.suffix == ".jsonl":
            return sum(1 for ln in path.read_text(encoding="utf-8", errors="replace").splitlines() if ln.strip())
        d = json.loads(path.read_text(encoding="utf-8", errors="replace"))
        if isinstance(d, list):
            return len(d)
        if isinstance(d, dict):
            if isinstance(d.get("total_cases"), int):
                return d["total_cases"]
            for key in ("records", "cases", "results"):
                if isinstance(d.get(key), list):
                    return len(d[key])
    except Exception:  # noqa: BLE001 — unreadable/partial artifact must not abort the sweep
        return None
    return None


def _scan_unit(unit: Path) -> dict:
    """Measured inventory of one batch/arm subdirectory (or top-level files)."""
    files = [p for p in unit.rglob("*") if p.is_file()]
    unit_info: dict = {"n_files": len(files)}
    if files:
        ts = [p.stat().st_mtime for p in files]
        unit_info["first_write_utc"] = _utc(min(ts))
        unit_info["last_write_utc"] = _utc(max(ts))
    # canonical results.json first; *.jsonl records are per-case checkpoints of
    # the SAME run — only count them when no results.json exists (no double count)
    total = _count_cases(unit / "results.json") if (unit / "results.json").is_file() else None
    if not total:
        total = 0
        for cand in sorted(unit.glob("*.jsonl")):
            n = _count_cases(cand)
            if n:
                total += n
        if not total:
            for cand in sorted(unit.glob("*.json")):
                if cand.name in ("manifest.json", "queue_state.json"):
                    continue  # definitions/state, not results
                n = _count_cases(cand)
                if n:
                    total += n
    if total:
        unit_info["n_cases"] = total
    return unit_info


def build_manifest(camp: Path) -> dict:
    prior: dict = {}
    for cand in (camp / "manifest.json", camp / "queue_state.json"):
        if cand.is_file():
            try:
                prior = json.loads(cand.read_text(encoding="utf-8"))
                break
            except Exception:  # noqa: BLE001 — malformed prior manifest → treat as absent
                prior = {}

    files = [p for p in camp.rglob("*") if p.is_file() and p.name not in ("manifest.json",)]
    subdirs = sorted(p.name for p in camp.iterdir() if p.is_dir())

    manifest: dict = {
        "campaign": camp.name,
        "manifest_version": "v1_20261209",
        "generated_utc": _utc(datetime.now(UTC).timestamp()),
        "n_files": len(files),
        "units": {sd: _scan_unit(camp / sd) for sd in subdirs},
    }
    if files:
        ts = [p.stat().st_mtime for p in files]
        manifest["first_write_utc"] = _utc(min(ts))
        manifest["last_write_utc"] = _utc(max(ts))
    manifest["n_cases_total"] = sum(u.get("n_cases", 0) for u in manifest["units"].values()) or None

    # recorded provenance only — never inferred
    manifest["provenance"] = {
        "dataset": prior.get("dataset", "NAO LOCALIZADO"),
        "rubric_version": prior.get("rubric_version", "NAO LOCALIZADO"),
        "rubric_sha256": prior.get("rubric_sha256", "NAO LOCALIZADO"),
        "batch_size": prior.get("batch_size", "NAO LOCALIZADO"),
        "source_manifest": prior.get("dataset") and camp.name or None,
    }
    manifest["replication"] = {
        "entry_point": "scripts/replicate_campaign.sh " + camp.name,
        "note": "matrix declarativa em scripts/experiments/replication_matrix.json",
    }
    return manifest


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    camps = sorted({p for g in CAMPAIGN_GLOBS for p in DATA.glob(g) if p.is_dir()})
    for camp in camps:
        m = build_manifest(camp)
        if args.dry_run:
            cases = m["n_cases_total"]
            rub = m["provenance"]["rubric_version"]
            print(f"{camp.name}: {m['n_files']} arq, {len(m['units'])} units, "
                  f"cases={cases}, rubric={rub}")
        else:
            (camp / "manifest.json").write_text(
                json.dumps(m, indent=2, ensure_ascii=False), encoding="utf-8")
            print(f"[manifest] {camp.name}: {m['n_files']} arq, cases={m['n_cases_total']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
