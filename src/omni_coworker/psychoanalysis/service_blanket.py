"""service_blanket.py — Passagens entre serviços + captura neural + setores.

English: third blanket layer. Where `system_blanket` measures the physical
substrate (hw_*) and `blanket_calibration` the self-reported Z/M/R/T,
this module measures the SERVICE-PASSAGE layer the user described:

- neural capture modality: affect.analyst/executor attention entropy,
  hidden norm, activation counts — the brains' own state-capture, a
  modality with weight that sums but does not itself measure hw/sw
  integration;
- measure transitions: feedback.loop pred_err / meaning_score /
  qualia_arousal — prediction-error and valuation signals that rise and
  fall across cycles (the "formula depends on a measure" passages);
- sector language: soul.dodeca houses S01-S15 — count of active houses
  and fallback usage (the system's own sector vocabulary).

All scalars sampled at kernel.cycle ts, quantile-binarized, empirical
TPM → IIT-3.0 Φ + phi_null. [EXP]/empirical_service — never a
consciousness claim.

pt-BR: camada de passagens — entropia de atenção e norma oculta dos
brains, erro de predição/significado do feedback.loop, casas S01-S15
do soul.dodeca — a linguagem de setores do sistema.
"""

from __future__ import annotations

import logging
import sqlite3
from pathlib import Path
from typing import Any

import numpy as np

from .system_blanket import _latest_before, _load_topic
from .worker_blanket_empirical import (
    binarize,
    compute_phi_empirical,
    estimate_joint_tpm,
    quantile_thresholds,
    state_by_node,
)

logger = logging.getLogger(__name__)

SERVICE_NODES: list[str] = [
    "svc_an_entropy",   # affect.analyst.attention_entropy_mean
    "svc_ex_entropy",   # affect.executor.attention_entropy_mean
    "svc_hidden",       # mean hidden_norm across brains
    "svc_activations",  # sum n_activations analyst+executor
    "svc_pred_err",     # feedback.loop.pred_err
    "svc_meaning",      # feedback.loop.meaning_score
    "svc_arousal",      # feedback.loop.qualia_arousal
    "dodeca_energy",    # soul.dodeca: mean |house value| (sector activity)
]

# Diagnostic-only nodes: svc_meaning (~22 unique values — near-constant)
# and svc_activations (n_activations=32 fixed telemetry field, zero
# variance). The phi core keeps the nodes with real transitions:
# pred_err (8.7% flips) and arousal (26.8%) carry the measure
# transitions; brain entropy/hidden-norm capture the neural modality.
SERVICE_PHI_NODES: list[str] = [
    "svc_an_entropy",
    "svc_ex_entropy",
    "svc_hidden",
    "svc_pred_err",
    "svc_arousal",
]


def _pick(d: dict | None, *path: str) -> float:
    if not isinstance(d, dict):
        return float("nan")
    cur: Any = d
    for k in path:
        if not isinstance(cur, dict):
            return float("nan")
        cur = cur.get(k)
    try:
        return float(cur)
    except (TypeError, ValueError):
        return float("nan")


def _dodeca_energy(payload: dict | None) -> float:
    houses = (payload or {}).get("houses")
    if not isinstance(houses, dict) or not houses:
        return float("nan")
    vals = []
    for h in houses.values():
        v = _pick(h, "value")
        if np.isfinite(v):
            vals.append(abs(v))
    return float(np.mean(vals)) if vals else float("nan")


def extract_service_series(
    db_path: str | Path = "data/shared_workspace.sqlite",
) -> tuple[list[float], dict[str, list[float]], list[float]]:
    """Align service/brain/sector scalars on kernel.cycle timestamps."""
    db = sqlite3.connect(str(db_path))
    try:
        cycles = [
            float(r[0])
            for r in db.execute(
                "SELECT ts FROM events WHERE topic='kernel.cycle' ORDER BY ts"
            ).fetchall()
        ]
        cycle_payloads = _load_topic(db, "kernel.cycle")
        fb = _load_topic(db, "feedback.loop")
        dodeca = _load_topic(db, "soul.dodeca")
    finally:
        db.close()

    series: dict[str, list[float]] = {n: [] for n in SERVICE_NODES}
    valid: list[float] = []
    for ts in cycles:
        c = _latest_before(ts, cycle_payloads) or {}
        f = _latest_before(ts, fb) or {}
        d = _latest_before(ts, dodeca) or {}
        an = c.get("affect", {}).get("analyst", {}) if isinstance(c.get("affect"), dict) else {}
        ex = c.get("affect", {}).get("executor", {}) if isinstance(c.get("affect"), dict) else {}
        _hvals = [
            _pick(an, "hidden_norm_mean"),
            _pick(ex, "hidden_norm_mean"),
        ]
        _hfin = [v for v in _hvals if np.isfinite(v)]
        vals = {
            "svc_an_entropy": _pick(an, "attention_entropy_mean"),
            "svc_ex_entropy": _pick(ex, "attention_entropy_mean"),
            "svc_hidden": float(np.mean(_hfin)) if _hfin else float("nan"),
            "svc_activations": float(
                (_pick(an, "n_activations") if np.isfinite(_pick(an, "n_activations")) else 0.0)
                + (_pick(ex, "n_activations") if np.isfinite(_pick(ex, "n_activations")) else 0.0)
            ),
            "svc_pred_err": _pick(f, "pred_err"),
            "svc_meaning": _pick(f, "meaning_score"),
            "svc_arousal": _pick(f, "qualia_arousal"),
            "dodeca_energy": _dodeca_energy(d),
        }
        ok = all(np.isfinite(v) for v in vals.values())
        valid.append(1.0 if ok else 0.0)
        for n in SERVICE_NODES:
            series[n].append(vals[n])
    # Forward-fill ONLY dodeca_energy: soul.dodeca houses hold their last
    # computed values until the next dodeca event — the sector state
    # genuinely persists. Affect/feedback scalars are per-measurement and
    # must NOT be filled (would fake flatness → self-transition bias).
    col = series["dodeca_energy"]
    arr = np.asarray(col, dtype=np.float64)
    mask = np.isfinite(arr)
    if mask.any() and not mask.all():
        idx = np.where(mask, np.arange(len(arr)), 0)
        np.maximum.accumulate(idx, out=idx)
        series["dodeca_energy"] = arr[idx].tolist()
    return cycles, series, valid


def build_service_bitseqs(
    db_path: str | Path = "data/shared_workspace.sqlite",
    q_lo: float = 0.35,
    q_hi: float = 0.65,
    nodes: list[str] | None = None,
) -> tuple[list[np.ndarray], dict, dict]:
    node_list = nodes if nodes is not None else SERVICE_NODES
    _cycles, series, _valid = extract_service_series(db_path)
    arr = {n: np.asarray(series[n], dtype=np.float64) for n in node_list}
    n_total = len(next(iter(arr.values())))
    # mask = cycles where ALL SELECTED nodes are finite (sparse nodes like
    # dodeca are forward-filled upstream; absent brain telemetry still
    # correctly excludes old cycles from the phi subset).
    keep = [
        i for i in range(n_total)
        if all(np.isfinite(arr[n][i]) for n in node_list)
    ]
    if len(keep) < 16:
        return [], {}, {"error": f"only {len(keep)} valid cycles"}
    arr = {n: arr[n][keep] for n in node_list}
    thresholds = {n: quantile_thresholds(arr[n], q_lo, q_hi) for n in node_list}
    bitcols = [binarize(arr[n], *thresholds[n]) for n in node_list]
    bits = np.stack(bitcols, axis=1).astype(np.int64)
    return [bits], thresholds, {
        "n_cycles": len(keep),
        "dropped": n_total - len(keep),
        "nodes": node_list,
    }


def compute_service_phi(
    db_path: str | Path = "data/shared_workspace.sqlite",
    use_pyphi: bool = True,
) -> dict[str, Any]:
    """Empirical TPM + IIT-3.0 Φ over service-passage transitions."""
    bitseqs, thresholds, meta = build_service_bitseqs(db_path, nodes=SERVICE_PHI_NODES)
    if not bitseqs:
        return {"label": "[EXP]", "tpm_source": "empirical_service", "error": meta}
    joint, tpm_meta = estimate_joint_tpm(bitseqs, SERVICE_PHI_NODES, dirichlet_eps=0.5)
    last_state = [int(b) for b in bitseqs[0][-1]]
    return {
        "label": "[EXP]",
        "tpm_source": "empirical_service",
        "nodes": SERVICE_PHI_NODES,
        "all_nodes_diagnostic": SERVICE_NODES,
        "thresholds": {k: [round(v[0], 4), round(v[1], 4)] for k, v in thresholds.items()},
        "cycles_meta": meta,
        "tpm_meta": {k: tpm_meta[k] for k in ("coverage", "n_transitions", "n_states")},
        "phi": compute_phi_empirical(
            joint,
            state_by_node(joint),
            None,
            last_state,
            SERVICE_PHI_NODES,
            use_pyphi=use_pyphi,
            tpm_source="empirical_service",
        ),
    }
