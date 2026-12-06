"""Dream mode (metabolization in inactivity).

English: Real symbolic metabolization during idle periods — reads the
memtrias records written since the last run (high-water mark persisted
in OMNI_STATE_DIR/metabolize_state.json), weaves them into a compressed
digest (analyst brain when online, extractive condensation offline)
and inscribes the result as a `dream`-namespace memory carrying the
source ids in `events`. Nothing is invented: no new records → zero.
pt-BR: Metabolização simbólica real em períodos de inatividade — lê os
registros memtrias escritos desde a última rodada (marca d'água
persistida em OMNI_STATE_DIR/metabolize_state.json), tece-os num
digest comprimido (brain analista online, condensação extrativa
offline) e inscreve o resultado como memória do namespace `dream` com
os ids de origem em `events`. Nada é inventado: sem registros novos →
zero.
"""

from __future__ import annotations

import json
import logging
import os
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)

_STATE_NAME = "metabolize_state.json"
_MAX_SOURCES = 50


def _state_path() -> Path:
    return Path(os.getenv("OMNI_STATE_DIR", "data")) / _STATE_NAME


def _load_mark() -> float:
    try:
        return float(json.loads(_state_path().read_text()).get("last_ts", 0.0))
    except Exception:  # noqa: BLE001
        return 0.0


def _save_mark(ts: float) -> None:
    try:
        p = _state_path()
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps({"last_ts": ts}))
    except Exception:  # noqa: BLE001, S110
        pass


def _weave_dream(residue: list[dict[str, Any]]) -> tuple[str, str]:
    """Analyst weaves a synthesis over the day's residues; extractive
    fallback condenses sources verbatim. Returns (text, source)."""
    corpus = "\n".join(
        f"- [{r['namespace']}] {r['content'][:160]}" for r in residue)
    try:
        from ..agents._llm import brain_chat

        text = brain_chat(
            [{"role": "system", "content": (
                "You are metabolizing the day's memory residues into dream "
                "material. Compress these fragments into a short synthesis "
                "(2-4 sentences): what recurs, what tensions, what was "
                "integrated. No lists, no code.")},
             {"role": "user", "content": corpus}],
            role="analyst", max_tokens=180, temperature=0.85)
        if text:
            return text, "brain:analyst"
    except Exception:  # noqa: BLE001, S110
        pass
    return " | ".join(r["content"][:80] for r in residue[:8]), "extractive"


def metabolize(idle_seconds: float = 0.0,
               context: dict | None = None) -> dict[str, Any]:
    """Run dream metabolization over unintegrated memtrias records.

    English: Integrates records newer than the persisted high-water
    mark into one compressed `dream` memory. Returns honest counts.
    pt-BR: Integra registros mais novos que a marca d'água persistida
    numa memória `dream` comprimida. Retorna contagens honestas.
    """
    try:
        from ..memory.memtrias_ai import get_memtrias

        mem = get_memtrias()
    except Exception as e:  # noqa: BLE001
        return {"metabolized": 0, "source": "unavailable", "reason": str(e)}

    mark = _load_mark()
    residue = mem.records_since(mark, limit=_MAX_SOURCES)
    if not residue:
        return {"metabolized": 0, "source": "memtrias",
                "reason": "no_new_records", "mark": mark,
                "idle_seconds": idle_seconds}

    text, source = _weave_dream(residue)
    ids = [r["id"] for r in residue]
    new_mark = max(r["ts"] for r in residue)
    rec = mem.remember(
        "dream", text,
        tags=["metabolized"],
        instance="dream",
        events=[{"type": "metabolize", "source_ids": ids,
                 "source_count": len(ids), "idle_seconds": idle_seconds}],
        state_ref={"mark": new_mark, "residue_ns":
                   sorted({r["namespace"] for r in residue})},
    )
    _save_mark(new_mark)
    return {"metabolized": len(residue), "source": source,
            "dream_id": rec["id"], "mark": new_mark,
            "namespaces": sorted({r["namespace"] for r in residue}),
            "idle_seconds": idle_seconds}


def _f(v: Any, default: float = 0.0) -> float:
    try:
        return float(v)
    except (TypeError, ValueError):
        return default


def _summarize_coupling(bundle: dict | None) -> str:
    """Compact, honest state summary of the current coupling for self-review."""
    b = bundle or {}
    td = b.get("transcendent_dodecatiad") or {}
    ch = td.get("chassis") or {}
    houses = td.get("houses") or {}
    top = sorted(houses.items(), key=lambda kv: -_f(kv[1]))[:3] if houses else []
    fr = b.get("freud10d") or {}
    return (
        f"phi_coupled_nats={_f(td.get('phi_coupled_nats')):.3f}; "
        f"eta_furo={_f(td.get('eta_furo')):.3f}; "
        f"cross_version_discordance={_f(td.get('cross_version_discordance')):.3f}; "
        f"negative_structuredness={_f(td.get('negative_structuredness')):.4f}; "
        f"pressure={ch.get('pressure_level', 'n/a')}; "
        f"vram={_f(ch.get('vram_used_frac')):.2f}; "
        f"top_houses={top}; "
        f"freud_tension={_f(fr.get('tension')):.3f}; "
        f"freud_pleasure={_f(fr.get('pleasure')):.3f}"
    )


def self_review(idle_seconds: float = 0.0,
                bundle: dict | None = None) -> dict[str, Any]:
    """Idle self-review: the local Gemma evaluates the system's own coupling.

    English: During inactivity the analyst brain reads a compact summary of
    the live coupling (Transcendent Dodecatiad + MPS + chassis) and returns a
    structured self-assessment (coupling_score, tensions, suggestion). The
    result is inscribed as a `dream`-namespace memory. Nothing is invented:
    brain unavailable → source "unavailable".
    pt-BR: Em ociosidade o cérebro analista lê um resumo compacto do
    acoplamento vivo (Dodecatíade + MPS + chassi) e devolve auto-avaliação
    estruturada; persiste como memória `dream`. Sem cérebro → "unavailable".
    """
    summary = _summarize_coupling(bundle)
    raw_text = None
    source = "unavailable"
    try:
        from ..agents._llm import brain_chat

        raw_text = brain_chat(
            [{"role": "system", "content": (
                "You are the idle self-review of a cognitive server. Read the "
                "live coupling state and reply with STRICT JSON only, no prose, "
                'with keys: "coupling_score" (0..1 float), "tensions" (short '
                'list of strings), "suggestion" (one short string).')},
             {"role": "user", "content": summary}],
            role="analyst", max_tokens=160, temperature=0.6)
        if raw_text:
            source = "brain:analyst"
    except Exception:  # noqa: BLE001
        raw_text = None

    review: dict[str, Any] = {
        "coupling_score": None, "tensions": [], "suggestion": "",
        "raw": (raw_text or "")[:400],
    }
    if raw_text:
        try:
            cleaned = raw_text.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
            parsed = json.loads(cleaned)
            if isinstance(parsed, dict):
                review.update({
                    "coupling_score": parsed.get("coupling_score"),
                    "tensions": parsed.get("tensions") or [],
                    "suggestion": parsed.get("suggestion", ""),
                })
        except Exception:  # noqa: BLE001, S110
            pass

    try:
        from ..memory.memtrias_ai import get_memtrias

        mem = get_memtrias()
        rec = mem.remember(
            "dream", review.get("suggestion") or summary,
            tags=["self_review"],
            instance="self_review",
            events=[{"type": "self_review", "source": source,
                     "idle_seconds": idle_seconds,
                     "coupling_score": review.get("coupling_score")}],
            state_ref={"summary": summary},
        )
        review["memory_id"] = rec["id"]
    except Exception:  # noqa: BLE001
        review["memory_id"] = None

    review["source"] = source
    review["idle_seconds"] = idle_seconds
    review["summary"] = summary
    return review


def weave(context: dict | None = None) -> dict[str, Any]:
    """Weave dream narrative — one metabolization pass.

    English: Creates symbolic synthesis over pending residues.
    pt-BR: Cria síntese simbólica sobre resíduos pendentes.
    """
    return metabolize(0, context)


def dream_cycle(
    out_dir: str | None = None,
    n_chunks: int = 4,
    witness_path: str | None = None,
) -> dict[str, Any]:
    """Run a dream cycle over the vectorized code corpus.

    English: Samples code chunks from the index, asks the analyst
    brain to weave an associative reflection ("dreaming" with the
    symbolic body), appends it to the witness JSONL and returns the
    dream record. Works without LLM (extractive fallback).

    pt-BR: Amostra chunks de código do índice, pede ao brain analista
    uma reflexão associativa ("sonhar" com o corpo simbólico), anexa ao
    JSONL de testemunho e retorna o registro do sonho. Funciona sem
    LLM (fallback extrativo).
    """
    from ..store import code_index
    from .witness import witness_event

    out_dir = out_dir or code_index.index_dir()
    chunks = code_index.search("architecture agency safety soul store brain", out_dir, k=n_chunks * 2)
    sorted_chunks = sorted(
        chunks,
        key=lambda c: (-float(c.get("score", 0.0)), str(c.get("path", "")), str(c.get("name", ""))),
    )
    sample = sorted_chunks[: min(n_chunks, len(sorted_chunks))] if chunks else []

    corpus = "\n".join(f"- [{c['kind']}] {c['path']}::{c['name']}: {c['text'][:200]}" for c in sample)
    dream_text = None
    source = "extractive"
    try:
        from ..agents._llm import brain_chat
        dream_text = brain_chat(
            [
                {
                    "role": "system",
                    "content": (
                        "You are dreaming over your own code body. Weave a short "
                        "associative reflection (2-4 sentences) connecting these "
                        "fragments to the system's growth. No lists, no code."
                    ),
                },
                {"role": "user", "content": corpus or "(empty corpus)"},
            ],
            role="analyst",
            max_tokens=180,
            temperature=0.9,
        )
        if dream_text:
            source = "brain:analyst"
    except Exception:  # noqa: BLE001
        dream_text = None

    if not dream_text:
        dream_text = " | ".join(f"{c['path']}::{c['name']}" for c in sample) or "no corpus"

    record = {
        "type": "dream_cycle",
        "source": source,
        "dream": dream_text,
        "fragments": [{"path": c["path"], "name": c["name"], "score": c["score"]} for c in sample],
    }
    try:
        witness_event("dream_cycle", record, path=witness_path)
    except Exception:
        logger.exception("witness_event failed during dream_cycle")
    return record
