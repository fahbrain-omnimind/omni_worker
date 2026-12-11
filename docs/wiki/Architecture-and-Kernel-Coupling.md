# Arquitetura & Acoplamento do Kernel / Architecture & Kernel Coupling

## 1. Topologia de Runtime (NVIDIA L4 `23.034 MiB`, `2026-12-06`)
| Serviço | Processo / Backend | Porta | Configuração | VRAM medida | Throughput |
|---|---|---:|---|---:|---:|
| **Analyst** | `erika_gguf_server` (`llama-server` + `cb_eval` + `mmproj`) | `:8098` | `gemma-4-26B-A4B-it-qat-q4_0-gguf`, `-ngl 99 -c 81920 -np 1` | `16.778 MiB` | `52,1 tok/s` |
| **Executor** | `erika_gguf_server` (`llama-server` + `cb_eval` + `mmproj`) | `:8099` | `gemma-4-E4B-it-qat-q4_0-gguf`, `-ngl 28 -c 8192` (offload parcial 28/42) | `3.398 MiB` | `18,3 tok/s` |
| **Worker API** | `omni-coworker serve --port 8081` | `:8081` | FastAPI + `kernel_daemon` (60 s) + `omni_code_index` FAISS 768D/384D | `882 MiB` | — |
| **Total L4** | — | — | **`21.179 MiB` cravados** (`1.385 MiB` livres, zero leak em 500 casos) | — | — |

*EN:* Legacy PyTorch NF4 (`erika_torch_server`) remains available as an alternative backend.

## 2. Crates Rust (PyO3) & Módulos Python de Acoplamento
- **Rust (`vendor/kernel/`):** `kernel_compute` (`affect.rs`, `transcendent_dodecatiad.rs` ordem canônica D12 `7dac9a3`), `freud10d`, `sovereign_kuramoto`, `desire_engine`.
- **Python (`src/omni_coworker/`):** `soma/gpu_wear.py` (Arrhenius + Rainflow), `kernel_daemon/scheduler.py` (`kernel.coupling_snapshot`, reidratação no boot `450f9ef`), `kernel_daemon/homeostasis.py` (split `host_state`/`gpu_state` `ee6cd8d`), `kernel_daemon/phi_iit.py` (PyPhi serial `cf40eca`), `integration_loop/modulator.py` (DETC + `wear_throttle`), `activation_beta/attractor.py` (`drift_scale` normalizado `7f75ce5`).

## 3. Instrumentação de Acoplamento (`kernel.coupling_snapshot`)
A cada ciclo de 60 s, `scheduler.py` grava um único snapshot alinhado no tempo em `shared_workspace.sqlite` com `code_version`, `boot_ts`, `soma`, `homeostasis`, `vagus`, `wear`, `attractor`, `s_meta`, `affect`, `modulation` e flags de `saturation` (`attractor_ceiling`, `s_meta_low`, `vagus_gpu_saturated`, `wear_gate_active`, `entropy_missing`).

*Links:* [scheduler.py](../blob/master/src/omni_coworker/kernel_daemon/scheduler.py) · [DEVIN.md (Coupling Audit)](../blob/master/docs/audits/CONSOLIDATED_PUBLIC_2026-12-11.md) · [KILO_GRAFO.md (Coupling Audit)](../blob/master/docs/audits/CONSOLIDATED_PUBLIC_2026-12-11.md)
