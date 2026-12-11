#!/usr/bin/env python3
"""build_quantum_real_pack — empacota dados quânticos REAIS do i5 em npz público.

Fontes [DADO] (artefatos dos estudos públicos, não simulados por este script):
  - /content/QTask_20260908*.zip          resultados QPU Wukong 2-qubit (probs)
  - /content/0FA566F6C1ADC85*.json        task avulsa QTask
  - /content/wukong_topology_wk_c180*.json calibração real Wukong C180/C180_2
  - ibm_quantum_runs.db (backup i5)       CHSH/GHZ/Borromean/jobs ibm_real +
                                        hardware_encounters T1/T2
  - /content/tribunal_v4.db               medições CHSH/Bell/entanglement reais

Saída: reference/quantum_real_pack.npz — arrays numéricos + meta_json de
proveniência. Pequeno (~<100KB), versionado no git, consumido por
psychology/lack_bridge._zz_* quando um |ZZ| real é pedido.
"""
from __future__ import annotations

import json
import sys
import zipfile
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from omni_coworker.security.paths import (
    confine_path,
    open_readonly_sqlite,
    runtime_dir,
)

OUT = ROOT / "reference" / "quantum_real_pack.npz"
CONTENT = Path("/content")

_RUNTIME_IBM_DB = runtime_dir("quantum") / "ibm_quantum_runs.db"
# Prefer a private runtime copy; fall back to the immutable host backup so
# the no-argument build still works (it is read-only input, not /tmp scratch).
DEFAULT_IBM_DB = (
    _RUNTIME_IBM_DB if _RUNTIME_IBM_DB.exists()
    else Path("/content/ibm_quantum_runs.db")
)


def _qtask_probs() -> np.ndarray:
    """Extrai probs [00,01,10,11] de todos os resultados QTask reais."""
    probs = []
    sources = [CONTENT / "0FA566F6C1ADC855487220C5BBF60892.json",
               *sorted(CONTENT.glob("QTask_20260908*.zip"))]
    canonical = ["00", "01", "10", "11"]
    for src in sources:
        payloads = []
        if src.suffix == ".zip":
            with zipfile.ZipFile(src) as z:
                for name in z.namelist():
                    if name.endswith(".json"):
                        payloads.append(json.loads(z.read(name)))
        elif src.is_file():
            payloads.append(json.loads(src.read_text()))
        for p in payloads:
            for sub in p.get("subTaskList") or []:
                res = sub.get("result") or {}
                keys, vals = res.get("key") or [], res.get("value") or []
                if not keys or len(keys) > 4:
                    continue
                mp = dict(zip(keys, vals))
                if all(k in canonical for k in keys):
                    probs.append([float(mp.get(k, 0.0)) for k in canonical])
    return np.array(probs, dtype=np.float64)


def _wukong_topology(path: Path) -> dict[str, np.ndarray]:
    d = json.loads(path.read_text())
    sq = d.get("sq") or {}
    idx = sorted(int(q) for q in sq)
    out = {}
    for field in ("t1", "t2", "frequency", "single_fid", "readout_fid"):
        out[field] = np.array([sq[str(q)].get(field, np.nan) for q in idx],
                              dtype=np.float64)
    out["qubit_ids"] = np.array(idx, dtype=np.int64)
    return out


def _table_rows(db: str | Path, sql: str) -> list[tuple]:
    con = open_readonly_sqlite(db)
    try:
        return con.execute(sql).fetchall()
    finally:
        con.close()


def _job_zz(db: str) -> np.ndarray:
    """|ZZ| dos 2 primeiros qubits por job real DONE (counts dicts reais)."""
    rows = _table_rows(
        db, "SELECT result_payload_json FROM ibm_job_queue "
            "WHERE status='DONE' AND result_payload_json IS NOT NULL")
    zzs = []
    for (blob,) in rows:
        try:
            payload = json.loads(blob)
            entries = payload if isinstance(payload, list) else [payload]
            for ent in entries:
                for datum in ent.get("data") or []:
                    counts = (datum.get("c") or datum.get("counts") or {})
                    if not counts:
                        continue
                    tot = sum(counts.values())
                    if not tot:
                        continue
                    e = 0.0
                    for bs, c in counts.items():
                        s = str(bs).replace(" ", "")
                        if len(s) < 2:
                            continue
                        # z1 = ±1 por bit (dois primeiros qubits)
                        z1, z2 = (1.0 if s[-1] == "0" else -1.0,
                                  1.0 if s[-2] == "0" else -1.0)
                        e += z1 * z2 * (c / tot)
                    zzs.append(abs(e))
        except (json.JSONDecodeError, AttributeError, TypeError):
            continue
    return np.array(zzs, dtype=np.float64)


def main() -> int:
    ibm_db = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_IBM_DB
    try:
        ibm_db = confine_path(ibm_db, default=DEFAULT_IBM_DB)
    except ValueError as exc:
        print(f"Erro: {exc}", file=sys.stderr)
        return 2
    pack: dict[str, np.ndarray] = {}

    # --- QTask 2-qubit (Wukong real) ---
    qp = _qtask_probs()
    pack["qtask_probs"] = qp
    pack["qtask_zz"] = np.abs(qp[:, 0] + qp[:, 3] - qp[:, 1] - qp[:, 2])

    # --- Wukong topologia real ---
    for name, f in (("wk_c180", "wukong_topology_wk_c180.json"),
                    ("wk_c180_2", "wukong_topology_wk_c180_2.json")):
        topo = _wukong_topology(CONTENT / f)
        for k, v in topo.items():
            pack[f"{name}_{k}"] = v

    # --- IBM real hardware ---
    chsh = _table_rows(ibm_db,
        "SELECT theta_A_deg, theta_B_deg, CHSH, E_AB, E_ABp, E_ApB, E_ApBp "
        "FROM chsh_multi_basis_experiments WHERE mode='ibm_real'")
    pack["ibm_chsh"] = np.array(chsh, dtype=np.float64)

    ghz = _table_rows(ibm_db,
        "SELECT n_qubits, ghz_coherence, parity_fidelity, dominant_prob "
        "FROM ghz_ladder_experiments WHERE mode='ibm_real'")
    pack["ibm_ghz"] = np.array(ghz, dtype=np.float64)

    borro = _table_rows(ibm_db,
        "SELECT parity_R, parity_S, parity_I, tripartite_coherence_C3, "
        "dominant_prob FROM borromean_knot_experiments WHERE mode='ibm_real'")
    pack["ibm_borromean_rsi"] = np.array(borro, dtype=np.float64)

    enc = _table_rows(ibm_db,
        "SELECT t1_mean_us, t2_mean_us, readout_error_mean, x_error_mean, "
        "n_qubits_total FROM hardware_encounters "
        "GROUP BY backend_name, calibration_timestamp")
    pack["ibm_hardware_encounters"] = np.array(enc, dtype=np.float64)

    pack["ibm_job_zz"] = _job_zz(ibm_db)

    # --- Tribunal v4 (CHSH/Bell reais) ---
    trib = _table_rows("/content/tribunal_v4.db",
        "SELECT step, chsh_S, bell_parity, phi_quantum, entanglement, "
        "coherence, integration, bell_violated FROM tribunal_v4_quantum "
        "ORDER BY id")
    clean = [[float(v) if v is not None else np.nan for v in r] for r in trib]
    pack["tribunal_quantum"] = np.array(clean, dtype=np.float64)

    meta = {
        "provenance": "ibm_quantum_runs.db + tribunal_v4.db + QTask zips + "
                      "wukong topology JSONs — experimentos i5 reais "
                      "(ibm_kingston/fez/marrakesh, WK_C180/_2)",
        "built_by": "scripts/build_quantum_real_pack.py",
        "columns": {
            "ibm_chsh": ["theta_A_deg", "theta_B_deg", "CHSH",
                         "E_AB", "E_ABp", "E_ApB", "E_ApBp"],
            "ibm_ghz": ["n_qubits", "ghz_coherence", "parity_fidelity",
                        "dominant_prob"],
            "ibm_borromean_rsi": ["parity_R", "parity_S", "parity_I",
                                  "C3", "dominant_prob"],
            "ibm_hardware_encounters": ["t1_mean_us", "t2_mean_us",
                                        "readout_error_mean",
                                        "x_error_mean", "n_qubits_total"],
            "tribunal_quantum": ["step", "chsh_S", "bell_parity",
                                 "phi_quantum", "entanglement", "coherence",
                                 "integration", "bell_violated"],
            "qtask_probs": ["P00", "P01", "P10", "P11"],
        },
        "counts": {k: int(v.shape[0]) for k, v in pack.items()},
    }
    pack["meta_json"] = np.array(json.dumps(meta))

    OUT.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(OUT, **pack)
    size_kb = OUT.stat().st_size / 1024
    print(f"{OUT} — {size_kb:.1f} KB")
    for k, v in pack.items():
        if k != "meta_json":
            print(f"  {k}: {v.shape}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
