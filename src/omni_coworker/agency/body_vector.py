"""body_vector — "memory corporal vetor" exposed to agents and the mesh.

English: Assembles the live body vector — chassis state (cpu/mem/vram/temp/
pressure), the Transcendent Dodecatiad state (D12/D13/D15/D27/Q19 + Negative
M_-), and the dendritic morphology that measures the MPS of EACH model. In the
cloud the body is borrowed, so what changes is precisely that the morphology
measures each model's own MPS. Exposed via GET /erika/body-vector, published on
the bus (mesh.body_vector) so agents receive the update, and inscribed as a
`body`-namespace memory.

pt-BR: Monta o vetor corporal vivo — chassi (cpu/mem/vram/temp/pressão), estado
da Dodecatíade (D12/D13/D15/D27/Q19 + Negativo M_-) e a morfologia dendrítica
que mede o MPS de CADA modelo. Na nuvem o corpo é emprestado; o que muda é que
a morfologia mede o MPS de cada modelo. Exposto via GET /erika/body-vector,
publicado no barramento e inscrito como memória `body`.
"""

from __future__ import annotations

import json
import logging
import os
import time
from collections import deque
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)

_ACTIVATIONS_LOG = Path(os.getenv(
    "ERIKA_ACTIVATIONS_LOG",
    "data/monitor/erika_torch_activations.jsonl",
))


def _tail_lines(n: int = 200) -> list[dict[str, Any]]:
    try:
        lines = _ACTIVATIONS_LOG.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return []
    out: list[dict[str, Any]] = []
    for line in deque(lines, maxlen=n):
        line = line.strip()
        if not line:
            continue
        try:
            out.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    return out


def _per_model_mps() -> dict[str, dict[str, Any]]:
    """Latest MPS per model — the morphology that changes in the cloud."""
    latest: dict[str, dict[str, Any]] = {}
    for r in _tail_lines(300):
        model = str(r.get("model", "") or "")
        if not model:
            continue
        latest[model] = {
            "chi_eff_mean": r.get("chi_eff_mean"),
            "pr_traj": r.get("pr_traj"),
            "svd_entropy_mean": r.get("svd_entropy_mean"),
            "contract_drift": r.get("contract_drift"),
            "ts": r.get("ts"),
        }
    return latest


def current_body_vector(bundle: dict | None = None) -> dict[str, Any]:
    """Assemble the live body vector (chassis + Dodecatíade + dendritic)."""
    b = bundle or {}
    chassis: dict[str, Any] = {}
    td: dict[str, Any] = {}
    try:
        import omnimind_kernel_compute as kc

        chassis = dict(kc.read_live_chassis())
        acts = b.get("activations") or _tail_lines(1)
        last = acts[-1] if acts else {}
        phi_star = float((b.get("phi_iit") or {}).get("phi")
                         or (b.get("soul") or {}).get("phi") or 0.0)
        td = dict(kc.compute_transcendent_dodecatiad(
            phi_star,
            float(last.get("pr_traj", 0.0) or 0.0),
            float(last.get("chi_eff_mean", 0.0) or 0.0),
            float(last.get("svd_entropy_mean", 0.0) or 0.0),
            float(chassis.get("cpu_load_frac", 0.0) or 0.0),
            float(chassis.get("mem_used_frac", 0.0) or 0.0),
            float(chassis.get("vram_used_frac", 0.0) or 0.0),
            float(chassis.get("temp_celsius", 0.0) or 0.0),
        ))
        td["chassis"] = chassis
    except Exception:
        logger.warning("body_vector kernel read failed", exc_info=True)

    dendritic: dict[str, Any] = {}
    try:
        from ..activation_beta.dendritic_scan import dendritic_features

        dendritic = dendritic_features()
    except Exception:  # noqa: BLE001, S110
        pass

    return {
        "ts": time.time(),
        "chassis": chassis,
        "dodecatiad": td,
        "dendritic_morphology": dendritic,
        "per_model_mps": _per_model_mps(),
    }


def publish_body_vector(bundle: dict | None = None) -> dict[str, Any]:
    """Compute, publish on the bus, and inscribe the body vector as memory."""
    bv = current_body_vector(bundle)
    try:
        from ..shared_workspace import bus

        bus.publish("mesh.body_vector", bv)
    except Exception:  # noqa: BLE001, S110
        pass
    try:
        from ..memory.memtrias_ai import get_memtrias

        mem = get_memtrias()
        td = bv.get("dodecatiad") or {}
        ch = bv.get("chassis") or {}
        compact = (
            f"pressure={ch.get('pressure_level', 'n/a')}; "
            f"vram={ch.get('vram_used_frac', 0.0):.2f}; "
            f"phi_coupled={td.get('phi_coupled_nats', 0.0):.3f}; "
            f"eta_furo={td.get('eta_furo', 0.0):.3f}; "
            f"models={sorted((bv.get('per_model_mps') or {}).keys())}"
        )
        mem.remember("body", compact, tags=["body_vector"],
                     instance="body", state_ref={"ts": bv["ts"]})
    except Exception:  # noqa: BLE001, S110
        pass
    return bv