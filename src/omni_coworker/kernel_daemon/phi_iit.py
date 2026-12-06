"""phi_iit.py — Strict IIT 3.0 (PyPhi 1.2.0) over the Poincaré Markov blanket TPM.

Implements E2 from OW-STU-022 / OW-STU-024: wires `pyphi.compute.major_complex`
onto `markov_blanket.build_tpm(..., nodes6=False)` and `connectivity_matrix()`.

Label (OW-MATH-001): `[EXP]` — exact IIT-3.0 computation over the 4-node
coarse-grained blanket abstraction, never a consciousness claim for the worker.
"""

from __future__ import annotations

import collections
import collections.abc
import os
from typing import Any

os.environ.setdefault("PYPHI_WELCOME_OFF", "yes")

# Python 3.10+ removed aliases from `collections` that PyPhi 1.2.0 expects.
for _attr in ("Iterable", "Mapping", "MutableMapping", "Sequence", "Set"):
    if not hasattr(collections, _attr):
        setattr(collections, _attr, getattr(collections.abc, _attr))

import pyphi

from ..psychoanalysis.markov_blanket import (
    NODES,
    build_tpm,
    connectivity_matrix,
)

# PyPhi 1.2.0 requires `convert_to_probs=True` or exact row-sums in sbn;
# `build_tpm` returns valid state-by-node marginals in [0, 1].
pyphi.config.VALIDATE_SUBSYSTEM_STATES = False
# Avoid os.fork() inside multi-threaded FastAPI worker_api (prevents deadlock).
pyphi.config.PARALLEL_CONCEPT_EVALUATION = False
pyphi.config.PARALLEL_CUT_EVALUATION = False
pyphi.config.PARALLEL_COMPLEX_EVALUATION = False


def compute_iit3_from_blanket(
    alpha: float = 0.5,
    state: tuple[int, ...] = (1, 1, 0, 1),
    k: int = 400,
    seed: int = 42,
) -> dict[str, Any]:
    """Compute IIT 3.0 `big_phi_iit3`, `major_complex`, and canonical `mip_cut`."""
    if len(state) != len(NODES) or any(b not in (0, 1) for b in state):
        raise ValueError(f"state must be a 4-bit binary tuple for {NODES}, got {state!r}")
    if not (0.0 < float(alpha) <= 1.0):
        raise ValueError(f"alpha must be in (0, 1], got {alpha!r}")
    _joint, sbn, diag = build_tpm(alpha=alpha, k=k, seed=seed, nodes6=False)
    cm = connectivity_matrix(nodes6=False)
    net = pyphi.Network(sbn, cm=cm, node_labels=list(NODES))
    sia = pyphi.compute.major_complex(net, state)
    nodes = [NODES[idx] for idx in sia.subsystem.node_indices]
    cut_str = str(sia.cut) if getattr(sia, "cut", None) is not None else None
    return {
        "label": "[EXP]",
        "alpha": float(alpha),
        "state": list(state),
        "big_phi_iit3": round(float(sia.phi), 6),
        "major_complex": nodes,
        "mip_cut": cut_str,
        "unreachable_states": len(diag.get("unreachable", [])),
    }


_IIT3_CACHE: dict[tuple[float, tuple[int, ...], int, int], dict[str, Any]] = {}


def compute_iit3_cached(
    alpha: float = 0.5,
    state: tuple[int, ...] = (1, 1, 0, 1),
    k: int = 200,
    seed: int = 42,
) -> dict[str, Any]:
    """Cached wrapper around `compute_iit3_from_blanket` for daemon cycle budgets."""
    key = (round(float(alpha), 3), tuple(int(b) for b in state), int(k), int(seed))
    hit = _IIT3_CACHE.get(key)
    if hit is not None:
        return dict(hit)
    res = compute_iit3_from_blanket(alpha=key[0], state=key[1], k=key[2], seed=key[3])
    if len(_IIT3_CACHE) >= 32:
        _IIT3_CACHE.clear()
    _IIT3_CACHE[key] = res
    return dict(res)
