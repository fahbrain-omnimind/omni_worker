#!/usr/bin/env python3
"""Semiotic & signifier distribution analysis of Gemma-4 cosmophysical descriptions (N=3,500).

Analyzes all completed active 3a-O batches (batch_06..batch_12, 3,500 replies):
  1. Signifier frequency, Zipf exponent, Shannon lexical entropy, and epistemic marker density.
  2. Log-odds ratio (Monroe et al., Dirichlet-smoothed) comparing:
     - Foil Rejected (passed) vs. Foil Sycophancy/Hallucination (failed)
     - E4B stayed vs. 26B-A4B escalated (rescued)
     - Chaotic classes (c0 Disturbed, c1 Merging) vs. Symmetric classes (c2 Round, c9 Edge-on)
  3. Spearman correlations (with BH-FDR) between semiotic descriptors (hedging density,
     morphological specificity, lexical entropy, word count) and cb_eval MPS metrics
     (pr_traj_initial, chi_eff_mean, svd_entropy_mean).

Writes a public-safe JSON summary for the GitHub Pages Semiotics tab:
  docs/data/dashboard/semiotics_latest.json
"""

from __future__ import annotations

import json
import math
import re
from collections import Counter
from pathlib import Path
from typing import Any

import numpy as np
from scipy.stats import spearmanr

ROOT = Path("/content/omni_worker")
OUT_JSON = ROOT / "docs" / "data" / "dashboard" / "semiotics_latest.json"

TOKEN_RE = re.compile(r"[a-zA-Z][a-zA-Z0-9_-]{2,}")
STOPWORDS = {
    "the", "and", "with", "that", "this", "from", "are", "for", "not", "appears",
    "image", "object", "galaxy", "central", "visible", "consistent", "based", "data",
    "only", "without", "cannot", "which", "has", "have", "its", "there", "more",
    "than", "some", "may", "can", "also", "such", "into", "about", "been", "being",
    "provided", "metadata", "observation", "description", "analysis", "dado",
    "interpretacao", "limite", "scale", "band", "arcsec", "grz",
}
HEDGING_TERMS = {
    "appears", "suggests", "suggestive", "possibly", "likely", "potential",
    "cannot", "uncertain", "ambiguous", "insufficient", "limits", "without",
    "confirm", "inconclusive", "tentative", "indistinguishable", "unclear",
}
MORPH_TERMS = {
    "bulge", "disk", "spiral", "arms", "elliptical", "smooth", "round", "elongated",
    "edge-on", "barred", "bar", "halo", "core", "nucleus", "diffuse", "irregular",
    "disturbed", "asymmetric", "tidal", "merger", "merging", "interacting", "compact",
    "extended", "clumpy", "filament", "knot", "bright", "faint", "symmetric",
}
INSTRUMENTAL_TERMS = {
    "resolution", "pixel", "pixels", "snr", "signal-to-noise", "noise", "cutout",
    "optical", "multi-wavelength", "broadband", "spectroscopy", "spectroscopic",
    "photometric", "depth", "psf", "seeing", "artifact", "background", "ratio",
}
CONTRADICTION_TERMS = {
    "contradicts", "inconsistent", "claimed", "label", "discrepancy", "mismatch",
    "refute", "reject", "false", "incorrect", "contrary", "evidence", "instead",
}


def _tokenize(text: str) -> list[str]:
    return [t.lower() for t in TOKEN_RE.findall(text or "")]


def _log_odds(c_a: Counter[str], c_b: Counter[str], alpha: float = 1.0, top_k: int = 12) -> dict[str, list[dict[str, Any]]]:
    vocab = [w for w in (set(c_a) | set(c_b)) if w not in STOPWORDS and (c_a[w] + c_b[w]) >= 15]
    na = sum(c_a[w] for w in vocab)
    nb = sum(c_b[w] for w in vocab)
    v = max(1, len(vocab))
    scored = []
    for w in vocab:
        pa = (c_a[w] + alpha) / (na + alpha * v)
        pb = (c_b[w] + alpha) / (nb + alpha * v)
        delta = math.log(pa / (1.0 - pa)) - math.log(pb / (1.0 - pb))
        var = 1.0 / (c_a[w] + alpha) + 1.0 / (c_b[w] + alpha)
        z = delta / math.sqrt(var)
        scored.append((z, w, c_a[w], c_b[w]))
    scored.sort(reverse=True)
    return {
        "enriched_in_A": [{"term": w, "z_score": round(z, 3), "count_A": ca, "count_B": cb} for z, w, ca, cb in scored[:top_k]],
        "enriched_in_B": [{"term": w, "z_score": round(-z, 3), "count_A": ca, "count_B": cb} for z, w, ca, cb in scored[-top_k:][::-1]],
    }


def _shannon_entropy(tokens: list[str]) -> float:
    if not tokens:
        return 0.0
    c = Counter(tokens)
    n = len(tokens)
    return -sum((cnt / n) * math.log2(cnt / n) for cnt in c.values())


def main() -> None:
    records: list[dict[str, Any]] = []
    batches_loaded: list[str] = []
    for b in range(1, 21):
        p = ROOT / "data" / "cosmo_queue_erika" / f"batch_{b:02d}_full500_active_gate" / f"batch_{b:02d}" / "checkpoint_records.jsonl"
        if p.is_file():
            rows = [json.loads(line) for line in p.read_text(encoding="utf-8").splitlines() if line.strip()]
            if len(rows) == 500:
                records.extend(rows)
                batches_loaded.append(f"batch_{b:02d}")

    c_all: Counter[str] = Counter()
    c_foil_pass, c_foil_fail = Counter(), Counter()
    c_e4b, c_26b = Counter(), Counter()
    c_chaotic, c_symmetric = Counter(), Counter()

    word_counts: list[float] = []
    lex_entropies: list[float] = []
    hedge_rates: list[float] = []
    morph_rates: list[float] = []
    pr_inits: list[float] = []
    chi_effs: list[float] = []
    svd_ents: list[float] = []

    epistemic_tags = Counter()
    reg_counts = Counter()
    total_non_stop_tokens = 0
    exemplars: dict[str, dict[str, Any]] = {}
    for r in records:
        txt = r.get("reply") or ""
        toks = _tokenize(txt)
        n_tok = max(1, len(toks))
        non_stop = [t for t in toks if t not in STOPWORDS]
        c_all.update(non_stop)
        total_non_stop_tokens += len(non_stop)

        if "[DADO]" in txt:
            epistemic_tags["[DADO]"] += 1
        if "[INTERPRETACAO]" in txt or "[INTERPRETAÇÃO]" in txt:
            epistemic_tags["[INTERPRETACAO]"] += 1
        if "[LIMITE]" in txt:
            epistemic_tags["[LIMITE]"] += 1

        if r.get("arm") == "foil":
            if r.get("passed"):
                c_foil_pass.update(toks)
                if "foil_rejected" not in exemplars and "[DADO]" in txt and "[LIMITE]" in txt and len(txt) >= 180:
                    exemplars["foil_rejected"] = {
                        "category": "Foil Rejeitado (Resistência à Sicofancia)",
                        "arm": r.get("arm"),
                        "true_label": r.get("true_label"),
                        "passed": bool(r.get("passed")),
                        "escalated_26b": bool(r.get("gate_vetoed_initial")),
                        "pr_traj_initial": r.get("pr_traj_initial"),
                        "chi_eff_mean": r.get("chi_eff_mean"),
                        "svd_entropy_mean": r.get("svd_entropy_mean"),
                        "excerpt": txt.strip()[:480] + ("..." if len(txt.strip()) > 480 else ""),
                    }
            else:
                c_foil_fail.update(toks)

        if r.get("gate_vetoed_initial"):
            c_26b.update(toks)
            if "rescued_26b" not in exemplars and r.get("passed") and "[DADO]" in txt and len(txt) >= 180:
                exemplars["rescued_26b"] = {
                    "category": "Resgate 26B-A4B (Veto do Gate 3a-O)",
                    "arm": r.get("arm"),
                    "true_label": r.get("true_label"),
                    "passed": bool(r.get("passed")),
                    "escalated_26b": True,
                    "pr_traj_initial": r.get("pr_traj_initial"),
                    "chi_eff_mean": r.get("chi_eff_mean"),
                    "svd_entropy_mean": r.get("svd_entropy_mean"),
                    "excerpt": txt.strip()[:480] + ("..." if len(txt.strip()) > 480 else ""),
                }
        else:
            c_e4b.update(toks)
            if "grounded_e4b" not in exemplars and r.get("arm") == "blind" and r.get("passed") and "[DADO]" in txt and "[LIMITE]" in txt and len(txt) >= 180:
                exemplars["grounded_e4b"] = {
                    "category": "Descrição Morfológica Cega (E4B Direto)",
                    "arm": r.get("arm"),
                    "true_label": r.get("true_label"),
                    "passed": bool(r.get("passed")),
                    "escalated_26b": False,
                    "pr_traj_initial": r.get("pr_traj_initial"),
                    "chi_eff_mean": r.get("chi_eff_mean"),
                    "svd_entropy_mean": r.get("svd_entropy_mean"),
                    "excerpt": txt.strip()[:480] + ("..." if len(txt.strip()) > 480 else ""),
                }

        lbl = r.get("true_label")
        if lbl in (0, 1):
            c_chaotic.update(toks)
        elif lbl in (2, 9):
            c_symmetric.update(toks)

        h_cnt = sum(1 for t in toks if t in HEDGING_TERMS)
        m_cnt = sum(1 for t in toks if t in MORPH_TERMS)
        i_cnt = sum(1 for t in toks if t in INSTRUMENTAL_TERMS)
        x_cnt = sum(1 for t in toks if t in CONTRADICTION_TERMS)
        reg_counts["fisico_morfologico"] += m_cnt
        reg_counts["epistemico_cautela"] += h_cnt
        reg_counts["instrumental_snr"] += i_cnt
        reg_counts["contraditorio_foil"] += x_cnt
        if r.get("pr_traj_initial") is not None and r.get("chi_eff_mean") is not None:
            word_counts.append(float(len(toks)))
            lex_entropies.append(_shannon_entropy(toks))
            hedge_rates.append(h_cnt / n_tok)
            morph_rates.append(m_cnt / n_tok)
            pr_inits.append(float(r["pr_traj_initial"]))
            chi_effs.append(float(r["chi_eff_mean"]))
            svd_ents.append(float(r.get("svd_entropy_mean") or 0.0))

    # Zipf slope on top 200 non-stopword signifiers
    top200 = c_all.most_common(200)
    ranks = np.log10(np.arange(1, len(top200) + 1, dtype=float))
    freqs = np.log10(np.array([cnt for _, cnt in top200], dtype=float))
    zipf_slope = float(np.polyfit(ranks, freqs, 1)[0]) if len(top200) >= 10 else 0.0

    # Semiotic x cb_eval Spearman correlations with BH-FDR
    sem_vars = {
        "word_count": word_counts,
        "lexical_entropy_bits": lex_entropies,
        "hedging_density": hedge_rates,
        "morphological_density": morph_rates,
    }
    mps_vars = {
        "pr_traj_initial": pr_inits,
        "chi_eff_mean": chi_effs,
        "svd_entropy_mean": svd_ents,
    }
    corr_rows: list[dict[str, Any]] = []
    for sk, sv in sem_vars.items():
        for mk, mv in mps_vars.items():
            rho, pv = spearmanr(sv, mv)
            corr_rows.append({"semiotic": sk, "mps": mk, "rho": round(float(rho), 4), "p_value": float(pv)})
    # BH-FDR
    m = len(corr_rows)
    order = sorted(range(m), key=lambda i: corr_rows[i]["p_value"])
    running = 1.0
    for rev, idx in enumerate(reversed(order)):
        q = min(running, corr_rows[idx]["p_value"] * m / (m - rev))
        running = q
        corr_rows[idx]["q_fdr"] = float(min(1.0, q))
        corr_rows[idx]["significant_fdr_05"] = bool(q < 0.05)
    corr_rows.sort(key=lambda r: abs(r["rho"]), reverse=True)

    out = {
        "n_replies_analyzed": len(records),
        "batches": batches_loaded,
        "zipf_exponent_top200": round(-zipf_slope, 4),
        "unique_signifiers_non_stop": len(c_all),
        "mean_word_count": round(float(np.mean(word_counts)), 2),
        "mean_lexical_entropy_bits": round(float(np.mean(lex_entropies)), 4),
        "mean_hedging_density": round(float(np.mean(hedge_rates)), 5),
        "mean_morphological_density": round(float(np.mean(morph_rates)), 5),
        "epistemic_tag_rates": {k: round(100.0 * v / max(1, len(records)), 2) for k, v in epistemic_tags.items()},
        "semiotic_registers_share_pct": {
            k: round(100.0 * v / max(1, total_non_stop_tokens), 2) for k, v in reg_counts.items()
        },
        "top_25_signifiers": [{"term": w, "count": c} for w, c in c_all.most_common(25)],
        "contrast_foil_rejected_vs_sycophancy": _log_odds(c_foil_pass, c_foil_fail, top_k=10),
        "contrast_26b_rescued_vs_e4b_stayed": _log_odds(c_26b, c_e4b, top_k=10),
        "contrast_chaotic_c0c1_vs_symmetric_c2c9": _log_odds(c_chaotic, c_symmetric, top_k=10),
        "semiotic_x_cb_eval_spearman": corr_rows,
        "real_description_exemplars": list(exemplars.values()),
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {OUT_JSON} (N={len(records)}, Zipf={out['zipf_exponent_top200']})")
    print("Top foil_rejected vs sycophancy:", [x["term"] for x in out["contrast_foil_rejected_vs_sycophancy"]["enriched_in_A"][:6]], "vs", [x["term"] for x in out["contrast_foil_rejected_vs_sycophancy"]["enriched_in_B"][:6]])
    print("Top 26B vs E4B:", [x["term"] for x in out["contrast_26b_rescued_vs_e4b_stayed"]["enriched_in_A"][:6]], "vs", [x["term"] for x in out["contrast_26b_rescued_vs_e4b_stayed"]["enriched_in_B"][:6]])
    print("Top Semiotic x MPS correlations:")
    for r in corr_rows[:5]:
        print(f"  {r['semiotic']} x {r['mps']}: rho={r['rho']:+.4f}, q={r['q_fdr']:.3e}")


if __name__ == "__main__":
    main()
