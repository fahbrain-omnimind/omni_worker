"""Vectorized code index (dual embedding: 384D fast + 768D precision).

English: Chunks repository code/docs into embeddable units (module,
function/class source, doc sections, shell blocks), embeds with a fast
model (all-MiniLM-L6-v2, 384D) and a precision model
(tardellirs/colibri-embed-ptbr, 768D, prompt "task: code retrieval"),
persists parquet + optional faiss indexes and fuses both rankings with
Reciprocal Rank Fusion. Secret-looking paths are excluded and every
chunk passes through token redaction before embedding.

pt-BR: Fati o repositório em unidades embutíveis (módulo, código de
função/classe, seções de docs, blocos shell), vetoriza com modelo rápido
(all-MiniLM-L6-v2, 384D) e modelo de precisão (colibri-embed-ptbr, 768D,
prompt "task: code retrieval"), persiste parquet + índices faiss e funde
os rankings por RRF. Paths com cara de segredo são excluídos e todo chunk
passa por redação de tokens antes do embedding.
"""

from __future__ import annotations

import ast
import hashlib
import json
import logging
import os
import re
import warnings
from datetime import UTC, datetime
from pathlib import Path

logger = logging.getLogger(__name__)

_SECRET_PATTERNS = [
    re.compile(r"(ghp|gho|ghu|ghs|github_pat)_[A-Za-z0-9_]{20,}"),
    re.compile(r"glpat-[A-Za-z0-9_\-]{16,}"),
    re.compile(r"hf_[A-Za-z0-9]{20,}"),
    re.compile(r"sk-[A-Za-z0-9]{20,}"),
    re.compile(r"AIza[0-9A-Za-z_-]{20,}"),
    re.compile(r"-----BEGIN (RSA|OPENSSH|EC|PRIVATE) KEY-----"),
    re.compile(r"HF_TOKEN\s*[=:]\s*\S+"),
    re.compile(
        r"(api[_-]?key|secret|password|token)\s*[=:]\s*[\"'][A-Za-z0-9_\-]{12,}[\"']",
        re.IGNORECASE,
    ),
    re.compile(r"AKIA[0-9A-Z]{16}"),
]

_CONCEPT_KEYWORDS = {
    "dodecatiad": ("dodecatíade", "dodecatiad", "d12", "poincaré", "mobius"),
    "quadrupla_federativa": ("phi", "psi", "sigma", "epsilon", "borromean", "quádrupla"),
    "markov_blanket": ("markov blanket", "blanket", "fep", "free energy", "pyphi"),
    "memtrias_recalcado": ("memtrias", "recalcado", "provenance", "minja", "acervo"),
    "affect_care": ("affect_tracer", "flattery", "passion", "care", "cvv", "caps"),
    "mps_spectral": ("mps", "ipr", "eff_rank", "spectral", "bond_dim", "entanglement"),
    "dual_brain_swap": ("analyst", "executor", "peer-swap", "unload", "reload", "vram"),
    "governance_witness": ("witness", "constitutional", "circuit_breaker", "quarantine", "scar"),
}


def redact_token_patterns(text: str) -> tuple[str, int]:
    """Redact sensitive token-like patterns before indexing or embedding.

    English: Returns (sanitized_text, redaction_count).
    pt-BR: Retorna (texto_sanitizado, contagem_de_redações).
    """
    if not text:
        return "", 0
    redactions = 0
    out = text
    for pat in _SECRET_PATTERNS:
        out, n = pat.subn("<REDACTED_SECRET>", out)
        redactions += n
    return out, redactions


# Backwards-compatible alias for existing imports
sanitize_secret_text = redact_token_patterns

_MODELS: dict[str, object] = {}
_INDEX = None
_PRECISION_INDEX = None
_PRECISION_ROWS = None
_ROWS: list[dict] = []
_LOADED_DIR: tuple[Path, float] | None = None

MODEL_ID = os.getenv(
    "OMNI_CODE_INDEX_FAST_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
PRECISION_MODEL_ID = os.getenv(
    "OMNI_CODE_INDEX_PRECISION_MODEL", "tardellirs/colibri-embed-ptbr")
PRECISION_ENABLED = os.getenv(
    "OMNI_CODE_INDEX_DUAL", "1").lower() not in ("0", "false", "off")

_SKIP_DIRS = {
    ".git", ".venv", "venv", "node_modules", "__pycache__", "vendor",
    "data", "staging", "logs", "runtime_config", "omni_code_index",
    ".kernel_target", ".kilo", ".kilocode", "state", "build", "dist",
    "site-packages", ".cache", ".mypy_cache", ".ruff_cache", ".pytest_cache",
}
_INDEX_SUFFIXES = (".py", ".md", ".sh")
_SECRET_NAME_TOKENS = (
    "token", "secret", "credential", "password", "passwd",
    "id_rsa", "id_ed25519", "api_key", "apikey",
)
_SECRET_SUFFIXES = (".env", ".pem", ".key", ".p12", ".pfx", ".jks", ".keystore")
_MAX_FILE_BYTES = 512_000
_MAX_CHUNK_CHARS = 2000
_MAX_CHUNKS_PER_FILE = 80
_MAX_DOC_CHUNKS_PER_FILE = 8
_PRECISION_TEXT_LIMIT = 700


def _get_model(model_id: str | None = None):
    """Lazy sentence-transformers singleton per model id (CPU by default)."""
    mid = model_id or MODEL_ID
    if mid not in _MODELS:
        from sentence_transformers import SentenceTransformer

        _MODELS[mid] = SentenceTransformer(
            mid, device=os.getenv("OMNI_EMBED_DEVICE", "cpu"))
    return _MODELS[mid]


def _is_secret_path(path: Path) -> bool:
    """True for files that must never enter the index (env/keys/credentials)."""
    name = path.name.lower()
    if name == ".env" or name.startswith(".env."):
        return True
    if any(tok in name for tok in _SECRET_NAME_TOKENS):
        return True
    return name.endswith(_SECRET_SUFFIXES)


def _collect_files(root: Path) -> list[Path]:
    files: list[Path] = []
    for p in sorted(root.rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(root)
        if any(part in _SKIP_DIRS or part.startswith(".")
               for part in rel.parts[:-1]):
            continue
        if p.suffix.lower() not in _INDEX_SUFFIXES or _is_secret_path(p):
            continue
        try:
            if p.stat().st_size > _MAX_FILE_BYTES:
                continue
        except OSError:
            continue
        files.append(p)
    return files


def _clip(text: str, limit: int = _MAX_CHUNK_CHARS) -> str:
    return (text or "").strip()[:limit]


def _split_long(text: str, limit: int = 1800) -> list[str]:
    parts: list[str] = []
    buf: list[str] = []
    size = 0
    for para in re.split(r"\n\s*\n", text):
        para = para.strip()
        if not para:
            continue
        if size + len(para) > limit and buf:
            parts.append("\n\n".join(buf))
            buf, size = [], 0
        if len(para) > limit:
            for i in range(0, len(para), limit):
                parts.append(para[i:i + limit])
            continue
        buf.append(para)
        size += len(para) + 2
    if buf:
        parts.append("\n\n".join(buf))
    return parts


def _chunk_python(path: Path, root: Path) -> list[dict]:
    rel = str(path.relative_to(root))
    try:
        raw = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return []
    sanitized, _ = redact_token_patterns(raw)
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", SyntaxWarning)
            tree = ast.parse(sanitized)
    except SyntaxError:
        return [{"path": rel, "kind": "file", "name": path.stem,
                 "text": _clip(sanitized)}] if sanitized.strip() else []

    chunks: list[dict] = []
    header = [f"{path.stem} — {rel}"]
    doc = ast.get_docstring(tree)
    if doc:
        header.append(doc[:700])
    for node in tree.body:
        if isinstance(node, (ast.Import, ast.ImportFrom,
                             ast.Assign, ast.AnnAssign)):
            seg = ast.get_source_segment(sanitized, node)
            if seg and sum(len(x) for x in header) < 1400:
                header.append(seg[:300])
    chunks.append({"path": rel, "kind": "module", "name": path.stem,
                   "text": _clip("\n".join(header), 1500)})

    for node in tree.body:
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef,
                                 ast.ClassDef)):
            continue
        seg = ast.get_source_segment(sanitized, node) or (
            ast.get_docstring(node) or "")
        kind = "class" if isinstance(node, ast.ClassDef) else "function"
        text = f"{kind} {node.name} in {rel}\n{seg}"
        chunks.append({"path": rel, "kind": kind, "name": node.name,
                       "text": _clip(text)})
        if len(chunks) >= _MAX_CHUNKS_PER_FILE:
            break
    return chunks


def _chunk_markdown(path: Path, root: Path) -> list[dict]:
    rel = str(path.relative_to(root))
    try:
        raw = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return []
    text, _ = redact_token_patterns(raw)
    chunks: list[dict] = []
    for section in re.split(r"(?m)^(?=#{1,3} )", text):
        section = section.strip()
        if not section:
            continue
        first = section.splitlines()[0].lstrip("# ").strip()
        name = (first or path.stem)[:80]
        for part in _split_long(section, 1800):
            clean, _ = redact_token_patterns(part)
            chunks.append({"path": rel, "kind": "doc", "name": name,
                           "text": _clip(clean, 1800)})
            if len(chunks) >= _MAX_DOC_CHUNKS_PER_FILE:
                return chunks
    return chunks


def _chunk_shell(path: Path, root: Path) -> list[dict]:
    rel = str(path.relative_to(root))
    try:
        raw = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return []
    text, _ = redact_token_patterns(raw)
    return [{"path": rel, "kind": "script", "name": path.stem,
             "text": _clip(part, 1800)}
            for part in _split_long(text, 1800)]


def _chunk_file(path: Path, root: Path) -> list[dict]:
    """Dispatch by extension: real code bodies, docs sections, shell blocks."""
    suffix = path.suffix.lower()
    if suffix == ".py":
        return _chunk_python(path, root)
    if suffix == ".md":
        return _chunk_markdown(path, root)
    if suffix == ".sh":
        return _chunk_shell(path, root)
    return []


def _sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _read_manifest(out_dir: Path) -> dict:
    try:
        return json.loads(
            (out_dir / "manifest.json").read_text(encoding="utf-8"))  # NOSONAR - index/cache manifest (build_index output), read-only; no user traversal sink
    except Exception:  # noqa: BLE001
        return {}


def _old_cache(out_dir: Path, model_key: str, expected_model: str,
               emb_name: str, text_limit: int | None = None
               ) -> tuple[list[str], list]:
    import numpy as np
    import pandas as pd

    mani = _read_manifest(out_dir)
    if mani.get(model_key) != expected_model:
        return [], []
    try:
        old_df = pd.read_parquet(out_dir / "chunks.parquet")
        old_embs = np.load(out_dir / emb_name)
    except Exception:  # noqa: BLE001
        return [], []
    if len(old_df) != len(old_embs):
        return [], []
    texts = [str(t)[:text_limit] if text_limit else str(t)
             for t in old_df["text"]]
    return [_sha(t) for t in texts], list(old_embs)


def _embed(rows: list[dict], model, old_hashes: list[str], old_vecs: list,
           prompt_name: str | None, text_limit: int | None = None) -> tuple:
    import numpy as np

    texts = [(r["text"][:text_limit] if text_limit else r["text"])
             for r in rows]
    hashes = [_sha(t) for t in texts]
    cache = {h: v for h, v in zip(old_hashes, old_vecs)}
    missing = [i for i, h in enumerate(hashes) if h not in cache]
    dim = 0
    if missing:
        new_texts = [texts[i] for i in missing]
        try:
            encoded = model.encode(new_texts, normalize_embeddings=True,
                                   prompt_name=prompt_name, batch_size=32)
        except (TypeError, ValueError):
            encoded = model.encode(new_texts, normalize_embeddings=True,
                                   batch_size=32)
        encoded = np.asarray(encoded, dtype="float32")
        dim = int(encoded.shape[1])
        for j, orig in enumerate(missing):
            cache[hashes[orig]] = encoded[j]
    elif old_vecs:
        dim = int(old_vecs[0].shape[0])
    if not dim:
        raise RuntimeError("embedding dimension unavailable")
    embs = np.empty((len(rows), dim), dtype="float32")
    for i, h in enumerate(hashes):
        embs[i] = cache[h]
    return embs, dim, len(rows) - len(missing), len(missing)


def _persist_index(embs, out_dir: Path, faiss_name: str, npy_name: str) -> bool:
    import numpy as np

    np.save(out_dir / npy_name, embs)
    try:
        import faiss

        index = faiss.IndexFlatIP(embs.shape[1])
        index.add(embs)
        faiss.write_index(index, str(out_dir / faiss_name))
        return True
    except Exception:  # noqa: BLE001
        return False


def build_index(root: str | Path, out_dir: str | Path) -> dict:
    """Embed repository code/docs with fast + precision models and persist.

    English: Writes chunks.parquet, embeddings.npy + code_index.faiss
    (fast) and embeddings_precision.npy + code_index_precision.faiss
    (precision, when available) and manifest.json under out_dir.
    pt-BR: Escreve chunks.parquet, índices rápido e preciso (quando
    disponível) e manifest.json em out_dir.
    """
    import pandas as pd

    root = Path(root)
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    files = _collect_files(root)
    rows: list[dict] = []
    for f in files:
        rows.extend(_chunk_file(f, root))
    if not rows:
        return {"chunks": 0, "files": 0}

    old_fast_h, old_fast_v = _old_cache(
        out_dir, "model", MODEL_ID, "embeddings.npy")
    fast_embs, fast_dim, fast_hits, fast_misses = _embed(
        rows, _get_model(MODEL_ID), old_fast_h, old_fast_v, None)
    fast_faiss = _persist_index(
        fast_embs, out_dir, "code_index.faiss", "embeddings.npy")

    precision_dim = None
    precision_faiss = False
    precision_chunks = 0
    prec_hits = prec_misses = 0
    precision_rows = [i for i, r in enumerate(rows) if r["kind"] != "doc"]
    if PRECISION_ENABLED and PRECISION_MODEL_ID and precision_rows:
        try:
            import numpy as np

            prec_rows = [rows[i] for i in precision_rows]
            old_p_h, old_p_v = _old_cache(
                out_dir, "precision_model", PRECISION_MODEL_ID,
                "embeddings_precision.npy",
                text_limit=_PRECISION_TEXT_LIMIT)
            prec_embs, precision_dim, prec_hits, prec_misses = _embed(
                prec_rows, _get_model(PRECISION_MODEL_ID), old_p_h, old_p_v,
                "document", text_limit=_PRECISION_TEXT_LIMIT)
            precision_faiss = _persist_index(
                prec_embs, out_dir, "code_index_precision.faiss",
                "embeddings_precision.npy")
            np.save(out_dir / "precision_row_indices.npy",
                    np.asarray(precision_rows, dtype="int64"))
            precision_chunks = len(prec_rows)
        except Exception as exc:  # noqa: BLE001
            logger.warning("precision index disabled (%s): %s",
                           PRECISION_MODEL_ID, exc)
            precision_dim = None
            precision_chunks = 0
            for name in ("embeddings_precision.npy",
                         "code_index_precision.faiss",
                         "precision_row_indices.npy"):
                try:
                    (out_dir / name).unlink()
                except OSError:
                    pass

    df = pd.DataFrame(
        [{k: r[k] for k in ("path", "kind", "name", "text")} for r in rows])
    df.to_parquet(out_dir / "chunks.parquet", index=False)

    manifest = {
        "model": MODEL_ID,
        "chunks": len(rows),
        "files": len(files),
        "dim": int(fast_dim),
        "faiss": fast_faiss,
        "incremental_hits": fast_hits,
        "incremental_misses": fast_misses,
        "precision_model": PRECISION_MODEL_ID if precision_dim else None,
        "precision_dim": int(precision_dim) if precision_dim else None,
        "precision_faiss": precision_faiss,
        "precision_chunks": precision_chunks,
        "precision_text_limit": _PRECISION_TEXT_LIMIT,
        "precision_rows": "precision_row_indices.npy",
        "precision_incremental_hits": prec_hits,
        "precision_incremental_misses": prec_misses,
        "root": str(root),
        "excluded": "secret paths + " + ", ".join(sorted(_SKIP_DIRS)),
        "built_utc": datetime.now(UTC).isoformat(),
    }
    (out_dir / "manifest.json").write_text(
        json.dumps(manifest, indent=2), encoding="utf-8")
    global _INDEX, _PRECISION_INDEX, _PRECISION_ROWS, _LOADED_DIR
    _INDEX, _PRECISION_INDEX, _PRECISION_ROWS, _LOADED_DIR = None, None, None, None
    return manifest


def _load(out_dir: str | Path) -> bool:
    """Load fast + precision indexes into memory (cached per parquet mtime)."""
    global _INDEX, _PRECISION_INDEX, _PRECISION_ROWS, _ROWS, _LOADED_DIR
    import numpy as np
    import pandas as pd

    out_dir = Path(out_dir)
    parquet = out_dir / "chunks.parquet"
    try:
        stamp = (out_dir, parquet.stat().st_mtime)
    except OSError:
        return False
    if _INDEX is not None and _LOADED_DIR == stamp:
        return True
    _ROWS = pd.read_parquet(parquet).to_dict("records")
    try:
        import faiss

        _INDEX = ("faiss", faiss.read_index(
            str(out_dir / "code_index.faiss")))
    except Exception:  # noqa: BLE001
        if not (out_dir / "embeddings.npy").exists():
            _INDEX = None
            return False
        _INDEX = ("numpy", np.load(out_dir / "embeddings.npy"))

    _PRECISION_INDEX = None
    _PRECISION_ROWS = None
    if _read_manifest(out_dir).get("precision_model"):
        try:
            rows_idx = np.load(out_dir / "precision_row_indices.npy")
        except Exception:  # noqa: BLE001
            rows_idx = None
        if rows_idx is not None:
            try:
                import faiss

                prec = faiss.read_index(
                    str(out_dir / "code_index_precision.faiss"))
                if prec.ntotal == len(rows_idx):
                    _PRECISION_INDEX = ("faiss", prec)
                    _PRECISION_ROWS = rows_idx
            except Exception:  # noqa: BLE001
                prec_npy = out_dir / "embeddings_precision.npy"
                if prec_npy.exists():
                    embs = np.load(prec_npy)
                    if len(embs) == len(rows_idx):
                        _PRECISION_INDEX = ("numpy", embs)
                        _PRECISION_ROWS = rows_idx
    _LOADED_DIR = stamp
    return True


def _encode_query(model, query: str, prompt_name: str | None):
    try:
        return model.encode([query], normalize_embeddings=True,
                            prompt_name=prompt_name).astype("float32")
    except (TypeError, ValueError):
        return model.encode([query], normalize_embeddings=True).astype("float32")


def _top_pairs(store, query_vec, k: int) -> list[tuple[int, float]]:
    import numpy as np

    kind, data = store
    if kind == "faiss":
        scores, idx = data.search(query_vec, k)
        return [(int(i), float(s)) for i, s in zip(idx[0], scores[0])]
    sims = data @ query_vec[0]
    top = np.argsort(-sims)[:k]
    return [(int(i), float(sims[i])) for i in top]


def search(query: str, out_dir: str | Path, k: int = 5) -> list[dict]:
    """Hybrid semantic search (fast 384D + precision 768D via RRF).

    Returns top-k chunks with path/name/score (best cosine observed) and
    an `rrf` fusion score. Falls back to fast-only when the precision
    index is unavailable.
    """
    if not _load(out_dir):
        return []
    candidates = max(k * 3, k)
    fast_pairs = _top_pairs(
        _INDEX, _encode_query(_get_model(MODEL_ID), query, None), candidates)
    fused: dict[int, float] = {}
    best: dict[int, float] = {}
    for rank, (i, s) in enumerate(fast_pairs):
        fused[i] = 1.0 / (60 + rank + 1)
        best[i] = max(best.get(i, -1.0), s)
    if _PRECISION_INDEX is not None:
        try:
            prec_q = _encode_query(
                _get_model(PRECISION_MODEL_ID), query, "query")
            for rank, (i, s) in enumerate(
                    _top_pairs(_PRECISION_INDEX, prec_q, candidates)):
                row_i = (int(_PRECISION_ROWS[i])
                         if _PRECISION_ROWS is not None else int(i))
                fused[row_i] = fused.get(row_i, 0.0) + 1.0 / (60 + rank + 1)
                best[row_i] = max(best.get(row_i, -1.0), s)
        except Exception as exc:  # noqa: BLE001
            logger.debug("precision search skipped: %s", exc)

    order = sorted(fused, key=lambda i: (-fused[i], -best.get(i, 0.0)))
    return [
        {**_ROWS[i],
         "score": round(float(best.get(i, 0.0)), 4),
         "rrf": round(float(fused[i]), 6)}
        for i in order
        if 0 <= int(i) < len(_ROWS)
    ][:k]


def index_dir() -> str:
    """Default index directory (env-overridable).

    Returns the repo-root ``omni_code_index/`` (gitignored build target)
    when ``OMNI_CODE_INDEX_DIR`` is absent, keeping the index persistent
    instead of using a predictable /tmp path.
    """
    env = os.getenv("OMNI_CODE_INDEX_DIR")
    if env:
        return env
    repo_dir = Path(__file__).resolve().parents[3] / "omni_code_index"
    if (repo_dir / "chunks.parquet").exists():
        return str(repo_dir)
    # Persist the build target in the gitignored repo dir instead of /tmp.
    return str(repo_dir)


def build_symbolic_hypergraph(
    root: str | Path,
    out_path: str | Path | None = None,
) -> dict:
    """Build a sanitary symbolic hypergraph of the repository codebase.

    English: Extracts modules, classes, functions, internal imports,
    SQLite tables, FastAPI routes, and theoretical concepts into multi-way
    hyperedges so the system can traverse its own symbolic architecture.
    All strings pass through `sanitize_secret_text`.
    pt-BR: Extrai módulos, classes, funções, imports internos, tabelas
    SQLite, rotas FastAPI e conceitos teóricos em hiperarestas para que o
    sistema navegue topologicamente seu próprio corpo simbólico.
    """
    root = Path(root).resolve()
    if out_path is None:
        # Resolve the state dir from env to an absolute path before joining.
        # This closes CodeQL CWE-22: uncontrolled data used in path expression —
        # the env var is resolved and the final path is kept as a concrete
        # absolute path rather than an unvalidated concatenation.
        _state_dir = Path(os.getenv("OMNI_STATE_DIR", "data")).resolve()
        out_path = _state_dir / "symbolic_hypergraph.json"
    out_path = Path(out_path).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)

    nodes: dict[str, dict] = {}
    hyperedges: list[dict] = []
    redactions_total = 0

    for py in sorted(root.rglob("*.py")):
        if "__pycache__" in py.parts:
            continue
        rel = str(py.relative_to(root))
        try:
            raw_src = py.read_text(encoding="utf-8", errors="replace")
            src, n_red = redact_token_patterns(raw_src)
            redactions_total += n_red
            tree = ast.parse(src)
        except Exception:  # noqa: BLE001, S112
            continue

        mod_id = f"mod:{rel}"
        subpkg = rel.split("/")[0] if "/" in rel else "root"
        doc = (ast.get_docstring(tree) or "").strip()
        doc_short, _ = redact_token_patterns(" ".join(doc.split())[:240])
        nodes[mod_id] = {
            "id": mod_id,
            "kind": "module",
            "subpackage": subpkg,
            "path": rel,
            "summary": doc_short,
        }

        defs: list[str] = []
        imports: list[str] = []
        routes: list[str] = []
        tables: list[str] = []
        concepts: list[str] = []

        lower_src = src.lower()
        for cname, kw_tuple in _CONCEPT_KEYWORDS.items():
            if any(kw in lower_src for kw in kw_tuple):
                cid = f"concept:{cname}"
                nodes.setdefault(cid, {"id": cid, "kind": "concept", "name": cname})
                concepts.append(cid)

        for tbl_match in re.findall(r"CREATE TABLE IF NOT EXISTS\s+([a-zA-Z0-9_]+)", src, re.IGNORECASE):
            tid = f"table:{tbl_match}"
            nodes.setdefault(tid, {"id": tid, "kind": "sqlite_table", "name": tbl_match})
            if tid not in tables:
                tables.append(tid)

        router_prefixes: dict[str, str] = {}
        for var_name, pfx in re.findall(
            r"([a-zA-Z_][a-zA-Z0-9_]*)\s*=\s*APIRouter\([^)]*prefix\s*=\s*[\"']([^\"']+)[\"']",
            src,
        ):
            router_prefixes[var_name] = pfx.rstrip("/")

        for var_name, route_match in re.findall(
            r"@(\w+)\.(?:get|post|put|delete|patch|websocket)\(\s*[\"']([^\"']+)[\"']",
            src,
        ):
            pfx = router_prefixes.get(var_name, "")
            if pfx and not route_match.startswith(pfx):
                full_route = f"{pfx}{route_match}" if route_match.startswith("/") else f"{pfx}/{route_match}"
            else:
                full_route = route_match
            rid = f"route:{full_route}"
            nodes.setdefault(rid, {"id": rid, "kind": "endpoint", "path": full_route, "module": rel})
            if rid not in routes:
                routes.append(rid)

        rel_parts = list(Path(rel).with_suffix("").parts)
        pkg_parts = rel_parts[:-1]

        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                kind = "class" if isinstance(node, ast.ClassDef) else "function"
                did = f"{kind}:{rel}:{node.name}"
                if len(defs) < 40:
                    defs.append(did)
                    nodes.setdefault(did, {"id": did, "kind": kind, "name": node.name, "module": rel})
            elif isinstance(node, ast.ImportFrom):
                resolved_mod: str | None = None
                if node.level and node.level > 0:
                    up = max(0, node.level - 1)
                    base = pkg_parts[: len(pkg_parts) - up] if up <= len(pkg_parts) else []
                    tail = [node.module] if node.module else []
                    resolved_mod = ".".join(["omni_coworker", *base, *tail])
                elif node.module and "omni_coworker" in node.module:
                    resolved_mod = node.module
                if resolved_mod:
                    imp = f"import:{resolved_mod}"
                    if imp not in imports and len(imports) < 20:
                        imports.append(imp)
                        nodes.setdefault(imp, {"id": imp, "kind": "import", "target": resolved_mod})

        members = [mod_id, *defs, *imports, *tables, *routes, *concepts]
        if len(members) > 1:
            hyperedges.append(
                {
                    "id": f"he:{rel}",
                    "subpackage": subpkg,
                    "module": rel,
                    "members": members,
                    "defs": defs,
                    "imports": [i.removeprefix("import:") for i in imports],
                    "concepts": [c.removeprefix("concept:") for c in concepts],
                    "tables": [t.removeprefix("table:") for t in tables],
                    "routes": [r.removeprefix("route:") for r in routes],
                    "summary": doc_short,
                }
            )

    graph = {
        "version": "1.1",
        "node_count": len(nodes),
        "hyperedge_count": len(hyperedges),
        "redactions_total": redactions_total,
        "concepts": sorted(
            [n["name"] for n in nodes.values() if n.get("kind") == "concept"]
        ),
        "tables": sorted(
            [n["name"] for n in nodes.values() if n.get("kind") == "sqlite_table"]
        ),
        "routes": sorted(
            [n["path"] for n in nodes.values() if n.get("kind") == "endpoint"]
        ),
        "nodes": nodes,
        "hyperedges": hyperedges,
    }
    # Restrict permissions (0o600: read/write by owner only) to prevent
    # clear-text sensitive exposure (closes CodeQL alert #13 / CWE-312).
    payload_str = json.dumps(graph, indent=2, ensure_ascii=False)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(str(out_path), os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with open(fd, "w", encoding="utf-8") as f:
        f.write(payload_str)
    try:
        os.chmod(out_path, 0o600)
    except Exception:  # noqa: BLE001, S110
        pass
    return graph


def search_hypergraph(
    query: str,
    hypergraph_path: str | Path | None = None,
    k: int = 4,
) -> list[dict]:
    """Retrieve the top-k symbolic hyperedges matching a task or difficulty query."""
    if hypergraph_path is None:
        hypergraph_path = Path(os.getenv("OMNI_STATE_DIR", "data")) / "symbolic_hypergraph.json"
    p = Path(hypergraph_path)
    if not p.exists():
        return []
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except Exception:  # noqa: BLE001
        return []
    tokens = [
        t.lower()
        for t in re.split(r"[^a-zA-Z0-9_À-ÿ]+", query or "")
        if len(t) >= 3
    ]
    if not tokens:
        return data.get("hyperedges", [])[:k]
    scored: list[tuple[float, dict]] = []
    for he in data.get("hyperedges", []):
        blob = (
            f"{he.get('module', '')} {he.get('subpackage', '')} "
            f"{' '.join(he.get('members', []))} {he.get('summary', '')}"
        ).lower()
        score = sum(2.0 if tok in he.get("module", "").lower() else 1.0 for tok in tokens if tok in blob)
        if score > 0:
            scored.append((score, he))
    scored.sort(key=lambda x: -x[0])
    return [he for _, he in scored[:k]]
