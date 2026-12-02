#!/usr/bin/env python3
"""system_blanket_analysis.py — IIT-3.0 Phi over the REAL causal network.

Samples hw_cpu/hw_ram/hw_vram/hw_temp/sys_coherence/sys_pressure per
kernel cycle from shared_workspace.sqlite, binarizes by quantile
dead-band, estimates the empirical TPM, computes Phi + phi_null.
Writes data/dashboard/system_blanket_analysis.json.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from omni_coworker.psychoanalysis.system_blanket import compute_system_phi


def main() -> int:
    report = compute_system_phi(use_pyphi=True)
    out = Path("data/dashboard/system_blanket_analysis.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2, ensure_ascii=False))
    phi = report.get("phi", {})
    print(f"wrote {out}")
    print(
        f"cycles={report.get('cycles_meta', {}).get('n_cycles')} "
        f"transitions={report.get('tpm_meta', {}).get('n_transitions')} "
        f"phi={phi.get('phi')} phi_null={phi.get('phi_null')} "
        f"reason={phi.get('reason')}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
