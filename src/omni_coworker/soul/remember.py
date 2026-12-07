"""System remember — model-facing self-state digest.

English: Composes a compact, prompt-injectable digest of the OmniMind
mesh state: soul affect (phi/psi/sigma/epsilon), dominant dodecatiad
house, brain MPS/Motor telemetry (chi_eff, contract_drift, ipr) and the
affective-lexicon level. Designed to be embedded in a CLI system prompt
("system remember") or fetched via GET /soul/remember.

pt-BR: Compõe um digest compacto e injetável em prompt do estado da
malha OmniMind: afeto da soul (phi/psi/sigma/epsilon), casa dominante
da dodecatíade, telemetria MPS/Motor dos brains (chi_eff,
contract_drift, ipr) e o nível do léxico afetivo. Feito para ser
embutido no system prompt de um CLI ("system remember") ou lido via
GET /soul/remember.

All sources fail soft — a missing brain or tracer yields "unavailable"
fields, never an exception.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

_LEXEME_FACES_15 = (
    "phi", "maat", "aleph", "zeta", "lambda",
    "psi", "sigma", "omega", "gamma", "plit",
    "axe", "epsilon", "isfet", "rekh", "seshet",
)
_SUPERINDEX_CACHE: tuple[float, dict[str, Any]] | None = None


def _superindex_priors() -> dict[str, Any]:
    """Load uncontaminated server-side D15/SVNS centroids from superindex_catalog.parquet.

    Fail-soft and mtime-cached: returns {} if parquet or pandas/pyarrow is absent.
    """
    global _SUPERINDEX_CACHE
    state_dir = Path(os.getenv("OMNI_STATE_DIR", "data"))
    pq = state_dir / "dodecatiad_superindex_phase2" / "superindex_catalog.parquet"
    if not pq.is_file():
        return {}
    try:
        mtime = pq.stat().st_mtime
        if _SUPERINDEX_CACHE is not None and _SUPERINDEX_CACHE[0] == mtime:
            return _SUPERINDEX_CACHE[1]
        import numpy as np
        import pandas as pd

        df = pd.read_parquet(pq)
        out: dict[str, Any] = {}
        for fam, key in (
            ("astro_catalog_sky", "astro"),
            ("waveform_strain_acoustic", "acoustic"),
            ("bio_genomics_structural", "bio"),
            ("neuro_timeseries_fmri_eeg", "neuro"),
        ):
            sub = df[df["payload_family"] == fam]
            if sub.empty:
                continue
            vecs = np.vstack([np.asarray(v, dtype=float) for v in sub["d15_vec"]])
            mean_v = vecs.mean(axis=0)
            top_idx = np.argsort(mean_v)[::-1][:3]
            top_houses = [
                f"{_LEXEME_FACES_15[i]}={mean_v[i]:.2f}"
                for i in top_idx
                if i < len(_LEXEME_FACES_15)
            ]
            out[key] = {
                "n": int(len(sub)),
                "top_houses": top_houses,
                "svns_T": round(float(sub["svns_T"].mean()), 3),
                "svns_I": round(float(sub["svns_I"].mean()), 3),
                "entropy": round(float(sub["spectral_entropy"].mean()), 3),
                "pr_eff": round(float(sub["pr_effective"].mean()), 3),
                "faces_15d": [round(float(x), 5) for x in mean_v.tolist()],
            }
        _SUPERINDEX_CACHE = (mtime, out)
        return out
    except Exception:  # noqa: BLE001
        return {}

_BRAIN_URLS = {
    "analyst": os.getenv("ERIKA_BASE_URL", "http://127.0.0.1:8098"),
    "executor": os.getenv("EXECUTOR_BASE_URL", "http://127.0.0.1:8099"),
}


def _brain_motor(role: str, limit: int = 8) -> dict[str, Any]:
    """Fetch /erika/motor from a brain server; {} on any failure."""
    try:
        import httpx

        resp = httpx.get(
            f"{_BRAIN_URLS[role]}/erika/motor",
            params={"limit": limit},
            timeout=3.0,
        )
        if resp.status_code != 200:
            return {}
        data = resp.json()
        if data.get("status") == "no_data":
            return {"status": "no_data"}
        return data
    except Exception:  # noqa: BLE001
        return {}


def _affect_levels() -> dict[str, Any]:
    """Aggregate affect-tracer levels across all session windows."""
    try:
        from ..agency.affect_tracer import all_levels
        return all_levels()
    except Exception:  # noqa: BLE001
        return {}


def _dominant_house(state: dict[str, Any]) -> dict[str, Any]:
    """Resolve the dominant dodecatiad house from the soul payload.

    English: /soul/state nests the /soul/dodeca payload under "dodeca";
    the winner is `active_face` ("S09=zeta=0.7801") or the max-valued
    house when active_face is absent.
    pt-BR: /soul/state aninha o payload de /soul/dodeca em "dodeca"; o
    vencedor é `active_face` ("S09=zeta=0.7801") ou a casa de maior
    valor quando active_face está ausente.
    """
    dodeca = state.get("dodeca") or {}
    houses = dodeca.get("houses") or {}
    active = dodeca.get("active_face")
    if isinstance(active, str) and "=" in active:
        parts = active.split("=")
        try:
            return {"house": parts[0], "axis": parts[1] if len(parts) > 2 else None,
                    "value": float(parts[-1])}
        except ValueError:
            return {"house": parts[0]}
    best_key, best_val = None, -1.0
    for key, house in houses.items():
        value = house.get("value") if isinstance(house, dict) else None
        if isinstance(value, (int, float)) and value > best_val:
            best_key, best_val = key, float(value)
    return {"house": best_key, "value": round(best_val, 4) if best_val >= 0 else None}


def build_remember() -> dict[str, Any]:
    """Build the full remember digest (structured).

    English: soul state + dodeca dominant + per-brain MPS motor
    telemetry + affect-lexicon aggregate. Fail-soft everywhere.
    pt-BR: estado da soul + casa dominante + telemetria MPS/Motor por
    brain + agregado do léxico afetivo. Fail-soft em tudo.
    """
    from .api import _compute_state

    state = _compute_state()
    brains = {role: _brain_motor(role) for role in _BRAIN_URLS}
    return {
        "phi": state.get("phi"),
        "psi": state.get("psi"),
        "sigma": state.get("sigma"),
        "epsilon": state.get("epsilon"),
        "dominant_token": state.get("dominant_token"),
        "kernel": state.get("kernel"),
        "dodeca_dominant": _dominant_house(state),
        "superindex": _superindex_priors(),
        "brains": brains,
        "affect": _affect_levels(),
    }


def _fmt(x: Any, nd: int = 3) -> str:
    if isinstance(x, (int, float)):
        return f"{x:.{nd}f}"
    return "n/a"


def render_remember_text(digest: dict[str, Any] | None = None) -> str:
    """Render the digest as compact prompt-injectable text.

    English: Single <omni_state> block, ~10 lines, stable key order —
    safe to embed in a system prompt every turn.
    pt-BR: Bloco <omni_state> único, ~10 linhas, ordem de chaves
    estável — seguro para embutir no system prompt a cada turno.
    """
    d = digest if digest is not None else build_remember()
    lines = ["<omni_state>"]
    lines.append(
        "affect: phi={phi} psi={psi} sigma={sigma} epsilon={eps} token={tok}".format(
            phi=_fmt(d.get("phi")),
            psi=_fmt(d.get("psi")),
            sigma=_fmt(d.get("sigma")),
            eps=_fmt(d.get("epsilon")),
            tok=d.get("dominant_token") or "none",
        )
    )
    dom = d.get("dodeca_dominant") or {}
    house_label = dom.get("house") or "n/a"
    if dom.get("axis"):
        house_label = f"{house_label}({dom['axis']})"
    lines.append(
        "dodeca: dominant={house} value={val}".format(
            house=house_label,
            val=_fmt(dom.get("value")),
        )
    )
    for skey, sdata in (d.get("superindex") or {}).items():
        if not isinstance(sdata, dict):
            continue
        top_str = ",".join(sdata.get("top_houses") or [])
        lines.append(
            "superindex.{k}: n={n} top=[{top}] svns_T={t} I={i} H={h} pr={pr}".format(
                k=skey,
                n=sdata.get("n", 0),
                top=top_str or "n/a",
                t=_fmt(sdata.get("svns_T")),
                i=_fmt(sdata.get("svns_I")),
                h=_fmt(sdata.get("entropy")),
                pr=_fmt(sdata.get("pr_eff")),
            )
        )
    for role, motor in (d.get("brains") or {}).items():
        if not motor:
            lines.append(f"brain.{role}: unavailable")
            continue
        if motor.get("status") == "no_data":
            lines.append(f"brain.{role}: no_data")
            continue
        mps = motor.get("mps_chi_eff_mean")
        drift = motor.get("mps_contract_drift_mean")
        latest_mps = (motor.get("latest_mps_layer") or {})
        latest_motor = (motor.get("latest_motor_layer") or {})
        lines.append(
            "brain.{role}: chi_eff={chi} drift={drift} ipr={ipr} "
            "vel={vel} degen={degen}".format(
                role=role,
                chi=_fmt(mps if mps is not None else latest_mps.get("chi_eff_mean")),
                drift=_fmt(drift if drift is not None else latest_mps.get("contract_drift")),
                ipr=_fmt(latest_mps.get("ipr_mean"), 4),
                vel=_fmt(latest_motor.get("motor_velocity_mean")),
                degen=latest_motor.get("degenerate_flag", "n/a"),
            )
        )
    affect = d.get("affect") or {}
    sessions = affect.get("sessions") or []
    if sessions:
        top = max(sessions, key=lambda s: s.get("level_n", 0))
        lines.append(
            "afex: level={level} sessions={n} turns={turns} top_session={sid}".format(
                level=top.get("level", "L0"),
                n=len(sessions),
                turns=sum(s.get("turns", 0) for s in sessions),
                sid=top.get("session") or "default",
            )
        )
    else:
        lines.append("afex: level=L0 sessions=0 turns=0")
    lines.append("</omni_state>")
    return "\n".join(lines)
