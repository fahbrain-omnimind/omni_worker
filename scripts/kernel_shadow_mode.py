#!/usr/bin/env python3
"""Read-only shadow-mode probe comparing live Gemma Lab affect against Rust crates.

Never writes to production SQLite databases; logs shadow JSONL telemetry to
data/monitor/kernel_shadow_20261127.jsonl.
"""

from __future__ import annotations

import json
import time
from pathlib import Path

import httpx
import omnimind_entropic_memory as em
import omnimind_expectation_rs as ex
import omnimind_freud10d as fr
import omnimind_kernel_compute as kc
import omnimind_sovereign_kuramoto as ku


def main() -> None:
    repo = Path(__file__).resolve().parent.parent
    out_path = repo / "data" / "monitor" / "kernel_shadow_20261127.jsonl"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    endpoints = {
        "analyst_12b": "http://127.0.0.1:8098/erika/affect",
        "executor_e4b": "http://127.0.0.1:8099/erika/affect",
        "worker_soul": "http://127.0.0.1:8081/soul/state",
    }

    records = []
    with httpx.Client(timeout=5.0) as client:
        for name, url in endpoints.items():
            try:
                resp = client.get(url)
                payload = resp.json() if resp.status_code == 200 else {"http_status": resp.status_code}
            except (httpx.HTTPError, httpx.TimeoutException, json.JSONDecodeError, ValueError) as exc:
                payload = {"error": str(exc)}

            phi = float(payload.get("phi", 0.5) or 0.5)
            psi = float(payload.get("psi", 0.5) or 0.5)
            eps = float(payload.get("epsilon", 0.3) or 0.3)

            rust_maat = float(kc.compute_maat_balance(phi, psi, eps))
            phi_ref = max(0.0, float(phi))
            psi_ref = max(0.0, min(1.0, float(psi)))
            eps_ref = max(0.0, min(1.0, float(eps)))
            dyad = max(0.0, min(1.0, (psi_ref + eps_ref) / 2.0))
            py_maat = max(0.0, min(1.0, 1.0 - min(1.0, abs(phi_ref - dyad) / max(1.0, phi_ref))))
            max_abs_diff = abs(rust_maat - py_maat)

            app = fr.Freud10DApparatus()
            f_vals = fr.freudian_values_from_state(app.state_vector())
            mem_state = em.state_from_age(1.0, 24.0, phi, 3)
            solver = ku.SovereignKuramotoSolver(
                [1.0 + 0.05 * i for i in range(6)],
                [0.2] * 36,
                [0.1 * i for i in range(6)],
            )
            solver.run(10, 0.05)

            rec = {
                "ts_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                "target": name,
                "url": url,
                "live_ok": "error" not in payload and "http_status" not in payload,
                "rust_maat_balance": round(rust_maat, 6),
                "py_maat_balance": round(py_maat, 6),
                "parity_abs_diff": max_abs_diff,
                "freud10d_phi": round(float(f_vals["phi"]), 6),
                "entropic_retention_priority": round(float(mem_state["retention_priority"]), 6),
                "kuramoto_r_pair": round(float(solver.order_parameter_pair()), 6),
                "expectation_health_ok": bool(ex.health()),
            }
            records.append(rec)

    with out_path.open("a", encoding="utf-8") as fh:
        for rec in records:
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")

    print(json.dumps(records, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
