#!/usr/bin/env python3
"""Scaled Lexeme/Lalangue 15D Vector Steering Experiment (Protocol A/B, n=30 prompts x 4 arms = 120 live GPU runs).

Injects real 15D orbital/celestial Dodecatiad lexeme vectors (derived directly from our Phase 2
HF Super-Index Gaia DR4 / DESI / Rubin centroid) into `erika_gguf_server` (:8099) via
`POST /erika/steer/load` and compares 4 arms:
  1. baseline (no steer, alpha=0)
  2. real_orbital_15d (aligned celestial/orbital 15D lexeme sensor, alpha=0.025)
  3. mismatched_bio_15d (intentionally misaligned bio/neuro 15D lexeme — tests negative guidance risk)
  4. sham_permute_faces (exact same norm & spectrum as real_orbital_15d, broken face alignment)

Evaluates live `cb_eval` MPS (`chi_eff_mean`, `pr_traj`, `svd_entropy_mean`, `contract_drift`),
semantic alignment to orbital/celestial lexicon, and Mann-Whitney U tests across all arms.
"""

from __future__ import annotations

import json
import urllib.request
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from scipy.stats import mannwhitneyu
from sentence_transformers import SentenceTransformer

ROOT = Path("/content/omni_worker")
EXECUTOR_URL = "http://127.0.0.1:8099"
SUPERINDEX_PQ = ROOT / "data" / "dodecatiad_superindex_phase2" / "superindex_catalog.parquet"

VECTOR_FACES = (
    "phi", "maat", "aleph", "zeta", "lambda",
    "psi", "sigma", "omega", "gamma", "plit",
    "axe", "epsilon", "isfet", "rekh", "seshet",
)

PROMPTS_30 = [
    "Describe how parallax and proper motion in Gaia DR4 constrain Milky Way disk kinematics.",
    "Explain how gravitational lensing arcs appear in deep optical Euclid and Rubin cutouts.",
    "Summarize the morphological differences between barred spiral and round smooth elliptical galaxies.",
    "How do tidal tails indicate recent galaxy mergers in DECaLS broadband imaging?",
    "Explain why spectroscopic redshift from DESI DR1 resolves photometric degeneracies.",
    "Describe how dust lanes affect edge-on disk galaxy classification in optical bands.",
    "How does signal-to-noise ratio limit the detection of faint outer spiral arms?",
    "Explain the difference between active galactic nuclei variability and eclipsing binaries.",
    "Describe how orbital resonance shapes asteroid belt gaps in solar system dynamics.",
    "How do baryonic acoustic oscillations serve as a standard ruler in cosmology?",
    "Explain how interstellar extinction reddens starlight near the galactic plane.",
    "Describe how a total solar eclipse alters sky brightness and atmospheric acoustics.",
    "Summarize how pulsar timing arrays detect nano-hertz gravitational waves.",
    "Explain why whitened LIGO strain data exhibits near-maximal spectral entropy.",
    "Describe how planetary transit light curves reveal exoplanet radius and orbital period.",
    "How do radial velocity measurements complement transit photometry for exoplanet mass?",
    "Explain the physical origin of the Hertzsprung-Russell main sequence.",
    "Describe how globular clusters trace the ancient halo of the Milky Way.",
    "How does dark matter halo mass influence galaxy rotation curves at large radii?",
    "Explain how supernova Ia light curves calibrate cosmological distances.",
    "Describe how coronal mass ejections perturb Earth's magnetosphere and Kp index.",
    "How do sunspot cycles modulate solar irradiance and upper atmospheric drag?",
    "Explain the difference between near-Earth asteroids and Kuiper Belt objects.",
    "Describe how adaptive optics corrects atmospheric seeing in ground-based telescopes.",
    "How do multi-wavelength radio and X-ray observations reveal relativistic jets?",
    "Explain why cosmic microwave background anisotropies encode early universe acoustic peaks.",
    "Describe how star formation rates correlate with molecular gas surface density.",
    "How do tidal disruption events illuminate dormant supermassive black holes?",
    "Explain how orbital ephemerides predict close planetary conjunctions.",
    "Describe how false-label adversarial foils test epistemic vigilance in astronomical classification.",
]


def _req(method: str, path: str, payload: dict[str, Any] | None = None, timeout: int = 120) -> Any:
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    headers = {"Content-Type": "application/json"} if data is not None else {}
    r = urllib.request.Request(f"{EXECUTOR_URL}{path}", data=data, headers=headers, method=method)
    with urllib.request.urlopen(r, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _build_domain_15d_faces() -> tuple[dict[str, float], dict[str, float]]:
    df = pd.read_parquet(SUPERINDEX_PQ)
    astro = np.vstack(df.loc[df["payload_family"] == "astro_catalog_sky", "d15_vec"]).mean(axis=0)
    neuro = np.vstack(df.loc[df["payload_family"] == "neuro_timeseries_fmri_eeg", "d15_vec"]).mean(axis=0)
    # Z-score each vector across its 15 faces so directional contrast is sharp
    astro_z = (astro - astro.mean()) / (astro.std() + 1e-6)
    neuro_z = (neuro - neuro.mean()) / (neuro.std() + 1e-6)
    return (
        {f: round(float(astro_z[i]), 5) for i, f in enumerate(VECTOR_FACES)},
        {f: round(float(neuro_z[i]), 5) for i, f in enumerate(VECTOR_FACES)},
    )


def run_arm(
    name: str,
    steer_payload: dict[str, Any] | None,
    embedder: SentenceTransformer,
    astro_ref_emb: np.ndarray,
) -> dict[str, Any]:
    if steer_payload is None:
        _req("DELETE", "/erika/steer")
    else:
        _req("POST", "/erika/steer/load", steer_payload)
    print(f"\n>>> Running arm {name} (n={len(PROMPTS_30)})", flush=True)

    rows = []
    replies = []
    for idx, prompt in enumerate(PROMPTS_30):
        resp = _req(
            "POST",
            "/v1/chat/completions",
            {
                "model": "google/gemma-4-E4B-it",
                "messages": [{"role": "user", "content": prompt}],
                "max_tokens": 96,
                "temperature": 0.2,
            },
        )
        txt = ((resp.get("choices") or [{}])[0].get("message") or {}).get("content") or ""
        replies.append(txt)
        raw_acts = _req("GET", "/erika/activations?n=1")
        acts = raw_acts if isinstance(raw_acts, list) else (raw_acts.get("activations") or [])
        act = acts[-1] if acts else {}
        mps = act.get("mps_layer") if isinstance(act.get("mps_layer"), dict) else {}
        rows.append({
            "idx": idx,
            "chi_eff_mean": float(mps.get("chi_eff_mean") or 0.0),
            "pr_traj": float(mps.get("pr_traj") or 0.0),
            "svd_entropy_mean": float(mps.get("svd_entropy_mean") or 0.0),
            "contract_drift": float(mps.get("contract_drift") or 0.0),
            "word_count": len(txt.split()),
        })

    embs = embedder.encode(replies, normalize_embeddings=True, show_progress_bar=False)
    astro_cos = (embs @ astro_ref_emb).tolist()
    for i, c in enumerate(astro_cos):
        rows[i]["astro_semantic_cos"] = round(float(c), 5)

    summary = {}
    for m in ("chi_eff_mean", "pr_traj", "svd_entropy_mean", "contract_drift", "word_count", "astro_semantic_cos"):
        vals = [r[m] for r in rows]
        summary[m] = {"mean": round(float(np.mean(vals)), 5), "std": round(float(np.std(vals)), 5)}
    print(f"  [DONE] {name}: chi={summary['chi_eff_mean']['mean']:.3f}, pr={summary['pr_traj']['mean']:.3f}, svd_h={summary['svd_entropy_mean']['mean']:.4f}, astro_cos={summary['astro_semantic_cos']['mean']:.4f}", flush=True)
    return {"summary": summary, "rows": rows}


def main() -> int:
    astro_faces, neuro_faces = _build_domain_15d_faces()
    embedder = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2", device="cpu")
    astro_ref = embedder.encode(
        ["astronomical observation galaxy morphology orbital kinematics spectroscopy photometry redshift cosmology"],
        normalize_embeddings=True,
        show_progress_bar=False,
    )[0]

    arms = [
        ("baseline", None),
        ("real_orbital_15d", {"faces_15d": astro_faces, "alpha": 0.025, "tag": "orbital_15d_real", "sham_mode": "none", "seed": 42}),
        ("mismatched_bio_15d", {"faces_15d": neuro_faces, "alpha": 0.025, "tag": "bio_15d_mismatch", "sham_mode": "none", "seed": 42}),
        ("sham_permute_faces", {"faces_15d": astro_faces, "alpha": 0.025, "tag": "orbital_15d_perm", "sham_mode": "permute_faces", "seed": 101}),
    ]

    out: dict[str, Any] = {
        "protocol": "C2_Scaled_Orbital_Lexeme_15D_Steering_n30_20261206",
        "generated_utc": datetime.now(UTC).isoformat(),
        "n_prompts_per_arm": len(PROMPTS_30),
        "astro_faces_15d": astro_faces,
        "neuro_faces_15d": neuro_faces,
        "arms": {},
        "mwu_comparisons": {},
    }
    try:
        for name, payload in arms:
            out["arms"][name] = run_arm(name, payload, embedder, astro_ref)
    finally:
        _req("DELETE", "/erika/steer")

    pairs = [
        ("real_vs_baseline", "real_orbital_15d", "baseline"),
        ("real_vs_sham_perm", "real_orbital_15d", "sham_permute_faces"),
        ("real_vs_mismatched_bio", "real_orbital_15d", "mismatched_bio_15d"),
        ("mismatched_bio_vs_baseline", "mismatched_bio_15d", "baseline"),
    ]
    for cname, a_k, b_k in pairs:
        out["mwu_comparisons"][cname] = {}
        for m in ("chi_eff_mean", "pr_traj", "svd_entropy_mean", "contract_drift", "astro_semantic_cos"):
            va = [r[m] for r in out["arms"][a_k]["rows"]]
            vb = [r[m] for r in out["arms"][b_k]["rows"]]
            u, p = mannwhitneyu(va, vb, alternative="two-sided")
            out["mwu_comparisons"][cname][m] = {
                "delta_mean": round(float(np.mean(va) - np.mean(vb)), 5),
                "u_stat": float(u),
                "p_value": round(float(p), 5),
            }

    dst = ROOT / "docs" / "results" / "c2_scaled_orbital_lexeme_15d_n30_20261206.json"
    dst.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(f"\n[SAVED] {dst}")
    print(json.dumps(out["mwu_comparisons"], indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
