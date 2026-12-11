"""Private runtime paths: no predictable /tmp defaults, 0700 confinement.

Runtime state/IPC/scratch lives under ``OMNI_STATE_DIR/runtime`` (default
``data/runtime``) with per-component 0700 subdirectories. The fixed
``/tmp/omni_*`` defaults were removed; ``tool_guard`` keeps an intentional
``/tmp`` allowlist for CLI tools (accepted with justification, issue #29).
"""

from __future__ import annotations

import stat
from pathlib import Path

from omni_coworker.runtime_paths import runtime_dir, runtime_subdir

FIXED_FILES = (
    "src/omni_coworker/agents/external_cli_agent.py",
    "src/omni_coworker/agents/modes.py",
    "src/omni_coworker/orchestration/agent_orchestrator.py",
    "src/omni_coworker/safety/gate.py",
    "src/omni_coworker/server/erika_gguf_server.py",
    "src/omni_coworker/soma/fluid_storage.py",
    "src/omni_coworker/store/code_index.py",
)


def test_runtime_dir_and_subdir_are_private(tmp_path, monkeypatch):
    monkeypatch.setenv("OMNI_STATE_DIR", str(tmp_path))
    root = runtime_dir()
    assert root == tmp_path / "runtime"
    assert stat.S_IMODE(root.stat().st_mode) == 0o700

    child = runtime_subdir("llama_ipc")
    assert child == root / "llama_ipc"
    assert stat.S_IMODE(child.stat().st_mode) == 0o700


def test_runtime_modules_have_no_predictable_tmp_defaults():
    root = Path(__file__).resolve().parent.parent
    for rel in FIXED_FILES:
        text = (root / rel).read_text(encoding="utf-8")
        assert '"/tmp/' not in text and "'/tmp/" not in text, rel