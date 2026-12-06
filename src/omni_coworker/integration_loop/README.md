# `integration_loop` — Ciclo de Integração & Modulação DETC / Integration Loop & DETC Modulator

**pt-BR:** Executa o ciclo de 8 estágios (`sensory_input` → `qualia` / `narrative` → `meaning_maker` → `expectation` → `imagination` → `sovereign_logic` → `sensory_feedback`) e deriva o pacote de modulação determinístico (`Modulation`) publicado em `feedback.loop`.

**English:** Runs the 8-stage integration cycle and derives the deterministic `Modulation` package published on `feedback.loop` for downstream consumers (`swap_scheduler`, `agent_orchestrator`, `curiosity`).

## Módulos & Contratos / Modules & Contracts
- `schema.py` — `ModuleState`, `CycleResult`, `Modulation` (inclui `recommendation`, `swap_threshold_delta`, `curiosity_boost`, `prompt_suffix`, `verify_trigger`, `verify_reason`, `low_smeta_streak`, `max_attractor_score`).
- `modulator.py` — `derive_modulation(cycle, bundle)`:
  - **DETC (`verify_trigger`):** ativa `[regime:verify]` e roteamento `analyst` quando `_max_attractor_score(att) > 0.35` ou `_LOW_SMETA_STREAK >= 3` (`s_meta < 0.02`).
  - **Wear vs Capacidade:** em `rec == "executor"`, prioriza `[regime:execute:wear_throttle]` quando `gpu_wear.gate.state == "red"` (degradação física) e `[regime:execute:gpu_throttle]` quando `homeostasis.gpu_state == "critical"` (capacidade VRAM).
  - **Posturas de recurso:** `HOLD_BOUNDARY` em `vram_pressure`, `thermal` ou `gpu_wear` soma `+0.05` a `swap_threshold_delta`.
- `loop.py` — `run_once(bundle)` alimenta `quilting.detect_quilting_point` e `PhylogeneticSignature.ingest_from_activation_windows()`.
- `store.py` (`data/integration_loop.sqlite`), `adapters.py`, `stages.py`, `feedback.py`, `consumer.py`, `bion_bridge.py`, `api.py`.
