#!/usr/bin/env python3
"""MCP server: free-provider delegate/list tools backed by free_router.

Runs over stdio (newline-delimited JSON-RPC 2.0). Use `--list`/`--ask`
for direct CLI use. Keys are never printed; see agents/free_router.py.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT / "src") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "src"))

from omni_coworker.agents.free_router import (
    RouterError,
    delegate,
    list_free_models,
)
from omni_coworker.security.paths import confine_path

SERVER_INFO = {"name": "omni-free-router", "version": "0.1.0"}
PROTOCOL = "2025-06-18"

TOOLS = [
    {
        "name": "list_free_models",
        "description": ("Lista modelos free (OpenRouter :free / NVIDIA NIM), "
                        "ordenados por contexto. Não requer chave para "
                        "OpenRouter."),
        "inputSchema": {
            "type": "object",
            "properties": {
                "provider": {"type": "string",
                             "enum": ["auto", "openrouter", "nvidia"],
                             "default": "auto"},
            },
        },
    },
    {
        "name": "delegate_free",
        "description": ("Delega um prompt a um modelo free com rotação em "
                        "falhas (429/5xx). task: long-read|review|search|"
                        "generic. Não persiste prompts."),
        "inputSchema": {
            "type": "object",
            "properties": {
                "prompt": {"type": "string"},
                "task": {"type": "string",
                         "enum": ["long-read", "review", "search", "generic"],
                         "default": "generic"},
                "provider": {"type": "string",
                             "enum": ["auto", "openrouter", "nvidia"],
                             "default": "auto"},
                "model": {"type": "string"},
                "max_tokens": {"type": "integer", "default": 1024},
                "min_context": {"type": "integer", "default": 32768},
            },
            "required": ["prompt"],
        },
    },
]


def _text_result(text: str, is_error: bool = False) -> dict[str, Any]:
    return {"content": [{"type": "text", "text": text}],
            "isError": is_error}


def _call_tool(name: str, args: dict[str, Any]) -> dict[str, Any]:
    try:
        if name == "list_free_models":
            models = list_free_models(args.get("provider", "auto"))
            return _text_result(json.dumps(models, indent=2,
                                           ensure_ascii=False))
        if name == "delegate_free":
            res = delegate(
                prompt=str(args.get("prompt") or ""),
                task=str(args.get("task") or "generic"),
                provider=str(args.get("provider") or "auto"),
                model=args.get("model"),
                max_tokens=int(args.get("max_tokens") or 1024),
                min_context=int(args.get("min_context") or 32768),
            )
            return _text_result(json.dumps(res, indent=2,
                                           ensure_ascii=False))
        return _text_result(f"tool desconhecida: {name}", True)
    except (RouterError, Exception) as exc:  # noqa: BLE001 — RPC handler boundary: catch-all to return structured error response
        return _text_result(f"{type(exc).__name__}: {exc}", True)


def _handle(msg: dict[str, Any]) -> dict[str, Any] | None:
    method = msg.get("method")
    rid = msg.get("id")
    if rid is None:
        return None  # notification
    if method == "initialize":
        params = msg.get("params") or {}
        return {"jsonrpc": "2.0", "id": rid, "result": {
            "protocolVersion": params.get("protocolVersion") or PROTOCOL,
            "capabilities": {"tools": {"listChanged": False}},
            "serverInfo": SERVER_INFO,
        }}
    if method == "ping":
        return {"jsonrpc": "2.0", "id": rid, "result": {}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": rid, "result": {"tools": TOOLS}}
    if method == "tools/call":
        params = msg.get("params") or {}
        res = _call_tool(str(params.get("name") or ""),
                         params.get("arguments") or {})
        return {"jsonrpc": "2.0", "id": rid, "result": res}
    return {"jsonrpc": "2.0", "id": rid,
            "error": {"code": -32601, "message": f"method not found: {method}"}}


def serve() -> int:
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            sys.stdout.write(json.dumps({
                "jsonrpc": "2.0", "id": None,
                "error": {"code": -32700, "message": "parse error"}}) + "\n")
            sys.stdout.flush()
            continue
        if isinstance(msg, list):
            responses = [r for r in (_handle(m) for m in msg) if r]
        else:
            r = _handle(msg)
            responses = [r] if r else []
        for resp in responses:
            sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
            sys.stdout.flush()
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--list", nargs="?", const="auto",
                    help="listar modelos free e sair")
    ap.add_argument("--ask", help="delegar um prompt e sair")
    ap.add_argument("--ask-file", help="delegar o prompt de um arquivo (longos)")
    ap.add_argument("--task", default="generic")
    ap.add_argument("--provider", default="auto")
    ap.add_argument("--model", default=None)
    ap.add_argument("--max-tokens", type=int, default=1024)
    ap.add_argument("--min-context", type=int, default=32768)
    args = ap.parse_args()
    if args.list:
        print(json.dumps(list_free_models(args.list), indent=2,
                         ensure_ascii=False))
        return 0
    if args.ask_file:
        try:
            ask_file = confine_path(args.ask_file)
        except ValueError as exc:
            print(f"Erro: {exc}", file=sys.stderr)
            return 2
        args.ask = ask_file.read_text(encoding="utf-8")
    if args.ask:
        try:
            res = delegate(args.ask, task=args.task, provider=args.provider,
                           model=args.model, max_tokens=args.max_tokens,
                           min_context=args.min_context)
        except RouterError as exc:
            print(f"NÃO DISPONÍVEL: {exc}", file=sys.stderr)
            return 1
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0
    return serve()


if __name__ == "__main__":
    raise SystemExit(main())