#!/usr/bin/env python3
"""Guard sanitizador — bloqueia commit com segredos (pre-commit opcional).

English: Scans staged files for high-signal secret patterns; exits 1
when found. Run manually or as pre-commit hook.
pt-BR: Varre arquivos staged por padrões de segredo de alto sinal;
exit 1 quando encontra. Rode manualmente ou como hook pre-commit.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import re
import subprocess
import sys
from collections import Counter
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Rule:
    """Padrão nomeado de alto sinal (sem expor o valor capturado)."""

    name: str
    pattern: re.Pattern[str]


RULES: tuple[Rule, ...] = (
    Rule(
        "github_token",
        re.compile(r"(?:ghp|gho|ghu|ghs|github_pat)_[A-Za-z0-9_]{20,}"),
    ),
    Rule(
        "openai_key",
        re.compile(r"(?<![A-Za-z0-9])sk-(?:proj-|ant-)?[A-Za-z0-9_-]{20,}"),
    ),
    Rule("google_api_key", re.compile(r"AIza[0-9A-Za-z_-]{20,}")),
    Rule("aws_access_key", re.compile(r"AKIA[0-9A-Z]{16}")),
    Rule(
        "private_key",
        re.compile(
            r"-----BEGIN (?:RSA |OPENSSH |EC |DSA |PGP )?PRIVATE KEY-----"
        ),
    ),
    Rule("huggingface_token", re.compile(r"hf_[A-Za-z0-9]{20,}")),
    Rule("gitlab_token", re.compile(r"glpat-[A-Za-z0-9_-]{12,}")),
    Rule("slack_token", re.compile(r"xox[baprs]-[A-Za-z0-9-]{10,}")),
    Rule("stripe_live_key", re.compile(r"(?:sk|rk)_live_[0-9A-Za-z]{20,}")),
    Rule(
        "named_secret_assignment",
        re.compile(
            r"(?i)\b[A-Z0-9_]*(?:API_?KEY|SECRET|TOKEN|PASSWORD|PASSWD"
            r"|HMAC|PRIVATE|LEGACY)[A-Z0-9_]*"
            r"[^\S\n]*[=:][^\S\n]*"
            r"(?:\"(?:[^\"\\]{16,})\"|'(?:[^'\\]{16,})'"
            r"|[A-Za-z0-9/+=_-]{16,})"
        ),
    ),
    Rule(
        "secret_assignment_encoded",
        re.compile(
            r"(?i)\b(?:api[_-]?key|secret|token|password|passwd)\b"
            r"[^\S\n]*[=:][^\S\n]*"
            r"(?:\"(?:[^\"\\]{32,})\"|'(?:[^'\\]{32,})'"
            r"|[A-Za-z0-9+/]{32,}={0,2}|[0-9a-fA-F]{32,})"
        ),
    ),
)

# Mantido como lista de regex para compatibilidade com sync_hf_evidence.py.
PATTERNS: tuple[re.Pattern[str], ...] = tuple(rule.pattern for rule in RULES)


@dataclass(frozen=True)
class Hit:
    rule: str
    line: int


def _line_of(text: str, offset: int) -> int:
    return text.count("\n", 0, offset) + 1


def _shannon(value: str) -> float:
    if not value:
        return 0.0
    counts = Counter(value)
    length = len(value)
    return -sum(
        (count / length) * math.log2(count / length) for count in counts.values()
    )


def _rhs_value(match: re.Match[str]) -> str:
    raw = match.group(0)
    if "=" in raw:
        return raw.split("=", 1)[1]
    if ":" in raw:
        return raw.split(":", 1)[1]
    return ""


def _looks_like_secret(value: str) -> bool:
    """Heurística para atribuições: barra nomes de vars, caminhos, chamadas."""
    value = value.strip()
    if len(value) >= 2 and value[0] in "\"'":
        value = value[1:-1] if value[-1] == value[0] else value[1:]
    value = value.strip()
    if not value:
        return False
    if value.startswith(("$", "${", "~/", "/")):
        return False
    if "$(" in value or ".read(" in value or ".env" in value:
        return False
    if re.fullmatch(r"[A-Z][A-Z0-9_]{2,}", value):
        return False  # nome de variável de ambiente, não valor
    if re.fullmatch(r"[0-9a-fA-F]{32,}", value):
        return True  # chave HMAC/hash em atribuição nomeada
    if re.fullmatch(r"[A-Za-z_][A-Za-z_]*", value) and value.islower():
        return False  # identificador/função/path-like
    if len(value) < 16:
        return False
    return _shannon(value) >= 3.8


def scan_text(text: str) -> list[Hit]:
    """Retorna regras/linhas de possíveis segredos, sem o valor capturado."""
    hits: list[Hit] = []
    for rule in RULES:
        for match in rule.pattern.finditer(text):
            # Evita falso positivo em chamadas/atributos (ex.: token = f(...)).
            if match.end() < len(text) and text[match.end()] in ".([=:":
                continue
            if rule.name in {
                "named_secret_assignment",
                "secret_assignment_encoded",
            } and not _looks_like_secret(_rhs_value(match)):
                continue
            hits.append(Hit(rule.name, _line_of(text, match.start())))
    return hits


def _tracked_files() -> list[Path]:
    try:
        out = subprocess.run(
            ["git", "ls-files", "-z"],
            capture_output=True,
            text=True,
            check=True,
        ).stdout
    except (OSError, subprocess.CalledProcessError):
        return []
    return [Path(path) for path in out.split("\0") if path]


def _iter_files(all_files: bool) -> Iterable[Path]:
    if all_files:
        tracked = _tracked_files()
        if tracked:
            yield from tracked
            return
        root = Path.cwd()
        for path in root.rglob("*"):
            parts = set(path.parts)
            if ".git" in parts or ".venv" in parts or "__pycache__" in parts:
                continue
            if path.is_file():
                yield path
        return

    try:
        out = subprocess.run(
            ["git", "diff", "--cached", "--name-only", "-z"],
            capture_output=True,
            text=True,
            check=False,
        ).stdout
    except OSError:
        out = ""
    for path in out.split("\0"):
        if path:
            yield Path(path)


def _is_text_file(path: Path) -> bool:
    if path.suffix.lower() in {
        ".png",
        ".jpg",
        ".jpeg",
        ".npz",
        ".sqlite",
        ".sqlite3",
        ".wal",
        ".shm",
        ".zip",
        ".gz",
        ".zst",
        ".pdf",
    }:
        return False
    try:
        with path.open("rb") as fh:
            chunk = fh.read(8192)
    except OSError:
        return False
    return b"\x00" not in chunk


def scan_paths(paths: Iterable[Path]) -> list[tuple[Path, Hit]]:
    found: list[tuple[Path, Hit]] = []
    for path in paths:
        if not path.is_file() or not _is_text_file(path):
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        for hit in scan_text(text):
            found.append((path, hit))
    return found


def _allowed_log_roots() -> list[Path]:
    roots = [
        Path.cwd(),
        Path(__file__).resolve().parents[1],  # repo root
        Path(os.getenv("OMNI_STATE_DIR", "data")),
    ]
    extra = os.getenv("OMNI_GUARD_LOG_DIR")
    if extra:
        roots.append(Path(extra))
    return [root.resolve() for root in roots]


def _resolve_log_path(log_path: Path) -> Path:
    resolved = log_path.expanduser().resolve()
    roots = _allowed_log_roots()
    if not any(resolved == root or root in resolved.parents for root in roots):
        raise ValueError(
            "log path outside allowed roots "
            f"({resolved}); allowed: {', '.join(str(root) for root in roots)}. "
            "Set OMNI_GUARD_LOG_DIR to permit an explicit directory."
        )
    return resolved


def _append_log(log_path: Path | None, events: Sequence[tuple[Path, Hit]]) -> None:
    if log_path is None:
        return
    safe_path = _resolve_log_path(log_path)
    safe_path.parent.mkdir(parents=True, exist_ok=True)
    with safe_path.open("a", encoding="utf-8") as fh:
        for path, hit in events:
            fh.write(
                json.dumps(
                    {
                        "event": "guard.secret_blocked",
                        "file": str(path),
                        "rule": hit.rule,
                        "line": hit.line,
                    },
                    ensure_ascii=False,
                )
                + "\n"
            )


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Bloqueia commit/upload com segredos de alto sinal."
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="varre arquivos rastreados (ou o diretório atual fora de git).",
    )
    parser.add_argument(
        "--log",
        type=Path,
        default=None,
        help="append JSONL com eventos guard.secret_blocked (sem valores).",
    )
    parser.add_argument(
        "--quiet",
        action="store_true",
        help="não imprime resumo quando limpo.",
    )
    args = parser.parse_args(argv)

    paths = list(_iter_files(args.all))
    if not paths:
        if not args.quiet:
            print("[guard] OK: nenhum arquivo para revisar.")
        return 0

    found = scan_paths(paths)
    if found:
        print("[guard] SEGREDOS suspeitos detectados — bloqueado:", file=sys.stderr)
        for path, hit in found:
            print(f"  - {path}:{hit.line} ({hit.rule})", file=sys.stderr)
        try:
            _append_log(args.log, found)
        except ValueError as exc:
            print(f"[guard] FALHA: {exc}", file=sys.stderr)
            return 2
        return 1

    try:
        _append_log(args.log, [])
    except ValueError as exc:
        print(f"[guard] FALHA: {exc}", file=sys.stderr)
        return 2
    if not args.quiet:
        print(f"[guard] OK: {len(paths)} arquivos revisados.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
