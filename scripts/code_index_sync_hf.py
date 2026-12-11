#!/usr/bin/env python3
"""Persist/restore the dual code index in a private Hugging Face dataset.

EN: The index artifacts (parquet + npy/faiss + manifest) are uploaded to
a private dataset repo so a recycled VM can restore them and only embed
new/modified chunks (build_index keeps a content-hash cache). Keys are
read by huggingface_hub from the standard token store; no secret is ever
printed or passed on the command line.

pt-BR: Sobe/restaura os artefatos do índice dual em um dataset privado do
Hugging Face. O token é lido pelo huggingface_hub do store padrão; nada
sensível é impresso. Depois do restore, `build_index` só re-embeda chunks
novos/modificados (cache por hash de conteúdo).
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from omni_coworker.security.paths import confine_path

FILES = (
    "chunks.parquet",
    "embeddings.npy",
    "code_index.faiss",
    "embeddings_precision.npy",
    "code_index_precision.faiss",
    "precision_row_indices.npy",
    "manifest.json",
)
DEFAULT_REPO = "fabricioslv/omni-worker-code-index"


def _repo_id() -> str:
    return os.getenv("OMNI_CODE_INDEX_HF_REPO", DEFAULT_REPO)


def push(index_dir: Path) -> int:
    from huggingface_hub import HfApi

    api = HfApi()
    repo = _repo_id()
    api.create_repo(repo, repo_type="dataset", private=True, exist_ok=True)
    uploaded = 0
    for name in FILES:
        p = index_dir / name
        if not p.is_file():
            continue
        api.upload_file(
            path_or_fileobj=str(p),
            path_in_repo=name,
            repo_id=repo,
            repo_type="dataset",
            commit_message=f"code index: {name}",
        )
        uploaded += 1
        print(f"uploaded {name} ({p.stat().st_size} bytes)")
    files = set(api.list_repo_files(repo, repo_type="dataset"))
    missing = [n for n in FILES if n not in files and (index_dir / n).is_file()]
    if missing:
        print(f"ERROR: upload incompleto: {missing}", file=sys.stderr)
        return 1
    print(f"ok: {uploaded} arquivos no dataset privado {repo}")
    return 0


def pull(index_dir: Path, force: bool = False) -> int:
    from huggingface_hub import snapshot_download

    if not force and (index_dir / "chunks.parquet").is_file() \
            and (index_dir / "manifest.json").is_file():
        print(f"índice local presente em {index_dir} — restore pulado")
        return 0
    # NOSONAR - index_dir is confined by main() via confine_path().
    index_dir.mkdir(parents=True, exist_ok=True)
    snapshot_download(
        repo_id=_repo_id(),
        repo_type="dataset",
        local_dir=str(index_dir),
        allow_patterns=list(FILES),
    )
    got = [n for n in FILES if (index_dir / n).is_file()]
    print(f"restaurado de {_repo_id()}: {got}")
    return 0 if "chunks.parquet" in got else 1


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--index-dir", default=None)
    ap.add_argument("--pull", action="store_true")
    ap.add_argument("--push", action="store_true")
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()
    repo = Path(__file__).resolve().parents[1]
    default_index = Path(os.getenv("OMNI_CODE_INDEX_DIR", str(repo / "omni_code_index")))
    try:
        index_dir = confine_path(Path(args.index_dir or default_index), default=default_index)
    except ValueError as exc:
        print(f"[code_index_sync_hf] FALHA: {exc}", file=sys.stderr)
        return 2
    if args.push:
        return push(index_dir)
    if args.pull:
        return pull(index_dir, force=args.force)
    ap.error("use --push ou --pull")


if __name__ == "__main__":
    raise SystemExit(main())