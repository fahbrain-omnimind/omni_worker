#!/usr/bin/env python3
"""Symmetric Operator <-> Model Dodecatiad Reading via Compiled Rust TranscendentKernel.

Reads real conversation histories:
  1. Live Antigravity session transcript (`transcript.jsonl`) — (USER_INPUT, MODEL_RESPONSE) pairs
  2. Restored 280-turn dialogue SQLite (`basal_vs_modulated_280turns_20261203_instrumented.sqlite`)

Projects BOTH Operator messages and Model responses through the SAME 15D Dodecatiad
ontological basis (`all-MiniLM-L6-v2` semantic similarity to the 15 canonical houses),
couples them to LIVE VM L4 chassis telemetry via Rust `compute_transcendent_dodecatiad`,
and evaluates `symmetric_operator_model_reading` + a 200-permutation temporal-pairing null.

Outputs:
  - Private/local per-turn trace: data/symmetric_chat_dodecatiad_reading_20261206.json
  - Public-safe aggregate summary (ZERO raw user chat text):
    docs/results/symmetric_chat_dodecatiad_reading_summary_20261206.json
"""

from __future__ import annotations

import json
import logging
import os
import sqlite3
import subprocess
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np
import omnimind_kernel_compute as kc
from sentence_transformers import SentenceTransformer

logger = logging.getLogger(__name__)

ROOT = Path("/content/omni_worker")
TRANSCRIPT_PATH = Path("/root/.gemini/antigravity-cli/brain/07ed2e06-f789-4904-bcff-69f16675e358/.system_generated/logs/transcript.jsonl")
SQLITE_280 = ROOT / "data" / "basal_vs_modulated_280turns_20261203_instrumented.sqlite"

HOUSE_NAMES_15 = [
    "phi", "psi", "sigma", "epsilon", "maat", "gamma",
    "omega", "lambda", "ax", "aleph", "c_plit", "zeta",
    "isfet", "rekh", "seshet",
]

HOUSE_ANCHORS_15 = [
    "phi integration consciousness unified information causal power identity foundation",
    "psi memory topology imagination visual form structure perception representation",
    "sigma symbolic law language code specification formal mathematics contract",
    "epsilon real hole entropy negative unknown gap unmodeled limit somatic heat",
    "maat balance justice homeostasis calibration fairness equilibrium integrity",
    "gamma metabolic energy compute budget thermal power hardware efficiency gpu",
    "omega teleology goal direction convergence synthesis milestone completion",
    "lambda communication resonance vibration dialogue coupling interaction feedback",
    "ax activation desire drive operational impulse execution momentum",
    "aleph origin bootstrap initialization sovereign presence identity field",
    "c_plit contradiction conflict tension paradox discrepancy adversarial foil",
    "zeta resilience antifragile recovery backup restore persistence stability",
    "isfet entropy chaos noise disorder failure decay anomaly drift",
    "rekh knowledge empirical evidence dataset audit measurement verification",
    "seshet archive inscription record parquet index repository memory log",
]


def read_live_vm_chassis() -> dict[str, Any]:
    """Read real VM Linux + NVIDIA L4 telemetry into Rust compute_transcendent_dodecatiad."""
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


def extract_live_transcript_pairs(path: Path) -> list[tuple[str, str]]:
    """Extract real (user_message, model_response) pairs from Antigravity transcript.jsonl."""
    if not path.is_file():
        return []
    pairs: list[tuple[str, str]] = []
    cur_user: str | None = None
    cur_model_parts: list[str] = []
    for line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        if not line.strip():
            continue
        try:
            obj = json.loads(line)
        except json.JSONDecodeError as exc:
            logger.debug("Failed to parse JSONL line in %s: %s", path, exc)
            continue
        t = obj.get("type", "")
        src = obj.get("source", "")
        txt = (obj.get("content") or "").strip()
        if t == "USER_INPUT" and src == "USER_EXPLICIT" and txt:
            if cur_user is not None and cur_model_parts:
                pairs.append((cur_user, "\n".join(cur_model_parts)))
            cur_user = txt
            cur_model_parts = []
        elif t == "PLANNER_RESPONSE" and txt and cur_user is not None:
            cur_model_parts.append(txt)
    if cur_user is not None and cur_model_parts:
        pairs.append((cur_user, "\n".join(cur_model_parts)))
    return pairs


def extract_sqlite_280_pairs(path: Path) -> list[tuple[str, str]]:
    """Extract (prompt, response) pairs from restored 280-turn Erika dialogue SQLite."""
    if not path.is_file():
        return []
    con = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    cur = con.cursor()
    tables = [r[0] for r in cur.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()]
    pairs: list[tuple[str, str]] = []
    for tbl in tables:
        cols = [r[1] for r in cur.execute(f"PRAGMA table_info({tbl})").fetchall()]
        p_col = next((c for c in cols if c.lower() in ("prompt", "user_message", "input", "query")), None)
        r_col = next((c for c in cols if c.lower() in ("response", "reply", "output", "assistant_message", "text")), None)
        if p_col and r_col:
            for p_txt, r_txt in cur.execute(f"SELECT {p_col}, {r_col} FROM {tbl} WHERE {p_col} IS NOT NULL AND {r_col} IS NOT NULL").fetchall():
                if str(p_txt).strip() and str(r_txt).strip():
                    pairs.append((str(p_txt).strip(), str(r_txt).strip()))
            if pairs:
                break
    con.close()
    return pairs


def project_texts_to_d15(texts: list[str], embedder: SentenceTransformer, anchor_embs: np.ndarray) -> np.ndarray:
    """Project texts onto the 15 canonical Dodecatiad houses (non-negative softmax/ReLU-shifted cosine)."""
    embs = embedder.encode([t[:1000] for t in texts], normalize_embeddings=True, show_progress_bar=False)
    sims = embs @ anchor_embs.T  # (N, 15) in [-1, 1]
    # Shift to [0, 1] preserving relative house activation
    d15 = np.clip((sims + 1.0) * 0.5, 0.0, 1.0)
    return d15.astype(np.float64)


def evaluate_corpus(
    name: str,
    pairs: list[tuple[str, str]],
    embedder: SentenceTransformer,
    anchor_embs: np.ndarray,
    chassis_d27: list[float],
    n_perm: int = 200,
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    op_texts = [p[0] for p in pairs]
    mod_texts = [p[1] for p in pairs]
    op_d15 = project_texts_to_d15(op_texts, embedder, anchor_embs)
    mod_d15 = project_texts_to_d15(mod_texts, embedder, anchor_embs)

    per_turn = []
    real_co_evol = []
    real_js = []
    real_cos = []
    real_desert = []
    op_dom = Counter()
    mod_dom = Counter()

    for idx in range(len(pairs)):
        r = kc.symmetric_operator_model_reading(op_d15[idx].tolist(), mod_d15[idx].tolist(), chassis_d27)
        oh = HOUSE_NAMES_15[int(np.argmax(op_d15[idx]))]
        mh = HOUSE_NAMES_15[int(np.argmax(mod_d15[idx]))]
        op_dom[oh] += 1
        mod_dom[mh] += 1
        real_co_evol.append(float(r["co_evolution_signal"]))
        real_js.append(float(r["symmetric_discordance_js"]))
        real_cos.append(float(r["op_model_cosine"]))
        real_desert.append(float(r["bilateral_desert"]))
        per_turn.append({
            "turn": idx + 1,
            "op_dominant_house": oh,
            "model_dominant_house": mh,
            "op_model_cosine": round(float(r["op_model_cosine"]), 5),
            "symmetric_discordance_js": round(float(r["symmetric_discordance_js"]), 6),
            "bilateral_desert": round(float(r["bilateral_desert"]), 5),
            "co_evolution_signal": round(float(r["co_evolution_signal"]), 5),
        })

    # Falsifiable temporal-pairing permutation null: (op_t, mod_pi(t))
    rng = np.random.default_rng(42)
    null_means = []
    n = len(pairs)
    for _ in range(n_perm):
        perm = rng.permutation(n)
        vals = [
            float(kc.symmetric_operator_model_reading(op_d15[i].tolist(), mod_d15[perm[i]].tolist(), chassis_d27)["co_evolution_signal"])
            for i in range(n)
        ]
        null_means.append(float(np.mean(vals)))
    real_mean = float(np.mean(real_co_evol))
    exceed = sum(m >= real_mean for m in null_means)
    p_perm = (exceed + 1) / (n_perm + 1)

    summary = {
        "corpus": name,
        "n_turns": n,
        "mean_op_model_cosine": round(float(np.mean(real_cos)), 5),
        "mean_symmetric_discordance_js": round(float(np.mean(real_js)), 6),
        "mean_bilateral_desert": round(float(np.mean(real_desert)), 5),
        "mean_co_evolution_signal": round(real_mean, 5),
        "null_perm_200_co_evol_mean": round(float(np.mean(null_means)), 5),
        "null_perm_200_co_evol_std": round(float(np.std(null_means)), 5),
        "p_perm_temporal_coupling": round(float(p_perm), 5),
        "temporal_coupling_confirmed": bool(p_perm < 0.05),
        "operator_top_houses": op_dom.most_common(5),
        "model_top_houses": mod_dom.most_common(5),
    }
    return summary, per_turn


def main() -> int:
    chassis = read_live_vm_chassis()
    embedder = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2", device="cpu")
    anchor_embs = embedder.encode(HOUSE_ANCHORS_15, normalize_embeddings=True, show_progress_bar=False)

    live_pairs = extract_live_transcript_pairs(TRANSCRIPT_PATH)
    s280_pairs = extract_sqlite_280_pairs(SQLITE_280)

    out_summary: dict[str, Any] = {
        "generated_utc": datetime.now(UTC).isoformat(),
        "rust_module": "omnimind_kernel_compute.symmetric_operator_model_reading",
        "live_vm_chassis": {k: v for k, v in chassis.items() if k != "d27_vec"},
        "corpora": {},
    }
    out_private: dict[str, Any] = {"summary": out_summary, "per_turn": {}}

    for cname, pairs in [("live_session_20261206", live_pairs), ("erika_280turns_20261203", s280_pairs)]:
        if len(pairs) >= 3:
            s, turns = evaluate_corpus(cname, pairs, embedder, anchor_embs, chassis["d27_vec"])
            out_summary["corpora"][cname] = s
            out_private["per_turn"][cname] = turns

    priv_path = ROOT / "data" / "symmetric_chat_dodecatiad_reading_20261206.json"
    pub_path = ROOT / "docs" / "results" / "symmetric_chat_dodecatiad_reading_summary_20261206.json"
    priv_path.write_text(json.dumps(out_private, indent=2, ensure_ascii=False), encoding="utf-8")
    pub_path.write_text(json.dumps(out_summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(out_summary, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
