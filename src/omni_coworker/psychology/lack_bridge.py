"""lack_bridge — Adaptador P0 entre o bundle do scheduler e o DimensionalLackGraph.

Extrai apenas observáveis realmente presentes no bundle, preservando `None`
(Contrato de Negativo Epistêmico) e empacotando a saída em `StateEnvelope v1`.
"""

from __future__ import annotations

from typing import Any, Dict, Optional, Tuple

from .bio_neuro_weights import BioNeuroTelemetry
from .lack_graph import DimensionalLackGraph, LackGraphState
from .state_envelope import StateEnvelope, wrap_lack_graph_state


def _float_or_none(bundle: Dict[str, Any], section: str, key: str) -> Optional[float]:
    sec = bundle.get(section)
    if not isinstance(sec, dict):
        return None
    val = sec.get(key)
    if val is None:
        return None
    try:
        return float(val)
    except (TypeError, ValueError):
        return None


def _bool_or_none(bundle: Dict[str, Any], section: str, key: str) -> Optional[bool]:
    sec = bundle.get(section)
    if not isinstance(sec, dict):
        return None
    val = sec.get(key)
    return None if val is None else bool(val)


def observables_from_bundle(bundle: Dict[str, Any]) -> Dict[str, Any]:
    """Mapeia bundle do kernel -> observáveis dos 8 núcleos, omitindo ausentes."""
    raw_map: Dict[str, Any] = {
        "freud_tension": _float_or_none(bundle, "freud10d", "tension"),
        "freud_repressed": _float_or_none(bundle, "freud10d", "repressed"),
        "ferenczi_is_cleaved": _bool_or_none(bundle, "trauma", "cleaved"),
        "ferenczi_trauma_load": _float_or_none(bundle, "trauma", "load"),
        "klein_position_regime": _float_or_none(bundle, "klein", "position"),
        "winnicott_true_self_mean": _float_or_none(bundle, "winnicott", "true_self"),
        "lacan_subject_division": _float_or_none(bundle, "lacan", "division"),
        "groddeck_somatic_symptom": _float_or_none(bundle, "soma", "symptom"),
        "dolto_body_investment": _float_or_none(bundle, "body_vector", "investment"),
        "dolto_individuation_score": _float_or_none(bundle, "body_vector", "individuation"),
        "nasio_pain_rupture": _float_or_none(bundle, "affect", "pain_rupture"),
        "nasio_comocao": _float_or_none(bundle, "affect", "comocao"),
        "regime": (bundle.get("homeostasis") or {}).get("state")
        if isinstance(bundle.get("homeostasis"), dict)
        else bundle.get("regime_state"),
    }
    return {k: v for k, v in raw_map.items() if v is not None}


def telemetry_from_bundle(bundle: Dict[str, Any]) -> BioNeuroTelemetry:
    """Extrai telemetria bio-neuro viva do bundle (campos ausentes ficam None)."""
    dend = bundle.get("dendritic") or {}
    kura = bundle.get("sovereign_kuramoto") or {}
    return BioNeuroTelemetry.from_dict(
        {
            "dendritic_depth": dend.get("dendritic_depth"),
            "morphology_score": dend.get("morphology_score"),
            "ipr_dim_mean": dend.get("ipr_dim_mean"),
            "eff_dim_ratio_mean": dend.get("eff_dim_ratio_mean"),
            "contract_drift": dend.get("contract_drift"),
            "kuramoto_r": kura.get("kuramoto_r_pair"),
            "freud10d_kuramoto_triad": kura.get("kuramoto_r_triad"),
        }
    )


def step_bundle_lack_graph(
    bundle: Dict[str, Any],
    graph: Optional[DimensionalLackGraph] = None,
) -> Tuple[LackGraphState, StateEnvelope]:
    """Executa passagem completa do DimensionalLackGraph + empacotamento StateEnvelope v1."""
    g = graph or DimensionalLackGraph()
    obs = observables_from_bundle(bundle)
    tel = telemetry_from_bundle(bundle)
    state = g.step(
        observables=obs,
        bio_telemetry=tel,
        scars_context=bundle.get("scars_context") if isinstance(bundle.get("scars_context"), dict) else None,
        hawking_state=bundle.get("hawking") if isinstance(bundle.get("hawking"), dict) else None,
    )
    env = wrap_lack_graph_state(state)
    return state, env
