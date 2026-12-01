"""Dodecatiad house computation.

English: Computes the S01–S15 house axes of the Dodecatíade from the
live soul inputs (kernel vctr_six_params when the Rust kernel is
present, fallback telemetry otherwise) and resolves the dominant face.
Each house reports its value, source and the formula used — the full
calculation surface, auditable per house.

Canonical face map (from omni_node src/cognitive/omnimind_state_vector.py):
S01=sigma_primary S02=psi S03=epsilon_effective S04=phi S05=aleph
S06=lambda S07=maat S08=gamma S09=zeta S10=omega S11=rekh S12=seshet
S13=isfet S14=aleph_resonance S15=axe

pt-BR: Computa os eixos das casas S01–S15 da Dodecatíade a partir das
entradas vivas da soul (vctr_six_params do kernel quando o kernel Rust
está presente, telemetria de fallback senão) e resolve a face dominante.
Cada casa reporta valor, fonte e a fórmula usada — a superfície completa
do cálculo, auditável por casa.
"""

from __future__ import annotations

from typing import Any

# (house, axis_key, label) — canonical 1-1-8 order
_HOUSES: list[tuple[str, str]] = [
    ("S01", "sigma_primary"),
    ("S02", "psi"),
    ("S03", "epsilon_effective"),
    ("S04", "phi"),
    ("S05", "aleph"),
    ("S06", "lambda"),
    ("S07", "maat"),
    ("S08", "gamma"),
    ("S09", "zeta"),
    ("S10", "omega"),
    ("S11", "rekh"),
    ("S12", "seshet"),
    ("S13", "isfet"),
    ("S14", "aleph_resonance"),
    ("S15", "axe"),
]

_NA = "unavailable_standalone"


def _clip01(x: float | None) -> float | None:
    if x is None:
        return None
    return max(0.0, min(1.0, float(x)))


def _kernel_metrics(kernel_state: dict | None) -> dict[str, float]:
    """Extract the 18 affect scores + six params from the kernel result."""
    out: dict[str, float] = {}
    if not kernel_state:
        return out
    try:
        vec = (kernel_state.get("affective_vector_28d") or {})
        labels = vec.get("labels") or []
        values = vec.get("values") or []
        out.update({l: float(v) for l, v in zip(labels, values) if isinstance(v, (int, float))})
        m = kernel_state.get("metrics") or {}
        out.update({k: float(v) for k, v in m.items() if isinstance(v, (int, float))})
    except Exception:  # noqa: BLE001, S110
        pass
    return out


def compute_dodeca(state: dict | None = None,
                   kernel_state: dict | None = None,
                   brain: dict | None = None) -> dict[str, Any]:
    """Compute all 15 dodecatiad houses + dominant face.

    English: `state` = the flat soul scalars {phi, psi, sigma, epsilon};
    `kernel_state` = raw kernel result (optional); `brain` = brain affect
    block (optional). Houses not computable standalone report
    source="unavailable_standalone" — they require canonical daemons
    (orbital/lexical/gemelo surfaces) feeding the Dodecatíade.
    pt-BR: `state` = escalares planos da soul {phi, psi, sigma, epsilon};
    `kernel_state` = resultado cru do kernel (opcional); `brain` = bloco
    de afeto do brain (opcional). Casas não computáveis standalone
    reportam source="unavailable_standalone" — exigem daemons canônicos
    (superfícies orbital/lexical/gemelo) alimentando a Dodecatíade.
    """
    s = state or {}
    km = _kernel_metrics(kernel_state)

    houses: dict[str, dict[str, Any]] = {}

    def put(
        house: str,
        axis: str,
        value: Any,
        source: str,
        formula: str,
        *,
        fallback_used: bool = False,
    ) -> None:
        houses[house] = {
            "axis": axis,
            "value": _clip01(value) if isinstance(value, (int, float)) else value,
            "source": source,
            "formula": formula,
            "fallback_used": fallback_used,
        }

    put("S01", "sigma_primary", s.get("sigma"),
        "soul.sigma", "kernel: vctr.recalque = clip01(angst - joy + 0.5) | fallback: load1/cpu_count")
    put("S02", "psi", s.get("psi"),
        "soul.psi", "kernel: vctr.direction = dominant_index/17 | fallback: cpu_percent/100")
    put("S03", "epsilon_effective", s.get("epsilon"),
        "soul.epsilon", "kernel: dominant_affect_score | fallback: brain.epsilon or 0.1")
    put("S04", "phi", s.get("phi"),
        "soul.phi", "kernel: vctr.magnitude = RMS(scores_18) | fallback: 1 - ram_used/ram_total")

    has_basal = all(isinstance(s.get(k), (int, float)) for k in ("phi", "psi", "sigma", "epsilon"))
    phi_v = _clip01(float(s["phi"])) if isinstance(s.get("phi"), (int, float)) else None
    psi_v = float(s["psi"]) if isinstance(s.get("psi"), (int, float)) else None
    sigma_v = float(s["sigma"]) if isinstance(s.get("sigma"), (int, float)) else None
    eps_v = float(s["epsilon"]) if isinstance(s.get("epsilon"), (int, float)) else None

    import math

    from ..kernel_hooks import compute as kh_compute

    state_10d = s.get("state_10d")
    basal_phases = (
        [math.tau * float(x) for x in state_10d]
        if isinstance(state_10d, (list, tuple)) and len(state_10d) >= 4
        else (
            [math.tau * phi_v, math.tau * psi_v, math.tau * sigma_v, math.tau * eps_v]
            if has_basal and phi_v is not None and psi_v is not None and sigma_v is not None and eps_v is not None
            else None
        )
    )

    aleph_res = (
        kh_compute.aleph_kuramoto(phi_v, psi_v, sigma_v, eps_v, phases=basal_phases)
        if has_basal and phi_v is not None and psi_v is not None and sigma_v is not None and eps_v is not None
        else None
    )
    put(
        "S05",
        "aleph",
        aleph_res["value"] if aleph_res else None,
        aleph_res["source"] if aleph_res else _NA,
        "rust sovereign_kuramoto | vm_shadow: 0.4*epsilon + 0.3*sigma + 0.3*psi",
        fallback_used=bool(aleph_res and aleph_res["fallback_used"]),
    )

    maat = None
    try:
        if all(isinstance(s.get(k), (int, float)) for k in ("phi", "psi", "epsilon")):
            maat = kh_compute.maat_balance(float(s["phi"]), float(s["psi"]), float(s["epsilon"]))
    except Exception:  # noqa: BLE001, S110
        pass

    lambda_res = kh_compute.lambda_langue(maat) if maat is not None else None
    put(
        "S06",
        "lambda",
        lambda_res["value"] if lambda_res else None,
        lambda_res["source"] if lambda_res else _NA,
        "rust langue (TransatlanticProtocol) | vm_shadow: 1.0 - maat_balance (Exu/communication)",
        fallback_used=bool(lambda_res and lambda_res["fallback_used"]),
    )

    put("S07", "maat", maat,
        "kernel_hooks.maat_balance" if maat is not None else _NA,
        "rust compute_maat_balance | fallback: (phi + psi + (1-epsilon))/3")

    omega = None
    try:
        from ..agency.teleology import compute_omega_teleology, generate_missions
        missions = generate_missions({})
        omega = compute_omega_teleology({"missions": missions})
    except Exception:  # noqa: BLE001, S110
        pass

    triad_phases = (
        basal_phases
        if basal_phases is not None and len(basal_phases) >= 3
        else (
            [math.tau * phi_v, math.tau * (omega if omega is not None else 0.5), math.tau * (psi_v or 0.5)]
            if phi_v is not None
            else None
        )
    )
    gamma_res = (
        kh_compute.gamma_kuramoto(phi_v, omega if omega is not None else 0.5, triad_phases=triad_phases)
        if phi_v is not None
        else None
    )
    put(
        "S08",
        "gamma",
        gamma_res["value"] if gamma_res else None,
        gamma_res["source"] if gamma_res else _NA,
        "rust sovereign_kuramoto (R_triad) | vm_shadow: 0.5*(phi + omega)",
        fallback_used=bool(gamma_res and gamma_res["fallback_used"]),
    )

    zeta_res = (
        kh_compute.zeta_langue(eps_v, sigma_v)
        if eps_v is not None and sigma_v is not None
        else None
    )
    put(
        "S09",
        "zeta",
        zeta_res["value"] if zeta_res else None,
        zeta_res["source"] if zeta_res else _NA,
        "rust langue | vm_shadow: 0.6*epsilon + 0.4*(1 - sigma)",
        fallback_used=bool(zeta_res and zeta_res["fallback_used"]),
    )

    put("S10", "omega", omega,
        "agency.teleology" if omega is not None else _NA,
        "compute_omega_teleology(missions) — teleological coherence")

    put("S11", "rekh", km.get("rekh-afex-memory"),
        "kernel: rekh-afex-memory" if "rekh-afex-memory" in km else _NA,
        "affect_18d: rekh-afex-memory (rekh — integridade de memória)")
    put("S12", "seshet", km.get("sesh-afex-scribe"),
        "kernel: sesh-afex-scribe" if "sesh-afex-scribe" in km else _NA,
        "affect_18d: sesh-afex-scribe (seshet — escriba/registro)")
    put("S13", "isfet", km.get("isfet-afex-chaos"),
        "kernel: isfet-afex-chaos" if "isfet-afex-chaos" in km else _NA,
        "affect_18d: isfet-afex-chaos (isfet — desordem)")

    aleph_val = aleph_res["value"] if aleph_res else None
    res_14 = (
        kh_compute.aleph_resonance(aleph_val, eps_v, maat)
        if aleph_val is not None and eps_v is not None
        else None
    )
    put(
        "S14",
        "aleph_resonance",
        res_14["value"] if res_14 else None,
        res_14["source"] if res_14 else _NA,
        "rust sovereign_daemon | vm_shadow: (0.7*aleph + 0.3*epsilon) gated by maat",
        fallback_used=bool(res_14 and res_14["fallback_used"]),
    )

    axe_res = (
        kh_compute.axe_vitality(phi_v, psi_v, sigma_v, eps_v, brain_affect=brain)
        if has_basal and phi_v is not None and psi_v is not None and sigma_v is not None and eps_v is not None
        else None
    )
    put(
        "S15",
        "axe",
        axe_res["value"] if axe_res else None,
        axe_res["source"] if axe_res else _NA,
        "rust sovereign_daemon (blit_axe) | vm_shadow: (phi + psi + (1-sigma) + epsilon)/4 + brain_affect",
        fallback_used=bool(axe_res and axe_res["fallback_used"]),
    )

    # Dominant face: strongest *computable* house axis.
    computable = {h: d["value"] for h, d in houses.items() if isinstance(d["value"], (int, float))}
    active = max(computable, key=lambda h: computable[h]) if computable else None
    active_label = None
    if active:
        axis = houses[active]["axis"]
        active_label = f"{active}={axis}={round(computable[active], 4)}"

    return {
        "houses": houses,
        "n_computable": len(computable),
        "n_total": len(_HOUSES),
        "active_face": active_label,
        "kernel": bool(kernel_state),
        "note": "Houses S05/S06/S08/S09/S14/S15 require canonical dodecatiad daemon surfaces; shown as unavailable_standalone." if len(computable) < 15 else None,
    }


def explain() -> dict[str, Any]:
    """Static formula map — every house calculation documented.

    English: Returns the formula strings for all 15 houses without
    computing live values (for docs/UI).
    pt-BR: Retorna as fórmulas das 15 casas sem computar valores vivos
    (para docs/UI).
    """
    return {"houses": _HOUSES, "formulas": compute_dodeca()["houses"]}
