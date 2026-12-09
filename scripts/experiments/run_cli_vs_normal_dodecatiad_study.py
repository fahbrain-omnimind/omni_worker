#!/usr/bin/env python3
"""Unified Topological Dodecatiad Reading: Local CLI Sessions (AGY + Kilo + Devin)
vs Multi-Scenario Normal Conversations Baseline (OpenAssistant/oasst2).

Uses:
  - `tardellirs/colibri-embed-ptbr` (768D) onto the 15 canonical Dodecatiad houses
  - Post-7dac9a3 compiled Rust `omnimind_kernel_compute.symmetric_operator_model_reading`
  - 500x temporal-pairing permutation null per corpus
  - Mann-Whitney U + Cliff's delta comparing CLI ecosystem vs normal conversation flows

Public output contains ZERO raw user/chat text.
"""
from __future__ import annotations

import glob
import json
import logging
import math
import os
import re
import subprocess
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np
import omnimind_kernel_compute as kc
from scipy.stats import mannwhitneyu
from sentence_transformers import SentenceTransformer

logger = logging.getLogger(__name__)

ROOT = Path("/content/omni_worker")
OUT_PUBLIC = ROOT / "docs" / "results" / "cli_vs_normal_dodecatiad_study_20261206.json"
OUT_PRIVATE = ROOT / "data" / "cli_vs_normal_dodecatiad_trace_20261206.json"
EMBED_MODEL = os.getenv("OMNI_CODE_INDEX_PRECISION_MODEL", "tardellirs/colibri-embed-ptbr")

# Canonical post-7dac9a3 D15 order (D12 i5 canonical + 3 extensions)
HOUSE_NAMES_15 = [
    "phi", "psi", "sigma", "epsilon", "lambda", "ax",
    "c_plit", "aleph", "maat", "omega", "gamma", "zeta",
    "isfet", "rekh", "seshet",
]

HOUSE_ANCHORS_15 = [
    "phi integração consciência informação unificada poder causal identidade",
    "psi memória topologia imaginação forma estrutura percepção representação",
    "sigma lei simbólica linguagem código especificação matemática formal contrato",
    "epsilon furo real entropia negativo lacuna limite somático calor hardware",
    "lambda comunicação ressonância vibração diálogo acoplamento interação feedback",
    "ax ativação desejo impulso operacional execução momento ação",
    "c_plit contradição conflito tensão paradoxo discrepância adversarial",
    "aleph origem bootstrap inicialização presença soberana campo identidade",
    "maat equilíbrio justiça homeostase calibração integridade regulação",
    "omega teleologia objetivo direção convergência síntese marco conclusão",
    "gamma energia metabólica orçamento computacional potência térmica gpu",
    "zeta resiliência antifrágil recuperação backup restauração estabilidade",
    "isfet entropia caos ruído desordem falha decaimento anomalia deriva",
    "rekh conhecimento evidência empírica dataset auditoria medição verificação",
    "seshet arquivo inscrição registro parquet índice repositório log memória",
]


def read_live_vm_chassis() -> dict[str, Any]:
    cpu_load = float(os.getloadavg()[0]) / max(1.0, float(os.cpu_count() or 1))
    mem_used_frac = 0.2
    try:
        meminfo = {}
        for line in Path("/proc/meminfo").read_text().splitlines():
            parts = line.split()
            if len(parts) >= 2:
                meminfo[parts[0].rstrip(":")] = float(parts[1])
        total = meminfo.get("MemTotal", 1.0)
        avail = meminfo.get("MemAvailable", total * 0.5)
        mem_used_frac = max(0.0, min(1.0, 1.0 - avail / total))
    except (OSError, ValueError) as exc:
        logger.debug("Failed to read /proc/meminfo: %s", exc)
    vram_used_frac, temp_c = 0.85, 55.0
    try:
        out = subprocess.check_output(
            ["nvidia-smi", "--query-gpu=memory.used,memory.total,temperature.gpu", "--format=csv,noheader,nounits"],
            text=True,
        ).strip().splitlines()[0]
        u, t, temp = [float(x.strip()) for x in out.split(",")]
        vram_used_frac = u / max(1.0, t)
        temp_c = temp
    except (subprocess.SubprocessError, OSError, ValueError, IndexError) as exc:
        logger.debug("nvidia-smi failed: %s", exc)

    chassis = kc.compute_transcendent_dodecatiad(
        phi_star_nats=6.5,
        cb_pr_traj=4.0,
        cb_chi_eff=10.0,
        cb_svd_entropy=0.55,
        cpu_load_frac=min(1.0, cpu_load),
        mem_used_frac=mem_used_frac,
        vram_used_frac=vram_used_frac,
        temp_celsius=temp_c,
        missing_frac=0.0,
        state_delta_norm=0.05,
    )
    return {
        "cpu_load_frac": round(min(1.0, cpu_load), 4),
        "mem_used_frac": round(mem_used_frac, 4),
        "vram_used_frac": round(vram_used_frac, 4),
        "temp_celsius": temp_c,
        "phi_coupled_nats": round(float(chassis["phi_coupled_nats"]), 5),
        "eta_furo": round(float(chassis["eta_furo"]), 5),
        "d27_vec": chassis["d27_vec"],
    }


def extract_agy_pairs() -> tuple[list[tuple[str, str]], list[tuple[str, str]], dict[str, int]]:
    """Split Antigravity transcripts into real interactive human sessions (>=5 USER_EXPLICIT turns)
    vs delegated single-shot subagent sessions (<5 USER_EXPLICIT turns)."""
    human_pairs: list[tuple[str, str]] = []
    subagent_pairs: list[tuple[str, str]] = []
    meta = {"human_sessions": 0, "subagent_sessions": 0}
    for p in sorted(glob.glob("/root/.gemini/antigravity-cli/brain/*/.system_generated/logs/transcript.jsonl")):
        lines = Path(p).read_text(encoding="utf-8", errors="ignore").splitlines()
        n_user_exp = 0
        sess_pairs: list[tuple[str, str]] = []
        cur_u: str | None = None
        cur_m: list[str] = []
        for line in lines:
            if not line.strip():
                continue
            try:
                obj = json.loads(line)
            except json.JSONDecodeError as exc:
                logger.debug("Failed to parse JSONL line in %s: %s", p, exc)
                continue
            t = obj.get("type")
            s = obj.get("source")
            c = str(obj.get("content") or "").strip()
            if t == "USER_INPUT" and s == "USER_EXPLICIT":
                n_user_exp += 1
                if len(c) >= 12:
                    if cur_u and cur_m:
                        sess_pairs.append((cur_u[:1200], "\n".join(cur_m)[:1200]))
                    cur_u = c
                    cur_m = []
            elif t == "PLANNER_RESPONSE" and c and cur_u is not None:
                cur_m.append(c)
        if cur_u and cur_m:
            sess_pairs.append((cur_u[:1200], "\n".join(cur_m)[:1200]))
        if n_user_exp >= 5:
            meta["human_sessions"] += 1
            human_pairs.extend(sess_pairs)
        else:
            meta["subagent_sessions"] += 1
            subagent_pairs.extend(sess_pairs)
    return human_pairs, subagent_pairs, meta


def _pairs_from_kilo_export(doc: dict[str, Any]) -> list[tuple[str, str]]:
    """Extract (user, assistant) text pairs from native `kilo export <id> --sanitize` JSON."""
    msgs = doc.get("messages") or []
    pairs: list[tuple[str, str]] = []
    cur_u: str | None = None
    cur_a: list[str] = []
    for m in msgs:
        if not isinstance(m, dict):
            continue
        role = str((m.get("info") or {}).get("role") or "")
        parts = m.get("parts") or []
        txts = [
            str(p.get("text") or "").strip()
            for p in parts
            if isinstance(p, dict) and p.get("type") == "text" and str(p.get("text") or "").strip()
        ]
        txt = "\n".join(txts).strip()
        if len(txt) < 12:
            continue
        if role == "user":
            if cur_u and cur_a:
                pairs.append((cur_u[:1200], "\n".join(cur_a)[:1200]))
            cur_u = txt
            cur_a = []
        elif role == "assistant" and cur_u is not None:
            cur_a.append(txt)
    if cur_u and cur_a:
        pairs.append((cur_u[:1200], "\n".join(cur_a)[:1200]))
    return pairs


def extract_kilo_pairs_native(max_m2m_sessions: int = 35) -> tuple[list[tuple[str, str]], list[tuple[str, str]], dict[str, int]]:
    """Use native `kilo session list --all --format json` + `kilo export <id> --sanitize`.

    Separates named interactive human sessions (title does not start with 'New session -')
    from automated M2M `kilo run` sessions.
    """
    human_pairs: list[tuple[str, str]] = []
    m2m_pairs: list[tuple[str, str]] = []
    meta = {"human_sessions": 0, "m2m_sessions_total": 0, "m2m_sessions_exported": 0}
    try:
        raw = subprocess.check_output(
            ["kilo", "session", "list", "--all", "--format", "json"],
            text=True,
            stderr=subprocess.DEVNULL,
            timeout=20,
        )
        sessions = json.loads(raw)
    except (subprocess.SubprocessError, json.JSONDecodeError, OSError) as exc:
        logger.debug("Failed to list kilo sessions: %s", exc)
        return human_pairs, m2m_pairs, meta

    named = [s for s in sessions if not str(s.get("title") or "").startswith("New session -")]
    auto = [s for s in sessions if str(s.get("title") or "").startswith("New session -")]
    meta["m2m_sessions_total"] = len(auto)

    for s in named:
        sid = s.get("id")
        if not sid:
            continue
        try:
            exp = json.loads(
                subprocess.check_output(
                    ["kilo", "export", sid, "--sanitize"],
                    text=True,
                    stderr=subprocess.DEVNULL,
                    timeout=20,
                )
            )
            ps = _pairs_from_kilo_export(exp)
            if ps:
                meta["human_sessions"] += 1
                human_pairs.extend(ps)
        except (subprocess.SubprocessError, json.JSONDecodeError, OSError) as exc:
            logger.debug("Failed to export kilo session %s: %s", sid, exc)
            continue

    for s in auto[:max_m2m_sessions]:
        sid = s.get("id")
        if not sid:
            continue
        try:
            exp = json.loads(
                subprocess.check_output(
                    ["kilo", "export", sid, "--sanitize"],
                    text=True,
                    stderr=subprocess.DEVNULL,
                    timeout=20,
                )
            )
            ps = _pairs_from_kilo_export(exp)
            if ps:
                meta["m2m_sessions_exported"] += 1
                m2m_pairs.extend(ps)
        except (subprocess.SubprocessError, json.JSONDecodeError, OSError) as exc:
            logger.debug("Failed to export kilo session %s: %s", sid, exc)
            continue

    return human_pairs, m2m_pairs, meta


def extract_devin_pairs() -> list[tuple[str, str]]:
    """Extract (user, assistant) pairs from ~/.local/share/devin/cli/transcripts/*.json."""
    pairs: list[tuple[str, str]] = []
    for p in sorted(glob.glob("/root/.local/share/devin/cli/transcripts/*.json")):
        try:
            with open(p, encoding="utf-8") as fh:
                d = json.load(fh)
        except (OSError, json.JSONDecodeError) as exc:
            logger.debug("Failed to read Devin transcript %s: %s", p, exc)
            continue
        steps = d.get("steps") if isinstance(d, dict) else []
        cur_u: str | None = None
        cur_a: list[str] = []
        for st in steps:
            if not isinstance(st, dict):
                continue
            src = str(st.get("source") or st.get("role") or "").lower()
            msg = str(st.get("message") or st.get("content") or "").strip()
            if not msg or len(msg) < 12:
                continue
            if "user" in src:
                if cur_u and cur_a:
                    pairs.append((cur_u[:1200], "\n".join(cur_a)[:1200]))
                cur_u = msg
                cur_a = []
            elif ("agent" in src or "assistant" in src) and cur_u is not None:
                cur_a.append(msg)
        if cur_u and cur_a:
            pairs.append((cur_u[:1200], "\n".join(cur_a)[:1200]))
    return pairs


def _classify_scenario(prompt: str) -> str:
    p = prompt.lower()
    if re.search(r"\b(python|code|sql|function|bug|script|html|css|java|c\+\+|rust|algorithm|código|programa|função)\b", p):
        return "coding_tech"
    if re.search(r"\b(story|poem|write a|essay|song|novel|história|poema|escreva um|conto|crie uma)\b", p):
        return "creative_writing"
    if re.search(r"\b(explain|why|how does|what is|difference between|explique|como funciona|o que é|por que)\b", p):
        return "explanatory_qa"
    return "casual_daily"


def load_oasst2_normal_scenarios(per_scenario: int = 75) -> dict[str, list[tuple[str, str]]]:
    """Download OpenAssistant/oasst2 (PT + EN) and build 4 normal-conversation scenario corpora."""
    from datasets import load_dataset

    ds = load_dataset("OpenAssistant/oasst2", split="train")
    prompts: dict[str, tuple[str, str]] = {}
    for row in ds:
        lang = row.get("lang")
        if lang not in ("pt-BR", "pt", "en"):
            continue
        if row.get("role") == "prompter" and row.get("deleted") is False:
            txt = str(row.get("text") or "").strip()
            if 20 <= len(txt) <= 1500:
                prompts[row["message_id"]] = (txt, lang)

    buckets: dict[str, list[tuple[str, str]]] = {
        "normal_coding_tech": [],
        "normal_explanatory_qa": [],
        "normal_creative_writing": [],
        "normal_casual_daily": [],
    }
    seen_parents: set[str] = set()
    for row in ds:
        if row.get("role") != "assistant" or row.get("deleted") is not False:
            continue
        pid = row.get("parent_id")
        if not pid or pid in seen_parents or pid not in prompts:
            continue
        rank = row.get("rank")
        if rank is not None and rank != 0:
            continue
        ans = str(row.get("text") or "").strip()
        if len(ans) < 30:
            continue
        ptxt, _lang = prompts[pid]
        scen = "normal_" + _classify_scenario(ptxt)
        if len(buckets[scen]) < per_scenario:
            buckets[scen].append((ptxt[:1200], ans[:1200]))
            seen_parents.add(pid)
        if all(len(v) >= per_scenario for v in buckets.values()):
            break
    return buckets


def project_d15(texts: list[str], embedder: SentenceTransformer, anchor_embs: np.ndarray) -> np.ndarray:
    embs = embedder.encode([t[:1000] for t in texts], normalize_embeddings=True, show_progress_bar=False, batch_size=16)
    sims = embs @ anchor_embs.T
    return np.clip((sims + 1.0) * 0.5, 0.0, 1.0).astype(np.float64)


def _shannon_entropy(counter: Counter) -> float:
    tot = sum(counter.values())
    if tot <= 0:
        return 0.0
    return round(-sum((c / tot) * math.log2(c / tot) for c in counter.values() if c > 0), 4)


def evaluate_corpus(
    name: str,
    pairs: list[tuple[str, str]],
    embedder: SentenceTransformer,
    anchor_embs: np.ndarray,
    chassis_d27: list[float],
    n_perm: int = 500,
) -> tuple[dict[str, Any], dict[str, list[float]]]:
    op_d15 = project_d15([p[0] for p in pairs], embedder, anchor_embs)
    mod_d15 = project_d15([p[1] for p in pairs], embedder, anchor_embs)

    co_evol, js_vals, cos_vals, desert_vals = [], [], [], []
    op_dom: Counter[str] = Counter()
    mod_dom: Counter[str] = Counter()

    for i in range(len(pairs)):
        r = kc.symmetric_operator_model_reading(op_d15[i].tolist(), mod_d15[i].tolist(), chassis_d27)
        op_dom[HOUSE_NAMES_15[int(np.argmax(op_d15[i]))]] += 1
        mod_dom[HOUSE_NAMES_15[int(np.argmax(mod_d15[i]))]] += 1
        co_evol.append(float(r["co_evolution_signal"]))
        js_vals.append(float(r["symmetric_discordance_js"]))
        cos_vals.append(float(r["op_model_cosine"]))
        desert_vals.append(float(r["bilateral_desert"]))

    rng = np.random.default_rng(42)
    n = len(pairs)
    null_means = []
    for _ in range(n_perm):
        perm = rng.permutation(n)
        vals = [
            float(kc.symmetric_operator_model_reading(op_d15[i].tolist(), mod_d15[perm[i]].tolist(), chassis_d27)["co_evolution_signal"])
            for i in range(n)
        ]
        null_means.append(float(np.mean(vals)))
    real_mean = float(np.mean(co_evol))
    p_perm = (sum(m >= real_mean for m in null_means) + 1) / (n_perm + 1)

    summary = {
        "corpus": name,
        "n_turns": n,
        "mean_op_model_cosine": round(float(np.mean(cos_vals)), 5),
        "std_op_model_cosine": round(float(np.std(cos_vals)), 5),
        "mean_symmetric_discordance_js": round(float(np.mean(js_vals)), 6),
        "mean_bilateral_desert": round(float(np.mean(desert_vals)), 5),
        "mean_co_evolution_signal": round(real_mean, 5),
        "null_perm_mean": round(float(np.mean(null_means)), 5),
        "null_perm_std": round(float(np.std(null_means)), 5),
        "p_perm_temporal_coupling": round(float(p_perm), 5),
        "temporal_coupling_confirmed": bool(p_perm < 0.05),
        "op_house_entropy_bits": _shannon_entropy(op_dom),
        "model_house_entropy_bits": _shannon_entropy(mod_dom),
        "operator_top_houses": op_dom.most_common(5),
        "model_top_houses": mod_dom.most_common(5),
    }
    raw_metrics = {
        "op_model_cosine": cos_vals,
        "symmetric_discordance_js": js_vals,
        "bilateral_desert": desert_vals,
        "co_evolution_signal": co_evol,
    }
    return summary, raw_metrics


def _cliffs_delta(x: list[float], y: list[float]) -> float:
    ax, ay = np.asarray(x), np.asarray(y)
    gt = np.sum(ax[:, None] > ay[None, :])
    lt = np.sum(ax[:, None] < ay[None, :])
    return round(float((gt - lt) / (len(ax) * len(ay))), 4)


def main() -> None:
    print(f"[study] Loading embedder {EMBED_MODEL} on CPU (preserving GPU VRAM for :8098/:8099/:8081)...", flush=True)
    embedder = SentenceTransformer(EMBED_MODEL, device="cpu")
    anchor_embs = embedder.encode(HOUSE_ANCHORS_15, normalize_embeddings=True, show_progress_bar=False, batch_size=16)
    chassis = read_live_vm_chassis()

    corpora_pairs: dict[str, list[tuple[str, str]]] = {}
    agy_human, agy_subagents, agy_meta = extract_agy_pairs()
    kilo_human, kilo_m2m, kilo_meta = extract_kilo_pairs_native(max_m2m_sessions=35)
    devin_m2m = extract_devin_pairs()
    print(
        f"[study] Extracted turns (native CLI exports): "
        f"Human-AGY={len(agy_human)} ({agy_meta['human_sessions']} sess), "
        f"Human-Kilo={len(kilo_human)} ({kilo_meta['human_sessions']} sess via kilo export --sanitize), "
        f"M2M-Kilo={len(kilo_m2m)} ({kilo_meta['m2m_sessions_exported']}/{kilo_meta['m2m_sessions_total']} sess via kilo export --sanitize), "
        f"M2M-Subagents={len(agy_subagents)}, M2M-Devin={len(devin_m2m)}",
        flush=True,
    )
    if agy_human:
        corpora_pairs["human_agy_interactive"] = agy_human
    if kilo_human:
        corpora_pairs["human_kilo_interactive"] = kilo_human
    if kilo_m2m:
        corpora_pairs["m2m_kilo_delegated"] = kilo_m2m
    if devin_m2m:
        corpora_pairs["m2m_devin_delegated"] = devin_m2m

    oasst_buckets = load_oasst2_normal_scenarios(per_scenario=75)
    for k, v in oasst_buckets.items():
        print(f"[study] OASST2 {k}: {len(v)} pairs", flush=True)
        if v:
            corpora_pairs[k] = v

    summaries: dict[str, Any] = {}
    metrics_keys = ("op_model_cosine", "symmetric_discordance_js", "bilateral_desert", "co_evolution_signal")
    strata: dict[str, dict[str, list[float]]] = {
        "human_agy": {k: [] for k in metrics_keys},
        "human_kilo": {k: [] for k in metrics_keys},
        "human_all_cli": {k: [] for k in metrics_keys},
        "m2m_kilo": {k: [] for k in metrics_keys},
        "normal_oasst2": {k: [] for k in metrics_keys},
    }

    for name, pairs in corpora_pairs.items():
        if len(pairs) < 4:
            continue
        s, m = evaluate_corpus(name, pairs, embedder, anchor_embs, chassis["d27_vec"], n_perm=500)
        summaries[name] = s
        if name == "human_agy_interactive":
            targets = (strata["human_agy"], strata["human_all_cli"])
        elif name == "human_kilo_interactive":
            targets = (strata["human_kilo"], strata["human_all_cli"])
        elif name.startswith("m2m_"):
            targets = (strata["m2m_kilo"],)
        else:
            targets = (strata["normal_oasst2"],)
        for mk, mv in m.items():
            for tgt in targets:
                tgt[mk].extend(mv)
        print(f"  {name}: n={s['n_turns']} co_evol={s['mean_co_evolution_signal']} js={s['mean_symmetric_discordance_js']} desert={s['mean_bilateral_desert']} p_perm={s['p_perm_temporal_coupling']}", flush=True)

    def _compare_pair(name_a: str, name_b: str) -> dict[str, Any]:
        res = {}
        for mk in metrics_keys:
            a, b = strata[name_a][mk], strata[name_b][mk]
            if a and b:
                _u, p_val = mannwhitneyu(a, b, alternative="two-sided")
                res[mk] = {
                    f"{name_a}_n": len(a),
                    f"{name_a}_mean": round(float(np.mean(a)), 6),
                    f"{name_b}_n": len(b),
                    f"{name_b}_mean": round(float(np.mean(b)), 6),
                    "delta_a_minus_b": round(float(np.mean(a) - np.mean(b)), 6),
                    "mwu_p": float(f"{p_val:.3e}"),
                    "cliffs_delta": _cliffs_delta(a, b),
                }
        return res

    comparisons = {
        "human_all_cli_vs_normal_oasst2": _compare_pair("human_all_cli", "normal_oasst2"),
        "human_all_cli_vs_m2m_kilo": _compare_pair("human_all_cli", "m2m_kilo"),
        "human_agy_vs_human_kilo": _compare_pair("human_agy", "human_kilo"),
        "human_kilo_vs_m2m_kilo": _compare_pair("human_kilo", "m2m_kilo"),
        "m2m_kilo_vs_normal_oasst2": _compare_pair("m2m_kilo", "normal_oasst2"),
    }

    out = {
        "generated_utc": datetime.now(UTC).isoformat(),
        "embedder": EMBED_MODEL,
        "rust_module": "omnimind_kernel_compute.symmetric_operator_model_reading (post-7dac9a3 D12 canonical)",
        "n_perm": 500,
        "extraction_method": "Native CLI exports: AGY transcript.jsonl (USER_EXPLICIT>=5) + Kilo `kilo session list --all --format json` & `kilo export <id> --sanitize` (named interactive sessions vs automated M2M `New session -` runs) + OASST2 4 normal scenarios.",
        "agy_session_counts": agy_meta,
        "kilo_session_counts": kilo_meta,
        "live_vm_chassis": {k: v for k, v in chassis.items() if k != "d27_vec"},
        "corpora": summaries,
        "pairwise_mwu": comparisons,
    }
    OUT_PUBLIC.write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    OUT_PRIVATE.write_text(json.dumps({k: len(v["co_evolution_signal"]) for k, v in strata.items()}, indent=2), encoding="utf-8")
    print("SAVED:", OUT_PUBLIC)
    print("PAIRWISE MWU:", json.dumps(comparisons, indent=2))


if __name__ == "__main__":
    main()
