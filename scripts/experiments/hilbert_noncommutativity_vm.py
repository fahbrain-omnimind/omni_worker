"""Experimento VM — não-comutatividade (qualia×imagination / qualia×narrative),
deslocamento do desejo (Δscalar_lack), CKA entre subespaços e admissibilidade.

Réplica do experimento de 2026-12-07 (i5/sovereign_dodecatiad_runtime.sqlite)
com os motores e dados DESTA VM:

Fontes reais:
  - data/shared_workspace.sqlite: kernel.cycle (replay), kernel.transcendent_dodecatiad
    (d15_vec), agency.desire.lack_graph (vector_4d), kernel.freud10d (inrc)
  - data/monitor/integration_loop_cycles.jsonl: stage_states gravados por ciclo
  - data/monitor/cognitive_gate_admissibility.jsonl: ledger do gate S|I

Motores testados (não-invasivo):
  - integration_loop.stages: sensory_input, qualia, narrative, imagination
  - psychology.lack_graph.DimensionalLackGraph via lack_bridge.step_bundle_lack_graph
  - safety.cognitive_gate.evaluate_cognitive_admissibility

Uso: PYTHONPATH=src .venv/bin/python scripts/experiments/hilbert_noncommutativity_vm.py [--n 40]
"""
from __future__ import annotations

import argparse
import json
import sqlite3
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from omni_coworker.integration_loop import stages as st
from omni_coworker.psychology.lack_bridge import step_bundle_lack_graph
from omni_coworker.psychology.lack_graph import DimensionalLackGraph
from omni_coworker.safety.cognitive_gate import evaluate_cognitive_admissibility
from omni_coworker.security.paths import confine_path

DB = Path("data/shared_workspace.sqlite")
MON = Path("data/monitor")
DEFAULT_OUT = "staging/hilbert_experiment_vm"


def _events(topic: str, n: int) -> list[dict]:
    con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    rows = con.execute(
        "SELECT ts, payload_json FROM events WHERE topic=? "
        "ORDER BY ts DESC LIMIT ?", (topic, n)).fetchall()
    return [{"ts": ts, **json.loads(pj)} for ts, pj in reversed(rows)]


def _tv(a: np.ndarray, b: np.ndarray) -> float:
    """L1 normalizado entre embeddings — análogo à variação total do original."""
    return float(np.abs(a - b).sum() / (np.abs(a).sum() + np.abs(b).sum() + 1e-12))


def _cka(X: np.ndarray, Y: np.ndarray) -> tuple[float, dict]:
    """Linear CKA com centralização; declara colunas degeneradas (var=0)."""
    drop_x = int((X.std(0) < 1e-9).sum())
    drop_y = int((Y.std(0) < 1e-9).sum())
    Xc = X[:, X.std(0) >= 1e-9]
    Yc = Y[:, Y.std(0) >= 1e-9]
    info = {"x_cols_dropped_zero_var": drop_x,
            "y_cols_dropped_zero_var": drop_y,
            "x_eff_cols": Xc.shape[1], "y_eff_cols": Yc.shape[1]}
    if Xc.shape[1] == 0 or Yc.shape[1] == 0:
        return 0.0, {**info, "degenerate": True}
    Xc = Xc - Xc.mean(0, keepdims=True)
    Yc = Yc - Yc.mean(0, keepdims=True)
    hsic = float(np.linalg.norm(Xc.T @ Yc, "fro") ** 2)
    nx = float(np.linalg.norm(Xc.T @ Xc, "fro"))
    ny = float(np.linalg.norm(Yc.T @ Yc, "fro"))
    return hsic / (nx * ny + 1e-12), info


def e1_noncommutativity(cycles: list[dict]) -> dict:
    """Troca de ordem qualia↔imagination e qualia↔narrative sobre o mesmo x real."""
    hist: list[np.ndarray] = []
    tv_qi, tv_qn = [], []
    scalar_gap = []
    for p in cycles:
        ctx = {"bundle": p, "history": [h.tolist() for h in hist[-8:]]}
        x = np.asarray(st.sensory_input(ctx).embedding, dtype=float)
        q = np.asarray(st.qualia(ctx, x).embedding, dtype=float)
        im = np.asarray(st.imagination(ctx, x).embedding, dtype=float)
        # ordem A: qualia → imagination | ordem B: imagination → qualia
        e_a = np.asarray(st.imagination(ctx, q).embedding, dtype=float)
        e_b = np.asarray(st.qualia(ctx, im).embedding, dtype=float)
        tv_qi.append(_tv(e_a, e_b))
        # ordem A: qualia → narrative | ordem B: narrative → qualia
        n_a = np.asarray(st.narrative(
            {"bundle": p, "history": []}, q).embedding, dtype=float)
        q_b = np.asarray(st.qualia(
            {"bundle": p, "history": []},
            np.asarray(st.narrative(ctx, x).embedding, dtype=float)).embedding,
            dtype=float)
        tv_qn.append(_tv(n_a, q_b))
        scalar_gap.append(abs(float(np.mean(e_a)) - float(np.mean(e_b))))
        hist.append(x)
    return {
        "tv_qualia_imagination_mean": round(float(np.mean(tv_qi)), 6),
        "tv_qualia_imagination_max": round(float(np.max(tv_qi)), 6),
        "tv_qualia_narrative_mean": round(float(np.mean(tv_qn)), 6),
        "tv_qualia_narrative_max": round(float(np.max(tv_qn)), 6),
        "scalar_gap_mean": round(float(np.mean(scalar_gap)), 6),
        "n": len(tv_qi),
    }


def e2_lack_displacement(cycles: list[dict]) -> dict:
    """|Δscalar_lack| replayando telemetria real num DimensionalLackGraph novo."""
    g = DimensionalLackGraph()
    lacks = []
    deltas = []
    absent_last = {}
    for p in cycles:
        stt, _env = step_bundle_lack_graph(p, graph=g)
        lacks.append(stt.scalar_lack)
        absent_last = {"absent_nuclei": stt.absent_nuclei,
                       "absent_bio_fields": stt.absent_bio_fields}
        if len(lacks) > 1:
            deltas.append(abs(lacks[-1] - lacks[-2]))
    # variância do vector_4d em produção (mesmo período dos eventos lack_graph)
    live = _events("agency.desire.lack_graph", len(cycles) * 3)
    v4 = [r.get("vector_4d") or {} for r in live if r.get("vector_4d")]
    live_std = 0.0
    if v4:
        keys = sorted(v4[0])
        X = np.asarray([[v[k] for k in keys] for v in v4], dtype=float)
        live_std = round(float(X.std(0).max()), 6)
    return {
        "delta_scalar_lack_mean": round(float(np.mean(deltas)), 6) if deltas else 0.0,
        "delta_scalar_lack_max": round(float(np.max(deltas)), 6) if deltas else 0.0,
        "scalar_lack_series_tail": [round(v, 4) for v in lacks[-5:]],
        "lyapunov_last": round(stt.lyapunov_energy, 6),
        "live_vector4d_max_col_std": live_std,
        "degenerate_note": ("vector_4d constante em produção (std=0): "
                            "observables_from_bundle extrai só freud_tension+regime "
                            "do kernel.cycle → núcleos sem bio_telemetry → "
                            "histerese fixa o vetor" if live_std == 0.0 else None),  # NOSONAR - exact zero std sentinel, not a measured-value equality
        **absent_last,
        "n": len(deltas),
    }


def _nearest(rows: list[dict], ts: float, key: str, dim: int) -> list[float] | None:
    best, dt = None, 120.0
    for r in rows:
        if abs(r["ts"] - ts) < dt:
            v = r.get(key)
            if isinstance(v, list) and len(v) == dim:
                best, dt = v, abs(r["ts"] - ts)
    return best


def e3_cka(n: int) -> dict:
    """CKA linear entre subespaços, alinhado por ts (±120s)."""
    dod = _events("kernel.transcendent_dodecatiad", n)
    lack = _events("agency.desire.lack_graph", n)
    # embeddings qualia gravados pelo loop vivo
    loop_rows = []
    for line in (MON / "integration_loop_cycles.jsonl").read_text().splitlines()[-2000:]:
        try:
            r = json.loads(line)
            q = (r.get("stage_states") or {}).get("qualia") or {}
            if isinstance(q.get("embedding"), list):
                loop_rows.append({"ts": r["ts"], "emb": q["embedding"]})
        except (json.JSONDecodeError, KeyError):
            continue
    V4_KEYS = ("corporal", "relacional", "simbolica", "traumatica")
    Xd, Xl, Xloop, used = [], [], [], 0
    for row in lack:
        v4 = row.get("vector_4d") or {}
        lv = [v4.get(k) for k in V4_KEYS]
        d15 = _nearest(dod, row["ts"], "d15_vec", 15)
        le = _nearest(loop_rows, row["ts"], "emb", 64)
        if (d15 and le and len(lv) == 4
                and all(isinstance(v, (int, float)) for v in lv)):
            Xl.append(lv); Xd.append(d15); Xloop.append(le); used += 1
    Xl, Xd, Xloop = np.asarray(Xl), np.asarray(Xd), np.asarray(Xloop)
    c_dl, i_dl = _cka(Xd, Xl)
    c_ll, i_ll = _cka(Xloop, Xl)
    c_dd, i_dd = _cka(Xd, Xloop)
    return {
        "cka_dodecatiad15_vs_lack": round(c_dl, 4),
        "cka_loop_qualia_vs_lack": round(c_ll, 4),
        "cka_dodecatiad15_vs_loop": round(c_dd, 4),
        "cka_info": {"dod_vs_lack": i_dl, "loop_vs_lack": i_ll,
                     "dod_vs_loop": i_dd},
        "n_matched": used,
    }


def e4_admissibility(cycles: list[dict]) -> dict:
    """Ledger do gate S|I + avaliação do último ciclo real."""
    ledger = (MON / "cognitive_gate_admissibility.jsonl")
    recs = [json.loads(l) for l in ledger.read_text().splitlines() if l.strip()]
    vetoed = [r for r in recs if r.get("gate_vetoed_initial")]
    reasons = {}
    for r in vetoed:
        for rr in r.get("gate_reasons") or []:
            k = rr.split("(")[0]
            reasons[k] = reasons.get(k, 0) + 1
    inrc_ops = {}
    for p in cycles:
        op = ((p.get("freud10d") or {}).get("inrc") or {}).get("op")
        if op:
            inrc_ops[op] = inrc_ops.get(op, 0) + 1
    last_eval = evaluate_cognitive_admissibility(
        (cycles[-1] or {}).get("telemetry"), None) if cycles else {}
    return {
        "ledger_n": len(recs),
        "veto_rate": round(len(vetoed) / max(1, len(recs)), 4),
        "top_reasons": dict(sorted(reasons.items(), key=lambda kv: -kv[1])[:5]),
        "inrc_op_distribution": inrc_ops,
        "last_cycle_eval": {k: last_eval.get(k) for k in
                            ("admitted", "veto_plates", "recommended_action")},
        "note": "gate opera sobre telemetria mps/motor de geração, não kernel.cycle",
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=40)
    ap.add_argument("--out", default=DEFAULT_OUT)
    args = ap.parse_args()

    try:
        out = confine_path(Path(args.out), default=DEFAULT_OUT)
    except ValueError as exc:
        print(f"Erro: {exc}", file=sys.stderr)
        sys.exit(2)

    cycles = _events("kernel.cycle", args.n)
    print(f"[E0] {len(cycles)} kernel.cycle reais "
          f"({cycles[0]['ts']:.0f} → {cycles[-1]['ts']:.0f})")
    res = {
        "meta": {"n_cycles": len(cycles),
                 "ts_range": [cycles[0]["ts"], cycles[-1]["ts"]],
                 "source": str(DB)},
        "e1_noncommutativity": e1_noncommutativity(cycles),
        "e2_lack_displacement": e2_lack_displacement(cycles),
        "e3_cka": e3_cka(args.n * 3),
        "e4_admissibility": e4_admissibility(cycles),
    }
    out.mkdir(parents=True, exist_ok=True)
    (out / "hilbert_vm_result.json").write_text(
        json.dumps(res, indent=2, ensure_ascii=False))
    print(json.dumps(res, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
