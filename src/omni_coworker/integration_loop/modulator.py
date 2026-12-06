"""integration_loop.modulator — pacote de modulação derivado do ciclo.

Orquestração runtime / Runtime orchestration:
    `derive_modulation(cycle, bundle)` mapeia métricas do ciclo em
    sinais consumíveis: recomendação de role, delta de threshold de
    swap, boost de curiosidade, suffix de prompt. Regras simples e
    auditáveis (sem modelo treinado) — cada campo tem fórmula clara.

Regras (determinísticas):
    - recommendation: arousal alto OU pred_err alto → "analyst";
      soma saudável + meaning_score alto → "executor"; senão "balanced".
    - swap_threshold_delta: +0.03 se pred_err alto (regime instável →
      mais headroom), -0.02 se meaning_score alto e pred_err baixo.
    - curiosity_boost: (1 - meaning_score) quando score existe; 0.3 default.
    - prompt_suffix: marcador curto de regime, ex "[regime:explore]".

pt-BR: derivação determinística do pacote de modulação publicado em
feedback.loop.
"""

from __future__ import annotations

import logging
from typing import Any

from .schema import CycleResult, Modulation

logger = logging.getLogger(__name__)
HIGH_ERR = 0.5
HIGH_AROUSAL = 0.7
ATTRACTOR_VERIFY_THRESHOLD = 0.35
LOW_SMETA_THRESHOLD = 0.02
LOW_SMETA_STREAK_TRIGGER = 3

HOLD_POSTURE = "hold_boundary"
_LOW_SMETA_STREAK = 0


def _resource_postures(cycle: CycleResult, bundle: dict[str, Any]) -> list[dict[str, Any]]:
    """Posturas de recurso (fail-open). Lê do bundle ou avalia sob demanda."""
    out: list[dict[str, Any]] = []
    raw = (bundle or {}).get("resource_postures") if isinstance(bundle, dict) else None
    if isinstance(raw, list) and raw:
        for rp in raw:
            if hasattr(rp, "to_dict"):
                try:
                    out.append(rp.to_dict())
                except Exception:
                    logger.warning("resource_posture.to_dict failed", exc_info=True)
            elif isinstance(rp, dict):
                out.append(dict(rp))
        if out:
            return out
    try:
        from ..psychoanalysis.plasticity_resource import assess_worker_bundle
        return [a.to_dict() for a in assess_worker_bundle(bundle or {})]
    except Exception:
        logger.warning("resource_postures extraction failed", exc_info=True)
        return []


def _norm_posture(val: Any) -> str:
    if hasattr(val, "value"):
        val = val.value
    s = str(val).strip().lower().replace("-", "_")
    if s in ("holdboundary", "hold_boundary", "hold"):
        return "hold_boundary"
    return s


def _has_hold(postures: list[dict[str, Any]], lanes: set[str] | None = None) -> bool:
    for rp in postures:
        if not isinstance(rp, dict):
            continue
        if _norm_posture(rp.get("posture")) != "hold_boundary":
            continue
        if lanes is None:
            return True
        lane = str(rp.get("lane", "")).strip().lower()
        if lane in {x.lower() for x in lanes}:
            return True
    # if lanes specified but no lane match, still allow any hold when lanes is None only;
    # for lane-filtered checks, require lane match. But for generic any-hold we call with None.
    return False


def _m(cycle: CycleResult, stage: str, key: str):
    st = cycle.stage_states.get(stage)
    return (st.metadata.get(key) if st else None)


def _max_attractor_score(att: Any) -> float | None:
    """Extract attractor_score from either flat or per-model attractor dicts."""
    if not isinstance(att, dict) or not att:
        return None
    if att.get("attractor_score") is not None:
        return float(att["attractor_score"])
    scores = [
        float(v["attractor_score"])
        for v in att.values()
        if isinstance(v, dict) and v.get("attractor_score") is not None
    ]
    return max(scores) if scores else None


def derive_modulation(cycle: CycleResult, bundle: dict[str, Any]) -> Modulation:
    ms = _m(cycle, "meaning_maker", "meaning_score")
    err = _m(cycle, "expectation", "pred_err")
    val = _m(cycle, "qualia", "valence")
    aro = _m(cycle, "qualia", "arousal")
    global _LOW_SMETA_STREAK
    soul = (bundle.get("soul") or {})
    soma = (bundle.get("soma") or {})
    homeo = (bundle.get("homeostasis") or {})
    att = (bundle.get("attractor") or {})
    meta = (bundle.get("metastability") or {})

    att_score = _max_attractor_score(att)
    s_meta = meta.get("s_meta")
    if s_meta is not None and float(s_meta) < LOW_SMETA_THRESHOLD:
        _LOW_SMETA_STREAK += 1
    else:
        _LOW_SMETA_STREAK = 0

    att_trigger = att_score is not None and float(att_score) > ATTRACTOR_VERIFY_THRESHOLD
    smeta_trigger = _LOW_SMETA_STREAK >= LOW_SMETA_STREAK_TRIGGER
    verify_trigger = att_trigger or smeta_trigger
    verify_reason = (
        "attractor+low_smeta" if (att_trigger and smeta_trigger)
        else ("attractor" if att_trigger else ("low_smeta" if smeta_trigger else ""))
    )

    if (aro or 0) >= HIGH_AROUSAL or (err or 0) >= HIGH_ERR or verify_trigger:
        rec = "analyst"
    elif ms is not None and ms >= 0.6:
        rec = "executor"
    else:
        rec = "balanced"

    if (err or 0) >= HIGH_ERR:
        delta = 0.03
    elif ms is not None and ms >= 0.6 and (err or 1) < HIGH_ERR:
        delta = -0.02
    else:
        delta = 0.0

    if verify_trigger:
        delta = round(max(-0.1, min(0.1, delta + 0.02)), 4)

    boost = round(max(0.0, min(1.0, 1.0 - ms)), 4) if ms is not None else 0.3
    gw = bundle.get("gpu_wear") if isinstance(bundle.get("gpu_wear"), dict) else {}
    gw_state = str(((gw.get("gate") or {}).get("state") or "green")).lower()
    if verify_trigger:
        suffix = "[regime:verify]"
    elif rec == "executor" and gw_state == "red":
        suffix = "[regime:execute:wear_throttle]"
    elif rec == "executor" and str(homeo.get("gpu_state", "")).lower() == "critical":
        suffix = "[regime:execute:gpu_throttle]"
    else:
        suffix = {"analyst": "[regime:reflect]", "executor": "[regime:execute]",
                  "balanced": "[regime:steady]"}[rec]

    # posturas de recurso: HOLD_BOUNDARY em vram/thermal/gpu_wear pressiona o ciclo
    try:
        postures = _resource_postures(cycle, bundle)
        if _has_hold(postures, {"vram_pressure", "thermal", "gpu_wear"}) or _has_hold(postures):
            delta = round(delta + 0.05, 4)
            delta = max(-0.1, min(0.1, delta))
    except Exception:
        logger.exception("resource_postures failed")

    return Modulation(
        cycle_id=cycle.cycle_id, ts=cycle.ts, meaning_score=ms,
        pred_err=err, qualia_valence=val, qualia_arousal=aro,
        phi=soul.get("phi"), psi=soul.get("psi"), sigma=soul.get("sigma"),
        epsilon=soul.get("epsilon"),
        cpu_load=soma.get("cpu_percent"), ram_pct=soma.get("ram_percent"),
        recommendation=rec, swap_threshold_delta=delta,
        curiosity_boost=boost, prompt_suffix=suffix,
        verify_trigger=verify_trigger, verify_reason=verify_reason,
        low_smeta_streak=_LOW_SMETA_STREAK, max_attractor_score=att_score,
    )
