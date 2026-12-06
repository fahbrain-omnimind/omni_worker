"""Tests for Symbolic Hypergraph v1.1 builder and read-only CLI (`omni-coworker hypergraph`)."""

from __future__ import annotations

import json
from pathlib import Path

from omni_coworker.store.code_index import build_symbolic_hypergraph
from omni_coworker.store.hypergraph_query import HypergraphIndex, run_hypergraph_cli


def test_build_and_query_symbolic_hypergraph(tmp_path: Path) -> None:
    repo_src = Path(__file__).resolve().parents[1] / "src" / "omni_coworker"
    out_json = tmp_path / "symbolic_hypergraph.json"
    graph = build_symbolic_hypergraph(repo_src, out_path=out_json)

    assert graph["version"] == "1.1"
    assert graph["hyperedge_count"] >= 150
    assert graph["node_count"] == len(graph["nodes"])
    assert graph["redactions_total"] == 0
    # Router prefixes must be resolved in v1.1
    assert "/kernel/daemon" in graph["routes"]
    assert "/loop/status" in graph["routes"]
    assert "/mesh/state" in graph["routes"]
    assert "/soul/state" in graph["routes"]

    idx = HypergraphIndex(path=out_json, state_dir=tmp_path)
    st = idx.stats()
    assert st["version"] == "1.1"
    assert st["nodes_persisted"] == st["node_count"]

    rt_hits = idx.route("/kernel/daemon")
    assert any("kernel_daemon/api.py" in h["module"] for h in rt_hits)

    mod = idx.module("kernel_daemon/scheduler.py")
    assert mod is not None
    assert "imports" in mod

    nb = idx.neighbors("soma/gpu_wear.py")
    assert nb is not None
    assert any("kernel_daemon/scheduler.py" in imp for imp in nb["imported_by"])

    con = idx.concept("dodecatiad")
    assert con["module_count"] >= 10


def test_hypergraph_cli_json_and_md(tmp_path: Path, capsys) -> None:
    repo_src = Path(__file__).resolve().parents[1] / "src" / "omni_coworker"
    out_json = tmp_path / "symbolic_hypergraph.json"
    build_symbolic_hypergraph(repo_src, out_path=out_json)

    rc = run_hypergraph_cli(["--path", str(out_json), "stats"])
    assert rc == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["version"] == "1.1"

    rc2 = run_hypergraph_cli(["--path", str(out_json), "--format", "md", "route", "/loop/status"])
    assert rc2 == 0
    out_md = capsys.readouterr().out
    assert "integration_loop/api.py" in out_md

    rc_missing = run_hypergraph_cli(["--path", str(out_json), "module", "does_not_exist_xyz.py"])
    assert rc_missing == 1
