#!/usr/bin/env python3
"""Official v3 Music + Erika Torch Factorial Battery (The Resonant Brain).

Unconfounded design:
- Intra-session F0_silence (alpha=0.0)
- 2 styles (Satie calm, Bach rhythmic) x 3 regimes (F1 real, F2 phase-shuffled, F3 ART-adaptive)
  x 3 gains alpha in {0.005, 0.008, 0.012} = 18 + 1 = 19 conditions
- 5 probes per condition (WCST, Stroop, N-back, IGT, reasoning_kuramoto) = 95 trials
- max_tokens >= 768 (eliminates WCST/IGT truncation artifact)
- Leisman-Koch phase_delay_T=2.4, ART vigilance rho=0.45, PCA on-manifold [10,15,21]
- Clean separation of probe_score vs telemetry_state, plus incremental JSONL checkpointing.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
import shutil
import sys
import time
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


TASKS = {
    "cognitivo_wcst": ("build_wcst_prompt_v2", "_score_wcst_v2"),
    "cognitivo_stroop": ("build_stroop_prompt_v2", "_score_stroop_v2"),
    "cognitivo_nback": (None, "_score_nback_v2"),
    "cognitivo_igt": (None, "_score_igt_v2"),
}


def _http_json(url: str, payload: dict[str, Any] | None = None, timeout: int = 240) -> dict[str, Any]:
    url = safe_http_url(url)
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(  # NOSONAR - URL validated by safe_http_url above (loopback/allowlist); SSRF guarded
        url,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST" if payload is not None else "GET",
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:  # NOSONAR - URL validated by safe_http_url above (loopback/allowlist); SSRF guarded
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
    ap = argparse.ArgumentParser(description="Official v3 Factorial Music + Erika Torch Battery")
    ap.add_argument("--url", default="http://127.0.0.1:8099")
    ap.add_argument("--out-dir", default=str(ROOT / "data" / "music_experiment_official_v3"))
    ap.add_argument("--max-tokens", type=int, default=768)
    ap.add_argument("--include-afro", action="store_true")
    ap.add_argument("--alphas", default="0.005,0.008,0.012")
    ap.add_argument("--phase-delay-T", type=float, default=2.4)
    ap.add_argument("--proj-mode", default="pca", choices=["pca", "qr"])
    args = ap.parse_args()

    try:
        safe_http_url(args.url)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        raise SystemExit(2)

    try:
        out_dir = confine_path(args.out_dir, default=str(ROOT / "data" / "music_experiment_official_v3"))
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        raise SystemExit(2)
    npz_dir = out_dir / "npz"
    out_dir.mkdir(parents=True, exist_ok=True)
    npz_dir.mkdir(parents=True, exist_ok=True)
    trace_path = out_dir / "thinking_trace.jsonl"
    trace_path.write_text("", encoding="utf-8")

    health = _http_json(f"{args.url}/health")
    print(f"Official v3 Battery on {health.get('model')} | vram={health.get('vram_gb')}GB | proj={args.proj_mode} | T={args.phase_delay_T} | max_tokens={args.max_tokens}")

    probes = _load_canonical_probes()
    tracks: list[tuple[str, str]] = [
        ("satie", str(CORPUS / "satie_debussy_gymnopedie.wav")),
        ("bach", str(CORPUS / "bach_goldberg_var1.flac")),
    ]
    if args.include_afro:
        tracks.extend([
            ("afro_xango", str(CORPUS / "afro_xango_kao_kabecile.wav")),
            ("afro_iemanja", str(CORPUS / "afro_iemanja_odoya.wav")),
            ("afro_ogum", str(CORPUS / "afro_ogum_caminhos.wav")),
            ("afro_pai_joaquim", str(CORPUS / "afro_pai_joaquim_tempo_cafe.wav")),
            ("afro_vo_maria", str(CORPUS / "afro_vo_maria_conga_cafe_silencio.wav")),
            ("afro_vovo_catarina", str(CORPUS / "afro_vovo_catarina_conselho.wav")),
        ])
    alphas = tuple(float(x.strip()) for x in args.alphas.split(",") if x.strip())

    conditions: list[dict[str, Any]] = [
        {"cond": "C00_F0_silence", "style": "silence", "regime": "F0", "audio_path": None, "alpha": 0.0}
    ]
    idx = 1
    for style, apath in tracks:
        for regime in ("F1", "F2", "F3"):
            for alpha in alphas:
                conditions.append({
                    "cond": f"C{idx:02d}_{regime}_{style}_a{round(alpha*1000):03d}",
                    "style": style,
                    "regime": regime,
                    "audio_path": apath,
                    "alpha": alpha,
                })
                idx += 1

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
                    "phase_delay_T": args.phase_delay_T,
                })
            print(
                f"\n=== {c['cond']} | regime={m_state.get('regime')} alpha={m_state.get('alpha')} "
                f"layers={m_state.get('target_layers')} T={m_state.get('phase_delay_T')} beta_1f={m_state.get('beta_1f')} ===",
                flush=True,
            )

            for probe_id, prompt, scorer in probes:
                t0 = time.time()
                resp = _http_json(f"{args.url}/v1/chat/completions", {
                    "messages": [{"role": "user", "content": prompt}],
                    "max_tokens": args.max_tokens,
                    "temperature": 0.2,
                    "mode": f"v3_{c['cond']}",
                    "task": probe_id,
                })
                dt = round(time.time() - t0, 2)
                text = resp["choices"][0]["message"]["content"]
                gen_tokens = int((resp.get("usage") or {}).get("completion_tokens") or 0)
                truncated = gen_tokens >= args.max_tokens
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
                    "style": c["style"],
                    "regime": c["regime"],
                    "target_alpha": c["alpha"],
                    "probe_id": probe_id,
                    "elapsed_s": dt,
                    "gen_tokens": gen_tokens,
                    "truncated": truncated,
                    "probe_score": score_val,
                    "telemetry_state": {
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
                        "beta_1f": mr.get("beta_1f"),
                        "phase_delay_T": mr.get("phase_delay_T"),
                        "art_vigilance_flag": fb.get("art_vigilance_flag"),
                        "kuramoto_r_music": mr.get("kuramoto_r_music"),
                        "proj_info": mr.get("proj_info"),
                        "feedback_verdict": fb.get("verdict"),
                    },
                    "npz_snapshot": latest_npz,
                }
                results.append(row)
                with open(trace_path, "a", encoding="utf-8") as fh:
                    fh.write(json.dumps({**row, "response_text": text}, ensure_ascii=False) + "\n")
                ts_d = row["telemetry_state"]
                print(
                    f"  [{probe_id}] {dt}s tok={gen_tokens} trunc={truncated} | score={score_val} | "
                    f"PR={ts_d['pr_traj']} | chi={ts_d['chi_eff_mean']} | uniq={ts_d['unique_ratio']} | "
                    f"degen={ts_d['degenerate_flag']} | art_vig={ts_d['art_vigilance_flag']}",
                    flush=True,
                )
    finally:
        try:
            _http_json(f"{args.url}/erika/music/stop", {})
        except OSError as exc:
            print(f"warn: music/stop cleanup failed: {exc}")

    by_cond: dict[str, dict[str, Any]] = {}
    for c in conditions:
        cid = c["cond"]
        sub = [r for r in results if r["cond"] == cid]
        cog = [r for r in sub if r["probe_score"] is not None]
        def _avg(vals: list[Any]) -> Any:
            nums = [float(v) for v in vals if v is not None]
            return round(sum(nums) / len(nums), 4) if nums else None

        by_cond[cid] = {
            "style": c["style"],
            "regime": c["regime"],
            "target_alpha": c["alpha"],
            "n_trials": len(sub),
            "truncated_count": sum(1 for r in sub if r["truncated"]),
            "cog_mean_score": round(sum(r["probe_score"] for r in cog) / max(1, len(cog)), 2),
            "degen_count": sum(1 for r in sub if r["telemetry_state"].get("degenerate_flag")),
            "mean_chi_eff": _avg([r["telemetry_state"].get("chi_eff_mean") for r in sub]),
            "mean_pr_traj": _avg([r["telemetry_state"].get("pr_traj") for r in sub]),
            "mean_drift": _avg([r["telemetry_state"].get("contract_drift") for r in sub]),
            "mean_uniq": _avg([r["telemetry_state"].get("unique_ratio") for r in sub]),
        }

    summary = {"model": health.get("model"), "n_trials": len(results), "by_condition": by_cond, "results": results}
    (out_dir / "official_v3_summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")

    md = [
        f"# Official v3 Factorial Music + Erika Torch Battery ({health.get('model')})\n",
        "## Summary by Condition (19 conditions × 5 probes = 95 trials)\n",
        "| Condition | Style | Regime | Alpha | Cog Mean Score | Trunc | Degen | Mean `chi_eff` | Mean `PR_traj` | Mean Drift | Mean Uniq |",
        "|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for cid, agg in by_cond.items():
        md.append(
            f"| {cid} | {agg['style']} | {agg['regime']} | {agg['target_alpha']} | {agg['cog_mean_score']} | "
            f"{agg['truncated_count']}/{agg['n_trials']} | {agg['degen_count']}/{agg['n_trials']} | "
            f"{agg['mean_chi_eff']} | {agg['mean_pr_traj']} | {agg['mean_drift']} | {agg['mean_uniq']} |"
        )
    (out_dir / "official_v3_report.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"\nDONE Official v3 Battery: {len(results)} trials -> {out_dir}")


if __name__ == "__main__":
    main()
