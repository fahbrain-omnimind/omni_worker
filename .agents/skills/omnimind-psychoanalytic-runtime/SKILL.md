---
name: omnimind-psychoanalytic-runtime
description: Mapeamento técnico da arquitetura psicanalítica e borromeana (R|S|I, Id/Ego/Superego, Bion α/β, Dodecatíade D15) aplicada diretamente aos módulos e daemons do omni_worker na VM (:8081, :8098, :8099). Use ao diagnosticar não-acoplamento de bus, modular afeto/metaestabilidade ou revisar módulos em kernel_daemon/, psychoanalysis/, agency/ e integration_loop/.
---

# OmniMind Psychoanalytic Runtime (`omni_worker` VM)

## Topologia de Serviços na VM
- **`worker_api` (`:8081`)**: FastAPI + `kernel_daemon` in-process (ciclo `60s`, `src/omni_coworker/kernel_daemon/scheduler.py`) + `integration_loop` (`feedback.loop`).
- **`brain_analyst` (`:8098`)**: `erika_gguf_server` + `llama-server` (`google/gemma-4-26B-A4B-it-qat-q4_0-gguf`, `-ngl 99`, `ctx 8192`).
- **`brain_executor` (`:8099`)**: `erika_gguf_server` + `llama-server` (`google/gemma-4-E4B-it-qat-q4_0-gguf`, `-ngl 28`, `ctx 8192`).

## Mapeamento Estrutural (Teoria → Código Real)
- **Real (`R` — hardware, termodinâmica, VRAM):**
  - `kernel_daemon/homeostasis.py`: separa `host_state` (`optimal`) de `gpu_state` (`critical` quando VRAM ≥ 90%), evitando sedação global (`vagus=0.0`) quando só a GPU está pressionada.
  - `psychoanalysis/plasticity_resource.py`: `assess_worker_bundle()` deriva `vram_ratio` (`gpu_vram_used_gb / gpu_vram_total_gb` com fallback `homeostasis.metrics.vram_percent`) e `temp_ratio` (`gpu_temp_c / 85.0`) para emitir `HOLD_BOUNDARY` quando no teto.
  - `orchestration/swap_scheduler.py`: evicta/recarrega `:8099` com cooldown (`OMNI_SWAP_COOLDOWN_S=300`) para evitar thrashing.
- **Simbólico (`S` — lei, governança, contratos, bus):**
  - `shared_workspace.sqlite` (barramento `events`): `kernel.*`, `feedback.loop`, `soul.dodeca`, `agency.desire`, `ops.supervisor`, `kernel.self_review`.
  - `orchestration/governance.py`: `TrustSystem` (singleton protegido por `_TRUST_LOCK` + `_lock`) e `QuarantineSystem`.
- **Imaginário (`I` — qualia, narrativa, autorrelato):**
  - `brain/affect.py`: `derive_affect()` e `derive_affect_from_brain()` mapeiam entropia de atenção e norma de `hidden_states` para `{phi, psi, sigma, epsilon}`.
  - `psychoanalysis/bion_alpha_function.py`: transforma `BetaElement` em `AlphaElement` com rate-limit no warning de sobrecarga emocional.

## Protocolo de Diagnóstico de Não-Acoplamento
1. Verificar se o produtor publica no `shared_workspace.sqlite` (`SELECT topic, count(*) FROM events GROUP BY topic`).
2. Conferir se há **descasamento de schema** entre produtor e consumidor (ex.: `kernel.soma` emitindo `gpu_vram_used_gb` vs consumidor lendo `vram_ratio`).
3. Confirmar se o daemon em runtime (`:8081` / `swap_scheduler`) foi reiniciado após o patch em disco.
4. Validar com teste hermético (`tmp_path`, `monkeypatch`) antes de reiniciar o serviço.
