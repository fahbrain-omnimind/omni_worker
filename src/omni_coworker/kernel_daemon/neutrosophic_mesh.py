"""kernel_daemon.neutrosophic_mesh — (T,I,F) por canal telemétrico.

Orquestração runtime / Runtime orchestration:
    A cada ciclo, após as fontes existirem no bundle (metastability,
    phi_meta, kuramoto, workspace, lack_envelope), derivamos um triplo
    neutrosófico por canal — proposição declarada por canal — e
    publicamos `kernel.neutrosophic_channels`.

Arquitetura / Architecture:
    Audit solar R4 (Neutrosophic Cybersecurity, Jafari/Smarandache/
    Nordo 2026): o espaço é o cubo de produto [0,1]³ — T+I+F NÃO é
    restringido (evidência independente por eixo); F exige fonte
    INDEPENDENTE da fusão (evidência contra a proposição, não o
    complemento de T); I mede evidência faltante (observabilidade),
    não "resto". O triple por elemento do freud10d foi corrigido em
    compute.py (F ← queda temporal); aqui, o nível CANAL.

Princípios teóricos invocados / Theoretical principles:
    Cada linha declara a proposição antes dos eixos — F sem proposição
    é erro de modelagem (livro: "high impact does not prove the
    predicate"). Fontes F independentes documentadas por linha.

pt-BR: matriz neutrosófica 5×3 por canal — proposições declaradas.
"""

from __future__ import annotations

import statistics
from typing import Any

_N_HW = 7        # canais soma de coherence_now (metastability)
_N_BIO = 17      # campos BioNeuroTelemetry do lack_envelope
_DELTA_F = 0.10  # escala F por queda temporal (p90 ~0.04 obs.)


def _num(v: Any) -> float | None:
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        return float(v)
    return None


def _c01(v: float) -> float:
    return max(0.0, min(1.0, v))


def channel_neutrosophic(bundle: dict[str, Any]) -> dict[str, Any]:
    """(T,I,F) por canal. Cada linha: proposition + fontes declaradas.

    None quando nem a evidência de suporte existe (ausência honesta —
    diferente de (0,1,0)).
    """
    mt = bundle.get("metastability") or {}
    pm = bundle.get("phi_meta") or {}
    ws = bundle.get("workspace") or {}
    sk = bundle.get("sovereign_kuramoto") or {}
    le = bundle.get("lack_envelope") or {}
    rows: dict[str, Any] = {}

    # coherence_now — proposição: "a soma está coerente".
    coh = _num(mt.get("coherence_now"))
    if coh is not None:
        n_hw = len(mt.get("channels") or {})
        csoma = mt.get("c_soma") or {}
        # F: pressão independente dos 7 canais do pstdev — latência do
        # ciclo contra o orçamento (não entra em coherence_now).
        f = _num(csoma.get("latency")) or 0.0
        rows["coherence_now"] = {
            "proposition": "hardware pressure channels are coherent",
            "T": round(_c01(coh), 4),
            "I": round(_c01(1.0 - n_hw / _N_HW), 4),
            "F": round(_c01(f), 4),
            "f_source": "c_soma.latency (independent of the 7 pstdev "
                        "channels)",
        }

    # integration — proposição: "os subsistemas estão integrados".
    integ = _num(pm.get("integration_dcor"))
    integ_src = "integration_dcor"
    if integ is None:
        integ = _num(pm.get("integration"))
        integ_src = "integration"
    if integ is not None:
        dc = _num(pm.get("diversity_cont"))
        # I: sinais congelados = não-identificabilidade estrutural.
        ind = 1.0 if dc is None else _c01(1.0 - dc / 0.05)
        # F: carga composta de pressão (família psi/hardware) opõe-se à
        # integração informacional — independente da família MI/dcor.
        f = _num(pm.get("pressure_load")) or 0.0
        rows["integration"] = {
            "proposition": "subsystems are integrated",
            "T": round(_c01(integ), 4),
            "I": round(ind, 4),
            "F": round(_c01(f), 4),
            "t_source": integ_src,
            "f_source": "phi_meta.pressure_load (hardware/PSI family, "
                        "independent of dependence measures)",
        }

    # synergy — proposição: "a malha co-varia (estrutura conjunta)".
    syn = _num(ws.get("synergy_counts"))
    if syn is None:
        syn = _num(ws.get("synergy_proxy"))
    if syn is not None:
        distinct = _num(ws.get("distinct_prefixes")) or 0.0
        degenerate = ws.get("degenerate_channels") or []
        # I: estruturalmente não-identificável (<2 prefixos ou séries
        # sem variação — degenerate marca synergy por construção).
        ind = 1.0 if "synergy" in degenerate else (
            1.0 if distinct < 2 else 0.0)
        # F: sem fonte de magnitude independente (audit solar R4) —
        # indicador estrutural declarado, não grau.
        f = 1.0 if distinct < 2 else 0.0
        rows["synergy"] = {
            "proposition": "the bus mesh co-varies",
            "T": round(_c01(syn), 4),
            "I": round(ind, 4),
            "F": f,
            "f_source": "indicator: distinct_prefixes<2 (structural, "
                        "not a degree — no independent magnitude "
                        "source exists)",
        }

    # kuramoto — proposição: "as fases estão trancadas (sincronia)".
    r = _num(sk.get("kuramoto_r_triad"))
    if r is None:
        r = _num(sk.get("kuramoto_r_pair"))
    if r is not None:
        spread = _num(sk.get("phase_spread"))
        # F: dispersão de fases opõe trancamento — família independente
        # do order parameter r.
        f = _c01((spread or 0.0) / 0.5)
        # I: regime Hopf caótico ou spread desconhecido → ordem
        # trivial (r≈1 por state_vec constante) não-identificável.
        chaotic = (sk.get("hopf_regime") == "chaotic")
        ind = 0.5 if spread is None else (0.5 if chaotic else 0.0)
        rows["kuramoto_r"] = {
            "proposition": "phases are locked (triad synchrony)",
            "T": round(_c01(r), 4),
            "I": ind,
            "F": round(f, 4),
            "f_source": "phase_spread/0.5 (dispersion opposes lock; "
                        "independent of r)",
        }

    # scalar_lack — proposição: "a falta medida é real e consistente".
    sl = _num(le.get("scalar_lack") or (le.get("state") or {})
              .get("scalar_lack"))
    if sl is not None:
        absent = le.get("absent_fields") or []
        v4 = (le.get("vector_4d") or (le.get("state") or {})
              .get("vector_4d") or {})
        # F: discordância entre os 4 eixos — o escalar seria artefato
        # de agregação (Solar R4).
        vals = [float(v) for v in v4.values()
                if isinstance(v, (int, float))]
        f = _c01(statistics.pstdev(vals) / 0.10) if len(vals) >= 2 else 0.0
        rows["scalar_lack"] = {
            "proposition": "measured lack is real and consistent",
            "T": round(_c01(sl), 4),
            "I": round(_c01(len(absent) / _N_BIO), 4),
            "F": round(f, 4),
            "f_source": "pstdev(vector_4d)/0.10 (axis discordance)",
        }

    # proc_self — proposição: "o trabalho da máquina é trabalho do sistema".
    # T=share omni, F=share de processos estranhos (contra-evidência física
    # real — bits queimados fora do sistema), I=share sem cmdline legível
    # (kernel threads/permissão — incerteza, não falsidade).
    pr = bundle.get("proc") or {}
    omni_sh = _num(pr.get("proc_omni_share"))
    if omni_sh is not None:
        rows["proc_self"] = {
            "proposition": "the machine's compute is the system's own",
            "T": round(_c01(omni_sh), 4),
            "I": round(_c01(_num(pr.get("proc_unknown_share")) or 0.0), 4),
            "F": round(_c01(_num(pr.get("proc_foreign_share")) or 0.0), 4),
            "t_source": "process_ledger cpu_share (utime+stime Δ)",
            "f_source": "foreign processes' bit share — physical "
                        "counter-evidence of integration",
        }

    return {
        "channels": rows,
        "n_channels": len(rows),
        "convention": "product cube [0,1]^3 — T+I+F NOT required to "
                      "sum to 1 (Jafari/Smarandache/Nordo 2026); F is "
                      "independent counter-evidence per proposition "
                      "[DERIVADO]",
    }
