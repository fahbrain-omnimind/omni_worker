#!/usr/bin/env python3
"""service_blanket_analysis.py — IIT-3.0 Phi over service-passage layer.

Extracts brain affect entropy/hidden-norm, feedback.loop pred_err/
arousal per kernel cycle; empirical TPM + Phi + phi_null.
Writes data/dashboard/service_blanket_analysis.json.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from omni_coworker.psychoanalysis.service_blanket import compute_service_phi


def main() -> int:
    report = compute_service_phi(use_pyphi=True)
    out = Path("data/dashboard/service_blanket_analysis.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2, ensure_ascii=False))
    phi = report.get("phi", {})
    print(f"wrote {out}")
    print(
        f"cycles={report.get('cycles_meta', {}).get('n_cycles')} "
        f"phi={phi.get('phi')} phi_null={phi.get('phi_null')} "
        f"reason={phi.get('reason')}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
