"""Read-only Symbolic Hypergraph Query Engine & CLI (`omni-coworker hypergraph`).

English: Typed, read-only query interface over `data/symbolic_hypergraph.json`,
runtime SQLite bus (`shared_workspace.sqlite`, mode=ro), and live pidfiles/status.
Zero external dependencies (stdlib only). Never mutates runtime state or daemons.

pt-BR: Interface de consulta tipada e somente-leitura sobre `data/symbolic_hypergraph.json`,
barramento SQLite (`shared_workspace.sqlite`, mode=ro) e pidfiles/status em runtime.
Zero dependências externas (apenas stdlib). Nunca altera estado ou daemons.
"""

from __future__ import annotations

import argparse
import json
import logging
import os
import re
import sqlite3
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from omni_coworker.security.paths import open_readonly_sqlite

logger = logging.getLogger(__name__)

from .code_index import search_hypergraph

_TABLE_DB_MAP: dict[str, str] = {
    "events": "shared_workspace.sqlite",
    "missions": "node.db",
    "artifacts": "node.db",
    "trust_scores": "node.db",
    "trust_events": "node.db",
    "quarantine_records": "node.db",
    "circuit_breakers": "node.db",
    "memories": "memtrias.sqlite",
    "probes": "somatic_probes.sqlite",
    "cycles": "integration_loop.sqlite",
    "api_auth_sessions": "api_auth_audit.sqlite",
    "knowledge": "hawking.sqlite",
    "evap_history": "hawking.sqlite",
    "scars": "scars.sqlite",
    "internal_words": "monitor/internal_vocabulary.sqlite",
    "internal_dialogues": "monitor/internal_vocabulary.sqlite",
    "internal_store_meta": "monitor/internal_vocabulary.sqlite",
    "narrative_events": "narrative.sqlite",
    "constitutional_deliberation_certificates": "constitutional_gate.sqlite",
    "constitutional_scars": "constitutional_gate.sqlite",
    "constitutional_holding_chamber": "constitutional_gate.sqlite",
}


class HypergraphIndex:
    """In-memory typed index over `symbolic_hypergraph.json` (read-only)."""

    def __init__(self, path: str | Path | None = None, state_dir: str | Path | None = None) -> None:
        self.state_dir = Path(state_dir or os.getenv("OMNI_STATE_DIR", "data")).resolve()
        self.path = Path(path).resolve() if path else (self.state_dir / "symbolic_hypergraph.json")
        self.raw: dict[str, Any] = {}
        self.by_module: dict[str, dict[str, Any]] = {}
        self.by_route: dict[str, list[dict[str, Any]]] = {}
        self.by_table: dict[str, list[dict[str, Any]]] = {}
        self.by_concept: dict[str, list[dict[str, Any]]] = {}
        self.by_pkg: dict[str, list[dict[str, Any]]] = {}
        if self.path.is_file():
            self.raw = json.loads(self.path.read_text(encoding="utf-8"))
            for he in self.raw.get("hyperedges", []):
                mod = he.get("module", "")
                self.by_module[mod] = he
                self.by_pkg.setdefault(he.get("subpackage", "root"), []).append(he)
                for r in he.get("routes", []):
                    self.by_route.setdefault(r, []).append(he)
                for t in he.get("tables", []):
                    self.by_table.setdefault(t, []).append(he)
                for c in he.get("concepts", []):
                    self.by_concept.setdefault(c, []).append(he)

    def stats(self) -> dict[str, Any]:
        mtime = None
        size = 0
        if self.path.is_file():
            st = self.path.stat()
            size = st.st_size
            mtime = datetime.fromtimestamp(st.st_mtime, tz=UTC).isoformat()
        return {
            "path": str(self.path),
            "exists": self.path.is_file(),
            "version": self.raw.get("version"),
            "size_bytes": size,
            "mtime_utc": mtime,
            "node_count": self.raw.get("node_count", 0),
            "nodes_persisted": len(self.raw.get("nodes", {})),
            "hyperedge_count": self.raw.get("hyperedge_count", 0),
            "subpackages": len(self.by_pkg),
            "unique_routes": len(self.by_route),
            "unique_tables": len(self.by_table),
            "unique_concepts": len(self.by_concept),
            "redactions_total": self.raw.get("redactions_total", 0),
        }

    def modules(self, pkg: str | None = None, concept: str | None = None) -> list[dict[str, Any]]:
        hes = list(self.by_module.values())
        if pkg:
            hes = [h for h in hes if h.get("subpackage") == pkg]
        if concept:
            hes = [h for h in hes if concept in h.get("concepts", [])]
        return [
            {
                "module": h["module"],
                "subpackage": h.get("subpackage"),
                "routes": len(h.get("routes", [])),
                "tables": len(h.get("tables", [])),
                "concepts": h.get("concepts", []),
                "summary": h.get("summary", ""),
            }
            for h in sorted(hes, key=lambda x: x["module"])
        ]

    def module(self, target: str) -> dict[str, Any] | None:
        if target in self.by_module:
            return self.by_module[target]
        for k, v in self.by_module.items():
            if k.endswith(target) or target in k:
                return v
        return None

    def route(self, path_q: str, match_all: bool = False) -> list[dict[str, Any]]:
        hits: list[dict[str, Any]] = []
        for r, hes in sorted(self.by_route.items()):
            matched = (path_q in r) if match_all else (r == path_q or r.endswith(path_q))
            if matched:
                for h in hes:
                    hits.append({"route": r, "module": h["module"], "subpackage": h.get("subpackage")})
        return hits

    _SAFE_TABLE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")

    def table(self, name: str) -> dict[str, Any]:
        owners = [h["module"] for h in self.by_table.get(name, [])]
        db_rel = _TABLE_DB_MAP.get(name)
        db_path = (self.state_dir / db_rel) if db_rel else None
        rows: int | None = None
        exists = bool(db_path and db_path.is_file())
        # Allowlist: only tables present in the hypergraph index may be queried.
        # Table names cannot be bound as SQL parameters, so index membership +
        # an identifier regex are the sanitizer (S8702 SQL injection via
        # LLM-supplied table names).
        if (
            exists
            and db_path is not None
            and name in self.by_table
            and self._SAFE_TABLE.fullmatch(name)
        ):
            try:
                con = open_readonly_sqlite(db_path)
                try:
                    rows = int(con.execute(f'SELECT COUNT(*) FROM "{name}"').fetchone()[0])
                finally:
                    con.close()
            except Exception:  # noqa: BLE001
                rows = None
        return {
            "table": name,
            "owners": owners,
            "db_file": str(db_path) if db_path else None,
            "db_exists": exists,
            "row_count": rows,
        }

    def concept(self, name: str) -> dict[str, Any]:
        hes = self.by_concept.get(name, [])
        return {
            "concept": name,
            "available_concepts": sorted(self.by_concept.keys()),
            "module_count": len(hes),
            "modules": sorted(h["module"] for h in hes),
        }

    def neighbors(self, target: str) -> dict[str, Any] | None:
        he = self.module(target)
        if not he:
            return None
        mod_path = he["module"]
        mod_dotted = "omni_coworker." + str(Path(mod_path).with_suffix("")).replace("/", ".")
        out_imports = list(he.get("imports") or [m.removeprefix("import:") for m in he.get("members", []) if m.startswith("import:")])
        in_importers: list[str] = []
        stem = Path(mod_path).stem
        for other_mod, ohe in self.by_module.items():
            if other_mod == mod_path:
                continue
            o_imps = ohe.get("imports") or [m.removeprefix("import:") for m in ohe.get("members", []) if m.startswith("import:")]
            if any(imp == mod_dotted or imp.endswith(f".{stem}") or imp == stem for imp in o_imps):
                in_importers.append(other_mod)
        return {
            "module": mod_path,
            "dotted": mod_dotted,
            "imports_out": sorted(set(out_imports)),
            "imported_by": sorted(set(in_importers)),
        }

    def bus(self, topic: str | None = None, limit: int = 5, list_topics: bool = False) -> dict[str, Any]:
        db_path = self.state_dir / "shared_workspace.sqlite"
        if not db_path.is_file():
            return {"db_exists": False, "path": str(db_path)}
        con = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
        try:
            if list_topics or not topic:
                rows = con.execute(
                    "SELECT topic, COUNT(*) AS cnt, MAX(ts) AS last_ts FROM events GROUP BY topic ORDER BY cnt DESC LIMIT ?",
                    (max(1, limit if not list_topics else 100),),
                ).fetchall()
                return {
                    "db_path": str(db_path),
                    "topics": [{"topic": r[0], "count": r[1], "last_ts": r[2]} for r in rows],
                }
            rows = con.execute(
                "SELECT ts, topic, payload_json FROM events WHERE topic = ? ORDER BY ts DESC LIMIT ?",
                (topic, max(1, limit)),
            ).fetchall()
            events = []
            for ts, t, pj in rows:
                try:
                    parsed = json.loads(pj) if pj else None
                except Exception:  # noqa: BLE001
                    parsed = pj
                events.append({"ts": ts, "topic": t, "payload": parsed})
            return {"db_path": str(db_path), "topic": topic, "events": events}
        finally:
            con.close()

    def service(self, live: bool = False, repo_root: Path | None = None) -> dict[str, Any]:
        root = repo_root or Path.cwd()
        rc = root / "runtime_config"
        pids_dir = rc / "pids"
        out: dict[str, Any] = {"runtime_config_dir": str(rc), "services": []}
        if pids_dir.is_dir():
            for pf in sorted(pids_dir.glob("*.pid")):
                pid_txt = pf.read_text(encoding="utf-8", errors="ignore").strip()
                alive = False
                if live and pid_txt.isdigit():
                    try:
                        os.kill(int(pid_txt), 0)
                        alive = True
                    except OSError:
                        alive = False
                out["services"].append({"name": pf.stem, "pid": int(pid_txt) if pid_txt.isdigit() else pid_txt, **({"alive": alive} if live else {})})
        if live:
            for fname in ("supervisor_status.json", "hw_profile.json"):
                fp = rc / fname
                if fp.is_file():
                    try:
                        out[fname.removesuffix(".json")] = json.loads(fp.read_text(encoding="utf-8"))
                    except (json.JSONDecodeError, OSError, UnicodeDecodeError) as exc:
                        logger.warning("falha ao ler %s: %s", fp, exc)
        return out

    def search(self, query: str, k: int = 6) -> list[dict[str, Any]]:
        return search_hypergraph(query, hypergraph_path=self.path, k=k)


def _render_md(data: Any) -> str:
    if isinstance(data, dict):
        lines = []
        for k, v in data.items():
            if isinstance(v, (dict, list)):
                lines.append(f"- **{k}**: `{json.dumps(v, ensure_ascii=False)[:240]}`")
            else:
                lines.append(f"- **{k}**: `{v}`")
        return "\n".join(lines)
    if isinstance(data, list):
        return "\n".join(f"- `{json.dumps(x, ensure_ascii=False)[:240]}`" for x in data)
    return str(data)


def run_hypergraph_cli(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="omni-coworker hypergraph")
    parser.add_argument("--path", default=None, help="Path to symbolic_hypergraph.json")
    parser.add_argument("--format", dest="fmt", choices=["json", "md"], default="json")
    sub = parser.add_subparsers(dest="hg_cmd")

    sub.add_parser("stats", help="Hypergraph counts and freshness")

    p_mods = sub.add_parser("modules", help="List modules optionally filtered by pkg/concept")
    p_mods.add_argument("--pkg", default=None)
    p_mods.add_argument("--concept", default=None)

    p_mod = sub.add_parser("module", help="Show full hyperedge for a module")
    p_mod.add_argument("target")

    p_rt = sub.add_parser("route", help="Resolve FastAPI route path to owning module(s)")
    p_rt.add_argument("route_path")
    p_rt.add_argument("--all", dest="match_all", action="store_true")

    p_tbl = sub.add_parser("table", help="Show owning module, SQLite DB file and read-only row count")
    p_tbl.add_argument("table_name")

    p_con = sub.add_parser("concept", help="List modules tagged with a concept")
    p_con.add_argument("concept_name")

    p_nb = sub.add_parser("neighbors", help="Show outgoing imports and incoming importers")
    p_nb.add_argument("target")

    p_bus = sub.add_parser("bus", help="Read shared_workspace.sqlite bus (mode=ro)")
    p_bus.add_argument("topic", nargs="?", default=None)
    p_bus.add_argument("-n", "--limit", type=int, default=5)
    p_bus.add_argument("--topics", action="store_true")

    p_svc = sub.add_parser("service", help="Show runtime daemons/pidfiles")
    p_svc.add_argument("--live", action="store_true")

    p_srch = sub.add_parser("search", help="Keyword search over hyperedges")
    p_srch.add_argument("query")
    p_srch.add_argument("-k", type=int, default=6)

    args = parser.parse_args(argv)
    if not args.hg_cmd:
        parser.print_help()
        return 2

    idx = HypergraphIndex(path=args.path)
    result: Any
    rc = 0
    if args.hg_cmd == "stats":
        result = idx.stats()
    elif args.hg_cmd == "modules":
        result = idx.modules(pkg=args.pkg, concept=args.concept)
    elif args.hg_cmd == "module":
        result = idx.module(args.target)
        if result is None:
            result = {"error": f"module not found: {args.target}"}
            rc = 1
    elif args.hg_cmd == "route":
        result = idx.route(args.route_path, match_all=args.match_all)
        if not result:
            rc = 1
    elif args.hg_cmd == "table":
        result = idx.table(args.table_name)
        if not result["owners"] and not result["db_exists"]:
            rc = 1
    elif args.hg_cmd == "concept":
        result = idx.concept(args.concept_name)
        if result["module_count"] == 0:
            rc = 1
    elif args.hg_cmd == "neighbors":
        result = idx.neighbors(args.target)
        if result is None:
            result = {"error": f"module not found: {args.target}"}
            rc = 1
    elif args.hg_cmd == "bus":
        result = idx.bus(topic=args.topic, limit=args.limit, list_topics=args.topics)
    elif args.hg_cmd == "service":
        result = idx.service(live=args.live)
    elif args.hg_cmd == "search":
        result = idx.search(args.query, k=args.k)
    else:
        return 2

    if args.fmt == "md":
        print(_render_md(result))
    else:
        print(json.dumps(result, indent=2, ensure_ascii=False, default=str))
    return rc
