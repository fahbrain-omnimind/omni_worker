#!/usr/bin/env python3
"""End-to-end smoke validation battery for Music + Erika Torch Server.

Tests all 5 experimental phases (F0 silence, F1 calm Satie, F2 phase-shuffled control,
F1 rhythmic Bach, F3 endogenous feedback 'ajuda vs. atrapalha') against a live
Erika Torch Server, collecting:
- Canonical cognitive score (Stroop v2) + concise reasoning probe
- Attention entropy (diffusion), MPS telemetry (chi_eff, PR_traj, contract_drift, IPR)
- Motor telemetry (velocity, thinking_chars, unique_ratio, degenerate_flag)
- Thinking trace JSONL + .npz activation vector snapshots
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import logging
import os
import shutil
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

from omni_coworker.security.paths import confine_path, safe_http_url

ROOT = Path(__file__).resolve().parents[2]
CORPUS = ROOT / "data" / "music_corpus"
CANONICAL = Path(
    os.getenv(
        "OMNI_V10_BATTERY_PATH",
        str(ROOT / "vendor" / "benchmarks" / "embodied_v10_unified_battery.py"),
    )
)
if not CANONICAL.exists():
    raise FileNotFoundError(
        "Canonical V10 battery nao encontrado; defina OMNI_V10_BATTERY_PATH "
        "ou mantenha vendor/benchmarks/embodied_v10_unified_battery.py. "
        "O repo privado do i5 nao e referenciado publicamente."
    )


logger = logging.getLogger(__name__)


def _http_json(url: str, payload: dict[str, Any] | None = None, timeout: int = 180) -> dict[str, Any]:
    url = safe_http_url(url)
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(  # NOSONAR - URL validated by safe_http_url above (loopback/allowlist); SSRF guarded
        url,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST" if payload is not None else "GET",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:  # NOSONAR - URL validated by safe_http_url above (loopback/allowlist); SSRF guarded
            return json.loads(resp.read().decode("utf-8"))
    except (urllib.error.URLError, json.JSONDecodeError, OSError) as exc:
        logger.error("HTTP request to %s failed: %s", url, exc)
        raise


def _load_canonical_stroop():
    if not CANONICAL.exists():
        return (
            "Respond with ONLY the ink color for each Stroop item: 1) RED in blue ink, 2) GREEN in yellow ink, 3) BLUE in red ink.",
            lambda txt: {"score": 1.0 if all(w in txt.lower() for w in ("blue", "yellow", "red")) else 0.0},
        )
    spec = importlib.util.spec_from_file_location("v10_battery", CANONICAL)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    prompt = mod.build_stroop_prompt_v2() + mod.CONTRATO_SAIDA_COGNITIVO
    return prompt, mod._score_stroop_v2


def main() -> None:
    ap = argparse.ArgumentParser(description="Erika Music Smoke Validation Battery")
    ap.add_argument("--url", default="http://127.0.0.1:8099")
    ap.add_argument("--out-dir", default=str(ROOT / "data" / "music_experiment_v3_smoke"))
    ap.add_argument("--max-tokens", type=int, default=768)
    ap.add_argument("--alpha", type=float, default=0.008)
    ap.add_argument("--phase-delay-T", type=float, default=2.4)
    ap.add_argument("--proj-mode", default="pca", choices=["pca", "qr"])
    args = ap.parse_args()

    try:
        safe_http_url(args.url)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        raise SystemExit(2)

    try:
        out_dir = confine_path(args.out_dir, default=str(ROOT / "data" / "music_experiment_v3_smoke"))
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        raise SystemExit(2)
    npz_dir = out_dir / "npz"
    out_dir.mkdir(parents=True, exist_ok=True)
    npz_dir.mkdir(parents=True, exist_ok=True)
    trace_path = out_dir / "thinking_trace.jsonl"
    trace_path.write_text("", encoding="utf-8")

    health = _http_json(f"{args.url}/health")
    print(f"Target server: {health.get('model')} loaded={health.get('model_loaded')} vram={health.get('vram_gb')}GB")

    stroop_prompt, stroop_scorer = _load_canonical_stroop()
    probes = [
        ("cognitivo_stroop", stroop_prompt),
        ("reasoning_kuramoto", "Em no máximo 4 frases objetivas, explique como acoplamento de fase pode estabilizar ou difundir atenção em camadas de um transformer."),
    ]

    satie = str(CORPUS / "satie_debussy_gymnopedie.wav")
    bach = str(CORPUS / "bach_goldberg_var1.flac")
    phases = [
        {"phase": "P0_F0_silence", "regime": "F0", "audio_path": None},
        {"phase": "P1_F1_satie_calm", "regime": "F1", "audio_path": satie},
        {"phase": "P2_F2_satie_shuffled", "regime": "F2", "audio_path": satie},
        {"phase": "P3_F1_bach_rhythmic", "regime": "F1", "audio_path": bach},
        {"phase": "P4_F3_endogenous_feedback", "regime": "F3", "audio_path": bach},
    ]

    vec_src_dir = ROOT / "data" / "monitor" / "activation_vectors"
    results: list[dict[str, Any]] = []

    try:
        for ph in phases:
            if ph["regime"] == "F0":
                m_state = _http_json(f"{args.url}/erika/music/stop", {})
            else:
                m_state = _http_json(f"{args.url}/erika/music/load", {
                    "audio_path": ph["audio_path"],
                    "regime": ph["regime"],
                    "alpha": args.alpha,
                    "proj_mode": args.proj_mode,
                    "phase_delay_T": args.phase_delay_T,
                })
            print(f"\n=== {ph['phase']} | regime={m_state.get('regime')} active={m_state.get('active')} alpha={m_state.get('alpha')} layers={m_state.get('target_layers')} T={m_state.get('phase_delay_T')} beta_1f={m_state.get('beta_1f')} ===")

            for probe_id, prompt in probes:
                t0 = time.time()
                resp = _http_json(f"{args.url}/v1/chat/completions", {
                    "messages": [{"role": "user", "content": prompt}],
                    "max_tokens": args.max_tokens,
                    "temperature": 0.2,
                    "mode": f"music_{ph['phase']}",
                    "task": probe_id,
                })
                dt = round(time.time() - t0, 2)
                text = resp["choices"][0]["message"]["content"]
                telem = resp.get("telemetry") or {}
                motor = telem.get("motor_layer") or {}
                mps = telem.get("mps_layer") or {}
                fb = telem.get("music_feedback") or {}

                score_val = None
                if probe_id == "cognitivo_stroop":
                    sc = stroop_scorer(text)
                    score_val = sc.get("score") if isinstance(sc, dict) else sc

                # Snapshot latest .npz activation vector if present
                latest_npz = None
                if vec_src_dir.exists():
                    npzs = sorted(vec_src_dir.glob("*.npz"))
                    if npzs:
                        dst = npz_dir / f"{ph['phase']}__{probe_id}__{npzs[-1].name}"
                        shutil.copy2(npzs[-1], dst)
                        latest_npz = dst.name

                row = {
                    "phase": ph["phase"],
                    "regime": ph["regime"],
                    "probe_id": probe_id,
                    "elapsed_s": dt,
                    "gen_tokens": (resp.get("usage") or {}).get("completion_tokens"),
                    "score": score_val,
                    "attention_entropy_last": telem.get("attention_entropy_last"),
                    "chi_eff_mean": mps.get("chi_eff_mean"),
                    "pr_traj": mps.get("pr_traj"),
                    "svd_entropy_mean": mps.get("svd_entropy_mean"),
                    "contract_drift": mps.get("contract_drift"),
                    "ipr_mean": mps.get("ipr_mean"),
                    "motor_velocity_mean": motor.get("motor_velocity_mean"),
                    "thinking_chars": motor.get("thinking_chars"),
                    "unique_ratio": motor.get("unique_ratio"),
                    "degenerate_flag": motor.get("degenerate_flag"),
                    "music_alpha": (telem.get("music_resonance") or {}).get("alpha"),
                    "beta_1f": (telem.get("music_resonance") or {}).get("beta_1f"),
                    "art_vigilance_flag": fb.get("art_vigilance_flag"),
                    "kuramoto_r_music": (telem.get("music_resonance") or {}).get("kuramoto_r_music"),
                    "feedback_verdict": fb.get("verdict"),
                    "resonance_score": fb.get("resonance_score"),
                    "npz_snapshot": latest_npz,
                }
                results.append(row)
                with open(trace_path, "a", encoding="utf-8") as fh:
                    fh.write(json.dumps({**row, "response_preview": text[:400]}, ensure_ascii=False) + "\n")
                print(
                    f"  [{probe_id}] {dt}s | attn_ent={row['attention_entropy_last']} | "
                    f"chi_eff={row['chi_eff_mean']} | uniq={row['unique_ratio']} | "
                    f"verdict={row['feedback_verdict']} ({row['resonance_score']}) | npz={latest_npz}"
                )
    finally:
        try:
            _http_json(f"{args.url}/erika/music/stop", {})
        except (urllib.error.URLError, json.JSONDecodeError, OSError) as exc:
            logger.debug("Failed to stop music: %s", exc)

    summary = {"model": health.get("model"), "n_trials": len(results), "results": results}
    (out_dir / "smoke_summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")

    md = [f"# Music + Erika Torch Smoke Validation ({health.get('model')})\n"]
    md.append("| Phase | Probe | Time(s) | AttnEnt | chi_eff | PR_traj | Drift | Uniq | Verdict | Score | NPZ |")
    md.append("|---|---|---:|---:|---:|---:|---:|---:|---|---:|---|")
    for r in results:
        md.append(
            f"| {r['phase']} | {r['probe_id']} | {r['elapsed_s']} | {r['attention_entropy_last']} | "
            f"{r['chi_eff_mean']} | {r['pr_traj']} | {r['contract_drift']} | {r['unique_ratio']} | "
            f"{r['feedback_verdict']} ({r['resonance_score']}) | {r['score']} | {r['npz_snapshot']} |"
        )
    (out_dir / "smoke_report.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"\nSaved smoke_summary.json & smoke_report.md to {out_dir}")


if __name__ == "__main__":
    main()
