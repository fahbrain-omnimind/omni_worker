"""kernel_daemon.phi_meta — métrica Φ-meta sobre subsistemas do worker.

Orquestração runtime / Runtime orchestration:
    A cada ciclo o kernel_daemon constrói um SystemState binário —
    elementos = subsistemas observáveis (brains responderam affect?
    activations novas? soma saudável? malha produziu tópicos? loop
    publicou?) — empilha numa janela e computa `kernel.phi_meta`.

Arquitetura / Architecture:
    Port adaptado de src/metacognition/iit_metrics.py (sovereign,
    OW-STU-008a: ADAPTAR → métrica, não módulo). Mantidos: SystemState
    binário, entropia, MI por bipartição, MIP→phi, complexity,
    integration. Cortados: trends/emergence persistence, dataclasses
    de relatório, datetime overhead — phi_meta é um número por ciclo.
    Estados binários derivam do bundle do daemon, não de sensores
    externos — barato e determinístico.

Princípios teóricos invocados / Theoretical principles:
    IIT simplificada: phi = menor perda de informação ao cortar o
    sistema em bipartições (MIP). Elementos são flags de atividade
    real dos subsistemas — phi alto = subsistemas co-variando
    (integrados), phi~0 = independentes.

pt-BR: Φ-meta por ciclo — entropia/MI/MIP sobre flags de subsistemas.
"""

from __future__ import annotations

import math
import statistics
from collections.abc import Sequence
from typing import Any

WINDOW = 40          # estados na janela de análise
_STATES: list[dict[str, bool]] = []

# Padrão bit/Landauer (port de consciousness/machine_bit_standard.py):
# E_Landauer(T) = k_B·T_K·ln2  [J/bit] — custo físico de um bit apagado;
# bit_flow_real = P_real / E_Landauer  [bits/s] — informação que de fato
# percorre a máquina; phi_bit_flow = bit_flow·coesão — fração integrada.
KB = 1.380649e-23
LN2 = math.log(2)
I5_TDP_W, I5_TEMP_C = 45.0, 73.65   # baseline do i5 de referência


def _landauer_j_per_bit(temp_c: float) -> float:
    return KB * (temp_c + 273.15) * LN2


# Canais de pressão → carga composta. Corpus (livro R.10.15): PSI_io é o
# preditor mais forte do estado interno (r=-0,5069, Granger hardware→software);
# potência isolada é N.S. — pressão, não potência, modula a informação
# efetivamente integrada. Pesos refletem essa ordem empírica.
_PRESSURE_W = {"psi_io": 0.30, "gpu_util": 0.20, "vram_ratio": 0.15,
               "psi_mem": 0.15, "psi_cpu": 0.15, "load_core": 0.05}


def _pressure_channels(soma: dict[str, Any]) -> dict[str, float]:
    """Normalize pressure signals to [0,1]; missing channels dropped."""
    ch: dict[str, float] = {}
    for key, field, scale in (
            ("psi_io", "psi_io_some", 100.0),
            ("psi_mem", "psi_mem_some", 100.0),
            ("psi_cpu", "psi_cpu_some", 100.0)):
        v = soma.get(field)
        if isinstance(v, (int, float)):
            ch[key] = max(0.0, min(1.0, float(v) / scale))
    used, total = soma.get("gpu_vram_used_gb"), soma.get("gpu_vram_total_gb")
    if isinstance(used, (int, float)) and isinstance(total, (int, float)) and total:
        # vram_ratio = memória alocada (modelo residente) — peso menor;
        # gpu_util = trabalho real contra a capacidade da máquina.
        ch["vram_ratio"] = max(0.0, min(1.0, float(used) / float(total)))
    util = soma.get("gpu_util_percent")
    if isinstance(util, (int, float)):
        ch["gpu_util"] = max(0.0, min(1.0, float(util) / 100.0))
    load = soma.get("load_per_core")
    if isinstance(load, (int, float)):
        ch["load_core"] = max(0.0, min(1.0, float(load)))
    return ch


def _bit_layer(bundle: dict[str, Any], phi_bits: float, h_sys: float) -> dict[str, Any]:
    """Physical bit layer: Landauer capacity + pressure-modulated effective flow."""
    soma = bundle.get("soma") or {}
    gpu = ((soma.get("gpu") or {}).get("gpus") or [{}])[0]
    power_w = soma.get("gpu_power_w") or gpu.get("power_w") or 0.0
    temp_c = soma.get("gpu_temp_c") or gpu.get("temp_c") or 70.0
    e = _landauer_j_per_bit(temp_c)
    bit_flow = (power_w / e) if e > 0 and power_w > 0 else 0.0
    cohesion = (phi_bits / h_sys) if h_sys > 0 else 0.0
    cohesion = max(0.0, min(1.0, cohesion))
    e_i5 = _landauer_j_per_bit(I5_TEMP_C)
    c_bit_i5 = I5_TDP_W / e_i5
    c_bit_host = (power_w / e) if e > 0 else 0.0
    ch = _pressure_channels(soma)
    wsum = sum(_PRESSURE_W[k] for k in ch) or 1.0
    pressure_load = sum(ch[k] * _PRESSURE_W[k] for k in ch) / wsum
    headroom = 1.0 - pressure_load
    return {
        "e_landauer_j_per_bit": f"{e:.4e}",
        "power_w": power_w,
        "temp_c": temp_c,
        "bit_flow_real_bits_s": f"{bit_flow:.4e}",
        "phi_integrated_bits": phi_bits,
        "cohesion": round(cohesion, 4),
        "phi_bit_flow_rate_bits_s": f"{bit_flow * cohesion:.4e}",
        "vs_i5_ratio": round(c_bit_host / c_bit_i5, 4) if c_bit_i5 else None,
        "pressure_channels": {k: round(v, 4) for k, v in ch.items()},
        "pressure_load": round(pressure_load, 4),
        "pressure_headroom": round(headroom, 4),
        # efetiva = capacidade física × coesão × headroom de pressão —
        # camada que o corpus mostrou acoplada (PSI), não a potência nua.
        "phi_effective_bits_s": f"{bit_flow * cohesion * headroom:.4e}",
    }


def _level(v: float, lo: float, hi: float) -> int:
    """Quantize v into {0,1,2,3} over fixed range [lo,hi]."""
    if hi <= lo:
        return 0
    return max(0, min(3, int((v - lo) / (hi - lo) * 4)))


def _clip01(v: float) -> float:
    return max(0.0, min(1.0, v))


def element_signals_from_bundle(bundle: dict[str, Any]) -> dict[str, float]:
    """Continuous [0,1] element signals — parallel to the quantized
    `elements_from_bundle` (round-4 audit, nemotron proposal 1).

    English: quantized {0..3} elements collapse to 1-2 distinct states
    in a stable regime → joint entropy ~0 → MIP/MI degenerate *by
    construction* (phi_meta ≡ 0 measuring nothing). Continuous signals
    keep differential entropy >0; dependence is measured with distance
    correlation (works at n≥10, no binning).
    Sources mirror the quantized map (R3 audit table).
    """
    models = bundle.get("models") or {}
    affect = bundle.get("affect") or {}
    soma = bundle.get("soma") or {}
    soul = bundle.get("soul") or {}
    homeo = bundle.get("homeostasis") or {}

    def _aff(role: str) -> float:
        a = affect.get(role)
        if not a:
            return 0.0
        n = a.get("n_activations")
        if isinstance(n, (int, float)) and n:
            return _clip01(float(n) / 3.0)
        return 1.0 / 3.0

    n_rec = sum(int(m.get("n_records") or 0) for m in models.values())
    return {
        "activations": _clip01(n_rec / 3.0),
        "affect_analyst": _aff("analyst"),
        "affect_executor": _aff("executor"),
        "soma_ok": _clip01((100.0 - float(soma.get("cpu_percent")
                                          or 100.0)) / 100.0),
        "soul_phi": _clip01(float(soul.get("phi") or 0.0)),
        "homeo_stable": {"optimal": 1.0, "good": 0.67,
                         "warning": 0.33}.get(homeo.get("state"), 0.0),
        "mesh_active": _clip01(len(bundle.get("mesh_topics") or [])
                               / 28.0),
        "extero_coupling": _clip01(len(bundle.get("external_clis") or [])
                                   / 3.0),
    }


_SIGNAL_STATES: list[dict[str, float]] = []


def _dcorr2(x: object, y: object) -> float:
    """Squared distance correlation between two (n, d) arrays.

    English: dCor=0 iff independent; >0 for any dependence (linear or
    not) — the estimator survives quasi-constant regimes that kill
    discrete MI. Requires numpy; n=WINDOW is O(n²)=1600 ops — cheap.
    """
    import numpy as np
    xa, ya = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    n = xa.shape[0]
    if n < 4:
        return 0.0
    a = np.abs(xa[:, None, :] - xa[None, :, :]).sum(axis=-1)
    b = np.abs(ya[:, None, :] - ya[None, :, :]).sum(axis=-1)
    a = a - a.mean(0)[None, :] - a.mean(1)[:, None] + a.mean()
    b = b - b.mean(0)[None, :] - b.mean(1)[:, None] + b.mean()
    dcov2 = (a * b).mean()
    dvx = (a * a).mean()
    dvy = (b * b).mean()
    if dvx <= 0 or dvy <= 0:
        return 0.0
    return max(0.0, dcov2 / math.sqrt(dvx * dvy))


def phi_dcor_detailed(
        sig_states: list[dict[str, float]]
) -> tuple[float, float, list, list]:
    """(phi_dcor, integration_dcor, mip_sides, top3) on continuous
    element signals — same MIP structure as `phi_detailed` but with
    distance correlation as the dependence measure."""
    import numpy as np
    if len(sig_states) < 4:
        return 0.0, 0.0, [], []
    elems = sorted(sig_states[0])
    if len(elems) < 2:
        return 0.0, 0.0, [], []
    x = np.array([[s[e] for e in elems] for s in sig_states])
    n_elems = len(elems)
    pair_dc = [_dcorr2(x[:, [i]], x[:, [j]])
               for i in range(n_elems) for j in range(i + 1, n_elems)]
    integ = sum(pair_dc) / len(pair_dc) if pair_dc else 0.0
    # lados de variância zero carregam zero informação: cortes triviais
    # {constante}|{resto} dariam dcor=0 sempre — o MIP mede o piso de
    # integração entre subconjuntos VIVOS (cada lado com alguma
    # coluna variável). Sem corte vivo → phi=0 honesto.
    var0 = (x.max(axis=0) - x.min(axis=0)) <= 1e-12
    losses = []
    for mask in range(1, 2 ** (n_elems - 1)):
        i1 = [j for j in range(n_elems) if mask & (1 << j)]
        i2 = [j for j in range(n_elems) if not (mask & (1 << j))]
        if var0[i1].all() or var0[i2].all():
            continue
        dc = _dcorr2(x[:, i1], x[:, i2])
        losses.append((dc, sorted(elems[j] for j in i1),
                       sorted(elems[j] for j in i2)))
    if not losses:
        return 0.0, integ, [], []
    losses.sort(key=lambda r: r[0])
    best = losses[0]
    top3 = [{"loss": round(dc, 4), "side_a": a, "side_b": b}
            for dc, a, b in losses[:3]]
    return max(0.0, best[0]), integ, [best[1], best[2]], top3


def elements_from_bundle(bundle: dict[str, Any]) -> dict[str, int]:
    """Multi-level element states {0..3} from the daemon bundle.

    English: elements were binary flags — in a stable regime they were
    almost always ON (2 distinct states per 40-cycle window → entropy
    ~0 → MI/phi degenerate by construction, audit 2026-12-08 r2).
    Quantized levels keep the contract (present = level>0) while
    carrying real variation when it exists. Fixed thresholds only —
    no adaptive scaling (determinism across restarts).
    """
    models = bundle.get("models") or {}
    affect = bundle.get("affect") or {}
    soma = bundle.get("soma") or {}
    soul = bundle.get("soul") or {}
    homeo = bundle.get("homeostasis") or {}

    def _aff(role: str) -> int:
        a = affect.get(role)
        if not a:
            return 0
        n = a.get("n_activations")
        return max(1, min(3, int(n))) if isinstance(n, (int, float)) and n else 1

    n_rec = sum(int(m.get("n_records") or 0) for m in models.values())
    return {
        "activations": min(3, n_rec),
        "affect_analyst": _aff("analyst"),
        "affect_executor": _aff("executor"),
        "soma_ok": _level(100.0 - float(soma.get("cpu_percent") or 100.0),
                          0.0, 100.0),
        "soul_phi": _level(float(soul.get("phi") or 0.0), 0.0, 1.0),
        "homeo_stable": {"optimal": 3, "good": 2, "warning": 1}.get(
            homeo.get("state") or "optimal", 0),
        "mesh_active": min(3, len(bundle.get("mesh_topics") or []) // 8),
        # external agent CLIs (devin/kilo/hermes/...) detected via
        # cli_mesh /proc scan — coupling to agents outside the daemon
        "extero_coupling": min(3, len(bundle.get("external_clis") or [])),
    }


def _entropy(states: list[dict[str, bool]]) -> float:
    if not states:
        return 0.0
    keys = sorted(states[0])
    counts: dict[tuple, int] = {}
    for s in states:
        sig = tuple(s[k] for k in keys)
        counts[sig] = counts.get(sig, 0) + 1
    n = len(states)
    return -sum((c / n) * math.log2(c / n) for c in counts.values())


def _entropy_tuples(sigs: tuple[tuple[bool, ...], ...]) -> float:
    n = len(sigs)
    if n == 0:
        return 0.0
    counts: dict[tuple[bool, ...], int] = {}
    for sig in sigs:
        counts[sig] = counts.get(sig, 0) + 1
    return -sum((c / n) * math.log2(c / n) for c in counts.values())


def _pairwise_mi(series_a: Sequence[int], series_b: Sequence[int]) -> float:
    """Mutual information between two discrete element series (bits).

    The joint entropy must be the entropy of the pair `(a, b)`, not the
    entropy of the whole system vector: using H(system) here undercounts
    pair MI whenever any third element carries entropy.
    """
    pairs = tuple((a, b) for a, b in zip(series_a, series_b))
    if len(pairs) < 2:
        return 0.0
    ha = _entropy_tuples(tuple((a,) for a, _ in pairs))
    hb = _entropy_tuples(tuple((b,) for _, b in pairs))
    hab = _entropy_tuples(pairs)
    return max(0.0, ha + hb - hab)


_MIP_CACHE: dict[tuple[tuple[str, ...], tuple[tuple[bool, ...], ...]], tuple[float, list, list]] = {}
_MIP_CACHE_MAX = 64


def phi_detailed(states: list[dict[str, bool]]) -> tuple[float, list, list]:
    """Φ proxy + explicable partition.

    English: returns (phi_meta, mip_sides, top3_losses). Uses cached
    signature-tuple entropy across bipartitions (O1) with bit-for-bit parity.
    pt-BR: devolve (phi_meta, lados do MIP, top3 perdas) com cache O1.
    """
    if len(states) < 2:
        return 0.0, [], []
    elems = tuple(sorted(states[0]))
    if len(elems) < 2:
        return 0.0, [], []
    sigs = tuple(tuple(s[e] for e in elems) for s in states)
    cache_key = (elems, sigs)
    cached = _MIP_CACHE.get(cache_key)
    if cached is not None:
        return cached[0], [list(cached[1][0]), list(cached[1][1])], [dict(x) for x in cached[2]]

    h_sys = _entropy_tuples(sigs)
    n_elems = len(elems)
    losses = []
    for mask in range(1, 2 ** (n_elems - 1)):
        idx1 = [j for j in range(n_elems) if mask & (1 << j)]
        idx2 = [j for j in range(n_elems) if not (mask & (1 << j))]
        h1 = _entropy_tuples(tuple(tuple(row[j] for j in idx1) for row in sigs))
        h2 = _entropy_tuples(tuple(tuple(row[j] for j in idx2) for row in sigs))
        mi = max(0.0, h1 + h2 - h_sys)
        p1 = sorted(elems[j] for j in idx1)
        p2 = sorted(elems[j] for j in idx2)
        losses.append((h_sys - mi, p1, p2))
    losses.sort(key=lambda r: r[0])
    best = losses[0]
    top3 = [{"loss": round(loss, 4), "side_a": a, "side_b": b}
            for loss, a, b in losses[:3]]
    res = (max(0.0, best[0]), [best[1], best[2]], top3)
    if len(_MIP_CACHE) >= _MIP_CACHE_MAX:
        _MIP_CACHE.clear()
    _MIP_CACHE[cache_key] = res
    return res


def phi(states: list[dict[str, bool]]) -> float:
    """Φ = minimum information loss across bipartitions (MIP)."""
    return phi_detailed(states)[0]


def update(bundle: dict[str, Any]) -> dict[str, Any]:
    """Record this cycle's element state; return phi_meta metrics."""
    elements = elements_from_bundle(bundle)
    _STATES.append(elements)
    del _STATES[:-WINDOW]
    states = _STATES
    h = _entropy(states)
    p, mip_sides, mip_top3 = phi_detailed(states)
    # integration: mean pairwise MI over adjacent element pairs
    elems = sorted(states[0]) if states else []
    if len(elems) > 1:
        series = {e: [s[e] for s in states] for e in elems}
        mis = [_pairwise_mi(series[a], series[b])
               for i, a in enumerate(elems) for b in elems[i + 1:]]
    else:
        mis = [0.0]
    keys = sorted(states[0]) if states else []
    n_distinct = len({tuple(s[k] for k in keys) for s in states}) if keys else 0
    # continuous path (round-4): distance-correlation MIP over [0,1]
    # element signals — survives quasi-constant windows that collapse
    # the quantized path (phi_meta ≡ 0 measuring nothing).
    signals = element_signals_from_bundle(bundle)
    _SIGNAL_STATES.append(signals)
    del _SIGNAL_STATES[:-WINDOW]
    sig_states = _SIGNAL_STATES
    p_dc, integ_dc, mip_sides_dc, mip_top3_dc = phi_dcor_detailed(
        sig_states)
    # max (não média): um único elemento vivo basta para a camada
    # contínua não estar congelada — elementos constantes são legítimos.
    diversity_cont = (max(
        (statistics.pstdev([s[e] for s in sig_states]) for e in signals),
        default=0.0)) if len(sig_states) >= 2 else 0.0
    out = {
        "phi_meta": round(p, 4),
        "complexity": round(h, 4),
        "integration": round(sum(mis) / len(mis), 4) if mis else 0.0,
        "window": len(states),
        "elements": elems,
        "mip_side_a": mip_sides[0] if mip_sides else [],
        "mip_side_b": mip_sides[1] if len(mip_sides) > 1 else [],
        "mip_top3": mip_top3,
        "n_distinct_states": n_distinct,
        "diversity": round(n_distinct / len(states), 4) if states else 0.0,
        # flags brutas + anti-saturação: diversity<0.3 → entropia ~0 →
        # integration/phi degenerados por construção, não por ausência
        # de integração (auditoria 2026-12-08 round-2).
        "element_states": {k: int(v) for k, v in elements.items()},
        "saturation_warning": bool(
            states and (n_distinct / len(states)) < 0.3),
        # continuous layer (round-4): dCor MIP survives regimes where
        # the quantized path is degenerate by construction.
        "element_signals": {k: round(v, 4) for k, v in signals.items()},
        "phi_dcor": round(p_dc, 4),
        "integration_dcor": round(integ_dc, 4),
        "mip_dcor_side_a": mip_sides_dc[0] if mip_sides_dc else [],
        "mip_dcor_side_b": mip_sides_dc[1] if len(mip_sides_dc) > 1 else [],
        "mip_dcor_top3": mip_top3_dc,
        "diversity_cont": round(diversity_cont, 4),
        "scale": "bits over 8 elements {0..3} + dcor [0,1], window 40 [PRX]",
    }
    out.update(_bit_layer(bundle, p, h))
    return out


def _reset() -> None:
    _STATES.clear()
    _SIGNAL_STATES.clear()
