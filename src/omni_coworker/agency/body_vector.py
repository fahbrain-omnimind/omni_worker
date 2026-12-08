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

import logging
import os
import time
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)

BODY_VECTOR_CONTRACT_VERSION = "body_vector.v1"
DODECATIAD_AXIS_FAMILY = "transcendent_dodecatiad/D12+D13+D15+D27+Q19"
TRANSCENDENT_SECTOR_MAP_VERSION = "transcendent_houses_v1"
TRANSCENDENT_SECTOR_MAP_V1 = (
    "phi", "psi", "sigma", "epsilon", "lambda", "ax", "c_plit", "aleph",
    "maat", "omega", "gamma", "zeta", "sinthome", "isfet", "rekh", "seshet",
)
BODY_VECTOR_PRODUCER = "omni_worker.agency.body_vector"
RUST_DODECATIAD_PRODUCER = "omnimind_kernel_compute.compute_transcendent_dodecatiad"
UNAVAILABLE_DODECATIAD_PRODUCER = "omni_worker.agency.body_vector:unavailable_dodecatiad"
DIMENSIONLESS_SCALE = "dimensionless normalized scores unless units override"

BODY_VECTOR_UNITS = {
    "chassis.cpu_load_frac": "load fraction (may exceed 1)",
    "chassis.gpu_util": "fraction[0,1]",
    "chassis.mem_used_frac": "fraction[0,1]",
    "chassis.vram_used_frac": "fraction[0,1]",
    "chassis.temp_celsius": "degC",
    "chassis.psi_cpu": "percent",
    "chassis.psi_io": "percent",
    "chassis.psi_mem": "percent",
    "chassis.swap_total_gb": "GiB",
    "dodecatiad.phi_coupled_nats": "nats",
    "dodecatiad.vectors": "dimensionless",
    "dodecatiad.houses": "dimensionless",
    "per_model_mps.chi_eff_mean": "effective bond dimension (dimensionless)",
    "per_model_mps.pr_traj": "participation ratio (dimensionless)",
    "per_model_mps.svd_entropy_mean": "nats",
    "per_model_mps.contract_drift": "dimensionless",
}
DODECATIAD_UNITS = {
    "phi_coupled_nats": "nats",
    "phi_norm": "dimensionless",
    "d12_vec": "dimensionless",
    "d13_vec": "dimensionless",
    "d15_vec": "dimensionless",
    "d27_vec": "dimensionless",
    "q19_vec": "dimensionless",
    "svns_T": "dimensionless",
    "svns_I": "dimensionless",
    "svns_F": "dimensionless",
    "eta_furo": "dimensionless",
    "cross_version_discordance": "dimensionless",
    "negative_structuredness": "dimensionless",
    "houses": "dimensionless",
}


def _body_vector_contract() -> dict[str, Any]:
    return {
        "contract_version": BODY_VECTOR_CONTRACT_VERSION,
        "axis_family": DODECATIAD_AXIS_FAMILY,
        "sector_map_version": TRANSCENDENT_SECTOR_MAP_VERSION,
        "sector_map": list(TRANSCENDENT_SECTOR_MAP_V1),
        "units": dict(BODY_VECTOR_UNITS),
        "scale": DIMENSIONLESS_SCALE,
        "producer": BODY_VECTOR_PRODUCER,
    }


def _dodecatiad_contract(producer: str) -> dict[str, Any]:
    return {
        "axis_family": DODECATIAD_AXIS_FAMILY,
        "sector_map_version": TRANSCENDENT_SECTOR_MAP_VERSION,
        "sector_map": list(TRANSCENDENT_SECTOR_MAP_V1),
        "units": dict(DODECATIAD_UNITS),
        "scale": DIMENSIONLESS_SCALE,
        "producer": producer,
    }


def _validate_sector_map(td: dict[str, Any]) -> None:
    houses = td.get("houses")
    if isinstance(houses, dict) and tuple(houses.keys()) != TRANSCENDENT_SECTOR_MAP_V1:
        logger.warning(
            "transcendent dodecatiad sector map mismatch: expected=%s actual=%s",
            TRANSCENDENT_SECTOR_MAP_V1, tuple(houses.keys()),
        )


_ACTIVATIONS_LOG = Path(os.getenv(
    "ERIKA_ACTIVATIONS_LOG",
    "data/monitor/erika_torch_activations.jsonl",
))


def _tail_lines(n: int = 200) -> list[dict[str, Any]]:
    try:
        from ..kernel_daemon.collector import tail_jsonl

        return tail_jsonl(_ACTIVATIONS_LOG, n)
    except Exception:  # noqa: BLE001
        return []


def _mps_fields(rec: dict[str, Any]) -> dict[str, Any]:
    """MPS metrics live under `mps_layer` in production records."""
    m = rec.get("mps_layer") or rec
    return {
        "chi_eff_mean": m.get("chi_eff_mean"),
        "pr_traj": m.get("pr_traj"),
        "svd_entropy_mean": m.get("svd_entropy_mean"),
        "contract_drift": m.get("contract_drift"),
        "ts": rec.get("ts"),
    }


def _live_brain_activations() -> list[dict[str, Any]]:
    """Fetch recent activations from live brain servers (skipped under pytest)."""
    if os.getenv("PYTEST_CURRENT_TEST"):
        return []
    out: list[dict[str, Any]] = []
    try:
        from ..brain.server import get_brain_client
    except Exception:  # noqa: BLE001
        return out
    for role in ("analyst", "executor"):
        try:
            client = get_brain_client(role)
            if client is None:
                continue
            r = client.get("/erika/activations", params={"limit": 4}, timeout=1.5)
            if r.status_code == 200:
                rows = r.json()
                if isinstance(rows, list):
                    out.extend(x for x in rows if isinstance(x, dict))
        except Exception:
            logger.debug("live brain activations read failed", exc_info=True)
            continue
    return out


def _borromean_ref() -> dict[str, float] | None:
    """Referência real do nó borromeano (QPU IBM, i5) — âncora de leitura."""
    from pathlib import Path
    path = Path(os.getenv("OMNI_QUANTUM_PACK", "reference/quantum_real_pack.npz"))
    if not path.is_file():
        return None
    try:
        import numpy as np

        z = np.load(path, allow_pickle=False)
        b = z.get("ibm_borromean_rsi")
        if b is None or not len(b):
            return None
        return {
            "parity_R_mean": round(float(b[:, 0].mean()), 4),
            "parity_S_mean": round(float(b[:, 1].mean()), 4),
            "parity_I_mean": round(float(b[:, 2].mean()), 4),
            "c3_mean": round(float(b[:, 3].mean()), 4),
            "n_runs": int(b.shape[0]),
            "source": "ibm_real QPU (i5 pack)",
        }
    except Exception:  # noqa: BLE001
        return None


def _couple_sinthome(td: dict[str, Any], bundle: dict[str, Any]) -> None:
    """Acopla sinthome a omega (teleologia) + psi (produção psíquica).

    A casa sinthome do kernel Rust pesa só a face-custo (svd_entropy,
    carga térmica/memória — medido por sonda de perturbação 2026-12-08).
    O sinthome clínico também é criação simbólica: aqui compomos
    sinthome = clip01(0.5*base + 0.3*omega + 0.2*psi) e guardamos os
    componentes em td['sinthome_detail'] para auditoria [DERIVADO].
    """
    houses = td.get("houses")
    if not isinstance(houses, dict):
        return
    base = houses.get("sinthome")
    if not isinstance(base, (int, float)):
        return
    omega = houses.get("omega")
    psi = houses.get("psi")
    if psi is None:
        psi = ((bundle.get("soul") or {}).get("psi"))
    try:
        om = float(omega) if omega is not None else None
        ps = float(psi) if psi is not None else None
    except (TypeError, ValueError):
        om = ps = None
    parts = [(0.5, float(base))]
    if om is not None:
        parts.append((0.3, max(0.0, min(1.0, om))))
    if ps is not None:
        parts.append((0.2, max(0.0, min(1.0, ps))))
    wsum = sum(w for w, _ in parts)
    coupled = sum(w * v for w, v in parts) / wsum
    houses["sinthome"] = round(max(0.0, min(1.0, coupled)), 4)
    detail = {
        "base": round(float(base), 4),
        "omega": round(om, 4) if om is not None else None,
        "psi": round(ps, 4) if ps is not None else None,
        "formula": "clip01((0.5*base + 0.3*omega + 0.2*psi)/w_present) [DERIVADO]",
    }
    ref = _borromean_ref()
    if ref:
        # âncora [DADO i5]: C3 tripartite real ~0.34 << paridades ~0.8 —
        # lembrar que coerência de fase ≠ entrelaçamento borromeano
        detail["borromean_ref"] = ref
    td["sinthome_detail"] = detail


def _per_model_mps() -> dict[str, dict[str, Any]]:
    """Latest MPS per model — merges jsonl tail with live brain activations."""
    latest: dict[str, dict[str, Any]] = {}
    for r in _tail_lines(300) + _live_brain_activations():
        model = str(r.get("model", "") or "")
        if not model:
            continue
        cur = latest.get(model)
        r_ts = str(r.get("ts") or "")
        if cur is None or r_ts >= str(cur.get("ts") or ""):
            latest[model] = _mps_fields(r)
    return latest


def current_body_vector(bundle: dict | None = None) -> dict[str, Any]:
    """Assemble the live body vector (chassis + Dodecatíade + dendritic)."""
    b = bundle or {}
    chassis: dict[str, Any] = {}
    td: dict[str, Any] = _dodecatiad_contract(UNAVAILABLE_DODECATIAD_PRODUCER)
    try:
        import omnimind_kernel_compute as kc

        chassis = dict(kc.read_live_chassis())
        acts = b.get("activations") or _tail_lines(1)
        last = acts[-1] if acts else {}
        mps = _mps_fields(last)
        phi_star = float((b.get("phi_iit") or {}).get("phi")
                         or (b.get("soul") or {}).get("phi") or 0.0)
        raw_td = dict(kc.compute_transcendent_dodecatiad(
            phi_star,
            float(mps.get("pr_traj", 0.0) or 0.0),
            float(mps.get("chi_eff_mean", 0.0) or 0.0),
            float(mps.get("svd_entropy_mean", 0.0) or 0.0),
            float(chassis.get("cpu_load_frac", 0.0) or 0.0),
            float(chassis.get("mem_used_frac", 0.0) or 0.0),
            float(chassis.get("vram_used_frac", 0.0) or 0.0),
            float(chassis.get("temp_celsius", 0.0) or 0.0),
        ))
        td = raw_td
        td.update(_dodecatiad_contract(RUST_DODECATIAD_PRODUCER))
        td["chassis"] = chassis
        _couple_sinthome(td, b)
        _validate_sector_map(td)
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
        **_body_vector_contract(),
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