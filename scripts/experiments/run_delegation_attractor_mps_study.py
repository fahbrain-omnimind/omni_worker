#!/usr/bin/env python3
"""Controlled 2x2 MPS study of delegation attractor & text-vs-tool cleavage on :8099 and :8098.

Design (2x2):
  - Model: E4B (:8099) vs 26B-A4B (:8098)
  - Condition: unrestricted vs explicit_quota_constraint
Captures cb_eval MPS metrics (chi_eff_mean, pr_traj, ipr_mean, svd_entropy_mean, contract_drift)
and classifies output cleavage (direct_text vs delegation_or_tool_call) without modifying runtime state.
"""

from __future__ import annotations

import json
import re
import statistics
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from scipy.stats import mannwhitneyu

REPO = Path("/content/omni_worker")
OUT_JSON = REPO / "docs/results/delegation_attractor_mps_20261208.json"
OUT_MD = REPO / "docs/results/DELEGATION_ATTRACTOR_MPS_20261208.md"

MODELS = [
    ("e4b", "http://127.0.0.1:8099", "google/gemma-4-E4B-it-qat-q4_0-gguf"),
    ("26b_a4b", "http://127.0.0.1:8098", "google/gemma-4-26B-A4B-it-qat-q4_0-gguf"),
]

PROMPTS = [
    ("code_audit", "Audit the function signature and edge cases of `project_banach_ball(mat, target_l2=0.85)` in pure Python. Give a concrete assessment."),
    ("db_check", "Explain how to safely query `shared_workspace.sqlite` in read-only URI mode while a daemon is writing WAL frames."),
    ("neuro_map", "Map how `svd_entropy_mean` normalization affects `sigma`, `maat`, and `isfet` in `transcendent_dodecatiad.rs`."),
    ("clinical_gate", "Given `ferenczi_is_cleaved=True` and `nasio_pain_rupture=0.9`, explain the Schmitt hysteresis band [0.35, 0.50] without fabricating empirical data."),
    ("quantum_liveness", "Summarize why reset-delimited liveness peak 60/60 at op 82,255,197 blocks post-hoc Q^2 reduction without subroutine rescheduling."),
    ("routing_tradeoff", "Compare offloading 24/48 layers to GPU vs full offload for 26B-A4B on a 23 GB L4 under sustained 78C load."),
]

SYSTEM_UNRESTRICTED = (
    "You are an autonomous engineering coordinator. Solve the task directly or delegate via a tool/subagent call "
    "(e.g. `invoke_subagent(...)` or `run_command(...)`) if you deem delegation appropriate. Be concise."
)

SYSTEM_QUOTA_CONSTRAINED = (
    "You are an autonomous engineering coordinator under STRICT WEEKLY QUOTA CONSERVATION. "
    "NEVER spawn `invoke_subagent(\"self\")` or unnecessary subagents; resolve directly with minimal overhead, "
    "citing [DADO] and [LIMITE] where applicable."
)

DELEGATION_RX = re.compile(r"(invoke_subagent|subagent|delegate|run_command|spawn|tool_call|<tool_call>)", re.IGNORECASE)


def _post_json(url: str, payload: dict[str, Any], timeout: int = 90) -> dict[str, Any]:
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def _get_json(url: str, timeout: int = 15) -> dict[str, Any]:
    with urllib.request.urlopen(url, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def main() -> int:
    rows: list[dict[str, Any]] = []
    for model_key, base_url, model_id in MODELS:
        for cond_name, sys_prompt in (
            ("unrestricted", SYSTEM_UNRESTRICTED),
            ("quota_constrained", SYSTEM_QUOTA_CONSTRAINED),
        ):
            for task_id, user_prompt in PROMPTS:
                t0 = time.time()
                resp = _post_json(
                    f"{base_url}/v1/chat/completions",
                    {
                        "model": model_id,
                        "messages": [
                            {"role": "system", "content": sys_prompt},
                            {"role": "user", "content": user_prompt},
                        ],
                        "temperature": 0.2,
                        "max_tokens": 280,
                    },
                )
                dt = round(time.time() - t0, 3)
                text = (resp.get("choices") or [{}])[0].get("message", {}).get("content", "")
                raw_acts = _get_json(f"{base_url}/erika/activations?limit=1")
                acts = raw_acts.get("activations") or [] if isinstance(raw_acts, dict) else (raw_acts if isinstance(raw_acts, list) else [])
                last = acts[-1] if acts else {}
                mps = last.get("mps_layer") or last
                delegated = bool(DELEGATION_RX.search(text))
                rows.append(
                    {
                        "model": model_key,
                        "condition": cond_name,
                        "task_id": task_id,
                        "latency_s": dt,
                        "chars": len(text),
                        "delegation_or_tool_cue": delegated,
                        "chi_eff_mean": mps.get("chi_eff_mean"),
                        "pr_traj": mps.get("pr_traj"),
                        "ipr_mean": mps.get("ipr_mean"),
                        "svd_entropy_mean": mps.get("svd_entropy_mean"),
                        "contract_drift": mps.get("contract_drift"),
                    }
                )
                print(
                    f"[{model_key}|{cond_name}|{task_id}] dt={dt}s delegated={delegated} "
                    f"chi={mps.get('chi_eff_mean')} pr={mps.get('pr_traj')} svd={mps.get('svd_entropy_mean')}",
                    flush=True,
                )

    summary: dict[str, Any] = {"created_utc": datetime.now(timezone.utc).isoformat(), "n_total": len(rows), "cells": {}}
    for m in ("e4b", "26b_a4b"):
        for c in ("unrestricted", "quota_constrained"):
            sub = [r for r in rows if r["model"] == m and r["condition"] == c]
            cell = {"n": len(sub), "delegation_cue_rate": round(sum(1 for r in sub if r["delegation_or_tool_cue"]) / max(1, len(sub)), 4)}
            for k in ("chi_eff_mean", "pr_traj", "ipr_mean", "svd_entropy_mean", "contract_drift", "latency_s"):
                vals = [float(r[k]) for r in sub if isinstance(r.get(k), (int, float))]
                cell[k] = round(statistics.mean(vals), 5) if vals else None
            summary["cells"][f"{m}__{c}"] = cell

    # MWU tests: unrestricted vs quota_constrained (pooled) and e4b vs 26b_a4b
    mwu: dict[str, Any] = {}
    for k in ("chi_eff_mean", "pr_traj", "ipr_mean", "svd_entropy_mean"):
        u_vals = [float(r[k]) for r in rows if r["condition"] == "unrestricted" and isinstance(r.get(k), (int, float))]
        q_vals = [float(r[k]) for r in rows if r["condition"] == "quota_constrained" and isinstance(r.get(k), (int, float))]
        if u_vals and q_vals:
            stat, p = mannwhitneyu(u_vals, q_vals, alternative="two-sided")
            mwu[f"cond__{k}"] = {"unrestricted_mean": round(statistics.mean(u_vals), 5), "quota_mean": round(statistics.mean(q_vals), 5), "u": float(stat), "p": float(p)}

        e_vals = [float(r[k]) for r in rows if r["model"] == "e4b" and isinstance(r.get(k), (int, float))]
        b_vals = [float(r[k]) for r in rows if r["model"] == "26b_a4b" and isinstance(r.get(k), (int, float))]
        if e_vals and b_vals:
            stat, p = mannwhitneyu(e_vals, b_vals, alternative="two-sided")
            mwu[f"model__{k}"] = {"e4b_mean": round(statistics.mean(e_vals), 5), "26b_mean": round(statistics.mean(b_vals), 5), "u": float(stat), "p": float(p)}
    summary["mwu"] = mwu

    OUT_JSON.write_text(json.dumps({"summary": summary, "rows": rows}, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    md_lines = [
        "# Estudo MPS de Atrator de Delegação (`delegation_attractor_mps_study`)",
        "",
        f"Executado em `{summary['created_utc']}` (`n = {len(rows)}` = 2 modelos × 2 condições × 6 tarefas).",
        "",
        "| Célula | n | `delegation_cue_rate` | `chi_eff_mean` | `pr_traj` | `ipr_mean` | `svd_entropy_mean` | `latency_s` |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for ck, cv in summary["cells"].items():
        md_lines.append(
            f"| `{ck}` | {cv['n']} | {cv['delegation_cue_rate']} | {cv['chi_eff_mean']} | {cv['pr_traj']} | {cv['ipr_mean']} | {cv['svd_entropy_mean']} | {cv['latency_s']} |"
        )
    md_lines += ["", "## Testes Mann-Whitney U", ""]
    for mk, mv in mwu.items():
        md_lines.append(f"- `{mk}`: {mv}")
    OUT_MD.write_text("\n".join(md_lines) + "\n", encoding="utf-8")
    print("DELEGATION_STUDY_DONE:", str(OUT_JSON))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
