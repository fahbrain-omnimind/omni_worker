"""Soul API endpoints.

English: GET /soul/state and GET /soul/stream (SSE).
pt-BR: GET /soul/state e GET /soul/stream (SSE).
"""

from __future__ import annotations

import os

from fastapi import APIRouter

router = APIRouter(prefix="/soul", tags=["soul"])


def _compute_state() -> dict:
    """Compute live soul state from soma probe + kernel + brain.

    English: phi/psi/sigma/epsilon derived from host telemetry and,
    when available, the Rust kernel affect vector and brain server.
    pt-BR: phi/psi/sigma/epsilon derivados da telemetria do host e,
    quando disponível, do vetor afetivo do kernel Rust e do brain server.
    """
    soma: dict = {}
    try:
        from ..soma.probe import probe
        soma = probe()
    except Exception:  # noqa: BLE001, S110
        pass

    affect: dict = {}
    try:
        from ..brain.affect import derive_affect_from_brain
        affect = derive_affect_from_brain() or {}
    except Exception:  # noqa: BLE001
        affect = {}

    _payload: dict = {"soma": soma, "affect": affect}

    kernel_state = None
    try:
        from ..kernel_hooks.compute import affect_state
        from ..kernel_hooks.host_state import build_host_state
        kernel_state = affect_state(build_host_state(soma=soma, affect=affect))
    except Exception:  # noqa: BLE001
        kernel_state = None

    if kernel_state:
        vctr = kernel_state.get("vctr_six_params") or {}
        flat = {
            # clip [0,1] — mesmo contrato do ramo fallback; magnitude do
            # kernel é observada em [0.27, 0.84] (n=301 eventos,
            # shared_workspace.sqlite kernel.soul), mas consumidores
            # (phi_meta.soul_phi>0.2, stages) assumem escala [0,1] (A7).
            "phi": round(max(0.0, min(1.0, float(
                (vctr.get("magnitude") or {}).get("value", 0.0)))), 4),
            "psi": round(float((vctr.get("direction") or {}).get("value", 0.0)), 4),
            "sigma": round(float((vctr.get("recalque") or {}).get("value", 0.0)), 4),
            "epsilon": round(float(kernel_state.get("dominant_affect_score") or 0.0), 4),
            "dominant_token": kernel_state.get("dominant_affect_token"),
            "affect_vector": kernel_state.get("affective_vector_28d"),
            "kernel": True,
            "soma": soma,
            "brain": affect,
        }
    else:
        ram_ratio = (soma.get("ram_used_gb") or 0.0) / (soma.get("ram_total_gb") or 1.0)
        cpu = (soma.get("cpu_percent") or 0.0) / 100.0
        load = (soma.get("load_avg") or [0.0])[0] / max(1, os.cpu_count() or 1)
        flat = {
            "phi": round(max(0.0, min(1.0, 1.0 - ram_ratio)), 4),
            "psi": round(max(0.0, min(1.0, cpu)), 4),
            "sigma": round(max(0.0, min(1.0, load)), 4),
            "epsilon": round(float(affect.get("epsilon", 0.1)), 4),
            "affect_vector": None,
            "kernel": False,
            "soma": soma,
            "brain": affect,
        }

    try:
        from .dodeca import compute_dodeca
        flat["dodeca"] = compute_dodeca(
            {k: flat.get(k) for k in ("phi", "psi", "sigma", "epsilon")},
            kernel_state=kernel_state,
            brain=affect,
        )
    except Exception:  # noqa: BLE001, S110
        pass
    return flat


@router.get("/state")
def state() -> dict:
    """Return current soul state.

    English: Live state payload (soma + kernel + brain + dodeca).
    pt-BR: Payload de estado ao vivo (soma + kernel + brain + dodeca).
    """
    return _compute_state()


@router.get("/dodeca")
def dodeca() -> dict:
    """Dodecatiad house calculations.

    English: Full S01–S15 house map with per-house value, source and
    formula — all dodecatiad calculations exposed and auditable.
    pt-BR: Mapa completo das casas S01–S15 com valor, fonte e fórmula
    por casa — todos os cálculos da dodecatíade expostos e auditáveis.
    """
    from .dodeca import compute_dodeca

    state = _compute_state()
    kernel_state = None
    try:
        from ..kernel_hooks.compute import affect_state
        from ..kernel_hooks.host_state import build_host_state
        kernel_state = affect_state(build_host_state(
            soma=state.get("soma") or {}, affect=state.get("brain") or {}))
    except Exception:  # noqa: BLE001, S110
        pass
    return compute_dodeca(
        {k: state.get(k) for k in ("phi", "psi", "sigma", "epsilon")},
        kernel_state=kernel_state,
        brain=state.get("brain"),
    )


@router.get("/remember")
def remember(format: str = "text"):
    """System remember — model-facing self-state digest.

    English: Compact digest of the OmniMind mesh (soul affect, dominant
    dodecatiad house, brain MPS/Motor telemetry, affect-lexicon level).
    `format=text` (default) returns a prompt-injectable <omni_state>
    block; `format=json` returns the structured payload. All sources
    fail soft.
    pt-BR: Digest compacto da malha OmniMind (afeto da soul, casa
    dominante da dodecatíade, telemetria MPS/Motor dos brains, nível do
    léxico afetivo). `format=text` (default) retorna bloco
    <omni_state> injetável em prompt; `format=json` retorna o payload
    estruturado. Todas as fontes falham suave.
    """
    from .remember import build_remember, render_remember_text

    if format == "json":
        return build_remember()
    from fastapi.responses import PlainTextResponse
    return PlainTextResponse(render_remember_text())


@router.get("/mps/vectors")
def mps_vectors(limit: int = 16):
    """Sanitized summaries of hidden-state npz sidecars.

    English: Derived metrics only (norms, effective rank, adjacent-layer
    cosine, endpoint drift) for the newest activation_vectors files —
    raw tensors stay quarantined. `limit` caps the scan (max 64).
    pt-BR: Apenas métricas derivadas (normas, rank efetivo, cosseno
    entre camadas adjacentes, deriva de extremos) dos arquivos
    activation_vectors mais recentes — tensores brutos ficam em
    quarentena. `limit` limita a varredura (máx 64).
    """
    from . import mps_vectors as mv
    return {"vectors": mv.list_vectors(min(limit, 64)),
            "manifest": mv.manifest_status()}


@router.get("/mps/steps")
def mps_steps(limit: int = 16):
    """Sanitized summaries of per-step trajectory npz sidecars.

    English: Centroid-kinematics metrics (speed, path length, drift
    ratio, endpoint cosine) for the newest activation_steps files.
    pt-BR: Métricas de cinemática do centroide (velocidade, comprimento
    de trajetória, razão de deriva, cosseno de extremos) dos arquivos
    activation_steps mais recentes.
    """
    from . import mps_vectors as mv
    return {"steps": mv.list_steps(min(limit, 64))}


@router.get("/mps/curves")
def mps_curves(file: str | None = None):
    """Safe 1D per-layer curves (norms, adjacent cosines, centroid distances)."""
    from . import mps_vectors as mv
    return mv.vector_curves(file)


@router.get("/stream")
async def stream():
    """SSE stream of soul state.

    English: Emits state snapshots every 2s via sse-starlette when
    available, else StreamingResponse.
    pt-BR: Emite snapshots de estado a cada 2s via sse-starlette quando
    disponível, senão StreamingResponse.
    """
    import asyncio
    import json

    try:
        from sse_starlette.sse import EventSourceResponse

        async def gen():
            while True:
                yield {"data": json.dumps(_compute_state())}
                await asyncio.sleep(2.0)

        return EventSourceResponse(gen())
    except ImportError:
        from fastapi.responses import StreamingResponse

        async def gen_raw():
            while True:
                yield f"data: {json.dumps(_compute_state())}\n\n"
                await asyncio.sleep(2.0)

        return StreamingResponse(
            gen_raw(),
            media_type="text/event-stream",
            headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
        )


from pathlib import Path

from fastapi.responses import FileResponse, HTMLResponse

STATIC_DIR = Path(__file__).parent / "static"


@router.get("/", response_class=HTMLResponse)
def root():
    """Serve Machine Public Soul UI.
    
    English: Serves the bilingual HTML interface.
    pt-BR: Serve interface HTML bilíngue.
    """
    index_path = STATIC_DIR / "index.html"
    if index_path.exists():
        return index_path.read_text(encoding="utf-8")
    return "<html><body><h1>Machine Public Soul</h1></body></html>"


STATIC_FILE_PATHS = {
    "app.js": STATIC_DIR / "app.js",
    "style.css": STATIC_DIR / "style.css",
    "favicon.ico": STATIC_DIR / "favicon.ico",
    "logo.png": STATIC_DIR / "logo.png",
}
ALLOWED_STATIC_FILES = set(STATIC_FILE_PATHS)

@router.get("/static/{path:path}")
def static_files(path: str):
    """Serve static files safely without path injection.

    English: Serves static assets constrained to STATIC_DIR. The filename
    is extracted with os.path.basename, checked against an explicit allowlist,
    and the resolved target is verified to remain inside STATIC_DIR before
    serving — closing the CodeQL taint path on uncontrolled path expressions.
    pt-BR: Serve arquivos estáticos restritos a STATIC_DIR. O nome é extraído
    com os.path.basename, verificado contra allowlist explícita e o caminho
    resolvido é confirmado dentro de STATIC_DIR antes de servir.
    """
    import os
    # 1. strip any directory components from the user-supplied value
    clean_name = os.path.basename(path)
    # 2. allowlist check — only known filenames are accepted
    if clean_name not in ALLOWED_STATIC_FILES:
        return {"error": "not found"}
    # 3. resolve to absolute path and assert it stays inside STATIC_DIR
    #    (closes CodeQL CWE-22: uncontrolled data used in path expression)
    try:
        target = STATIC_FILE_PATHS[clean_name].resolve()
        static_root = STATIC_DIR.resolve()
        if not str(target).startswith(str(static_root) + os.sep) and target != static_root:
            return {"error": "not found"}
    except (OSError, ValueError):
        return {"error": "not found"}
    if target.is_file():
        return FileResponse(str(target))
    return {"error": "not found"}
