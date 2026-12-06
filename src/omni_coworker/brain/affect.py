"""Affect derivation from tensors.

English: Derives phi, psi, sigma, epsilon from hidden states and attention.
pt-BR: Deriva phi, psi, sigma, epsilon a partir dos estados ocultos e atenção.
"""

from __future__ import annotations

from typing import Any


def _map_metrics(ent: float | None, norm: float | None) -> dict[str, float]:
    """Map entropy/norm to [0, 1] affect space (unsaturated — audit D1)."""
    phi = min(1.0, max(0.0, 1.0 - ent / 4.0)) if ent is not None else 0.0
    psi = min(1.0, max(0.0, ent / 4.0)) if ent is not None else 0.0
    sigma = min(1.0, max(0.0, norm / 300.0)) if norm is not None else 0.0
    epsilon = round(min(1.0, max(0.0, norm / 1000.0 + 0.05)), 4) if norm is not None else 0.0
    return {
        "phi": round(phi, 4),
        "psi": round(psi, 4),
        "sigma": round(sigma, 4),
        "epsilon": epsilon,
    }


def derive_affect(hidden_states: Any = None, attentions: Any = None) -> dict:
    """Derive affect metrics (no metaphor).

    English: Returns measurable affect metrics from hidden_states/attentions,
    or zeroed dict when both inputs are None.
    pt-BR: Retorna métricas afetivas mensuráveis a partir dos tensores,
    ou zeros quando ambos os argumentos são None.
    """
    if hidden_states is None and attentions is None:
        return {"phi": 0.0, "psi": 0.0, "sigma": 0.0, "epsilon": 0.0}

    import numpy as np

    norm: float | None = None
    if hidden_states is not None:
        arr = np.asarray(hidden_states, dtype=np.float64)
        if arr.size > 0:
            norm = float(np.linalg.norm(arr, axis=-1).mean()) if arr.ndim >= 2 else float(np.linalg.norm(arr))

    ent: float | None = None
    if attentions is not None:
        att = np.asarray(attentions, dtype=np.float64)
        if att.size > 0:
            p = np.clip(att, 1e-12, None)
            p = p / np.sum(p, axis=-1, keepdims=True)
            ent = float((-p * np.log(p)).sum(axis=-1).mean())

    return _map_metrics(ent, norm)


def derive_affect_from_brain() -> dict:
    """Derive affect from brain server state.
    
    English: Fetches from Erika /erika/affect and derives metrics.
    pt-BR: Busca do Erika /erika/affect e deriva métricas.
    """
    try:
        from .server import get_brain_client
        client = get_brain_client()
        if client is None:
            return derive_affect()
        resp = client.get("/erika/affect")
        if resp.status_code != 200:
            return derive_affect()
        data = resp.json()
        ent = data.get("attention_entropy_mean")
        norm = data.get("hidden_norm_mean")
        return _map_metrics(
            float(ent) if ent is not None else None,
            float(norm) if norm is not None else None,
        )
    except Exception:  # noqa: BLE001
        return derive_affect()
