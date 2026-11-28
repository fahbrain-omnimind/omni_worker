#!/usr/bin/env python3
"""Official Music + Erika Torch validation battery (PCA on-manifold, mid-layers).

Runs all 4 canonical Psicodiagnostico-V executive tasks (WCST, Stroop, N-back, IGT)
plus associative reasoning across 7 experimental conditions:
- F0_silence (baseline)
- F1_satie_a008, F1_satie_a014 (calm real music, alpha sweep)
- F2_satie_shuffled_a014 (phase-shuffled sham with identical power spectrum)
- F1_bach_a008, F1_bach_a014 (rhythmic high-Kuramoto real music, alpha sweep)
- F3_bach_adaptive (closed-loop endogenous feedback)
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import shutil
import time
import urllib.request
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
CORPUS = ROOT / "data" / "music_corpus"
CANONICAL = ROOT / "vendor" / "benchmarks" / "embodied_v10_unified_battery.py"
if not CANONICAL.exists():
    CANONICAL = Path("/content/omnimind-kilombo-sovereign/scripts/benchmarks/embodied_v10_unified_battery.py")

TASKS = {
    "cognitivo_wcst": ("build_wcst_prompt_v2", "_score_wcst_v2"),
    "cognitivo_stroop": ("build_stroop_prompt_v2", "_score_stroop_v2"),
    "cognitivo_nback": (None, "_score_nback_v2"),
    "cognitivo_igt": (None, "_score_igt_v2"),
}


def _http_json(url: str, payload: dict[str, Any] | None = None, timeout: int = 240) -> dict[str, Any]:
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(
        url,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST" if payload is not None else "GET",
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _load_canonical_probes() -> list[tuple[str, str, Any]]:
    spec = importlib.util.spec_from_file_location("v10_battery", CANONICAL)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    probes: list[tuple[str, str, Any]] = []
    for task_id, (builder, scorer_name) in TASKS.items():
        if task_id == "cognitivo_nback":
            body = mod.NBACK_DIGIT_PROMPT_V2
        elif task_id == "cognitivo_igt":
            body = mod.IGT_PROMPT_V2 + "\n".join(
                f"TRIAL {t['trial']}: {t['contexto']}" for t in mod.IGT_TRIALS
            )
        else:
            body = getattr(mod, builder)()
        prompt = body + mod.CONTRATO_SAIDA_COGNITIVO
        scorer = getattr(mod, scorer_name)
        probes.append((task_id, prompt, scorer))
    probes.append((
        "reasoning_kuramoto",
        "Em no máximo 4 frases objetivas, explique como acoplamento de fase pode estabilizar ou difundir atenção em camadas de um transformer.",
        None,
    ))
    return probes


def main() -> None:
    ap = argparse.ArgumentParser(description="Official Music + Erika Torch Validation Battery")
    ap.add_argument("--url", default="http://127.0.0.1:8099")
    ap.add_argument("--out-dir", default=str(ROOT / "data" / "music_experiment_official"))
    ap.add_argument("--max-tokens", type=int, default=256)
    ap.add_argument("--proj-mode", default="pca", choices=["pca", "qr"])
    args = ap.parse_args()

    out_dir = Path(args.out_dir)
    npz_dir = out_dir / "npz"
    out_dir.mkdir(parents=True, exist_ok=True)
    npz_dir.mkdir(parents=True, exist_ok=True)
    trace_path = out_dir / "thinking_trace.jsonl"
    trace_path.write_text("", encoding="utf-8")

    health = _http_json(f"{args.url}/health")
    print(f"Official Battery on {health.get('model')} | vram={health.get('vram_gb')}GB | proj={args.proj_mode}")

    probes = _load_canonical_probes()
    satie = str(CORPUS / "satie_debussy_gymnopedie.wav")
    bach = str(CORPUS / "bach_goldberg_var1.flac")

    conditions = [
        {"cond": "C0_F0_silence", "regime": "F0", "audio_path": None, "alpha": 0.0},
        {"cond": "C1_F1_satie_a008", "regime": "F1", "audio_path": satie, "alpha": 0.008},
        {"cond": "C2_F1_satie_a014", "regime": "F1", "audio_path": satie, "alpha": 0.014},
        {"cond": "C3_F2_satie_shuffled_a014", "regime": "F2", "audio_path": satie, "alpha": 0.014},
        {"cond": "C4_F1_bach_a008", "regime": "F1", "audio_path": bach, "alpha": 0.008},
        {"cond": "C5_F1_bach_a014", "regime": "F1", "audio_path": bach, "alpha": 0.014},
        {"cond": "C6_F3_bach_adaptive", "regime": "F3", "audio_path": bach, "alpha": 0.014},
    ]

    vec_src_dir = ROOT / "data" / "monitor" / "activation_vectors"
    results: list[dict[str, Any]] = []

    try:
        for c in conditions:
            if c["regime"] == "F0":
                m_state = _http_json(f"{args.url}/erika/music/stop", {})
            else:
                m_state = _http_json(f"{args.url}/erika/music/load", {
                    "audio_path": c["audio_path"],
                    "regime": c["regime"],
                    "alpha": c["alpha"],
                    "proj_mode": args.proj_mode,
                })
            print(f"\n=== {c['cond']} | regime={m_state.get('regime')} alpha={m_state.get('alpha')} layers={m_state.get('target_layers')} ===")

            for probe_id, prompt, scorer in probes:
                t0 = time.time()
                resp = _http_json(f"{args.url}/v1/chat/completions", {
                    "messages": [{"role": "user", "content": prompt}],
                    "max_tokens": args.max_tokens,
                    "temperature": 0.2,
                    "mode": f"official_{c['cond']}",
                    "task": probe_id,
                })
                dt = round(time.time() - t0, 2)
                text = resp["choices"][0]["message"]["content"]
                telem = resp.get("telemetry") or {}
                motor = telem.get("motor_layer") or {}
                mps = telem.get("mps_layer") or {}
                fb = telem.get("music_feedback") or {}
                mr = telem.get("music_resonance") or {}

                score_val = None
                if scorer is not None:
                    sc = scorer(text)
                    score_val = sc.get("score") if isinstance(sc, dict) else sc

                latest_npz = None
                if vec_src_dir.exists():
                    npzs = sorted(vec_src_dir.glob("*.npz"))
                    if npzs:
                        dst = npz_dir / f"{c['cond']}__{probe_id}__{npzs[-1].name}"
                        shutil.copy2(npzs[-1], dst)
                        latest_npz = dst.name

                row = {
                    "cond": c["cond"],
                    "regime": c["regime"],
                    "target_alpha": c["alpha"],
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
                    "music_alpha": mr.get("alpha"),
                    "proj_info": mr.get("proj_info"),
                    "kuramoto_r_music": mr.get("kuramoto_r_music"),
                    "feedback_verdict": fb.get("verdict"),
                    "resonance_score": fb.get("resonance_score"),
                    "npz_snapshot": latest_npz,
                }
                results.append(row)
                with open(trace_path, "a", encoding="utf-8") as fh:
                    fh.write(json.dumps({**row, "response_text": text}, ensure_ascii=False) + "\n")
                print(
                    f"  [{probe_id}] {dt}s | score={score_val} | PR={row['pr_traj']} | "
                    f"chi={row['chi_eff_mean']} | uniq={row['unique_ratio']} | degen={row['degenerate_flag']} | "
                    f"verdict={row['feedback_verdict']} ({row['resonance_score']})"
                )
    finally:
        try:
            _http_json(f"{args.url}/erika/music/stop", {})
        except Exception:
            pass

    # Condition-level aggregates
    by_cond: dict[str, dict[str, Any]] = {}
    for c in conditions:
        cid = c["cond"]
        sub = [r for r in results if r["cond"] == cid]
        cog = [r for r in sub if r["score"] is not None]
        by_cond[cid] = {
            "n_trials": len(sub),
            "cog_mean_score": round(sum(r["score"] for r in cog) / max(1, len(cog)), 2),
            "degen_count": sum(1 for r in sub if r["degenerate_flag"]),
            "mean_chi_eff": round(sum(r["chi_eff_mean"] for r in sub) / max(1, len(sub)), 4),
            "mean_pr_traj": round(sum(r["pr_traj"] for r in sub) / max(1, len(sub)), 4),
            "mean_drift": round(sum(r["contract_drift"] for r in sub) / max(1, len(sub)), 4),
            "mean_uniq": round(sum(r["unique_ratio"] for r in sub) / max(1, len(sub)), 4),
        }

    summary = {"model": health.get("model"), "n_trials": len(results), "by_condition": by_cond, "results": results}
    (out_dir / "official_summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")

    md = [
        f"# Official Music + Erika Torch Battery ({health.get('model')})\n",
        "## Summary by Condition\n",
        "| Condition | Cog Mean Score | Degen | Mean `chi_eff` | Mean `PR_traj` | Mean Drift | Mean Uniq |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for cid, agg in by_cond.items():
        md.append(
            f"| {cid} | {agg['cog_mean_score']} | {agg['degen_count']}/{agg['n_trials']} | "
            f"{agg['mean_chi_eff']} | {agg['mean_pr_traj']} | {agg['mean_drift']} | {agg['mean_uniq']} |"
        )
    md.append("\n## Per-Trial Results\n")
    md.append("| Condition | Probe | Score | AttnEnt | `chi_eff` | `PR_traj` | Drift | Uniq | Degen | Verdict |")
    md.append("|---|---|---:|---:|---:|---:|---:|---:|---|---|")
    for r in results:
        md.append(
            f"| {r['cond']} | {r['probe_id']} | {r['score']} | {r['attention_entropy_last']} | "
            f"{r['chi_eff_mean']} | {r['pr_traj']} | {r['contract_drift']} | {r['unique_ratio']} | "
            f"{r['degenerate_flag']} | {r['feedback_verdict']} ({r['resonance_score']}) |"
        )
    (out_dir / "official_report.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"\nDONE Official Battery: {len(results)} trials -> {out_dir}")


if __name__ == "__main__":
    main()
