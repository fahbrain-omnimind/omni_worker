#!/usr/bin/env python3
"""verify_quantum_real_pack — confere o pacote público sanitizado.

Fonte canônica: reference/quantum_real_pack.npz (versionado no git, sanitizado,
sem bancos/caminhos internos). Este script NÃO lê bancos/caminhos internos da
i5 (nem /content/*.db): valida arrays, schemas (meta_json columns/counts),
ausência de object arrays e referências internas/segredos no pacote.

Uso:
    python scripts/verify_quantum_real_pack.py [--npz PATH] [--quiet]

Exit 0 = válido; 1 = falha de validação; 2 = erro de uso/IO.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import zipfile
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_NPZ = ROOT / "reference" / "quantum_real_pack.npz"

REQUIRED_KEYS = frozenset({
    "qtask_probs", "qtask_zz",
    "wk_c180_t1", "wk_c180_t2", "wk_c180_frequency",
    "wk_c180_single_fid", "wk_c180_readout_fid", "wk_c180_qubit_ids",
    "wk_c180_2_t1", "wk_c180_2_t2", "wk_c180_2_frequency",
    "wk_c180_2_single_fid", "wk_c180_2_readout_fid", "wk_c180_2_qubit_ids",
    "ibm_chsh", "ibm_ghz", "ibm_borromean_rsi",
    "ibm_hardware_encounters", "ibm_job_zz", "tribunal_quantum",
})

_FORBIDDEN = re.compile(
    r"(/content/|\.db(\?|$)|\bpassword\b|\bpasswd\b|\bsecret\b|"
    r"BEGIN [A-Z ]*PRIVATE KEY)",
    re.IGNORECASE,
)


def verify_pack(path: Path) -> list[str]:
    """Retorna uma lista de erros (vazia = válido)."""
    if not path.is_file():
        return [f"npz não encontrado: {path}"]
    try:
        with np.load(path, allow_pickle=False) as z:
            keys = set(z.files)
            missing = sorted(REQUIRED_KEYS - keys)
            errors = [f"arrays ausentes: {', '.join(missing)}"] if missing else []

            for k in sorted(keys):
                a = z[k]
                if a.dtype.kind == "O":
                    errors.append(
                        f"{k}: array object (carregamento seguro deve impedir)"
                    )
                elif k != "meta_json" and a.dtype.kind not in "biufc":
                    errors.append(f"{k}: dtype não numérico ({a.dtype})")

            if "meta_json" not in keys:
                errors.append("meta_json ausente")
                meta: dict[str, Any] = {}
            else:
                try:
                    meta = json.loads(str(z["meta_json"]))
                except (ValueError, TypeError, UnicodeDecodeError) as exc:
                    return errors + [f"meta_json inválido: {exc}"]

            columns = meta.get("columns") or {}
            counts = meta.get("counts") or {}
            for k, expected in columns.items():
                if k not in keys:
                    errors.append(f"columns referencia array ausente: {k}")
                    continue
                a = z[k]
                if a.ndim != 2 or a.shape[1] != len(expected):
                    errors.append(
                        f"{k}: shape {a.shape} esperado (N, {len(expected)})"
                    )
                if k in counts and counts[k] != a.shape[0]:
                    errors.append(
                        f"{k}: counts={counts[k]} != linhas={a.shape[0]}"
                    )
            for k, n in counts.items():
                if k not in keys:
                    errors.append(f"counts referencia array ausente: {k}")
                    continue
                a = z[k]
                if a.ndim == 0:
                    continue
                if a.shape[0] != n:
                    errors.append(f"{k}: counts={n} != shape[0]={a.shape[0]}")

            for k in sorted(keys):
                a = z[k]
                if a.dtype.kind in ("U", "S"):
                    for value in np.atleast_1d(a).astype(str).tolist():
                        if isinstance(value, str) and _FORBIDDEN.search(value):
                            errors.append(
                                f"{k}: string proibida/ref interna: {value[:160]!r}"
                            )
                if k != "meta_json" and a.dtype.kind == "f" and np.isinf(a).any():
                    errors.append(f"{k}: contém inf")
    except (OSError, EOFError, ValueError, KeyError, zipfile.BadZipFile) as exc:
        return [f"falha ao carregar {path}: {exc}"]
    return errors


def main() -> int:
    ap = argparse.ArgumentParser(
        description="Valida o pacote npz público do pack quântico real."
    )
    ap.add_argument(
        "--npz",
        type=Path,
        default=DEFAULT_NPZ,
        help=f"caminho do npz (padrão: {DEFAULT_NPZ.name})",
    )
    ap.add_argument("--quiet", action="store_true", help="só imprime em erro")
    args = ap.parse_args()

    errors = verify_pack(args.npz)
    if errors:
        for err in errors:
            print(f"ERRO: {err}", file=sys.stderr)
        return 1
    if not args.quiet:
        with np.load(args.npz, allow_pickle=False) as z:
            count = len(z.files) - 1
        print(f"OK {args.npz} — {count} arrays, {args.npz.stat().st_size} bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())