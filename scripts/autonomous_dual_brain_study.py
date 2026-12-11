#!/usr/bin/env python3
"""
autonomous_dual_brain_study.py
==============================
Reproducible 2-hour autonomous dual-brain research session:
- Coordinator: Gemma 4 12B-it (:8098, analyst)
- Worker:      Gemma 4 E4B-it (:8099, executor)
- Telemetry:   /soul/state (:8081), /erika/activations + .npz per-layer hidden states,
               MPS (chi_eff, ipr, pr_traj, contract_drift), Rust kernel (28D, Freud10D,
               calibrated SovereignKuramoto R_pair/R_triad), and PyPhi IIT 3.0.

12B freely coordinates E4B across 4 structured phases (Codebase & Kernel Audit ->
Acervo & Neuro-Engineering Cross -> Free Prioritization & Hypotheses -> Concrete
Proposals & Falsification Criteria). Intervention occurs ONLY on detected loops/stalls.
"""

from __future__ import annotations

import json
import logging
import os
import re
import sqlite3
import sys
import time
import urllib.error
import urllib.request
import zlib
from datetime import UTC, datetime
from pathlib import Path

logger = logging.getLogger(__name__)

_KERNEL_SITE = "/usr/local/lib/python3.13/dist-packages"
if _KERNEL_SITE not in sys.path:
    sys.path.insert(0, _KERNEL_SITE)

REPO = Path("/content/omni_worker")
sys.path.insert(0, str(REPO / "src"))

from omni_coworker.security.paths import private_file, runtime_dir

ANALYST_PORT = 8098
EXECUTOR_PORT = 8099
SOUL_PORT = 8081
META_ENV_PATH = private_file("omni_act_meta.env", runtime_dir("meta"))

from scripts.circuit_experiment_orchestrator import (
    KERNEL_AVAILABLE,
    capture_activations,
    capture_model_telemetry,
    compute_circuit_metrics,
    freud10d_run,
    kernel_28d,
    kernel_epsilon_axes,
    kuramoto_run,
    schmitt_gate,
)

PHASES = [
    {
        "phase": "P1_CODE_KERNEL_AUDIT",
        "goal": (
            "Inspecionem e auditem a própria arquitetura do omni_worker: "
            "kernel_hooks/compute.py, kernel_daemon/{scheduler.py, phi_meta.py, phi_iit.py}, "
            "psychoanalysis/{markov_blanket.py, mesh_464d.py}, integration_loop/stages.py "
            "(expectation -> imagination -> sovereign_logic -> sensory_feedback) e os 6 crates Rust. "
            "Identifiquem gargalos, lacunas reais e prioridades."
        ),
    },
    {
        "phase": "P2_CROSS_ACERVO_NEURO",
        "goal": (
            "Cruzem a arquitetura local com os corpora reais: "
            "(1) /content/acervo_livros + /content/acervo_vetorizado (2.402.192 vetores 384D FAISS, "
            "acervo_hypergraph.sqlite com 610.040 nós / 705.586 arestas); "
            "(2) /content/neuro_system_engineering_mathematics (graph_math/INDEX_matematica.md, "
            "experiments_20261117/{barseq_p2b, bha2_audit, bican_aligned, codex_p2d, henry_obleser, p2_results}, "
            "manuscripts/livro_vfinal.md). Que pontes empíricas e estruturais faltam?"
        ),
    },
    {
        "phase": "P3_FREE_HYPOTHESES",
        "goal": (
            "Decidam livremente suas próprias associações, prioridades e hipóteses testáveis: "
            "como conectar o hipergrafo de 610k nós, a malha 464D, o gate imagination/sovereign_logic, "
            "PyPhi IIT 3.0 e o Kuramoto triádico aos dados neurocientíficos e de código? "
            "O 12B deve delegar tarefas específicas de análise/verificação ao E4B."
        ),
    },
    {
        "phase": "P4_CONCRETE_PROPOSALS",
        "goal": (
            "Sintetizem propostas concretas de evolução de código, experimentos reprodutíveis "
            "e critérios explícitos de falseamento (métricas numéricas, limiares e modos de falha), "
            "criticando e refinando as ideias levantadas nas fases anteriores."
        ),
    },
]


def load_real_context_packet() -> str:
    """Load compact real excerpts from local codebase, acervo, and neuro_system_engineering_mathematics."""
    parts = []
    # 1. Codebase module list
    src_files = sorted(
        str(p.relative_to(REPO / "src/omni_coworker"))
        for p in (REPO / "src/omni_coworker").rglob("*.py")
    )
    parts.append(f"[CODEBASE omni_coworker ({len(src_files)} .py)]: " + ", ".join(src_files[:45]))

    # 2. Neuro System Engineering Mathematics index excerpt
    idx_math = Path("/content/neuro_system_engineering_mathematics/graph_math/INDEX_matematica.md")
    if idx_math.exists():
        txt = idx_math.read_text(encoding="utf-8", errors="ignore")[:1500]
        parts.append("[NEURO_SYSTEM_ENGINEERING graph_math/INDEX_matematica.md]:\n" + txt)

    # 3. Acervo hypergraph summary
    hyp_db = Path("/content/acervo_vetorizado/acervo_hypergraph.sqlite")
    if hyp_db.exists():
        try:
            con = sqlite3.connect(f"file:{hyp_db}?mode=ro", uri=True, timeout=2.0)
            n_nodes = con.execute("SELECT COUNT(*) FROM nodes").fetchone()[0]
            n_edges = con.execute("SELECT COUNT(*) FROM edges").fetchone()[0]
            areas = con.execute(
                "SELECT ref FROM nodes WHERE ntype='area' ORDER BY nid LIMIT 15"
            ).fetchall()
            con.close()
            parts.append(
                f"[ACERVO_HYPERGRAPH]: nodes={n_nodes}, edges={n_edges}, sample_areas={[a[0] for a in areas]}"
            )
        except (sqlite3.Error, OSError) as exc:
            logger.debug("Failed to read acervo hypergraph: %s", exc)
    return "\n\n".join(parts)


def get_soul_state() -> dict:
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{SOUL_PORT}/soul/state", timeout=3) as r:
            return json.loads(r.read().decode("utf-8"))
    except (urllib.error.URLError, json.JSONDecodeError, OSError) as exc:
        logger.debug("Failed to get soul state from port %d: %s", SOUL_PORT, exc)
        return {}


def is_degen_or_loop(text: str, prev_texts: list[str]) -> tuple[int, bool]:
    """Detect token degeneration or repetitive loop across consecutive turns."""
    content = text or ""
    deg = 0
    lines = [ln for ln in content.splitlines() if len(ln.strip()) > 12]
    if len(lines) >= 8 and len(set(lines)) <= len(lines) // 3:
        deg = 1
    if re.search(r"(.)\1{30,}", content[-400:]):
        deg = 1
    toks = content.split()
    if len(toks) >= 8:
        grams = [tuple(toks[i : i + 4]) for i in range(len(toks) - 3)]
        if len(set(toks)) / len(toks) < 0.5 and len(set(grams)) / len(grams) > 0.05:
            deg = 1

    loop = False
    if prev_texts and len(toks) >= 12:
        cur_4 = {tuple(toks[i : i + 4]) for i in range(len(toks) - 3)}
        for pt in prev_texts[-2:]:
            ptoks = pt.split()
            if len(ptoks) >= 12:
                prev_4 = {tuple(ptoks[i : i + 4]) for i in range(len(ptoks) - 3)}
                jaccard = len(cur_4 & prev_4) / max(1, len(cur_4 | prev_4))
                if jaccard > 0.72:
                    loop = True
                    break
    return deg, loop


def init_db(db_path: Path) -> sqlite3.Connection:
    con = sqlite3.connect(str(db_path))
    con.execute(
        """CREATE TABLE IF NOT EXISTS turns (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            run_id TEXT,
            ts_utc TEXT,
            cycle INTEGER,
            phase TEXT,
            role TEXT,
            model_port INTEGER,
            latency_s REAL,
            tokens INTEGER,
            chi_eff REAL,
            ipr REAL,
            pr_traj REAL,
            contract_drift REAL,
            r_pair REAL,
            r_triad REAL,
            phi_norm REAL,
            psi REAL,
            sigma REAL,
            epsilon_effective REAL,
            big_phi_iit3 REAL,
            soul_phi REAL,
            soul_psi REAL,
            soul_sigma REAL,
            soul_epsilon REAL,
            degen_flag INTEGER,
            loop_nudge INTEGER,
            reply_text TEXT,
            kernel_json TEXT
        )"""
    )
    con.commit()
    return con


def run_turn(
    con: sqlite3.Connection,
    jsonl_f,
    run_id: str,
    cycle: int,
    phase: str,
    role: str,
    port: int,
    messages: list[dict],
    prev_replies: list[str],
    loop_nudge: bool,
) -> tuple[str, dict]:
    try:
        META_ENV_PATH.write_text(
            f"OMNI_ACT_RUN_ID={run_id}\n"
            f"OMNI_ACT_TURN=c{cycle}_{phase}_{role}\n"
            f"OMNI_ACT_TASK=autonomous_study_{phase.lower()}\n",
            encoding="utf-8",
        )
    except OSError as exc:
        logger.debug("Failed to write meta env file %s: %s", META_ENV_PATH, exc)

    pre_act = capture_activations(port, run_id, role, f"c{cycle}_pre")
    resp = capture_model_telemetry(port, messages, temperature=0.45, max_tokens=2048)
    post_act = capture_activations(port, run_id, role, f"c{cycle}_post")
    content = resp.get("content") or ""

    # Delta de ativações pré→psó (lacuna reportada pelo audit Solar:
    # pre era capturado e descartado). Campos norm_* compartilhados.
    act_delta = {}
    for k in ("norm_mean", "norm_first", "norm_q1", "norm_mid",
              "norm_q3", "norm_last", "top_norm"):
        a, b = pre_act.get(k), post_act.get(k)
        if isinstance(a, (int, float)) and isinstance(b, (int, float)):
            act_delta[k] = round(float(b) - float(a), 4)

    # Kernel production (28D + calibrated Kuramoto + Freud10D + IIT3)
    kres = kernel_28d({"text": content, "task": phase, "role": role}) if KERNEL_AVAILABLE else {}
    if KERNEL_AVAILABLE and "err" not in kres:
        eps = kernel_epsilon_axes(
            current_phi=float(kres.get("phi_norm") or 0.02),
            somatic_heat=0.1,
            continuity_depth=0.8,
            last_epsilon=0.05,
            topology_sigma=0.4,
            topology_omega=0.4,
            temporal_delta=0.02,
            shear_tension=0.1,
            betti_0=3.0,
        )
        if isinstance(eps, dict) and "err" not in eps:
            kres["epsilon_axes"] = {"effective": eps.get("epsilon_effective")}

    r_pair, r_triad = None, None
    if KERNEL_AVAILABLE:
        layer_norms = [
            post_act.get("norm_first"),
            post_act.get("norm_q1"),
            post_act.get("norm_mid"),
            post_act.get("norm_q3"),
            post_act.get("norm_last"),
            post_act.get("top_norm"),
        ]
        omega = [max(0.0, (x or 0.0) / 50.0 + 0.02) for x in layer_norms if x is not None]
        if len(omega) >= 3:
            edges = [
                (i, j, k)
                for i in range(len(omega))
                for j in range(i + 1, len(omega))
                for k in range(j + 1, len(omega))
            ]
            denom = max(1, 3 * (len(omega) - 1))
            weights = [round(0.05 + 0.15 * ((i + j + k) / denom), 4) for (i, j, k) in edges]
            seed_roll = zlib.crc32(f"{run_id}:c{cycle}:{phase}:{role}".encode()) & 0xFFFF
            kur = kuramoto_run(omega, n_steps=128, dt=0.12, seed=seed_roll, hyper_edges=(edges, weights, 0.15))
            r_pair = kur.get("R_pair")
            r_triad = kur.get("R_triad")
        kres["freud10d"] = freud10d_run([post_act.get("norm_first") or 0.0] * 128)
        kres["schmitt"] = schmitt_gate(kres.get("psi_norm") or 0.5, r_pair or 0.5)
    if act_delta:
        kres["act_delta"] = act_delta

    deg, _ = is_degen_or_loop(content, prev_replies)
    metrics = compute_circuit_metrics(resp, kres, deg, f"{phase}_{role}")

    big_phi_iit3 = None
    try:
        from omni_coworker.kernel_daemon.phi_iit import compute_iit3_cached
        psi_v = float(kres.get("psi_norm") or 0.5)
        drift_v = float(metrics.get("contract_drift") or 0.75)
        b_state = (
            1,
            1 if psi_v >= 0.5 else 0,
            1 if (deg == 1 or drift_v > 0.80) else 0,
            1 if role == "analyst" else 0,
        )
        alpha = round(min(0.85, max(0.25, 0.30 + 0.40 * float(r_pair or 0.0) + 0.15 * psi_v)), 3)
        iit = compute_iit3_cached(alpha=alpha, state=b_state, k=200, seed=42)
        big_phi_iit3 = iit.get("big_phi_iit3")
        kres["iit3"] = iit
    except (ImportError, AttributeError, TypeError, ValueError) as exc:
        logger.debug("IIT3 computation failed: %s", exc)
        kres["iit3_err"] = str(exc)

    soul = get_soul_state()
    ts_utc = datetime.now(UTC).isoformat()

    con.execute(
        """INSERT INTO turns (
            run_id, ts_utc, cycle, phase, role, model_port, latency_s, tokens,
            chi_eff, ipr, pr_traj, contract_drift, r_pair, r_triad,
            phi_norm, psi, sigma, epsilon_effective, big_phi_iit3,
            soul_phi, soul_psi, soul_sigma, soul_epsilon,
            degen_flag, loop_nudge, reply_text, kernel_json
        ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
        (
            run_id,
            ts_utc,
            cycle,
            phase,
            role,
            port,
            resp.get("latency_s"),
            resp.get("completion_tokens", 0),
            metrics.get("chi_eff"),
            metrics.get("ipr"),
            metrics.get("pr_traj"),
            metrics.get("contract_drift"),
            r_pair,
            r_triad,
            kres.get("phi_norm"),
            kres.get("psi_norm"),
            kres.get("sigma_support"),
            (kres.get("epsilon_axes") or {}).get("effective"),
            big_phi_iit3,
            soul.get("phi"),
            soul.get("psi"),
            soul.get("sigma"),
            soul.get("epsilon"),
            deg,
            int(loop_nudge),
            content,
            json.dumps(kres, default=str)[:4000],
        ),
    )
    con.commit()

    rec = {
        "run_id": run_id,
        "ts_utc": ts_utc,
        "cycle": cycle,
        "phase": phase,
        "role": role,
        "latency_s": resp.get("latency_s"),
        "tokens": resp.get("completion_tokens", 0),
        "metrics": metrics,
        "r_pair": r_pair,
        "r_triad": r_triad,
        "big_phi_iit3": big_phi_iit3,
        "soul": {k: soul.get(k) for k in ("phi", "psi", "sigma", "epsilon")},
        "degen": deg,
        "loop_nudge": loop_nudge,
        "thinking_chars": post_act.get("thinking_chars"),
        "act_delta": act_delta,
        "prompt_preview": messages[-1]["content"][:300],
        "reply": content,
    }
    jsonl_f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    jsonl_f.flush()
    print(
        f"[{run_id}] c{cycle:02d} {phase} {role:8s} lat={resp.get('latency_s')}s "
        f"chi={metrics.get('chi_eff')} drift={metrics.get('contract_drift')} "
        f"rp={r_pair} rt={r_triad} iit3={big_phi_iit3} degen={deg}",
        flush=True,
    )
    return content, rec


def main() -> int:
    duration_s = int(os.getenv("OMNI_STUDY_DURATION_S", "7200"))
    out_dir = REPO / "data" / "autonomous_study_20261127"
    out_dir.mkdir(parents=True, exist_ok=True)
    run_id = datetime.now(UTC).strftime("autostudy_%Y%m%dT%H%M%SZ")
    context_packet = load_real_context_packet()

    manifest = {
        "run_id": run_id,
        "duration_s": duration_s,
        "phases": PHASES,
        "analyst_port": ANALYST_PORT,
        "executor_port": EXECUTOR_PORT,
        "soul_port": SOUL_PORT,
        "context_packet_chars": len(context_packet),
    }
    (out_dir / "study_manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False))

    con = init_db(out_dir / "study_telemetry.sqlite")
    jsonl_path = out_dir / "dialogue.jsonl"

    analyst_sys = (
        "Você é o Cérebro Coordenador (Gemma-4-12B-it, Analyst) em uma sessão científica autônoma. "
        "Você coordena o Cérebro Executor (Gemma-4-E4B-it). Analise livremente o próprio código, "
        "o acervo e os dados de neuro_system_engineering_mathematics para priorizar melhorias e "
        "formular hipóteses falseáveis. Delegue sub-tarefas claras ao E4B e sintetize as respostas dele."
    )
    executor_sys = (
        "Você é o Cérebro Executor (Gemma-4-E4B-it, Executor) colaborando com o Coordenador 12B. "
        "Execute as análises técnicas, cruzamentos numéricos/estruturais e críticas solicitadas pelo 12B, "
        "propondo também melhorias concretas e modos de falha."
    )

    t_start = time.time()
    cycle = 0
    last_executor_reply = ""
    prev_analyst_replies: list[str] = []
    prev_executor_replies: list[str] = []
    nudge_next = False

    with jsonl_path.open("a", encoding="utf-8") as jf:
        while (time.time() - t_start) < duration_s:
            phase_obj = PHASES[cycle % len(PHASES)]
            phase = phase_obj["phase"]

            # 12B Analyst turn
            if cycle == 0:
                a_prompt = (
                    f"=== FASE {phase} ===\n{phase_obj['goal']}\n\n"
                    f"Contexto verificado do ambiente:\n{context_packet}\n\n"
                    "Como coordenador (12B), estabeleça seu plano de prioridades e delegue a primeira "
                    "tarefa concreta ao E4B."
                )
            else:
                a_prompt = (
                    f"=== CICLO {cycle} | FASE {phase} ===\nObjetivo da fase: {phase_obj['goal']}\n\n"
                    f"Última resposta do Executor (E4B):\n{last_executor_reply[:2500]}\n\n"
                    + (
                        "[AVISO DE GUARDA: detectada repetição; avance para uma nova associação, "
                        "crítica ou hipótese concreta.]\n\n"
                        if nudge_next
                        else ""
                    )
                    + "Avalie a entrega do E4B, associe novos elementos e delegue a próxima etapa ao E4B."
                )
            nudge_next = False

            a_msgs = [
                {"role": "system", "content": analyst_sys},
                {"role": "user", "content": a_prompt},
            ]
            a_reply, _ = run_turn(
                con, jf, run_id, cycle, phase, "analyst", ANALYST_PORT, a_msgs, prev_analyst_replies, nudge_next
            )
            _, a_loop = is_degen_or_loop(a_reply, prev_analyst_replies)
            prev_analyst_replies.append(a_reply)

            if (time.time() - t_start) >= duration_s:
                break

            # E4B Executor turn
            e_prompt = (
                f"=== CICLO {cycle} | FASE {phase} ===\n"
                f"Diretriz do Coordenador (12B):\n{a_reply[:2800]}\n\n"
                + (
                    f"Contexto de referência:\n{context_packet[:1800]}\n\n"
                    if cycle == 0
                    else ""
                )
                + "Responda diretamente ao 12B com análise técnica, associações e hipóteses verificáveis."
            )
            e_msgs = [
                {"role": "system", "content": executor_sys},
                {"role": "user", "content": e_prompt},
            ]
            e_reply, _ = run_turn(
                con, jf, run_id, cycle, phase, "executor", EXECUTOR_PORT, e_msgs, prev_executor_replies, False
            )
            _, e_loop = is_degen_or_loop(e_reply, prev_executor_replies)
            prev_executor_replies.append(e_reply)
            last_executor_reply = e_reply
            nudge_next = a_loop or e_loop

            cycle += 1

    con.close()
    print(f"[DONE] {run_id} completed {cycle} cycles in {round(time.time() - t_start, 1)}s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
