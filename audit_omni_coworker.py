#!/usr/bin/env python3
"""
Auditor estático (AST + regex) para src/omni_coworker.

Identifica por pasta e por severidade:
  1. Erros de sintaxe (SYNTAX_ERROR)
  2. Blocos try/except perigosos, genéricos ou com retorno silencioso (TRY_EXCEPT)
  3. Fallbacks, defaults ocultos, NotImplementedError e TODO/FIXME (FALLBACK)
  4. Números mockados/simulados, randomização sintética e stubs (MOCK_SIMULATED)

Uso:
  python3 audit_omni_coworker.py --root src/omni_coworker
  python3 audit_omni_coworker.py --root src/omni_coworker --folders brain,memory,soma
  python3 audit_omni_coworker.py --root src/omni_coworker --include-vendor
"""

from __future__ import annotations

import argparse
import ast
import json
import re
import sys
from collections import Counter, defaultdict
from collections.abc import Iterable
from dataclasses import asdict, dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from omni_coworker.security.paths import confine_path

DEFAULT_OUT_MD = "audit_report.md"
DEFAULT_OUT_JSON = "audit_report.json"

SEVERITY_ORDER = {"CRITICAL": 0, "HIGH": 1, "MEDIUM": 2, "LOW": 3}

MOCK_PATTERN = re.compile(
    r"\b(mock\w*|fake\w*|stub\w*|dummy\w*|simulat\w*|synthetic\w*|"
    r"placeholder\w*|hardcod\w*|sample_data|fake_data|mocked_?\w*)\b",
    re.IGNORECASE,
)

FALLBACK_PATTERN = re.compile(
    r"\b(fallback\w*|degraded|workaround|bypass|todo|fixme|xxx|hack)\b",
    re.IGNORECASE,
)

METRIC_KEY_PATTERN = re.compile(
    r"(score|confidence|latency|ms|duration|weight|energy|arousal|valence|"
    r"trust|risk|rate|ratio|count|cost|token|progress|health|prob|load|"
    r"cpu|mem|uptime|metric|telemetry|accuracy|precision|recall|loss|"
    r"coherence|entropy|stability|signal|pressure|intensity|activation|"
    r"reward|utility|priority|budget|quota|limit|delta|index|level)",
    re.IGNORECASE,
)

RANDOM_MODULES = {"random", "np.random", "numpy.random"}
RANDOM_FUNCS = {
    "random", "uniform", "randint", "randrange", "gauss", "normal",
    "normalvariate", "choice", "choices", "sample", "rand", "randn",
}


@dataclass
class Finding:
    folder: str
    file: str
    line: int
    severity: str
    category: str
    rule: str
    message: str
    snippet: str


def _get_line(lines: list[str], lineno: int) -> str:
    if 1 <= lineno <= len(lines):
        return lines[lineno - 1].strip()
    return ""


def _is_numeric_literal(node: ast.AST) -> bool:
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
        return True
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
        return _is_numeric_literal(node.operand)
    return False


def _numeric_value(node: ast.AST) -> float | int | None:
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
        return node.value
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
        val = _numeric_value(node.operand)
        return -val if val is not None else None
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.UAdd):
        return _numeric_value(node.operand)
    return None


def _is_trivial_number(val: float | None) -> bool:
    return val in (0, 1, -1, 0.0, 1.0, -1.0)


def _call_name(node: ast.Call) -> str:
    func = node.func
    parts: list[str] = []
    while isinstance(func, ast.Attribute):
        parts.append(func.attr)
        func = func.value
    if isinstance(func, ast.Name):
        parts.append(func.id)
    return ".".join(reversed(parts))


def _has_raise(stmts: Iterable[ast.stmt]) -> bool:
    for node in stmts:
        for child in ast.walk(node):
            if isinstance(child, ast.Raise):
                return True
    return False


def _has_logging(stmts: Iterable[ast.stmt]) -> bool:
    for node in stmts:
        for child in ast.walk(node):
            if isinstance(child, ast.Call):
                name = _call_name(child).lower()
                if any(tok in name for tok in ("log", "logger", "warn", "error", "exception", "critical", "print", "audit", "telemetry")):
                    return True
    return False


def _is_silent_body(stmts: list[ast.stmt]) -> bool:
    if not stmts:
        return True
    for stmt in stmts:
        if isinstance(stmt, (ast.Pass, ast.Continue, ast.Break)):
            continue
        if isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Constant) and stmt.value.value is Ellipsis:
            continue
        return False
    return True


def _return_in_body(stmts: list[ast.stmt]) -> ast.Return | None:
    for stmt in stmts:
        for child in ast.walk(stmt):
            if isinstance(child, ast.Return):
                return child
    return None


class FileAuditor(ast.NodeVisitor):
    def __init__(self, folder: str, rel_file: str, lines: list[str]) -> None:
        self.folder = folder
        self.rel_file = rel_file
        self.lines = lines
        self.findings: list[Finding] = []
        self._in_constant_scope = True

    def add(self, line: int, severity: str, category: str, rule: str, message: str) -> None:
        self.findings.append(
            Finding(
                folder=self.folder,
                file=self.rel_file,
                line=line,
                severity=severity,
                category=category,
                rule=rule,
                message=message,
                snippet=_get_line(self.lines, line),
            )
        )

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        prev = self._in_constant_scope
        self._in_constant_scope = False
        self.generic_visit(node)
        self._in_constant_scope = prev

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> None:
        prev = self._in_constant_scope
        self._in_constant_scope = False
        self.generic_visit(node)
        self._in_constant_scope = prev

    def visit_ExceptHandler(self, node: ast.ExceptHandler) -> None:
        exc_name = None
        if node.type is None:
            exc_name = "BARE_EXCEPT"
        elif isinstance(node.type, ast.Name):
            exc_name = node.type.id
        elif isinstance(node.type, ast.Tuple):
            names = [e.id for e in node.type.elts if isinstance(e, ast.Name)]
            exc_name = ",".join(names)

        silent = _is_silent_body(node.body)
        reraises = _has_raise(node.body)
        logs = _has_logging(node.body)
        ret_node = _return_in_body(node.body)

        if exc_name == "BARE_EXCEPT":
            self.add(
                node.lineno,
                "CRITICAL",
                "TRY_EXCEPT",
                "bare-except",
                "Bare `except:` captura até KeyboardInterrupt/SystemExit e mascara falhas reais.",
            )
        elif exc_name in {"Exception", "BaseException"}:
            if silent:
                self.add(
                    node.lineno,
                    "CRITICAL",
                    "TRY_EXCEPT",
                    "silent-broad-except",
                    f"`except {exc_name}` silencia a exceção com pass/continue/ellipsis.",
                )
            elif ret_node is not None and not reraises:
                self.add(
                    node.lineno,
                    "HIGH",
                    "TRY_EXCEPT",
                    "fallback-return-in-except",
                    f"`except {exc_name}` retorna fallback em vez de propagar erro do upstream"
                    + ("" if logs else " (sem logging)."),
                )
            elif not reraises and not logs:
                self.add(
                    node.lineno,
                    "HIGH",
                    "TRY_EXCEPT",
                    "unlogged-broad-except",
                    f"`except {exc_name}` engole erro sem logging nem re-raise.",
                )
            else:
                self.add(
                    node.lineno,
                    "MEDIUM",
                    "TRY_EXCEPT",
                    "broad-except",
                    f"`except {exc_name}` amplo; verificar se mascara falhas de upstream real.",
                )
        else:
            if silent:
                self.add(
                    node.lineno,
                    "HIGH",
                    "TRY_EXCEPT",
                    "silent-except",
                    f"`except {exc_name or '...'}` silencia erro sem ação nem logging.",
                )
            elif ret_node is not None and not reraises and not logs:
                self.add(
                    node.lineno,
                    "MEDIUM",
                    "TRY_EXCEPT",
                    "unlogged-fallback-return",
                    f"`except {exc_name or '...'}` retorna fallback sem registrar log.",
                )

        self.generic_visit(node)

    def visit_Raise(self, node: ast.Raise) -> None:
        if node.exc is not None:
            exc_name = ""
            if isinstance(node.exc, ast.Call):
                exc_name = _call_name(node.exc)
            elif isinstance(node.exc, ast.Name):
                exc_name = node.exc.id
            if exc_name == "NotImplementedError":
                self.add(
                    node.lineno,
                    "HIGH",
                    "FALLBACK",
                    "not-implemented",
                    "`NotImplementedError` indica trecho pendente ou stub sem upstream real.",
                )
        self.generic_visit(node)

    def visit_Call(self, node: ast.Call) -> None:
        name = _call_name(node)

        # Random / synthetic value generation
        parts = name.split(".")
        if (len(parts) >= 2 and ".".join(parts[:-1]) in RANDOM_MODULES and parts[-1] in RANDOM_FUNCS) or (
            name in RANDOM_FUNCS and name in {"uniform", "randint", "randrange", "gauss", "normalvariate"}
        ):
            self.add(
                node.lineno,
                "HIGH",
                "MOCK_SIMULATED",
                "random-synthetic-value",
                f"Chamada `{name}(...)` pode estar gerando números simulados em vez de dados reais.",
            )

        # Env / getattr fallback defaults
        if name in {"os.getenv", "os.environ.get"} and len(node.args) >= 2:
            self.add(
                node.lineno,
                "LOW",
                "FALLBACK",
                "env-default-fallback",
                f"`{name}` usa valor padrão embutido; conferir se deve falhar quando variável faltar.",
            )
        elif name == "getattr" and len(node.args) >= 3:
            self.add(
                node.lineno,
                "LOW",
                "FALLBACK",
                "getattr-default-fallback",
                "`getattr(..., default)` usa fallback silencioso para atributo ausente.",
            )

        self.generic_visit(node)

    def visit_Dict(self, node: ast.Dict) -> None:
        if not self._in_constant_scope:
            for k, v in zip(node.keys, node.values):
                if isinstance(k, ast.Constant) and isinstance(k.value, str) and _is_numeric_literal(v):
                    num = _numeric_value(v)
                    if not _is_trivial_number(num) and METRIC_KEY_PATTERN.search(k.value):
                        self.add(
                            v.lineno,
                            "MEDIUM",
                            "MOCK_SIMULATED",
                            "hardcoded-metric-dict",
                            f"Chave de métrica `'{k.value}': {num}` com literal numérico fixo; verificar se deveria vir de upstream real.",
                        )
        self.generic_visit(node)

    def visit_Assign(self, node: ast.Assign) -> None:
        if not self._in_constant_scope and _is_numeric_literal(node.value):
            num = _numeric_value(node.value)
            if not _is_trivial_number(num):
                for target in node.targets:
                    tname = None
                    if isinstance(target, ast.Name):
                        tname = target.id
                    elif isinstance(target, ast.Attribute):
                        tname = target.attr
                    if tname and not tname.isupper() and METRIC_KEY_PATTERN.search(tname):
                        self.add(
                            node.lineno,
                            "MEDIUM",
                            "MOCK_SIMULATED",
                            "hardcoded-metric-assign",
                            f"Atribuição `{tname} = {num}` usa número fixo em variável de métrica/estado.",
                        )
        self.generic_visit(node)

    def visit_Return(self, node: ast.Return) -> None:
        if node.value is not None and _is_numeric_literal(node.value):
            num = _numeric_value(node.value)
            if not _is_trivial_number(num):
                self.add(
                    node.lineno,
                    "MEDIUM",
                    "MOCK_SIMULATED",
                    "hardcoded-numeric-return",
                    f"Retorno direto de literal numérico `{num}`; conferir se é constante legítima ou valor simulado.",
                )
        self.generic_visit(node)


def scan_text_patterns(folder: str, rel_file: str, lines: list[str]) -> list[Finding]:
    findings: list[Finding] = []
    for idx, raw in enumerate(lines, start=1):
        stripped = raw.strip()
        if not stripped:
            continue
        if MOCK_PATTERN.search(stripped):
            findings.append(
                Finding(
                    folder=folder,
                    file=rel_file,
                    line=idx,
                    severity="HIGH",
                    category="MOCK_SIMULATED",
                    rule="mock-keyword",
                    message="Termo associado a mock/simulação/placeholder encontrado no código ou comentário.",
                    snippet=stripped[:160],
                )
            )
        if FALLBACK_PATTERN.search(stripped):
            findings.append(
                Finding(
                    folder=folder,
                    file=rel_file,
                    line=idx,
                    severity="MEDIUM",
                    category="FALLBACK",
                    rule="fallback-keyword",
                    message="Termo associado a fallback/workaround/TODO/FIXME encontrado.",
                    snippet=stripped[:160],
                )
            )
    return findings


def folder_of(root: Path, file_path: Path) -> str:
    rel = file_path.relative_to(root)
    return rel.parts[0] if len(rel.parts) > 1 else "(root)"


def audit_directory(
    root: Path,
    selected_folders: set[str] | None,
    excluded_dirs: set[str],
) -> tuple[list[Finding], dict[str, int]]:
    findings: list[Finding] = []
    files_per_folder: dict[str, int] = Counter()

    for path in sorted(root.rglob("*.py")):
        rel = path.relative_to(root)
        if any(part in excluded_dirs for part in rel.parts):
            continue
        top = folder_of(root, path)
        if selected_folders is not None and top not in selected_folders:
            continue

        files_per_folder[top] += 1
        rel_str = rel.as_posix()
        try:
            source = path.read_text(encoding="utf-8", errors="replace")
        except OSError as exc:
            findings.append(
                Finding(top, rel_str, 1, "CRITICAL", "SYNTAX_ERROR", "read-error", str(exc), "")
            )
            continue

        lines = source.splitlines()
        findings.extend(scan_text_patterns(top, rel_str, lines))

        try:
            tree = ast.parse(source, filename=rel_str)
        except SyntaxError as exc:
            findings.append(
                Finding(
                    folder=top,
                    file=rel_str,
                    line=exc.lineno or 1,
                    severity="CRITICAL",
                    category="SYNTAX_ERROR",
                    rule="syntax-error",
                    message=f"Erro de sintaxe: {exc.msg}",
                    snippet=_get_line(lines, exc.lineno or 1),
                )
            )
            continue

        auditor = FileAuditor(top, rel_str, lines)
        auditor.visit(tree)
        findings.extend(auditor.findings)

    # Deduplicate identical (file, line, rule)
    seen: set[tuple[str, int, str]] = set()
    unique: list[Finding] = []
    for f in findings:
        key = (f.file, f.line, f.rule)
        if key not in seen:
            seen.add(key)
            unique.append(f)

    unique.sort(key=lambda f: (f.folder, SEVERITY_ORDER.get(f.severity, 9), f.file, f.line))
    return unique, dict(files_per_folder)


def write_markdown_report(
    out_path: Path,
    root: Path,
    findings: list[Finding],
    files_per_folder: dict[str, int],
) -> None:
    by_folder: dict[str, list[Finding]] = defaultdict(list)
    for f in findings:
        by_folder[f.folder].append(f)

    sev_counts = Counter(f.severity for f in findings)
    cat_counts = Counter(f.category for f in findings)

    lines: list[str] = [
        f"# Relatório de Auditoria — `{root.as_posix()}`",
        "",
        f"- **Arquivos `.py` analisados:** {sum(files_per_folder.values())}",
        f"- **Total de achados:** {len(findings)}",
        f"- **Por severidade:** CRITICAL={sev_counts['CRITICAL']} | HIGH={sev_counts['HIGH']} | MEDIUM={sev_counts['MEDIUM']} | LOW={sev_counts['LOW']}",
        f"- **Por categoria:** SYNTAX_ERROR={cat_counts['SYNTAX_ERROR']} | TRY_EXCEPT={cat_counts['TRY_EXCEPT']} | FALLBACK={cat_counts['FALLBACK']} | MOCK_SIMULATED={cat_counts['MOCK_SIMULATED']}",
        "",
        "## Resumo por Pasta",
        "",
        "| Pasta | Arquivos | CRITICAL | HIGH | MEDIUM | LOW | Total |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]

    all_folders = sorted(set(files_per_folder.keys()) | set(by_folder.keys()))
    for folder in all_folders:
        flist = by_folder.get(folder, [])
        fc = Counter(f.severity for f in flist)
        lines.append(
            f"| `{folder}` | {files_per_folder.get(folder, 0)} | {fc['CRITICAL']} | {fc['HIGH']} | {fc['MEDIUM']} | {fc['LOW']} | {len(flist)} |"
        )

    lines.append("")
    lines.append("## Achados Detalhados por Pasta")
    lines.append("")

    for folder in all_folders:
        flist = by_folder.get(folder, [])
        if not flist:
            continue
        lines.append(f"### `{folder}` ({len(flist)} achados)")
        lines.append("")
        for f in flist:
            snippet = f.snippet.replace("`", "'")
            lines.append(
                f"- [ ] **[{f.severity}]** `{f.file}:{f.line}` (`{f.category}/{f.rule}`) — {f.message}"
            )
            if snippet:
                lines.append(f"  - Trecho: `{snippet}`")
        lines.append("")

    out_path.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Audita src/omni_coworker buscando erros, try/except, fallbacks e números mockados."
    )
    parser.add_argument(
        "--root",
        default="src/omni_coworker",
        help="Diretório alvo (padrão: src/omni_coworker)",
    )
    parser.add_argument(
        "--folders",
        default="",
        help="Subpastas separadas por vírgula para auditar por etapa (ex: brain,memory,soma). Use '(root)' para arquivos na raiz.",
    )
    parser.add_argument(
        "--include-vendor",
        action="store_true",
        help="Inclui a pasta vendor/ na auditoria (ignorada por padrão).",
    )
    parser.add_argument(
        "--out-md",
        default=DEFAULT_OUT_MD,
        help="Arquivo Markdown de saída (padrão: audit_report.md)",
    )
    parser.add_argument(
        "--out-json",
        default=DEFAULT_OUT_JSON,
        help="Arquivo JSON de saída (padrão: audit_report.json)",
    )
    args = parser.parse_args()

    try:
        out_md = confine_path(args.out_md, default=DEFAULT_OUT_MD)
        out_json = confine_path(args.out_json, default=DEFAULT_OUT_JSON)
    except ValueError as exc:
        print(f"Erro: {exc}", file=sys.stderr)
        return 2

    root = Path(args.root).resolve()
    if not root.exists():
        print(f"Erro: diretório não encontrado: {root}", file=sys.stderr)
        return 1

    selected = {f.strip() for f in args.folders.split(",") if f.strip()} or None
    excluded = {"__pycache__", ".venv", "venv", ".git", "node_modules"}
    if not args.include_vendor:
        excluded.add("vendor")

    findings, files_per_folder = audit_directory(root, selected, excluded)

    write_markdown_report(out_md, root, findings, files_per_folder)
    out_json.write_text(
        json.dumps(
            {
                "root": str(root),
                "files_per_folder": files_per_folder,
                "total_findings": len(findings),
                "findings": [asdict(f) for f in findings],
            },
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    sev_counts = Counter(f.severity for f in findings)
    print(f"Arquivos .py analisados: {sum(files_per_folder.values())}")
    print(
        f"Achados: {len(findings)} "
        f"(CRITICAL={sev_counts['CRITICAL']}, HIGH={sev_counts['HIGH']}, "
        f"MEDIUM={sev_counts['MEDIUM']}, LOW={sev_counts['LOW']})"
    )
    print(f"Relatórios gerados: {out_md} e {out_json}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())