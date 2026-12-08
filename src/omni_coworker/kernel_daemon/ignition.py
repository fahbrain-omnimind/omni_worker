"""kernel_daemon.ignition — GWT-lite workspace ignition + synergy proxy.

English: subscribes to every canonical prefix on the shared-workspace
bus and, once per kernel cycle, measures broadcast diversity:

- `distinct_prefixes` — how many canonical sources published this
  cycle. A workspace "ignition" in GWT terms is a non-linear burst of
  global broadcast: here, distinct sources crossing a baseline AND
  coherence above threshold [TXT].
- `synergy_proxy` — mean pairwise mutual information between binary
  prefix-activation series over a sliding window (ΦID-lite: is the
  workspace carrying *joint* structure, not just parallel channels?)
  [PRX]. Degenerate when prefix sets are constant (MI=0 by construction).
- `synergy_counts` — same MI but over *event-count* series per prefix
  (binned 0/1/2/3+): stays alive on a busy bus with constant prefix
  sets — captures interaction bursts between structures (agent
  delegation, self_review, lack_graph publishes), not just presence.
- `mesh_coherence` — cross-channel coherence (1 − 2·pstdev, same form
  as metastability) over the *informational* channels: phi_meta
  integration/cohesion, sovereign_kuramoto r_triad, synergy_proxy and
  somatic coherence_now. Emitted for observability only — the 2026-12-08
  audit showed most informational channels are *measurement-degenerate*
  in this regime (phi_meta flags: 2 distinct states/40 cycles → MI=0 by
  construction; prefix series constant → synergy=0 by construction;
  near-constant state_vec → kuramoto r≈1 trivially), so a low
  mesh_coherence reads "channels disagree" when it often reads
  "channels degenerate". `degenerate_channels` lists which channels
  are known-degenerate this cycle; until the metrics are fixed, the
  ignition gate stays on the somatic channel only.
- `scale` field per OW-MATH-001 scale_stack convention.

Not consciousness, not Φ — a falsifiable broadcast-texture metric.
pt-BR: mede a diversidade de broadcast do workspace (GWT-lite) e a
sinergia entre prefixos (ΦID-lite) — textura falsificável, nunca Φ.
"""

from __future__ import annotations

import logging
import math
import statistics
from collections import deque
from typing import Any

logger = logging.getLogger(__name__)

WINDOW = 40                # cycles of prefix-activation history
K_MIN_DISTINCT = 3         # minimum distinct sources for an ignition event
THETA_COHERENCE = 0.5      # somatic channel-settle gate (metastability)
MIN_MESH_CHANNELS = 3      # channels required before mesh_coherence is emitted

_CYCLE_PREFIXES: set[str] = set()
_CYCLE_COUNTS: dict[str, int] = {}
_HISTORY: deque = deque(maxlen=WINDOW)
_COUNT_HISTORY: deque = deque(maxlen=WINDOW)
_HOOKED = False


def _on_publish(topic: str, _evt: Any) -> None:
    prefix = topic.split(".")[0]
    _CYCLE_PREFIXES.add(prefix)
    _CYCLE_COUNTS[prefix] = _CYCLE_COUNTS.get(prefix, 0) + 1


def _hook() -> None:
    """Subscribe once to all canonical prefixes (lazy, fail-open)."""
    global _HOOKED
    try:
        from ..shared_workspace import bus
        from ..shared_workspace.schema import CANONICAL_PREFIXES
        if _HOOKED and bus.subscribed(_on_publish):
            return
        for p in CANONICAL_PREFIXES:
            bus.subscribe(p, _on_publish)
        _HOOKED = True
    except Exception:
        _HOOKED = False
        logger.exception("bus.subscribe failed in ignition._hook")


def _pairwise_mi(series_a: list[int], series_b: list[int]) -> float:
    """MI between two binary activation series (bits)."""
    n = len(series_a)
    if n < 4:
        return 0.0
    pa = sum(series_a) / n
    pb = sum(series_b) / n
    joint = sum(1 for a, b in zip(series_a, series_b) if a and b) / n
    if pa in (0.0, 1.0) or pb in (0.0, 1.0):
        return 0.0

    def h(p: float) -> float:
        return -(p * math.log2(p) + (1 - p) * math.log2(1 - p)) \
            if 0.0 < p < 1.0 else 0.0
    # joint entropy over the 4 cells
    p11, p10, p01, p00 = joint, pa - joint, pb - joint, 1 - pa - pb + joint
    hj = -sum(c * math.log2(c) for c in (p11, p10, p01, p00) if c > 0.0)
    return max(0.0, h(pa) + h(pb) - hj)


def _pairwise_mi_counts(series_a: list[int], series_b: list[int]) -> float:
    """MI (bits) between two event-count series, binned to {0,1,2,3+}.

    Unlike the binary version, count series keep entropy when prefixes
    are always active but with varying traffic volume — the regime of
    this VM (constant prefix set, bursty internal-agent traffic).
    """
    n = len(series_a)
    if n < 4:
        return 0.0

    def b(c: int) -> int:
        return min(3, c)

    def h(counts: dict) -> float:
        return -sum((c / n) * math.log2(c / n) for c in counts.values()
                    if c > 0)

    ca: dict[int, int] = {}
    cb: dict[int, int] = {}
    cj: dict[tuple[int, int], int] = {}
    for a, bv in zip(series_a, series_b):
        ba, bb = b(a), b(bv)
        ca[ba] = ca.get(ba, 0) + 1
        cb[bb] = cb.get(bb, 0) + 1
        cj[(ba, bb)] = cj.get((ba, bb), 0) + 1
    if len(ca) < 2 or len(cb) < 2:
        return 0.0
    return max(0.0, h(ca) + h(cb) - h(cj))


def _mesh_channels(bundle: dict[str, Any], synergy: float,
                   somatic: float | None) -> dict[str, float]:
    """Informational/mesh coherence channels; each normalized to [0,1].

    Sources (all already computed this cycle, O(1) reads):
    phi_meta.integration (subsystem co-variation), phi_meta.cohesion
    (integrated entropy fraction), sovereign_kuramoto.kuramoto_r_triad
    (freud10d phase-lock), synergy_proxy (bus joint structure) and the
    somatic pressure coherence itself — demoted from *the* gate to one
    channel among the mesh.
    """
    ch: dict[str, float] = {}
    pm = bundle.get("phi_meta") or {}
    # phi_integration: prefer the continuous dCor measure — the discrete
    # MI path is degenerate by construction in stable regimes (round-4).
    v = pm.get("integration_dcor")
    if not isinstance(v, (int, float)) or isinstance(v, bool):
        v = pm.get("integration")
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        ch["phi_integration"] = max(0.0, min(1.0, float(v)))
    v = pm.get("cohesion")
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        ch["phi_cohesion"] = max(0.0, min(1.0, float(v)))
    r = (bundle.get("sovereign_kuramoto") or {}).get("kuramoto_r_triad")
    if isinstance(r, (int, float)) and not isinstance(r, bool):
        ch["kuramoto_r"] = max(0.0, min(1.0, float(r)))
    if isinstance(somatic, (int, float)) and not isinstance(somatic, bool):
        ch["somatic"] = max(0.0, min(1.0, float(somatic)))
    ch["synergy"] = max(0.0, min(1.0, float(synergy)))
    return ch


def _channel_coherence(ch: dict[str, float]) -> float | None:
    """1 − 2·pstdev over channels; None when too few channels (fail-open)."""
    if len(ch) < MIN_MESH_CHANNELS:
        return None
    return max(0.0, min(1.0, 1.0 - 2.0 * statistics.pstdev(list(ch.values()))))


def _degenerate_channels(bundle: dict[str, Any],
                         all_prefixes: list[str]) -> list[str]:
    """Flag mesh channels that are measurement-degenerate this cycle.

    Known degeneracy modes (2026-12-08 audit):
    - phi_integration/phi_cohesion: binary element flags almost never
      change (phi_meta.diversity < 0.3 → entropy ~0 → MI ~0 by
      construction, not by absent integration).
    - synergy: a prefix-activation series that is constant over the
      window yields MI=0 by construction (busy mesh + constant prefix
      reads identically to a dead one).
    - kuramoto_r: near-constant freud10d state_vec → initial phases in a
      narrow band → r≈1 trivially after the fixed 10-step solve.
    """
    out: list[str] = []
    pm = bundle.get("phi_meta") or {}
    diversity = pm.get("diversity")
    # phi_* degenerate only when BOTH paths are frozen: quantized-state
    # diversity AND continuous-signal dispersion (dcor layer, round-4).
    diversity_cont = pm.get("diversity_cont")
    cont_frozen = (not isinstance(diversity_cont, (int, float))
                   or isinstance(diversity_cont, bool)
                   or diversity_cont < 0.01)
    if (isinstance(diversity, (int, float))
            and not isinstance(diversity, bool) and diversity < 0.3
            and cont_frozen):
        out += ["phi_integration", "phi_cohesion"]
    if len(all_prefixes) < 2:
        out.append("synergy")
    else:
        series_active = sum(
            1 for p in all_prefixes
            if 0 < sum(int(p in win) for win in _HISTORY) < len(_HISTORY))
        count_varied = sum(
            1 for p in all_prefixes
            if len({win.get(p, 0) for win in _COUNT_HISTORY}) > 1)
        if series_active < 2 and count_varied < 2:
            out.append("synergy")
    sv = (bundle.get("freud10d") or {}).get("state_vec")
    if isinstance(sv, list) and len(sv) >= 10:
        vals = [float(x) for x in sv[:10] if isinstance(x, (int, float))]
        if len(vals) == 10 and statistics.pstdev(vals) < 0.05:
            out.append("kuramoto_r")
    return out


def cycle(bundle: dict[str, Any]) -> dict[str, Any]:
    """One ignition/synergy measurement per kernel cycle."""
    _hook()
    prefixes = set(_CYCLE_PREFIXES)
    counts = dict(_CYCLE_COUNTS)
    _CYCLE_PREFIXES.clear()
    _CYCLE_COUNTS.clear()
    _HISTORY.append(prefixes)
    _COUNT_HISTORY.append(counts)
    distinct = len(prefixes)

    # synergy: mean pairwise MI across prefix-activation series
    all_prefixes = sorted({p for win in _HISTORY for p in win})
    series = {p: [int(p in win) for win in _HISTORY] for p in all_prefixes}
    pairs = [(a, b) for i, a in enumerate(all_prefixes)
             for b in all_prefixes[i + 1:]]
    mis = [_pairwise_mi(series[a], series[b]) for a, b in pairs]
    synergy = sum(mis) / len(mis) if mis else 0.0

    # synergy over event-count series (structure, not just presence):
    # binned 0/1/2/3+ per prefix per cycle — alive under constant
    # prefix sets when traffic volume varies.
    count_series = {
        p: [int(win.get(p, 0)) for win in _COUNT_HISTORY]
        for p in sorted({p for win in _COUNT_HISTORY for p in win})}
    cpairs = [(a, b) for i, a in enumerate(count_series)
              for b in list(count_series)[i + 1:]]
    cmis = [_pairwise_mi_counts(count_series[a], count_series[b])
            for a, b in cpairs]
    synergy_counts = sum(cmis) / len(cmis) if cmis else 0.0

    _meta = bundle.get("metastability") or {}
    somatic = _meta.get("coherence_t")
    if somatic is None:
        somatic = _meta.get("coherence_now")
    # synergy channel: counts-based MI is the live measure under constant
    # prefix sets (round-4 audit); synergy_proxy (presence/absence) stays
    # published as diagnostic — it is 0 by construction in this regime.
    mesh_ch = _mesh_channels(bundle, synergy_counts, somatic)
    degenerate = _degenerate_channels(bundle, all_prefixes)
    # filter degenerate channels BEFORE coherence: pstdev over broken
    # channels measures "metrics disagree", not "channels cohere".
    valid_ch = {k: v for k, v in mesh_ch.items() if k not in degenerate}
    mesh_coherence = _channel_coherence(valid_ch)
    mesh_coherence_raw = _channel_coherence(mesh_ch)
    ignited = (distinct >= K_MIN_DISTINCT
               and (somatic is None or somatic > THETA_COHERENCE))
    return {
        "distinct_prefixes": distinct,
        "prefixes": sorted(prefixes),
        "n_active_prefixes": len(all_prefixes),
        "synergy_proxy": round(synergy, 4),
        "synergy_counts": round(synergy_counts, 4),
        "prefix_event_counts": counts,
        "coherence_t": somatic,
        "somatic_coherence": somatic,
        "mesh_coherence": (round(mesh_coherence, 4)
                           if mesh_coherence is not None else None),
        "mesh_coherence_raw": (round(mesh_coherence_raw, 4)
                               if mesh_coherence_raw is not None else None),
        "mesh_channels": {k: round(v, 4) for k, v in mesh_ch.items()},
        "degenerate_channels": degenerate,
        "ignited": bool(ignited),
        "window": len(_HISTORY),
        "scale": "prefix-count + bits [TXT/PRX]",
        "statute": "GWT-lite broadcast texture — not consciousness, not Φ",
    }


def _reset() -> None:
    _CYCLE_PREFIXES.clear()
    _CYCLE_COUNTS.clear()
    _HISTORY.clear()
    _COUNT_HISTORY.clear()
    # _HOOKED stays True: bus.subscribe is process-persistent — resetting
    # it would stack duplicate _on_publish callbacks and inflate counts.
