#!/usr/bin/env python3
"""Erika GGUF Server — llama.cpp backend with automatic cb_eval matrix & MPS capture.

Exposes the core OpenAI/Erika HTTP contract (``/health``, ``/v1/models``,
``/v1/chat/completions``, ``/erika/activations``, ``/erika/affect``,
``/erika/motor``, ``/erika/music/*``, ``/erika/unload``, ``/erika/reload``)
on ``--port`` (default 8098) while delegating fast CUDA inference to
``llama-server`` on ``--llama-port`` (default 18098) and capturing ``l_out-*``
hidden matrices via ``llama-eval-callback`` (``cb_eval``) into
``data/monitor/activation_vectors/*.npz`` (schema: ``vectors, model, ts, task``).
Note: ``/erika/adapter`` and ``/v1/completions`` remain exclusive to
``erika_torch_server.py``.
"""

from __future__ import annotations

import argparse
import json
import logging
import math
import os
import struct
import subprocess
import threading
import time
import urllib.error
import urllib.request
from collections import deque
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np
import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse, StreamingResponse
from pydantic import BaseModel

from ..activation_beta.hidden_spectral import _bond_dims
from ..brain.music_resonance import ContinuousFrequencyInjector
from ..runtime_paths import runtime_subdir

logging.basicConfig(level=logging.INFO, format="%(asctime)s [erika-gguf] %(message)s")
logger = logging.getLogger("erika_gguf")

ACTIVATIONS_LOG = Path(os.getenv(
    "ERIKA_ACTIVATIONS_LOG",
    "data/monitor/erika_torch_activations.jsonl",
))
ACTIVATIONS_LOG.parent.mkdir(parents=True, exist_ok=True)

_LLAMA_DIR = Path(os.getenv("OMNI_LLAMA_DIR", "/content/llama.cpp"))
_LLAMA_SERVER_BIN = _LLAMA_DIR / "build/bin/llama-server"
_LLAMA_IPC_DIR = runtime_subdir("llama_ipc")
_SERVER_MPS_BIN = Path(
    os.getenv("OMNI_SERVER_MPS_BIN", str(_LLAMA_IPC_DIR / "omni_llama_mps.bin"))
)
_SERVER_STEER_BIN = Path(
    os.getenv("OMNI_SERVER_STEER_BIN", str(_LLAMA_IPC_DIR / "omni_llama_steer.bin"))
)


def _resolve_ipc_paths(port: int) -> tuple[Path, Path]:
    """Isola arquivos binarios cb_eval/steer por porta quando nao definidos explicitamente via env."""
    mps = Path(
        os.getenv(
            "OMNI_SERVER_MPS_BIN",
            str(_LLAMA_IPC_DIR / f"omni_llama_mps_{port}.bin"),
        )
    )
    steer = Path(
        os.getenv(
            "OMNI_SERVER_STEER_BIN",
            str(_LLAMA_IPC_DIR / f"omni_llama_steer_{port}.bin"),
        )
    )
    return mps, steer


_ACTIVATIONS: deque[dict[str, Any]] = deque(maxlen=256)
_TOKEN_ENTROPIES: deque[float] = deque(maxlen=64)
_MUSIC_INJECTOR = ContinuousFrequencyInjector()
_PROC_LOCK = threading.Lock()
_CAPTURE_LOCK = threading.Lock()
_LLAMA_PROC: subprocess.Popen[bytes] | None = None
_CFG: dict[str, Any] = {}
_VEC_COUNT = 0
_VEC_KEEP = int(os.environ.get("OMNI_ACT_VEC_KEEP", "64"))
_MUSIC_ACTIVE = False
LEXEME_VECTOR_FACES: tuple[str, ...] = (
    "phi", "maat", "aleph", "zeta", "lambda",
    "psi", "sigma", "omega", "gamma", "plit",
    "axe", "epsilon", "isfet", "rekh", "seshet",
)
_VECTOR_STEER_STATE: dict[str, Any] = {
    "active": False,
    "tag": "",
    "sham_mode": "none",
    "alpha": 0.0,
    "target_layers": [],
    "n_layers": 0,
    "hidden_dim": 0,
    "vector_norm": 0.0,
    "source": "none",
}
_PROJECTOR_CACHE: dict[tuple[int, int, int], np.ndarray] = {}


def _get_lexeme_projector(in_dim: int, hidden_dim: int, seed: int = 42) -> np.ndarray:
    """Return a deterministic semi-orthogonal projector W in R^{in_dim x hidden_dim} (W W^T = I)."""
    key = (in_dim, hidden_dim, seed)
    if key not in _PROJECTOR_CACHE:
        rng = np.random.default_rng(seed)
        raw = rng.standard_normal((hidden_dim, in_dim))
        q, _ = np.linalg.qr(raw, mode="reduced")
        _PROJECTOR_CACHE[key] = q.T.astype(np.float32)
    return _PROJECTOR_CACHE[key]


def _write_steer_matrix_bin(vecs: np.ndarray, alpha: float) -> None:
    n_layers, hidden_dim = vecs.shape
    arr = np.ascontiguousarray(vecs, dtype=np.float32)
    tmp_steer = Path(str(_SERVER_STEER_BIN) + ".tmp")
    with open(tmp_steer, "wb") as sf:
        sf.write(struct.pack("<iif", int(n_layers), int(hidden_dim), float(alpha)))
        sf.write(arr.tobytes())
    tmp_steer.replace(_SERVER_STEER_BIN)


class SteerLoadReq(BaseModel):
    faces_15d: list[float] | dict[str, float] | None = None
    vectors: list[list[float]] | None = None
    target_layers: list[int] | None = None
    alpha: float = 0.01
    tag: str = "lexeme"
    sham_mode: str = "none"  # "none" | "permute_faces" | "random_norm_matched"
    seed: int = 42
    norm_clip: float = 10.0


class MusicLoadReq(BaseModel):
    audio_path: str | None = None
    regime: str = "F1"
    alpha: float = 0.008
    proj_mode: str = "pca"
    phase_delay_T: float = 2.4
    step_stride: int = 4
    seed: int = 42
    realtime: bool = False


def _read_mps_meta() -> tuple[int, int]:
    meta_path = Path(str(_SERVER_MPS_BIN) + ".meta")
    if meta_path.is_file():
        parts = meta_path.read_text(encoding="utf-8").strip().split()
        if len(parts) >= 2:
            return int(parts[0]), int(parts[1])
    return 30, 2816


def _write_music_steer_bin() -> None:
    if _VECTOR_STEER_STATE.get("active"):
        return
    if not _MUSIC_ACTIVE or _MUSIC_INJECTOR.regime == "F0" or _MUSIC_INJECTOR.stream is None:
        _SERVER_STEER_BIN.unlink(missing_ok=True)
        return
    n_layers, hidden_dim = _read_mps_meta()
    if _MUSIC_INJECTOR.n_layers != n_layers:
        _MUSIC_INJECTOR.n_layers = n_layers
        _MUSIC_INJECTOR.target_layers = sorted({n_layers // 4, (3 * n_layers) // 8, n_layers // 2})
    vecs = _MUSIC_INJECTOR.build_steering_matrix(hidden_dim)
    _write_steer_matrix_bin(vecs, float(_MUSIC_INJECTOR.alpha))


def _vec_dir() -> Path:
    override = os.environ.get("OMNI_ACT_VEC_DIR", "").strip()
    if override:
        return Path(override)
    return ACTIVATIONS_LOG.parent / "activation_vectors"


def _query_vram_gb() -> tuple[float, float]:
    try:
        out = subprocess.check_output(
            ["nvidia-smi", "--query-gpu=memory.used,memory.total", "--format=csv,noheader,nounits"],
            text=True,
            timeout=3,
        ).strip()
        used_mb, total_mb = [float(x.strip()) for x in out.splitlines()[0].split(",")]
        return round(used_mb / 1024.0, 2), round(total_mb / 1024.0, 2)
    except (subprocess.SubprocessError, OSError, ValueError):
        return 0.0, 0.0


def _start_llama_server() -> None:
    global _LLAMA_PROC
    with _PROC_LOCK:
        if _LLAMA_PROC is not None and _LLAMA_PROC.poll() is None:
            return
        cmd = [
            str(_LLAMA_SERVER_BIN),
            "-m", str(_CFG["model_path"]),
            "--port", str(_CFG["llama_port"]),
            "--host", "127.0.0.1",
            "-ngl", str(_CFG["n_gpu_layers"]),
            "-c", str(_CFG["ctx_size"]),
            "-fa", "on",
            "--cache-type-k", "q8_0",
            "--cache-type-v", "q8_0",
        ]
        if int(_CFG.get("parallel") or 0) > 0:
            cmd.extend(["-np", str(int(_CFG["parallel"]))])
        if _CFG.get("mmproj"):
            cmd.extend(["-mm", str(_CFG["mmproj"])])
        env = {
            **os.environ,
            "OMNI_SERVER_MPS_BIN": str(_SERVER_MPS_BIN),
            "OMNI_SERVER_STEER_BIN": str(_SERVER_STEER_BIN),
        }
        log_path = Path("logs/llama_backend_internal.log")
        log_path.parent.mkdir(parents=True, exist_ok=True)
        with open(log_path, "ab") as log_fh:
            _LLAMA_PROC = subprocess.Popen(
                cmd,
                env=env,
                stdout=log_fh,
                stderr=subprocess.STDOUT,
                start_new_session=True,
            )
        deadline = time.time() + 120
        while time.time() < deadline:
            if _LLAMA_PROC.poll() is not None:
                raise RuntimeError(f"llama-server exited early with code {_LLAMA_PROC.returncode}")
            try:
                with urllib.request.urlopen(f"{_CFG['llama_url']}/health", timeout=2) as r:
                    if r.status == 200:
                        logger.info("llama-server ready on %s (%s)", _CFG["llama_url"], _CFG["model_id"])
                        return
            except OSError:
                time.sleep(1.5)
        raise RuntimeError("llama-server health timeout")


def _stop_llama_server() -> bool:
    global _LLAMA_PROC
    with _PROC_LOCK:
        if _LLAMA_PROC is None or _LLAMA_PROC.poll() is not None:
            _LLAMA_PROC = None
            return False
        _LLAMA_PROC.terminate()
        try:
            _LLAMA_PROC.wait(timeout=10)
        except subprocess.TimeoutExpired:
            _LLAMA_PROC.kill()
        _LLAMA_PROC = None
        return True


def _compute_mps_from_vecs(vecs: np.ndarray) -> tuple[list[dict[str, Any]], dict[str, Any], dict[str, Any]]:
    n_layers, d_dim = vecs.shape
    layers_summary = []
    for i in range(n_layers):
        v = vecs[i].astype(np.float32)
        layers_summary.append({
            "layer": i,
            "norm": round(float(np.linalg.norm(v)), 4),
            "mean": round(float(np.mean(v)), 6),
            "std": round(float(np.std(v)), 4),
        })

    hub_idxs = sorted({0, n_layers // 4, n_layers // 2, (3 * n_layers) // 4, n_layers - 1})
    d1 = math.isqrt(d_dim)
    while d1 > 1 and (d_dim % d1) != 0:
        d1 -= 1
    d2 = d_dim // max(1, d1)

    chi_vals, ent_vals, bond_max_vals, ipr_vals = [], [], [], []
    for l_idx in hub_idxs:
        v = vecs[l_idx].astype(np.float32)
        s = np.linalg.svd(v.reshape(d1, d2), compute_uv=False)
        p = s ** 2
        p_sum = float(p.sum())
        if p_sum > 1e-12:
            p_norm = p / p_sum
            p_pos = p_norm[p_norm > 1e-12]
            svn_raw = float(-(p_pos * np.log(p_pos)).sum())
            h_max = math.log(max(1, d1 * d2))
            ent_vals.append(svn_raw / h_max if h_max > 0 else 0.0)
            chi_vals.append(math.exp(svn_raw))
        bdims = _bond_dims(v)
        if bdims:
            bond_max_vals.append(max(bdims))
        v2 = v ** 2
        s2 = float(v2.sum())
        s4 = float((v2 ** 2).sum())
        if s4 > 1e-12:
            ipr_vals.append((s2 ** 2) / s4 / d_dim)

    pr_traj = 1.0
    if vecs.shape[0] >= 2:
        sv_traj = np.linalg.svd(vecs.astype(np.float32), compute_uv=False)
        p_traj = sv_traj ** 2
        p_traj_sum4 = float((p_traj ** 2).sum())
        if p_traj_sum4 > 1e-12:
            pr_traj = round(float((p_traj.sum() ** 2) / p_traj_sum4), 4)

    contract_drift = 0.0
    if len(hub_idxs) >= 2:
        v_first = vecs[hub_idxs[0]].astype(np.float32)
        v_last = vecs[hub_idxs[-1]].astype(np.float32)
        denom = float(np.linalg.norm(v_first) * np.linalg.norm(v_last))
        if denom > 1e-12:
            contract_drift = round(float(1.0 - np.dot(v_first, v_last) / denom), 4)

    ipr_mean = round(float(np.mean(ipr_vals)), 6) if ipr_vals else None
    mps = {
        "chi_eff_mean": round(float(np.mean(chi_vals)), 4) if chi_vals else None,
        "chi_eff_max": round(float(np.max(chi_vals)), 4) if chi_vals else None,
        "svd_entropy_mean": round(float(np.mean(ent_vals)), 4) if ent_vals else None,
        "bond_dim_max_mean": round(float(np.mean(bond_max_vals)), 2) if bond_max_vals else None,
        "ipr_dim_mean": ipr_mean,
        "ipr_mean": ipr_mean,
        "pr_traj": pr_traj,
        "contract_drift": contract_drift,
    }
    last_vec = vecs[-1].astype(np.float32)
    motor_norm = round(float(np.linalg.norm(last_vec)), 4)
    motor = {
        "motor_norm": motor_norm,
        "motor_hidden_norm": motor_norm,
        "motor_hidden_std": round(float(np.std(last_vec)), 4),
    }
    return layers_summary, motor, mps


def _text_motor_stats(response_text: str) -> dict[str, Any]:
    """Compute unique_ratio and worker_degen2 degenerate_flag from generated text."""
    words = response_text.lower().split()
    n_words = len(words)
    unique_ratio = round(len(set(words)) / n_words, 4) if n_words > 0 else 1.0
    rep4 = 0.0
    if n_words >= 4:
        ngrams = [tuple(words[i : i + 4]) for i in range(n_words - 3)]
        rep4 = 1.0 - (len(set(ngrams)) / len(ngrams))
    degenerate_flag = bool(n_words >= 20 and unique_ratio < 0.5 and rep4 > 0.05)
    return {
        "visible_motor_chars": len(response_text),
        "unique_ratio": unique_ratio,
        "rep4": round(rep4, 4),
        "degenerate_flag": degenerate_flag,
    }


def _mps_bin_mtime_ns() -> int:
    try:
        return _SERVER_MPS_BIN.stat().st_mtime_ns
    except OSError:
        return 0


def _capture_matrices_and_emit(
    prompt_tokens: int,
    gen_tokens: int,
    mode: str,
    task: str,
    response_text: str = "",
    prev_mtime_ns: int | None = None,
    token_entropy: float | None = None,
) -> dict[str, Any] | None:
    global _VEC_COUNT
    if os.environ.get("OMNI_ACT_VEC_SIDECAR", "1") == "0":
        return None
    meta_path = Path(str(_SERVER_MPS_BIN) + ".meta")
    with _CAPTURE_LOCK:
        if not (_SERVER_MPS_BIN.is_file() and meta_path.is_file()):
            return None
        cur_mtime = _mps_bin_mtime_ns()
        if prev_mtime_ns is not None and cur_mtime <= prev_mtime_ns:
            logger.debug("cb_eval matrix nao atualizada (mtime=%s <= %s); ignorando leitura stale.", cur_mtime, prev_mtime_ns)
            return None
        try:
            parts = meta_path.read_text(encoding="utf-8").strip().split()
            if len(parts) < 2:
                return None
            n_layers, hidden_dim = int(parts[0]), int(parts[1])
            raw = np.fromfile(_SERVER_MPS_BIN, dtype=np.float32)
            expected = n_layers * hidden_dim
            if raw.size < expected:
                return None
            vecs = raw[:expected].reshape(n_layers, hidden_dim).astype(np.float16)
            layers_sum, motor_layer, mps_layer = _compute_mps_from_vecs(vecs)
            if response_text:
                motor_layer.update(_text_motor_stats(response_text))

            _VEC_COUNT += 1
            _vec_dir().mkdir(parents=True, exist_ok=True)
            ts = datetime.now(UTC).isoformat()
            ts_file = datetime.now(UTC).strftime("%Y%m%dT%H%M%S%f")
            safe = "".join(c if c.isalnum() else "_" for c in _CFG["model_id"])
            npz_path = _vec_dir() / f"{ts_file}_{safe}.npz"
            np.savez_compressed(npz_path, vectors=vecs, model=_CFG["model_id"], ts=ts, task=task)
            files = sorted(_vec_dir().glob(f"*_{safe}.npz"))
            if _VEC_KEEP > 0 and len(files) > _VEC_KEEP:
                arch_dir = _vec_dir().parent / "archive_npz" / "activation_vectors"
                arch_dir.mkdir(parents=True, exist_ok=True)
                for old in files[:-_VEC_KEEP]:
                    old.replace(arch_dir / old.name)

            if token_entropy is not None:
                attn_ent = token_entropy
                ent_src: str | None = "token_logprobs"
            else:
                attn_ent = _compute_layer_spectral_entropy([{"layers": layers_sum}])
                ent_src = "layer_norm_spectrum" if attn_ent is not None else None

            act: dict[str, Any] = {
                "ts": ts,
                "model": _CFG["model_id"],
                "mode": mode,
                "task": task,
                "prompt_tokens": prompt_tokens,
                "gen_tokens": gen_tokens,
                "motor_layer": motor_layer,
                "mps_layer": mps_layer,
                "step_traj": {"file": str(npz_path)},
                "layers": layers_sum,
                "attention_entropy_last": attn_ent,
                "entropy_source": ent_src,
                "attn_source": "llama_server_cb_eval",
            }
            if _MUSIC_ACTIVE and _MUSIC_INJECTOR.regime != "F0":
                _MUSIC_INJECTOR.advance_frame()
                act["music_feedback"] = _MUSIC_INJECTOR.update_from_activation(act)
                _write_music_steer_bin()
                act["music_resonance"] = {**_MUSIC_INJECTOR.state(), "active": True}
            else:
                _MUSIC_INJECTOR.update_from_activation(act)

            _ACTIVATIONS.append(act)
            with open(ACTIVATIONS_LOG, "a", encoding="utf-8") as fh:
                fh.write(json.dumps(act, ensure_ascii=False) + "\n")
            return act
        except Exception:
            logger.debug("gguf cb_eval capture failed", exc_info=True)
            return None

app = FastAPI(title="erika-gguf", version="0.1.0")


@app.get("/health")
def health() -> dict[str, Any]:
    loaded = _LLAMA_PROC is not None and _LLAMA_PROC.poll() is None
    vram_used, vram_res = _query_vram_gb()
    return {
        "status": "ok" if loaded else "unloaded",
        "model": _CFG.get("model_id", ""),
        "quant_method": _CFG.get("quant_method", "gguf"),
        "model_loaded": loaded,
        "multimodal": bool(_CFG.get("mmproj")),
        "mmproj": Path(_CFG["mmproj"]).name if _CFG.get("mmproj") else None,
        "mps_bin": str(_SERVER_MPS_BIN),
        "cuda": True,
        "vram_gb": vram_used,
        "vram_reserved_gb": vram_res,
        "activations_buffered": len(_ACTIVATIONS),
        "backend": "llama-server+cb_eval",
    }


@app.get("/v1/models")
def list_models() -> dict[str, Any]:
    return {"object": "list", "data": [{"id": _CFG.get("model_id", ""), "object": "model", "owned_by": "omnimind"}]}


@app.get("/erika/activations")
def activations(limit: int = 16) -> list[dict[str, Any]]:
    return list(_ACTIVATIONS)[-limit:]


def _record_token_entropy(choices: list[Any]) -> float | None:
    """Compute mean Shannon entropy from OpenAI/llama-server top_logprobs (in nats, clamped [0, 4])."""
    import math

    ent_vals: list[float] = []
    for ch in choices:
        if not isinstance(ch, dict):
            continue
        lp = ch.get("logprobs")
        if not isinstance(lp, dict):
            continue
        for item in lp.get("content") or []:
            top = item.get("top_logprobs") if isinstance(item, dict) else None
            if not isinstance(top, list) or not top:
                continue
            probs = [math.exp(float(t["logprob"])) for t in top if isinstance(t, dict) and t.get("logprob") is not None]
            tot = sum(probs)
            if tot <= 0.0:
                continue
            h = -sum((p / tot) * math.log(max(p / tot, 1e-12)) for p in probs)
            ent_vals.append(min(4.0, max(0.0, h)))
    if not ent_vals:
        return None
    mean_h = round(sum(ent_vals) / len(ent_vals), 4)
    _TOKEN_ENTROPIES.append(mean_h)
    return mean_h


def _compute_layer_spectral_entropy(recent: list[dict[str, Any]]) -> float | None:
    """Fallback entropy proxy from layer-norm energy distribution, scaled to [0, 4]."""
    import math

    ent_vals: list[float] = []
    for act in recent:
        layers = act.get("layers") or []
        vals = [float(l["norm"]) for l in layers if isinstance(l, dict) and float(l.get("norm") or 0.0) > 0.0]
        if len(vals) < 2:
            continue
        tot = sum(vals)
        h = -sum((v / tot) * math.log(max(v / tot, 1e-12)) for v in vals)
        scaled = 4.0 * (h / math.log(len(vals)))
        ent_vals.append(min(4.0, max(0.0, scaled)))
    if not ent_vals:
        return None
    return round(sum(ent_vals) / len(ent_vals), 4)


@app.get("/erika/affect")
def affect() -> dict[str, Any]:
    if not _ACTIVATIONS:
        return {"status": "no_data"}
    recent = list(_ACTIVATIONS)[-32:]
    norms = [layer["norm"] for a in recent for layer in a.get("layers", [])]
    if _TOKEN_ENTROPIES:
        ent_mean = round(sum(_TOKEN_ENTROPIES) / len(_TOKEN_ENTROPIES), 4)
        ent_source = "token_logprobs"
    else:
        ent_mean = _compute_layer_spectral_entropy(recent)
        ent_source = "layer_norm_spectrum" if ent_mean is not None else None
    return {
        "status": "ok",
        "n_activations": len(recent),
        "attention_entropy_mean": ent_mean,
        "entropy_source": ent_source,
        "hidden_norm_mean": round(sum(norms) / len(norms), 4) if norms else None,
        "last_ts": recent[-1]["ts"],
    }


@app.get("/erika/motor")
def erika_motor(limit: int = 16) -> dict[str, Any]:
    if not _ACTIVATIONS:
        return {"status": "no_data", "model": _CFG.get("model_id", "")}
    recent = list(_ACTIVATIONS)[-limit:]
    chi = [a["mps_layer"]["chi_eff_mean"] for a in recent if isinstance(a.get("mps_layer"), dict) and a["mps_layer"].get("chi_eff_mean") is not None]
    return {
        "status": "ok",
        "model": _CFG.get("model_id", ""),
        "n_recent": len(recent),
        "mps_chi_eff_mean": round(sum(chi) / len(chi), 4) if chi else 1.0,
        "latest_motor_layer": recent[-1].get("motor_layer", {}),
        "latest_mps_layer": recent[-1].get("mps_layer", {}),
        "latest_mode": recent[-1].get("mode", "basal_assistant"),
        "last_ts": recent[-1]["ts"],
    }


@app.get("/erika/body-vector")
def erika_body_vector() -> dict[str, Any]:
    """Memory corporal vetor: chassis + Dodecatíade + morfologia dendrítica (MPS por modelo)."""
    try:
        from ..agency.body_vector import current_body_vector
        from ..kernel_daemon import scheduler as _kd_sched

        return current_body_vector(_kd_sched.status().get("last_bundle"))
    except Exception as exc:  # noqa: BLE001
        logger.warning("body-vector unavailable: %s", exc)
        return {"status": "unavailable", "error": "body_vector_error"}


@app.get("/erika/music/state")
def music_state() -> dict[str, Any]:
    return {**_MUSIC_INJECTOR.state(), "active": _MUSIC_ACTIVE}


@app.post("/erika/music/load")
def music_load(req: MusicLoadReq) -> dict[str, Any]:
    global _MUSIC_ACTIVE
    n_layers, _ = _read_mps_meta()
    try:
        state = _MUSIC_INJECTOR.configure_stream(
            n_layers,
            audio_path=req.audio_path,
            regime=req.regime,
            alpha=req.alpha,
            step_stride=req.step_stride,
            seed=req.seed,
            proj_mode=req.proj_mode,
            phase_delay_T=req.phase_delay_T,
            realtime=req.realtime,
        )
    except (ValueError, FileNotFoundError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    _MUSIC_ACTIVE = _MUSIC_INJECTOR.active
    _write_music_steer_bin()
    return {**state, "active": _MUSIC_ACTIVE}


@app.post("/erika/music/stop")
def music_stop() -> dict[str, Any]:
    global _MUSIC_ACTIVE
    _MUSIC_INJECTOR.regime = "F0"
    _MUSIC_ACTIVE = False
    if not _VECTOR_STEER_STATE.get("active"):
        _SERVER_STEER_BIN.unlink(missing_ok=True)
    return {**_MUSIC_INJECTOR.state(), "active": False}


@app.get("/erika/steer/status")
def steer_status() -> dict[str, Any]:
    return {
        **_VECTOR_STEER_STATE,
        "steer_bin": str(_SERVER_STEER_BIN),
        "steer_bin_exists": _SERVER_STEER_BIN.is_file(),
        "faces_order": list(LEXEME_VECTOR_FACES),
    }


@app.post("/erika/steer/load")
def steer_load(req: SteerLoadReq) -> dict[str, Any]:
    """Load a machine-to-machine lexeme/lalangue/acoustic vector into OMNI_SERVER_STEER_BIN."""
    if req.sham_mode not in {"none", "permute_faces", "random_norm_matched"}:
        raise HTTPException(status_code=400, detail=f"invalid sham_mode: {req.sham_mode}")
    if req.faces_15d is None and req.vectors is None:
        raise HTTPException(status_code=400, detail="provide either faces_15d or vectors")

    n_layers, hidden_dim = _read_mps_meta()
    default_layers = sorted({n_layers // 4, (3 * n_layers) // 8, n_layers // 2})
    layers = [int(layer) for layer in (req.target_layers if req.target_layers is not None else default_layers)]
    if any(layer < 0 or layer >= n_layers for layer in layers):
        raise HTTPException(status_code=400, detail=f"target_layers out of bounds [0, {n_layers - 1}]")

    mat = np.zeros((n_layers, hidden_dim), dtype=np.float32)
    rng = np.random.default_rng(req.seed)

    if req.faces_15d is not None:
        if isinstance(req.faces_15d, dict):
            vec15 = np.array([float(req.faces_15d.get(f, 0.0)) for f in LEXEME_VECTOR_FACES], dtype=np.float32)
        else:
            if len(req.faces_15d) != len(LEXEME_VECTOR_FACES):
                raise HTTPException(status_code=400, detail=f"faces_15d must have length {len(LEXEME_VECTOR_FACES)}")
            vec15 = np.asarray(req.faces_15d, dtype=np.float32)
        if not np.all(np.isfinite(vec15)):
            raise HTTPException(status_code=400, detail="faces_15d contains non-finite values")
        if req.sham_mode == "permute_faces":
            vec15 = vec15[rng.permutation(len(vec15))]
        proj = _get_lexeme_projector(len(LEXEME_VECTOR_FACES), hidden_dim, seed=42)
        h_vec = (vec15 @ proj).astype(np.float32)
        if req.sham_mode == "random_norm_matched":
            norm = float(np.linalg.norm(h_vec))
            rand_v = rng.standard_normal(hidden_dim).astype(np.float32)
            r_norm = float(np.linalg.norm(rand_v))
            h_vec = rand_v * (norm / r_norm) if r_norm > 0 else np.zeros(hidden_dim, dtype=np.float32)
        norm = float(np.linalg.norm(h_vec))
        if req.norm_clip > 0 and norm > req.norm_clip:
            h_vec = h_vec * (float(req.norm_clip) / norm)
            norm = float(req.norm_clip)
        for layer in layers:
            mat[layer] = h_vec
        source = "faces_15d"
    else:
        raw_vecs = np.asarray(req.vectors, dtype=np.float32)
        if raw_vecs.ndim != 2 or raw_vecs.shape[1] != hidden_dim:
            raise HTTPException(status_code=400, detail=f"vectors must have shape (k, {hidden_dim})")
        if not np.all(np.isfinite(raw_vecs)):
            raise HTTPException(status_code=400, detail="vectors contains non-finite values")
        if raw_vecs.shape[0] == n_layers:
            mat = raw_vecs.copy()
            layers = list(range(n_layers))
        elif raw_vecs.shape[0] == len(layers):
            for idx, layer in enumerate(layers):
                mat[layer] = raw_vecs[idx]
        elif raw_vecs.shape[0] == 1:
            for layer in layers:
                mat[layer] = raw_vecs[0]
        else:
            raise HTTPException(status_code=400, detail="vectors row count must be 1, len(target_layers), or n_layers")
        if req.sham_mode == "random_norm_matched":
            for layer in layers:
                lnorm = float(np.linalg.norm(mat[layer]))
                rand_v = rng.standard_normal(hidden_dim).astype(np.float32)
                r_norm = float(np.linalg.norm(rand_v))
                mat[layer] = rand_v * (lnorm / r_norm) if r_norm > 0 else 0.0
        if req.norm_clip > 0:
            for layer in layers:
                lnorm = float(np.linalg.norm(mat[layer]))
                if lnorm > req.norm_clip:
                    mat[layer] = mat[layer] * (float(req.norm_clip) / lnorm)
        norm = float(np.mean([np.linalg.norm(mat[layer]) for layer in layers])) if layers else 0.0
        source = "vectors"

    _write_steer_matrix_bin(mat, float(req.alpha))
    _VECTOR_STEER_STATE.update({
        "active": True,
        "tag": req.tag,
        "sham_mode": req.sham_mode,
        "alpha": float(req.alpha),
        "target_layers": layers,
        "n_layers": n_layers,
        "hidden_dim": hidden_dim,
        "vector_norm": round(norm, 6),
        "source": source,
    })
    return steer_status()


@app.delete("/erika/steer")
def steer_clear() -> dict[str, Any]:
    _SERVER_STEER_BIN.unlink(missing_ok=True)
    _VECTOR_STEER_STATE.update({
        "active": False,
        "tag": "",
        "sham_mode": "none",
        "alpha": 0.0,
        "target_layers": [],
        "vector_norm": 0.0,
        "source": "none",
    })
    return steer_status()


@app.post("/erika/unload")
def unload() -> dict[str, Any]:
    stopped = _stop_llama_server()
    vram_used, _ = _query_vram_gb()
    return {"status": "unloaded" if stopped else "already_unloaded", "model": _CFG.get("model_id", ""), "vram_gb": vram_used}


@app.post("/erika/reload")
def reload() -> dict[str, Any]:
    _start_llama_server()
    vram_used, _ = _query_vram_gb()
    return {"status": "loaded", "model": _CFG.get("model_id", ""), "vram_gb": vram_used}


def _extract_prompt_text(content: Any) -> str:
    """Extract plain text from string or OpenAI multimodal content list."""
    if isinstance(content, list):
        return "\n".join(
            str(part.get("text") or "")
            for part in content
            if isinstance(part, dict) and part.get("type") == "text"
        )
    return str(content or "")


@app.post("/v1/chat/completions")
def chat_completions(body: dict[str, Any]) -> Any:
    if _LLAMA_PROC is None or _LLAMA_PROC.poll() is not None:
        raise HTTPException(status_code=503, detail="llama-server unloaded")
    msgs = body.get("messages") or []
    prompt_text = "\n".join(_extract_prompt_text(m.get("content")) for m in msgs if isinstance(m, dict))
    mode = str(body.get("mode") or "basal_assistant")
    task = str(body.get("task") or "chat")
    is_stream = bool(body.get("stream", False))
    upstream_body = {k: v for k, v in body.items() if k not in ("mode", "task")}
    if "chat_template_kwargs" not in upstream_body and os.environ.get("OMNI_ENABLE_THINKING", "0") != "1":
        upstream_body["chat_template_kwargs"] = {"enable_thinking": False}

    prev_mtime = _mps_bin_mtime_ns()
    upstream_req = urllib.request.Request(
        f"{_CFG['llama_url']}/v1/chat/completions",
        data=json.dumps(upstream_body).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    if is_stream:
        try:
            resp = urllib.request.urlopen(upstream_req, timeout=300)
        except urllib.error.HTTPError as exc:
            err_body = exc.read().decode("utf-8", errors="replace")
            logger.warning("llama-server HTTP %s (stream): %s", exc.code, err_body[:500])
            try:
                return JSONResponse(status_code=exc.code, content=json.loads(err_body))
            except json.JSONDecodeError:
                return JSONResponse(status_code=exc.code, content={"error": {"message": err_body}})

        def _iter():
            with resp:
                yield from resp
            _capture_matrices_and_emit(len(prompt_text) // 4, 0, mode, task, prev_mtime_ns=prev_mtime)

        return StreamingResponse(_iter(), media_type="text/event-stream")

    try:
        with urllib.request.urlopen(upstream_req, timeout=300) as resp:
            raw_out = resp.read()
    except urllib.error.HTTPError as exc:
        err_body = exc.read().decode("utf-8", errors="replace")
        logger.warning("llama-server HTTP %s: %s", exc.code, err_body[:500])
        try:
            return JSONResponse(status_code=exc.code, content=json.loads(err_body))
        except json.JSONDecodeError:
            return JSONResponse(status_code=exc.code, content={"error": {"message": err_body}})
    data = json.loads(raw_out.decode("utf-8"))
    usage = data.get("usage") or {}
    resp_text = ""
    choices = data.get("choices") or []
    tok_ent = _record_token_entropy(choices)
    if choices and isinstance(choices[0], dict):
        msg_obj = choices[0].get("message") or {}
        if isinstance(msg_obj, dict):
            resp_text = str(msg_obj.get("content") or "")
    act = _capture_matrices_and_emit(
        int(usage.get("prompt_tokens") or 0),
        int(usage.get("completion_tokens") or 0),
        mode,
        task,
        response_text=resp_text,
        prev_mtime_ns=prev_mtime,
        token_entropy=tok_ent,
    )
    if act is not None:
        data["telemetry"] = act
    return data


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model-path", required=True)
    ap.add_argument("--model-id", default="google/gemma-4-26B-A4B-it-qat-q4_0-gguf")
    ap.add_argument("--port", type=int, default=8098)
    ap.add_argument("--llama-port", type=int, default=18098)
    ap.add_argument("--n-gpu-layers", type=int, default=99)
    ap.add_argument("--ctx-size", type=int, default=8192)
    ap.add_argument("--parallel", type=int, default=0)
    ap.add_argument("--mmproj", default="")
    args = ap.parse_args()

    global _SERVER_MPS_BIN, _SERVER_STEER_BIN
    _SERVER_MPS_BIN, _SERVER_STEER_BIN = _resolve_ipc_paths(args.port)
    _CFG.update({
        "model_path": args.model_path,
        "model_id": args.model_id,
        "port": args.port,
        "llama_port": args.llama_port,
        "llama_url": f"http://127.0.0.1:{args.llama_port}",
        "n_gpu_layers": args.n_gpu_layers,
        "ctx_size": args.ctx_size,
        "parallel": args.parallel,
        "mmproj": args.mmproj,
        "quant_method": Path(args.model_path).stem.split("-")[-1] if args.model_path else "gguf",
    })
    _start_llama_server()
    uvicorn.run(app, host="127.0.0.1", port=args.port, log_level="info")


if __name__ == "__main__":
    main()
