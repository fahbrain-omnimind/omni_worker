#!/usr/bin/env python3
"""Sync real omnimind-sismico snapshots and render Gemma-ready PNGs.

EN: Reads the public portal (GitHub Pages) or a local clone, persists the
sanitized JSON snapshots to staging/omnimind-sismico/data (so later loads
are local), and renders the seismic/orbital/prediction panels used by the
Gemma-4 cosmophysical observer. Missing panels are reported, never
synthesized.

pt-BR: sincroniza o portal público (ou clone local) para o staging e gera
as imagens reais para o observer Gemma-4. [DADO] = veio do portal;
"missing" = ausente no portal, não inventado.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT / "src") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "src"))

from omni_coworker.cosmophysics.ingest import (
    SISMICO_LOCAL_DATA,
    load_omnimind_sismico_snapshots,
)
from omni_coworker.cosmophysics.render import (
    render_orbital_dome_png,
    render_predictions_png,
    render_seismic_map_png,
)
from omni_coworker.security.paths import confine_path

DEFAULT_RENDER_DIR = REPO_ROOT / "data/cosmo_cache/sismico"


def _write_json(path: Path, obj: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n",
                   encoding="utf-8")
    os.replace(tmp, path)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--remote", action="store_true",
                    help="forçar leitura do GitHub Pages (ignora clone local)")
    ap.add_argument("--out-dir", default=str(SISMICO_LOCAL_DATA),
                    help="onde persistir os snapshots sanitizados")
    ap.add_argument("--render-dir",
                    default=str(DEFAULT_RENDER_DIR),
                    help="onde gravar os PNGs p/ o observer Gemma")
    ap.add_argument("--ask-gemma", action="store_true",
                    help="enviar os PNGs ao erika_gguf (:8099) após render")
    ap.add_argument("--prompt", default=(
        "Descreva os sinais sísmicos/orbitais reais destes painéis. "
        "Separe [DADO] observado de [INTERPRETAÇÃO]. Aponte limites e "
        "ausências; não invente medições."))
    args = ap.parse_args()

    try:
        out_dir = confine_path(Path(args.out_dir), default=str(SISMICO_LOCAL_DATA))
        render_dir = confine_path(
            Path(args.render_dir),
            default=str(DEFAULT_RENDER_DIR),
        )
    except ValueError as exc:
        print(f"Erro: {exc}", file=sys.stderr)
        return 2

    result = load_omnimind_sismico_snapshots(prefer_remote=args.remote)
    snaps: dict[str, Any] = result.get("snapshots") or {}

    saved: list[str] = []
    if result.get("origin") == "remote":
        for name, payload in snaps.items():
            _write_json(out_dir / f"{name}.json", payload)
            saved.append(name)

    renders: dict[str, str] = {}
    errors: dict[str, str] = {}
    if "events_90d" in snaps:
        try:
            p = render_seismic_map_png(
                snaps["events_90d"], snaps.get("predictions"),
                out_path=render_dir / "sismico_map.png")
            renders["seismic"] = str(p)
        except (ValueError, KeyError, OSError, RuntimeError) as exc:
            errors["seismic"] = f"{type(exc).__name__}: {exc}"
    else:
        errors["seismic"] = "missing:events_90d"
    if "orbital_signals" in snaps:
        try:
            p = render_orbital_dome_png(
                snaps["orbital_signals"],
                out_path=render_dir / "orbital_dome.png")
            renders["orbital"] = str(p)
        except (ValueError, KeyError, OSError, RuntimeError) as exc:
            errors["orbital"] = f"{type(exc).__name__}: {exc}"
    else:
        errors["orbital"] = "missing:orbital_signals"
    if "predictions" in snaps:
        try:
            p = render_predictions_png(
                snaps["predictions"],
                out_path=render_dir / "predictions.png")
            renders["predictions"] = str(p)
        except (ValueError, KeyError, OSError, RuntimeError) as exc:
            errors["predictions"] = f"{type(exc).__name__}: {exc}"
    else:
        errors["predictions"] = "missing:predictions"

    docs_figures = REPO_ROOT / "docs" / "figures"
    if renders and docs_figures.is_dir():
        import shutil
        for p_str in renders.values():
            src_p = Path(p_str)
            if src_p.is_file():
                shutil.copy2(src_p, docs_figures / src_p.name)

    summary: dict[str, Any] = {
        "origin": result.get("origin"),
        "snapshots": sorted(snaps),
        "saved": saved,
        "renders": renders,
        "missing_or_failed": errors,
    }

    if args.ask_gemma and renders:
        try:
            from omni_coworker.cosmophysics.observer import CosmoObserver
            meta = snaps.get("meta") or {}
            answer = CosmoObserver().ask(
                args.prompt,
                image_paths=[Path(p) for p in renders.values()],
                metadata={"origin": result.get("origin"),
                          "portal_generated_at": meta.get("generated_at"),
                          "sources": meta.get("sources")},
                max_tokens=700)
            summary["gemma"] = answer
        except (urllib.error.URLError, json.JSONDecodeError, OSError, ValueError, RuntimeError) as exc:
            summary["gemma_error"] = f"{type(exc).__name__}: {exc}"

    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return 0 if renders else 1


if __name__ == "__main__":
    raise SystemExit(main())