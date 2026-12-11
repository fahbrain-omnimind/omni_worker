#!/usr/bin/env python3
"""Falsifiable Neutrosophic Cross-Studies N-5, N-6, N-7, N-8.

Protocols:
  N-5: Selective risk-coverage (AURC + selective error at c=0.80, 0.90) for SVNS 3-region
       abstention vs scalar baseline (train batch_06..13 -> frozen test batch_14, N=4,500).
  N-6: Stratified heterogeneity (OP 25.3, Cochran Q on Fisher-z) of Semiotic x cb_eval
       couplings across batches (06..13), arms (blind/foil/grounded), and frozen batch_14.
  N-7: Neutrosophic contact map & min/max bottleneck path stability (Cap. 20 + OP 25.8) on
       384D kNN graph (neuro_system_engineering_mathematics, 30,775 chunks, 771 docs,
       deterministic doc-hash split).
  N-8: Real Structural Biology MD validation on public HF Parquet dataset
       `fabricioslv/omnimind-dengue-envelope-md-public` (`aa/aa_rmsf_per_residue.parquet`):
       3-region neutrosophic residue flexibility stability vs single-threshold binary cutoff.

Writes reproducible JSON results to:
  docs/results/neutrosophic_studies_n5_n6_n7_n8_20261205.json
"""

from __future__ import annotations

import hashlib
import heapq
import json
import math
import re
from collections import Counter
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from huggingface_hub import hf_hub_download
from scipy.stats import spearmanr
from sklearn.linear_model import LogisticRegression
from sklearn.neighbors import NearestNeighbors
from sklearn.preprocessing import StandardScaler

ROOT = Path("/content/omni_worker")
OUT_JSON = ROOT / "docs" / "results" / "neutrosophic_studies_n5_n6_n7_n8_20261205.json"

TOKEN_RE = re.compile(r"[a-zA-Z][a-zA-Z0-9_-]{2,}")
HEDGING_TERMS = {
    "appears", "suggests", "suggestive", "possibly", "likely", "potential",
    "cannot", "uncertain", "ambiguous", "insufficient", "limits", "without",
    "confirm", "inconclusive", "tentative", "indistinguishable", "unclear",
    "may", "might", "could", "seem", "seems", "approximately", "roughly",
}
MORPH_TERMS = {
    "bulge", "disk", "spiral", "arms", "elliptical", "smooth", "round", "elongated",
    "edge-on", "barred", "bar", "halo", "core", "nucleus", "diffuse", "irregular",
    "disturbed", "asymmetric", "tidal", "merger", "merging", "interacting", "compact",
    "extended", "clumpy", "filament", "knot", "bright", "faint", "symmetric",
}
CONTRADICTION_TERMS = {
    "contradicts", "inconsistent", "claimed", "label", "discrepancy", "mismatch",
    "refute", "reject", "false", "incorrect", "contrary", "evidence", "instead",
}


def _bh_fdr(p_values: list[float]) -> list[float]:
    m = len(p_values)
    if m == 0:
        return []
    order = sorted(range(m), key=lambda i: p_values[i])
    q_vals = [1.0] * m
    running = 1.0
    for rev, idx in enumerate(reversed(order)):
        q = min(running, p_values[idx] * m / (m - rev))
        running = q
        q_vals[idx] = float(min(1.0, q))
    return q_vals


def _tokenize(text: str) -> list[str]:
    return [t.lower() for t in TOKEN_RE.findall(text or "")]


def _shannon_entropy(tokens: list[str]) -> float:
    if not tokens:
        return 0.0
    c = Counter(tokens)
    n = len(tokens)
    return -sum((cnt / n) * math.log2(cnt / n) for cnt in c.values())


def _clip01(x: np.ndarray) -> np.ndarray:
    return np.clip(x, 0.0, 1.0)


def _load_cosmo_df(max_batch: int = 15) -> pd.DataFrame:
    rows: list[dict[str, Any]] = []
    for b in range(6, max_batch + 1):
        p = ROOT / f"data/cosmo_queue_erika/batch_{b:02d}_full500_active_gate/batch_{b:02d}/checkpoint_records.jsonl"
        if not p.is_file():
            continue
        lines = [json.loads(line) for line in p.read_text(encoding="utf-8").splitlines() if line.strip()]
        if len(lines) != 500:
            continue
        for r in lines:
            txt = r.get("reply") or ""
            toks = _tokenize(txt)
            n_tok = max(1, len(toks))
            rows.append({
                "batch": b,
                "arm": r.get("arm", "unknown"),
                "condition": r.get("condition", "unknown"),
                "passed": int(bool(r.get("passed"))),
                "mps_anomaly": int(bool(r.get("mps_anomaly"))),
                "pr_traj_initial": float(r.get("pr_traj_initial") or 0.0),
                "chi_eff_mean": float(r.get("chi_eff_mean") or 0.0),
                "svd_entropy_mean": float(r.get("svd_entropy_mean") or 0.0),
                "ipr_mean": float(r.get("ipr_mean") or 0.0),
                "contract_drift": float(r.get("contract_drift") or 0.0),
                "unique_ratio": float(r.get("unique_ratio") or 0.0),
                "word_count": float(len(toks)),
                "lexical_entropy_bits": _shannon_entropy(toks),
                "hedging_density": sum(1 for t in toks if t in HEDGING_TERMS) / n_tok,
                "morphological_density": sum(1 for t in toks if t in MORPH_TERMS) / n_tok,
                "contradiction_density": sum(1 for t in toks if t in CONTRADICTION_TERMS) / n_tok,
                "has_dado_tag": int("[DADO]" in txt),
                "has_limite_cue": int("[LIMITE]" in txt),
            })
    return pd.DataFrame(rows)


def _aurc_and_selective_error(y_true: np.ndarray, y_pred: np.ndarray, confidence: np.ndarray) -> tuple[float, float, float]:
    """Compute AURC and selective error at coverage c=0.80 and c=0.90."""
    order = np.argsort(-confidence)
    err = (y_pred[order] != y_true[order]).astype(float)
    n = len(err)
    cum_err = np.cumsum(err)
    covs = np.arange(1, n + 1, dtype=float) / n
    risks = cum_err / np.arange(1, n + 1, dtype=float)
    aurc = float(np.trapezoid(risks, covs))
    e80 = float(risks[max(0, round(0.80 * n) - 1)])
    e90 = float(risks[max(0, round(0.90 * n) - 1)])
    return aurc, e80, e90


def run_n5(df: pd.DataFrame) -> dict[str, Any]:
    """N-5: Selective risk-coverage (AURC) for SVNS 3-region abstention vs scalar baseline."""
    tr = df[df["batch"] <= 13].copy()
    te = df[df["batch"] >= 14].copy()

    scalar_cols = [
        "pr_traj_initial", "chi_eff_mean", "svd_entropy_mean", "ipr_mean",
        "contract_drift", "unique_ratio", "word_count", "hedging_density",
        "morphological_density", "contradiction_density", "has_dado_tag", "has_limite_cue", "mps_anomaly",
    ]
    sc = StandardScaler().fit(tr[scalar_cols].to_numpy(dtype=float))
    x_tr = sc.transform(tr[scalar_cols].to_numpy(dtype=float))
    x_te = sc.transform(te[scalar_cols].to_numpy(dtype=float))
    y_tr = tr["passed"].to_numpy(dtype=int)
    y_te = te["passed"].to_numpy(dtype=int)

    clf = LogisticRegression(max_iter=1000, C=1.0).fit(x_tr, y_tr)
    p_tr = clf.predict_proba(x_tr)[:, 1]
    p_te = clf.predict_proba(x_te)[:, 1]
    pred_te = (p_te >= 0.5).astype(int)
    conf_base = np.abs(p_te - float(np.median(p_tr)))
    aurc_base, e80_base, e90_base = _aurc_and_selective_error(y_te, pred_te, conf_base)

    # Identical _build_svns from N-1 fitted strictly on train (06..13)
    def _build_tif(frame: pd.DataFrame, ref: pd.DataFrame) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        def _norm(col: str) -> np.ndarray:
            lo = float(ref[col].quantile(0.05))
            hi = float(ref[col].quantile(0.95))
            return _clip01((frame[col].to_numpy(dtype=float) - lo) / max(1e-9, hi - lo))

        t_ch = _clip01(0.45 * frame["has_dado_tag"].to_numpy(dtype=float) + 0.35 * _norm("morphological_density") + 0.20 * _norm("unique_ratio"))
        i_ch = _clip01(0.35 * frame["has_limite_cue"].to_numpy(dtype=float) + 0.35 * _norm("hedging_density") + 0.30 * _norm("svd_entropy_mean"))
        f_ch = _clip01(0.45 * _norm("contradiction_density") + 0.35 * _norm("pr_traj_initial") + 0.20 * frame["mps_anomaly"].to_numpy(dtype=float))
        return t_ch, i_ch, f_ch

    t_tr, i_tr, f_tr = _build_tif(tr, tr)
    t_te, i_te, f_te = _build_tif(te, tr)

    rng = np.random.default_rng(42)
    te_batches = te["batch"].to_numpy()
    b_idx = [np.flatnonzero(te_batches == b) for b in sorted(te["batch"].unique())]
    n_perm = 1000

    lam_rows = []
    raw_p = []
    for lam in [0.0, 0.25, 0.5, 0.75, 1.0]:
        s_tr = t_tr - f_tr - lam * i_tr
        s_te = t_te - f_te - lam * i_te
        s0 = float(np.median(s_tr))
        conf_svns = np.abs(s_te - s0)
        aurc_s, e80_s, e90_s = _aurc_and_selective_error(y_te, pred_te, conf_svns)
        d_aurc = aurc_s - aurc_base
        d_e80 = e80_s - e80_base
        d_e90 = e90_s - e90_base

        exceed = 0
        for _ in range(n_perm):
            y_p = y_te.copy()
            for bi in b_idx:
                y_p[bi] = rng.permutation(y_p[bi])
            a_s, _, _ = _aurc_and_selective_error(y_p, pred_te, conf_svns)
            a_b, _, _ = _aurc_and_selective_error(y_p, pred_te, conf_base)
            if abs(a_s - a_b) >= abs(d_aurc):
                exceed += 1
        p_perm = (exceed + 1) / (n_perm + 1)
        raw_p.append(p_perm)
        lam_rows.append({
            "lambda": lam,
            "aurc_svns": round(aurc_s, 5),
            "delta_aurc": round(d_aurc, 5),
            "e_svns_c80": round(e80_s, 5),
            "delta_e_c80": round(d_e80, 5),
            "e_svns_c90": round(e90_s, 5),
            "delta_e_c90": round(d_e90, 5),
            "p_perm_within_batch": round(p_perm, 4),
            "meets_H1": bool(d_aurc <= -0.01 and d_e80 <= -0.02),
        })

    for row, q in zip(lam_rows, _bh_fdr(raw_p), strict=True):
        row["q_fdr"] = round(q, 4)

    verdict = (
        "H1_SELECTIVE_ABSTENTION_CONFIRMED"
        if any(r["meets_H1"] and r["q_fdr"] < 0.05 for r in lam_rows)
        else "H0_NO_SELECTIVE_ADVANTAGE_REFUTED"
    )
    return {
        "n_train": len(tr),
        "n_test_frozen": len(te),
        "test_batches": sorted(int(b) for b in te["batch"].unique()),
        "baseline_aurc": round(aurc_base, 5),
        "baseline_e_c80": round(e80_base, 5),
        "baseline_e_c90": round(e90_base, 5),
        "by_lambda": lam_rows,
        "verdict": verdict,
    }


def _cochran_q_fisher_z(rhos: list[float], ns: list[int]) -> tuple[float, float]:
    """Cochran Q and I^2 heterogeneity statistic over Fisher-z transformed Spearman rhos."""
    zs = [math.atanh(max(-0.999, min(0.999, r))) for r in rhos]
    ws = [max(1.0, n - 3.0) for n in ns]
    w_sum = sum(ws)
    z_bar = sum(w * z for w, z in zip(ws, zs, strict=True)) / w_sum
    q_stat = sum(w * (z - z_bar) ** 2 for w, z in zip(ws, zs, strict=True))
    df = max(1, len(rhos) - 1)
    i2 = max(0.0, (q_stat - df) / max(1e-9, q_stat)) * 100.0
    return float(q_stat), float(i2)


def run_n6(df: pd.DataFrame) -> dict[str, Any]:
    """N-6: Stratified heterogeneity (OP 25.3) of Semiotic x cb_eval correlations."""
    sem_cols = ["word_count", "lexical_entropy_bits", "hedging_density", "morphological_density"]
    mps_cols = ["pr_traj_initial", "chi_eff_mean", "svd_entropy_mean"]

    disc = df[df["batch"] <= 13].copy()
    frozen = df[df["batch"] >= 14].copy()
    rng = np.random.default_rng(123)
    n_perm = 500

    pair_rows = []
    raw_p_batch = []
    raw_p_arm = []
    batches = sorted(disc["batch"].unique())
    arms = ["blind", "foil", "grounded"]

    for sc in sem_cols:
        for mc in mps_cols:
            rho_agg, _ = spearmanr(disc[sc], disc[mc])
            rho_froz, _ = spearmanr(frozen[sc], frozen[mc])

            # By batch (8 strata)
            b_rhos, b_ns = [], []
            for b in batches:
                sub = disc[disc["batch"] == b]
                r_b, _ = spearmanr(sub[sc], sub[mc])
                b_rhos.append(float(r_b))
                b_ns.append(len(sub))
            q_batch, i2_batch = _cochran_q_fisher_z(b_rhos, b_ns)

            # By arm (3 strata)
            a_rhos, a_ns = [], []
            for a in arms:
                sub = disc[disc["arm"] == a]
                r_a, _ = spearmanr(sub[sc], sub[mc])
                a_rhos.append(float(r_a))
                a_ns.append(len(sub))
            q_arm, i2_arm = _cochran_q_fisher_z(a_rhos, a_ns)

            # Permutation test for batch exchangeability
            x_arr = disc[sc].to_numpy(dtype=float)
            y_arr = disc[mc].to_numpy(dtype=float)
            b_arr = disc["batch"].to_numpy()
            a_arr = disc["arm"].to_numpy()

            exc_b, exc_a = 0, 0
            for _ in range(n_perm):
                pb = rng.permutation(b_arr)
                pr_b = [float(spearmanr(x_arr[pb == b], y_arr[pb == b])[0]) for b in batches]
                if _cochran_q_fisher_z(pr_b, b_ns)[0] >= q_batch:
                    exc_b += 1
                pa = rng.permutation(a_arr)
                pr_a = [float(spearmanr(x_arr[pa == a], y_arr[pa == a])[0]) for a in arms]
                if _cochran_q_fisher_z(pr_a, a_ns)[0] >= q_arm:
                    exc_a += 1
            p_b = (exc_b + 1) / (n_perm + 1)
            p_a = (exc_a + 1) / (n_perm + 1)
            raw_p_batch.append(p_b)
            raw_p_arm.append(p_a)

            sign_flips_arm = sum(1 for r in a_rhos if abs(r) >= 0.10 and (r * float(rho_agg) < 0))
            sign_flips_batch = sum(1 for r in b_rhos if abs(r) >= 0.10 and (r * float(rho_agg) < 0))
            pair_rows.append({
                "semiotic": sc,
                "mps": mc,
                "rho_agg_06_13": round(float(rho_agg), 4),
                "rho_frozen_14": round(float(rho_froz), 4),
                "cochran_Q_batch": round(q_batch, 3),
                "I2_batch_pct": round(i2_batch, 2),
                "p_perm_batch": round(p_b, 4),
                "cochran_Q_arm": round(q_arm, 3),
                "I2_arm_pct": round(i2_arm, 2),
                "p_perm_arm": round(p_a, 4),
                "arm_rhos": {a: round(r, 4) for a, r in zip(arms, a_rhos, strict=True)},
                "sign_flips_ge_010_batch": sign_flips_batch,
                "sign_flips_ge_010_arm": sign_flips_arm,
            })

    qb = _bh_fdr(raw_p_batch)
    qa = _bh_fdr(raw_p_arm)
    for row, q1, q2 in zip(pair_rows, qb, qa, strict=True):
        row["q_fdr_batch"] = round(q1, 4)
        row["q_fdr_arm"] = round(q2, 4)

    het_arm_pairs = [r for r in pair_rows if r["q_fdr_arm"] < 0.05]
    het_batch_pairs = [r for r in pair_rows if r["q_fdr_batch"] < 0.05]
    any_flip = any(r["sign_flips_ge_010_arm"] > 0 or r["sign_flips_ge_010_batch"] > 0 for r in pair_rows)

    if any_flip and (het_arm_pairs or het_batch_pairs):
        verdict = "H1_MIXTURE_SIGN_FLIP_RELABEL_AS_I"
    elif het_arm_pairs:
        verdict = "PARTIAL_ARM_HETEROGENEITY_NO_SIGN_FLIP"
    else:
        verdict = "H0_AGGREGATE_COUPLING_SURVIVES_STRATIFICATION"

    return {
        "n_discovery_06_13": len(disc),
        "n_frozen_14": len(frozen),
        "n_heterogeneous_by_batch_fdr05": len(het_batch_pairs),
        "n_heterogeneous_by_arm_fdr05": len(het_arm_pairs),
        "any_sign_flip_ge_010": any_flip,
        "pairs": pair_rows,
        "verdict": verdict,
    }


def _dijkstra_shortest(adj: list[list[tuple[int, float]]], src: int, dst: int) -> list[int]:
    dist = {src: 0.0}
    prev: dict[int, int] = {}
    pq: list[tuple[float, int]] = [(0.0, src)]
    while pq:
        d, u = heapq.heappop(pq)
        if u == dst:
            break
        if d > dist.get(u, 1e18):
            continue
        for v, w in adj[u]:
            nd = d + w
            if nd < dist.get(v, 1e18):
                dist[v] = nd
                prev[v] = u
                heapq.heappush(pq, (nd, v))
    if dst not in dist:
        return []
    path = [dst]
    while path[-1] != src:
        path.append(prev[path[-1]])
    return path[::-1]


def _dijkstra_bottleneck_max(adj: list[list[tuple[int, float]]], src: int, dst: int) -> list[int]:
    """OP 25.8 max-min bottleneck path (maximizes min T_ij along path)."""
    best = {src: 1.0}
    prev: dict[int, int] = {}
    pq: list[tuple[float, int]] = [(-1.0, src)]
    while pq:
        neg_b, u = heapq.heappop(pq)
        b = -neg_b
        if u == dst:
            break
        if b < best.get(u, -1.0):
            continue
        for v, t_w in adj[u]:
            nb = min(b, t_w)
            if nb > best.get(v, -1.0):
                best[v] = nb
                prev[v] = u
                heapq.heappush(pq, (-nb, v))
    if dst not in best:
        return []
    path = [dst]
    while path[-1] != src:
        path.append(prev[path[-1]])
    return path[::-1]


def run_n7() -> dict[str, Any]:
    """N-7: Neutrosophic contact map & OP 25.8 min/max path stability on 384D kNN graph."""
    base_dir = ROOT / "data/study_datasets/neuro_system_engineering_mathematics/vectors_chunks"
    emb = np.load(base_dir / "embeddings_384.npy").astype(np.float32)
    chunks = [json.loads(line) for line in (base_dir / "chunks.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
    docs = [str(c.get("doc") or c.get("source") or c.get("filename") or i) for i, c in enumerate(chunks)]

    # Normalize embeddings for cosine similarity
    norms = np.linalg.norm(emb, axis=1, keepdims=True) + 1e-12
    emb_n = emb / norms

    # Deterministic document-hash split (discovery vs confirmation)
    doc_split = {d: (int(hashlib.md5(d.encode()).hexdigest()[:8], 16) % 2) for d in set(docs)}
    disc_idx = np.array([i for i, d in enumerate(docs) if doc_split[d] == 0])
    conf_idx = np.array([i for i, d in enumerate(docs) if doc_split[d] == 1])

    # Build inductive kNN graphs (k=12) separately on confirmation half (size ~15k) for fast exact paths
    # Subsample 40 full documents (~1,500 nodes) from confirmation half for exact min/max path tractability
    conf_docs = sorted({docs[i] for i in conf_idx})
    sel_docs = set(conf_docs[:40])
    node_idx = np.array([i for i in conf_idx if docs[i] in sel_docs])
    x_sub = emb_n[node_idx]
    n_nodes = len(node_idx)

    k = 12
    nn = NearestNeighbors(n_neighbors=k + 1, metric="cosine", n_jobs=-1).fit(x_sub)
    dists, nbrs = nn.kneighbors(x_sub)
    sims = np.clip(1.0 - dists, 0.0, 1.0)

    # Mutual kNN sets for F_ij = 1 - mutual_agreement
    nbr_sets = [set(nbrs[i, 1:].tolist()) for i in range(n_nodes)]
    edges: list[tuple[int, int, float, float]] = []  # (u, v, T_uv, F_uv)
    seen = set()
    for u in range(n_nodes):
        for j in range(1, k + 1):
            v = int(nbrs[u, j])
            a, b = (u, v) if u < v else (v, u)
            if (a, b) in seen:
                continue
            seen.add((a, b))
            t_uv = float(sims[u, j])
            f_uv = 0.0 if (u in nbr_sets[v] and v in nbr_sets[u]) else 0.5
            edges.append((a, b, t_uv, f_uv))

    t_thr = float(np.quantile([e[2] for e in edges], 0.35))

    def _build_adjs(pert_t: np.ndarray) -> tuple[list[list[tuple[int, float]]], list[list[tuple[int, float]]]]:
        adj_bin: list[list[tuple[int, float]]] = [[] for _ in range(n_nodes)]
        adj_neu: list[list[tuple[int, float]]] = [[] for _ in range(n_nodes)]
        for idx_e, (u, v, _, f_uv) in enumerate(edges):
            t_val = float(pert_t[idx_e])
            if t_val >= t_thr:
                adj_bin[u].append((v, 1.0))
                adj_bin[v].append((u, 1.0))
            eff_t = max(0.0, t_val - 0.15 * f_uv)
            adj_neu[u].append((v, eff_t))
            adj_neu[v].append((u, eff_t))
        return adj_bin, adj_neu

    t_base = np.array([e[2] for e in edges], dtype=np.float32)
    adj_bin0, adj_neu0 = _build_adjs(t_base)

    # Sample 100 connected query pairs
    rng = np.random.default_rng(2026)
    pairs: list[tuple[int, int, list[int], list[int]]] = []
    attempts = 0
    while len(pairs) < 100 and attempts < 2000:
        attempts += 1
        u = int(rng.integers(0, n_nodes))
        v = int(rng.integers(0, n_nodes))
        if u == v:
            continue
        pb = _dijkstra_shortest(adj_bin0, u, v)
        pn = _dijkstra_bottleneck_max(adj_neu0, u, v)
        if len(pb) >= 3 and len(pn) >= 3:
            pairs.append((u, v, pb, pn))

    eps_results = []
    raw_p = []
    n_draws = 20
    for eps in [0.02, 0.05, 0.10]:
        flips_bin_per_pair = np.zeros(len(pairs), dtype=float)
        flips_neu_per_pair = np.zeros(len(pairs), dtype=float)
        for _ in range(n_draws):
            noise = rng.uniform(-eps, eps, size=len(edges)).astype(np.float32)
            ab, an = _build_adjs(np.clip(t_base + noise, 0.0, 1.0))
            for pi, (u, v, pb0, pn0) in enumerate(pairs):
                if _dijkstra_shortest(ab, u, v) != pb0:
                    flips_bin_per_pair[pi] += 1.0
                if _dijkstra_bottleneck_max(an, u, v) != pn0:
                    flips_neu_per_pair[pi] += 1.0
        rb = flips_bin_per_pair / n_draws
        rn = flips_neu_per_pair / n_draws
        diff = float(np.mean(rn - rb))

        # Paired sign-flip permutation test (2,000 draws)
        d_vec = rn - rb
        exceed = 0
        for _ in range(2000):
            signs = rng.choice([-1.0, 1.0], size=len(d_vec))
            if abs(float(np.mean(d_vec * signs))) >= abs(diff):
                exceed += 1
        p_perm = (exceed + 1) / 2001.0
        raw_p.append(p_perm)
        eps_results.append({
            "epsilon": eps,
            "binary_path_flip_rate": round(float(np.mean(rb)), 4),
            "neutrosophic_minmax_path_flip_rate": round(float(np.mean(rn)), 4),
            "delta_flip_neu_minus_bin": round(diff, 4),
            "p_perm_paired": round(p_perm, 4),
            "meets_H1_5pp_advantage": bool(diff <= -0.05),
        })

    for row, q in zip(eps_results, _bh_fdr(raw_p), strict=True):
        row["q_fdr"] = round(q, 4)

    all_pass = all(r["meets_H1_5pp_advantage"] and r["q_fdr"] < 0.05 for r in eps_results)
    verdict = "H1_OP25_8_PATH_STABILITY_CONFIRMED" if all_pass else "H0_OP25_8_NO_STABILITY_ADVANTAGE"
    return {
        "n_total_chunks": len(chunks),
        "n_total_docs": len(set(docs)),
        "n_disc_chunks": len(disc_idx),
        "n_conf_chunks": len(conf_idx),
        "n_subgraph_nodes": n_nodes,
        "n_subgraph_edges": len(edges),
        "n_query_pairs": len(pairs),
        "by_epsilon": eps_results,
        "verdict": verdict,
    }


def run_n8() -> dict[str, Any]:
    """N-8: Real Structural Biology MD validation on public HF Dengue Envelope RMSF Parquet."""
    local_pq = hf_hub_download(
        repo_id="fabricioslv/omnimind-dengue-envelope-md-public",
        filename="aa/aa_rmsf_per_residue.parquet",
        repo_type="dataset",
    )
    df = pd.read_parquet(local_pq)
    num_cols = [c for c in df.columns if pd.api.types.is_numeric_dtype(df[c])]
    rmsf_col = next((c for c in num_cols if "rmsf" in c.lower()), num_cols[-1])
    vals = df[rmsf_col].dropna().to_numpy(dtype=float)

    r_med = float(np.median(vals))
    h_band = float(np.std(vals)) * 0.35

    def _bin_lbl(v: np.ndarray) -> np.ndarray:
        return (v >= r_med).astype(int)

    def _tri_lbl(v: np.ndarray) -> np.ndarray:
        out = np.ones(len(v), dtype=int)  # 1 = Indeterminate buffer (U)
        out[v >= r_med + h_band] = 2      # 2 = Flexible (F)
        out[v <= r_med - h_band] = 0      # 0 = Rigid (T)
        return out

    b0 = _bin_lbl(vals)
    t0 = _tri_lbl(vals)
    rng = np.random.default_rng(2026)

    noise_rows = []
    for rel_sigma in [0.05, 0.10, 0.15]:
        flips_b, flips_t_hard, total = 0, 0, 0
        sigma = float(np.std(vals)) * rel_sigma
        for _ in range(200):
            noisy = vals + rng.normal(0.0, sigma, size=len(vals))
            flips_b += int(np.sum(_bin_lbl(noisy) != b0))
            flips_t_hard += int(np.sum(np.abs(_tri_lbl(noisy) - t0) == 2))
            total += len(vals)
        rb = flips_b / max(1, total)
        rt = flips_t_hard / max(1, total)
        noise_rows.append({
            "rel_sigma": rel_sigma,
            "binary_flip_rate": round(rb, 5),
            "neutrosophic_3region_hard_flip_rate": round(rt, 5),
            "delta_flip_rate": round(rt - rb, 5),
            "buffer_U_fraction_pct": round(100.0 * float(np.mean(t0 == 1)), 2),
        })

    adv = all(r["delta_flip_rate"] <= -0.02 for r in noise_rows)
    return {
        "hf_dataset": "fabricioslv/omnimind-dengue-envelope-md-public",
        "parquet_file": "aa/aa_rmsf_per_residue.parquet",
        "columns": list(df.columns),
        "rmsf_column_used": rmsf_col,
        "n_residue_rows": len(vals),
        "rmsf_median": round(r_med, 5),
        "rmsf_std": round(float(np.std(vals)), 5),
        "neutrosophic_3region_shares_pct": {
            "rigid_T": round(100.0 * float(np.mean(t0 == 0)), 2),
            "indeterminate_U": round(100.0 * float(np.mean(t0 == 1)), 2),
            "flexible_F": round(100.0 * float(np.mean(t0 == 2)), 2),
        },
        "boundary_stability_under_thermal_noise": noise_rows,
        "verdict": "H1_REAL_MD_3REGION_STABILITY_CONFIRMED" if adv else "H0_NO_STABILITY_ADVANTAGE",
    }


def main() -> None:
    df_cosmo = _load_cosmo_df(max_batch=15)
    out = {
        "protocol_ref": "docs/design/NEUTROSOPHIC_STRUCTURAL_BIOLOGY_CROSS_STUDY_20261205.md#Section-4",
        "N5_selective_risk_coverage": run_n5(df_cosmo),
        "N6_stratified_heterogeneity_op25_3": run_n6(df_cosmo),
        "N7_knn384d_path_stability_op25_8": run_n7(),
        "N8_real_md_dengue_envelope_rmsf": run_n8(),
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {OUT_JSON}")
    print("N-5:", out["N5_selective_risk_coverage"]["verdict"], "| base AURC:", out["N5_selective_risk_coverage"]["baseline_aurc"], "| best:", min(out["N5_selective_risk_coverage"]["by_lambda"], key=lambda r: r["aurc_svns"]))
    print("N-6:", out["N6_stratified_heterogeneity_op25_3"]["verdict"], "| het_batch:", out["N6_stratified_heterogeneity_op25_3"]["n_heterogeneous_by_batch_fdr05"], "| het_arm:", out["N6_stratified_heterogeneity_op25_3"]["n_heterogeneous_by_arm_fdr05"], "| flip:", out["N6_stratified_heterogeneity_op25_3"]["any_sign_flip_ge_010"])
    print("N-7:", out["N7_knn384d_path_stability_op25_8"]["verdict"], "| eps:", out["N7_knn384d_path_stability_op25_8"]["by_epsilon"])
    print("N-8:", out["N8_real_md_dengue_envelope_rmsf"]["verdict"], "| n_rows:", out["N8_real_md_dengue_envelope_rmsf"]["n_residue_rows"], "| noise:", out["N8_real_md_dengue_envelope_rmsf"]["boundary_stability_under_thermal_noise"])


if __name__ == "__main__":
    main()
