# `kernel_daemon` — Loop de Coleta, Homeostase, Φ & Acoplamento / Kernel Daemon Loop

**pt-BR:** Daemon in-process do worker (`:8081`, cadência `OMNI_KERNEL_DAEMON_INTERVAL_S=60s`). Executa `collect_cycle → aggregate → publish` no barramento `shared_workspace` e mantém continuidade entre reinícios via `_rehydrate_state_from_store()`.

**English:** In-process daemon of the worker API (`:8081`, default 60 s cadence). Runs `collect_cycle → aggregate → publish` onto the `shared_workspace` bus and restores continuity across restarts via `_rehydrate_state_from_store()`.

## Módulos & Contratos / Modules & Contracts
- `scheduler.py` — `KernelDaemon`, `_run_cycle()`, `_rehydrate_state_from_store()`, `_build_coupling_snapshot()` (publica `kernel.cycle`, `kernel.coupling_snapshot` com `code_version`, `boot_ts`, `soma`, `homeostasis`, `vagus`, `wear`, `attractor`, `modulation`, `saturation`).
- `homeostasis.py` — `HomeostaticController.regulate()` com eixos separados `host_state` (CPU/RAM/disco) e `gpu_state`/`gpu_pressure` (VRAM), evitando sedação global do host por VRAM residente.
- `phi_meta.py` — Proxy de integração `phi_meta` + camada física de **Landauer** (`E_Landauer(T) = k_B·T_K·ln 2`, `e_landauer_j_per_bit`, `phi_integrated_bits`).
- `phi_iit.py` — Avaliação exata IIT 3.0 via PyPhi com `PARALLEL_*_EVALUATION=False` (serial no processo uvicorn para evitar deadlock de `os.fork()`).
- `regime.py` — Detector Page-Hinkley (`kernel.regime_shift`) sobre `cpu_percent`, `gpu_temp_c`, `vram_ratio`, `wear_rate_norm` e `attractor:<model>`.
- `collector.py`, `features.py`, `feedback.py`, `metastability.py`, `ignition.py`, `api.py` (`/kernel/daemon`).

## Tópicos Publicados / Published Bus Topics
`kernel.cycle`, `kernel.soma`, `kernel.homeostasis`, `kernel.gpu_wear`, `kernel.attractor`, `kernel.phi_layer`, `kernel.phi_meta`, `kernel.phi_iit`, `kernel.metastability`, `kernel.regime_shift`, `kernel.transcendent_dodecatiad`, `kernel.body_vector`, `kernel.workspace`, `kernel.self_review`, `kernel.coupling_snapshot`, `feedback.loop`.
