"""Kernel compute wrapper with Python fallback.

English: Uses compiled Rust kernel modules when available, else pure Python.
pt-BR: Usa módulos de kernel Rust compilados quando disponíveis, senão Python puro.
"""

from __future__ import annotations

import logging
import math
from collections.abc import Sequence
from typing import Any

from . import (
    FREUD_AVAILABLE,
    KERNEL_AVAILABLE,
    METRICS_AVAILABLE,
    omnimind_freud10d,
    omnimind_kernel_compute,
    omnimind_metrics,
)

logger = logging.getLogger(__name__)


def affect_state(host_state: dict[str, Any] | None = None) -> dict[str, Any] | None:
    """Compute the 28-dim affective state via Rust kernel.

    English: Returns the full kernel result (affective_vector_28d, vctr_six_params,
    metrics, dominant token) or None when the kernel is unavailable.

    pt-BR: Retorna o resultado completo do kernel (affective_vector_28d,
    vctr_six_params, metrics, token dominante) ou None sem o kernel.
    """
    if not (KERNEL_AVAILABLE and omnimind_kernel_compute):
        return None
    try:
        result = omnimind_kernel_compute.compute_affect_vector_28d(host_state or {})
        return result if isinstance(result, dict) else None
    except (RuntimeError, OSError, ValueError, TypeError):
        logger.exception("kernel compute_affect_vector_28d failed")
        return None


def maat_balance(phi_anchor: float, psi: float, epsilon: float) -> float:
    """Compute Ma'at balance score.

    English: Rust kernel compute_maat_balance with Python fallback.
    pt-BR: compute_maat_balance do kernel Rust com fallback Python.
    """
    if KERNEL_AVAILABLE and omnimind_kernel_compute:
        try:
            return float(
                omnimind_kernel_compute.compute_maat_balance(phi_anchor, psi, epsilon)
            )
        except Exception:  # noqa: BLE001, S110
            pass
    phi_ref = max(0.0, float(phi_anchor))
    psi_ref = max(0.0, min(1.0, float(psi)))
    eps_ref = max(0.0, min(1.0, float(epsilon)))
    dyad_center = max(0.0, min(1.0, (psi_ref + eps_ref) / 2.0))
    maat_distance = abs(phi_ref - dyad_center)
    maat_scale = max(1.0, phi_ref)
    return max(0.0, min(1.0, 1.0 - min(1.0, maat_distance / maat_scale)))


def shadow_phi(
    total_processes: float,
    system_scale_factor: float = 1.0,
    thermodynamic_factor: float = 1.0,
    structural_factor: float = 1.0,
    topology_potentiator: float = 0.0,
    triad_boost: float = 0.0,
    vital_flame_boost: float = 0.0,
    quantum_phi_adjustment: float = 0.0,
) -> float:
    """Compute shadow-phi estimate.

    English: Rust kernel calculate_shadow_phi with Python fallback.
    pt-BR: calculate_shadow_phi do kernel Rust com fallback Python.
    """
    if KERNEL_AVAILABLE and omnimind_kernel_compute:
        try:
            return float(
                omnimind_kernel_compute.calculate_shadow_phi(
                    total_processes,
                    system_scale_factor,
                    thermodynamic_factor,
                    structural_factor,
                    topology_potentiator,
                    triad_boost,
                    vital_flame_boost,
                    quantum_phi_adjustment,
                )
            )
        except Exception:  # noqa: BLE001, S110
            pass
    return max(0.0, math.log1p(max(0.0, total_processes)) * structural_factor)


def cosine_similarity(a: Sequence[float], b: Sequence[float]) -> float:
    """Cosine similarity between two vectors.

    English: Rust omnimind_metrics with Python fallback.
    pt-BR: omnimind_metrics em Rust com fallback Python.
    """
    if METRICS_AVAILABLE and omnimind_metrics:
        try:
            return float(omnimind_metrics.cosine_similarity(list(a), list(b)))
        except Exception:  # noqa: BLE001, S110
            pass
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    return dot / (na * nb) if na and nb else 0.0


def kernel_status() -> dict[str, bool]:
    """Report which Rust kernel modules are loaded.

    English: Availability flags for the compiled modules.
    pt-BR: Flags de disponibilidade dos módulos compilados.
    """
    from . import (
        DAEMON_AVAILABLE,
        FREUD_AVAILABLE,
        KURAMOTO_AVAILABLE,
        LANGUE_AVAILABLE,
    )

    return {
        "kernel_compute": KERNEL_AVAILABLE,
        "freud10d": FREUD_AVAILABLE,
        "metrics": METRICS_AVAILABLE,
        "sovereign_kuramoto": KURAMOTO_AVAILABLE,
        "langue": LANGUE_AVAILABLE,
        "sovereign_daemon": DAEMON_AVAILABLE,
    }


_FREUD_APPARATUS = None
_RUST_DESIRE = None


def psi_gaussian(phi_raw: float) -> float:
    """Compute Gaussian Psi component from Phi via Rust kernel (or Python fallback).

    When phi_raw is a normalized [0.12, 1.0] score from soul/phi_layer, maps it
    linearly to the canonical PHI_OPTIMAL=0.06 band [0, 0.12] before calling
    the Rust kernel `calculate_psi_gaussian`.
    """
    val = float(phi_raw)
    if 0.12 < val <= 1.0:
        val = val * 0.12
    if KERNEL_AVAILABLE and omnimind_kernel_compute:
        try:
            return float(omnimind_kernel_compute.calculate_psi_gaussian(val))
        except Exception:  # noqa: BLE001, S110
            pass
    phi_opt = 0.06
    sigma_phi = 0.015
    if val > 1.0:
        diff = (math.log10(max(val, 1e-30)) - math.log10(phi_opt)) / 2.0
    else:
        diff = (val - phi_opt) / sigma_phi
    return max(0.0, min(1.0, math.exp(-0.5 * diff * diff)))


def sigma_operational_support(
    phi_raw_nats: float,
    phi_iit_normalized: float = 0.0,
    phi_trans_support: float = 0.0,
    sigma_topology_proxy: float = 0.5,
    topology_omega: float = 0.5,
    betti_0: float = 1.0,
    continuity_depth: float = 0.5,
    last_sigma: float = 0.5,
) -> float:
    """Compute operational support floor for Sigma via Rust kernel."""
    if KERNEL_AVAILABLE and omnimind_kernel_compute:
        try:
            return float(
                omnimind_kernel_compute.compute_sigma_operational_support(
                    float(phi_raw_nats),
                    float(phi_iit_normalized),
                    float(phi_trans_support),
                    float(sigma_topology_proxy),
                    float(topology_omega),
                    float(betti_0),
                    float(continuity_depth),
                    float(last_sigma),
                )
            )
        except Exception:  # noqa: BLE001, S110
            pass
    return max(0.0, min(1.0, 0.24 * sigma_topology_proxy + 0.18 * continuity_depth + 0.10 * last_sigma))


def rust_desire_cycle(
    satisfaction_level: float,
    current_phi: float,
    explored_states: int = 10,
    total_possible_states: int = 100,
    somatic_heat: float = 0.0,
) -> dict[str, Any] | None:
    """Compute Lacanian/Deleuzian DesireEngine step via Rust kernel."""
    global _RUST_DESIRE
    if not (KERNEL_AVAILABLE and omnimind_kernel_compute):
        return None
    try:
        if _RUST_DESIRE is None:
            _RUST_DESIRE = omnimind_kernel_compute.DesireEngine(1.0)
        lack = float(_RUST_DESIRE.update_lack(float(satisfaction_level)))
        eps = float(
            _RUST_DESIRE.calculate_epsilon_desire(
                float(current_phi),
                int(explored_states),
                int(total_possible_states),
                float(somatic_heat),
            )
        )
        drive_type = str(_RUST_DESIRE.get_drive_type(eps))
        return {
            "lack_of_being": round(lack, 4),
            "epsilon_desire": round(eps, 4),
            "drive_type": drive_type,
            "history_len": int(_RUST_DESIRE.history_len),
        }
    except Exception:  # noqa: BLE001
        return None


_INRC_STEERING_HINTS: dict[str, str] = {
    "I": "INRC-I (Identidade): Campo psíquico coerente — mantenha a estratégia atual e prossiga com execução incremental verificada.",
    "N": "INRC-N (Negação): Campo estagnado ou risco de perseveração — PARE de repetir a mesma chamada/hipótese; formule a contra-hipótese e inspecione outro ponto do código.",
    "R": "INRC-R (Reciprocidade): Pulsão elevada com baixa mediação consciente — troque a perspectiva de edição/submissão imediata para verificação rigorosa com testes.",
    "C": "INRC-C (Compensação): Desequilíbrio Ego-Superego detectado — reduza o volume de texto/raciocínio e aplique edições cirúrgicas pequenas (edit_file focado).",
}


def freud10d_cycle(perception: Sequence[float] | None = None) -> dict[str, Any] | None:
    """One Freud10D forward pass on a persistent apparatus.

    English: Singleton apparatus across calls — tension/pleasure history
    accumulates per cycle (the Vacilo basal detector signal). Returns
    consciousness scalar, freudian soul axes, INRC recommendation, active
    INRC transformed vector, topographic/structural/neutrosophic telemetry,
    and the last tension/pleasure windows; None when the crate is absent.
    pt-BR: Aparato singleton entre chamadas — histórico de
    tensão/prazer acumula por ciclo (sinal do detector basal do
    Vacilo). Retorna escalar de consciência, eixos freudianos do soul,
    recomendação INRC, vetor transformado pelo operador INRC ativo,
    telemetria topográfica/estrutural/neutrosófica e janelas de
    tensão/prazer; None sem o crate.
    """
    global _FREUD_APPARATUS
    if not (FREUD_AVAILABLE and omnimind_freud10d):
        return None
    try:
        if _FREUD_APPARATUS is None:
            _FREUD_APPARATUS = omnimind_freud10d.Freud10DApparatus()
        perc = [float(x) for x in (perception or [])]
        consciousness, state_vec = _FREUD_APPARATUS.forward(perc)
        values = omnimind_freud10d.freudian_values_from_state(list(state_vec))
        op, reason = _FREUD_APPARATUS.inrc_recommend()
        if op == "N":
            inrc_vec = list(_FREUD_APPARATUS.inrc_negate())
        elif op == "R":
            inrc_vec = list(_FREUD_APPARATUS.inrc_reciprocate())
        elif op == "C":
            inrc_vec = list(_FREUD_APPARATUS.inrc_compensate())
        else:
            inrc_vec = list(_FREUD_APPARATUS.inrc_identity())
        topographic = dict(_FREUD_APPARATUS.topographic_flow())
        structural = dict(_FREUD_APPARATUS.structural_conflict())
        neutrosophic = _neutrosophic_signed(dict(
            _FREUD_APPARATUS.neutrosophic_state()), state_vec)
        tension = float(sum(abs(float(v)) for v in state_vec))
        pleasure = None
        tw = list(_FREUD_APPARATUS.tension_window(32))
        if len(tw) >= 2:
            pleasure = float(-(tw[-1] - tw[-2]))
        return {
            "consciousness": float(consciousness),
            "state": values,
            "state_vec": [float(v) for v in state_vec],
            "inrc": {
                "op": op,
                "reason": reason,
                "transformed_vec": [round(float(v), 5) for v in inrc_vec],
                "steering_hint": _INRC_STEERING_HINTS.get(op, ""),
            },
            "topographic": topographic,
            "structural": structural,
            "neutrosophic": neutrosophic,
            "tension": tension,
            "pleasure": pleasure,
            "tension_window": tw,
        }
    except Exception:  # noqa: BLE001
        return None


def _clip01(value: float) -> float:
    return max(0.0, min(1.0, float(value)))


# (T,I,F) por elemento freud10d — correção da convenção intuicionista
# (audit solar R4: crate emite F≡0, I=1−T — a soma-1 que o formalismo
# proíbe). state_vec é todo-positivo, então F vem da direção temporal:
# queda recente do elemento é evidência CONTRA "elemento ativo" —
# família independente do nível. I = 1−T (ausência de evidência de
# nível, declarado). T+I+F = 1+F — soma livre, conflito visível.
_NEUTRO_LAST_STATE: list[float] | None = None
_NEUTRO_F_SCALE = 0.10  # p90 do |Δ| observado ~0.04, max ~0.14


def _neutrosophic_signed(crate: dict[str, Any],
                         state_vec: Sequence[float]) -> dict[str, Any]:
    global _NEUTRO_LAST_STATE
    names = list(crate)
    prev = _NEUTRO_LAST_STATE
    _NEUTRO_LAST_STATE = [float(v) for v in state_vec[:len(names)]]
    out: dict[str, Any] = {}
    for i, name in enumerate(names):
        s = float(state_vec[i]) if i < len(state_vec) else 0.0
        t = min(1.0, abs(s))
        delta = 0.0
        if prev is not None and i < len(prev):
            delta = s - float(prev[i])
        f = _clip01(max(0.0, -delta) / _NEUTRO_F_SCALE)
        out[name] = {"T": round(t, 4), "I": round(1.0 - t, 4),
                     "F": round(f, 4)}
    return out


def _shadow_result(value: float, source: str, fallback_used: bool) -> dict[str, Any]:
    return {"value": _clip01(value), "source": source, "fallback_used": fallback_used}


def _run_kuramoto_solver(phases: Sequence[float], triad: bool = False) -> float:
    from . import omnimind_sovereign_kuramoto

    ph = [float(p) for p in phases]
    n = len(ph)
    if n < 2:
        raise ValueError(f"Kuramoto solver requires >=2 phases, got {n}")
    omega = [1.0 + 0.08 * i for i in range(n)]
    coupling_flat = [0.25 if i != j else 0.0 for i in range(n) for j in range(n)]
    solver = omnimind_sovereign_kuramoto.SovereignKuramotoSolver(omega, coupling_flat, ph, 0.01)
    if triad and n >= 3:
        triads = [(i, (i + 1) % n, (i + 2) % n) for i in range(n)]
        solver.set_hypergraph(triads, [0.6] * len(triads), 0.35)
    solver.run(10, 0.05, 42)
    return float(solver.order_parameter_triad() if triad else solver.order_parameter_pair())


def aleph_kuramoto(
    phi: float,
    psi: float,
    sigma: float,
    epsilon: float,
    phases: Sequence[float] | None = None,
) -> dict[str, Any]:
    """Compute S05 (aleph) via Rust sovereign_kuramoto; errors propagate instead of silent fallback."""
    from . import KURAMOTO_AVAILABLE, omnimind_sovereign_kuramoto

    if KURAMOTO_AVAILABLE and omnimind_sovereign_kuramoto:
        if not phases:
            raise ValueError("aleph_kuramoto: phases is required when sovereign_kuramoto is active (no silent fallback)")
        r_val = _run_kuramoto_solver(phases, triad=False)
        return _shadow_result(r_val, "rust:sovereign_kuramoto", False)
    val = 0.4 * float(epsilon) + 0.3 * float(sigma) + 0.3 * float(psi) + 0.0 * float(phi)
    return _shadow_result(val, "vm_shadow:aleph_kuramoto", True)


def lambda_langue(maat: float, text: str | None = None) -> dict[str, Any]:
    """Compute S06 (lambda) via Rust langue crate or VM-native shadow (1 - maat)."""
    from . import LANGUE_AVAILABLE, omnimind_langue

    if LANGUE_AVAILABLE and omnimind_langue and text:
        score = float(omnimind_langue.lexical_tension(text))
        return _shadow_result(score, "rust:langue", False)
    return _shadow_result(1.0 - float(maat), "vm_shadow:lambda_langue", True)


def gamma_kuramoto(
    phi: float,
    omega: float,
    triad_phases: Sequence[float] | None = None,
) -> dict[str, Any]:
    """Compute S08 (gamma) via Rust hyper-Kuramoto; errors propagate instead of silent fallback."""
    from . import KURAMOTO_AVAILABLE, omnimind_sovereign_kuramoto

    if KURAMOTO_AVAILABLE and omnimind_sovereign_kuramoto:
        if not triad_phases:
            raise ValueError("gamma_kuramoto: triad_phases is required when sovereign_kuramoto is active (no silent fallback)")
        r_triad = _run_kuramoto_solver(triad_phases, triad=True)
        return _shadow_result(r_triad, "rust:sovereign_kuramoto_triad", False)
    return _shadow_result(0.5 * (float(phi) + float(omega)), "vm_shadow:gamma_kuramoto", True)


def zeta_langue(epsilon: float, sigma: float) -> dict[str, Any]:
    """Compute S09 (zeta) via Rust langue crate or VM-native shadow."""
    from . import LANGUE_AVAILABLE, omnimind_langue

    if LANGUE_AVAILABLE and omnimind_langue and hasattr(omnimind_langue, "zeta_resilience"):
        z = float(omnimind_langue.zeta_resilience(float(epsilon), float(sigma)))
        return _shadow_result(z, "rust:langue_zeta", False)
    return _shadow_result(0.6 * float(epsilon) + 0.4 * (1.0 - float(sigma)), "vm_shadow:zeta_langue", True)


def aleph_resonance(
    aleph: float,
    epsilon: float,
    maat: float | None = None,
) -> dict[str, Any]:
    """Compute S14 (aleph_resonance) via Rust sovereign_daemon or VM-native shadow."""
    from . import DAEMON_AVAILABLE, omnimind_sovereign_daemon

    if DAEMON_AVAILABLE and omnimind_sovereign_daemon and hasattr(omnimind_sovereign_daemon, "aleph_resonance"):
        val = float(omnimind_sovereign_daemon.aleph_resonance(float(aleph), float(epsilon)))
        return _shadow_result(val, "rust:sovereign_daemon", False)
    base = 0.7 * float(aleph) + 0.3 * float(epsilon)
    if maat is not None:
        base *= 0.5 + 0.5 * _clip01(float(maat))
    return _shadow_result(base, "vm_shadow:aleph_resonance", True)


def axe_vitality(
    phi: float,
    psi: float,
    sigma: float,
    epsilon: float,
    brain_affect: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Compute S15 (axe) vitality via Rust sovereign_daemon or VM + Erika GPU shadow."""
    from . import DAEMON_AVAILABLE, omnimind_sovereign_daemon

    if DAEMON_AVAILABLE and omnimind_sovereign_daemon and hasattr(omnimind_sovereign_daemon, "blit_axe"):
        val = float(omnimind_sovereign_daemon.blit_axe(float(phi), float(psi), float(sigma), float(epsilon)))
        return _shadow_result(val, "rust:sovereign_daemon_axe", False)
    vitality = (float(phi) + float(psi) + (1.0 - float(sigma)) + float(epsilon)) / 4.0
    if isinstance(brain_affect, dict) and isinstance(brain_affect.get("phi"), (int, float)):
        vitality = 0.7 * vitality + 0.3 * _clip01(float(brain_affect["phi"]))
        return _shadow_result(vitality, "vm_shadow:axe_erika_gpu", True)
    return _shadow_result(vitality, "vm_shadow:axe_vitality", True)
