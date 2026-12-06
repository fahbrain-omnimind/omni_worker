"""Tests for store.code_index persistence cache (hermetic, no model)."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from omni_coworker.store import code_index as ci


def _write_store(d, rows, dim=8):
    df = pd.DataFrame(rows)
    df.to_parquet(d / "chunks.parquet", index=False)
    embs = np.random.rand(len(rows), dim).astype("float32")
    try:
        import faiss

        idx = faiss.IndexFlatIP(dim)
        idx.add(embs)
        faiss.write_index(idx, str(d / "code_index.faiss"))
    except Exception:  # noqa: BLE001
        np.save(d / "embeddings.npy", embs)


@pytest.fixture(autouse=True)
def _reset_cache():
    ci._INDEX, ci._PRECISION_INDEX, ci._PRECISION_ROWS, ci._ROWS, ci._LOADED_DIR = None, None, None, [], None
    yield
    ci._INDEX, ci._PRECISION_INDEX, ci._PRECISION_ROWS, ci._ROWS, ci._LOADED_DIR = None, None, None, [], None


def test_load_missing_dir_returns_false(tmp_path):
    assert ci._load(tmp_path) is False
    assert ci._INDEX is None


def test_load_then_inplace_rebuild_reloads(tmp_path):
    _write_store(tmp_path, [{"path": "a.py", "kind": "module", "name": "a", "text": "t1"}])
    assert ci._load(tmp_path) is True
    assert [r["name"] for r in ci._ROWS] == ["a"]

    # in-place rebuild: same dir, new parquet mtime + new rows
    import os
    import time

    new = [{"path": "b.py", "kind": "module", "name": "b", "text": "t2"},
           {"path": "c.py", "kind": "module", "name": "c", "text": "t3"}]
    _write_store(tmp_path, new)
    future = time.time() + 5
    os.utime(tmp_path / "chunks.parquet", (future, future))

    assert ci._load(tmp_path) is True
    assert [r["name"] for r in ci._ROWS] == ["b", "c"]


def test_load_caches_same_stamp(tmp_path):
    _write_store(tmp_path, [{"path": "a.py", "kind": "module", "name": "a", "text": "t1"}])
    assert ci._load(tmp_path) is True
    rows_obj = ci._ROWS
    assert ci._load(tmp_path) is True
    assert ci._ROWS is rows_obj  # no reload while stamp unchanged


def test_secret_paths_are_excluded(tmp_path):
    assert ci._is_secret_path(tmp_path / ".env") is True
    assert ci._is_secret_path(tmp_path / "prod.env") is True
    assert ci._is_secret_path(tmp_path / "api_token.txt") is True
    assert ci._is_secret_path(tmp_path / "server.pem") is True
    assert ci._is_secret_path(tmp_path / "id_rsa") is True
    assert ci._is_secret_path(tmp_path / "host_state.py") is False


def test_collect_files_skips_secret_and_ignored_dirs(tmp_path):
    (tmp_path / "pkg").mkdir()
    (tmp_path / "pkg" / "ok.py").write_text("def f():\n    return 1\n")
    (tmp_path / "pkg" / ".env").write_text("TOKEN=abc")
    (tmp_path / "pkg" / "credentials.json").write_text("{}")
    (tmp_path / "vendor").mkdir()
    (tmp_path / "vendor" / "lib.py").write_text("x = 1\n")
    got = [p.name for p in ci._collect_files(tmp_path)]
    assert got == ["ok.py"]


def test_chunk_python_includes_real_code_body(tmp_path):
    src = tmp_path / "mod.py"
    src.write_text(
        '"""Module doc."""\n\n\ndef host_state_count() -> int:\n'
        '    total = 0\n    return total + 1\n')
    chunks = ci._chunk_file(src, tmp_path)
    funcs = [c for c in chunks if c["kind"] == "function"]
    assert funcs and funcs[0]["name"] == "host_state_count"
    assert "return total + 1" in funcs[0]["text"]
