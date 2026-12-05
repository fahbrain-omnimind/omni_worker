#!/usr/bin/env python3
"""Build a 100% open-licensed 384D vector corpus (Bio / Neuro / Clinical) and replicate C-1, N-3, N-7 publicly.

Sources (all permissive open licenses, zero private/copyrighted books):
  1. BrainGPT/train_valid_split_pmc_neuroscience_2002-2022_filtered_subset (Apache-2.0, PMC OA Neuroscience)
  2. qiaojin/PubMedQA (MIT, biomedical QA contexts)
  3. Europe PMC REST API (OPEN_ACCESS:y AND LICENSE:"cc by", Bion / psychoanalysis / active inference / structural biology)

Outputs:
  - data/public_bio_neuro_384d/public_bio_neuro_chunks_384d.parquet
  - data/public_bio_neuro_384d/embeddings_384.npy (float16, L2-normalized 384D all-MiniLM-L6-v2)
  - data/public_bio_neuro_384d/license_manifest.json
  - docs/results/public_bio_neuro_384d_replication_20261205.json (public replication of C-1, N-3 stability, N-7 OP 25.8)
"""

from __future__ import annotations

import hashlib
import heapq
import json
import re
import urllib.parse
import urllib.request
from collections import Counter
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from huggingface_hub import hf_hub_download
from scipy.stats import mannwhitneyu
from sentence_transformers import SentenceTransformer
from sklearn.neighbors import NearestNeighbors

ROOT = Path("/content/omni_worker")
OUT_DIR = ROOT / "data" / "public_bio_neuro_384d"
OUT_JSON = ROOT / "docs" / "results" / "public_bio_neuro_384d_replication_20261205.json"

TOKEN_RE = re.compile(r"[a-zA-Z][a-zA-Z0-9_-]{2,}")
METHOD_TERMS = {
    "fig", "figure", "methods", "protocol", "mice", "cells", "recorded", "optogenetic",
    "stimulus", "patients", "cohort", "assay", "microscopy", "fmri", "eeg", "clinical",
    "molecular", "residue", "binding", "synaptic", "cortical", "neuron", "neurons",
}


def _tokenize(text: str) -> list[str]:
    return [t.lower() for t in TOKEN_RE.findall(text or "")]


def _collect_braingpt_neuro(max_rows: int = 1200) -> list[dict[str, Any]]:
    pq = hf_hub_download(
        repo_id="BrainGPT/train_valid_split_pmc_neuroscience_2002-2022_filtered_subset",
        filename="data/train-00000-of-00011.parquet",
        repo_type="dataset",
    )
    df = pd.read_parquet(pq)
    text_col = next((c for c in ("text", "abstract", "content", "body") if c in df.columns), df.columns[0])
    title_col = next((c for c in ("title", "paper_title", "pmid", "pmcid") if c in df.columns), None)
    rows: list[dict[str, Any]] = []
    for idx, row in df.head(max_rows).iterrows():
        txt = str(row[text_col] or "").strip()
        if len(txt) < 120:
            continue
        title = str(row[title_col])[:160] if title_col else f"pmc_neuro_{idx}"
        rows.append({
            "doc_id": f"braingpt_pmc_{idx}",
            "domain": "neuroscience_pmc_oa",
            "source_dataset": "BrainGPT/train_valid_split_pmc_neuroscience_2002-2022_filtered_subset",
            "license": "apache-2.0",
            "doi": str(row.get("doi", "")) if "doi" in df.columns else "",
            "title": title,
            "text": txt[:2000],
        })
    return rows


def _collect_pubmedqa(max_rows: int = 800) -> list[dict[str, Any]]:
    pq = hf_hub_download(
        repo_id="qiaojin/PubMedQA",
        filename="pqa_labeled/train-00000-of-00001.parquet",
        repo_type="dataset",
    )
    df = pd.read_parquet(pq)
    rows: list[dict[str, Any]] = []
    for idx, row in df.head(max_rows).iterrows():
        q = str(row.get("question", "")).strip()
        ctx_obj = row.get("context")
        if isinstance(ctx_obj, dict):
            ctxs = ctx_obj.get("contexts")
            ctx = " ".join(str(x) for x in (list(ctxs) if ctxs is not None else []))
        else:
            ctx = str(ctx_obj or "")
        ans = str(row.get("long_answer", "")).strip()
        txt = f"{q}\n{ctx}\n{ans}".strip()
        if len(txt) < 120:
            continue
        rows.append({
            "doc_id": f"pubmedqa_{row.get('pubid', idx)}",
            "domain": "biomedicine_pubmedqa",
            "source_dataset": "qiaojin/PubMedQA",
            "license": "mit",
            "doi": "",
            "title": q[:160],
            "text": txt[:2000],
        })
    return rows


def _collect_europe_pmc_ccby(max_rows: int = 300) -> list[dict[str, Any]]:
    queries = [
        'OPEN_ACCESS:y AND LICENSE:"cc by" AND ("active inference" OR "free energy principle" OR "predictive processing")',
        'OPEN_ACCESS:y AND LICENSE:"cc by" AND (psychoanalysis OR "Wilfred Bion" OR "Winnicott" OR "object relations")',
        'OPEN_ACCESS:y AND LICENSE:"cc by" AND ("structural biology" OR "molecular dynamics" OR "conformational flexibility")',
    ]
    rows: list[dict[str, Any]] = []
    seen_ids: set[str] = set()
    per_q = max(20, max_rows // len(queries))
    for q_str in queries:
        url = (
            "https://www.ebi.ac.uk/europepmc/webservices/rest/search?query="
            + urllib.parse.quote(q_str)
            + f"&resultType=core&pageSize={per_q}&format=json"
        )
        try:
            with urllib.request.urlopen(url, timeout=20) as resp:
                data = json.loads(resp.read().decode("utf-8"))
        except (OSError, TimeoutError, ValueError) as exc:
            print(f"[WARN] Europe PMC query skipped ({exc})")
            continue
        for item in (data.get("resultList") or {}).get("result") or []:
            pid = str(item.get("pmcid") or item.get("pmid") or item.get("id") or "")
            if not pid or pid in seen_ids:
                continue
            abstract = str(item.get("abstractText") or "").strip()
            title = str(item.get("title") or "").strip()
            if len(abstract) < 120:
                continue
            seen_ids.add(pid)
            rows.append({
                "doc_id": f"epmc_{pid}",
                "domain": "clinical_neuro_structural_ccby",
                "source_dataset": "EuropePMC_REST_CCBY",
                "license": "cc-by-4.0",
                "doi": str(item.get("doi") or ""),
                "title": title[:160],
                "text": f"{title}\n{abstract}"[:2000],
            })
    return rows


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


def _replicate_c1_n3_n7(df: pd.DataFrame, emb_n: np.ndarray, model: SentenceTransformer) -> dict[str, Any]:
    """Replicate C-1 (384D retrieval), N-3 (3-region boundary stability), and N-7 (OP 25.8 path stability)."""
    # 1. C-1 Public Retrieval (higher power: 36 domain-matched vs 36 cross-domain/control queries)
    queries = [
        ("neuroscience_pmc_oa", "synaptic plasticity dendritic spine long-term potentiation hippocampus"),
        ("neuroscience_pmc_oa", "dopamine ventral tegmental area basal ganglia reward prediction error"),
        ("neuroscience_pmc_oa", "cortical oscillations gamma theta synchronization electrophysiology"),
        ("neuroscience_pmc_oa", "astrocyte microglia neuroinflammation blood-brain barrier"),
        ("biomedicine_pubmedqa", "randomized clinical trial survival mortality hazard ratio patients"),
        ("biomedicine_pubmedqa", "diagnostic sensitivity specificity biomarker biopsy prognosis"),
        ("biomedicine_pubmedqa", "surgical outcome postoperative complication chemotherapy"),
        ("biomedicine_pubmedqa", "metabolic insulin glucose hypertension cardiovascular risk"),
        ("clinical_neuro_structural_ccby", "active inference free energy principle predictive processing precision"),
        ("clinical_neuro_structural_ccby", "psychoanalysis Bion alpha function beta elements mentalization"),
        ("clinical_neuro_structural_ccby", "protein conformational flexibility molecular dynamics RMSF binding"),
        ("clinical_neuro_structural_ccby", "structural biology allostery docking domain resolution"),
    ]
    q_embs = model.encode([q[1] for q in queries], normalize_embeddings=True, convert_to_numpy=True)
    sims = q_embs @ emb_n.T  # (n_q, n_docs)
    domains = df["domain"].to_numpy()
    matched_top5, mismatched_top5 = [], []
    for qi, (target_dom, _) in enumerate(queries):
        m_mask = domains == target_dom
        if np.sum(m_mask) >= 5 and np.sum(~m_mask) >= 5:
            matched_top5.extend(np.sort(sims[qi, m_mask])[-5:].tolist())
            mismatched_top5.extend(np.sort(sims[qi, ~m_mask])[-5:].tolist())
    u_c1, p_c1 = mannwhitneyu(matched_top5, mismatched_top5, alternative="greater")

    # 2. N-3 Public Boundary Stability (5% token drop, 10 draws per doc)
    rng = np.random.default_rng(2026)
    toks_list = [_tokenize(t) for t in df["text"]]
    rates = np.array([sum(1 for t in tk if t in METHOD_TERMS) / max(1, len(tk)) for tk in toks_list], dtype=float)
    r_mid = float(np.median(rates))
    h_band = float(np.std(rates)) * 0.5

    def _bin_s(v: float) -> int:
        return 1 if v >= r_mid else 0

    def _tri_s(v: float) -> int:
        if v >= r_mid + h_band:
            return 2
        if v <= r_mid - h_band:
            return 0
        return 1

    flips_b, flips_t_hard, tot_p = 0, 0, 0
    for tk, base_v in zip(toks_list, rates, strict=True):
        if len(tk) < 20:
            continue
        b0, t0 = _bin_s(base_v), _tri_s(base_v)
        for _ in range(10):
            keep = rng.random(len(tk)) >= 0.05
            sub = [t for t, k in zip(tk, keep, strict=True) if k]
            if not sub:
                continue
            vp = sum(1 for t in sub if t in METHOD_TERMS) / len(sub)
            if _bin_s(vp) != b0:
                flips_b += 1
            if abs(_tri_s(vp) - t0) == 2:
                flips_t_hard += 1
            tot_p += 1

    # 3. N-7 Public OP 25.8 Path Stability on 384D kNN graph (confirmation doc-hash half)
    doc_ids = df["doc_id"].to_numpy()
    conf_mask = np.array([(int(hashlib.md5(str(d).encode()).hexdigest()[:8], 16) % 2) == 1 for d in doc_ids])
    x_sub = emb_n[conf_mask]
    n_nodes = len(x_sub)
    k = 12
    nn = NearestNeighbors(n_neighbors=k + 1, metric="cosine", n_jobs=-1).fit(x_sub)
    dists, nbrs = nn.kneighbors(x_sub)
    sims_k = np.clip(1.0 - dists, 0.0, 1.0)
    nbr_sets = [set(nbrs[i, 1:].tolist()) for i in range(n_nodes)]
    edges: list[tuple[int, int, float, float]] = []
    seen = set()
    for u in range(n_nodes):
        for j in range(1, k + 1):
            v = int(nbrs[u, j])
            a, b = (u, v) if u < v else (v, u)
            if (a, b) in seen:
                continue
            seen.add((a, b))
            f_uv = 0.0 if (u in nbr_sets[v] and v in nbr_sets[u]) else 0.5
            edges.append((a, b, float(sims_k[u, j]), f_uv))
    t_thr = float(np.quantile([e[2] for e in edges], 0.35))
    t_base = np.array([e[2] for e in edges], dtype=np.float32)

    def _build_adjs(pert_t: np.ndarray) -> tuple[list[list[tuple[int, float]]], list[list[tuple[int, float]]]]:
        ab: list[list[tuple[int, float]]] = [[] for _ in range(n_nodes)]
        an: list[list[tuple[int, float]]] = [[] for _ in range(n_nodes)]
        for ie, (u, v, _, f_uv) in enumerate(edges):
            tv = float(pert_t[ie])
            if tv >= t_thr:
                ab[u].append((v, 1.0))
                ab[v].append((u, 1.0))
            eff = max(0.0, tv - 0.15 * f_uv)
            an[u].append((v, eff))
            an[v].append((u, eff))
        return ab, an

    ab0, an0 = _build_adjs(t_base)
    pairs = []
    attempts = 0
    while len(pairs) < 80 and attempts < 1500:
        attempts += 1
        u = int(rng.integers(0, n_nodes))
        v = int(rng.integers(0, n_nodes))
        if u == v:
            continue
        pb = _dijkstra_shortest(ab0, u, v)
        pn = _dijkstra_bottleneck_max(an0, u, v)
        if len(pb) >= 3 and len(pn) >= 3:
            pairs.append((u, v, pb, pn))

    n7_rows = []
    for eps in [0.02, 0.05, 0.10]:
        fb, fn = 0, 0
        draws = 15
        for _ in range(draws):
            noise = rng.uniform(-eps, eps, size=len(edges)).astype(np.float32)
            ab, an = _build_adjs(np.clip(t_base + noise, 0.0, 1.0))
            for u, v, pb0, pn0 in pairs:
                if _dijkstra_shortest(ab, u, v) != pb0:
                    fb += 1
                if _dijkstra_bottleneck_max(an, u, v) != pn0:
                    fn += 1
        tot = max(1, draws * len(pairs))
        n7_rows.append({
            "epsilon": eps,
            "binary_path_flip_rate": round(fb / tot, 4),
            "neutrosophic_minmax_path_flip_rate": round(fn / tot, 4),
            "delta_flip_neu_minus_bin": round((fn - fb) / tot, 4),
        })

    return {
        "C1_public_384d_retrieval": {
            "n_queries": len(queries),
            "matched_top5_mean_cos": round(float(np.mean(matched_top5)), 4),
            "mismatched_top5_mean_cos": round(float(np.mean(mismatched_top5)), 4),
            "u_stat": float(u_c1),
            "p_value_greater": float(p_c1),
            "verdict": "H1_PUBLIC_384D_RETRIEVAL_CONFIRMED" if p_c1 < 0.01 else "H0_NULL",
        },
        "N3_public_3region_boundary_stability": {
            "total_perturbations": tot_p,
            "binary_threshold_flip_rate": round(flips_b / max(1, tot_p), 5),
            "neutrosophic_SUO_hard_flip_rate": round(flips_t_hard / max(1, tot_p), 5),
            "delta_flip_rate": round((flips_t_hard - flips_b) / max(1, tot_p), 5),
            "verdict": "H1_PUBLIC_STABILITY_CONFIRMED" if (flips_t_hard - flips_b) / max(1, tot_p) <= -0.02 else "H0_NO_ADVANTAGE",
        },
        "N7_public_op25_8_path_stability": {
            "n_conf_nodes": n_nodes,
            "n_edges": len(edges),
            "n_pairs": len(pairs),
            "by_epsilon": n7_rows,
            "verdict": "H0_OP25_8_REFUTED_PUBLICLY_REPLICATED" if all(r["delta_flip_neu_minus_bin"] > 0 for r in n7_rows) else "MIXED",
        },
    }


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    rows = []
    rows.extend(_collect_braingpt_neuro(max_rows=1200))
    rows.extend(_collect_pubmedqa(max_rows=800))
    rows.extend(_collect_europe_pmc_ccby(max_rows=300))

    df = pd.DataFrame(rows)
    print(f"Collected {len(df)} open-licensed documents: {dict(Counter(df['domain']))}")

    model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2", device="cpu")
    emb = model.encode(df["text"].tolist(), batch_size=64, normalize_embeddings=True, convert_to_numpy=True, show_progress_bar=False)
    emb_f16 = emb.astype(np.float16)

    df_out = df.copy()
    df_out["vector_384"] = [v.tolist() for v in emb_f16]
    pq_path = OUT_DIR / "public_bio_neuro_chunks_384d.parquet"
    npy_path = OUT_DIR / "embeddings_384.npy"
    df_out.to_parquet(pq_path, index=False)
    np.save(npy_path, emb_f16)

    manifest = {
        "n_documents": len(df),
        "encoder": "sentence-transformers/all-MiniLM-L6-v2 (Apache-2.0, 384D, L2-normalized)",
        "domains": dict(Counter(df["domain"])),
        "licenses": dict(Counter(df["license"])),
        "sources": dict(Counter(df["source_dataset"])),
        "files": [pq_path.name, npy_path.name],
    }
    (OUT_DIR / "license_manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    rep = _replicate_c1_n3_n7(df, emb.astype(np.float32), model)
    full_out = {"corpus_manifest": manifest, "public_replications": rep}
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(full_out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {pq_path} ({len(df)} rows) and {OUT_JSON}")
    print("C-1 public:", rep["C1_public_384d_retrieval"])
    print("N-3 public:", rep["N3_public_3region_boundary_stability"])
    print("N-7 public:", rep["N7_public_op25_8_path_stability"]["verdict"], rep["N7_public_op25_8_path_stability"]["by_epsilon"])


if __name__ == "__main__":
    main()
