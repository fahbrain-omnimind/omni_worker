"""Tests for machine-to-machine lexeme/lalangue vector steering endpoints in erika_gguf_server."""

from __future__ import annotations

import struct

import numpy as np
import pytest
from fastapi.testclient import TestClient

pytest.importorskip("torch")
from omni_coworker.server import erika_gguf_server as srv  # noqa: E402


def test_lexeme_15d_steer_load_binary_and_shams(tmp_path, monkeypatch):
    mps_bin = tmp_path / "mps.bin"
    steer_bin = tmp_path / "steer.bin"
    (tmp_path / "mps.bin.meta").write_text("12 64\n", encoding="utf-8")
    monkeypatch.setattr(srv, "_SERVER_MPS_BIN", mps_bin)
    monkeypatch.setattr(srv, "_SERVER_STEER_BIN", steer_bin)

    client = TestClient(srv.app)

    # 1. Load 15D lexeme vector (real)
    faces = {f: float(i + 1) * 0.1 for i, f in enumerate(srv.LEXEME_VECTOR_FACES)}
    r = client.post(
        "/erika/steer/load",
        json={"faces_15d": faces, "alpha": 0.02, "tag": "lex-orbital-saturn", "sham_mode": "none"},
    )
    assert r.status_code == 200
    body = r.json()
    assert body["active"] is True
    assert body["tag"] == "lex-orbital-saturn"
    assert body["sham_mode"] == "none"
    assert body["n_layers"] == 12
    assert body["hidden_dim"] == 64
    assert steer_bin.is_file()

    # Verify binary header + payload shape
    raw = steer_bin.read_bytes()
    n_layers, hidden_dim, alpha = struct.unpack("<iif", raw[:12])
    assert (n_layers, hidden_dim) == (12, 64)
    assert abs(alpha - 0.02) < 1e-6
    mat_real = np.frombuffer(raw[12:], dtype=np.float32).reshape(12, 64)
    real_norm = float(np.linalg.norm(mat_real[body["target_layers"][0]]))
    expected_norm = float(np.linalg.norm(np.array(list(faces.values()), dtype=np.float32)))
    assert abs(real_norm - expected_norm) < 1e-4

    # 2. Permute-faces sham preserves exact norm while changing direction
    r_sham = client.post(
        "/erika/steer/load",
        json={"faces_15d": faces, "alpha": 0.02, "tag": "lex-orbital-sham", "sham_mode": "permute_faces", "seed": 7},
    )
    assert r_sham.status_code == 200
    raw_s = steer_bin.read_bytes()
    mat_sham = np.frombuffer(raw_s[12:], dtype=np.float32).reshape(12, 64)
    sham_norm = float(np.linalg.norm(mat_sham[body["target_layers"][0]]))
    assert abs(sham_norm - real_norm) < 1e-4
    assert not np.allclose(mat_real, mat_sham)

    # 3. Norm clipping works on direct hidden-dim vectors
    big = [[100.0] * 64]
    r_clip = client.post(
        "/erika/steer/load",
        json={"vectors": big, "target_layers": [3], "alpha": 0.01, "norm_clip": 2.5, "tag": "clip-test"},
    )
    assert r_clip.status_code == 200
    assert abs(r_clip.json()["vector_norm"] - 2.5) < 1e-4

    # 4. Status and DELETE clear
    st = client.get("/erika/steer/status").json()
    assert st["active"] is True
    assert len(st["faces_order"]) == 15

    d = client.delete("/erika/steer")
    assert d.status_code == 200
    assert d.json()["active"] is False
    assert not steer_bin.exists()
