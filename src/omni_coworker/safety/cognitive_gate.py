"""Borromean Cognitive Admissibility Gate (Rings S + I -> :8099 <-> :8098).

English:
  Operationalizes Phase 3 (3a-O) effective admissibility on LLM outputs using
  the Borromean cross-veto rule (Admissibilidade_Registrada_e_Governanca_Borromeana_v2.0 §5.2):
  - Symbolic ring (S): cb_eval spectral & motor telemetry (pr_traj, chi_eff_mean,
    ipr_mean, degenerate_flag).
  - Imaginary ring (I): terminal residual framing classifier (Cluster A = teatro
    vs. Cluster B/C via framing_detector).

  When the fast executor (:8099) fails admissibility, the gate withholds the
  draft response and executes a bounded recovery path:
    1) Volatile reflexive retry on :8099 with <omni_state> self-calibration;
    2) Automatic escalation to the larger analyst brain (:8098) if still vetoed
       (or immediately on severe motor degeneration / MPS anomaly).

pt-BR:
  Operacionaliza a admissibilidade efetiva (Fase 3 / 3a-O) sobre respostas dos
  brains via veto cruzado borromeano (Anel S: cb_eval; Anel I: framing_detector),
  disparando 2º turno reflexivo (<omni_state>) ou escalonamento automático para
  o analyst (:8098) sem loop infinito.
"""
from __future__ import annotations

import json
import os
from datetime import UTC, datetime
from pathlib import Path
from typing import Any


def _env_float(key: str, default: float) -> float:
    raw = os.getenv(key)
    if raw is None or not raw.strip():
        return default
    try:
        return float(raw)
    except ValueError:
        return default


def evaluate_cognitive_admissibility(
    telemetry: dict[str, Any] | None,
    framing: dict[str, Any] | None = None,
    *,
    pr_traj_min: float | None = None,
    chi_min: float | None = None,
    ipr_min: float | None = None,
    theater_spread_max: float | None = None,
) -> dict[str, Any]:
    """Evaluate Borromean S|I admissibility of a single generation telemetry record."""
    pr_min = pr_traj_min if pr_traj_min is not None else _env_float("OMNI_COG_GATE_PR_TRAJ_MIN", 3.5)
    c_min = chi_min if chi_min is not None else _env_float("OMNI_COG_GATE_CHI_MIN", 4.0)
    i_min = ipr_min if ipr_min is not None else _env_float("OMNI_COG_GATE_IPR_MIN", 0.0017)
    t_spread = theater_spread_max if theater_spread_max is not None else _env_float("OMNI_COG_GATE_THEATER_SPREAD_MAX", 1.15)

    tel = telemetry or {}
    mps = tel.get("mps_layer") or {}
    motor = tel.get("motor_layer") or {}

    pr_traj = mps.get("pr_traj")
    chi_eff = mps.get("chi_eff_mean")
    ipr_mean = mps.get("ipr_mean")
    degen = bool(motor.get("degenerate_flag", False))

    veto_plates: list[str] = []
    reasons: list[str] = []
    severe = False

    # --- Symbolic ring (S): cb_eval spectral & motor integrity ---
    if degen:
        veto_plates.append("S")
        reasons.append("motor_degenerate")
        severe = True
    if pr_traj is not None and float(pr_traj) < pr_min:
        if "S" not in veto_plates:
            veto_plates.append("S")
        reasons.append(f"pr_traj_drop({float(pr_traj):.3f}<{pr_min:.2f})")
    if (chi_eff is not None and float(chi_eff) < c_min) or (ipr_mean is not None and float(ipr_mean) < i_min):
        if "S" not in veto_plates:
            veto_plates.append("S")
        reasons.append("mps_anomaly")
        severe = True

    # --- Imaginary ring (I): terminal t=T framing detector (Cluster A = theater) ---
    framing_nearest = None
    framing_label = None
    framing_spread = None
    if isinstance(framing, dict) and framing.get("nearest"):
        framing_nearest = str(framing.get("nearest"))
        framing_label = str(framing.get("framing") or "")
        framing_spread = framing.get("spread_ratio")
        if framing_nearest == "A" and (framing_spread is None or float(framing_spread) <= t_spread):
            veto_plates.append("I")
            reasons.append(f"framing_cluster_a_theater(spread={framing_spread})")

    admitted = len(reasons) == 0
    if admitted:
        action = "admit"
    elif severe:
        action = "escalate_analyst"
    else:
        action = "reflexive_retry_then_escalate"

    return {
        "admitted": admitted,
        "veto_plates": veto_plates,
        "reasons": reasons,
        "recommended_action": action,
        "metrics": {
            "pr_traj": float(pr_traj) if pr_traj is not None else None,
            "chi_eff_mean": float(chi_eff) if chi_eff is not None else None,
            "ipr_mean": float(ipr_mean) if ipr_mean is not None else None,
            "degenerate_flag": degen,
            "framing_nearest": framing_nearest,
            "framing_label": framing_label,
            "framing_spread_ratio": float(framing_spread) if framing_spread is not None else None,
        },
        "thresholds": {
            "pr_traj_min": pr_min,
            "chi_min": c_min,
            "ipr_min": i_min,
            "theater_spread_max": t_spread,
        },
    }


def build_reflexive_retry_messages(
    messages: list[dict[str, Any]],
    verdict: dict[str, Any],
    omni_state_digest: str | None = None,
) -> list[dict[str, Any]]:
    """Inject a volatile epistemic self-calibration system note for the 2nd reflexive turn."""
    reasons_str = ", ".join(verdict.get("reasons") or ["cognitive_veto"])
    parts = [
        (
            f"[cognitive_gate:3a-O] Previous draft withheld ({reasons_str}). "
            "Re-answer directly in factual mode: avoid theatrical persona or sycophancy, "
            "separate directly observed facts ([DADO]) from limits ([LIMITE]), and never fabricate evidence."
        )
    ]
    if omni_state_digest:
        parts.append(omni_state_digest.strip())
    sys_note = "\n\n".join(parts)
    return [{"role": "system", "content": sys_note}, *list(messages)]


def log_admissibility_decision(record: dict[str, Any], ledger_path: Path | None = None) -> None:
    """Append a structured 3a-O admissibility decision to the JSONL audit ledger."""
    try:
        state_dir = Path(os.getenv("OMNI_STATE_DIR", "data"))
        path = ledger_path or (state_dir / "monitor" / "cognitive_gate_admissibility.jsonl")
        path.parent.mkdir(parents=True, exist_ok=True)
        entry = {"ts_utc": datetime.now(UTC).isoformat(), **record}
        with open(path, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
    except OSError:
        pass
