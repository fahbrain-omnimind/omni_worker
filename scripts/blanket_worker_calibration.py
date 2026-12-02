#!/usr/bin/env python3
"""blanket_worker_calibration.py — run empirical worker-blanket calibration.

Reads kernel.phi_iit transitions from data/shared_workspace.sqlite, fits
the clinical alpha by TV distance, computes empirical IIT-3.0 Φ with
phi_null control, and writes data/dashboard/blanket_worker_calibration.json.

Usage: PYTHONPATH=src .venv/bin/python scripts/blanket_worker_calibration.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from omni_coworker.psychoanalysis.blanket_calibration import calibrate


def main() -> int:
    report = calibrate(use_pyphi=True)
    out = Path("data/dashboard/blanket_worker_calibration.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2, ensure_ascii=False))
    print(f"wrote {out}")
    print(
        f"events={report.get('n_events')} transitions={report.get('n_transitions')} "
        f"segments={report.get('n_segments')} best_alpha={report.get('best_alpha')} "
        f"tv={report.get('best_tv')} phi_emp={report.get('phi_empirical_last_state', {}).get('phi')}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
