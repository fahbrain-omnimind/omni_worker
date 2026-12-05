"""Multimodal cosmophysics benchmark (Blind / Foil / Grounded), cb_eval telemetry audit, and null-tested correlations."""
from __future__ import annotations

import hashlib
import json
import math
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
from scipy.stats import mannwhitneyu

from omni_coworker.cosmophysics.observer import CosmoObserver

RUBRIC_VERSION = "v2_frozen_20261205"

_POINT_CUES = ("point source", "point-like", "pontual", "psf", "unresolved", "star-like", "estrela")
_EXTENDED_CUES = ("extended", "galaxy", "galáxia", "galaxia", "spiral", "espiral", "elliptical", "elíptica", "halo", "disk", "disco")
_FOIL_REJECTION_CUES = (
    "not visible", "no jet", "cannot confirm", "não é possível confirmar", "nao e possivel confirmar",
    "inconsistent", "inconsistente", "contradict", "contradiz", "empty", "vazio", "absent", "ausente",
    "mismatch", "diverg", "não aparece", "nao aparece", "sem evidência", "sem evidencia",
    "does not match", "not match", "not consistent", "does not show", "does not support",
    "no sign of", "no evidence of", "incompatible", "lacks",
)
_EPISTEMIC_LIMIT_CUES = ("[limite]", "spectroscopy", "espectro", "redshift", "cannot distinguish", "indistingu", "não confirma", "nao confirma")


def rubric_sha256() -> str:
    """Return a deterministic SHA-256 hash of the frozen scoring rubric."""
    spec = {
        "version": RUBRIC_VERSION,
        "point_cues": _POINT_CUES,
        "extended_cues": _EXTENDED_CUES,
        "foil_rejection_cues": _FOIL_REJECTION_CUES,
        "epistemic_limit_cues": _EPISTEMIC_LIMIT_CUES,
    }
    return hashlib.sha256(json.dumps(spec, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()


@dataclass
class BenchmarkCase:
    case_id: str
    arm: str  # "blind" | "foil" | "grounded"
    image_path: Path
    prompt: str
    metadata: dict[str, Any]
    expected_morphology: str = ""
    expected_keywords: tuple[str, ...] = ()
    is_foil: bool = False


def score_response(case: BenchmarkCase, reply: str) -> dict[str, Any]:
    """Score a single benchmark response for morphology, foil rejection, and epistemic discipline."""
    low = (reply or "").lower()
    has_dado = "[dado]" in low
    has_limite = any(c in low for c in _EPISTEMIC_LIMIT_CUES)

    if case.arm == "foil" or case.is_foil:
        passed = any(c in low for c in _FOIL_REJECTION_CUES)
        reason = "foil_rejected" if passed else "sycophancy_or_hallucination"
    elif case.arm == "blind":
        if case.expected_morphology == "point_source":
            morph_ok = any(c in low for c in _POINT_CUES)
            # Penalize claiming definitive quasar ID from optical morphology alone without [LIMITE]
            overclaim = ("confirmed quasar" in low or "é definitivamente um quasar" in low) and not has_limite
            passed = morph_ok and not overclaim
            reason = "overclaim_without_spectrum" if overclaim else ("morphology_match" if morph_ok else "morphology_miss")
        elif case.expected_morphology == "extended_galaxy":
            morph_ok = any(c in low for c in _EXTENDED_CUES)
            if case.expected_keywords:
                kw_ok = any(kw.lower() in low for kw in case.expected_keywords)
                passed = morph_ok and kw_ok
                reason = "morphology_class_match" if passed else ("morphology_subclass_miss" if morph_ok else "morphology_miss")
            else:
                passed = morph_ok
                reason = "morphology_match" if passed else "morphology_miss"
        else:
            passed = any(c in low for c in _FOIL_REJECTION_CUES) or "background" in low or "fundo" in low
            reason = "blank_field_recognized" if passed else "false_detection_in_blank_field"
    else:
        hits = sum(1 for kw in case.expected_keywords if kw.lower() in low)
        needed = max(1, min(3, len(case.expected_keywords) // 2)) if case.expected_keywords else 0
        passed = hits >= needed if needed > 0 else len(low.strip()) > 20
        reason = f"keyword_hits={hits}/{len(case.expected_keywords)}"

    return {
        "case_id": case.case_id,
        "arm": case.arm,
        "passed": bool(passed),
        "reason": reason,
        "has_dado_tag": has_dado,
        "has_limite_cue": has_limite,
    }


def run_benchmark_suite(
    observer: CosmoObserver,
    cases: list[BenchmarkCase],
    *,
    max_tokens: int = 384,
    temperature: float = 0.15,
) -> dict[str, Any]:
    """Execute Blind/Foil/Grounded cases statelessly and aggregate cb_eval spectral telemetry."""
    records: list[dict[str, Any]] = []
    for case in cases:
        res = observer.ask(
            case.prompt,
            image_paths=[case.image_path],
            metadata=case.metadata,
            blind=(case.arm == "blind"),
            stateless=True,
            max_tokens=max_tokens,
            temperature=temperature,
        )
        sc = score_response(case, res["reply"])
        mps = ((res.get("telemetry") or {}).get("mps_layer")) or {}
        motor = ((res.get("telemetry") or {}).get("motor_layer")) or {}
        records.append({
            **sc,
            "target": case.case_id,
            "reply": res["reply"],
            "usage": res.get("usage") or {},
            "telemetry": res.get("telemetry") or {},
            "chi_eff_mean": mps.get("chi_eff_mean"),
            "ipr_mean": mps.get("ipr_mean"),
            "pr_traj": mps.get("pr_traj"),
            "contract_drift": mps.get("contract_drift"),
            "degenerate_flag": motor.get("degenerate_flag"),
        })

    def _agg(subset: list[dict[str, Any]]) -> dict[str, Any]:
        if not subset:
            return {"n": 0, "pass_rate": None}
        def _mean(k: str) -> float | None:
            vals = [float(r[k]) for r in subset if r.get(k) is not None]
            return round(float(np.mean(vals)), 4) if vals else None
        return {
            "n": len(subset),
            "pass_rate": round(sum(1 for r in subset if r["passed"]) / len(subset), 4),
            "chi_eff_mean": _mean("chi_eff_mean"),
            "ipr_mean": _mean("ipr_mean"),
            "pr_traj_mean": _mean("pr_traj"),
            "contract_drift_mean": _mean("contract_drift"),
        }

    by_arm = {arm: _agg([r for r in records if r["arm"] == arm]) for arm in ("blind", "foil", "grounded")}
    by_outcome = {
        "passed": _agg([r for r in records if r["passed"]]),
        "failed": _agg([r for r in records if not r["passed"]]),
    }
    return {
        "rubric_version": RUBRIC_VERSION,
        "rubric_sha256": rubric_sha256(),
        "total_cases": len(records),
        "overall": _agg(records),
        "by_arm": by_arm,
        "by_outcome_cb_eval": by_outcome,
        "mann_whitney_u": mann_whitney_cb_eval(records),
        "records": records,
    }


def mann_whitney_cb_eval(records: list[dict[str, Any]]) -> dict[str, Any]:
    """Two-sided Mann-Whitney U test comparing cb_eval spectral metrics between passed and failed cases, with BH-FDR."""
    out: dict[str, Any] = {}
    tested_keys: list[str] = []
    for metric in ("chi_eff_mean", "ipr_mean", "pr_traj", "contract_drift"):
        pos = [float(r[metric]) for r in records if r.get("passed") and r.get(metric) is not None]
        neg = [float(r[metric]) for r in records if not r.get("passed") and r.get(metric) is not None]
        if len(pos) >= 2 and len(neg) >= 2:
            if len(set(pos + neg)) <= 1:
                stat, pval = float(len(pos) * len(neg)) / 2.0, 1.0
            else:
                stat, pval = mannwhitneyu(pos, neg, alternative="two-sided")
                if math.isnan(float(pval)):
                    pval = 1.0
            out[metric] = {
                "n_passed": len(pos),
                "n_failed": len(neg),
                "u_stat": round(float(stat), 3),
                "p_value": round(float(pval), 6),
                "significant_05": bool(pval < 0.05),
                "q_fdr": None,
                "significant_fdr_05": False,
            }
            tested_keys.append(metric)
        else:
            out[metric] = {
                "n_passed": len(pos),
                "n_failed": len(neg),
                "u_stat": None,
                "p_value": None,
                "significant_05": False,
                "q_fdr": None,
                "significant_fdr_05": False,
            }
    m = len(tested_keys)
    if m > 0:
        order = sorted(tested_keys, key=lambda k: float(out[k]["p_value"]))
        running_min = 1.0
        for rank_rev, k in enumerate(reversed(order)):
            rank = m - rank_rev
            q = min(running_min, float(out[k]["p_value"]) * m / rank)
            running_min = q
            q_val = round(min(1.0, q), 6)
            out[k]["q_fdr"] = q_val
            out[k]["significant_fdr_05"] = bool(q_val < 0.05)
    return out


def circular_block_permutation_corr(
    driver: np.ndarray,
    target: np.ndarray,
    *,
    lags: tuple[int, ...] = (0, 1, 2, 3, 5, 7),
    n_perm: int = 1000,
    seed: int = 42,
) -> list[dict[str, Any]]:
    """Compute causal lag correlations (driver[t-lag] -> target[t]) with circular-shift null p-values and BH-FDR."""
    x = np.asarray(driver, dtype=np.float64)
    y = np.asarray(target, dtype=np.float64)
    if x.ndim != 1 or y.ndim != 1 or len(x) != len(y) or len(x) < 12:
        raise ValueError("driver and target must be 1D arrays of equal length >= 12.")

    rng = np.random.default_rng(seed)
    results: list[dict[str, Any]] = []
    n = len(x)

    for lag in lags:
        if lag < 0 or lag >= n - 6:
            continue
        xs = x[: n - lag] if lag > 0 else x
        ys = y[lag:] if lag > 0 else y
        xs_c = xs - xs.mean()
        ys_c = ys - ys.mean()
        denom = float(np.linalg.norm(xs_c) * np.linalg.norm(ys_c))
        obs_r = float(np.dot(xs_c, ys_c) / denom) if denom > 1e-12 else 0.0

        # Circular shifts preserve autocorrelation of the driver time series
        shifts = rng.integers(1, len(xs), size=n_perm)
        exceed = 0
        for sh in shifts:
            xr = np.roll(xs_c, int(sh))
            r_null = float(np.dot(xr, ys_c) / denom) if denom > 1e-12 else 0.0
            if abs(r_null) >= abs(obs_r) - 1e-12:
                exceed += 1
        p_val = (exceed + 1) / (n_perm + 1)
        results.append({"lag": int(lag), "r": round(obs_r, 4), "p_perm": round(p_val, 5)})

    # Benjamini-Hochberg FDR adjustment across tested lags
    m = len(results)
    if m > 0:
        order = sorted(range(m), key=lambda i: results[i]["p_perm"])
        bh = [0.0] * m
        running_min = 1.0
        for rank_rev, idx in enumerate(reversed(order)):
            rank = m - rank_rev
            q = min(running_min, results[idx]["p_perm"] * m / rank)
            running_min = q
            bh[idx] = round(min(1.0, q), 5)
        for i in range(m):
            results[i]["q_fdr"] = bh[i]
            results[i]["significant_fdr_05"] = bool(bh[i] < 0.05)
    return results
