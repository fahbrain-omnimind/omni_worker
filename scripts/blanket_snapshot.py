#!/usr/bin/env python3
"""blanket_snapshot.py — consolidate blanket analysis JSONs into parquet.

Usage:
  PYTHONPATH=src .venv/bin/python scripts/blanket_snapshot.py --scan
  PYTHONPATH=src .venv/bin/python scripts/blanket_snapshot.py --file data/dashboard/service_blanket_analysis.json
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from omni_coworker.psychoanalysis.blanket_snapshot import record_report, scan_dashboard
from omni_coworker.security.paths import confine_path


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--scan", action="store_true", help="scan data/dashboard/*blanket*.json")
    ap.add_argument("--file", help="record a single JSON report")
    args = ap.parse_args()
    if args.file:
        try:
            report_path = confine_path(args.file, default=None)
        except ValueError as exc:
            print(f"Erro: {exc}", file=sys.stderr)
            return 2
        report = json.loads(report_path.read_text())
        n = record_report(report, layer=Path(args.file).stem, source_file=args.file)
        print(f"recorded {n} rows from {args.file}")
    else:
        n = scan_dashboard()
        print(f"scan_dashboard recorded {n} rows")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
