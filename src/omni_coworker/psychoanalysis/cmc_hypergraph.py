"""cmc_hypergraph.py — Coherence Maintenance Cost (CMC), Damping Gamma & Neighborhood PRC.

Implements the joint research line co-created autonomously by Gemma-4-12B-it
and Gemma-4-E4B-it during the 2h session (`autostudy_20261127T231716Z`):
1. Local synchronization order parameter ||S|| from Kuramoto R_pair / R_triad.
2. Damped Coherence Maintenance Cost:
       CMC = (1 + P_E) / (||S|| + Gamma)
   where Gamma > 0 prevents singularity at ||S|| -> 0 (maximum entropy).
3. Neighborhood-coupled Per-Region Coherence (PRC_i) to prevent isolated
   low-synchrony bubbles:
       PRC_i = alpha_nbr * S_local + (1 - alpha_nbr) * S_global.
"""

from __future__ import annotations

import math
from typing import Any


def compute_cmc_metrics(
    r_pair: float,
    r_triad: float,
    structural_entropy: float,
    *,
    gamma: float = 0.15,
    alpha_nbr: float = 0.65,
    s_global: float | None = None,
) -> dict[str, Any]:
    """Compute damped Coherence Maintenance Cost (CMC) and neighborhood PRC."""
    rp = max(0.0, min(1.0, float(r_pair or 0.0)))
    rt = max(0.0, min(1.0, float(r_triad or 0.0)))
    s_local = math.sqrt(0.5 * (rp * rp + rt * rt))
    p_e = max(0.0, float(structural_entropy or 0.0))
    gam = max(1e-6, float(gamma))
    cmc = (1.0 + p_e) / (s_local + gam)
    sg = s_local if s_global is None else max(0.0, min(1.0, float(s_global)))
    a_n = max(0.0, min(1.0, float(alpha_nbr)))
    prc_i = a_n * s_local + (1.0 - a_n) * sg
    return {
        "s_local": round(s_local, 5),
        "p_entropy": round(p_e, 5),
        "gamma": gam,
        "cmc": round(cmc, 5),
        "prc_i": round(prc_i, 5),
    }
