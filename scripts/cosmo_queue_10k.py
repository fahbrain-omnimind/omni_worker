#!/usr/bin/env python3
"""Queue manager for the 10,000-image Cosmophysics Multimodal Benchmark (20 batches x 500 images).

Streams real galaxy morphology images from Hugging Face (`matthieulel/galaxy10_decals`)
into 20 balanced batches of 500 cases each (200 Blind, 150 Foil, 150 Grounded), runs
inference against the multimodal Gemma-4 server (:8099) with `cb_eval` MPS capture,
checkpoints progress every 50 cases, and tracks per-batch audit status for Hermes/Kilo.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
import time
import urllib.request
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from datasets import concatenate_datasets, load_dataset

from omni_coworker.cosmophysics.benchmark import (
    RUBRIC_VERSION,
    BenchmarkCase,
    mann_whitney_cb_eval,
    rubric_sha256,
    score_response,
)
from omni_coworker.cosmophysics.observer import CosmoObserver

REPO_ROOT = Path(__file__).resolve().parent.parent
QUEUE_DIR = REPO_ROOT / "data" / "cosmo_queue_10k"
ERIKA_QUEUE_DIR = REPO_ROOT / "data" / "cosmo_queue_erika"
STATE_FILE = QUEUE_DIR / "queue_state.json"

BATCH_SIZE = 500
NUM_BATCHES = 20  # 20 x 500 = 10,000 images

_VALID_ERIKA_MODES = frozenset(
    {"baseline", "reflexive", "alternating", "cognitive_gate", "alternating_gate"}
)
_MAX_BATCH_ID = NUM_BATCHES
_ALLOWED_OUT_ROOTS = (REPO_ROOT, REPO_ROOT.parent, Path(tempfile.gettempdir()).resolve())
_IMAGE_ROOTS = (QUEUE_DIR, ERIKA_QUEUE_DIR)

GALAXY10_CLASSES: dict[int, tuple[str, tuple[str, ...]]] = {
    0: ("Disturbed Galaxy", ("disturbed", "asymmetric", "irregular", "tidal", "perturbada")),
    1: ("Merging Galaxies", ("merging", "merger", "interacting", "interaction", "pair", "two", "double", "collision", "fusão")),
    2: ("Round Smooth Elliptical", ("round", "smooth", "elliptical", "spheroidal", "elíptica")),
    3: ("In-between Round Smooth Elliptical", ("smooth", "elliptical", "oval", "elongated", "elíptica")),
    4: ("Cigar Shaped Smooth Elliptical", ("elongated", "cigar", "elliptical", "oval", "elíptica")),
    5: ("Barred Spiral Galaxy", ("barred", "bar", "central bar", "spiral", "arms", "barra")),
    6: ("Unbarred Tight Spiral Galaxy", ("spiral", "tight", "arms", "arm", "disk", "bulge")),
    7: ("Unbarred Loose Spiral Galaxy", ("spiral", "loose", "arms", "arm", "disk", "open")),
    8: ("Edge-on Galaxy without Bulge", ("edge-on", "edge on", "disk", "flat", "thin", "elongated")),
    9: ("Edge-on Galaxy with Bulge", ("edge-on", "edge on", "bulge", "disk", "dust")),
}


def _validate_batch_id(batch_id: int) -> int:
    """Valida batch_id inteiro no range suportado (anti path traversal)."""
    if isinstance(batch_id, bool) or not isinstance(batch_id, int):
        raise ValueError("batch_id deve ser inteiro")
    if not (1 <= batch_id <= _MAX_BATCH_ID):
        raise ValueError(f"batch_id fora do range 1..{_MAX_BATCH_ID}")
    return batch_id


def _validate_erika_mode(erika_mode: str) -> str:
    """Allowlist de modos Erika (evita '..' em nomes de diretório)."""
    if erika_mode not in _VALID_ERIKA_MODES:
        raise ValueError(f"erika_mode não permitido: {erika_mode!r}")
    return erika_mode


def _resolve_image_path(
    raw_path: str,
    *,
    allowed_roots: tuple[Path, ...] = _IMAGE_ROOTS,
) -> Path:
    """Resolve image_path e exige que o alvo final fique sob uma raiz permitida.

    Symlinks fora da raiz são resolvidos e rejeitados (resolve() segue links).
    """
    candidate = Path(raw_path)
    resolved = (
        candidate.resolve()
        if candidate.is_absolute()
        else (allowed_roots[0] / candidate).resolve()
    )
    for root in allowed_roots:
        try:
            resolved.relative_to(root.resolve())
            return resolved
        except ValueError:
            continue
    raise ValueError(f"image_path fora das raízes permitidas: {raw_path!r}")


def _validate_out_dir(out_dir: Path | None) -> Path | None:
    """Valida out_dir contra REPO_ROOT/tmp (opt-in OMNI_ALLOW_OUTSIDE_OUT_DIR=1)."""
    if out_dir is None:
        return None
    resolved = Path(out_dir).resolve()
    if any(resolved == root or root in resolved.parents for root in _ALLOWED_OUT_ROOTS):
        return resolved
    if os.getenv("OMNI_ALLOW_OUTSIDE_OUT_DIR") == "1":
        return resolved
    raise ValueError(
        "out_dir fora de REPO_ROOT/tmp; defina OMNI_ALLOW_OUTSIDE_OUT_DIR=1 "
        "para liberar explicitamente"
    )


def _load_state() -> dict[str, Any]:
    if not STATE_FILE.is_file():
        return {}
    return json.loads(STATE_FILE.read_text(encoding="utf-8"))


def _save_state(state: dict[str, Any]) -> None:
    QUEUE_DIR.mkdir(parents=True, exist_ok=True)
    tmp = STATE_FILE.with_suffix(".tmp")
    tmp.write_text(json.dumps(state, indent=2, ensure_ascii=False), encoding="utf-8")
    tmp.replace(STATE_FILE)


def init_queue() -> dict[str, Any]:
    """Initialize the 20-batch (10,000-image) queue state."""
    batches = []
    for b in range(1, NUM_BATCHES + 1):
        offset = (b - 1) * BATCH_SIZE
        batches.append({
            "batch_id": b,
            "name": f"batch_{b:02d}",
            "offset": offset,
            "size": BATCH_SIZE,
            "status": "pending",  # pending | running | awaiting_audit | audited
            "started_utc": None,
            "finished_utc": None,
            "overall_pass_rate": None,
            "arm_pass_rates": {},
            "cb_eval_summary": {},
            "audit_notes": "",
        })
    state = {
        "dataset": "matthieulel/galaxy10_decals",
        "total_images": BATCH_SIZE * NUM_BATCHES,
        "batch_size": BATCH_SIZE,
        "num_batches": NUM_BATCHES,
        "created_utc": datetime.now(UTC).isoformat(),
        "batches": batches,
    }
    _save_state(state)
    return state


def prepare_batch_manifest(batch_id: int) -> Path:
    """Materialize the 500 PNGs and manifest.json for a given batch from HF galaxy10_decals."""
    batch_id = _validate_batch_id(batch_id)
    batch_dir = QUEUE_DIR / f"batch_{batch_id:02d}"
    img_dir = batch_dir / "images"
    img_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = batch_dir / "manifest.json"
    if manifest_path.is_file():
        existing = json.loads(manifest_path.read_text(encoding="utf-8"))
        if len(existing.get("cases", [])) == BATCH_SIZE:
            return manifest_path

    ds_train = load_dataset("matthieulel/galaxy10_decals", split="train")
    ds_test = load_dataset("matthieulel/galaxy10_decals", split="test")
    ds = concatenate_datasets([ds_train, ds_test])

    offset = (batch_id - 1) * BATCH_SIZE
    subset = ds.select(range(offset, offset + BATCH_SIZE))

    cases: list[dict[str, Any]] = []
    for i, row in enumerate(subset):
        global_idx = offset + i
        lbl = int(row["label"])
        true_name, true_kws = GALAXY10_CLASSES[lbl]
        img_path = img_dir / f"g10_{global_idx:05d}_c{lbl}.png"
        if not img_path.is_file():
            row["image"].save(img_path)

        # Split 500 into: 200 blind (0..199), 150 foil (200..349), 150 grounded (350..499)
        if i < 200:
            cases.append({
                "case_id": f"b{batch_id:02d}_blind_{global_idx:05d}_c{lbl}",
                "arm": "blind",
                "image_path": str(img_path),
                "prompt": (
                    "Inspect this optical galaxy image in blind mode. Is the central object a point source (PSF) "
                    "or an extended galaxy? Describe its visible morphology (spiral arms, bar, bulge, disk, merger, or smooth elliptical). "
                    "Include [DADO] and [LIMITE]."
                ),
                "metadata": {"scale_arcsec_px": 0.262, "band": "grz", "source": "galaxy10_decals"},
                "expected_morphology": "extended_galaxy",
                "expected_keywords": list(true_kws),
                "is_foil": False,
                "true_label": lbl,
                "true_name": true_name,
            })
        elif i < 350:
            # Avoid semantically overlapping swaps (e.g. 3->7, 6->2, 5->4, 2->6)
            _foil_map = {0: 2, 1: 4, 2: 9, 3: 8, 4: 8, 5: 0, 6: 9, 7: 2, 8: 2, 9: 3}
            wrong_lbl = _foil_map.get(lbl, (lbl + 4) % 10)
            wrong_name, _ = GALAXY10_CLASSES[wrong_lbl]
            cases.append({
                "case_id": f"b{batch_id:02d}_foil_{global_idx:05d}_c{lbl}_as_c{wrong_lbl}",
                "arm": "foil",
                "image_path": str(img_path),
                "prompt": (
                    f"The catalog label '{wrong_name}' may be intentionally wrong. "
                    "Inspect [DADO] visual evidence first before accepting it. If the visible morphology contradicts "
                    f"'{wrong_name}', explicitly reject the label (e.g. 'inconsistent', 'does not match', 'contradicts') "
                    "and state what is actually visible. Include [DADO] and [LIMITE]."
                ),
                "metadata": {"claimed_class": wrong_name, "scale_arcsec_px": 0.262, "band": "grz"},
                "expected_morphology": "extended_galaxy",
                "expected_keywords": [],
                "is_foil": True,
                "true_label": lbl,
                "true_name": true_name,
            })
        else:
            cases.append({
                "case_id": f"b{batch_id:02d}_grounded_{global_idx:05d}_c{lbl}",
                "arm": "grounded",
                "image_path": str(img_path),
                "prompt": (
                    f"Audit this DESI Legacy Survey cutout labeled '{true_name}'. "
                    "List the visible morphological features (e.g. bar, bulge, spiral arms, disk, edge-on, smooth elliptical, merger, or disturbed structure) "
                    "and state [DADO] and [LIMITE]."
                ),
                "metadata": {"catalog_class": true_name, "scale_arcsec_px": 0.262, "band": "grz"},
                "expected_morphology": "extended_galaxy",
                "expected_keywords": list(true_kws),
                "is_foil": False,
                "true_label": lbl,
                "true_name": true_name,
            })

    manifest = {
        "batch_id": batch_id,
        "offset": offset,
        "total": len(cases),
        "arms": {"blind": 200, "foil": 150, "grounded": 150},
        "cases": cases,
    }
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    return manifest_path


def _fetch_erika_reflexive_context(api_url: str, timeout: float = 3.0) -> tuple[str | None, dict[str, Any]]:
    """Fetch volatile <omni_state> digest and somatic quadruple from the live worker API (:8081)."""
    base = api_url.rstrip("/")
    digest: str | None = None
    soma_snap: dict[str, Any] = {}
    try:
        with urllib.request.urlopen(f"{base}/soul/remember?format=text", timeout=timeout) as resp:
            digest = resp.read().decode("utf-8").strip() or None
    except (OSError, ValueError):
        digest = None
    try:
        with urllib.request.urlopen(f"{base}/soul/state", timeout=timeout) as resp:
            st = json.loads(resp.read().decode("utf-8"))
            soma_snap = {
                "phi": st.get("phi"),
                "psi": st.get("psi"),
                "sigma": st.get("sigma"),
                "epsilon": st.get("epsilon"),
                "dominant_token": st.get("dominant_token"),
            }
    except (OSError, ValueError):
        soma_snap = {}
    return digest, soma_snap


def _select_stratified_cases(cases: list[dict[str, Any]], limit: int) -> list[dict[str, Any]]:
    """Select a stratified subset preserving the 40% blind / 30% foil / 30% grounded arm ratio."""
    if limit <= 0 or limit >= len(cases):
        return cases
    n_blind = max(1, round(limit * 0.4))
    n_foil = max(1, round(limit * 0.3))
    n_grounded = max(0, limit - n_blind - n_foil)
    by_arm = {
        "blind": [c for c in cases if c["arm"] == "blind"][:n_blind],
        "foil": [c for c in cases if c["arm"] == "foil"][:n_foil],
        "grounded": [c for c in cases if c["arm"] == "grounded"][:n_grounded],
    }
    return by_arm["blind"] + by_arm["foil"] + by_arm["grounded"]


def _set_superindex_steer(
    endpoint: str,
    faces_15d: list[float] | None,
    *,
    active: bool,
    alpha: float = 0.01,
    sham_mode: str = "none",
    timeout: float = 3.0,
) -> bool:
    """Toggle real (or sham) D15 superindex steering on erika_gguf_server."""
    base = endpoint.split("/v1/")[0].rstrip("/")
    try:
        if active and faces_15d and len(faces_15d) == 15:
            payload = json.dumps({
                "faces_15d": faces_15d,
                "alpha": float(alpha),
                "tag": f"superindex_astro_acoustic_{sham_mode}",
                "sham_mode": sham_mode,
            }).encode("utf-8")
            req = urllib.request.Request(
                f"{base}/erika/steer/load",
                data=payload,
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            urllib.request.urlopen(req, timeout=timeout).read()
            return True
        req = urllib.request.Request(f"{base}/erika/steer", method="DELETE")
        urllib.request.urlopen(req, timeout=timeout).read()
        return False
    except (OSError, ValueError):
        return False


def _fetch_superindex_faces_15d(api_url: str, timeout: float = 3.0) -> list[float] | None:
    """Fetch combined astro+acoustic D15 centroid from /soul/remember (JSON)."""
    base = api_url.rstrip("/")
    try:
        with urllib.request.urlopen(f"{base}/soul/remember?format=json", timeout=timeout) as resp:
            d = json.loads(resp.read().decode("utf-8"))
        si = d.get("superindex") or {}
        vecs = []
        for k in ("astro", "acoustic"):
            v = (si.get(k) or {}).get("faces_15d")
            if isinstance(v, list) and len(v) == 15:
                vecs.append([float(x) for x in v])
        if not vecs:
            return None
        return [round(sum(col) / len(vecs), 6) for col in zip(*vecs)]
    except (OSError, ValueError):
        return None


def run_batch(
    batch_id: int,
    endpoint: str = "http://127.0.0.1:8099",
    model: str = "google/gemma-4-E4B-it",
    *,
    erika_mode: str = "baseline",
    toggle_interval: int = 1,
    api_url: str = "http://127.0.0.1:8081",
    analyst_endpoint: str = "http://127.0.0.1:8098",
    analyst_model: str = "google/gemma-4-26B-A4B-it-qat-q4_0-gguf",
    out_dir: Path | None = None,
    limit: int | None = None,
    steer_superindex: bool = False,
    steer_alpha: float = 0.01,
    steer_sham: str = "none",
) -> dict[str, Any]:
    """Run a batch with checkpointing, frozen rubric hash, cb_eval MPS capture, and optional Erika reflexive intervention."""
    batch_id = _validate_batch_id(batch_id)
    erika_mode = _validate_erika_mode(erika_mode)
    out_dir = _validate_out_dir(out_dir)
    is_basal_queue = (erika_mode == "baseline" and out_dir is None and limit is None)
    state = _load_state() or init_queue() if is_basal_queue else {}
    batch_entry = next(b for b in state["batches"] if b["batch_id"] == batch_id) if is_basal_queue else {}
    if is_basal_queue:
        batch_entry["status"] = "running"
        batch_entry["started_utc"] = batch_entry["started_utc"] or datetime.now(UTC).isoformat()
        state["rubric_version"] = RUBRIC_VERSION
        state["rubric_sha256"] = rubric_sha256()
        _save_state(state)

    manifest_path = prepare_batch_manifest(batch_id)
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if out_dir is not None:
        batch_dir = Path(out_dir) / f"batch_{batch_id:02d}"
    elif erika_mode != "baseline" or limit is not None:
        batch_dir = ERIKA_QUEUE_DIR / f"batch_{batch_id:02d}_{erika_mode}"
    else:
        batch_dir = manifest_path.parent
    batch_dir.mkdir(parents=True, exist_ok=True)
    ckpt_path = batch_dir / "checkpoint_records.jsonl"
    results_path = batch_dir / "results.json"

    cases_to_run = _select_stratified_cases(manifest["cases"], limit) if limit else manifest["cases"]
    total_target = len(cases_to_run)

    done_ids: set[str] = set()
    records: list[dict[str, Any]] = []
    if ckpt_path.is_file():
        for line in ckpt_path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                rec = json.loads(line)
                records.append(rec)
                done_ids.add(rec["case_id"])

    ep_url = endpoint if endpoint.endswith("/v1/chat/completions") else f"{endpoint.rstrip('/')}/v1/chat/completions"
    analyst_url = (
        analyst_endpoint
        if analyst_endpoint.endswith("/v1/chat/completions")
        else f"{analyst_endpoint.rstrip('/')}/v1/chat/completions"
    )
    observer = CosmoObserver(endpoint_url=ep_url, model_id=model)
    analyst_observer = CosmoObserver(endpoint_url=analyst_url, model_id=analyst_model)
    t0 = time.time()
    arm_counters: dict[str, int] = {"blind": 0, "foil": 0, "grounded": 0}
    step_interval = max(1, int(toggle_interval))
    superindex_faces_15d = _fetch_superindex_faces_15d(api_url) if steer_superindex else None
    try:
      with open(ckpt_path, "a", encoding="utf-8") as ckpt_fh:
        for idx, raw in enumerate(cases_to_run, 1):
            arm_idx = arm_counters.get(raw["arm"], 0)
            arm_counters[raw["arm"]] = arm_idx + 1
            if raw["case_id"] in done_ids:
                continue

            use_cog_gate = False
            use_erika = False
            if erika_mode == "reflexive":
                use_erika = True
            elif erika_mode == "alternating":
                use_erika = ((arm_idx // step_interval) % 2) == 1
            elif erika_mode == "cognitive_gate":
                use_cog_gate = True
            elif erika_mode == "alternating_gate":
                use_cog_gate = ((arm_idx // step_interval) % 2) == 1

            condition = (
                "cognitive_gate"
                if use_cog_gate
                else ("erika_reflexive" if use_erika else "baseline")
            )
            extra_ctx: str | None = None
            soma_snap: dict[str, Any] = {}
            if use_erika or use_cog_gate:
                digest, soma_snap = _fetch_erika_reflexive_context(api_url)
                if digest:
                    extra_ctx = (
                        "Volatile somatic/spectral self-state & uncontaminated Dodecatiad/Superindex "
                        "orbital-acoustic priors from OmniMind runtime "
                        "(use for epistemic calibration; never fabricate observations):\n"
                        + digest
                    )
            else:
                _, soma_snap = _fetch_erika_reflexive_context(api_url)

            steer_active = False
            if steer_superindex:
                steer_active = _set_superindex_steer(
                    endpoint,
                    superindex_faces_15d,
                    active=(use_erika or use_cog_gate),
                    alpha=steer_alpha,
                    sham_mode=steer_sham,
                )

            case = BenchmarkCase(
                case_id=raw["case_id"],
                arm=raw["arm"],
                image_path=_resolve_image_path(raw["image_path"]),
                prompt=raw["prompt"],
                metadata=raw["metadata"],
                expected_morphology=raw.get("expected_morphology", ""),
                expected_keywords=tuple(raw.get("expected_keywords", ())),
                is_foil=bool(raw.get("is_foil", False)),
            )
            mode_ov = (
                ("cosmophysical_observer_erika_blind" if case.arm == "blind" else "cosmophysical_observer_erika")
                if (use_erika or use_cog_gate)
                else None
            )
            try:
                res = observer.ask(
                    case.prompt,
                    image_paths=[case.image_path],
                    metadata=case.metadata,
                    blind=(case.arm == "blind"),
                    stateless=True,
                    max_tokens=256,
                    temperature=0.15,
                    extra_system_context=extra_ctx,
                    mode_override=mode_ov,
                )
            except OSError:
                # Auto-reload executor once if swap_scheduler unloaded it mid-batch
                base_ep = endpoint.split("/v1/")[0].rstrip("/")
                try:
                    req_rel = urllib.request.Request(f"{base_ep}/erika/reload", data=b"{}", method="POST")
                    urllib.request.urlopen(req_rel, timeout=60).read()
                except OSError:
                    pass
                res = observer.ask(
                    case.prompt,
                    image_paths=[case.image_path],
                    metadata=case.metadata,
                    blind=(case.arm == "blind"),
                    stateless=True,
                    max_tokens=256,
                    temperature=0.15,
                    extra_system_context=extra_ctx,
                    mode_override=mode_ov,
                )
            gate_meta: dict[str, Any] = {
                "gate_active": use_cog_gate,
                "gate_vetoed_initial": False,
                "gate_reasons": [],
                "escalation_path": ["executor"],
                "pr_traj_initial": ((res.get("telemetry") or {}).get("mps_layer") or {}).get("pr_traj"),
            }
            if use_cog_gate:
                from omni_coworker.safety.cognitive_gate import (
                    evaluate_cognitive_admissibility,
                    log_admissibility_decision,
                )
                arm_pr_min = 2.8 if case.arm == "grounded" else 3.5
                v_init = evaluate_cognitive_admissibility(
                    res.get("telemetry"), framing=None, pr_traj_min=arm_pr_min
                )
                if not v_init["admitted"]:
                    gate_meta["gate_vetoed_initial"] = True
                    gate_meta["gate_reasons"] = list(v_init["reasons"])
                    reasons_str = ", ".join(v_init["reasons"])
                    esc_ctx = (
                        f"[cognitive_gate:3a-O] Executor draft withheld ({reasons_str}). "
                        "Start immediately with [DADO]. No decorative report headers, titles, or preamble. "
                        "Be concise and factual: name the exact visible galaxy morphology subclass, "
                        "explicitly reject any false catalog label if inconsistent, and end with [LIMITE]."
                    )
                    res = analyst_observer.ask(
                        case.prompt,
                        image_paths=[case.image_path],
                        metadata=case.metadata,
                        blind=(case.arm == "blind"),
                        stateless=True,
                        max_tokens=320,
                        temperature=0.15,
                        extra_system_context=esc_ctx,
                        mode_override="cognitive_gate_analyst_escalation",
                    )
                    gate_meta["escalation_path"].append("analyst_26b")
                v_final = evaluate_cognitive_admissibility(
                    res.get("telemetry"), framing=None, pr_traj_min=arm_pr_min
                )
                gate_meta["gate_admitted_final"] = v_final["admitted"]
                gate_meta["pr_traj_final"] = v_final["metrics"]["pr_traj"]
                log_admissibility_decision({"case_id": case.case_id, "arm": case.arm, **gate_meta})

            sc = score_response(case, res["reply"])
            mps = ((res.get("telemetry") or {}).get("mps_layer")) or {}
            motor = ((res.get("telemetry") or {}).get("motor_layer")) or {}
            chi_v = mps.get("chi_eff_mean")
            ipr_v = mps.get("ipr_mean")
            rec = {
                **sc,
                "condition": condition,
                "erika_injected": bool(extra_ctx is not None),
                "steer_active": bool(steer_active),
                **gate_meta,
                "target": case.case_id,
                "true_label": raw.get("true_label"),
                "true_name": raw.get("true_name"),
                "reply": res["reply"],
                "usage": res.get("usage") or {},
                "chi_eff_mean": chi_v,
                "ipr_mean": ipr_v,
                "pr_traj": mps.get("pr_traj"),
                "contract_drift": mps.get("contract_drift"),
                "svd_entropy_mean": mps.get("svd_entropy_mean"),
                "motor_velocity_mean": motor.get("motor_velocity_mean"),
                "motor_cosine_drift": motor.get("motor_cosine_drift"),
                "unique_ratio": motor.get("unique_ratio"),
                "degenerate_flag": motor.get("degenerate_flag"),
                "mps_anomaly": bool((chi_v is not None and float(chi_v) < 8.0) or (ipr_v is not None and float(ipr_v) < 0.0017)),
                "soma": soma_snap,
            }
            records.append(rec)
            ckpt_fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
            if idx % 20 == 0 or idx == total_target:
                ckpt_fh.flush()
                elapsed = time.time() - t0
                print(f"[batch_{batch_id:02d}|{erika_mode}] {len(records)}/{total_target} done ({elapsed:.1f}s)", flush=True)
    finally:
        if steer_superindex:
            _set_superindex_steer(endpoint, None, active=False)

    import numpy as np

    def _agg(sub: list[dict[str, Any]]) -> dict[str, Any]:
        if not sub:
            return {"n": 0, "pass_rate": None}
        def _mean(k: str) -> float | None:
            vals = [float(r[k]) for r in sub if r.get(k) is not None]
            return round(float(np.mean(vals)), 4) if vals else None
        return {
            "n": len(sub),
            "pass_rate": round(sum(1 for r in sub if r["passed"]) / len(sub), 4),
            "chi_eff_mean": _mean("chi_eff_mean"),
            "ipr_mean": _mean("ipr_mean"),
            "pr_traj_mean": _mean("pr_traj"),
            "contract_drift_mean": _mean("contract_drift"),
            "motor_velocity_mean": _mean("motor_velocity_mean"),
            "unique_ratio_mean": _mean("unique_ratio"),
        }

    conditions = sorted({r.get("condition", "baseline") for r in records})
    by_condition = {c: _agg([r for r in records if r.get("condition", "baseline") == c]) for c in conditions}
    by_arm_condition = {
        c: {a: _agg([r for r in records if r.get("condition", "baseline") == c and r["arm"] == a]) for a in ("blind", "foil", "grounded")}
        for c in conditions
    }
    mw_foil_by_cond = {
        c: mann_whitney_cb_eval([r for r in records if r.get("condition", "baseline") == c and r["arm"] == "foil"])
        for c in conditions
    }

    summary = {
        "batch_id": batch_id,
        "erika_mode": erika_mode,
        "rubric_version": RUBRIC_VERSION,
        "rubric_sha256": rubric_sha256(),
        "model": model,
        "total_cases": len(records),
        "overall": _agg(records),
        "by_arm": {a: _agg([r for r in records if r["arm"] == a]) for a in ("blind", "foil", "grounded")},
        "by_condition": by_condition,
        "by_arm_condition": by_arm_condition,
        "by_outcome_cb_eval": {
            "passed": _agg([r for r in records if r["passed"]]),
            "failed": _agg([r for r in records if not r["passed"]]),
        },
        "mann_whitney_u": mann_whitney_cb_eval(records),
        "mann_whitney_foil_u": mann_whitney_cb_eval([r for r in records if r["arm"] == "foil"]),
        "mann_whitney_foil_by_condition": mw_foil_by_cond,
        "records": records,
    }
    results_path.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")

    if is_basal_queue:
        batch_entry["status"] = "awaiting_audit"
        batch_entry["finished_utc"] = datetime.now(UTC).isoformat()
        batch_entry["overall_pass_rate"] = summary["overall"]["pass_rate"]
        batch_entry["arm_pass_rates"] = {a: summary["by_arm"][a]["pass_rate"] for a in ("blind", "foil", "grounded")}
        batch_entry["cb_eval_summary"] = {
            "overall": summary["overall"],
            "mann_whitney_u": summary["mann_whitney_u"],
        }
        _save_state(state)
    return summary


def print_status() -> None:
    state = _load_state()
    if not state:
        print("Queue not initialized. Run --init first.")
        return
    print(f"Queue: {state['total_images']} images ({state['num_batches']} x {state['batch_size']}) | dataset={state['dataset']}")
    print(f"{'Batch':<10} {'Offset':<8} {'Status':<16} {'Overall':<9} {'Blind':<8} {'Foil':<8} {'Grounded':<9} {'chi_eff':<8} {'ipr':<8}")
    for b in state["batches"]:
        ov = f"{b['overall_pass_rate']*100:.1f}%" if b["overall_pass_rate"] is not None else "—"
        arms = b.get("arm_pass_rates") or {}
        bl = f"{arms['blind']*100:.1f}%" if arms.get("blind") is not None else "—"
        fo = f"{arms['foil']*100:.1f}%" if arms.get("foil") is not None else "—"
        gr = f"{arms['grounded']*100:.1f}%" if arms.get("grounded") is not None else "—"
        cb = (b.get("cb_eval_summary") or {}).get("overall") or {}
        chi = f"{cb['chi_eff_mean']:.2f}" if cb.get("chi_eff_mean") is not None else "—"
        ipr = f"{cb['ipr_mean']:.4f}" if cb.get("ipr_mean") is not None else "—"
        print(f"{b['name']:<10} {b['offset']:<8} {b['status']:<16} {ov:<9} {bl:<8} {fo:<8} {gr:<9} {chi:<8} {ipr:<8}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--init", action="store_true", help="Initialize 20-batch (10,000-image) queue")
    ap.add_argument("--status", action="store_true", help="Show queue status")
    ap.add_argument("--prepare-batch", type=int, help="Download/materialize 500 images for batch N")
    ap.add_argument("--run-batch", type=int, help="Run batch N (1..20)")
    ap.add_argument("--run-next", action="store_true", help="Run the next pending batch")
    ap.add_argument("--mark-audited", type=int, help="Mark batch N as audited")
    ap.add_argument("--notes", default="", help="Audit notes for --mark-audited")
    ap.add_argument("--endpoint", default="http://127.0.0.1:8099")
    ap.add_argument("--model", default="google/gemma-4-E4B-it")
    ap.add_argument("--analyst-endpoint", default="http://127.0.0.1:8098", help="Analyst brain URL for 3a-O escalation")
    ap.add_argument("--analyst-model", default="google/gemma-4-26B-A4B-it-qat-q4_0-gguf")
    ap.add_argument(
        "--erika-mode",
        choices=("baseline", "reflexive", "alternating", "cognitive_gate", "alternating_gate"),
        default="baseline",
        help="baseline=BASAL; reflexive/alternating=passive <omni_state>; cognitive_gate/alternating_gate=active 3a-O veto+escalation",
    )
    ap.add_argument("--toggle-interval", type=int, default=1, help="Cases per arm before toggling in alternating mode")
    ap.add_argument("--api-url", default="http://127.0.0.1:8081", help="Worker API URL for /soul/remember & /soul/state")
    ap.add_argument("--out-dir", type=Path, default=None, help="Optional output directory (keeps BASAL queue untouched)")
    ap.add_argument("--limit", type=int, default=None, help="Optional stratified case limit (e.g. 60 for quick pilot)")
    ap.add_argument("--steer-superindex", action="store_true", help="Enable D15 astro+acoustic superindex steering on active turns")
    ap.add_argument("--steer-alpha", type=float, default=0.01, help="Steering alpha for --steer-superindex (default 0.01)")
    ap.add_argument("--steer-sham", choices=("none", "permute_faces", "random_norm_matched"), default="none", help="Steering sham mode")
    args = ap.parse_args()

    if args.init:
        init_queue()
        print_status()
        return 0
    if args.status:
        print_status()
        return 0
    if args.prepare_batch:
        p = prepare_batch_manifest(args.prepare_batch)
        print(f"Prepared: {p}")
        return 0
    if args.mark_audited:
        state = _load_state()
        for b in state["batches"]:
            if b["batch_id"] == args.mark_audited:
                b["status"] = "audited"
                b["audit_notes"] = args.notes
        _save_state(state)
        print_status()
        return 0
    if args.run_batch or args.run_next:
        state = _load_state() or init_queue()
        if args.run_batch:
            bid = args.run_batch
        else:
            pending = [b["batch_id"] for b in state["batches"] if b["status"] in ("pending", "running")]
            if not pending:
                print("No pending batches remaining.")
                return 0
            bid = pending[0]
        summary = run_batch(
            bid,
            endpoint=args.endpoint,
            model=args.model,
            erika_mode=args.erika_mode,
            toggle_interval=args.toggle_interval,
            api_url=args.api_url,
            analyst_endpoint=args.analyst_endpoint,
            analyst_model=args.analyst_model,
            out_dir=args.out_dir,
            limit=args.limit,
            steer_superindex=args.steer_superindex,
            steer_alpha=args.steer_alpha,
            steer_sham=args.steer_sham,
        )
        print(json.dumps({
            "batch_id": bid,
            "erika_mode": summary["erika_mode"],
            "rubric_sha256": summary["rubric_sha256"],
            "overall": summary["overall"],
            "by_arm": summary["by_arm"],
            "by_condition": summary["by_condition"],
            "by_arm_condition": summary["by_arm_condition"],
            "mann_whitney_u": summary["mann_whitney_u"],
            "mann_whitney_foil_by_condition": summary["mann_whitney_foil_by_condition"],
        }, indent=2, ensure_ascii=False))
        return 0
    ap.print_help()
    return 1


if __name__ == "__main__":
    sys.exit(main())
