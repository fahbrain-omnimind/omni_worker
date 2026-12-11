"""integration_loop.stages — os 5 estágios + fechamento (numpy puro).

Arquitetura / Architecture:
    Funções puras sobre `ctx` (dict); sem I/O, sem torch. Sequência:
    sensory_input → qualia → narrative → meaning_maker → expectation
    → sensory_feedback. Embeddings em `list[float]` (JSON-safe).
    `ctx` carrega: `bundle` (kernel daemon), `history` (ring buffer
    de ModuleStates), `rng` (numpy Generator seeded por cycle_id),
    `x_prev` (último sensory embedding p/ expectation).

Princípios teóricos invocados / Theoretical principles:
    - sensory_input: vetorização z-score das estatísticas de ativação
      (tokens, entropia, normas de camada) — Bion β→α como *analogia*
      de transformação bruto→elemento processável.
    - qualia: ancoragem afetiva — tanh sobre [x; afeto; phi/psi/sigma/
      epsilon] gera vetor q + valence/arousal escalares.
    - narrative: EMA (gamma=0.85) sobre últimos K embeddings — canal
      de continuidade entre ciclos.
    - meaning_maker: cosseno(narrative, top-1 code index) →
      meaning_score + topic_hint.
    - expectation: preditor ridge leve de x_{t+1}; pred_err alimenta
      feedback e modulação.

pt-BR: implementação numpy dos estágios do loop; docstring acima
separa orquestração, arquitetura e princípios (analogia marcada).
"""

from __future__ import annotations

import hashlib
import os
from typing import Any

import numpy as np

from .schema import ModuleState

DIM = 64
GAMMA = 0.85
QUALIA_PROJECTION_SEED = 20261208
QUALIA_PROJECTION_VERSION = "qualia_projection.v1"


def qualia_projection_matrix(
    seed: int = QUALIA_PROJECTION_SEED,
    version: str = QUALIA_PROJECTION_VERSION,
) -> np.ndarray:
    """Frozen qualia projection indexed by explicit seed + contract version."""
    digest = hashlib.sha256(f"{version}:{seed}".encode()).digest()
    seed_u64 = int.from_bytes(digest[:8], "little", signed=False)
    rng = np.random.default_rng(seed_u64)
    return rng.normal(0, 1.0 / np.sqrt(DIM + 12), size=(DIM, DIM + 12))


_W_QUALIA = qualia_projection_matrix()
QUALIA_PROJECTION_SHA256 = hashlib.sha256(
    np.ascontiguousarray(_W_QUALIA, dtype="<f8").tobytes()
).hexdigest()[:16]


def _bucket(vals: list[float], n: int) -> np.ndarray:
    """Mean-pool `vals` into `n` buckets (pad with zeros for unobserved dimensions)."""
    if not vals:
        return np.zeros(n)
    a = np.asarray(vals, dtype=float)
    if a.size >= n:
        means = [float(c.mean()) for c in np.array_split(a, n) if c.size]
    else:
        means = [float(x) for x in a]
    means += [0.0] * (n - len(means))
    return np.asarray(means[:n], dtype=float)


def _zscore(v: np.ndarray, stats: dict) -> np.ndarray:
    mu, sd = stats.get("mu"), stats.get("sd")
    if mu is None or sd is None:
        return v
    return (v - mu) / np.where(sd < 1e-8, 1.0, sd)


def sensory_input(ctx: dict[str, Any]) -> ModuleState:
    """Activation stats → z-scored embedding vector x ∈ R^DIM."""
    bundle = ctx.get("bundle") or {}
    models = bundle.get("models") or {}
    feats: list[float] = []
    for m in sorted(models):
        mm = models[m] or {}
        feats += [
            mm.get("prompt_tokens_mean") or 0.0,
            mm.get("gen_tokens_mean") or 0.0,
            mm.get("gen_tokens_max") or 0.0,
            mm.get("attention_entropy_mean") or 0.0,
            mm.get("hidden_norm_mean") or 0.0,
            mm.get("hidden_norm_std") or 0.0,
            mm.get("last_layer_norm_mean") or 0.0,
            float(mm.get("n_records") or 0),
        ]
    soma = bundle.get("soma") or {}
    feats += [soma.get("cpu_percent") or 0.0,
              soma.get("gpu_vram_used_gb") or 0.0,
              soma.get("gpu_util_percent") or 0.0]
    soul = bundle.get("soul") or {}
    feats += [soul.get("phi") or 0.0, soul.get("psi") or 0.0,
              soul.get("sigma") or 0.0, soul.get("epsilon") or 0.0]
    x = _bucket(feats, DIM)
    x = _zscore(x, ctx.get("feat_stats") or {})
    norm = float(np.linalg.norm(x))
    return ModuleState("sensory_input", embedding=[round(float(v), 6) for v in x],
                       metadata={"norm": round(norm, 4),
                                 "models": sorted(models)})


def qualia(ctx: dict[str, Any], x: np.ndarray) -> ModuleState:
    """Affective anchoring: q = tanh(W_q·[x; affect; soul])."""
    bundle = ctx.get("bundle") or {}
    affect = bundle.get("affect") or {}
    avals = [v for r in ("analyst", "executor")
             for k in ("attention_entropy_mean", "hidden_norm_mean")
             for v in [((affect.get(r) or {}).get(k))] if v is not None]
    soul = bundle.get("soul") or {}
    svec = np.array([soul.get("phi") or 0.0, soul.get("psi") or 0.0,
                     soul.get("sigma") or 0.0, soul.get("epsilon") or 0.0])
    avec = _bucket(avals, 8)
    q = np.tanh(_W_QUALIA @ np.concatenate([x, avec, svec]))
    arousal = float(np.clip(np.linalg.norm(q) / np.sqrt(DIM), 0, 1))
    valence = float(np.clip(np.mean(np.tanh(svec - 0.5)) * 0.5 +
                            np.mean(q) * 0.5, -1, 1))
    return ModuleState("qualia", embedding=[round(float(v), 6) for v in q],
                       metadata={"valence": round(valence, 4),
                                 "arousal": round(arousal, 4),
                                 "projection_seed": QUALIA_PROJECTION_SEED,
                                 "projection_version": QUALIA_PROJECTION_VERSION,
                                 "projection_sha256": QUALIA_PROJECTION_SHA256})


_W_NARRATIVE = np.random.default_rng(20261102).normal(
    0, 1.0 / np.sqrt(DIM), size=(DIM, DIM))


def narrative(ctx: dict[str, Any], x: np.ndarray) -> ModuleState:
    """EMA over last K sensory embeddings — continuity channel."""
    hist = (ctx.get("history") or [])[-8:]
    emb = np.asarray(x, dtype=float)
    for i, past in enumerate(hist):
        w = GAMMA ** (len(hist) - i)
        emb = emb + w * np.asarray(past, dtype=float)
    emb = emb / (1.0 + sum(GAMMA ** i for i in range(1, len(hist) + 1)))
    # projeção fixa (não seed-por-ciclo): embeddings comparáveis entre
    # ciclos — pré-requisito do quilting point (convergência de variância).
    nvec = _W_NARRATIVE @ emb
    return ModuleState("narrative",
                       embedding=[round(float(v), 6) for v in nvec],
                       metadata={"history_len": len(hist),
                                 "narrative_form": f"ema{len(hist)}g{GAMMA}"})


def meaning_maker(ctx: dict[str, Any], nvec: np.ndarray) -> ModuleState:
    """Cosine(narrative, top-1 code index) → meaning_score + hint."""
    hit = ctx.get("meaning_hit") or {}
    score = hit.get("score")
    # correlate narrative energy with retrieval score
    energy = float(np.linalg.norm(nvec) / np.sqrt(DIM))
    ms = None
    if isinstance(score, (int, float)):
        ms = round(float(np.clip(0.5 * score + 0.5 * min(energy, 1.0), 0, 1)), 4)
    return ModuleState("meaning_maker",
                       metadata={"meaning_score": ms,
                                 "topic_hint": hit.get("name"),
                                 "retrieval_score": score})


def expectation(ctx: dict[str, Any], x: np.ndarray) -> ModuleState:
    """Ridge predict x_next from recent x's; pred_err vs current x."""
    hist = [np.asarray(h, dtype=float) for h in (ctx.get("history") or [])[-8:]]
    pred_err = None
    if len(hist) >= 3:
        X = np.stack(hist[:-1])
        Y = np.stack(hist[1:])
        lam = 1e-3
        A = np.linalg.solve(X.T @ X + lam * np.eye(DIM), X.T @ Y)
        x_next_hat = hist[-1] @ A
        pred_err = round(float(np.linalg.norm(x_next_hat - x) /
                               (np.linalg.norm(x) + 1e-8)), 4)
    return ModuleState("expectation",
                       metadata={"pred_err": pred_err,
                                 "history_used": len(hist)})


def imagination(
    ctx: dict[str, Any],
    x: np.ndarray,
    expectation_meta: dict[str, Any] | None = None,
) -> ModuleState:
    """Counterfactual INRC-gated projection (E3), pure numpy + optional 464D anchor."""
    from ..psychoanalysis.mesh_464d import Mesh464

    hist = [np.asarray(h, dtype=float) for h in (ctx.get("history") or [])[-8:]]
    x_arr = np.asarray(x, dtype=float)
    x_hat = None
    if len(hist) >= 3:
        X = np.stack(hist[:-1])
        Y = np.stack(hist[1:])
        lam = 1e-3
        A = np.linalg.solve(X.T @ X + lam * np.eye(DIM), X.T @ Y)
        x_hat = hist[-1] @ A

    inrc_ctx = ctx.get("inrc") or {}
    inrc_op = str(inrc_ctx.get("op") or "R")
    if inrc_op not in ("I", "N", "R", "C"):
        inrc_op = "R"
    gate_weights = {"I": 0.5, "N": 0.8, "R": 0.6, "C": 0.9}
    wo = gate_weights[inrc_op]

    anchor = ctx.get("mesh_anchor")
    bias64 = np.zeros(DIM, dtype=float)
    anchor_source = "none"
    if anchor is None and os.getenv("OMNI_MESH_ANCHOR_DB"):
        mesh = Mesh464()
        anchor = mesh.read_anchor()
    if isinstance(anchor, dict) and isinstance(anchor.get("vec"), list) and len(anchor["vec"]) == Mesh464.DIM:
        mesh = Mesh464()
        proj = mesh.project_64(np.asarray(anchor["vec"], dtype=np.float64))
        bias64 = proj / (float(np.linalg.norm(proj)) + 1e-8)
        anchor_source = str(anchor.get("source") or "sqlite")

    base = (0.5 * x_arr + 0.5 * x_hat) if x_hat is not None else x_arr
    x_imagine = np.clip(np.tanh(wo * base + 0.1 * bias64), -1.0, 1.0)
    pred_err_imagine = round(
        float(np.linalg.norm(x_imagine - x_arr) / (np.linalg.norm(x_arr) + 1e-8)),
        4,
    )
    rng = ctx.get("rng")
    seed_cycle = int(rng.integers(2**31)) if rng is not None else 0
    return ModuleState(
        "imagination",
        embedding=[float(f"{float(v):.12g}") for v in x_imagine],
        metadata={
            "pred_err_imagine": pred_err_imagine,
            "inrc_op": inrc_op,
            "anchor_source": anchor_source,
            "feedforward": x_hat is not None,
            "seed_cycle": seed_cycle,
            "expectation_pred_err": (expectation_meta or {}).get("pred_err"),
        },
    )


def sovereign_logic(
    ctx: dict[str, Any],
    expectation_meta: dict[str, Any] | None,
    imagination_meta: dict[str, Any] | None,
) -> ModuleState:
    """Fail-closed gate between expectation error (pe_0) and imagination (pe_1)."""
    pe_0 = (expectation_meta or {}).get("pred_err")
    pe_1 = (imagination_meta or {}).get("pred_err_imagine")
    if pe_0 is None or pe_1 is None or pe_1 < 0:
        gate = "open"
        final_pred_err = pe_0
        reduction_ratio = None
    elif pe_0 == 0.0:  # NOSONAR - exact zero/literal sentinel, not a measured-value equality
        gate = "pass"
        final_pred_err = 0.0
        reduction_ratio = 1.0
    else:
        reduction_ratio = round(float(pe_0 / (pe_1 + 1e-12)), 4)
        if pe_1 < pe_0 and reduction_ratio >= 1.0:
            gate = "pass"
            final_pred_err = pe_1
        else:
            gate = "open"
            final_pred_err = pe_0
    return ModuleState(
        "sovereign_logic",
        metadata={
            "gate": gate,
            "pe_0": pe_0,
            "pe_1": pe_1,
            "final_pred_err": final_pred_err,
            "reduction_ratio": reduction_ratio,
        },
    )


def sensory_feedback(cycle_id: str, stages: dict[str, ModuleState]) -> ModuleState:
    """Closure: error + meaning written back (reads sovereign_logic if present)."""
    sov = stages.get("sovereign_logic")
    if sov is not None and "final_pred_err" in (sov.metadata or {}):
        pred_err = sov.metadata.get("final_pred_err")
    else:
        pred_err = (stages.get("expectation") or ModuleState("")).metadata.get("pred_err")
    return ModuleState("sensory_feedback", metadata={
        "cycle_id": cycle_id,
        "pred_err": pred_err,
        "meaning_score": (stages.get("meaning_maker") or ModuleState("")).metadata.get("meaning_score"),
        "closed": True,
    })
