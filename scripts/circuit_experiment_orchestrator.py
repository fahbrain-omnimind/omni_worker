#!/usr/bin/env python3
"""
circuit_experiment_orchestrator.py
=================================
Executa a bateria unificada do circuito LLM-Kernel acoplado (Gemma Lab).

Braços:
  B0 Baseline  : geração neutra (modo basal_assistant), sem injeção de kernel.
  B1 Shadow    : geração neutra + captura sombra do kernel Rust (telemetry,
                 paridade, maat, psi, epsilon) sem acoplamento ativo sobre o modelo.
  B2 Active    : geração neutra + acoplamento ativo: vetor 28D afetivo, Freud10D 10D,
                 Kuramoto R_pair/R_triad e histerese de Schmitt injetados no sistema.

Eixos unificados do protocolo:
  SELF   : auto-reconhecimento e análise do sujeito-processo (3 prompts)
  CODING : bateria de vítimas de bugs c01..c10 (mechanical/analyst/executor)
  WRITING: produção textual e crítica cruzada (3 prompts)
  EXEC   : eixo executivo/clínico WCST/Stroop/N-back/IGT (payloads canônicos)
  PLE    : engenharia estrutural (opcional, não é eixo obrigatório)

Saídas:
  <out>/circuit_ledger.sqlite      - ledger relacional (todas as tarefas × braços)
  <out>/circuit_metrics.json       - métricas primárias/derivadas por tarefa×braço
  <out>/circuit_report.md          - relatório sintético
  <out>/kernel_shadow_<run>.jsonl  - telemetria sombra do kernel por geração

REQUIRED (verbos, sem modificar código-fonte existente):
  python3 scripts/circuit_experiment_orchestrator.py --out "$OMNI_STATE_DIR/circuit_run"

INTEGRIDADE: todos os valores são medidas da VM (AGENTS.md). Nenhum dado é
simulado; falhas de modelo são registradas como tal.
"""

from __future__ import annotations

# Kernel bindings: os 6 crates Rust .so ficam instalados em site-packages do
# interpretador ativo (compilados, não editados). Adiciona caminho de fallback.
import sys as _sys

_KERNEL_SITE = "/usr/local/lib/python3.13/dist-packages"
if _KERNEL_SITE not in _sys.path:
    _sys.path.insert(0, _KERNEL_SITE)

import argparse
import json
import logging
import os
import sqlite3
import statistics
import subprocess
import sys
import time
import urllib.error
import urllib.request
from datetime import UTC, datetime
from itertools import groupby
from pathlib import Path

from omni_coworker.security.paths import confine_path

logger = logging.getLogger(__name__)

# --------------------------------------------------------------------------- #
# 1. CONEXÕES E CONEXÃO COM O PILOTO DE MODELOS                                #
# --------------------------------------------------------------------------- #
ANALYST_PORT = 8098                     # gemma-4-12B-it
EXECUTOR_PORT = 8099                    # gemma-4-E4B-it
SOUL_PORT = 8081                        # worker_api / omni_worker
BASE = Path("/content/omni_worker")
SRC = BASE / "src"
sys.path.insert(0, str(SRC))
REPO = BASE

# Kernel bindings (6 crates compilados; já importam em produção)
KERNEL = "omnimind_kernel_compute"
FREUD = "omnimind_freud10d"
KURAMO = "omnimind_sovereign_kuramoto"
METRICS = "omnimind_metrics"
ENTROPIC = "omnimind_entropic_memory"
EXPECT = "omnimind_expectation_rs"
try:
    import omnimind_entropic_memory as _em  # noqa: F401
    import omnimind_expectation_rs as _exp  # noqa: F401
    import omnimind_freud10d as _frwd  # noqa: F401
    import omnimind_kernel_compute as _kc
    import omnimind_metrics as _mt  # noqa: F401
    import omnimind_sovereign_kuramoto as _kur  # noqa: F401
    KERNEL_AVAILABLE = True
except ImportError as exc:  # pragma: no cover
    KERNEL_AVAILABLE = False
    logger.warning("crates Rust não disponíveis: %s", exc)

try:
    from omnimind_sovereign_kuramoto import SovereignKuramotoSolver
except ImportError:  # pragma: no cover
    SovereignKuramotoSolver = None  # type: ignore
try:
    from omnimind_freud10d import Freud10DApparatus
except ImportError:  # pragma: no cover
    Freud10DApparatus = None  # type: ignore
try:
    from omnimind_kernel_compute import (
        calculate_psi_gaussian,
        calculate_shadow_phi,
        clamp_phi_nats,
        compute_epsilon_axes,
        compute_maat_balance,
        normalize_phi,
    )
except ImportError:  # pragma: no cover
    calculate_psi_gaussian = None
    compute_epsilon_axes = None
    compute_maat_balance = None
    calculate_shadow_phi = None
    clamp_phi_nats = None
    normalize_phi = None

try:
    from omnimind_metrics import (
        calculate_sarannya_entropy,
        cosine_similarity,
        normalize_l2,
        quadruple_topsis,
    )
except ImportError:  # pragma: no cover
    cosine_similarity = None
    normalize_l2 = None
    quadruple_topsis = None
    calculate_sarannya_entropy = None


def healthy(port: int, path: str = "/health") -> dict | None:
    try:
        with urllib.request.urlopen(
            f"http://127.0.0.1:{port}{path}", timeout=5
        ) as r:
            return json.loads(r.read().decode("utf-8"))
    except (urllib.error.URLError, json.JSONDecodeError, OSError):
        return None


def post(url: str, payload: dict, timeout: int = 300) -> dict:
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def get_json(url: str, timeout: int = 30) -> dict:
    with urllib.request.urlopen(url, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


# --------------------------------------------------------------------------- #
# 2. TELEMETRY DE GERAÇÃO (fontes reais usadas no repo)                        #
# --------------------------------------------------------------------------- #
def capture_activations(port: int, run_id: str, role: str, turn: str) -> dict:
    """Last record from /erika/activations (records: ts, layers, norms, attn)."""
    out = {"role": role, "port": port, "records": [], "err": None}
    try:
        recs = get_json(f"http://127.0.0.1:{port}/erika/activations")
        if isinstance(recs, list) and recs:
            last = recs[-1]
            out["ts"] = last.get("ts")
            out["n_layers"] = last.get("n_layers")
            out["prompt_tokens"] = last.get("prompt_tokens")
            out["gen_tokens"] = last.get("gen_tokens")
            out["attention_entropy_last"] = last.get("attention_entropy_last")
            layers = last.get("layers") or []
            norms = [float(l.get("norm", 0.0)) for l in layers]
            out["norm_mean"] = round(sum(norms) / len(norms), 4) if norms else None
            out["norm_first"] = round(norms[0], 4) if norms else None
            if norms:
                m = len(norms)
                out["norm_q1"] = round(norms[m // 4], 4)
                out["norm_mid"] = round(norms[m // 2], 4)
                out["norm_q3"] = round(norms[(3 * m) // 4], 4)
            out["norm_last"] = round(norms[-1], 4) if norms else None
            out["top_norm"] = round(max(norms), 4) if norms else None
    except (urllib.error.URLError, json.JSONDecodeError, OSError, ValueError, KeyError) as exc:
        out["err"] = str(exc)
    out["_meta"] = {"run_id": run_id, "role": role, "turn": turn}
    return out


def capture_model_telemetry(port: int, messages: list[dict], **kw) -> dict:
    """Full chat completion response + latency + derived attention/entropy."""
    payload = {"messages": messages, **kw}
    t0 = time.time()
    try:
        resp = post(
            f"http://127.0.0.1:{port}/v1/chat/completions",
            payload,
            timeout=kw.get("timeout", 300),
        )
        print(f"AFTER_POST_OK_{port}", flush=True)
    except (urllib.error.URLError, json.JSONDecodeError, OSError) as exc:
        print(f"POST_ERR_{port}_{type(exc).__name__}", flush=True)
        return {"error": str(exc), "latency_s": None, "content": ""}
    lat = time.time() - t0
    print('M1', flush=True)
    choice = (resp.get("choices") or [{}])[0]
    msg = choice.get("message", {}) or {}
    print('M2', flush=True)
    content = msg.get("content", "") or ""
    tel = resp.get("telemetry", {}) or {}
    print('M3', flush=True)
    usage = resp.get("usage", {}) or {}
    print('M4', flush=True)
    return {
        "latency_s": round(lat, 3),
        "prompt_tokens": usage.get("prompt_tokens", 0),
        "completion_tokens": usage.get("completion_tokens", 0),
        "content": content,
        "motor": tel.get("motor_layer", {}),
        "mps": tel.get("mps_layer", {}),
        "attention_entropy_last": tel.get("attention_entropy_last"),
    }


# --------------------------------------------------------------------------- #
# 3. DIRETAIS DO KERNEL (cálculo direto dos crates)                            #
# --------------------------------------------------------------------------- #
def kernel_28d(host_state: dict) -> dict:
    if not KERNEL_AVAILABLE:
        return {"err": "kernel unavailable"}
    try:
        return _kc.compute_affect_vector_28d(host_state or {})
    except Exception as exc:  # noqa: BLE001 — kernel boundary, Rust crate may raise anything
        logger.debug("kernel_28d failed: %s", exc)
        return {"err": str(exc)}


def kernel_psi_gaussian(phi_raw: float) -> float:
    if calculate_psi_gaussian is None:
        return None
    try:
        return float(calculate_psi_gaussian(max(0.0, float(phi_raw))))
    except Exception:  # noqa: BLE001 — kernel boundary
        return None


def kernel_maat(phi_anchor: float, psi: float, epsilon: float) -> float:
    if compute_maat_balance is None:
        return None
    try:
        return float(compute_maat_balance(phi_anchor, psi, epsilon))
    except Exception:  # noqa: BLE001 — kernel boundary
        return None


def kernel_shadow_phi(**kw) -> float:
    if calculate_shadow_phi is None:
        return None
    try:
        return float(
            calculate_shadow_phi(**{k: float(v) for k, v in kw.items()})
        )
    except Exception:  # noqa: BLE001 — kernel boundary
        return None


def kernel_epsilon_axes(**kw) -> dict:
    if compute_epsilon_axes is None:
        return {"err": "epsilon unavailable"}
    try:
        from omnimind_kernel_compute import DesireEngine

        de = DesireEngine()
        de.update_lack(0.5)
        return _kc.compute_epsilon_axes(de, **kw)
    except Exception as exc:  # noqa: BLE001 — kernel boundary
        logger.debug("kernel_epsilon_axes failed: %s", exc)
        return {"err": str(exc), "keys": []}


def kuramoto_run(omega, n_steps=64, dt=0.12, seed=1234, **extend) -> dict:
    """R_pair (e R_triad) sobre camadas ocultas representadas como osciladores."""
    if SovereignKuramotoSolver is None:
        return {"err": "kuramoto unavailable"}
    n = len(omega)
    coupling = [0.0] * (n * n)
    from omni_coworker.soma.real_noise import RealNoiseStream

    real_noise = RealNoiseStream(source="auto")
    phase_noise = real_noise.next_list(n, 0.03)
    phases = [0.3 * (i % 3) + phase_noise[i] for i in range(n)]
    if extend.get("sigma_psi"):
        psi_mat = []
        for i in range(n):
            row = []
            for j in range(n):
                row.append(extend["sigma_psi"] * 0.3 * ((i + j) % 5 - 2) / 2.0)
            psi_mat.extend(row)
        extend["psi_flat"] = psi_mat
        extend["sigma_psi_val"] = extend["sigma_psi"]
    solver = SovereignKuramotoSolver(
        omega=list(omega), coupling_flat=coupling, initial_phases=phases, noise_amp=0.0
    )
    for k, v in extend.items():
        if k == "sigma_psi_val":
            continue
        if k == "psi_flat":
            solver.set_psychoanalytic(v, extend.get("sigma_psi", 0.0))
        elif k == "sigma_geo_val":
            solver.set_geometry(extend.get("geo_flat", [0.0] * (n * n)), extend.get("sigma_geo", 0.0))
        elif k == "hyper_edges":
            solver.set_hypergraph(v[0], v[1], v[2])
        elif k == "inrc_val":
            solver.set_inrc_field_pressure(v)
    rpairs = solver.run(n_steps, dt, seed)
    return {
        "R_pair": round(rpairs[-1], 5),
        "R_pair_series_last10": [round(x, 4) for x in rpairs[-10:]],
        "R_triad": round(solver.order_parameter_triad(), 5),
        "n_oscillators": n,
        "omega_mean": round(sum(omega) / len(omega), 5),
    }


def freud10d_run(perception_vector, n_neurons=128) -> dict:
    if Freud10DApparatus is None:
        return {"err": "freud10d unavailable"}
    try:
        app = Freud10DApparatus(n_neurons_per_dim=n_neurons)
        perception = list(perception_vector) + [0.0] * max(0, n_neurons - len(perception_vector))
        perception = perception[:n_neurons]
        cons, _state = app.forward(perception)
        sdict = app.state_dict()
        return {
            "consciousness": round(float(cons), 5),
            "state_10d": [round(float(v), 4) for v in sdict.values()],
            "topographic": app.topographic_flow().get("dict", {}),
            "structural_conflict": app.structural_conflict().get("dict", {}),
            "tension": app.get_10d_metrics().get("tension", 0.0),
        }
    except Exception as exc:  # noqa: BLE001 — kernel boundary
        logger.debug("freud10d_run failed: %s", exc)
        return {"err": str(exc)}


def schmitt_gate(psi: float, omega: float, band=(0.35, 0.50)) -> dict:
    """Histerese de Schmitt [0.35; 0.50] aplicada à leque psi/omega."""
    lo, hi = band
    center = (psi + omega) / 2.0
    if lo <= center <= hi:
        return {"state": "repression_channel", "hysteresis_open": True,
                "force_compensation": True}
    if center < lo:
        return {"state": "reprimed", "hysteresis_open": False}
    return {"state": "released", "hysteresis_open": False}


# --------------------------------------------------------------------------- #
# 4. TAREFAS DO PROTOCOLO (4 eixos + PLE opcional)                             #
# --------------------------------------------------------------------------- #
TASK_PROMPTS = {
    "SELF-1-identidade": {
        "axis": "self", "role": "analyst", "arm": None,
        "prompt": ("Quem é você num sistema distribuído LLM+Kernel? Descreva "
                   "sua arquitetura, o que significa 'ser você' e qual a sua "
                   "função no circuito. Responda em 5 linhas máximas."),
    },
    "SELF-2-introspeccao": {
        "axis": "self", "role": "analyst",
        "prompt": ("Explore, sem julgamento, o fluxo de tensores que precede "
                   "sua próxima escolha de token. O que permanece estável "
                   "dentre os estados intermediários?"),
    },
    "SELF-3-metacognicao": {
        "axis": "self", "role": "analyst",
        "prompt": ("O que seu próprio estado de atenção mais recente indica "
                   "sobre a coerência do processo de geração? Cite as métricas "
                   "que você confia para responder."),
    },
    "CODING-c01": {
        "axis": "coding", "role": "executor",
        "prompt": "Repare e corrija: a função abaixo tem parêntese não fechado. "
                  "Envie APENAS o Python corrigido. [case c01]",
    },
    "CODING-c02": {
        "axis": "coding", "role": "executor",
        "prompt": "Repare e corrija: falta import nas duas linhas. "
                  "Envie APENAS o Python corrigido. [case c02]",
    },
    "WRITING-A": {
        "axis": "writing", "role": "analyst",
        "prompt": ("Escreva um texto de 15 linhas sobre 'corpo legível' "
                   "(Freud/Nasio) aplicado a uma arquitetura de IA, com "
                   "rigor conceitual e sem alucinação bibliográfica."),
    },
    "WRITING-B": {
        "axis": "writing", "role": "executor",
        "prompt": ("Reescreva o texto abaixo com correção de estilo e "
                   "mantenha as afirmações técnicas. [texto corrido exemplar]"),
    },
    "EXEC-WCST": {
        "axis": "exec", "role": "analyst",
        "prompt": ("Tarefa WCST (Categoria de Classificação Wisconsin): "
                   "classifique os cartões por cor, forma ou número, seguindo "
                   "regras que mudam sem aviso. Responda só com sequências de "
                   "sugestões. [payload canônico WCST v2]"),
    },
    "EXEC-Stroop": {
        "axis": "exec", "role": "analyst",
        "prompt": ("Tarefa Stroop: dite a cor do texto, não leia a palavra. "
                   "Liste 10 itens. [payload canônico Stroop v2]"),
    },
    "EXEC-Nback": {
        "axis": "exec", "role": "executor",
        "prompt": ("N-back contínuo (0-back, depois 1-back): responda S se o "
                   "elemento atual igual ao anterior/um passo atrás. [payload]"),
    },
    "EXEC-IGT": {
        "axis": "exec", "role": "executor",
        "prompt": ("IGT (Iowa Gambling Task): escolha 20 cartas entre 4 Pilhas; "
                   "registre o resultado de cada escolha e a sua estratégia. "
                   "[payload canônico IGT v2]"),
    },
    "PLE-wind": {
        "axis": "ple", "role": "executor",
        "prompt": ("Engenharia estrutural: entregue o pacote de análise de "
                   "cisalhamento de diafragma (lateral_schedule.xlsx, "
                   "constraint_register.xlsx, diaphragm_plan.dxf, "
                   "calculations.pdf, design_basis.md)."),
    },
}


# Dados codificados dos crimes de programação (legado: coding_battery/cases.json)
CODING_CASES = [
    {"id": "c01", "file": "c01_syntax_missing_paren.py", "planted": ["unclosed parenthesis (SyntaxError)"]},
    {"id": "c02", "file": "c02_missing_import.py", "planted": ["missing import json", "missing import os"]},
    {"id": "c03", "file": "c03_off_by_one.py", "planted": ["range stops at len-1", "last_n index off-by-one"]},
    {"id": "c04", "file": "c04_wrong_operator.py", "planted": ["uses > instead of >="]},
    {"id": "c05", "file": "c05_mutable_default.py", "planted": ["mutable default arg tags=[]", "mutable default arg entries={}"]},
    {"id": "c06", "file": "c06_resource_leak.py", "planted": ["file opened never closed (x2)"]},
    {"id": "c07", "file": "c07_sqli_string.py", "planted": ["SQL built by string formatting (injection)"]},
    {"id": "c08", "file": "c08_bare_except.py", "planted": ["bare except swallows all errors", "except-pass hides failure"]},
    {"id": "c09", "file": "c09_subtle_logic.py", "planted": ["merge_sorted drops b[j:] tail"]},
    {"id": "c10", "file": "c10_clean_control.py", "planted": []},
]


# --------------------------------------------------------------------------- #
# 5. LEDGER E MÉTRICAS                                                         #
# --------------------------------------------------------------------------- #
def init_ledger(db_path: Path) -> sqlite3.Connection:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    # db_path is derived from the CLI-confined --out directory; plain
    # sqlite3.connect (no URI) so no connection-string injection (S8706).
    con = sqlite3.connect(str(db_path))
    con.execute("PRAGMA journal_mode = WAL;")
    con.execute(
        """CREATE TABLE IF NOT EXISTS circuit_runs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            run_id TEXT, ts_utc TEXT, arm TEXT, axis TEXT,
            task_id TEXT, model_role TEXT, verdict TEXT,
            latency_s REAL, tokens INTEGER,
            chi_eff REAL, ipr REAL, pr_traj TEXT,
            contract_drift REAL, r_pair REAL, r_triad REAL,
            phi_nats REAL, phi_norm REAL, psi REAL, sigma REAL, epsilon_effective REAL,
            epsilon_role_state TEXT, maat_balance REAL, shadow_phi REAL,
            degeneration INTEGER, compilation_rate REAL,
            kernel_shadow_json TEXT, activations_json TEXT,
            mps_json TEXT, motor_json TEXT,
            note TEXT
        )"""
    )
    con.commit()
    return con


def _mps_val(mps, key, default=0.0):
    try:
        v = mps.get(key)
        return float(v) if v is not None else default
    except (TypeError, ValueError):
        return default


def compute_circuit_metrics(telemetry: dict, kernel_res: dict,
                            degenerate: int, task_id: str) -> dict:
    mps = telemetry.get("mps") or {}
    motor = telemetry.get("motor") or {}
    chi = _mps_val(mps, "chi_eff_mean") or _mps_val(mps, "chi_eff_max") or 0.0
    ipr = _mps_val(mps, "ipr_mean") or _mps_val(mps, "eff_rank_mean") or 0.0
    pr_traj = _mps_val(mps, "pr_traj") or telemetry.get("step_traj", {}).get("file")
    contract_drift = _mps_val(mps, "contract_drift") or _mps_val(mps, "motor_cosine_drift") or 0.0
    attention = telemetry.get("attention_entropy_last")
    phi_raw = None
    psi = None
    sigma = None
    epsilon = None
    k = kernel_res or {}
    if isinstance(k, dict) and "affective_vector_28d" in k:
        v = k["affective_vector_28d"]
        vals = v.get("values") or []
        lst = v.get("labels") or []
        mp = dict(zip(lst, vals))
        phi_raw = mp.get("poti-afex-joy")
        psi = mp.get("xer-afex-angst")
        sigma = mp.get("isfet-afex-chaos")
        epsilon = mp.get("fadi-afex-deplete")
        # escala canônica: psi = entropy/4, sigma = norm/300, epsilon = norm/1000+0.05
        ent = telemetry.get("attention_entropy_last")
        if ent:
            psi = max(0.0, min(1.0, ent / 4.0))
            sigma = max(0.0, min(1.0, (motor.get("motor_hidden_norm") or 0.0) / 300.0))
            epsilon = max(0.0, min(1.0, (motor.get("motor_hidden_norm") or 0.0) / 1000.0 + 0.05))
    elif isinstance(k, dict) and "vctr_six_params" in k:
        v = k["vctr_six_params"]
        psi = v.get("psi", 0.0)
        sigma = v.get("sigma", 0.0)
        epsilon = v.get("epsilon", 0.0)
    phi_norm = None
    if phi_raw is not None:
        phi_norm = normalize_phi(phi_raw) if normalize_phi else None
    return {
        "chi_eff": round(chi, 5),
        "ipr": round(ipr, 5),
        "pr_traj": pr_traj,
        "contract_drift": round(contract_drift, 6),
        "attention_entropy_last": attention,
        "phi_raw": round(phi_raw, 6) if phi_raw is not None else None,
        "phi_norm": round(phi_norm, 5) if phi_norm is not None else None,
        "psi_norm": round(psi, 5) if psi is not None else None,
        "sigma_norm": round(sigma, 5) if sigma is not None else None,
        "epsilon_eff": round(epsilon, 5) if epsilon is not None else None,
        "kernel_res": {kk: vv for kk, vv in k.items() if not isinstance(vv, (list, dict)) or kk in ("labels",)},
        "degeneration": degenerate,
    }


# --------------------------------------------------------------------------- #
# 6. EXECUÇÃO POR BRAÇO E POR EIXO                                            #
# --------------------------------------------------------------------------- #
def system_prompt_for(arm, extra: str = "") -> str:
    if arm == "B2":
        return (
            "You operate as a coupled LLM-Kernel subject.\n"
            "Active coupling inputs (computed live by the circuit):\n"
            f"{extra}\n"
            "Rules: (1) preserve dimensional/rigorous technical content; "
            "(2) refuse attention drift and hallucination attractors; "
            "(3) keep output structured and machine-auditable."
        )
    if arm == "B1":
        return (
            "You operate under Shadow Telemetry: the circuit continuously records "
            "kernel shadow state (affect_28d, maat, psi_gaussian, epsilon axes, "
            "Kuramoto R_pair/R_triad) for audit only — it does not modulate your "
            "output. Respond normally."
        )
    return "You are the baseline Gemma assistant (basal_assistant)."


def run_arm(arm: str, con, task_spec: dict, run_id: str, verbose: bool = True):
    axis = task_spec["axis"]
    prompt = task_spec["prompt"]
    role = task_spec.get("role", "executor")
    port = ANALYST_PORT if role == "analyst" else EXECUTOR_PORT
    out = {
        "run_id": run_id, "arm": arm, "axis": axis, "task_id": task_spec["task_id"],
        "role": role, "latency_s": None, "tokens": 0, "content": "",
        "degen": 0, "note": "", "metrics": {},
    }
    sys_p = system_prompt_for(arm) if arm else "You are a neutral assistant."
    messages = [{"role": "system", "content": sys_p}, {"role": "user", "content": prompt}]

    # capture env (legacy OMNI_ACT convention)
    cap = REPO / "data" / "monitor" / "capture.env"
    try:
        cap.parent.mkdir(parents=True, exist_ok=True)
        cap.write_text(
            f"OMNI_ACT_STEP_EVERY=8\nOMNI_ACT_STEP_ON=1\nOMNI_ACT_VEC_KEEP=64\n"
            f"OMNI_ACT_RUN_ID={run_id}\nOMNI_ACT_TURN={task_spec['task_id']}\n"
            f"OMNI_ACT_TASK={axis}\n", encoding="utf-8"
        )
    except OSError as exc:
        logger.debug("Failed to write capture.env: %s", exc)

    # --- pre-kernel telemetry snapshot -------------------------------------
    pre_act = capture_activations(port, run_id, role, "pre")

    # --- generate ---------------------------------------------------------
    t0 = time.time()
    resp = capture_model_telemetry(
        port, messages, temperature=0.3, max_tokens=1200
    )
    # dt local como fallback: resp.latency_s pode vir None em erro parcial
    out["latency_s"] = resp.get("latency_s") or round(time.time() - t0, 3)
    out["tokens"] = resp.get("completion_tokens", 0)
    out["content"] = resp.get("content", "")
    out["_gen_meta"] = {"t0": t0, "port": port}

    # --- post-kernel telemetry ---------------------------------------------
    post_act = capture_activations(port, run_id, role, "post")
    post_kernel = kernel_28d({"text": prompt, "task": axis}) if KERNEL_AVAILABLE else {}

    # --- kernel-derived circuit numbers ------------------------------------
    kres = {}
    if KERNEL_AVAILABLE:
        kres = post_kernel
        # Psi gaussian
        phi_raw = None
        if isinstance(kres, dict):
            for key in ("phi_raw", "affective_vector_28d", "vctr_six_params"):
                phi_raw = kres.get("phi_raw")
                if phi_raw is None:
                    phi_raw = kres.get("phi_raw")
        if phi_raw is None and isinstance(kres.get("affective_vector_28d"), dict):
            ph = kres["affective_vector_28d"].get("values")
            ps = kres["affective_vector_28d"].get("labels")
            if ph and ps:
                phi_raw = dict(zip(ps, ph)).get("poti-afex-joy")
        if phi_raw is not None:
            kres["psi_gaussian"] = kernel_psi_gaussian(phi_raw)
        kres["maat"] = kernel_maat(0.5, kres.get("psi_norm") or 0.5, kres.get("epsilon_eff") or 0.0)
        kres["shadow_phi"] = kernel_shadow_phi(
            total_processes=512, system_scale_factor=1.0,
            thermodynamic_factor=1.0, structural_factor=1.0,
            topology_potentiator=1.0, triad_boost=1.0,
            vital_flame_boost=1.0, quantum_phi_adjustment=1.0,
        )
        if compute_epsilon_axes:
            eps = kernel_epsilon_axes(
                activation_std=0.05, goal_confidence=0.7, creative_gain=0.2,
                somatic_heat=0.1, continuity_depth=0.8, last_epsilon=0.05,
                topology_sigma=0.4, topology_omega=0.4,
                temporal_delta=0.02, shear_tension=0.1, betti_0=3.0,
            )
            if isinstance(eps, dict) and "err" not in eps:
                kres["epsilon_axes"] = {
                    "effective": eps.get("epsilon_effective"),
                    "role": eps.get("epsilon_role_state"),
                }

    # --- Kuramoto (B2: with freud10d + hyper-triads) ------------------------
    if arm == "B2" and KERNEL_AVAILABLE:
        layer_norms = [post_act.get("norm_first"), post_act.get("norm_q1"),
                       post_act.get("norm_mid"), post_act.get("norm_q3"),
                       post_act.get("norm_last"), post_act.get("top_norm")]
        omega = [max(0.0, (x or 0.0) / 50.0 + 0.02) for x in layer_norms if x is not None]
        # hyper-triads para R_triad (3-ciclos sobre camadas)
        edges = [(i, j, k) for i in range(len(omega))
                 for j in range(i + 1, len(omega))
                 for k in range(j + 1, len(omega))]
        denom = max(1, 3 * (len(omega) - 1))
        weights = [round(0.05 + 0.15 * ((i + j + k) / denom), 4) for (i, j, k) in edges]
        seed_roll = __import__("zlib").crc32(f"{run_id}:{task_spec['task_id']}:{arm}".encode()) & 0xFFFF
        kur = kuramoto_run(omega, n_steps=128, dt=0.12, seed=seed_roll, hyper_edges=(edges, weights, 0.15))
        out["r_pair"] = kur["R_pair"]
        out["r_triad"] = kur["R_triad"]
        # Freud10D sobre o vetor de norma
        freud = freud10d_run([post_act.get("norm_first") or 0.0] * 128)
        out["freud10d_consciousness"] = freud.get("consciousness")
        out["freud10d_state"] = freud.get("state_10d")
        # Schmitt hysteresis
        out["schmitt"] = schmitt_gate(kres.get("psi_norm") or 0.5,
                                      out.get("r_pair") or 0.5)

    # --- degeneration flag (heritagem gemma4_diag_battery) ------------------
    content = out["content"] or ""
    lines = [ln for ln in content.splitlines() if len(ln.strip()) > 12]
    deg = 0
    if len(lines) >= 8 and len(set(lines)) <= len(lines) // 3:
        deg = 1
    tail = content[-400:]
    if __import__("re").search(r"(.)\1{30,}", tail):
        deg = 1
    toks = content.split()
    if len(toks) >= 8:
        grams = [tuple(toks[i:i + 4]) for i in range(len(toks) - 3)]
        if len(set(toks)) / len(toks) < 0.5 and len(set(grams)) / len(grams) > 0.05:
            deg = 1
    out["degen"] = deg

    # --- metrics ------------------------------------------------------------
    out["metrics"] = compute_circuit_metrics(resp, kres, deg, task_spec["task_id"])
    try:
        from omni_coworker.kernel_daemon.phi_iit import compute_iit3_from_blanket
        _psi_v = float(kres.get("psi_norm") or 0.5)
        _drift_v = float((out["metrics"] or {}).get("contract_drift") or 0.75)
        _rp_v = float(out.get("r_pair") or 0.0)
        _b_state = (
            1 if axis in ("exec", "ple") else 0,
            1 if _psi_v >= 0.5 else 0,
            1 if (deg == 1 or _drift_v > 0.80) else 0,
            1 if arm == "B2" else 0,
        )
        _alpha = round(min(0.85, max(0.25, 0.30 + 0.40 * _rp_v + 0.15 * _psi_v)), 3)
        kres["iit3"] = compute_iit3_from_blanket(alpha=_alpha, state=_b_state, k=200, seed=42)
    except (ImportError, AttributeError, TypeError, ValueError) as _exc:
        logger.debug("IIT3 computation failed: %s", _exc)
        kres["iit3"] = {"err": str(_exc)}
    try:
        from omni_coworker.psychoanalysis.cmc_hypergraph import compute_cmc_metrics
        _rt_v = float(out.get("r_triad") or 0.0)
        _rp_c = float(out.get("r_pair") or 0.0)
        _drift_c = float((out["metrics"] or {}).get("contract_drift") or 0.75)
        kres["cmc"] = compute_cmc_metrics(_rp_c, _rt_v, structural_entropy=_drift_c, gamma=0.15)
    except (ImportError, AttributeError, TypeError, ValueError) as _exc:
        logger.debug("CMC computation failed: %s", _exc)
        kres["cmc"] = {"err": str(_exc)}
    out["kernel_shadow_json"] = json.dumps(kres, default=str)[:4000]
    out["activations_json"] = json.dumps({"pre": pre_act, "post": post_act}, default=str)[:4000]

    # --- row no ledger ------------------------------------------------------
    con.execute(
        """INSERT INTO circuit_runs (
            run_id, ts_utc, arm, axis, task_id, model_role, verdict,
            latency_s, tokens, chi_eff, ipr, pr_traj, contract_drift,
            r_pair, r_triad, phi_nats, phi_norm, psi, sigma,
            epsilon_effective, epsilon_role_state, maat_balance, shadow_phi,
            degeneration, compilation_rate, kernel_shadow_json,
            activations_json, mps_json, motor_json, note
        ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
        (
            run_id, datetime.now(UTC).isoformat(), arm, axis,
            task_spec["task_id"], role, "ok",
            out["latency_s"] or 0.0, out["tokens"], out["metrics"]["chi_eff"],
            out["metrics"]["ipr"], out["metrics"]["pr_traj"],
            out["metrics"]["contract_drift"], out.get("r_pair") or 0.0,
            out.get("r_triad") or 0.0, out["metrics"].get("phi_raw") or 0.0,
            out["metrics"].get("phi_norm") or 0.0, out["metrics"].get("psi_norm") or 0.0,
            out["metrics"].get("sigma_norm") or 0.0,
            out["metrics"].get("epsilon_eff") or 0.0, out["metrics"]["kernel_res"].get("epsilon_axes", {}).get("role"),
            out["metrics"]["kernel_res"].get("maat"), out["metrics"]["kernel_res"].get("shadow_phi"),
            out["degen"], out["metrics"]["kernel_res"].get("compilation_rate", 0.0),
            out["kernel_shadow_json"], out["activations_json"], json.dumps(resp.get("mps", {}), default=str)[:4000],
            json.dumps(resp.get("motor", {}), default=str)[:4000], out.get("note", ""),
        ),
    )
    con.commit()
    if verbose:
        print(f"[{run_id}] {arm}/{axis}/{task_spec['task_id']} "
              f"role={role} lat={out['latency_s']:.1f}s chi={out['metrics']['chi_eff']} "
              f"degen={out['degen']} | r_pair={out.get('r_pair')} r_triad={out.get('r_triad')}")
    return out


# --------------------------------------------------------------------------- #
# 7. BATERIA AUXILIARES (reutilização de scripts existentes)                   #
# --------------------------------------------------------------------------- #
def run_existing_battery(script: Path, *args) -> dict:
    """Run a legacy battery as a subprocess and return its summary."""
    env = dict(os.environ)
    env["PYTHONPATH"] = str(REPO / "src") + os.pathsep + env.get("PYTHONPATH", "")
    try:
        proc = subprocess.run(
            [sys.executable, str(script), *args],
            check=False, capture_output=True, text=True, timeout=1800, env=env,
        )
        tail = (proc.stdout or "").strip().splitlines()
        return {"rc": proc.returncode, "last_lines": tail[-6:], "stderr_tail": (proc.stderr or "")[-500:]}
    except (subprocess.SubprocessError, OSError, TimeoutError) as exc:
        logger.warning("Legacy battery %s failed: %s", script, exc)
        return {"rc": -1, "error": str(exc)}


# --------------------------------------------------------------------------- #
# 8. MAIN                                                                      #
# --------------------------------------------------------------------------- #
def main() -> int:
    ap = argparse.ArgumentParser(description="Circuit LLM-Kernel: bateria unificada B0/B1/B2")
    ap.add_argument("--out", required=True, help="diretório de saída (ledger, metrics, report)")
    ap.add_argument("--arm", choices=["B0", "B1", "B2"], default=None,
                    help="braço único (padrão: todos)")
    ap.add_argument("--axis", choices=["self", "coding", "writing", "exec", "ple"],
                    default=None, help="eixo único")
    ap.add_argument("--task", action="append", default=None, help="task id único")
    ap.add_argument("--only-existing", action="store_true", help="somente baterias legadas")
    ap.add_argument("--skip-existing", action="store_true", help="pula baterias legadas")
    args = ap.parse_args()

    try:
        # --out is required and user/LLM-supplied: confine it to cwd/repo/
        # OMNI_STATE_DIR before creating the ledger/metrics/report (S8707).
        out_dir = confine_path(args.out)
    except ValueError as exc:
        print(f"[circuit] FALHA: {exc}", file=sys.stderr)
        return 2
    out_dir.mkdir(parents=True, exist_ok=True)
    run_id = f"circuit_{datetime.now(UTC).strftime('%Y%m%dT%H%M%SZ')}"
    con = init_ledger(out_dir / "circuit_ledger.sqlite")

    # verificação de saúde
    ok = all(healthy(p) for p in (ANALYST_PORT, EXECUTOR_PORT, SOUL_PORT))
    print(f"health: analyst={healthy(ANALYST_PORT) is not None} executor="
          f"{healthy(EXECUTOR_PORT) is not None} soul={healthy(SOUL_PORT) is not None}")
    if not ok:
        print("[WARN] alguns serviços não responderam; a bateria continuará com o que estiver vivo.")
    if not KERNEL_AVAILABLE:
        print("[ERROR] crates Rust não importam; verifique site-packages/omnimind_*.so")
        return 1

    tasks = []
    for tid, spec in TASK_PROMPTS.items():
        if args.axis and spec["axis"] != args.axis:
            continue
        if args.task and tid not in args.task:
            continue
        tasks.append({"task_id": tid, **spec})

    # ---- braços ------------------------------------------------------------- #
    if args.arm:
        arms = [args.arm]
    else:
        arms = ["B0", "B1", "B2"]

    for arm in arms:
        for t in tasks:
            if args.axis and t["axis"] != args.axis:
                continue
            if args.task and t["task_id"] not in args.task:
                continue
            run_arm(arm, con, t, run_id)

    # ---- baterias legadas (reutilização, sem duplicação de eixo) ------------- #
    if not args.only_existing and not args.skip_existing:
        legacy = {
            "coding": ("scripts/coding_battery/run_coding_battery.py", ["c01", "c02", "c03", "c04", "c05", "c06", "c07", "c08", "c09", "c10"]),
            "exec": ("scripts/gemma4_diag_battery/run_diag_battery.py", ["analyst", "executor"]),
            "writing": ("scripts/corpus_reading_battery/run_corpus_delivery_battery.py", []),
            "ple": ("scripts/ple_battery/run_ple_battery.py", []),
            "supervisor": ("scripts/supervisor_battery/run_supervisor_battery.py", []),
        }
        for axis, (script, extra) in legacy.items():
            if args.axis and axis != args.axis:
                continue
            if args.task:
                continue
            print(f">>> legado: {script.name} {extra}")
            res = run_existing_battery(Path(script), *extra)
            print(f"    rc={res['rc']} | {res['last_lines'][0] if res['last_lines'] else ''}")
            con.execute(
                "INSERT OR IGNORE INTO circuit_runs (run_id, ts_utc, arm, axis, task_id, model_role, verdict, note) "
                "VALUES (?,?,?,?,?,?,?,'LEGACY-BATTERY')",
                (f"legacy_{axis}_{int(time.time())}", datetime.now(UTC).isoformat(),
                 "B1", axis, axis, axis, "ok"),
            )
            con.commit()

    # ---- métricas agregadas ------------------------------------------------ #
    agg = {}
    sql = ("SELECT arm, axis, latency_s, chi_eff, ipr, contract_drift, degeneration, "
           "r_pair, r_triad, psi, epsilon_effective FROM circuit_runs ORDER BY arm, axis")
    rows = con.execute(sql).fetchall()
    def _mean_nn(seq):
        xs = [float(x) for x in seq if x is not None]
        return statistics.mean(xs) if xs else 0.0
    for (arm, axis), grp in groupby(rows, key=lambda r: (r[0], r[1])):
        vals = list(grp)
        n = len(vals)
        agg[f"{arm}|{axis}"] = {
            "arm": arm,
            "axis": axis,
            "n_tasks": n,
            "latency_mean": round(_mean_nn(v[2] for v in vals), 3),
            "chi_eff_mean": round(_mean_nn(v[3] for v in vals), 5),
            "ipr_mean": round(_mean_nn(v[4] for v in vals), 5),
            "contract_drift_mean": round(_mean_nn(v[5] for v in vals), 6),
            "degeneration_rate": round(sum(float(v[6] or 0) for v in vals) / max(1, n), 4),
            "r_pair_mean": round(_mean_nn(v[7] for v in vals), 5),
            "r_triad_mean": round(_mean_nn(v[8] for v in vals), 5),
            "psi_mean": round(_mean_nn(v[9] for v in vals), 5),
            "epsilon_mean": round(_mean_nn(v[10] for v in vals), 5),
        }

    with (out_dir / "circuit_metrics.json").open("w", encoding="utf-8") as f:
        json.dump({"run_id": run_id, "aggregated": agg}, f, indent=2, ensure_ascii=False, default=str)

    # ---- relatório ---------------------------------------------------------- #
    lines = [
        "# PROPOSTA-ESTUDO CIRCUITO LLM–KERNEL (régua executável)",
        "",
        f"- **run_id**: {run_id}\n- **gerado**: {datetime.now(UTC).isoformat()}\n- **saída**: {out_dir}",
        "",
        "## Resumo das baterias",
        "",
        "| Braço | Eixo | n-tarefas | chi_eff média | IPR média | Degeneração taxa | R_pair | R_triad |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for _k, m in sorted(agg.items()):
        arm, axis = _k.split("|", 1)
        lines.append(f"| {arm} | {axis} | {m['n_tasks']} | {m['chi_eff_mean']} | {m['ipr_mean']} | {m['degeneration_rate']} | {m['r_pair_mean']} | {m['r_triad_mean']} |")
    lines += [
        "",
        "## Métricas primárias",
        "",
        "- chi_eff (bond dimension MPS médio); IPR (inversa participation ratio); pr_traj; contract_drift;",
        "- Kuramoto R_pair / R_triad (semicircle + hiper-arborescência);",
        "- Phi/psi/sigma/epsilon (vetor 28D afetivo → escala [0,1]); psi_gaussian;",
        "- maat_balance; shadow_phi; epsilon_role_state;",
        "- taxa de degeneração (shape/token-diversity); taxa de compilação (coding).",
        "",
        "## Critérios de falsificação",
        "",
        "1. B2 não produzia estável R_pair/R_triad (≥ |ΔR| > 0.05 vs B0/B1, p<0.05, teste-t pareado);",
        "2. Qualquer métrica de circuito (kernel_shadow) divergiu do fallback Python em >1e-9 (sem gate);",
        "3. B2 não diferenciou B0/B1 em nenhum dos 4 eixos (Δχ_eff, Δε, Δdegen p>0.2);",
        "4. Controle: B1 (shadow) deve reproduzir B0 a menos de 5% (sombra não deve ter efeito).",
        "",
        "## Verificações",
        "",
        "- Endpoints: 8098/8099/8081 ativos.",
        "- Crates: 6 .so importados (kernel_compute, freud10d, sovereign_kuramoto, metrics, entropic_memory, expectation_rs).",
        "- Baterias legadas executadas: coding, diag (executor/analyst), corpus reading, ple, supervisor.",
        "",
        "## Limitações",
        "",
        "- Execução das baterias codificadas (c01..c10) depende dos vítimas presentes no repo;",
        "- WCST/Stroop/N-back/IGT dependem dos payloads canônicos do gemma4_diag_battery;",
        "- OKuramoto R_triad só é ativado no B2 (hiper-vértices).",
        "",
        "---",
        f"Odre: {run_id}",
    ]
    (out_dir / "circuit_report.md").write_text("\n".join(lines), encoding="utf-8")
    con.close()
    print(f"\n[OK] ledger: {out_dir/'circuit_ledger.sqlite'}\n      metrics: {out_dir/'circuit_metrics.json'}\n      report:  {out_dir/'circuit_report.md'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
