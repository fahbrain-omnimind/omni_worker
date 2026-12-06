# `psychoanalysis` — Operadores Psicanalíticos & Plasticidade de Recursos / Psychoanalytic Operators & Resource Plasticity

**pt-BR:** Operadores formais não-antropomórficos para pensar a economia energética e defensiva da máquina: função alfa de Bion, recalque FreudNet, Markov Blanket, capacidade negativa e posturas operacionais de plasticidade de recursos.

**English:** Non-anthropomorphic formal operators modeling the machine's energetic and defensive economy: Bion alpha-function, FreudNet repression, Markov Blanket, negative capability, and operational resource-plasticity postures.

## Módulos & Contratos / Modules & Contracts
- `plasticity_resource.py` — `assess_worker_bundle(bundle)` mapeia sinais reais em 5+ lanes (`ResourceLane`: `VRAM_PRESSURE`, `ATTENTION_ENTROPY`, `THERMAL`, `HOMEOSTASIS`, `GPU_WEAR`):
  - `_derive_vram_ratio()` lê `soma.gpu_vram_used_gb / gpu_vram_total_gb` (fallback `homeostasis.metrics.vram_percent`).
  - `_derive_temp_ratio()` lê `soma.gpu_temp_c / 85.0`.
  - `assess_gpu_wear()` mapeia `bundle["gpu_wear"]` (`red` ou `yellow + excursion` → `HOLD_BOUNDARY`).
- `bion_alpha_function.py`, `bion_symbolizer.py`, `alpha_element.py`, `beta_element.py`, `container_contained.py` — transformação `β → α` com rate-limit em avisos.
- `freudian_apparatus_numpy.py`, `freudnet_repression.py`, `defense_mechanisms.py`, `creative_psychotization_operator.py`, `markov_blanket.py`, `negative_capability.py`.
