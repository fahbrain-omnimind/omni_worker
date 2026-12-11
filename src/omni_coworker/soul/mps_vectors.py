"""Sanitized exposure of hidden-state npz sidecars.

English: The erika_torch_server writes raw last-token hidden vectors
(`activation_vectors/*.npz`, shape [n_layers, hidden] fp16) and per-step
trajectories (`activation_steps/*.npz`, [n_steps, n_layers, hidden]).
Raw tensors stay quarantined (GDrive backup only); this module exposes
ONLY derived, aggregate metrics — norms, effective rank, adjacent-layer
cosine geometry, trajectory drift — safe to serve on the API and render
in the dashboard.

pt-BR: O erika_torch_server grava vetores hidden do último token
(`activation_vectors/*.npz`, forma [n_layers, hidden] fp16) e
trajetórias por passo (`activation_steps/*.npz`,
[n_steps, n_layers, hidden]). Tensores brutos ficam em quarentena
(só backup no GDrive); este módulo expõe APENAS métricas derivadas e
agregadas — normas, rank efetivo, geometria de cosseno entre camadas
adjacentes, deriva de trajetória — seguro para servir na API e renderizar
no dashboard.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

import numpy as np


def _state_dir() -> Path:
    override = os.environ.get("OMNI_STATE_DIR")
    if override:
        return Path(override)
    return Path(__file__).resolve().parents[3] / "data"


def _vec_dir() -> Path:
    return _state_dir() / "monitor" / "activation_vectors"


def _step_dir() -> Path:
    return _state_dir() / "monitor" / "activation_steps"


def _safe_float(x: Any, nd: int = 4) -> float | None:
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    if not np.isfinite(v):
        return None
    return round(v, nd)


def _cosine_rows(a: np.ndarray, b: np.ndarray) -> float | None:
    na = float(np.linalg.norm(a))
    nb = float(np.linalg.norm(b))
    if na == 0.0 or nb == 0.0:  # NOSONAR - exact zero/literal sentinel, not a measured-value equality
        return None
    return float(np.dot(a, b) / (na * nb))


def _eff_rank(mat: np.ndarray) -> float | None:
    """Participation-ratio effective rank of a matrix (flattened SVD)."""
    try:
        s = np.linalg.svd(mat.astype(np.float32), compute_uv=False)
    except np.linalg.LinAlgError:
        return None
    s = s[s > 0]
    if s.size == 0:
        return None
    s2 = s ** 2
    denom = float(s2.sum())
    if denom <= 0:
        return None
    return float((denom ** 2) / float((s2 ** 2).sum()))


def summarize_vectors(path: Path) -> dict[str, Any]:
    """Derived metrics for one activation_vectors npz — no raw tensors."""
    out: dict[str, Any] = {"file": path.name}
    try:
        data = np.load(path, allow_pickle=False)
        vecs = data["vectors"].astype(np.float32)
        out["model"] = str(data["model"]) if "model" in data else None
        out["ts"] = str(data["ts"]) if "ts" in data else None
        out["shape"] = list(vecs.shape)
        out["n_layers"], out["hidden"] = (int(vecs.shape[0]), int(vecs.shape[1])) if vecs.ndim == 2 else (None, None)
        if vecs.ndim != 2 or vecs.shape[0] < 2:
            out["status"] = "degenerate"
            return out

        norms = np.linalg.norm(vecs, axis=1)
        out["norm_mean"] = _safe_float(norms.mean(), 2)
        out["norm_std"] = _safe_float(norms.std(), 2)
        out["norm_min"] = _safe_float(norms.min(), 2)
        out["norm_max"] = _safe_float(norms.max(), 2)

        # adjacent-layer cosine geometry — how smoothly representation flows
        adj = [_cosine_rows(vecs[i], vecs[i + 1]) for i in range(vecs.shape[0] - 1)]
        adj = [c for c in adj if c is not None]
        out["adjacent_cos_mean"] = _safe_float(np.mean(adj), 4) if adj else None
        out["adjacent_cos_min"] = _safe_float(np.min(adj), 4) if adj else None

        # centroid geometry — spread of the layer cloud
        centroid = vecs.mean(axis=0)
        dists = np.linalg.norm(vecs - centroid, axis=1)
        out["radius_mean"] = _safe_float(dists.mean(), 2)
        out["radius_std"] = _safe_float(dists.std(), 2)
        out["centroid_norm"] = _safe_float(np.linalg.norm(centroid), 2)

        # effective rank of the layer×hidden matrix
        out["eff_rank"] = _safe_float(_eff_rank(vecs), 2)
        if out["eff_rank"] and out["n_layers"]:
            out["eff_rank_ratio"] = _safe_float(out["eff_rank"] / out["n_layers"], 4)

        # first vs last layer drift (input→output representation shift)
        out["endpoint_cos"] = _safe_float(_cosine_rows(vecs[0], vecs[-1]), 4)
        out["status"] = "ok"
    except Exception as exc:  # noqa: BLE001
        out["status"] = "error"
        out["error"] = type(exc).__name__
    return out


def summarize_steps(path: Path) -> dict[str, Any]:
    """Derived metrics for one activation_steps trajectory npz."""
    out: dict[str, Any] = {"file": path.name}
    try:
        data = np.load(path, allow_pickle=False)
        traj = data["traj"].astype(np.float32)  # (n_steps, n_layers, hidden)
        out["model"] = str(data["model"]) if "model" in data else None
        out["ts"] = str(data["ts"]) if "ts" in data else None
        out["n_tokens"] = int(data["n_tokens"]) if "n_tokens" in data else None
        out["shape"] = list(traj.shape)
        if traj.ndim != 3 or traj.shape[0] < 2:
            out["status"] = "degenerate"
            return out

        # per-layer centroid trajectory: mean over hidden dim →
        # (n_steps, n_layers); kinematics on the layer-cloud movement
        centroids = traj.mean(axis=2).astype(np.float64)
        diffs = np.diff(centroids, axis=0)
        speeds = np.linalg.norm(diffs, axis=1)
        out["n_steps"] = int(traj.shape[0])
        out["speed_mean"] = _safe_float(speeds.mean(), 4)
        out["speed_max"] = _safe_float(speeds.max(), 4)
        out["speed_std"] = _safe_float(speeds.std(), 4)
        out["path_length"] = _safe_float(float(speeds.sum()), 4)
        out["net_displacement"] = _safe_float(
            float(np.linalg.norm(centroids[-1] - centroids[0])), 4)
        out["drift_ratio"] = (
            _safe_float(out["net_displacement"] / out["path_length"], 4)
            if out["path_length"] else None
        )
        # endpoint cosine of the generation trajectory (flattened layers)
        flat0 = centroids[0].ravel()
        flat1 = centroids[-1].ravel()
        n0, n1 = float(np.linalg.norm(flat0)), float(np.linalg.norm(flat1))
        out["endpoint_cos"] = (
            _safe_float(float(np.dot(flat0, flat1) / (n0 * n1)), 4)
            if n0 and n1 else None
        )
        out["status"] = "ok"
    except Exception as exc:  # noqa: BLE001
        out["status"] = "error"
        out["error"] = type(exc).__name__
    return out


def list_vectors(limit: int = 16) -> list[dict[str, Any]]:
    """Summaries for the newest activation_vectors npz files."""
    d = _vec_dir()
    if not d.is_dir():
        return []
    files = sorted(d.glob("*.npz"), key=lambda p: p.name)[-limit:]
    return [summarize_vectors(p) for p in files]


def list_steps(limit: int = 16) -> list[dict[str, Any]]:
    """Summaries for the newest activation_steps trajectory npz files."""
    d = _step_dir()
    if not d.is_dir():
        return []
    files = sorted(d.glob("*.npz"), key=lambda p: p.name)[-limit:]
    return [summarize_steps(p) for p in files]


def vector_curves(file: str | None = None) -> dict[str, Any]:
    """Return safe 1D per-layer curves for an activation_vectors npz (no raw tensors)."""
    d = _vec_dir()
    if not d.is_dir():
        return {"status": "absent"}
    files = sorted(d.glob("*.npz"), key=lambda p: p.name)
    if not files:
        return {"status": "absent"}
    if file:
        safe_name = Path(file).name
        target = next((p for p in files if p.name == safe_name), None)
        if target is None:
            return {"status": "not_found", "file": safe_name}
    else:
        target = files[-1]
    try:
        data = np.load(target, allow_pickle=False)
        vecs = data["vectors"].astype(np.float32)
        if vecs.ndim != 2 or vecs.shape[0] < 2:
            return {"status": "degenerate", "file": target.name}
        norms = np.linalg.norm(vecs, axis=1)
        adj = [_cosine_rows(vecs[i], vecs[i + 1]) for i in range(vecs.shape[0] - 1)]
        centroid = vecs.mean(axis=0)
        dists = np.linalg.norm(vecs - centroid, axis=1)
        return {
            "status": "ok",
            "file": target.name,
            "model": str(data["model"]) if "model" in data else None,
            "ts": str(data["ts"]) if "ts" in data else None,
            "n_layers": int(vecs.shape[0]),
            "layer_norms": [round(float(x), 4) for x in norms],
            "adjacent_cos": [round(float(c), 4) if c is not None else None for c in adj],
            "centroid_dists": [round(float(x), 4) for x in dists],
        }
    except Exception as exc:  # noqa: BLE001
        return {"status": "error", "file": target.name, "error": type(exc).__name__}


def manifest_status() -> dict[str, Any]:
    """Status of the sha256 manifest cataloguing raw sidecars."""
    path = _vec_dir() / "manifest_sha256.json"
    if not path.is_file():
        return {"status": "absent"}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return {
            "status": "ok",
            "total_files": data.get("total_files"),
            "generated_at": data.get("generated_at"),
        }
    except Exception:  # noqa: BLE001
        return {"status": "error"}
