#!/usr/bin/env python3
"""Execute falsifiable cross-studies C-1, C-2, and C-3 on local datasets + erika_gguf_server (:8099).

C-1: 384D Acervo Retrieval (omnimind_acervo_livros) vs. Shuffled Placebo on :8099 with cb_eval telemetry.
C-2: 15D Machine-to-Machine Vector Steering (POST /erika/steer/load) comparing:
     real vs. permute_faces sham vs. random_norm_matched sham vs. baseline (no steer).
C-3: Dirichlet Empirical TPM & Held-Out Evaluation ([F-13], worker_blanket_empirical)
     on real neuro-experimental series (henry_obleser EEG + codex_19volumes) vs. shuffled surrogates.
"""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from scipy.stats import mannwhitneyu
from sentence_transformers import SentenceTransformer

from omni_coworker.psychoanalysis.worker_blanket_empirical import (
    estimate_joint_tpm,
    evaluate_tpm_heldout,
)

ROOT = Path("/content/omni_worker")
OUT_JSON = ROOT / "docs" / "results" / "falsifiable_cross_studies_c1_c2_c3_20261205.json"
EXECUTOR_URL = "http://127.0.0.1:8099"

PROMPTS_12 = [
    "Explain how Freud's structural apparatus models resistance and repression in an autonomous cognitive system.",
    "How does Bion's alpha-function transform raw beta-elements into thinkable symbolic structures?",
    "Describe the role of a Markov blanket in separating internal neural states from external sensory drivers.",
    "How does spectral participation ratio (PR) distinguish low-dimensional collapse from rich hidden-state trajectories?",
    "Compare hyperbolic Poincare disk embeddings with Euclidean geometry for hierarchical biological networks.",
    "Explain cross-frequency phase-amplitude coupling (theta-gamma) in cortical information routing.",
    "How can a Dirichlet prior prevent sparse empirical transition matrices from producing overconfident deterministic vetoes?",
    "Describe how dendritic morphology depth influences functional signal integration in neural graphs.",
    "What is the epistemic difference between analogy-only symbolic heuristics and physically corroborated somatic metrics?",
    "Explain how Landauer dissipation relates thermal stress to information-processing limits in physical hardware.",
    "How does circular-shift permutation testing control for temporal autocorrelation in longitudinal time series?",
    "Describe the role of falsifiable sham controls when testing latent-space vector steering in language models.",
]


def _http_json(method: str, url: str, payload: dict[str, Any] | None = None, timeout: int = 90) -> dict[str, Any]:
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(
        url,
        data=data,
        method=method,
        headers={"Content-Type": "application/json"} if data is not None else {},
    )
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def _chat_and_telemetry(messages: list[dict[str, str]], max_tokens: int = 128) -> dict[str, Any]:
    payload = {
        "model": "google/gemma-4-E4B-it-qat-q4_0-gguf",
        "messages": messages,
        "temperature": 0.0,
        "max_tokens": max_tokens,
    }
    try:
        res = _http_json("POST", f"{EXECUTOR_URL}/v1/chat/completions", payload)
    except urllib.error.HTTPError as exc:
        if exc.code == 503:
            _http_json("POST", f"{EXECUTOR_URL}/erika/reload", {})
            res = _http_json("POST", f"{EXECUTOR_URL}/v1/chat/completions", payload)
        else:
            raise
    reply = res["choices"][0]["message"]["content"]
    acts = _http_json("GET", f"{EXECUTOR_URL}/erika/activations")
    last = (acts.get("activations") or [{}])[-1] if isinstance(acts, dict) else (acts[-1] if acts else {})
    mps = last.get("mps_layer") or {}
    mot = last.get("motor_layer") or {}
    return {
        "reply": reply,
        "attn_source": last.get("attn_source"),
        "chi_eff_mean": mps.get("chi_eff_mean"),
        "ipr_mean": mps.get("ipr_mean"),
        "pr_traj": mps.get("pr_traj"),
        "contract_drift": mps.get("contract_drift"),
        "svd_entropy_mean": mps.get("svd_entropy_mean"),
        "unique_ratio": mot.get("unique_ratio"),
    }


def _cos(a: np.ndarray, b: np.ndarray) -> float:
    na, nb = float(np.linalg.norm(a)), float(np.linalg.norm(b))
    if na <= 1e-12 or nb <= 1e-12:
        return 0.0
    return float(np.dot(a, b) / (na * nb))


def _run_c3_neuro_dirichlet_tpm() -> dict[str, Any]:
    """C-3: Empirical Dirichlet TPM + 70/30 held-out eval on real neuro series vs shuffled surrogates."""
    base = ROOT / "data" / "study_datasets" / "neuro_system_engineering_mathematics" / "experiments_20261117"
    results: dict[str, Any] = {}

    datasets = [
        ("henry_obleser_eeg_spectral", base / "henry_obleser" / "channel_spectral_features.parquet", 4),
        ("codex_19volumes_channels", base / "bican_aligned" / "codex_19volumes_channels_aligned.parquet", 4),
    ]
    rng = np.random.default_rng(42)

    for label, path, n_nodes in datasets:
        if not path.is_file():
            results[label] = {"error": f"missing {path}"}
            continue
        df = pd.read_parquet(path)
        num_cols = [c for c in df.columns if pd.api.types.is_numeric_dtype(df[c]) and df[c].nunique(dropna=True) > 5]
        # Pick top n_nodes numeric columns by variance (skipping obvious ID/index columns)
        num_cols = [c for c in num_cols if not any(k in c.lower() for k in ("id", "index", "subject", "channel"))][:n_nodes]
        sub = df[num_cols].dropna().reset_index(drop=True)
        if len(sub) < 40 or len(num_cols) < n_nodes:
            results[label] = {"error": "insufficient numeric columns/rows", "rows": len(sub), "cols": num_cols}
            continue
        meds = sub.median()
        bits = (sub > meds).astype(np.int64).to_numpy()

        _, real_meta = estimate_joint_tpm([bits], num_cols, dirichlet_eps=0.5)
        real_ev = evaluate_tpm_heldout([bits], num_cols, train_frac=0.7, dirichlet_eps=0.5)

        surr_nlls: list[float] = []
        surr_accs: list[float] = []
        for _ in range(20):
            perm_bits = bits[rng.permutation(len(bits))]
            ev_s = evaluate_tpm_heldout([perm_bits], num_cols, train_frac=0.7, dirichlet_eps=0.5)
            surr_nlls.append(float(ev_s["heldout_mean_nll_nats"]))
            surr_accs.append(float(ev_s["heldout_top1_acc"]))

        nll_p = float(np.mean([s <= real_ev["heldout_mean_nll_nats"] for s in surr_nlls]))
        results[label] = {
            "n_rows": len(bits),
            "nodes": num_cols,
            "real_mean_row_precision": real_meta["mean_row_precision"],
            "real_coverage": real_meta["coverage"],
            "real_heldout": real_ev,
            "surrogate_20_mean_nll": round(float(np.mean(surr_nlls)), 6),
            "surrogate_20_std_nll": round(float(np.std(surr_nlls)), 6),
            "surrogate_20_mean_top1_acc": round(float(np.mean(surr_accs)), 6),
            "empirical_p_real_beats_surrogate_nll": round(nll_p, 4),
            "falsified": bool(real_ev["heldout_mean_nll_nats"] >= float(np.mean(surr_nlls))),
        }
    return results


def _run_c2_vector_steering_15d(embedder: SentenceTransformer) -> dict[str, Any]:
    """C-2: 15D vector steering via POST /erika/steer/load (real vs permute_faces vs random_norm_matched vs baseline)."""
    lexeme_faces = {
        "phi": 0.92, "maat": 0.84, "aleph": 0.78, "zeta": 0.15, "lambda": 0.66,
        "psi": 0.88, "sigma": 0.72, "omega": 0.81, "gamma": 0.55, "plit": 0.22,
        "axe": 0.74, "epsilon": 0.35, "isfet": 0.12, "rekh": 0.89, "seshet": 0.83,
    }
    arms = [
        ("baseline", None),
        ("real_15d", {"faces_15d": lexeme_faces, "alpha": 0.015, "tag": "c2_real", "sham_mode": "none", "seed": 42}),
        ("sham_permute_faces", {"faces_15d": lexeme_faces, "alpha": 0.015, "tag": "c2_sham_perm", "sham_mode": "permute_faces", "seed": 101}),
        ("sham_random_norm", {"faces_15d": lexeme_faces, "alpha": 0.015, "tag": "c2_sham_rand", "sham_mode": "random_norm_matched", "seed": 202}),
    ]

    arm_records: dict[str, list[dict[str, Any]]] = {}
    arm_embs: dict[str, np.ndarray] = {}

    for arm_name, steer_cfg in arms:
        if steer_cfg is None:
            _http_json("DELETE", f"{EXECUTOR_URL}/erika/steer")
        else:
            _http_json("POST", f"{EXECUTOR_URL}/erika/steer/load", steer_cfg)
        recs = []
        for p in PROMPTS_12:
            out = _chat_and_telemetry([{"role": "user", "content": p}], max_tokens=110)
            recs.append(out)
        arm_records[arm_name] = recs
        arm_embs[arm_name] = embedder.encode([r["reply"] for r in recs], normalize_embeddings=True)

    _http_json("DELETE", f"{EXECUTOR_URL}/erika/steer")

    summary: dict[str, Any] = {}
    base_embs = arm_embs["baseline"]
    for arm_name, recs in arm_records.items():
        cos_to_base = [_cos(arm_embs[arm_name][i], base_embs[i]) for i in range(len(PROMPTS_12))]
        summary[arm_name] = {
            "n": len(recs),
            "chi_eff_mean": round(float(np.mean([r["chi_eff_mean"] for r in recs if r["chi_eff_mean"] is not None])), 4),
            "pr_traj_mean": round(float(np.mean([r["pr_traj"] for r in recs if r["pr_traj"] is not None])), 4),
            "ipr_mean": round(float(np.mean([r["ipr_mean"] for r in recs if r["ipr_mean"] is not None])), 6),
            "contract_drift_mean": round(float(np.mean([r["contract_drift"] for r in recs if r["contract_drift"] is not None])), 5),
            "unique_ratio_mean": round(float(np.mean([r["unique_ratio"] for r in recs if r["unique_ratio"] is not None])), 4),
            "mean_cos_to_baseline": round(float(np.mean(cos_to_base)), 5),
        }

    # Falsification tests: real_15d vs sham_permute_faces on chi_eff_mean & pr_traj
    tests: dict[str, Any] = {}
    for metric in ("chi_eff_mean", "pr_traj", "contract_drift"):
        v_real = [float(r[metric]) for r in arm_records["real_15d"] if r[metric] is not None]
        v_perm = [float(r[metric]) for r in arm_records["sham_permute_faces"] if r[metric] is not None]
        v_base = [float(r[metric]) for r in arm_records["baseline"] if r[metric] is not None]
        _u_rp, p_rp = mannwhitneyu(v_real, v_perm, alternative="two-sided")
        _u_rb, p_rb = mannwhitneyu(v_real, v_base, alternative="two-sided")
        tests[metric] = {
            "real_vs_permute_p": round(float(p_rp), 5),
            "real_vs_baseline_p": round(float(p_rb), 5),
            "delta_real_minus_permute": round(float(np.mean(v_real) - np.mean(v_perm)), 5),
        }

    return {"arms": summary, "mwu_tests": tests}


def _run_c1_acervo_retrieval_384d(embedder: SentenceTransformer) -> dict[str, Any]:
    """C-1: 384D retrieval over omnimind_acervo_livros vs. shuffled placebo snippets with cb_eval telemetry."""
    pq_path = ROOT / "data" / "study_datasets" / "omnimind_acervo_livros" / "acervo_canonical_384d_129_livros_fundamentais.parquet"
    df = pd.read_parquet(pq_path, columns=["conteudo_chunk", "vector"])
    # Sample 15,000 chunks deterministically for fast CPU cosine retrieval
    df = df.dropna(subset=["conteudo_chunk", "vector"]).iloc[:: max(1, len(df) // 15000)].reset_index(drop=True)
    emb_mat = np.vstack(df["vector"].to_numpy()).astype(np.float32)
    norms = np.linalg.norm(emb_mat, axis=1, keepdims=True)
    emb_mat = emb_mat / np.where(norms > 1e-12, norms, 1.0)
    texts = df["conteudo_chunk"].astype(str).tolist()

    q_embs = embedder.encode(PROMPTS_12, normalize_embeddings=True).astype(np.float32)
    rng = np.random.default_rng(42)

    real_recs: list[dict[str, Any]] = []
    placebo_recs: list[dict[str, Any]] = []
    real_align: list[float] = []
    placebo_align: list[float] = []

    for i, prompt in enumerate(PROMPTS_12):
        scores = emb_mat @ q_embs[i]
        top_idx = np.argsort(scores)[-3:][::-1]
        real_ctx = "\n---\n".join(texts[j][:320] for j in top_idx)
        rand_idx = rng.choice(len(texts), size=3, replace=False)
        placebo_ctx = "\n---\n".join(texts[j][:320] for j in rand_idx)

        r_out = _chat_and_telemetry([
            {"role": "system", "content": f"Use this retrieved reference context if relevant:\n[acervo]\n{real_ctx}\n[/acervo]"},
            {"role": "user", "content": prompt},
        ], max_tokens=110)
        p_out = _chat_and_telemetry([
            {"role": "system", "content": f"Use this retrieved reference context if relevant:\n[acervo]\n{placebo_ctx}\n[/acervo]"},
            {"role": "user", "content": prompt},
        ], max_tokens=110)

        r_emb = embedder.encode([r_out["reply"]], normalize_embeddings=True)[0]
        p_emb = embedder.encode([p_out["reply"]], normalize_embeddings=True)[0]
        ref_emb = emb_mat[top_idx].mean(axis=0)
        real_align.append(_cos(r_emb, ref_emb))
        placebo_align.append(_cos(p_emb, ref_emb))
        real_recs.append(r_out)
        placebo_recs.append(p_out)

    _, p_align = mannwhitneyu(real_align, placebo_align, alternative="two-sided")
    _, p_chi = mannwhitneyu([r["chi_eff_mean"] for r in real_recs], [r["chi_eff_mean"] for r in placebo_recs], alternative="two-sided")
    _, p_pr = mannwhitneyu([r["pr_traj"] for r in real_recs], [r["pr_traj"] for r in placebo_recs], alternative="two-sided")

    return {
        "n_chunks_indexed": len(texts),
        "n_queries": len(PROMPTS_12),
        "real_acervo": {
            "mean_cos_to_retrieved": round(float(np.mean(real_align)), 5),
            "chi_eff_mean": round(float(np.mean([r["chi_eff_mean"] for r in real_recs])), 4),
            "pr_traj_mean": round(float(np.mean([r["pr_traj"] for r in real_recs])), 4),
            "unique_ratio_mean": round(float(np.mean([r["unique_ratio"] for r in real_recs])), 4),
        },
        "shuffled_placebo": {
            "mean_cos_to_retrieved": round(float(np.mean(placebo_align)), 5),
            "chi_eff_mean": round(float(np.mean([r["chi_eff_mean"] for r in placebo_recs])), 4),
            "pr_traj_mean": round(float(np.mean([r["pr_traj"] for r in placebo_recs])), 4),
            "unique_ratio_mean": round(float(np.mean([r["unique_ratio"] for r in placebo_recs])), 4),
        },
        "mwu_p_values": {
            "alignment_cos_p": round(float(p_align), 6),
            "chi_eff_p": round(float(p_chi), 6),
            "pr_traj_p": round(float(p_pr), 6),
        },
    }


def main() -> None:
    embedder = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2", device="cpu")
    print("[C-3] Running Dirichlet TPM & held-out evaluation vs surrogates...", flush=True)
    c3 = _run_c3_neuro_dirichlet_tpm()
    print("[C-2] Running 15D vector steering (real vs permute_faces vs random_norm vs baseline)...", flush=True)
    c2 = _run_c2_vector_steering_15d(embedder)
    print("[C-1] Running 384D acervo retrieval vs shuffled placebo...", flush=True)
    c1 = _run_c1_acervo_retrieval_384d(embedder)

    report = {"C1_acervo_384d_retrieval": c1, "C2_lexeme_15d_steering": c2, "C3_neuro_dirichlet_tpm": c3}
    OUT_JSON.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
