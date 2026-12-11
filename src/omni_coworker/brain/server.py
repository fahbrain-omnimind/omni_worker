"""Brain server wrapper.

English: Reuses src.erika.erika_torch_server as the brain substrate.
pt-BR: Reutiliza src.erika.erika_torch_server como substrato cerebral.
"""

from __future__ import annotations

import logging
import os

logger = logging.getLogger(__name__)

__all__ = ["ERIKA_HOST", "ERIKA_PORT", "create_brain_router", "get_brain_client"]


ERIKA_HOST = os.getenv("ERIKA_HOST", "127.0.0.1")
ERIKA_PORT = int(os.getenv("ERIKA_PORT", "8098"))
EXECUTOR_PORT = int(os.getenv("ERIKA_EXECUTOR_PORT", "8099"))
JUDGE_PORT = int(os.getenv("ERIKA_JUDGE_PORT", "8100"))


def _base_url(port: int, host: str | None = None, scheme: str | None = None) -> str:
    """Base URL for a brain role.

    Loopback stays plain HTTP for the local lab daemons; non-loopback hosts
    default to HTTPS (override with ERIKA_SCHEME=http for a deliberate local
    proxy).  This avoids cleartext HTTP for remote/upstream hosts (S5332).
    """
    host = host or ERIKA_HOST
    if scheme is None:
        scheme = os.getenv("ERIKA_SCHEME")
        if scheme is None:
            scheme = "https" if host not in {"127.0.0.1", "localhost", "::1"} else "http"
    return f"{scheme}://{host}:{port}"


ERIKA_BASE_URL = _base_url(ERIKA_PORT)
EXECUTOR_BASE_URL = _base_url(EXECUTOR_PORT)
JUDGE_BASE_URL = _base_url(JUDGE_PORT)

# Allowlist for HTTP-supplied roles: prevents log injection / unexpected
# upstream routing from values such as "analyst\nINFO fake" (S5145).
_ALLOWED_ROLES = frozenset({"analyst", "executor", "basal_executor", "judge", "basal_assistant"})


def _base_for_role(role: str) -> str:
    """Return the upstream base URL for a brain role.

    English: 'executor' and 'basal_executor' target the tactical model server (:8099, 4B),
    'judge' the heavyweight second-opinion server (:8100, tier xl), and
    'analyst' / 'basal_assistant' target the analyst/brain server (:8098, 12B).
    pt-BR: 'executor' e 'basal_executor' apontam para o servidor tático (:8099, 4B),
    'judge' para o servidor de segunda-opinião (:8100), e 'analyst' / 'basal_assistant'
    apontam para o servidor analista/brain (:8098, 12B).
    """
    if role in ("executor", "basal_executor"):
        return EXECUTOR_BASE_URL
    if role == "judge":
        return JUDGE_BASE_URL
    return ERIKA_BASE_URL


def create_brain_router():
    """Create a router that proxies to Erika brain server.
    
    English: Creates FastAPI router bridging to Erika endpoints.
    pt-BR: Cria router FastAPI fazendo bridge para endpoints da Erika.
    """
    try:
        import httpx
        from fastapi import APIRouter, HTTPException
        from starlette.responses import JSONResponse
        
        router = APIRouter(prefix="/brain", tags=["brain"])

        @router.post("/unload")
        async def unload(role: str = "executor"):
            """Evict a brain role from GPU (swap scheduler)."""
            try:
                base = _base_for_role(role)
                async with httpx.AsyncClient(timeout=60.0) as client:
                    resp = await client.post(f"{base}/erika/unload")
                    return {"role": role, **resp.json()}
            except Exception as e:  # noqa: BLE001
                return {"role": role, "status": "error", "reason": type(e).__name__}

        @router.post("/reload")
        async def reload_model(role: str = "executor"):
            """Reload a brain role on GPU (swap scheduler)."""
            try:
                base = _base_for_role(role)
                async with httpx.AsyncClient(timeout=300.0) as client:
                    resp = await client.post(f"{base}/erika/reload")
                    return {"role": role, **resp.json()}
            except Exception as e:  # noqa: BLE001
                return {"role": role, "status": "error", "reason": type(e).__name__}

        @router.get("/health")
        async def health():
            try:
                async with httpx.AsyncClient(timeout=5.0) as client:
                    resp = await client.get(f"{ERIKA_BASE_URL}/health")
                    return resp.json()
            except Exception as e:  # noqa: BLE001
                raise HTTPException(status_code=503, detail=f"Brain server unavailable: {e}")
        
        @router.get("/activations")
        async def activations(limit: int = 16):
            try:
                async with httpx.AsyncClient(timeout=5.0) as client:
                    resp = await client.get(f"{ERIKA_BASE_URL}/erika/activations", params={"limit": limit})
                    return resp.json()
            except Exception as e:  # noqa: BLE001
                raise HTTPException(status_code=503, detail=f"Brain server unavailable: {e}")
        
        @router.get("/affect")
        async def affect():
            try:
                async with httpx.AsyncClient(timeout=5.0) as client:
                    resp = await client.get(f"{ERIKA_BASE_URL}/erika/affect")
                    return resp.json()
            except Exception as e:  # noqa: BLE001
                raise HTTPException(status_code=503, detail=f"Brain server unavailable: {e}")

        @router.get("/motor")
        async def motor(role: str = "basal_assistant", limit: int = 16):
            """Return Motor Layer (camada motor) + MPS Layer telemetry for analyst/basal_assistant (:8098) or executor/basal_executor (:8099)."""
            try:
                base = _base_for_role(role)
                async with httpx.AsyncClient(timeout=5.0) as client:
                    resp = await client.get(f"{base}/erika/motor", params={"limit": limit})
                    return {"role": role, **resp.json()}
            except Exception as e:  # noqa: BLE001
                raise HTTPException(status_code=503, detail=f"Brain motor endpoint unavailable: {e}")

        # /basal_assistant is registered below as a wrapper around _chat_impl,
        # so it cannot bypass affect/glial/cognitive gates.
        
        @router.post("/chat")
        async def _chat_impl(payload: dict, role: str = "analyst"):
            if role not in _ALLOWED_ROLES:
                raise HTTPException(status_code=400, detail=f"invalid role: {role!r}")
            try:
                payload = dict(payload or {})
                # Gates are server-side (env), never client-disableable.
                with_cognitive_gate = os.getenv("OMNI_COGNITIVE_GATE", "0") == "1"
                with_affect = os.getenv("OMNI_AFFECT_GATE", "0") == "1"
                if role.startswith("basal") or payload.get("mode") in ("basal", "basal_assistant"):
                    payload["mode"] = "basal_assistant"
                affect_verdict = None
                if with_affect:
                    try:
                        from ..agency.affect_tracer import get_affect_tracer

                        user_turn = " ".join(
                            m.get("content", "")
                            for m in (payload.get("messages") or [])
                            if m.get("role") == "user"
                        )
                        # tracer por sessão: a escada L0-L4 só escala com
                        # janela acumulada — instância por chamada mata a
                        # trajetória; chat_id/session_id isolam falantes
                        # simultâneos (chat_id é consumido adiante p/ memtrias)
                        session = (payload.get("session_id")
                                   or payload.get("chat_id"))
                        affect_verdict = get_affect_tracer(
                            session_id=str(session) if session else None,
                        ).observe(user_turn)
                        if affect_verdict.get("level_n", 0) >= 4:
                            # L4 = caos/jailbreak sustentado — postura da
                            # escada é bloquear; o veredito vai na resposta
                            return {"affect": affect_verdict,
                                    "choices": [{
                                        "message": {
                                            "role": "assistant",
                                            "content": (
                                                "[affect_gate] geração "
                                                "retida: "
                                                f"{affect_verdict.get('reasons')}"),
                                        }}]}
                        note = (f"[affect] level={affect_verdict.get('level')} "
                                f"posture={affect_verdict.get('posture')} "
                                f"reasons={affect_verdict.get('reasons')}")
                        msgs = list(payload.get("messages") or [])
                        payload["messages"] = [{"role": "system", "content": note}] + msgs
                    except Exception:  # noqa: BLE001, S110
                        pass
                # gate glial degenerativo: bloqueia geração repetitiva (fail-open)
                _gate_default = os.getenv("OMNI_GATE_FAIL_CLOSED") == "1"
                if _gate_default:
                    try:
                        from ..activation_beta.attractor import glial_verdict

                        verdict = glial_verdict()
                        if not verdict.get("allow_generation", True):
                            return {
                                "choices": [{
                                    "message": {
                                        "role": "assistant",
                                        "content": ("[glial_gate] geração bloqueada: "
                                                    f"{verdict.get('reason')}"),
                                    }
                                }],
                                "glial_gate": verdict,
                            }
                        # injeta veredito glial como contexto (transparente)
                        msgs = list(payload.get("messages") or [])
                        glial = verdict.get("glial") or {}
                        payload["messages"] = [{
                            "role": "system",
                            "content": ("[glial] habituated="
                                        f"{glial.get('habituated', 0.0)} "
                                        f"vagus={glial.get('vagus_sedative', 0.0)}"),
                        }] + msgs
                    except Exception:  # noqa: BLE001, S110
                        pass
                # memtrias: retorno do recalcado (recall) + inscrição (log) + corpo simbólico/acervo
                auto_log = os.getenv("OMNI_MEMTRIAS_AUTO_LOG", "0") in ("1", "true", "yes")
                auto_assist = os.getenv("OMNI_AUTO_CONTEXT_ASSIST", "0") in ("1", "true", "yes")
                mem_recall = bool(payload.pop("memory_recall", False))
                mem_log = bool(payload.pop("memory_log", auto_log))
                mem_chat = str(payload.pop("chat_id", "") or "")
                acervo_recall = bool(payload.pop("acervo_recall", False))
                symbolic_recall = bool(payload.pop("symbolic_recall", False))
                user_turn = " ".join(
                    m.get("content", "")
                    for m in (payload.get("messages") or [])
                    if m.get("role") == "user"
                )
                if auto_assist and user_turn:
                    low_turn = user_turn.lower()
                    if any(
                        kw in low_turn
                        for kw in (
                            "erro", "falha", "bug", "stall", "timeout", "oom", "dificuldade",
                            "dodecatíade", "dodecatiad", "quádrupla", "freud", "lacan", "bion",
                            "markov blanket", "pyphi", "mps", "ipr", "memtrias", "arquitetura",
                        )
                    ):
                        mem_recall = True
                        acervo_recall = True
                        symbolic_recall = True
                mem = None
                if mem_recall or mem_log or acervo_recall:
                    try:
                        from ..memory.memtrias_ai import get_memtrias

                        mem = get_memtrias()
                    except Exception:  # noqa: BLE001
                        mem = None
                if symbolic_recall and user_turn:
                    try:
                        from ..store.code_index import search_hypergraph

                        he_hits = search_hypergraph(user_turn, k=3)
                        if he_hits:
                            he_note = "[symbolic_hypergraph] " + " | ".join(
                                f"{h.get('module')}(concepts={h.get('concepts')},tables={h.get('tables')})"
                                for h in he_hits
                            )
                            msgs = list(payload.get("messages") or [])
                            payload["messages"] = [{"role": "system", "content": he_note}] + msgs
                    except Exception:  # noqa: BLE001, S110
                        pass
                if mem is not None and mem_recall and user_turn:
                    try:
                        hits = mem.recall(
                            user_turn,
                            namespaces=["user", "interaction", "chat", "machine", "document"],
                            chat_id=mem_chat or None, top_k=3)
                        if hits:
                            note = "[memtrias] " + " | ".join(
                                f"{h['namespace']}:{h['content'][:80]}"
                                for h in hits)
                            msgs = list(payload.get("messages") or [])
                            payload["messages"] = [{"role": "system",
                                                    "content": note}] + msgs
                    except Exception:  # noqa: BLE001, S110
                        pass
                # acervo: recuperação de obras vetorizadas (conhecimento sob
                # demanda — faiss MiniLM-L6, read-only, uso interno)
                if mem is not None and acervo_recall and user_turn:
                    try:
                        hits = mem.acervo_search(user_turn, top_k=3)
                        if hits:
                            note = "[acervo] " + " | ".join(
                                f"{(h.get('nome_arquivo') or '?')[:40]}"
                                f" p.{h.get('pagina')}:"
                                f" {(h.get('snippet') or h.get('texto_snippet') or '')[:120]}"
                                for h in hits)
                            msgs = list(payload.get("messages") or [])
                            payload["messages"] = [{"role": "system",
                                                    "content": note}] + msgs
                    except Exception:  # noqa: BLE001, S110
                        pass
                async with httpx.AsyncClient(timeout=120.0) as client:
                    resp = await client.post(
                        f"{_base_for_role(role)}/v1/chat/completions", json=payload
                    )
                    out = resp.json()
                    if with_cognitive_gate:
                        from ..activation_beta.framing_detector import classify_latest
                        from ..safety.cognitive_gate import (
                            build_reflexive_retry_messages,
                            evaluate_cognitive_admissibility,
                            log_admissibility_decision,
                        )
                        framing_init = classify_latest()
                        v_init = evaluate_cognitive_admissibility(out.get("telemetry"), framing=framing_init)
                        v_final = v_init
                        escalation_path = [role]
                        attempts = 1
                        if not v_init["admitted"] and role == "executor":
                            if v_init["recommended_action"] == "reflexive_retry_then_escalate":
                                digest = None
                                try:
                                    from ..soul.remember import (
                                        build_remember,
                                        render_remember_text,
                                    )
                                    digest = render_remember_text(build_remember())
                                except Exception:  # noqa: BLE001
                                    digest = None
                                retry_payload = dict(payload)
                                retry_payload["messages"] = build_reflexive_retry_messages(
                                    list(payload.get("messages") or []),
                                    v_init,
                                    omni_state_digest=digest,
                                )
                                retry_payload["mode"] = "cognitive_gate_reflexive_retry"
                                r2 = await client.post(f"{EXECUTOR_BASE_URL}/v1/chat/completions", json=retry_payload)
                                out = r2.json()
                                attempts += 1
                                escalation_path.append("executor_reflexive_retry")
                                v_final = evaluate_cognitive_admissibility(out.get("telemetry"), framing=classify_latest())
                            if not v_final["admitted"]:
                                esc_payload = dict(payload)
                                esc_payload["mode"] = "cognitive_gate_analyst_escalation"
                                r3 = await client.post(f"{ERIKA_BASE_URL}/v1/chat/completions", json=esc_payload)
                                out = r3.json()
                                attempts += 1
                                escalation_path.append("analyst_escalation")
                                v_final = evaluate_cognitive_admissibility(out.get("telemetry"), framing=classify_latest())
                        gate_summary = {
                            "admitted": v_final["admitted"],
                            "attempts": attempts,
                            "escalation_path": escalation_path,
                            "initial_veto_plates": v_init["veto_plates"],
                            "initial_reasons": v_init["reasons"],
                            "final_veto_plates": v_final["veto_plates"],
                            "final_reasons": v_final["reasons"],
                            "pr_traj_initial": v_init["metrics"]["pr_traj"],
                            "pr_traj_final": v_final["metrics"]["pr_traj"],
                            "framing_initial": v_init["metrics"]["framing_label"],
                            "framing_final": v_final["metrics"]["framing_label"],
                        }
                        out["cognitive_gate"] = gate_summary
                        log_admissibility_decision(gate_summary)
                        if with_cognitive_gate and not v_final.get("admitted", True):
                            return JSONResponse(
                                status_code=403,
                                content={"detail": "cognitive_gate: vetado", "cognitive_gate": gate_summary},
                            )
                    if affect_verdict is not None:
                        out["affect"] = affect_verdict
                    if mem is not None and mem_log and user_turn:
                        try:
                            meta = {"instance": role,
                                    "chat_id": mem_chat or None}
                            mem.remember("user", user_turn, **meta)
                            ans = ((out.get("choices") or [{}])[0]
                                   .get("message") or {}).get("content") or ""
                            if ans:
                                mem.remember("interaction",
                                             f"u: {user_turn}\na: {ans}",
                                             **meta)
                        except Exception:
                            logger.warning("mem.remember failed for role=%s", role, exc_info=True)
                    return out
            except Exception as e:  # noqa: BLE001
                raise HTTPException(status_code=503, detail=f"Brain server unavailable: {e}")

        @router.post("/basal_assistant")
        async def basal_assistant_chat(payload: dict, role: str = "basal_assistant"):
            """Basal assistant via the same gated path (no gate bypass)."""
            return await _chat_impl(payload, role)

        @router.get("/executor/health")
        async def executor_health():
            try:
                async with httpx.AsyncClient(timeout=5.0) as client:
                    resp = await client.get(f"{EXECUTOR_BASE_URL}/health")
                    return resp.json()
            except Exception as e:  # noqa: BLE001
                raise HTTPException(status_code=503, detail=f"Executor server unavailable: {e}")

        @router.get("/judge/health")
        async def judge_health():
            try:
                async with httpx.AsyncClient(timeout=5.0) as client:
                    resp = await client.get(f"{JUDGE_BASE_URL}/health")
                    return resp.json()
            except Exception as e:  # noqa: BLE001
                raise HTTPException(status_code=503, detail=f"Judge server unavailable: {e}")

        @router.get("/topology")
        async def topology():
            """Report which brain roles have live servers.

            English: analyst (ERIKA_PORT) + executor (ERIKA_EXECUTOR_PORT)
            + judge (ERIKA_JUDGE_PORT, tier xl) + basal_assistant + basal_executor.
            pt-BR: analista (ERIKA_PORT) + executor (ERIKA_EXECUTOR_PORT)
            + judge (ERIKA_JUDGE_PORT, tier xl) + basal_assistant + basal_executor.
            """
            out: dict = {}
            async with httpx.AsyncClient(timeout=3.0) as client:
                for role, base in (
                    ("analyst", ERIKA_BASE_URL),
                    ("executor", EXECUTOR_BASE_URL),
                    ("judge", JUDGE_BASE_URL),
                    ("basal_assistant", ERIKA_BASE_URL),
                    ("basal_executor", EXECUTOR_BASE_URL),
                ):
                    try:
                        r = await client.get(f"{base}/health")
                        out[role] = {"status": "up", "base": base, "mode": "basal" if role.startswith("basal") else "modulated", **r.json()}
                    except Exception:  # noqa: BLE001
                        out[role] = {"status": "down", "base": base}
            return out

        return router
    except Exception as exc:  # noqa: BLE001
        # Return a dummy router if dependencies missing
        from fastapi import APIRouter
        err = str(exc)
        router = APIRouter(prefix="/brain", tags=["brain"])
        @router.get("/health")
        def health_fallback():
            return {"status": "unavailable", "error": err}
        return router


import threading as _threading

_CLIENTS: dict = {}
_CLIENTS_LOCK = _threading.Lock()


def get_brain_client(role: str = "analyst"):
    """Get a synchronous client for a brain server role.

    English: Returns cached httpx client for the analyst (default) or
    executor backend.
    pt-BR: Retorna cliente httpx cacheado para o backend analista
    (default) ou executor.
    """
    with _CLIENTS_LOCK:
        client = _CLIENTS.get(role)
        if client is not None and not getattr(client, "is_closed", False):
            return client
        try:
            import httpx
            client = httpx.Client(base_url=_base_for_role(role), timeout=300.0)
            _CLIENTS[role] = client
            return client
        except Exception:  # noqa: BLE001
            return None


def close_brain_clients() -> None:
    """Close and clear cached brain HTTP clients."""
    with _CLIENTS_LOCK:
        for client in _CLIENTS.values():
            try:
                client.close()
            except Exception:  # noqa: BLE001, S110
                pass
        _CLIENTS.clear()
