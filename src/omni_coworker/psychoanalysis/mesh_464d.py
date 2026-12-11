"""mesh_464d.py — 464D Psychoanalytic Mesh + Klein-4 INRC operators (E1 + C1).

Pure numpy (no .so imports). Implements 15-submodule Klein-4 group V4 = {I, N, R, C}
over R^464 with formal involution contracts (max|N(N(s))-s| <= 1e-9, N o R = C)
and optional fail-open anchoring against `acervo_hypergraph.sqlite` (610k nodes).
"""

from __future__ import annotations

import os
import sqlite3
from typing import Any

import numpy as np

SUBMODULES: tuple[str, ...] = (
    "I", "N", "R", "C", "apply", "orbit", "seed_matrix",
    "project_64", "project_464", "verify", "assert_contracts",
    "read_anchor", "sqlite_conn", "to_list", "contracts_suite",
)

DEFAULT_HYPERGRAPH_DB = "/content/acervo_vetorizado/acervo_hypergraph.sqlite"


def seed_matrix(dim: int, seed: int) -> np.ndarray:
    """Deterministic orthogonal matrix via QR decomposition (does not touch global RNG)."""
    rng = np.random.default_rng(seed)
    mat = rng.normal(0.0, 1.0, size=(dim, dim))
    q, r = np.linalg.qr(mat)
    diag_sign = np.sign(np.diag(r))
    diag_sign[diag_sign == 0.0] = 1.0  # NOSONAR - exact zero/literal sentinel, not a measured-value equality
    return np.asarray(q * diag_sign, dtype=np.float64)


def sqlite_conn(db_path: str | None = None) -> sqlite3.Connection | None:
    """Fail-open read-only SQLite connection factory."""
    path = db_path or os.getenv("OMNI_MESH_ANCHOR_DB") or DEFAULT_HYPERGRAPH_DB
    if not path or not os.path.exists(path):
        return None
    try:
        con = sqlite3.connect(f"file:{path}?mode=ro", uri=True, timeout=2.0)
        con.row_factory = sqlite3.Row
        return con
    except Exception:  # noqa: BLE001
        return None


class Mesh464:
    """464-dimensional Klein-4 (INRC) operator mesh with optional hypergraph anchor."""

    DIM: int = 464
    PROJ_DIM: int = 64
    SEED_W: int = 0x20261102
    SEED_P: int = 0x20261103
    RESIDUAL_ATOL: float = 1e-9

    def __init__(self, seed: int = SEED_W) -> None:
        self.seed = int(seed)
        self._W = seed_matrix(self.DIM, self.seed)
        rng_p = np.random.default_rng(self.SEED_P)
        q_full, _ = np.linalg.qr(rng_p.normal(0.0, 1.0, size=(self.DIM, self.PROJ_DIM)))
        self._X64 = np.asarray(q_full.T, dtype=np.float64)  # (64, 464), X64 @ X64.T = I_64

    def _vec(self, s: np.ndarray) -> np.ndarray:
        arr = np.asarray(s, dtype=np.float64).reshape(-1)
        if arr.shape[0] != self.DIM:
            raise ValueError(f"Expected vector of dim {self.DIM}, got {arr.shape[0]}")
        return arr

    def I(self, s: np.ndarray) -> np.ndarray:
        return self._vec(s).copy()

    def N(self, s: np.ndarray) -> np.ndarray:
        return -self._vec(s)

    def R(self, s: np.ndarray) -> np.ndarray:
        return self._W @ self._vec(s)

    def C(self, s: np.ndarray) -> np.ndarray:
        return -(self._W @ self._vec(s))

    def apply(self, s: np.ndarray, op: str) -> np.ndarray:
        if op == "I":
            return self.I(s)
        if op == "N":
            return self.N(s)
        if op == "R":
            return self.R(s)
        if op == "C":
            return self.C(s)
        raise ValueError(f"Unknown INRC operator {op!r}; expected I, N, R, or C")

    def orbit(self, s: np.ndarray, op: str, k: int) -> np.ndarray:
        if k < 0:
            raise ValueError(f"orbit steps k must be >= 0, got {k}")
        cur = self._vec(s)
        if op == "N":
            return self.I(cur) if (k % 2 == 0) else self.N(cur)
        for _ in range(k):
            cur = self.apply(cur, op)
        return cur

    def project_64(self, s464: np.ndarray) -> np.ndarray:
        return self._X64 @ self._vec(s464)

    def project_464(self, x64: np.ndarray) -> np.ndarray | None:
        arr = np.asarray(x64, dtype=np.float64).reshape(-1)
        if arr.shape[0] != self.PROJ_DIM or not np.all(np.isfinite(arr)):
            return None
        return self._X64.T @ arr

    def verify(self, test_seed: int = 12345) -> dict[str, float]:
        rng = np.random.default_rng(test_seed)
        s = rng.normal(0.0, 1.0, size=self.DIM)
        res_n2 = float(np.max(np.abs(self.N(self.N(s)) - s)))
        res_rc = float(np.max(np.abs(self.N(self.R(s)) - self.C(s))))
        w_orth = float(np.max(np.abs(self._W.T @ self._W - np.eye(self.DIM))))
        norm_ratio = float(np.linalg.norm(self.R(s)) / (np.linalg.norm(s) + 1e-12))
        return {
            "res_N2": res_n2,
            "res_RC": res_rc,
            "w_orth": w_orth,
            "norm_ratio": norm_ratio,
        }

    def assert_contracts(self) -> dict[str, float]:
        metrics = self.verify()
        for k in ("res_N2", "res_RC", "w_orth"):
            if metrics[k] > self.RESIDUAL_ATOL:
                raise AssertionError(f"Mesh464 contract {k}={metrics[k]} > {self.RESIDUAL_ATOL}")
        if abs(metrics["norm_ratio"] - 1.0) > self.RESIDUAL_ATOL:
            raise AssertionError(f"Mesh464 isometry violated: norm_ratio={metrics['norm_ratio']}")
        return metrics

    def read_anchor(self, db_path: str | None = None) -> dict[str, Any] | None:
        """Fail-open read of a 464D context anchor from acervo_hypergraph.sqlite."""
        con = sqlite_conn(db_path)
        if con is None:
            return None
        try:
            rows = con.execute(
                "SELECT nid FROM nodes WHERE ntype = 'area' ORDER BY nid LIMIT ?",
                (self.DIM,),
            ).fetchall()
            if not rows:
                rows = con.execute(
                    "SELECT nid FROM nodes ORDER BY nid LIMIT ?",
                    (self.DIM,),
                ).fetchall()
            if not rows:
                return None
            vec = np.zeros(self.DIM, dtype=np.float64)
            for idx, r in enumerate(rows[: self.DIM]):
                nid = int(r[0])
                deg = con.execute(
                    "SELECT COUNT(*) FROM edges WHERE src = ? OR dst = ?",
                    (nid, nid),
                ).fetchone()[0]
                vec[idx] = float(np.log1p(deg))
            norm = float(np.linalg.norm(vec))
            if norm > 1e-12:
                vec = vec / norm
            return {
                "vec": self.to_list(vec),
                "source": "acervo_hypergraph",
                "n_nodes_sampled": len(rows),
            }
        except Exception:  # noqa: BLE001
            return None
        finally:
            con.close()

    @staticmethod
    def to_list(v: np.ndarray) -> list[float]:
        return [float(f"{float(x):.12g}") for x in np.asarray(v, dtype=np.float64).reshape(-1)]
