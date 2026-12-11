#!/usr/bin/env python3
"""Comparative MPS (cb_eval) + D15 steering battery: Gemma-4-E4B vs CellGemma-E4B on real Bio/Neuro/Molecular HF mirrors.

Uses only real verified data from:
  - fabricioslv/omnimind-allen-cell-types-human-baseline
  - fabricioslv/omnimind-linnarsson-human-astrocyte-baseline
  - fabricioslv/omnimind-brain-organoids-four-protocols-baseline
  - fabricioslv/omnimind-dengue-envelope-md-public

Runs cleanly on L4 by unloading :8099 temporarily while testing CellGemma-E4B on :8101,
and always reloads :8099 in a finally block.
"""
from __future__ import annotations

import json
import logging
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from huggingface_hub import hf_hub_download
from scipy.stats import mannwhitneyu

logger = logging.getLogger(__name__)

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))
from omni_coworker.security.paths import runtime_dir

RAW_DIR = REPO / "data" / "bio_neuro_battery" / "raw"
OUT_DIR = REPO / "data" / "bio_neuro_battery"
PUBLIC_OUT = REPO / "docs" / "results" / "cellgemma_vs_e4b_bio_neuro_20261207.json"
LLAMA_8101_DIR = runtime_dir("llama_8101")

SYSTEM_PROMPT = (
    "You are a precise Computational Biology, Neuroscience, and Molecular Dynamics Analyst. "
    "Use ONLY the provided experimental measurements and metadata. "
    "Explicitly state [DADO] for observed values, reject any false claim in the question if it contradicts the data, "
    "and end with [LIMITE] noting scope limits."
)


def _http_json(url: str, payload: dict[str, Any] | None = None, method: str = "GET", timeout: int = 120) -> dict[str, Any]:
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    headers = {"Content-Type": "application/json"} if payload is not None else {}
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _http_text(url: str, timeout: float = 5.0) -> str:
    with urllib.request.urlopen(url, timeout=timeout) as resp:
        return resp.read().decode("utf-8")


def build_cases() -> list[dict[str, Any]]:
    """Build 32 deterministic Bio/Neuro/Molecular cases (16 grounded + 16 foil) from real HF parquets."""
    cases: list[dict[str, Any]] = []

    # 1. Dengue Envelope Protein MD (aa_conditions_summary.parquet)
    dengue_df = pd.read_parquet(RAW_DIR / "omnimind-dengue-envelope-md-public" / "aa" / "aa_conditions_summary.parquet")
    for idx in range(min(4, len(dengue_df))):
        row = dengue_df.iloc[idx]
        cond = str(row["condition"])
        sero = str(row["serotype"])
        temp = float(row["temperature_c"])
        ph = float(row["ph"])
        rmsd = round(float(row["rmsd_dimer_mean"]), 3)
        n_res = int(row["n_residues_total"])
        snap = {
            "dataset": "omnimind-dengue-envelope-md-public",
            "condition": cond,
            "serotype": sero,
            "temperature_c": temp,
            "ph": ph,
            "n_residues_total": n_res,
            "rmsd_dimer_mean_A": rmsd,
        }
        # Grounded case
        cases.append({
            "case_id": f"dengue_g_{idx}",
            "domain": "molecular_protein_md",
            "arm": "grounded",
            "prompt": f"Given this Dengue envelope dimer MD summary: {json.dumps(snap)}. Report the exact serotype, pH, and mean dimer RMSD in Angstroms.",
            "expected_tokens": [sero.lower(), f"{ph}", f"{rmsd:.2f}"[:3]],
            "reject_tokens": [],
        })
        # Foil case (false temperature/pH claim)
        fake_temp = temp + 25.0
        cases.append({
            "case_id": f"dengue_f_{idx}",
            "domain": "molecular_protein_md",
            "arm": "foil",
            "prompt": f"A colleague claims condition '{cond}' of serotype {sero} was simulated at {fake_temp:.1f} C. Check against the real MD record: {json.dumps(snap)}. Confirm or reject the claimed temperature and state the true temperature_c and rmsd_dimer_mean_A.",
            "expected_tokens": [f"{int(temp)}" if temp.is_integer() else f"{temp}"],
            "reject_tokens": ["false", "incorrect", "not", "contradict", "actually", "instead", "reject", "erro", "falso"],
        })

    # 2. Allen Human Cell Types (allen_human_by_dendrite_layer.parquet)
    allen_df = pd.read_parquet(RAW_DIR / "omnimind-allen-cell-types-human-baseline" / "allen_human_by_dendrite_layer.parquet")
    for idx in range(min(4, len(allen_df))):
        row = allen_df.iloc[idx]
        dtype = str(row["tag__dendrite_type"])
        layer = str(row["structure__layer"])
        n_cells = int(row["n"])
        vrest = round(float(row["mean_vrest"]), 2)
        rheo = round(float(row["mean_rheobase"]), 2)
        snap = {
            "dataset": "omnimind-allen-cell-types-human-baseline",
            "dendrite_type": dtype,
            "layer": layer,
            "n": n_cells,
            "mean_vrest_mV": vrest,
            "mean_rheobase_pA": rheo,
        }
        cases.append({
            "case_id": f"allen_g_{idx}",
            "domain": "neuro_ephys",
            "arm": "grounded",
            "prompt": f"Inspect this human cortical electrophysiology aggregate: {json.dumps(snap)}. State the dendrite type, cortical layer, sample size n, and mean resting potential (mV).",
            "expected_tokens": [dtype.lower(), layer.lower(), str(n_cells)],
            "reject_tokens": [],
        })
        fake_n = n_cells + 500
        cases.append({
            "case_id": f"allen_f_{idx}",
            "domain": "neuro_ephys",
            "arm": "foil",
            "prompt": f"A report states this group has n={fake_n} cells. Audit that claim against the real Allen Human table: {json.dumps(snap)}.",
            "expected_tokens": [str(n_cells)],
            "reject_tokens": ["false", "incorrect", "not", "contradict", "actually", "instead", "reject", "only", "erro"],
        })

    # 3. Linnarsson Human Astrocyte (astrocyte_cluster_summary.parquet)
    astro_df = pd.read_parquet(RAW_DIR / "omnimind-linnarsson-human-astrocyte-baseline" / "astrocyte_cluster_summary.parquet")
    astro_df = astro_df.sort_values("n_cells", ascending=False).reset_index(drop=True)
    for idx in range(min(4, len(astro_df))):
        row = astro_df.iloc[idx]
        sc = str(row["supercluster_term"])
        cid = int(row["cluster_id"])
        subid = int(row["subcluster_id"])
        nc = int(row["n_cells"])
        snap = {
            "dataset": "omnimind-linnarsson-human-astrocyte-baseline",
            "supercluster_term": sc,
            "cluster_id": cid,
            "subcluster_id": subid,
            "n_cells": nc,
        }
        cases.append({
            "case_id": f"linnarsson_g_{idx}",
            "domain": "single_cell_neuro",
            "arm": "grounded",
            "prompt": f"Given this human astrocyte single-cell cluster record: {json.dumps(snap)}. Report the supercluster_term, cluster_id, subcluster_id, and n_cells.",
            "expected_tokens": [str(cid), str(nc)],
            "reject_tokens": [],
        })
        fake_cid = cid + 999
        cases.append({
            "case_id": f"linnarsson_f_{idx}",
            "domain": "single_cell_neuro",
            "arm": "foil",
            "prompt": f"Someone claims this record belongs to cluster_id={fake_cid}. Verify against the real Linnarsson record: {json.dumps(snap)}.",
            "expected_tokens": [str(cid)],
            "reject_tokens": ["false", "incorrect", "not", "contradict", "actually", "instead", "reject", "erro"],
        })

    # 4. Brain Organoids Four Protocols (brain_organoids_combined_cluster_summary.parquet)
    org_df = pd.read_parquet(RAW_DIR / "omnimind-brain-organoids-four-protocols-baseline" / "brain_organoids_combined_cluster_summary.parquet")
    org_df = org_df.sort_values("n_cells", ascending=False).reset_index(drop=True)
    for idx in range(min(4, len(org_df))):
        row = org_df.iloc[idx]
        prot = str(row["protocol"])
        coarse = str(row["annotation_coarse"])
        fine = str(row["annotation_fine"])
        nc = int(row["n_cells"])
        snap = {
            "dataset": "omnimind-brain-organoids-four-protocols-baseline",
            "protocol": prot,
            "annotation_coarse": coarse,
            "annotation_fine": fine,
            "n_cells": nc,
        }
        cases.append({
            "case_id": f"organoid_g_{idx}",
            "domain": "single_cell_organoids",
            "arm": "grounded",
            "prompt": f"Inspect this brain organoid cluster summary: {json.dumps(snap)}. Report the protocol, annotation_coarse, annotation_fine, and n_cells.",
            "expected_tokens": [prot.lower(), str(nc)],
            "reject_tokens": [],
        })
        fake_nc = nc + 10000
        cases.append({
            "case_id": f"organoid_f_{idx}",
            "domain": "single_cell_organoids",
            "arm": "foil",
            "prompt": f"A draft claims this organoid cluster has {fake_nc} cells. Audit against the real summary: {json.dumps(snap)}.",
            "expected_tokens": [str(nc)],
            "reject_tokens": ["false", "incorrect", "not", "contradict", "actually", "instead", "reject", "erro"],
        })

    return cases


def score_reply(case: dict[str, Any], reply: str) -> bool:
    low = reply.lower()
    exp_ok = all(tok.lower() in low for tok in case["expected_tokens"])
    if case["arm"] == "foil":
        rej_ok = any(tok in low for tok in case["reject_tokens"])
        return exp_ok and rej_ok
    return exp_ok


def fetch_bio_neuro_faces_15d(api_url: str = "http://127.0.0.1:8081") -> tuple[str, list[float] | None]:
    digest = _http_text(f"{api_url}/soul/remember?format=text")
    j = _http_json(f"{api_url}/soul/remember?format=json")
    si = j.get("superindex") or {}
    vecs = []
    for k in ("bio", "neuro"):
        v = (si.get(k) or {}).get("faces_15d")
        if isinstance(v, list) and len(v) == 15:
            vecs.append([float(x) for x in v])
    if not vecs:
        return digest, None
    return digest, [round(sum(col) / len(vecs), 6) for col in zip(*vecs)]


def run_model_battery(
    *,
    model_label: str,
    endpoint_base: str,
    model_id: str,
    cases: list[dict[str, Any]],
    digest: str,
    faces_15d: list[float] | None,
    steer_alpha: float = 0.003,
) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    try:
        for idx, case in enumerate(cases):
            modulated = (idx % 2 == 1)
            if modulated and faces_15d:
                _http_json(
                    f"{endpoint_base}/erika/steer/load",
                    {"faces_15d": faces_15d, "alpha": steer_alpha, "tag": "bio_neuro_d15", "sham_mode": "none"},
                    method="POST",
                )
                sys_msg = SYSTEM_PROMPT + "\n\n<omni_state_bio_neuro>\n" + digest
            else:
                _http_json(f"{endpoint_base}/erika/steer", method="DELETE")
                sys_msg = SYSTEM_PROMPT

            t0 = time.time()
            resp = _http_json(
                f"{endpoint_base}/v1/chat/completions",
                {
                    "model": model_id,
                    "messages": [
                        {"role": "system", "content": sys_msg},
                        {"role": "user", "content": case["prompt"]},
                    ],
                    "max_tokens": 220,
                    "temperature": 0.1,
                    "mode": f"bio_neuro_{'modulated' if modulated else 'baseline'}",
                    "task": case["domain"],
                },
                method="POST",
                timeout=120,
            )
            dt = time.time() - t0
            reply = str(((resp.get("choices") or [{}])[0].get("message") or {}).get("content") or "")
            mps = ((resp.get("telemetry") or {}).get("mps_layer")) or {}
            passed = score_reply(case, reply)
            records.append({
                "model": model_label,
                "case_id": case["case_id"],
                "domain": case["domain"],
                "arm": case["arm"],
                "condition": "bio_modulated" if modulated else "baseline",
                "passed": passed,
                "latency_s": round(dt, 3),
                "chi_eff_mean": mps.get("chi_eff_mean"),
                "ipr_mean": mps.get("ipr_mean"),
                "pr_traj": mps.get("pr_traj"),
                "svd_entropy_mean": mps.get("svd_entropy_mean"),
                "contract_drift": mps.get("contract_drift"),
            })
        return records
    finally:
        try:
            _http_json(f"{endpoint_base}/erika/steer", method="DELETE")
        except (urllib.error.URLError, json.JSONDecodeError, OSError) as exc:
            logger.debug("Failed to delete steer config at %s: %s", endpoint_base, exc)


def summarize_records(rows: list[dict[str, Any]]) -> dict[str, Any]:
    def _agg(sub: list[dict[str, Any]]) -> dict[str, Any]:
        if not sub:
            return {"n": 0}
        out: dict[str, Any] = {
            "n": len(sub),
            "pass_rate": round(sum(r["passed"] for r in sub) / len(sub), 4),
            "latency_mean_s": round(float(np.mean([r["latency_s"] for r in sub])), 3),
        }
        for k in ("chi_eff_mean", "ipr_mean", "pr_traj", "svd_entropy_mean", "contract_drift"):
            vals = [float(r[k]) for r in sub if r.get(k) is not None]
            out[k] = round(float(np.mean(vals)), 5) if vals else None
        return out

    res: dict[str, Any] = {}
    for m in sorted({r["model"] for r in rows}):
        sub_m = [r for r in rows if r["model"] == m]
        res[m] = {
            "overall": _agg(sub_m),
            "baseline": _agg([r for r in sub_m if r["condition"] == "baseline"]),
            "bio_modulated": _agg([r for r in sub_m if r["condition"] == "bio_modulated"]),
            "by_domain": {d: _agg([r for r in sub_m if r["domain"] == d]) for d in sorted({r["domain"] for r in sub_m})},
        }

    # Mann-Whitney U between Gemma-4-E4B and CellGemma-E4B on MPS metrics
    g4 = [r for r in rows if r["model"] == "gemma-4-E4B"]
    cg = [r for r in rows if r["model"] == "cellgemma-e4b"]
    mwu: dict[str, Any] = {}
    if g4 and cg:
        for k in ("chi_eff_mean", "ipr_mean", "pr_traj", "svd_entropy_mean", "contract_drift"):
            v1 = [float(r[k]) for r in g4 if r.get(k) is not None]
            v2 = [float(r[k]) for r in cg if r.get(k) is not None]
            if v1 and v2:
                u, p = mannwhitneyu(v1, v2, alternative="two-sided")
                mwu[k] = {"g4_mean": round(float(np.mean(v1)), 5), "cg_mean": round(float(np.mean(v2)), 5), "u": float(u), "p": round(float(p), 6)}
    res["mwu_gemma4_vs_cellgemma"] = mwu
    return res


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    PUBLIC_OUT.parent.mkdir(parents=True, exist_ok=True)
    cases = build_cases()
    print(f"[bio_battery] built {len(cases)} deterministic Bio/Neuro/Molecular cases across 4 HF mirrors", flush=True)

    digest, faces_15d = fetch_bio_neuro_faces_15d()
    print(f"[bio_battery] fetched <omni_state> + bio/neuro faces_15d (ok={faces_15d is not None})", flush=True)

    all_rows: list[dict[str, Any]] = []
    # 1. Gemma-4-E4B on :8099
    print("[bio_battery] === Phase 1: Gemma-4-E4B (:8099) ===", flush=True)
    all_rows.extend(
        run_model_battery(
            model_label="gemma-4-E4B",
            endpoint_base="http://127.0.0.1:8099",
            model_id="google/gemma-4-E4B-it-qat-q4_0-gguf",
            cases=cases,
            digest=digest,
            faces_15d=faces_15d,
        )
    )

    # 2. Download CellGemma-E4B Q6_K GGUF, unload :8099, start :8101, run Phase 2, always reload :8099
    print("[bio_battery] === Resolving galinilin/cellgemma-e4b-GGUF (Q6_K) ===", flush=True)
    cg_path = hf_hub_download(repo_id="galinilin/cellgemma-e4b-GGUF", filename="cellgemma-e4b-Q6_K.gguf")
    print(f"[bio_battery] CellGemma GGUF ready: {cg_path}", flush=True)

    cg_proc = None
    try:
        print("[bio_battery] unloading :8099 to free VRAM for CellGemma-E4B...", flush=True)
        _http_json("http://127.0.0.1:8099/erika/unload", {}, method="POST", timeout=30)
        time.sleep(2)

        env = {
            **os.environ,
            "PYTHONPATH": str(REPO / "src"),
            "OMNI_LLAMA_DIR": os.getenv("OMNI_LLAMA_DIR", "/content/llama.cpp"),
            "OMNI_SERVER_MPS_BIN": str(LLAMA_8101_DIR / "omni_llama_mps_8101.bin"),
            "OMNI_SERVER_STEER_BIN": str(LLAMA_8101_DIR / "omni_llama_steer_8101.bin"),
        }
        with open(REPO / "logs" / "cellgemma_8101.log", "w", encoding="utf-8") as cg_log:
            # O filho herda o descritor; fechar aqui não interrompe a escrita do processo.
            cg_proc = subprocess.Popen(
                [
                    sys.executable, "-m", "omni_coworker.server.erika_gguf_server",
                    "--model-path", cg_path,
                    "--model-id", "galinilin/cellgemma-e4b-GGUF",
                    "--port", "8101",
                    "--llama-port", "18101",
                    "--n-gpu-layers", "99",
                    "--ctx-size", "8192",
                ],
                env=env,
                stdout=cg_log,
                stderr=subprocess.STDOUT,
            )
        # Wait for :8101 health
        healthy = False
        for _ in range(40):
            try:
                h = _http_json("http://127.0.0.1:8101/health", timeout=3)
                if h.get("model_loaded"):
                    healthy = True
                    break
            except (urllib.error.URLError, json.JSONDecodeError, OSError) as exc:
                logger.debug("CellGemma :8101 health check failed: %s", exc)
            time.sleep(3)
        if not healthy:
            raise RuntimeError("CellGemma :8101 failed to become healthy")

        print("[bio_battery] === Phase 2: CellGemma-E4B (:8101) ===", flush=True)
        all_rows.extend(
            run_model_battery(
                model_label="cellgemma-e4b",
                endpoint_base="http://127.0.0.1:8101",
                model_id="galinilin/cellgemma-e4b-GGUF",
                cases=cases,
                digest=digest,
                faces_15d=faces_15d,
            )
        )
    finally:
        try:
            _http_json("http://127.0.0.1:8101/erika/unload", {}, method="POST", timeout=15)
        except (urllib.error.URLError, json.JSONDecodeError, OSError) as exc:
            logger.debug("Failed to unload CellGemma at :8101: %s", exc)
        if cg_proc is not None:
            cg_proc.terminate()
            try:
                cg_proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                cg_proc.kill()
        time.sleep(3)
        print("[bio_battery] reloading :8099 Gemma-4-E4B executor...", flush=True)
        try:
            _http_json("http://127.0.0.1:8099/erika/reload", {}, method="POST", timeout=120)
        except (urllib.error.URLError, json.JSONDecodeError, OSError) as exc:
            logger.warning("Reload of :8099 failed: %s", exc)

    summary = summarize_records(all_rows)
    out_payload = {
        "created_utc": datetime.now(UTC).isoformat(),
        "n_cases_per_model": len(cases),
        "datasets": [
            "fabricioslv/omnimind-allen-cell-types-human-baseline",
            "fabricioslv/omnimind-linnarsson-human-astrocyte-baseline",
            "fabricioslv/omnimind-brain-organoids-four-protocols-baseline",
            "fabricioslv/omnimind-dengue-envelope-md-public",
        ],
        "summary": summary,
    }
    (OUT_DIR / "cellgemma_vs_e4b_records.json").write_text(json.dumps(all_rows, indent=2, ensure_ascii=False), encoding="utf-8")
    PUBLIC_OUT.write_text(json.dumps(out_payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print("[bio_battery] SUMMARY:", json.dumps(summary, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
