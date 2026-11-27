#!/usr/bin/env python3
"""B1 (OW-STU-023 / OW-STU-024): Audit coherence across acervo_livros x acervo_vetorizado."""

from __future__ import annotations

import glob
import json
import os
import sqlite3
import sys

import faiss
import pyarrow.parquet as pq

LIVROS_DIR = "/content/acervo_livros"
VET_DIR = "/content/acervo_vetorizado"


def audit_acervo() -> dict:
    parquets = sorted(glob.glob(os.path.join(LIVROS_DIR, "*.parquet")))
    pq_counts = {}
    pq_total = 0
    for p in parquets:
        n = pq.ParquetFile(p).metadata.num_rows
        pq_counts[os.path.basename(p)] = n
        pq_total += n

    c_liv = sqlite3.connect(os.path.join(LIVROS_DIR, "acervo_livros_manifest.sqlite"))
    docs_total = c_liv.execute("SELECT COUNT(*) FROM documentos").fetchone()[0]
    chunks_total = c_liv.execute("SELECT COUNT(*) FROM chunks_metadados").fetchone()[0]
    distinct_docs = c_liv.execute("SELECT COUNT(DISTINCT id_documento) FROM chunks_metadados").fetchone()[0]
    unchunked_status = dict(
        c_liv.execute(
            "SELECT status_processamento, COUNT(*) FROM documentos "
            "WHERE id_documento NOT IN (SELECT DISTINCT id_documento FROM chunks_metadados) "
            "GROUP BY status_processamento"
        ).fetchall()
    )

    c_vet = sqlite3.connect(os.path.join(VET_DIR, "acervo_manifest.sqlite"))
    vet_rows = c_vet.execute("SELECT COUNT(*) FROM rows").fetchone()[0]
    vet_docs = c_vet.execute("SELECT COUNT(*) FROM docs").fetchone()[0]

    idx = faiss.read_index(os.path.join(VET_DIR, "acervo_index.faiss"), faiss.IO_FLAG_MMAP)
    faiss_ntotal = int(idx.ntotal)
    faiss_dim = int(idx.d)

    c_hyp = sqlite3.connect(os.path.join(VET_DIR, "acervo_hypergraph.sqlite"))
    hyp_tables = {
        r[0]: c_hyp.execute(f"SELECT COUNT(*) FROM {r[0]}").fetchone()[0]
        for r in c_hyp.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
    }

    return {
        "parquets": pq_counts,
        "parquets_total_rows": pq_total,
        "livros_manifest": {
            "documentos": docs_total,
            "chunks_metadados": chunks_total,
            "distinct_id_documento_in_chunks": distinct_docs,
            "docs_without_chunks": docs_total - distinct_docs,
            "unchunked_by_status": unchunked_status,
            "delta_parquet_vs_chunks": pq_total - chunks_total,
        },
        "acervo_vetorizado": {
            "manifest_rows": vet_rows,
            "manifest_docs": vet_docs,
            "faiss_ntotal": faiss_ntotal,
            "faiss_dim": faiss_dim,
            "delta_faiss_vs_manifest": faiss_ntotal - vet_rows,
            "hypergraph_tables": hyp_tables,
        },
    }


if __name__ == "__main__":
    print(json.dumps(audit_acervo(), indent=2, ensure_ascii=False))
    sys.exit(0)
