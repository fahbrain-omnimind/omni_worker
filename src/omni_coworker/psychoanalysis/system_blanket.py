"""system_blanket.py — Markov blanket sobre a REDE CAUSAL REAL do worker.

English: unlike the clinical Z/M/R/T self-report bits, this module builds
the blanket from the substrate the worker actually perturbs and is
perturbed by: hardware pressure (CPU/RAM/disk/VRAM/thermal from
`kernel.soma`), system self-state (metastability coherence, pressure_load,
workspace synergy) sampled at each kernel cycle. Nodes are binarized by
rolling quantile thresholds — no simulation constants. Transitions are
the real per-cycle "passages" in shared_workspace.sqlite.

English: output feeds `worker_blanket_empirical.estimate_joint_tpm` +
`compute_phi_empirical` — IIT-3.0 Φ over empirical transitions of the
actual system, tagged [EXP]/empirical_system. Never a consciousness claim.

pt-BR: blanket sobre a rede real — hardware (soma), autoconsciência
operacional (metastability/workspace) — amostrado por ciclo, binarizado
por quantis rolantes, TPM empírica das passagens reais.
"""

from __future__ import annotations

import json
import logging
import sqlite3
from pathlib import Path
from typing import Any

import numpy as np

from .worker_blanket_empirical import (
    binarize,
    compute_phi_empirical,
    estimate_joint_tpm,
    quantile_thresholds,
    state_by_node,
)

logger = logging.getLogger(__name__)

# Node order — real causal components, all continuous scalars per cycle.
SYSTEM_NODES: list[str] = [
    "hw_cpu",        # soma.cpu_percent
    "hw_ram",        # soma.ram_percent
    "hw_disk",       # soma.disk_percent
    "hw_vram",       # soma.gpu_vram_used_gb / total_gb
    "hw_temp",       # soma.gpu_temp_c
    "sys_coherence", # metastability.coherence_now
    "sys_pressure",  # metastability.m_t.pressure_load
    "sys_synergy",   # workspace.synergy_proxy (fallback n_active_prefixes)
]

# PyPhi-feasible core (<=6 nodes): resources + system pressure drive the
# causal complex; hw_disk/sys_synergy stay in the 8-node diagnostic TPM.
SYSTEM_PHI_NODES: list[str] = [
    "hw_cpu", "hw_ram", "hw_vram", "hw_temp", "sys_coherence", "sys_pressure",
]

_TOPICS = {
    "soma": "kernel.soma",
    "meta": "kernel.metastability",
    "ws": "kernel.workspace",
}


def _latest_before(ts: float, series: list[tuple[float, dict]]) -> dict | None:
    """Latest payload with payload_ts <= ts (series sorted by ts)."""
    best = None
    # linear scan is fine at ~4k rows × 8 nodes; keep it simple
    for pts, payload in series:
        if pts <= ts:
            best = payload
        else:
            break
    return best


def _load_topic(db: sqlite3.Connection, topic: str) -> list[tuple[float, dict]]:
    rows = db.execute(
        "SELECT ts, payload_json FROM events WHERE topic=? ORDER BY ts", (topic,)
    ).fetchall()
    out = []
    for ts, payload in rows:
        try:
            out.append((float(ts), json.loads(payload)))
        except (json.JSONDecodeError, TypeError):
            continue
    return out


def extract_node_series(
    db_path: str | Path = "data/shared_workspace.sqlite",
) -> tuple[list[float], dict[str, list[float]], list[float]]:
    """Align node scalars on kernel.cycle timestamps.

    Returns (cycle_ts, {node: [scalar per cycle]}, valid_mask) where
    missing payloads yield NaN (masked out downstream).
    """
    db = sqlite3.connect(str(db_path))
    try:
        cycles = [
            float(r[0])
            for r in db.execute(
                "SELECT ts FROM events WHERE topic='kernel.cycle' ORDER BY ts"
            ).fetchall()
        ]
        soma = _load_topic(db, _TOPICS["soma"])
        meta = _load_topic(db, _TOPICS["meta"])
        ws = _load_topic(db, _TOPICS["ws"])
    finally:
        db.close()

    def pick(payload: dict | None, *path: str) -> float:
        if payload is None:
            return float("nan")
        cur: Any = payload
        for k in path:
            if not isinstance(cur, dict):
                return float("nan")
            cur = cur.get(k)
        try:
            return float(cur)
        except (TypeError, ValueError):
            return float("nan")

    series: dict[str, list[float]] = {n: [] for n in SYSTEM_NODES}
    valid: list[float] = []
    for ts in cycles:
        s = _latest_before(ts, soma) or {}
        m = _latest_before(ts, meta) or {}
        w = _latest_before(ts, ws) or {}
        vram_used = pick(s, "gpu_vram_used_gb")
        vram_tot = pick(s, "gpu_vram_total_gb")
        m_t = m.get("m_t") if isinstance(m.get("m_t"), dict) else {}
        syn = pick(w, "synergy_proxy")
        if not np.isfinite(syn):
            syn = pick(w, "n_active_prefixes")
        vals = {
            "hw_cpu": pick(s, "cpu_percent"),
            "hw_ram": pick(s, "ram_percent"),
            "hw_disk": pick(s, "disk_percent"),
            "hw_vram": (vram_used / vram_tot) if vram_tot > 0 else float("nan"),
            "hw_temp": pick(s, "gpu_temp_c"),
            "sys_coherence": pick(m, "coherence_now"),
            "sys_pressure": pick(m_t, "pressure_load"),
            "sys_synergy": syn,
        }
        ok = all(np.isfinite(v) for v in vals.values())
        valid.append(1.0 if ok else 0.0)
        for n in SYSTEM_NODES:
            series[n].append(vals[n])
    return cycles, series, valid


def build_system_bitseqs(
    db_path: str | Path = "data/shared_workspace.sqlite",
    q_lo: float = 0.35,
    q_hi: float = 0.65,
    nodes: list[str] | None = None,
) -> tuple[list[np.ndarray], dict, dict]:
    """Cycles → bit sequences via per-node global quantile thresholds.

    Returns (bitseqs, thresholds, meta). Cycles with any NaN node are
    dropped; remaining cycles form ONE contiguous segment.
    """
    node_list = nodes if nodes is not None else SYSTEM_NODES
    _cycles, series, valid = extract_node_series(db_path)
    keep = [i for i, v in enumerate(valid) if v > 0]
    if len(keep) < 16:
        return [], {}, {"error": f"only {len(keep)} valid cycles"}
    arr = {n: np.asarray([series[n][i] for i in keep], dtype=np.float64) for n in node_list}
    thresholds = {n: quantile_thresholds(arr[n], q_lo, q_hi) for n in node_list}
    bitcols = []
    for n in node_list:
        lo, hi = thresholds[n]
        bitcols.append(binarize(arr[n], lo, hi))
    bits = np.stack(bitcols, axis=1).astype(np.int64)
    return [bits], thresholds, {"n_cycles": len(keep), "dropped": len(valid) - len(keep), "nodes": node_list}


def compute_system_phi(
    db_path: str | Path = "data/shared_workspace.sqlite",
    use_pyphi: bool = True,
) -> dict[str, Any]:
    """Full pipeline on the PyPhi-feasible 6-node core.

    The 8-node diagnostic TPM is also computed (coverage/entropy stats)
    but Φ runs on SYSTEM_PHI_NODES — PyPhi major_complex is infeasible
    at 8 nodes.
    """
    bitseqs, thresholds, meta = build_system_bitseqs(
        db_path, nodes=SYSTEM_PHI_NODES
    )
    if not bitseqs:
        return {"label": "[EXP]", "tpm_source": "empirical_system", "error": meta}
    joint, tpm_meta = estimate_joint_tpm(bitseqs, SYSTEM_PHI_NODES, dirichlet_eps=0.5)
    last_state = [int(b) for b in bitseqs[0][-1]]
    return {
        "label": "[EXP]",
        "tpm_source": "empirical_system",
        "nodes": SYSTEM_PHI_NODES,
        "all_nodes_diagnostic": SYSTEM_NODES,
        "thresholds": {k: [round(v[0], 4), round(v[1], 4)] for k, v in thresholds.items()},
        "cycles_meta": meta,
        "tpm_meta": {k: tpm_meta[k] for k in ("coverage", "n_transitions", "n_states")},
        "phi": compute_phi_empirical(
            joint,
            state_by_node(joint),
            None,  # all-to-all cm fallback for non-RSN nodes
            last_state,
            SYSTEM_PHI_NODES,
            use_pyphi=use_pyphi,
            tpm_source="empirical_system",
        ),
    }
