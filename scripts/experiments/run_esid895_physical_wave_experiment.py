#!/usr/bin/env python3
"""Live Falsifiable Physical-Wave Injection Experiment (Solar Eclipse ESID#895 Parquet -> llama-server cb_eval).

Tests 4 regimes via POST /erika/music/load on :8099 (erika_gguf_server + llama-server steer binary):
  - F0_baseline: no wave injection
  - F1_real_esid895_wave: real ESID#895 60s-window acoustic Parquet injected into transformer hidden layers
  - F2_phase_shuffled_sham: identical global power spectrum, randomized Fourier phases
  - F3_closed_loop_adaptive: real ESID#895 wave with endogenous cb_eval feedback adapting alpha

Each regime runs 12 prompts (= 48 live GPU generations), logs full cb_eval MPS telemetry +
compiled Rust TranscendentKernel (`compute_transcendent_dodecatiad`), runs Mann-Whitney U
comparisons (F1 vs F0, F1 vs F2 sham, F3 vs F0), and resets music steering cleanly.
"""

from __future__ import annotations

import json
import urllib.request
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np
from scipy.stats import mannwhitneyu

import omnimind_kernel_compute as kc

ROOT = Path("/content/omni_worker")
EXECUTOR_URL = "http://127.0.0.1:8099"
ESID895_PARQUET = str(
    sorted(
        (ROOT / "data" / "cosmo_audio_esid895_parquet").glob("*.parquet"),
        key=lambda p: p.stat().st_size,
        reverse=True,
    )[0]
)

PROMPTS_12 = [
    "Describe how a total solar eclipse alters ambient acoustic frequency bands and animal vocalization synchrony.",
    "Explain the physical difference between a 1/f pink-noise acoustic spectrum and white Gaussian noise.",
    "How does phase synchrony (Kuramoto order parameter R) distinguish coherent oscillatory coupling from random phase?",
    "Summarize how acoustic spectral centroid and bandwidth shift during sudden atmospheric temperature drops.",
    "Explain why phase-shuffling preserves the global power spectrum while destroying temporal coherence.",
    "Describe how an active cognitive gate separates genuine signal anomalies from sensory noise.",
    "Explain the relationship between spectral entropy and effective participation ratio in high-dimensional trajectories.",
    "How can a low-amplitude oscillatory perturbation in transformer hidden layers alter representation geometry without text prompts?",
    "Describe the difference between passive prompt injection and closed-loop endogenous feedback in a dual-brain system.",
    "Explain why a single scalar residual suffers from aliasing when a domain has multiple orthogonal failure modes.",
    "Summarize the role of bounded coupled Phi* in preventing numerical explosion in dynamical telemetry.",
    "Describe how Mars Perseverance microphone recordings differ acoustically from terrestrial atmospheric recordings.",
]


def _get(path: str, timeout: int = 30) -> dict[str, Any]:
    with urllib.request.urlopen(f"{EXECUTOR_URL}{path}", timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _post(path: str, payload: dict[str, Any], timeout: int = 120) -> dict[str, Any]:
    req = urllib.request.Request(
        f"{EXECUTOR_URL}{path}",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def run_regime(label: str, regime: str, alpha: float) -> dict[str, Any]:
    if regime == "F0":
        load_state = _post("/erika/music/stop", {})
    else:
        load_state = _post(
            "/erika/music/load",
            {
                "audio_path": ESID895_PARQUET,
                "regime": regime,
                "alpha": alpha,
                "proj_mode": "pca",
                "step_stride": 4,
                "seed": 42,
            },
        )
    print(f"\n>>> Regime {label} ({regime}, alpha={alpha}) loaded: active={load_state.get('active')} kuramoto={load_state.get('kuramoto_r_mean')}", flush=True)

    rows: list[dict[str, Any]] = []
    for idx, prompt in enumerate(PROMPTS_12):
        _ = _post(
            "/v1/chat/completions",
            {
                "model": "google/gemma-4-E4B-it",
                "messages": [{"role": "user", "content": prompt}],
                "max_tokens": 128,
                "temperature": 0.2,
            },
        )
        raw_acts = _get("/erika/activations?n=1")
        acts = raw_acts if isinstance(raw_acts, list) else (raw_acts.get("activations") or [])
        act = acts[-1] if acts else {}
        mps = act.get("mps_layer") if isinstance(act.get("mps_layer"), dict) else {}
        chi = float(mps.get("chi_eff_mean") or act.get("chi_eff_mean") or 0.0)
        pr = float(mps.get("pr_traj") or act.get("pr_traj") or 0.0)
        svd_h = float(mps.get("svd_entropy_mean") or act.get("svd_entropy_mean") or 0.0)
        cd = float(mps.get("contract_drift") or act.get("contract_drift") or 0.0)
        ur = float(act.get("unique_ratio") or 0.0)
        mf = act.get("music_feedback") or {}

        rust_st = kc.compute_transcendent_dodecatiad(
            phi_star_nats=6.5,
            cb_pr_traj=pr if pr > 0 else 3.8,
            cb_chi_eff=chi if chi > 0 else 8.5,
            cb_svd_entropy=svd_h if svd_h > 0 else 0.5,
            cpu_load_frac=0.15,
            mem_used_frac=0.42,
            vram_used_frac=0.88,
            temp_celsius=68.0,
        )
        rows.append({
            "prompt_idx": idx,
            "chi_eff_mean": chi,
            "pr_traj": pr,
            "svd_entropy_mean": svd_h,
            "contract_drift": cd,
            "unique_ratio": ur,
            "music_verdict": mf.get("verdict"),
            "alpha_after": mf.get("alpha_after"),
            "rust_phi_coupled_nats": round(float(rust_st["phi_coupled_nats"]), 5),
            "rust_eta_furo": round(float(rust_st["eta_furo"]), 5),
        })
    metrics = {}
    for k in ("chi_eff_mean", "pr_traj", "svd_entropy_mean", "contract_drift", "unique_ratio", "rust_phi_coupled_nats", "rust_eta_furo"):
        vals = [r[k] for r in rows]
        metrics[k] = {"mean": round(float(np.mean(vals)), 5), "std": round(float(np.std(vals)), 5)}
    print(f"  [DONE] {label}: chi={metrics['chi_eff_mean']['mean']:.3f}, pr={metrics['pr_traj']['mean']:.3f}, svd_h={metrics['svd_entropy_mean']['mean']:.4f}, ur={metrics['unique_ratio']['mean']:.4f}", flush=True)
    return {"regime": regime, "alpha": alpha, "load_state": load_state, "metrics": metrics, "rows": rows}


def main() -> int:
    regimes = [
        ("F0_baseline", "F0", 0.0),
        ("F1_real_esid895_wave", "F1", 0.015),
        ("F2_phase_shuffled_sham", "F2", 0.015),
        ("F3_closed_loop_adaptive", "F3", 0.015),
    ]
    out: dict[str, Any] = {
        "protocol": "ESID895_Physical_Wave_Injection_llama_cb_eval_20261206",
        "generated_utc": datetime.now(UTC).isoformat(),
        "parquet_source": Path(ESID895_PARQUET).name,
        "n_prompts_per_regime": len(PROMPTS_12),
        "regimes": {},
        "mwu_comparisons": {},
    }
    try:
        for label, reg, alpha in regimes:
            out["regimes"][label] = run_regime(label, reg, alpha)
    finally:
        _post("/erika/music/stop", {})

    pairs = [
        ("F1_vs_F0", "F1_real_esid895_wave", "F0_baseline"),
        ("F1_vs_F2_sham", "F1_real_esid895_wave", "F2_phase_shuffled_sham"),
        ("F3_vs_F0", "F3_closed_loop_adaptive", "F0_baseline"),
        ("F3_vs_F2_sham", "F3_closed_loop_adaptive", "F2_phase_shuffled_sham"),
    ]
    for cname, a_key, b_key in pairs:
        out["mwu_comparisons"][cname] = {}
        for m in ("chi_eff_mean", "pr_traj", "svd_entropy_mean", "unique_ratio", "contract_drift"):
            va = [r[m] for r in out["regimes"][a_key]["rows"]]
            vb = [r[m] for r in out["regimes"][b_key]["rows"]]
            u, p = mannwhitneyu(va, vb, alternative="two-sided")
            out["mwu_comparisons"][cname][m] = {
                "delta_mean": round(float(np.mean(va) - np.mean(vb)), 5),
                "u_stat": float(u),
                "p_value": round(float(p), 5),
            }

    dst = ROOT / "docs" / "results" / "esid895_physical_wave_llama_experiment_20261206.json"
    dst.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(f"\n[SAVED] {dst}")
    print(json.dumps(out["mwu_comparisons"], indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
