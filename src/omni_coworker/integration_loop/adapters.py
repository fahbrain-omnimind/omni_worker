"""integration_loop.adapters — leitura das fontes do ciclo.

Orquestração runtime / Runtime orchestration:
    Fonte primária: `kernel.cycle` no barramento (bundle do
    kernel_daemon — activations por modelo, affect, soul, soma).
    Fallback quando o daemon ainda não publicou: `collect_cycle()`
    direto do kernel_daemon (mesma leitura, sem duplicar código).
    Contexto de meaning: code index faiss via `store.code_index`.

Arquitetura / Architecture:
    Tudo read-only, timeout-bounded; falha → campo None, nunca
    bloqueia o ciclo.

pt-BR: adapters leem kernel.cycle da malha (fallback: collector
direto) + soma/soul + busca semântica no code index.
"""

from __future__ import annotations

import logging
from typing import Any

logger = logging.getLogger(__name__)
_DIM = 64  # sensory embedding dim


def _latest_topic_payload(topic: str) -> dict[str, Any] | None:
    """Read latest payload from hot bus, falling back to persisted store."""
    try:
        from ..shared_workspace import bus, store

        ev = bus.latest(topic)
        if ev and isinstance(ev.get("payload"), dict):
            return ev["payload"]
        hist = store.history(topic, n=1)
        if hist and isinstance(hist[-1].get("payload"), dict):
            return hist[-1]["payload"]
    except Exception:
        if topic == "kernel.cycle":
            logger.warning("kernel.cycle unavailable from bus", exc_info=True)
        else:
            logger.debug("%s unavailable from bus/store", topic, exc_info=True)
    return None


def collect_kernel_bundle() -> dict[str, Any] | None:
    """Latest kernel.cycle bundle from the mesh; None when absent."""
    return _latest_topic_payload("kernel.cycle")


def collect_sensory() -> dict[str, Any]:
    """Kernel bundle (mesh-first, daemon fallback) for the cycle."""
    bundle = collect_kernel_bundle()
    if bundle is None:
        try:
            from ..kernel_daemon.collector import collect_cycle
            bundle = collect_cycle()
        except Exception:
            logger.warning("collect_cycle fallback failed", exc_info=True)
            bundle = {}
    bundle = dict(bundle or {})
    if not bundle.get("soma"):
        soma_pl = _latest_topic_payload("kernel.soma")
        if soma_pl:
            bundle["soma"] = soma_pl
    if not bundle.get("homeostasis"):
        homeo_pl = _latest_topic_payload("kernel.homeostasis")
        if homeo_pl:
            bundle["homeostasis"] = homeo_pl
    return bundle


def collect_meaning_context(query: str) -> dict[str, Any]:
    """Top-1 code-index hit for `query`; None-safe."""
    if not query:
        return {}
    try:
        from ..store.code_index import index_dir, search
        hits = search(query, index_dir(), k=1)
        return hits[0] if hits else {}
    except Exception:
        logger.warning("code_index search failed", exc_info=True)
        return {}
