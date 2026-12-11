"""ASGI app factory.

English: Unifies brain, agency, soul on :8080.
pt-BR: Unifica brain, agency, soul em :8080.
"""

from __future__ import annotations

import os

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from .brain.server import create_brain_router
from .safety.auth import AutonomousTokenManager, extract_bearer_token, is_protected_path
from .soul.api import router as soul_router

_SECURITY_HEADERS = {
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Referrer-Policy": "no-referrer",
    "Content-Security-Policy": (
        "default-src 'self'; "
        "script-src 'self' 'unsafe-inline' https://cdn.tailwindcss.com "
        "https://cdn.jsdelivr.net; "
        "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
        "font-src 'self' data: https://fonts.gstatic.com; "
        "img-src 'self' data:; "
        "connect-src 'self' http://127.0.0.1:8081 http://127.0.0.1:8099 "
        "http://localhost:8081 http://localhost:8099; "
        "frame-ancestors 'none'; "
        "base-uri 'self'; "
        "form-action 'self'"
    ),
}


def _apply_security_headers(response) -> None:
    for key, value in _SECURITY_HEADERS.items():
        response.headers[key] = value


def create_app(*, auth_enabled: bool | None = None) -> FastAPI:
    """Create the ASGI app.
    
    English: Mounts sub-routers and autonomous API token middleware.
    pt-BR: Monta sub-routers e middleware de autenticação autônoma.

    `auth_enabled=None` (padrão) significa: respeitar OMNI_API_AUTH e,
    na ausência da variável, habilitar auth (fail-closed). Isso corrige o
    factory aberto por padrão sem quebrar o que o CLI já faz.
    """
    if auth_enabled is None:
        auth_enabled = os.getenv("OMNI_API_AUTH", "1") not in (
            "0", "false", "False", "off", "OFF", "",
        )
    app = FastAPI(
        title="Omni-Gemma Lab-Agent Coworker",
        description="Omni-Gemma Lab-Agent Coworker — for Google Competitions (Machine Public Soul)",
        version="0.1.0"
    )
    auth_mgr = AutonomousTokenManager(enabled=auth_enabled)
    app.state.auth_manager = auth_mgr

    @app.middleware("http")
    async def _omni_auth_middleware(request: Request, call_next):
        if auth_mgr.enabled and is_protected_path(request.url.path):
            token = extract_bearer_token(request.headers)
            if not auth_mgr.verify(token):
                response = JSONResponse(
                    status_code=401,
                    content={"detail": "Unauthorized: missing or invalid Omni API token"},
                )
                _apply_security_headers(response)
                return response
        response = await call_next(request)
        _apply_security_headers(response)
        return response
    app.include_router(soul_router)
    try:
        app.include_router(create_brain_router())
    except Exception:  # noqa: BLE001, S110
        pass
    try:
        from .safety.supervisor import create_supervisor_router
        app.include_router(create_supervisor_router())
    except Exception:  # noqa: BLE001, S110
        pass
    try:
        from .shared_workspace.api import router as mesh_router
        app.include_router(mesh_router)
    except Exception:  # noqa: BLE001, S110
        pass
    try:
        from .kernel_daemon.api import router as kernel_router
        app.include_router(kernel_router)

        from .kernel_daemon.scheduler import KernelDaemon
        _daemon = KernelDaemon()

        @app.on_event("startup")
        async def _kernel_daemon_start() -> None:
            _daemon.start()

        @app.on_event("shutdown")
        async def _kernel_daemon_stop() -> None:
            await _daemon.stop()
    except Exception:  # noqa: BLE001, S110
        pass
    try:
        from .integration_loop.api import router as loop_router
        app.include_router(loop_router)

        from .integration_loop.loop import IntegrationLoop
        _loop = IntegrationLoop()

        @app.on_event("startup")
        async def _integration_loop_start() -> None:
            _loop.start()

        @app.on_event("shutdown")
        async def _integration_loop_stop() -> None:
            await _loop.stop()
    except Exception:  # noqa: BLE001, S110
        pass

    @app.get("/soma/probe")
    def soma_probe() -> dict:
        """Host telemetry snapshot (persisted to somatic store)."""
        from .soma.probe import probe_recorded
        return probe_recorded()

    @app.get("/agency/missions")
    def agency_missions() -> dict:
        """Teleology missions generated from current host pressure."""
        from .agency.teleology import compute_omega_teleology, generate_missions
        from .soma.probe import probe
        soma = probe()
        missions = generate_missions({"cpu_high": (soma.get("cpu_percent") or 0) > 80, "soma": soma})
        return {"missions": missions, "omega": compute_omega_teleology({"missions": missions})}

    @app.get("/safety/check")
    def safety_check(action: str = "read_file") -> dict:
        """Evaluate an action through permission matrix + constitutional gate."""
        from .safety.gate import evaluate_action
        from .safety.matrix import check_permission
        matrix_res = check_permission(action)
        gate_res = evaluate_action(action)
        matrix_ok = bool(matrix_res["allowed"]) if isinstance(matrix_res, dict) else bool(matrix_res)
        gate_ok = bool(gate_res["allowed"]) if isinstance(gate_res, dict) else bool(gate_res)
        return {
            "action": action,
            "allowed": matrix_ok and gate_ok,
            "matrix": matrix_res,
            "gate": gate_res,
        }

    @app.post("/safety/evaluate")
    def safety_evaluate(payload: dict) -> dict:
        """Evaluate an action + rich context through matrix + constitutional gate."""
        from .safety.gate import evaluate_action
        from .safety.matrix import check_permission
        action = str(payload.get("action") or "unknown")
        context = payload.get("context")
        ctx_dict = context if isinstance(context, dict) else None
        matrix_res = check_permission(action)
        gate_res = evaluate_action(action, ctx_dict)
        matrix_ok = bool(matrix_res["allowed"]) if isinstance(matrix_res, dict) else bool(matrix_res)
        gate_ok = bool(gate_res["allowed"]) if isinstance(gate_res, dict) else bool(gate_res)
        return {
            "action": action,
            "allowed": matrix_ok and gate_ok,
            "matrix": matrix_res,
            "gate": gate_res,
        }

    @app.post("/science/turn")
    def science_turn(payload: dict) -> dict:
        """Record a scientific CLI turn into shared_workspace (topic science.turn)."""
        from .shared_workspace import bus
        session_id = str(payload.get("session_id") or "cli")
        record = {
            "session_id": session_id,
            "agent": str(payload.get("agent") or "observer"),
            "input": str(payload.get("input") or "")[:4000],
            "output": str(payload.get("output") or "")[:4000],
            "telemetry": payload.get("telemetry") if isinstance(payload.get("telemetry"), dict) else {},
            "tool_calls": payload.get("tool_calls") if isinstance(payload.get("tool_calls"), list) else [],
        }
        evt = bus.publish("science.turn", record)
        return {"status": "recorded", "topic": "science.turn", "session_id": session_id, "event": evt}

    @app.post("/science/experiment/run")
    def science_experiment_run(payload: dict) -> dict:
        """Run a controlled scientific probe/cycle and publish to science.experiment."""
        from .shared_workspace import bus
        from .soma.probe import probe
        experiment = str(payload.get("experiment") or "soma_and_loop")
        soma = probe()
        loop_res = None
        if experiment in ("soma_and_loop", "integration_loop"):
            from .integration_loop.loop import run_once
            loop_res = run_once()
        result = {
            "experiment": experiment,
            "soma": soma,
            "loop": loop_res,
            "notes": str(payload.get("notes") or "")[:1000],
        }
        evt = bus.publish("science.experiment", result)
        return {"status": "ok", "experiment": experiment, "event": evt}

    @app.get("/safety/auth/status")
    def safety_auth_status() -> dict:
        """Non-secret metadata for autonomous/manual API authentication."""
        return auth_mgr.status()

    @app.post("/safety/token/rotate")
    def safety_token_rotate(payload: dict | None = None) -> dict:
        """Rotate the active session API token (autonomous or manual override)."""
        new_tok = None
        if isinstance(payload, dict) and payload.get("new_token"):
            new_tok = str(payload["new_token"])
        return auth_mgr.rotate(new_token=new_tok)

    @app.get("/safety/refusal_state")
    def safety_refusal_state() -> dict:
        """Current refusal episode state + transitions (A5)."""
        from .safety.refusal_state import current_state
        return current_state()

    @app.get("/safety/care")
    def safety_care(reason: str, state_uf: str | None = None, age: int | None = None) -> dict:
        """Escalate a mental-health / abuse concern through the territorial care path.
        
        English: Escalate a mental-health / abuse concern through the territorial care path.
        pt-BR: Escalar uma preocupação de saúde mental / abuso pelo caminho de cuidado territorial.
        """
        from .safety.care import escalate
        result = escalate(reason, state_uf=state_uf, age=age)
        return result

    @app.post("/dream/cycle")
    def dream_cycle() -> dict:
        """Run a dream cycle over the vectorized code corpus."""
        from .agency.dream import dream_cycle as _cycle
        return _cycle()

    @app.get("/curiosity/explore")
    def curiosity_explore(topic: str, k: int = 6) -> dict:
        """Explore a topic against the code index (curiosity mode)."""
        from .agency.curiosity import explore
        return explore(topic, k=k)

    @app.get("/kernel/status")
    def kernel_status() -> dict:
        """Rust kernel modules availability."""
        from .kernel_hooks.compute import kernel_status as _status
        return _status()

    @app.get("/kernel/sysmodules")
    def kernel_sysmodules() -> dict:
        """Active Python module set inside this live process (sys.modules).

        English: which modules are actually loaded — the activation set,
        not pip freeze (installed ≠ active). Mesh x-ray L2 layer.
        pt-BR: módulos realmente carregados — conjunto de ativação, não
        pip freeze (instalado ≠ ativo). Camada L2 do raio-X da malha.
        """
        import collections
        import sys
        pkgs: dict[str, int] = collections.Counter()
        natives: list[str] = []
        for name, mod in list(sys.modules.items()):
            pkgs[name.split(".")[0]] += 1
            f = getattr(mod, "__file__", None) or ""
            spec = getattr(mod, "__spec__", None)
            builtin = spec is not None and spec.origin == "built-in"
            if f.endswith((".so", ".pyd")) or builtin:
                natives.append(name)
        top = pkgs.most_common(40)
        return {
            "pid": __import__("os").getpid(),
            "n_modules": len(sys.modules),
            "top_packages": dict(top),
            "native_modules": sorted(natives),
            "scale": "sys.modules count [CAP]",
        }

    @app.get("/agency/dunker")
    def agency_dunker() -> dict:
        """Dunker/Soler 5-level psychoaffective architecture (canonical adapter)."""
        from .agency.dunker import dunker_architecture
        from .kernel_hooks.compute import affect_state
        from .kernel_hooks.host_state import build_host_state, collect_kernel_bundle
        from .soma.probe import probe
        kernel_state = None
        try:
            kernel_state = affect_state(build_host_state(soma=probe()))
        except Exception:  # noqa: BLE001, S110
            pass
        # P1 (OW-STU-019 §5b): alimenta os campos que ficavam vazios —
        # free_energy <- pred_err do integration loop; regime homeostático
        # e fragmentação topológica <- bundle kernel.cycle. [INTERPRETAÇÃO]
        free_energy = None
        psycho_metrics = None
        topo_metrics = None
        try:
            bundle = collect_kernel_bundle()
            mod = ((bundle.get("loop") or {}) if bundle else {}) or {}
            fe = mod.get("pred_err")
            if fe is not None:
                free_energy = float(fe)
            homeo = bundle.get("homeostasis") or {}
            if homeo:
                psycho_metrics = {"psychoanalytic_regime": homeo.get("state")}
            att = bundle.get("attractor") or {}
            if att:
                topo_metrics = {"topology_fragmentation": att.get("entropy_collapse", 0.0)}
        except Exception:  # noqa: BLE001, S110
            pass
        return dunker_architecture(
            kernel_state=kernel_state,
            psychoanalytic_metrics=psycho_metrics,
            topology_metrics=topo_metrics,
            free_energy=free_energy,
        )

    @app.get("/agency/witness")
    def agency_witness() -> dict:
        """Witness hash-chain: last entries + integrity verification."""
        from .agency.witness import read_witness, verify_witness

        chain = read_witness(limit=20)
        return {"entries": chain, "verify": verify_witness()}

    @app.get("/", include_in_schema=False)
    def root_dashboard():
        """Serve the 4-view Machine Public Soul & Supervisory Dashboard."""
        from pathlib import Path

        from fastapi.responses import HTMLResponse

        repo_root = Path(__file__).resolve().parents[2]
        # docs/index.html é o entrypoint canônico (linkado no README);
        # docs/dashboard.html virou stub de redirect — não servir aqui,
        # pois o refresh apontaria para /index.html (rota inexistente).
        for candidate in (
            repo_root / "docs" / "index.html",
            Path(__file__).parent / "soul" / "static" / "index.html",
        ):
            if candidate.exists():
                return HTMLResponse(  # NOSONAR - static repo-trusted template, no request reflection; CSP/nosniff/frame-options applied by _omni_auth_middleware
                    candidate.read_text(encoding="utf-8")
                )
        return HTMLResponse("<html><body><h1>Omni-Gemma Lab-Agent Coworker</h1></body></html>")

    @app.get("/data/dashboard/latest.json", include_in_schema=False)
    def dashboard_latest_json() -> dict:
        """Serve the exported real telemetry snapshot for the supervisory dashboard."""
        import json
        from pathlib import Path

        repo_root = Path(__file__).resolve().parents[2]
        for candidate in (
            repo_root / "data" / "dashboard" / "latest.json",
            repo_root / "docs" / "data" / "dashboard" / "latest.json",
        ):
            if candidate.exists():
                try:
                    return json.loads(candidate.read_text(encoding="utf-8"))
                except Exception:  # noqa: BLE001, S110
                    pass
        return {"source": "omni_worker real state", "error": "snapshot_not_generated"}

    return app
