"""Hermetic tests for the free-router MCP protocol surface."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from omni_coworker.agents.free_router import _pick

REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / "scripts" / "free_router_mcp.py"


def test_pick_prefers_context_fit():
    models = [{"provider": "openrouter", "model": "small", "context": 8_000},
              {"provider": "openrouter", "model": "big", "context": 100_000}]
    assert [m["model"] for m in _pick(models, 50_000)] == ["big"]
    assert len(_pick(models, 500_000)) == 2  # fallback to all


def test_mcp_initialize_and_tools_list():
    lines = [
        json.dumps({"jsonrpc": "2.0", "id": 1, "method": "initialize",
                    "params": {"protocolVersion": "2025-06-18"}}),
        json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"}),
        json.dumps({"jsonrpc": "2.0", "id": 2, "method": "tools/list"}),
    ]
    proc = subprocess.run(
        [sys.executable, str(SCRIPT)],
        input="\n".join(lines) + "\n", text=True, capture_output=True,
        check=False, timeout=30, cwd=str(REPO))
    responses = [json.loads(x) for x in proc.stdout.splitlines() if x.strip()]
    init = next(r for r in responses if r.get("id") == 1)
    tools = next(r for r in responses if r.get("id") == 2)
    assert init["result"]["serverInfo"]["name"] == "omni-free-router"
    assert init["result"]["capabilities"]["tools"]["listChanged"] is False
    assert {t["name"] for t in tools["result"]["tools"]} == {
        "list_free_models", "delegate_free"}
    assert proc.returncode == 0