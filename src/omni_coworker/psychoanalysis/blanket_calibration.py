"""blanket_calibration.py — Calibração empírica do Markov blanket clínico.

English: closes the audit gap (SIMULAÇÃO → [DADO]) by estimating the
worker's REAL Z/M/R/T transition dynamics from `kernel.phi_iit` events in
`shared_workspace.sqlite`, then scoring each candidate clinical `alpha`
by total-variation distance between the simulated TPM (`build_tpm`) and
the empirical TPM. Also computes IIT-3.0 Φ over the EMPIRICAL worker TPM
(`tpm_source="empirical_worker_iit"`) with mandatory `phi_null` control —
the worker-side counterpart of the human-data blanket.

English: the published `state` bit order is the scheduler's coercion
(Z=producing, M=psi>=thr, R=desire>=thr, T=phi_meta>0) — known degenerate
(M bit stuck at 1 in ~100% of events because psi>=0.45 never fails).
This module measures that degeneracy quantitatively (per-node flip and
marginal rates) instead of hiding it.

pt-BR: estima a dinâmica REAL de transição Z/M/R/T do worker a partir
dos eventos `kernel.phi_iit`, compara com a TPM clínica simulada por
variação total, e computa Φ empírico com controle nulo — medida de
integração do worker ancorada em telemetria real, não em constantes de
simulação. Todo output é `[EXP]`/`empirical_worker_iit` — nunca medida
de consciência.

Labels (OW-MATH-001): transition counts are [DADO]; fitted alpha and Φ
are [DERIVADO]/[EXP] over a 4-node coarse-graining.
"""

from __future__ import annotations

import itertools
import json
import logging
import sqlite3
from pathlib import Path
from typing import Any

import numpy as np

from .markov_blanket import NODES, build_tpm, connectivity_matrix
from .worker_blanket_empirical import (
    compute_phi_empirical,
    estimate_joint_tpm,
    state_by_node,
)

logger = logging.getLogger(__name__)

NODE_ORDER: list[str] = list(NODES)  # ["Z", "M", "R", "T"] — published bit order
DEFAULT_DB = "data/shared_workspace.sqlite"
DEFAULT_TOPIC = "kernel.phi_iit"


def load_iit_events(db_path: str | Path, topic: str = DEFAULT_TOPIC) -> list[dict[str, Any]]:
    """Read `kernel.phi_iit` events ordered by ts → [{ts, state, alpha, phi}]."""
    db = sqlite3.connect(str(db_path))
    try:
        rows = db.execute(
            "SELECT ts, payload_json FROM events WHERE topic=? ORDER BY ts",
            (topic,),
        ).fetchall()
    finally:
        db.close()
    events: list[dict[str, Any]] = []
    for ts, payload in rows:
        try:
            d = json.loads(payload)
        except (json.JSONDecodeError, TypeError):
            logger.debug("skipping unparseable %s payload", topic)
            continue
        state = d.get("state")
        if not (isinstance(state, list) and len(state) == len(NODE_ORDER)):
            continue
        if any(b not in (0, 1) for b in state):
            continue
        events.append(
            {
                "ts": float(ts),
                "state": [int(b) for b in state],
                "alpha": float(d.get("alpha", 0.5)),
                "phi_clinical": d.get("big_phi_iit3"),
            }
        )
    return events


def split_segments(
    events: list[dict[str, Any]], max_gap_s: float = 180.0
) -> list[list[dict[str, Any]]]:
    """Split the event stream on time gaps — cross-restart 'transitions'
    are not dynamics. Gap threshold = max(max_gap_s, 5×median dt)."""
    if not events:
        return []
    dts = [b["ts"] - a["ts"] for a, b in itertools.pairwise(events) if b["ts"] > a["ts"]]
    med = float(np.median(dts)) if dts else max_gap_s
    thresh = max(max_gap_s, 5.0 * med)
    segments: list[list[dict[str, Any]]] = [[events[0]]]
    for prev, cur in itertools.pairwise(events):
        if cur["ts"] - prev["ts"] > thresh:
            segments.append([])
        segments[-1].append(cur)
    return segments


def events_to_bitseqs(segments: list[list[dict[str, Any]]]) -> list[np.ndarray]:
    """Each segment → (T, 4) int array of Z/M/R/T bits."""
    return [
        np.asarray([e["state"] for e in seg], dtype=np.int64)
        for seg in segments
        if len(seg) >= 2
    ]


def _bitreverse_perm(n: int) -> np.ndarray:
    """Permutation mapping big-endian (clinical) state index → little-endian
    (PyPhi/empirical) index: index = sum(bit_i << i) with node i at bit i."""
    perm = np.empty(1 << n, dtype=np.int64)
    for idx in range(1 << n):
        bits = [(idx >> (n - 1 - i)) & 1 for i in range(n)]  # BE: node0=MSB
        perm[idx] = sum(b << i for i, b in enumerate(bits))  # LE: node i at bit i
    return perm


def reindex_tpm_le(joint_be: np.ndarray, n: int) -> np.ndarray:
    """Convert a big-endian joint TPM (clinical `build_tpm` convention)
    to little-endian (PyPhi convention). Involution-safe."""
    perm = _bitreverse_perm(n)
    return np.asarray(joint_be, dtype=np.float64)[np.ix_(perm, perm)]


def total_variation(p: np.ndarray, q: np.ndarray) -> float:
    """TV distance between two flattened distributions: 0.5·Σ|p−q|."""
    return float(0.5 * np.abs(np.asarray(p) - np.asarray(q)).sum())


def stationary_distribution(joint: np.ndarray, iters: int = 200) -> np.ndarray:
    """Stationary distribution via power iteration on the row-stochastic TPM."""
    pi = np.full(joint.shape[0], 1.0 / joint.shape[0])
    for _ in range(iters):
        pi = pi @ joint
    return pi / pi.sum()


def node_diagnostics(joint: np.ndarray, n: int = 4) -> dict[str, Any]:
    """Per-node flip rate and marginal ON rate — exposes bit degeneracy."""
    pi = stationary_distribution(joint)
    sbn = state_by_node(joint)
    out: dict[str, Any] = {"stationary": {}, "nodes": {}}
    states = np.arange(1 << n)
    for j, name in enumerate(NODE_ORDER[:n]):
        on_states = states[(states >> j) & 1 == 1]
        out["stationary"][name] = round(float(pi[on_states].sum()), 4)
        # flip rate = P(bit j changes) under the stationary joint
        flip = 0.0
        for s in range(1 << n):
            sj = int((s >> j) & 1)
            for ns in range(1 << n):
                nj = int((ns >> j) & 1)
                if sj != nj:
                    flip += pi[s] * joint[s, ns]
        out["nodes"][name] = {
            "flip_rate": round(float(flip), 4),
            "mean_p_on": round(float(sbn[:, j].mean()), 4),
        }
    return out


def calibrate_alpha(
    empirical_joint: np.ndarray,
    alpha_grid: list[float] | None = None,
    k: int = 200,
    seed: int = 42,
) -> list[dict[str, Any]]:
    """Score each clinical alpha against the empirical TPM.

    `tv_distance` = stationary-mass-weighted mean per-row TV — bounded
    [0,1], weights each state's row-TV by how often the worker actually
    visits it (unvisited states contribute ~nothing). `tv_stationary` is
    the plain TV between stationary distributions.
    """
    pi_emp = stationary_distribution(empirical_joint)
    grid = alpha_grid if alpha_grid is not None else [round(0.30 + 0.05 * i, 2) for i in range(12)]
    results = []
    for alpha in grid:
        joint_be, _sbn, diag = build_tpm(alpha=alpha, k=k, seed=seed, nodes6=False)
        joint_le = reindex_tpm_le(joint_be, len(NODE_ORDER))
        row_tv = 0.5 * np.abs(joint_le - empirical_joint).sum(axis=1)
        tv_weighted = float(pi_emp @ row_tv)
        pi_clin = stationary_distribution(joint_le)
        results.append(
            {
                "alpha": float(alpha),
                "tv_distance": round(tv_weighted, 4),
                "tv_stationary": round(total_variation(pi_emp, pi_clin), 4),
                "unreachable_states": len(diag.get("unreachable", [])),
            }
        )
        logger.debug("alpha=%.2f tv=%.4f", alpha, tv_weighted)
    results.sort(key=lambda r: r["tv_distance"])
    return results


def calibrate(
    db_path: str | Path = DEFAULT_DB,
    use_pyphi: bool = True,
    alpha_grid: list[float] | None = None,
    k: int = 200,
) -> dict[str, Any]:
    """Full calibration report: empirical worker TPM + alpha fit + Φ empírico."""
    events = load_iit_events(db_path)
    segments = split_segments(events)
    bitseqs = events_to_bitseqs(segments)
    if not bitseqs:
        return {"label": "[EXP]", "error": "no usable kernel.phi_iit transitions", "n_events": len(events)}

    joint, meta = estimate_joint_tpm(bitseqs, NODE_ORDER, dirichlet_eps=0.5)
    n_trans = meta["n_transitions"]

    alpha_results = (
        calibrate_alpha(joint, alpha_grid=alpha_grid, k=k)
        if n_trans >= 32
        else []
    )
    best = alpha_results[0] if alpha_results else None

    sbn = state_by_node(joint)
    cm = connectivity_matrix(nodes6=False)
    last_state = [int(b) for b in bitseqs[-1][-1]]
    phi_emp = compute_phi_empirical(
        joint,
        sbn,
        cm,
        last_state,
        NODE_ORDER,
        use_pyphi=use_pyphi,
        tpm_source="empirical_worker_iit",
    )

    observed_alphas = sorted({round(e["alpha"], 2) for e in events})
    clinical_phis = [e["phi_clinical"] for e in events if e.get("phi_clinical") is not None]

    return {
        "label": "[EXP]",
        "tpm_source": "empirical_worker_iit",
        "db": str(db_path),
        "n_events": len(events),
        "n_segments": len(bitseqs),
        "n_transitions": n_trans,
        "tpm_meta": {k2: meta[k2] for k2 in ("coverage", "n_states", "dirichlet_eps")},
        "node_diagnostics": node_diagnostics(joint, len(NODE_ORDER)),
        "observed_alphas": observed_alphas,
        "clinical_phi_mean": round(float(np.mean(clinical_phis)), 6) if clinical_phis else None,
        "alpha_fit": alpha_results,
        "best_alpha": best["alpha"] if best else None,
        "best_tv": best["tv_distance"] if best else None,
        "phi_empirical_last_state": phi_emp,
    }
