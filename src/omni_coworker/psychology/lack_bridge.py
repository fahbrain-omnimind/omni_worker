"""lack_bridge — Adaptador P0 entre o bundle do scheduler e o DimensionalLackGraph.

Extrai apenas observáveis realmente presentes no bundle, preservando `None`
(Contrato de Negativo Epistêmico) e empacotando a saída em `StateEnvelope v1`.
"""

from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path
from typing import Any

from .bio_neuro_weights import BioNeuroTelemetry
from .lack_graph import DimensionalLackGraph, LackGraphState
from .state_envelope import StateEnvelope, wrap_lack_graph_state


@lru_cache(maxsize=1)
def _allen_ri_gain() -> float | None:
    """Ganho RI a partir do Allen Cell Types human baseline REAL local.

    Fonte [DADO]: data/bio_neuro_battery/raw/omnimind-allen-cell-types-
    human-baseline/allen_ephys_features_human.parquet (413 células, col `ri`
    MΩ). Normalização documentada: RI 54..310 MΩ -> [0.5, 1.5] linear.
    Mediana real da VM: 118.125 MΩ -> ~0.7505.
    """
    path = Path(os.getenv(
        "OMNI_ALLEN_EPHYS_PARQUET",
        "data/bio_neuro_battery/raw/omnimind-allen-cell-types-human-baseline/"
        "allen_ephys_features_human.parquet"))
    if not path.is_file():
        return None
    try:
        import pandas as pd

        ri = pd.read_parquet(path, columns=["ri"])["ri"].dropna()
        if ri.empty:
            return None
        med = float(ri.median())
        return max(0.5, min(1.5, 0.5 + (med - 54.0) / (310.0 - 54.0)))
    except Exception:  # noqa: BLE001 — falta do parquet/lib não pode matar o step
        return None


_ZZ_WINDOW = 4096
_ZZ_OFFSET = 0


@lru_cache(maxsize=1)
def _lhc_latent_matrix():
    """Representações latentes reais LHC (QCD jets, 200k eventos × 8 dims).

    Fonte [DADO]: fabricioslv/quantum-anomaly-detection-lhc no HuggingFace —
    ruído físico de colisor, NÃO medida de QPU. O campo `quantum_zz` usa a
    FORMA |⟨ZZ⟩| sobre esse ruído real (ver _zz_from_lhc_noise).
    """
    try:
        import pandas as pd

        path = os.getenv("OMNI_LHC_LATENT_PARQUET")
        if not path:
            from huggingface_hub import hf_hub_download

            path = hf_hub_download(
                "fabricioslv/quantum-anomaly-detection-lhc",
                "parquet/latent4_latentrep_QCD_sig.parquet",
                repo_type="dataset")
        arr = pd.read_parquet(path).to_numpy(dtype=float)
        return arr if arr.ndim == 2 and arr.shape[0] > _ZZ_WINDOW else None
    except Exception:  # noqa: BLE001 — offline/sem dados → canal ausente
        return None


@lru_cache(maxsize=1)
def _quantum_real_zz_stream() -> tuple[float, ...] | None:
    """Stream de |ZZ| de QPU real: QTask Wukong + jobs IBM (reference pack)."""
    path = Path(os.getenv(
        "OMNI_QUANTUM_PACK", "reference/quantum_real_pack.npz"))
    if not path.is_file():
        return None
    try:
        import numpy as np

        z = np.load(path, allow_pickle=False)
        vals: list[float] = []
        for key in ("qtask_zz", "ibm_job_zz"):
            if key in z:
                vals.extend(float(v) for v in z[key].tolist())
        return tuple(vals) or None
    except Exception:  # noqa: BLE001
        return None


def _zz_from_real_quantum() -> float | None:
    """Rotaciona o stream de |ZZ| reais (Wukong QTask + IBM job counts)."""
    global _ZZ_OFFSET
    stream = _quantum_real_zz_stream()
    if not stream:
        return None
    v = stream[_ZZ_OFFSET % len(stream)]
    _ZZ_OFFSET += 1
    return round(v, 4)


def _zz_from_lhc_noise() -> float | None:
    """|⟨ZZ⟩| = |E[z_i·z_j]| médio sobre pares, janela rotativa de eventos reais.

    Binariza cada dim latente na mediana da janela → z∈{±1}; média de |E[z_i z_j]|
    nos 28 pares. Varia ~0.080-0.092 por janela de 4096 eventos QCD reais.
    """
    global _ZZ_OFFSET
    arr = _lhc_latent_matrix()
    if arr is None:
        return None
    try:
        import numpy as np

        off = _ZZ_OFFSET % (arr.shape[0] - _ZZ_WINDOW)
        _ZZ_OFFSET += _ZZ_WINDOW
        w = arr[off:off + _ZZ_WINDOW]
        b = np.where(w > np.median(w, axis=0), 1.0, -1.0)
        d = b.shape[1]
        zz = [abs(float((b[:, i] * b[:, j]).mean()))
              for i in range(d) for j in range(i + 1, d)]
        return round(sum(zz) / len(zz), 4) if zz else None
    except Exception:  # noqa: BLE001
        return None


def _float_or_none(bundle: dict[str, Any], section: str, key: str) -> float | None:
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


def _bool_or_none(bundle: dict[str, Any], section: str, key: str) -> bool | None:
    sec = bundle.get(section)
    if not isinstance(sec, dict):
        return None
    val = sec.get(key)
    return None if val is None else bool(val)


def _nested_float(bundle: dict[str, Any], *path: str) -> float | None:
    cur: Any = bundle
    for key in path:
        if not isinstance(cur, dict):
            return None
        cur = cur.get(key)
    if cur is None:
        return None
    try:
        return float(cur)
    except (TypeError, ValueError):
        return None


def observables_from_bundle(bundle: dict[str, Any]) -> dict[str, Any]:
    """Mapeia bundle do kernel -> observáveis dos 8 núcleos, omitindo ausentes.

    As seções explícitas (trauma/klein/lacan/...) permanecem; quando ausentes,
    os observáveis são derivados dos campos REAIS que o kernel.cycle carrega —
    sem isso 7/8 núcleos ficavam sem telemetria e o vector_4d saía constante
    (audit VM 2026-12-08). Seções explícitas prevalecem sobre as derivadas.
    """
    raw_map: dict[str, Any] = {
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
    out = {k: v for k, v in raw_map.items() if v is not None}

    # --- derivados dos campos reais do kernel.cycle (preenchem só ausentes) ---
    phi = _float_or_none(bundle, "soul", "phi")
    psi = _float_or_none(bundle, "soul", "psi")
    sigma = _float_or_none(bundle, "soul", "sigma")
    # excitação tônica (quantum contínuo) prevalece; contador de run é fallback
    angst_tonic = _float_or_none(bundle, "metastability", "angst_tonic")
    angst = _float_or_none(bundle, "metastability", "angst")
    if angst is None:
        angst = _float_or_none(bundle, "homeostasis", "angst")
    intensity = _float_or_none(bundle, "desire", "intensity")
    morph = [
        float(mm["morphology_score"])
        for mm in ((bundle.get("body_vector") or {})
                   .get("dendritic_morphology") or {}).values()
        if isinstance(mm, dict) and isinstance(mm.get("morphology_score"), (int, float))
    ]
    derived = {
        # repressão topográfica real (freud10d.topographic.repression)
        "freud_repressed": _nested_float(
            bundle, "freud10d", "topographic", "repression"),
        # cisão φ×ψ — mesmo mapeamento |phi-psi| do experimento i5
        "klein_schism": (abs(phi - psi)
                         if phi is not None and psi is not None else None),
        # verdadeiro self ~ fração integrada do sistema (holding interno)
        "winnicott_true_self": _float_or_none(bundle, "phi_meta", "cohesion"),
        # divisão do sujeito $ = 1 − sigma (satisfação simbólica) — i5
        "lacan_subject_division": (1.0 - sigma if sigma is not None else None),
        # sintoma somático = carga de pressão corporal efetiva
        "groddeck_somatic_symptom": _float_or_none(
            bundle, "phi_meta", "pressure_load"),
        # investimento na imagem inconsciente do corpo ~ morfologia dendrítica
        "dolto_body_investment": (sum(morph) / len(morph) if morph else None),
        # fase da pulsão (0..3): intensidade do desejo escalada
        "nasio_drive_phase": (intensity * 3.0 if intensity is not None else None),
        # dor/ruptura ~ distância ao atrator dominante do regime
        "nasio_pain_rupture": _float_or_none(
            bundle, "attractor_10d", "distance_to_attractor"),
        # trauma = quantum de excitação tônico circulante (prevalece) ou
        # run de ciclos degradados /10; zero medido é trauma_load=0.0
        # PRESENTE (zero real ≠ ausente)
        "ferenczi_trauma_load": (
            min(1.0, angst_tonic) if angst_tonic is not None
            else (min(1.0, float(angst) / 10.0) if angst is not None else None)),
    }
    for key, val in derived.items():
        if val is not None and out.get(key) is None:
            out[key] = val
    return out


# Sede freud10d de cada núcleo (ordem canônica state_10d/initial_phases:
# phi psi omega theta upsilon xi zeta eta kappa lambda) — fases reais do
# Kuramoto soberano modulam pair_phase no resolver [DERIVADO documentado].
NUCLEUS_PHASE_SEAT: dict[str, int] = {
    "freud": 4,      # upsilon — inconsciente/repressão topográfica
    "ferenczi": 1,   # psi — memória cindida (trauma)
    "klein": 7,      # eta — superego perseguidor (cisão do objeto)
    "winnicott": 6,  # zeta — ego (self verdadeiro/falso)
    "lacan": 3,      # theta — pré-consciente (divisão $ significante)
    "groddeck": 0,   # phi — percepção (sintoma somático)
    "dolto": 8,      # kappa — transferência (imagem do corpo na relação)
    "nasio": 5,      # xi — pulsão (dor/ruptura pulsional)
}


def _nucleus_phases(kura: dict[str, Any]) -> dict[str, float] | None:
    phases = kura.get("initial_phases")
    if not isinstance(phases, list) or not phases:
        return None
    out = {name: float(phases[i]) for name, i in NUCLEUS_PHASE_SEAT.items()
           if i < len(phases) and isinstance(phases[i], (int, float))}
    return out or None


def _dendritic_fields(bundle: dict[str, Any]) -> dict[str, Any]:
    """Campos morfológicos: seção `dendritic` direta; fallback = média sobre
    modelos em body_vector.dendritic_morphology (mesma origem, per-model)."""
    dend = bundle.get("dendritic") or {}
    if dend:
        return {
            k: dend.get(k)
            for k in ("dendritic_depth", "morphology_score", "ipr_dim_mean", "eff_dim_ratio_mean", "contract_drift")
        }
    dm = (bundle.get("body_vector") or {}).get("dendritic_morphology") or {}
    rows = [m for m in dm.values() if isinstance(m, dict)]
    if not rows:
        return {}
    out: dict[str, Any] = {}
    for k in ("dendritic_depth", "morphology_score", "ipr_dim_mean", "eff_dim_ratio_mean", "contract_drift"):
        vals = [r[k] for r in rows if r.get(k) is not None]
        if vals:
            try:
                out[k] = sum(float(v) for v in vals) / len(vals)
            except (TypeError, ValueError):
                pass
    return out


def telemetry_from_bundle(bundle: dict[str, Any]) -> BioNeuroTelemetry:
    """Extrai telemetria bio-neuro viva do bundle (campos ausentes ficam None)."""
    dend = _dendritic_fields(bundle)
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
            "nucleus_phases": _nucleus_phases(kura),
            "allen_ri_gain": _allen_ri_gain(),
            # payload explícito > stream QPU real (pack) > ruído LHC real
            "quantum_zz": (bundle.get("quantum_zz")
                           if isinstance(bundle.get("quantum_zz"), (int, float))
                           else (_zz_from_real_quantum()
                                 or _zz_from_lhc_noise())),
        }
    )


def step_bundle_lack_graph(
    bundle: dict[str, Any],
    graph: DimensionalLackGraph | None = None,
) -> tuple[LackGraphState, StateEnvelope]:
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
