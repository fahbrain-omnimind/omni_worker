"""kernel_daemon.metastability — métricas de metastabilidade do worker.

Orquestração runtime / Runtime orchestration:
    A cada ciclo o scheduler chama `cycle(bundle)` que alimenta uma
    janela de coerência entre canais e publica `kernel.metastability`:
    s_meta (dispersão da coerência — regime metastável vs travado),
    m_t (vetor de materialidade), c_soma (custo somático), corroboration
    (identidade multi-fonte) e angst (duração degradada contínua).

Arquitetura / Architecture:
    Port dos candidatos #1-5/#11-12 de OW-AUD-015 (unified metastability
    runtime theory): versões "lite" computáveis sobre o bundle já
    agregado — nenhum sensor novo, O(window) por ciclo, stdlib apenas.
    homeostasis classifica estado; regime detecta transição; este módulo
    mede a *textura* do regime (metastável, travado, corroborado, caro).

Princípios teóricos invocados / Theoretical principles:
    Índice de metastabilidade (Kelso/Tognoli): variância temporal do
    parâmetro de ordem — aqui a coerência instantânea entre canais de
    pressão. Metastabilidade alta = sistema oscilando entre integração
    e segregação (adaptativo); baixa = travado num regime. C_soma:
    custo somático real (energia+temperatura+latência+memória), eco da
    materialidade — o recurso não é abstrato, é pago em joules e °C.

pt-BR: S_meta/M_t/C_soma/corroboração/angst por ciclo — textura do regime.
"""

from __future__ import annotations

import os
import statistics
from typing import Any

WINDOW = 40
_COHERENCE: list[float] = []
_DEGRADED_RUN = 0

# Envelope da máquina: pressão só faz sentido contra a capacidade real
# (40W numa L4=72W é 55% de carga; numa A100=400W é 10%). Env override
# > autodetect por gpu_name > default conservador.
_GPU_ENVELOPES_W_C: list[tuple[str, float, float]] = [
    ("L40S", 350.0, 90.0),
    ("A100", 400.0, 93.0),
    ("H100", 700.0, 92.0),
    ("V100", 300.0, 91.0),
    ("L4", 72.0, 90.0),
    ("T4", 70.0, 90.0),
    ("RTX 4090", 450.0, 90.0),
    ("RTX 3090", 350.0, 93.0),
]
_DEFAULT_TDP_W = 160.0
_DEFAULT_TJMAX_C = 87.0


def _gpu_envelope(soma: dict[str, Any]) -> tuple[float, float, str]:
    """(tdp_w, tjmax_c, source) — OMNI_GPU_TDP_W/OMNI_GPU_TJMAX_C wins."""
    tdp, tj = os.getenv("OMNI_GPU_TDP_W"), os.getenv("OMNI_GPU_TJMAX_C")
    if tdp or tj:
        return (float(tdp or _DEFAULT_TDP_W),
                float(tj or _DEFAULT_TJMAX_C), "env")
    name = str(soma.get("gpu_name") or "").upper()
    for key, tdp_w, tj_c in _GPU_ENVELOPES_W_C:
        if key in name:
            return (tdp_w, tj_c, f"gpu:{key}")
    return (_DEFAULT_TDP_W, _DEFAULT_TJMAX_C, "default")


def _cycle_budget_s() -> float:
    """Cycle latency considered 'expensive' — OMNI_CYCLE_BUDGET_S."""
    return float(os.getenv("OMNI_CYCLE_BUDGET_S", "10.0"))


def _machine_envelope(soma: dict[str, Any]) -> dict[str, Any]:
    """Full-machine capacity envelope: GPU + CPU + RAM + virtualization.

    Pressão só é legível contra a capacidade real: mesma leitura de
    40W/84%VRAM é regime normal numa L4, trivial numa A100, impossível
    num container CPU-only. Env overrides vencem autodetect.
    """
    tdp_w, tj_c, src = _gpu_envelope(soma)
    vram_tot = soma.get("gpu_vram_total_gb")
    if not isinstance(vram_tot, (int, float)) or not vram_tot:
        tier = "cpu"
    elif vram_tot <= 6.0:
        tier = "tier0_edge"
    elif vram_tot <= 16.0:
        tier = "tier1_t4"
    elif vram_tot <= 48.0:
        tier = "tier2_l4"
    else:
        tier = "tier3_datacenter"
    virt = soma.get("virt") or {}
    ncpu = soma.get("cpu_count")
    lpc = soma.get("load_per_core")
    # propriocepção de compute: núcleos livres = capacidade de expandir
    # processamento (threads) sem tocar GPU/RAM — o sistema lê "pesado"
    # mas também precisa ler "tenho núcleo sobrando para escalar".
    load1 = (float(lpc) * float(ncpu)
             if isinstance(lpc, (int, float)) and isinstance(ncpu, (int, float))
             else None)
    expandable = (max(0, int(ncpu) - int(load1 + 0.999999))
                  if load1 is not None else None)
    headroom = (max(0.0, min(1.0, 1.0 - float(lpc)))
                if isinstance(lpc, (int, float)) else None)
    return {
        "gpu_name": soma.get("gpu_name"),
        "gpu_tdp_w": tdp_w,
        "gpu_tjmax_c": tj_c,
        "gpu_vram_total_gb": vram_tot,
        "cpu_threads": soma.get("cpu_count"),
        "cpu_cores": soma.get("cpu_count_physical"),
        "cpu_load_avg": (round(load1, 2) if load1 is not None else None),
        "cpu_load_per_core": soma.get("load_per_core"),
        "cpu_headroom": round(headroom, 4) if headroom is not None else None,
        "cpu_expandable_cores": expandable,
        "ram_total_gb": soma.get("ram_total_gb"),
        "cycle_budget_s": _cycle_budget_s(),
        "machine_tier": tier,
        "virt_container": bool(virt.get("container")),
        "virt_vm": virt.get("vm"),
        "virt_platform": virt.get("platform"),
        "source": src,
    }


def _channel_values(bundle: dict[str, Any]) -> dict[str, float]:
    soma = bundle.get("soma") or {}
    ch: dict[str, float] = {}
    for field, scale in (("psi_io_some", 100.0), ("psi_mem_some", 100.0),
                         ("psi_cpu_some", 100.0), ("cpu_percent", 100.0)):
        v = soma.get(field)
        if isinstance(v, (int, float)):
            ch[field] = max(0.0, min(1.0, float(v) / scale))
    used, total = soma.get("gpu_vram_used_gb"), soma.get("gpu_vram_total_gb")
    if isinstance(used, (int, float)) and isinstance(total, (int, float)) and total:
        # memória *alocada* (modelo residente) — contexto de capacidade,
        # não trabalho. O canal de trabalho real é gpu_util.
        ch["vram_ratio"] = max(0.0, min(1.0, used / total))
    lpc = soma.get("load_per_core")
    if isinstance(lpc, (int, float)):
        # pressão de fila por núcleo — mede saturação de threads melhor
        # que cpu_percent (load>1/core = trabalho enfileirado)
        ch["cpu_load"] = max(0.0, min(1.0, float(lpc)))
    util = soma.get("gpu_util_percent")
    if isinstance(util, (int, float)):
        ch["gpu_util"] = max(0.0, min(1.0, float(util) / 100.0))
    temp = soma.get("gpu_temp_c")
    if isinstance(temp, (int, float)):
        _, tj_c, _ = _gpu_envelope(soma)
        ch["gpu_temp"] = max(0.0, min(1.0, (temp - 30.0) / (tj_c - 30.0)))
    return ch


def _coherence(ch: dict[str, float]) -> float | None:
    """Instantaneous cross-channel coherence: 1 - normalized dispersion."""
    if len(ch) < 3:
        return None
    vals = list(ch.values())
    return max(0.0, min(1.0, 1.0 - 2.0 * statistics.pstdev(vals)))


def _info_channels(bundle: dict[str, Any]) -> dict[str, float]:
    """Informational/mesh channels available *at this pipeline point*
    (metastability runs before kuramoto/ignition/freud10d — those are
    not readable here). coherence_now measures soma dispersion; this
    adds the mesh/feedback/neural side the R4 audit found missing.
    """
    ch: dict[str, float] = {}
    pm = bundle.get("phi_meta") or {}
    v = pm.get("integration_dcor")
    if not isinstance(v, (int, float)) or isinstance(v, bool):
        v = pm.get("integration")
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        ch["phi_integration"] = max(0.0, min(1.0, float(v)))
    v = pm.get("cohesion")
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        ch["phi_cohesion"] = max(0.0, min(1.0, float(v)))
    iit = (bundle.get("phi_iit") or {}).get("phi")
    if isinstance(iit, (int, float)) and not isinstance(iit, bool):
        ch["phi_iit"] = max(0.0, min(1.0, float(iit)))
    des = (bundle.get("desire") or {}).get("intensity")
    if isinstance(des, (int, float)) and not isinstance(des, bool):
        ch["desire_intensity"] = max(0.0, min(1.0, float(des)))
    homeo = (bundle.get("homeostasis") or {}).get("state")
    if isinstance(homeo, str):
        ch["homeo_score"] = {"optimal": 1.0, "good": 0.75,
                             "warning": 0.5, "critical": 0.25,
                             "emergency": 0.0}.get(homeo, 0.5)
    soul = (bundle.get("soul") or {}).get("phi")
    if isinstance(soul, (int, float)) and not isinstance(soul, bool):
        ch["soul_phi"] = max(0.0, min(1.0, float(soul)))
    mt = bundle.get("mesh_topics")
    if isinstance(mt, list):
        ch["mesh_active"] = max(0.0, min(1.0, len(mt) / 28.0))
    # proc soma (process_ledger): textura do ensemble de processos —
    # bits queimados por processos estranhos = contra-evidência física
    # de integração (o integration_level soberano invertido)
    proc = bundle.get("proc") or {}
    fs = proc.get("proc_foreign_share")
    if isinstance(fs, (int, float)) and not isinstance(fs, bool):
        ch["proc_foreign_share"] = max(0.0, min(1.0, float(fs)))
    be = proc.get("proc_bit_entropy")
    if isinstance(be, (int, float)) and not isinstance(be, bool):
        ch["proc_bit_entropy"] = max(0.0, min(1.0, float(be)))
    churn = proc.get("proc_churn_per_min")
    if isinstance(churn, (int, float)) and not isinstance(churn, bool):
        # 60 spawn+exit/min ≈ saturação de perturbação do ensemble
        ch["proc_churn"] = max(0.0, min(1.0, float(churn) / 60.0))
    dev = proc.get("proc_deviation_max")
    if isinstance(dev, (int, float)) and not isinstance(dev, bool):
        # desvio share/basal (EMA por comm): 1× = normal, 8× = saturado
        ch["proc_deviation"] = max(0.0, min(1.0, (float(dev) - 1.0) / 7.0))
    return ch


def _c_soma(soma: dict[str, Any], duration_s: float | None) -> dict[str, float]:
    """Somatic cost index: power+temp+latency+memory pressure, each [0,1]."""
    parts = {}
    tdp_w, tj_c, _ = _gpu_envelope(soma)
    pw = soma.get("gpu_power_w")
    if isinstance(pw, (int, float)):
        parts["power"] = max(0.0, min(1.0, pw / tdp_w))
    tc = soma.get("gpu_temp_c")
    if isinstance(tc, (int, float)):
        parts["temp"] = max(0.0, min(1.0, (tc - 30.0) / (tj_c - 30.0)))
    if isinstance(duration_s, (int, float)):
        parts["latency"] = max(0.0, min(1.0, duration_s / _cycle_budget_s()))
    used, total = soma.get("gpu_vram_used_gb"), soma.get("gpu_vram_total_gb")
    if isinstance(used, (int, float)) and isinstance(total, (int, float)) and total:
        parts["vram"] = max(0.0, min(1.0, used / total))
    parts["c_soma"] = round(sum(parts.values()) / len(parts), 4) if parts else 0.0
    return {k: round(v, 4) for k, v in parts.items()}


def cycle(bundle: dict[str, Any]) -> dict[str, Any]:
    """One metastability step; returns the kernel.metastability payload."""
    global _DEGRADED_RUN
    ch = _channel_values(bundle)
    coh = _coherence(ch)
    if coh is not None:
        _COHERENCE.append(coh)
        del _COHERENCE[:-WINDOW]
    s_meta = statistics.pstdev(_COHERENCE) if len(_COHERENCE) > 2 else None

    stressed = sum(1 for v in ch.values() if v > 0.5)
    corroboration = stressed / len(ch) if ch else 0.0

    info_ch = _info_channels(bundle)
    coh_info = _coherence(info_ch)

    homeo = (bundle.get("homeostasis") or {}).get("state")
    if homeo is None:
        # Telemetria ausente NÃO é saúde: não reseta nem incrementa angst —
        # angústia forçada a zero por canal morto é flatline mascarado.
        degraded = None
    else:
        degraded = homeo not in ("optimal", "good")
        _DEGRADED_RUN = _DEGRADED_RUN + 1 if degraded else 0

    soma = bundle.get("soma") or {}
    pm = bundle.get("phi_meta") or {}
    envelope = _machine_envelope(soma)
    m_t = {
        "pressure_load": pm.get("pressure_load"),
        "cohesion": pm.get("cohesion"),
        "producing": bool(bundle.get("producing")),
        "homeo_state": homeo,
        "compute_headroom": envelope.get("cpu_headroom"),
        "compute_expandable_cores": envelope.get("cpu_expandable_cores"),
    }
    # angst tônico: quantum de excitação circulante (Freud: energia que pode
    # transbordar). NUNCA zera num sistema vivo — basal vital + saturação dos
    # polos como pesos. O contador _DEGRADED_RUN vira um termo, não o todo.
    # Só é None (flatline) quando NÃO há nenhuma telemetria viva.
    run_term = min(1.0, _DEGRADED_RUN / 10.0)
    sat_max = max(ch.values()) if ch else None
    sat_mean = (sum(ch.values()) / len(ch)) if ch else None
    pressure = pm.get("pressure_load")
    if sat_max is None and pressure is None and homeo is None:
        angst_tonic: float | None = None
    else:
        basal = 0.03  # excitação basal — vida sem angústia não existe
        angst_tonic = max(0.0, min(1.0,
            basal
            + 0.45 * (sat_max or 0.0)
            + 0.20 * (sat_mean or 0.0)
            + 0.10 * (float(pressure) if pressure is not None else 0.0)
            + 0.25 * run_term))
    return {
        "s_meta": round(s_meta, 4) if s_meta is not None else None,
        "coherence_now": round(coh, 4) if coh is not None else None,
        "coherence_info": (round(coh_info, 4)
                           if coh_info is not None else None),
        "info_channels": {k: round(v, 4) for k, v in info_ch.items()},
        "m_t": m_t,
        "c_soma": _c_soma(soma, bundle.get("duration_s")),
        "corroboration": round(corroboration, 4),
        "angst": _DEGRADED_RUN,
        "angst_run": _DEGRADED_RUN,
        "angst_tonic": round(angst_tonic, 4) if angst_tonic is not None else None,
        "channels": {k: round(v, 4) for k, v in ch.items()},
        "capacity": envelope,
        "window": len(_COHERENCE),
        "note": "métricas de textura de regime — proxy metastability-lite, "
                "não índice de Kelso",
    }


def _reset() -> None:
    global _DEGRADED_RUN
    _COHERENCE.clear()
    _DEGRADED_RUN = 0
