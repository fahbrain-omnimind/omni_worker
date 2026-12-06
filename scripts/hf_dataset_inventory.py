#!/usr/bin/env python3
"""Inventário dos datasets públicos do HF (author fabricioslv) + mapeamento runtime."""
from __future__ import annotations

import json
import sys
from datetime import UTC, datetime
from pathlib import Path

from huggingface_hub import HfApi

REPO = Path(__file__).resolve().parents[1]
OUT = REPO / "docs/datasets/HF_PUBLIC_DATASETS_20261206.md"

MAPAS = [
    (("neuro", "bio", "genom", "chip", "hic", "nucleotide", "encode", "epigen"),
     "neuropsico-bio: entrada estatística p/ redes de afeto (S15/axe, soma) e treino"),
    (("solar", "space", "flare", "kp", "geomag", "f10", "swpc"),
     "cosmofísica: solar_cv / d15 / resist (já parcialmente conectado)"),
    (("audio", "voice", "speech", "acervo"),
     "erika/áudio + acervo retrieval (já conectado ao runtime)"),
    (("psycho", "freud", "neuroscience", "neuron", "eeg", "brain"),
     "corpus neuropsicanalítico: treino do leitor/classificador dodecatiade"),
    (("weather", "climate", "earth", "ocean"),
     "soma ambiental: moduladores de humor/mood do chassis"),
]
def mapa(tags):
    blob=" ".join(tags or []).lower()
    for kws, rotulo in MAPAS:
        if any(k in blob for k in kws): return rotulo
    return "candidato: dados estatísticos p/ módulos runtime [mapear]"

def main():
    api=HfApi()
    ds=[d for d in api.list_datasets(author="fabricioslv", limit=500) if not getattr(d,"private",False)]
    ds.sort(key=lambda d: d.id)
    lines=[f"# Inventário HF público — {datetime.now(UTC).isoformat()}",
           "", f"**[DADO]** {len(ds)} datasets públicos em `fabricioslv` (HF conectado).",
           "Uso: alimentação/treino upstream dos módulos runtime que precisarem de",
           "dado estatístico ou real. Mapeamento por palavra-chave = [INTERPRETAÇÃO].",
           "", "| # | Dataset | Tags | Mapeamento runtime |", "|---:|---|---|---|"]
    for i,d in enumerate(ds,1):
        tags=[t for t in (getattr(d,'tags',None) or []) if not t.startswith(("region","size_cat"))][:6]
        lines.append(f"| {i} | `{d.id}` | {', '.join(tags) if tags else '—'} | {mapa(getattr(d,'tags',None))} |")
    OUT.write_text("\n".join(lines)+"\n", encoding="utf-8")
    print(f"escrito {OUT} ({len(ds)} datasets)")
    print(json.dumps([d.id for d in ds[:5]], indent=0))
if __name__ == "__main__":
    sys.exit(main())
