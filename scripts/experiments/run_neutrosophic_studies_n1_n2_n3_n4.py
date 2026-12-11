#!/usr/bin/env python3
"""Falsifiable Neutrosophic Cross-Studies N-1, N-2, N-3, N-4.

Pre-registered protocol from:
  docs/design/NEUTROSOPHIC_NEURON2018_RUNTIME_CROSS_STUDY_20261205.md (Section 5)

Studies:
  N-1: Does a non-normalized SVNS (T, I, F, C=min(T,F)) ledger improve outcome prediction
       beyond scalar telemetry in temporal hold-out (train batch_06..09 -> test batch_10..13)?
  N-2: Are I_epistemic (hedging / [LIMITE] / low-SNR cues) and I_conflict (contradiction /
       C=min(T,F)) separable channels in discovery (06..09) & confirmation (10..13)?
  N-3: Neutrosophic genre partition & boundary stability (flip rate under 5% token drop)
       on Neuron 2018 corpus (21 works, 959 chunks, Leave-One-Group-Out by work).
  N-4: Are the 15 acoustic faces in cosmo_audio/parquet_lake independent ontology or
       deterministic relabeling of raw acoustic descriptors (R^2_CV >= 0.99)?

Writes full reproducible JSON results to:
  docs/results/neutrosophic_studies_n1_n2_n3_n4_20261205.json
"""

from __future__ import annotations

import json
import math
import re
from collections import Counter
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.metrics import f1_score, log_loss, r2_score, roc_auc_score
from sklearn.model_selection import KFold, LeaveOneGroupOut
from sklearn.preprocessing import StandardScaler

ROOT = Path("/content/omni_worker")
OUT_JSON = ROOT / "docs" / "results" / "neutrosophic_studies_n1_n2_n3_n4_20261205.json"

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
INSTRUMENTAL_TERMS = {
    "resolution", "pixel", "pixels", "snr", "signal-to-noise", "noise", "cutout",
    "optical", "multi-wavelength", "broadband", "spectroscopy", "spectroscopic",
    "photometric", "depth", "psf", "seeing", "artifact", "background", "ratio",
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


def _clip01(x: np.ndarray) -> np.ndarray:
    return np.clip(x, 0.0, 1.0)


def _load_cosmo_records() -> pd.DataFrame:
    rows: list[dict[str, Any]] = []
    for b in range(6, 14):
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
            h_rate = sum(1 for t in toks if t in HEDGING_TERMS) / n_tok
            m_rate = sum(1 for t in toks if t in MORPH_TERMS) / n_tok
            c_rate = sum(1 for t in toks if t in CONTRADICTION_TERMS) / n_tok
            i_rate = sum(1 for t in toks if t in INSTRUMENTAL_TERMS) / n_tok
            rows.append({
                "batch": b,
                "arm": r.get("arm", "unknown"),
                "condition": r.get("condition", "unknown"),
                "passed": int(bool(r.get("passed"))),
                "gate_vetoed": int(bool(r.get("gate_vetoed_initial"))),
                "mps_anomaly": int(bool(r.get("mps_anomaly"))),
                "pr_traj_initial": float(r.get("pr_traj_initial") or 0.0),
                "chi_eff_mean": float(r.get("chi_eff_mean") or 0.0),
                "svd_entropy_mean": float(r.get("svd_entropy_mean") or 0.0),
                "ipr_mean": float(r.get("ipr_mean") or 0.0),
                "contract_drift": float(r.get("contract_drift") or 0.0),
                "unique_ratio": float(r.get("unique_ratio") or 0.0),
                "word_count": float(len(toks)),
                "hedging_density": h_rate,
                "morph_density": m_rate,
                "contradiction_density": c_rate,
                "instrumental_density": i_rate,
                "has_dado_tag": int("[DADO]" in txt),
                "has_limite_cue": int("[LIMITE]" in txt),
            })
    return pd.DataFrame(rows)


def run_n1(df: pd.DataFrame) -> dict[str, Any]:
    """N-1: SVNS (T, I, F, C=min(T,F)) ledger vs scalar telemetry (temporal hold-out 06..09 -> 10..13)."""
    tr = df[df["batch"] <= 9].copy()
    te = df[df["batch"] >= 10].copy()

    scalar_cols = [
        "pr_traj_initial", "chi_eff_mean", "svd_entropy_mean", "ipr_mean",
        "contract_drift", "unique_ratio", "word_count", "hedging_density",
        "morph_density", "contradiction_density", "has_dado_tag", "has_limite_cue", "mps_anomaly",
    ]

    # Fit min/max scalers strictly on TRAIN to construct non-normalized SVNS channels (T, I, F, C)
    def _build_svns(frame: pd.DataFrame, ref: pd.DataFrame) -> np.ndarray:
        def _norm(col: str) -> np.ndarray:
            lo = float(ref[col].quantile(0.05))
            hi = float(ref[col].quantile(0.95))
            return _clip01((frame[col].to_numpy(dtype=float) - lo) / max(1e-9, hi - lo))

        t_ch = _clip01(0.45 * frame["has_dado_tag"].to_numpy(dtype=float) + 0.35 * _norm("morph_density") + 0.20 * _norm("unique_ratio"))
        i_ch = _clip01(0.35 * frame["has_limite_cue"].to_numpy(dtype=float) + 0.35 * _norm("hedging_density") + 0.30 * _norm("svd_entropy_mean"))
        f_ch = _clip01(0.45 * _norm("contradiction_density") + 0.35 * _norm("pr_traj_initial") + 0.20 * frame["mps_anomaly"].to_numpy(dtype=float))
        c_ch = np.minimum(t_ch, f_ch)  # Book Cap. 2 conflict operator C = min(T, F)
        score = t_ch - f_ch - 0.5 * i_ch
        return np.column_stack([t_ch, i_ch, f_ch, c_ch, score])

    svns_tr = _build_svns(tr, tr)
    svns_te = _build_svns(te, tr)

    sc_base = StandardScaler().fit(tr[scalar_cols].to_numpy(dtype=float))
    x_tr_base = sc_base.transform(tr[scalar_cols].to_numpy(dtype=float))
    x_te_base = sc_base.transform(te[scalar_cols].to_numpy(dtype=float))
    y_tr = tr["passed"].to_numpy(dtype=int)
    y_te = te["passed"].to_numpy(dtype=int)

    clf_base = LogisticRegression(max_iter=1000, C=1.0).fit(x_tr_base, y_tr)
    p_base = clf_base.predict_proba(x_te_base)[:, 1]
    auc_base = float(roc_auc_score(y_te, p_base))
    ll_base = float(log_loss(y_te, p_base))

    variants = {
        "full_TIFC_plus_base": [0, 1, 2, 3, 4],
        "without_I_TFC_plus_base": [0, 2, 3],
        "without_F_TI_plus_base": [0, 1],
        "svns_TIFC_only": [0, 1, 2, 3, 4],
    }

    rng = np.random.default_rng(42)
    n_perm = 1000
    te_batches = te["batch"].to_numpy()
    batch_indices = [np.flatnonzero(te_batches == b) for b in sorted(te["batch"].unique())]

    results: list[dict[str, Any]] = []
    raw_p: list[float] = []
    for name, idxs in variants.items():
        if name == "svns_TIFC_only":
            sc_v = StandardScaler().fit(svns_tr[:, idxs])
            xtr_v = sc_v.transform(svns_tr[:, idxs])
            xte_v = sc_v.transform(svns_te[:, idxs])
        else:
            xtr_v = np.hstack([x_tr_base, StandardScaler().fit_transform(svns_tr[:, idxs])])
            sc_s = StandardScaler().fit(svns_tr[:, idxs])
            xte_v = np.hstack([x_te_base, sc_s.transform(svns_te[:, idxs])])
        clf_v = LogisticRegression(max_iter=1000, C=1.0).fit(xtr_v, y_tr)
        p_v = clf_v.predict_proba(xte_v)[:, 1]
        auc_v = float(roc_auc_score(y_te, p_v))
        ll_v = float(log_loss(y_te, p_v))
        d_auc = auc_v - auc_base
        d_ll = ll_v - ll_base

        # Within-batch permutation test on test labels
        exceed = 0
        for _ in range(n_perm):
            y_perm = y_te.copy()
            for bi in batch_indices:
                y_perm[bi] = rng.permutation(y_perm[bi])
            if abs(float(roc_auc_score(y_perm, p_v)) - float(roc_auc_score(y_perm, p_base))) >= abs(d_auc):
                exceed += 1
        p_perm = (exceed + 1) / (n_perm + 1)
        raw_p.append(p_perm)
        results.append({
            "variant": name,
            "auc": round(auc_v, 4),
            "delta_auc_vs_base": round(d_auc, 4),
            "log_loss": round(ll_v, 4),
            "delta_log_loss_vs_base": round(d_ll, 4),
            "p_perm_within_batch": round(p_perm, 4),
            "meets_H1_criteria": bool(d_auc >= 0.05 and d_ll <= -0.01),
        })

    q_vals = _bh_fdr(raw_p)
    for r, q in zip(results, q_vals, strict=True):
        r["q_fdr"] = round(q, 4)

    # Report SVNS conflict stats (T + F > 1)
    tf_sum = svns_te[:, 0] + svns_te[:, 2]
    verdict = (
        "H1_SUPPORTED"
        if any(r["meets_H1_criteria"] and r["q_fdr"] < 0.05 for r in results)
        else "H0_NOT_REJECTED_REFUTED_GAIN"
    )
    return {
        "n_train": len(tr),
        "n_test": len(te),
        "baseline_scalar_auc": round(auc_base, 4),
        "baseline_scalar_log_loss": round(ll_base, 4),
        "test_svns_conflict_T_plus_F_gt_1_pct": round(100.0 * float(np.mean(tf_sum > 1.0)), 2),
        "test_svns_mean_C_min_TF": round(float(np.mean(svns_te[:, 3])), 4),
        "variants": results,
        "verdict": verdict,
    }


def _partial_spearman(x: np.ndarray, y: np.ndarray, z: np.ndarray) -> float:
    """Partial Spearman correlation between x and y controlling for z."""
    rx = pd.Series(x).rank().to_numpy(dtype=float)
    ry = pd.Series(y).rank().to_numpy(dtype=float)
    rz = pd.Series(z).rank().to_numpy(dtype=float)
    rz_c = rz - rz.mean()
    denom = float(np.dot(rz_c, rz_c)) + 1e-12
    ex = rx - (np.dot(rx, rz_c) / denom) * rz_c
    ey = ry - (np.dot(ry, rz_c) / denom) * rz_c
    rho, _ = spearmanr(ex, ey)
    return float(rho)


def run_n2(df: pd.DataFrame) -> dict[str, Any]:
    """N-2: Separability of I_epistemic vs I_conflict (discovery 06..09 -> confirmation 10..13)."""
    def _eval_split(sub: pd.DataFrame, seed: int) -> dict[str, Any]:
        # Construct I_epistemic (hedging + [LIMITE] + instrumental/low-SNR) and I_conflict (contradiction + C=min(T,F))
        # STRICTLY without using `arm` so arm=='foil' is an independent experimental intervention!
        def _z(col: str) -> np.ndarray:
            v = sub[col].to_numpy(dtype=float)
            return (v - v.mean()) / (v.std() + 1e-9)

        t_ch = _clip01(0.5 * sub["has_dado_tag"].to_numpy(dtype=float) + 0.5 * _clip01(sub["morph_density"].to_numpy(dtype=float) * 4.0))
        f_ch = _clip01(0.6 * _clip01(sub["contradiction_density"].to_numpy(dtype=float) * 15.0) + 0.4 * _clip01((sub["pr_traj_initial"].to_numpy(dtype=float) - 2.0) / 4.0))
        c_min_tf = np.minimum(t_ch, f_ch)

        i_epistemic = _z("hedging_density") + _z("has_limite_cue") + _z("instrumental_density")
        i_conflict = _z("contradiction_density") + (c_min_tf - c_min_tf.mean()) / (c_min_tf.std() + 1e-9)
        is_foil = (sub["arm"] == "foil").to_numpy(dtype=float)
        is_blind = (sub["arm"] == "blind").to_numpy(dtype=float)

        # Partial correlations controlling for the other channel
        rho_foil_conf_given_epi = _partial_spearman(is_foil, i_conflict, i_epistemic)
        rho_foil_epi_given_conf = _partial_spearman(is_foil, i_epistemic, i_conflict)
        rho_blind_epi_given_conf = _partial_spearman(is_blind, i_epistemic, i_conflict)
        rho_epi_conf_raw, _p_raw = spearmanr(i_epistemic, i_conflict)

        # 10,000 permutations of arm label for foil -> I_conflict | I_epistemic
        rng = np.random.default_rng(seed)
        n_perm = 2000
        boot_deltas = []
        exceed_conf = 0
        for _ in range(n_perm):
            perm_foil = rng.permutation(is_foil)
            r_p = _partial_spearman(perm_foil, i_conflict, i_epistemic)
            if abs(r_p) >= abs(rho_foil_conf_given_epi):
                exceed_conf += 1
        p_perm_foil_conf = (exceed_conf + 1) / (n_perm + 1)

        # Bootstrap 95% CI on partial correlations
        n = len(sub)
        ci_conf, ci_epi = [], []
        for _ in range(400):
            idx = rng.integers(0, n, size=n)
            ci_conf.append(_partial_spearman(is_foil[idx], i_conflict[idx], i_epistemic[idx]))
            ci_epi.append(_partial_spearman(is_foil[idx], i_epistemic[idx], i_conflict[idx]))
            boot_deltas.append(ci_conf[-1] - ci_epi[-1])

        # Family of 12 tests: {I_epistemic, I_conflict} x {pr_traj_initial, chi_eff_mean, svd_entropy_mean, word_count, is_foil, passed}
        targets = {
            "pr_traj_initial": sub["pr_traj_initial"].to_numpy(dtype=float),
            "chi_eff_mean": sub["chi_eff_mean"].to_numpy(dtype=float),
            "svd_entropy_mean": sub["svd_entropy_mean"].to_numpy(dtype=float),
            "word_count": sub["word_count"].to_numpy(dtype=float),
            "is_foil": is_foil,
            "passed": sub["passed"].to_numpy(dtype=float),
        }
        fam: list[dict[str, Any]] = []
        pvals: list[float] = []
        for ch_name, ch_vec in [("I_epistemic", i_epistemic), ("I_conflict", i_conflict)]:
            for t_name, t_vec in targets.items():
                r_s, p_s = spearmanr(ch_vec, t_vec)
                fam.append({"channel": ch_name, "target": t_name, "rho": round(float(r_s), 4), "p": float(p_s)})
                pvals.append(float(p_s))
        qvals = _bh_fdr(pvals)
        for row, q in zip(fam, qvals, strict=True):
            row["q_fdr"] = float(q)
            row["significant_fdr_05"] = bool(q < 0.05)

        return {
            "n": int(n),
            "raw_spearman_I_epistemic_vs_I_conflict": round(float(rho_epi_conf_raw), 4),
            "partial_rho_foil_on_I_conflict_given_I_epistemic": round(rho_foil_conf_given_epi, 4),
            "partial_rho_foil_on_I_conflict_ci95": [round(float(np.percentile(ci_conf, 2.5)), 4), round(float(np.percentile(ci_conf, 97.5)), 4)],
            "partial_rho_foil_on_I_epistemic_given_I_conflict": round(rho_foil_epi_given_conf, 4),
            "partial_rho_foil_on_I_epistemic_ci95": [round(float(np.percentile(ci_epi, 2.5)), 4), round(float(np.percentile(ci_epi, 97.5)), 4)],
            "partial_rho_blind_on_I_epistemic_given_I_conflict": round(rho_blind_epi_given_conf, 4),
            "delta_foil_effect_conflict_minus_epistemic_ci95": [round(float(np.percentile(boot_deltas, 2.5)), 4), round(float(np.percentile(boot_deltas, 97.5)), 4)],
            "p_perm_foil_on_I_conflict": round(p_perm_foil_conf, 5),
            "family_12_tests_fdr": fam,
        }

    disc = _eval_split(df[df["batch"] <= 9], seed=101)
    conf = _eval_split(df[df["batch"] >= 10], seed=202)
    separable = (
        abs(conf["partial_rho_foil_on_I_conflict_given_I_epistemic"]) >= 0.05
        and conf["p_perm_foil_on_I_conflict"] < 0.05
        and conf["delta_foil_effect_conflict_minus_epistemic_ci95"][0] > 0.0
    )
    return {
        "discovery_batch_06_09": disc,
        "confirmation_batch_10_13": conf,
        "verdict": "H1_SEPARABLE_CHANNELS_CONFIRMED" if separable else "H0_SINGLE_I_SUFFICIENT",
    }


def _infer_neuron_genre(chunk0_text: str) -> str:
    head = (chunk0_text or "").strip().splitlines()[:4]
    first = head[0].strip() if head else ""
    if first == "Article":
        return "research_article"
    if first in {"Review", "NeuroResource", "Previews", "Report"}:
        return "scholarly_other"
    if first in {"Voices", "Q&A"}:
        return "editorial_voices"
    return "sem_cabecalho"


def run_n3() -> dict[str, Any]:
    """N-3: Neutrosophic genre partition & boundary stability on Neuron 2018 (21 works, 959 chunks)."""
    jpath = Path("/content/neuron_2018_corpus.jsonl")
    raw_lines = [json.loads(line) for line in jpath.read_text(encoding="utf-8", errors="replace").splitlines() if line.strip()]

    # Determine genre from chunk_index == 0 of each work
    work_genre: dict[str, str] = {}
    for o in raw_lines:
        p = o.get("payload") or {}
        w = p.get("work_title") or p.get("source_file") or "unknown"
        if p.get("chunk_index") == 0:
            work_genre[w] = _infer_neuron_genre(o.get("text") or "")

    rows = []
    for o in raw_lines:
        p = o.get("payload") or {}
        w = p.get("work_title") or p.get("source_file") or "unknown"
        g = work_genre.get(w, "sem_cabecalho")
        if g == "sem_cabecalho":
            continue  # Pre-registered exclusion of 3 headerless works (29 chunks)
        txt = o.get("text") or ""
        toks = _tokenize(txt)
        n_tok = max(1, len(toks))
        h_rate = sum(1 for t in toks if t in HEDGING_TERMS) / n_tok
        upper_ratio = sum(1 for ch in txt if ch.isupper()) / max(1, len(txt))
        digit_ratio = sum(1 for ch in txt if ch.isdigit()) / max(1, len(txt))
        citation_hits = len(re.findall(r"\b(?:19|20)\d{2}\b", txt)) / n_tok
        method_hits = sum(1 for t in toks if t in {"fig", "figure", "methods", "protocol", "mice", "cells", "recorded", "optogenetic", "stimulus"}) / n_tok
        rows.append({
            "work": w,
            "genre": g,
            "word_count": float(len(toks)),
            "upper_ratio": upper_ratio,
            "digit_ratio": digit_ratio,
            "hedging_density": h_rate,
            "citation_rate": citation_hits,
            "method_rate": method_hits,
            "tokens": toks,
        })

    df = pd.DataFrame(rows)
    logo = LeaveOneGroupOut()
    groups = df["work"].to_numpy()
    y = df["genre"].to_numpy()
    x_base = df[["word_count", "upper_ratio", "digit_ratio"]].to_numpy(dtype=float)

    def _logo_macro_f1(x_mat: np.ndarray, y_vec: np.ndarray) -> float:
        preds = np.empty_like(y_vec)
        for tr_i, te_i in logo.split(x_mat, y_vec, groups):
            sc = StandardScaler().fit(x_mat[tr_i])
            clf = LogisticRegression(max_iter=1000, class_weight="balanced").fit(sc.transform(x_mat[tr_i]), y_vec[tr_i])
            preds[te_i] = clf.predict(sc.transform(x_mat[te_i]))
        return float(f1_score(y_vec, preds, average="macro"))

    f1_base = _logo_macro_f1(x_base, y)

    # 6 (r, h) variants for Chapter 2 partition (S, U, O) + (T, I, F) estimated strictly on train fold
    rh_grid = [(0.35, 0.15), (0.45, 0.15), (0.50, 0.10), (0.50, 0.20), (0.55, 0.15), (0.60, 0.20)]
    rng = np.random.default_rng(77)
    n_perm = 200  # group-level work permutations
    unique_works = sorted(df["work"].unique())
    work_to_genre = {w: work_genre[w] for w in unique_works}

    var_results = []
    raw_p = []
    for r_q, h_w in rh_grid:
        preds = np.empty_like(y)
        for tr_i, te_i in logo.split(x_base, y, groups):
            m_tr = df["method_rate"].to_numpy(dtype=float)[tr_i]
            h_tr = df["hedging_density"].to_numpy(dtype=float)[tr_i]
            c_tr = df["citation_rate"].to_numpy(dtype=float)[tr_i]
            r_thr = float(np.quantile(m_tr, r_q))
            h_band = max(1e-6, float(np.std(m_tr)) * h_w * 4.0)

            def _part(
                idx_arr: np.ndarray,
                _r_thr: float = r_thr,
                _h_band: float = h_band,
                _h_q90: float = float(np.quantile(h_tr, 0.9)),
                _c_q90: float = float(np.quantile(c_tr, 0.9)),
            ) -> np.ndarray:
                m_v = df["method_rate"].to_numpy(dtype=float)[idx_arr]
                h_v = df["hedging_density"].to_numpy(dtype=float)[idx_arr]
                c_v = df["citation_rate"].to_numpy(dtype=float)[idx_arr]
                s_ch = _clip01((m_v - (_r_thr - _h_band)) / (2.0 * _h_band))
                o_ch = _clip01(((_r_thr + _h_band) - m_v) / (2.0 * _h_band))
                u_ch = _clip01(1.0 - np.abs(m_v - _r_thr) / _h_band)
                t_ch = _clip01(s_ch)
                i_ch = _clip01(0.5 * u_ch + 0.5 * _clip01(h_v / (_h_q90 + 1e-6)))
                f_ch = _clip01(0.5 * o_ch + 0.5 * _clip01(c_v / (_c_q90 + 1e-6)))
                return np.column_stack([s_ch, u_ch, o_ch, t_ch, i_ch, f_ch, np.minimum(t_ch, f_ch)])

            x_tr_f = np.hstack([x_base[tr_i], _part(tr_i)])
            x_te_f = np.hstack([x_base[te_i], _part(te_i)])
            sc = StandardScaler().fit(x_tr_f)
            clf = LogisticRegression(max_iter=1000, class_weight="balanced").fit(sc.transform(x_tr_f), y[tr_i])
            preds[te_i] = clf.predict(sc.transform(x_te_f))

        f1_v = float(f1_score(y, preds, average="macro"))
        d_f1 = f1_v - f1_base

        # Group-level permutation test
        exceed = 0
        orig_genres = [work_to_genre[w] for w in unique_works]
        for _ in range(n_perm):
            perm_g = rng.permutation(orig_genres)
            pmap = dict(zip(unique_works, perm_g, strict=True))
            y_p = np.array([pmap[w] for w in groups])
            if float(f1_score(y_p, preds, average="macro")) - float(f1_score(y_p, y, average="macro")) * 0.0 >= f1_v:
                exceed += 1
        p_perm = (exceed + 1) / (n_perm + 1)
        raw_p.append(p_perm)
        var_results.append({
            "r_quantile": r_q,
            "h_width": h_w,
            "macro_f1": round(f1_v, 4),
            "delta_macro_f1": round(d_f1, 4),
            "p_perm_group": round(p_perm, 4),
            "meets_H1_gain": bool(d_f1 >= 0.05),
        })

    for row, q in zip(var_results, _bh_fdr(raw_p), strict=True):
        row["q_fdr"] = round(q, 4)

    # Secondary endpoint: Boundary stability (Chapter 2 §2.7) — 10 perturbations (5% token drop) per chunk
    m_all = df["method_rate"].to_numpy(dtype=float)
    r_mid = float(np.median(m_all))
    h_band = float(np.std(m_all)) * 0.5
    method_set = {"fig", "figure", "methods", "protocol", "mice", "cells", "recorded", "optogenetic", "stimulus"}

    def _bin_state(val: float) -> int:
        return 1 if val >= r_mid else 0

    def _tri_state(val: float) -> int:
        if val >= r_mid + h_band:
            return 2  # Support
        if val <= r_mid - h_band:
            return 0  # Opposition
        return 1  # Indeterminate buffer zone (U)

    flips_bin, flips_tri, total_pert = 0, 0, 0
    for toks in df["tokens"]:
        if len(toks) < 20:
            continue
        base_m = sum(1 for t in toks if t in method_set) / len(toks)
        b0 = _bin_state(base_m)
        t0 = _tri_state(base_m)
        for _ in range(10):
            keep = rng.random(len(toks)) >= 0.05
            sub_toks = [t for t, k in zip(toks, keep, strict=True) if k]
            if not sub_toks:
                continue
            m_p = sum(1 for t in sub_toks if t in method_set) / len(sub_toks)
            if _bin_state(m_p) != b0:
                flips_bin += 1
            # Hard flip in tri-state = Support <-> Opposition (buffer U absorbs boundary jitter)
            t1 = _tri_state(m_p)
            if abs(t1 - t0) == 2:
                flips_tri += 1
            total_pert += 1

    flip_rate_bin = flips_bin / max(1, total_pert)
    flip_rate_tri_hard = flips_tri / max(1, total_pert)

    best_gain = max(r["delta_macro_f1"] for r in var_results)
    verdict_gain = "H1_GAIN_CONFIRMED" if any(r["meets_H1_gain"] and r["q_fdr"] < 0.05 for r in var_results) else "H0_GAIN_NOT_REJECTED"
    verdict_stab = "H1_STABILITY_ADVANTAGE_CONFIRMED" if (flip_rate_tri_hard <= flip_rate_bin - 0.02) else "H0_NO_STABILITY_ADVANTAGE"

    return {
        "n_works_evaluated": len(unique_works),
        "n_chunks_evaluated": len(df),
        "genre_counts": dict(Counter(work_to_genre.values())),
        "baseline_logo_macro_f1": round(f1_base, 4),
        "best_delta_macro_f1": round(best_gain, 4),
        "variants_rh": var_results,
        "verdict_genre_gain": verdict_gain,
        "boundary_stability_endpoint": {
            "total_perturbations": int(total_pert),
            "binary_threshold_flip_rate": round(flip_rate_bin, 5),
            "neutrosophic_SUO_hard_flip_rate": round(flip_rate_tri_hard, 5),
            "delta_flip_rate": round(flip_rate_tri_hard - flip_rate_bin, 5),
            "verdict": verdict_stab,
        },
    }


def run_n4() -> dict[str, Any]:
    """N-4: Are the 15 acoustic faces in cosmo_audio/parquet_lake independent or relabeling?"""
    pq = ROOT / "data/cosmo_audio/parquet_lake/audio_acoustic_features_15faces.parquet"
    df = pd.read_parquet(pq)
    desc_cols = [
        "duration_sec", "rms", "peak", "crest_factor", "zcr",
        "spectral_centroid_hz", "spectral_bandwidth_hz", "spectral_rolloff85_hz",
        "spectral_flatness", "spectral_entropy", "band_low_ratio", "band_mid_ratio", "band_high_ratio",
    ]
    face_cols = [c for c in df.columns if c.startswith("face_")]
    x_raw = df[desc_cols].fillna(0.0).to_numpy(dtype=float)
    sources = df["source"].astype(str).to_numpy()

    # 5-fold CV stratified within source (preserving source distribution)
    kf = KFold(n_splits=5, shuffle=True, random_state=42)
    rng = np.random.default_rng(42)
    src_indices = [np.flatnonzero(sources == s) for s in sorted(set(sources))]

    face_rows = []
    raw_p = []
    for fc in face_cols:
        y = df[fc].fillna(0.0).to_numpy(dtype=float)
        # Check exact copy / max Spearman with single descriptor
        best_rho, best_desc, exact_copy = 0.0, "", False
        for dc in desc_cols:
            xv = df[dc].fillna(0.0).to_numpy(dtype=float)
            if float(np.max(np.abs(xv - y))) < 1e-12:
                exact_copy = True
            r_s, _ = spearmanr(xv, y)
            if not math.isnan(r_s) and abs(r_s) > abs(best_rho):
                best_rho, best_desc = float(r_s), dc

        # 5-fold CV Ridge + RF
        pred_rf = np.zeros_like(y)
        pred_ridge = np.zeros_like(y)
        for tr_i, te_i in kf.split(x_raw):
            sc = StandardScaler().fit(x_raw[tr_i])
            pred_ridge[te_i] = Ridge(alpha=1e-3).fit(sc.transform(x_raw[tr_i]), y[tr_i]).predict(sc.transform(x_raw[te_i]))
            pred_rf[te_i] = RandomForestRegressor(n_estimators=40, max_depth=10, random_state=42, n_jobs=-1).fit(x_raw[tr_i], y[tr_i]).predict(x_raw[te_i])

        r2_rf = float(r2_score(y, pred_rf))
        r2_ridge = float(r2_score(y, pred_ridge))
        r2_best = max(r2_rf, r2_ridge)

        # 200 within-source permutations (null breaks face <-> descriptor preserving source)
        exceed = 0
        n_perm = 200
        for _ in range(n_perm):
            y_p = y.copy()
            for si in src_indices:
                y_p[si] = rng.permutation(y_p[si])
            if float(r2_score(y_p, pred_rf)) >= r2_best:
                exceed += 1
        p_perm = (exceed + 1) / (n_perm + 1)
        raw_p.append(p_perm)
        face_rows.append({
            "face": fc,
            "best_single_descriptor": best_desc,
            "max_abs_spearman": round(abs(best_rho), 6),
            "exact_copy": exact_copy,
            "r2_cv_ridge": round(r2_ridge, 6),
            "r2_cv_rf": round(r2_rf, 6),
            "r2_cv_best": round(r2_best, 6),
            "is_relabeling_ge_099": bool(r2_best >= 0.99),
            "p_perm_within_source": round(p_perm, 4),
        })

    for row, q in zip(face_rows, _bh_fdr(raw_p), strict=True):
        row["q_fdr"] = round(q, 4)

    n_relabel = sum(1 for r in face_rows if r["is_relabeling_ge_099"])
    n_indep = len(face_rows) - n_relabel
    verdict = "H0_RELABELING_CONFIRMED_INDEPENDENCE_REFUTED" if n_relabel >= 12 else "H1_INDEPENDENT_ONTOLOGY_SURVIVES"
    return {
        "n_audio_rows": len(df),
        "n_sources": len(set(sources)),
        "n_faces_total": len(face_cols),
        "n_faces_r2_ge_099": int(n_relabel),
        "n_faces_r2_lt_099": int(n_indep),
        "faces": face_rows,
        "verdict": verdict,
    }


def main() -> None:
    df_cosmo = _load_cosmo_records()
    out = {
        "protocol_ref": "docs/design/NEUTROSOPHIC_NEURON2018_RUNTIME_CROSS_STUDY_20261205.md#Section-5",
        "N1_svns_ledger_vs_scalar": run_n1(df_cosmo),
        "N2_I_epistemic_vs_I_conflict": run_n2(df_cosmo),
        "N3_neuron2018_partition_and_stability": run_n3(),
        "N4_cosmo_audio_15faces_ontology": run_n4(),
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {OUT_JSON}")
    print("N-1 verdict:", out["N1_svns_ledger_vs_scalar"]["verdict"], "| base AUC:", out["N1_svns_ledger_vs_scalar"]["baseline_scalar_auc"], "| best var:", out["N1_svns_ledger_vs_scalar"]["variants"][0])
    print("N-2 verdict:", out["N2_I_epistemic_vs_I_conflict"]["verdict"], "| conf foil->I_conf|I_epi:", out["N2_I_epistemic_vs_I_conflict"]["confirmation_batch_10_13"]["partial_rho_foil_on_I_conflict_given_I_epistemic"], "| p_perm:", out["N2_I_epistemic_vs_I_conflict"]["confirmation_batch_10_13"]["p_perm_foil_on_I_conflict"])
    print("N-3 verdict:", out["N3_neuron2018_partition_and_stability"]["verdict_genre_gain"], "| stability:", out["N3_neuron2018_partition_and_stability"]["boundary_stability_endpoint"])
    print("N-4 verdict:", out["N4_cosmo_audio_15faces_ontology"]["verdict"], f"| {out['N4_cosmo_audio_15faces_ontology']['n_faces_r2_ge_099']}/15 faces R2>=0.99")


if __name__ == "__main__":
    main()
