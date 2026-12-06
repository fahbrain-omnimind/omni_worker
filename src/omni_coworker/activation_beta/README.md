# `activation_beta` — Atratores, Espectro MPS & Portão Glial / Attractors, MPS Spectrum & Glial Gate

**pt-BR:** Processa janelas de ativações dos servidores Erika/Gemma (`cb_eval` / PyTorch) para medir deriva de normas por camada, colapso de entropia de atenção, morfologia dendrítica e veredito glial contra degeneração.

**English:** Processes Erika/Gemma activation windows (`cb_eval` / PyTorch) to compute per-layer norm drift, attention-entropy collapse, dendritic morphology, and glial degeneration verdicts.

## Módulos & Contratos / Modules & Contracts
- `attractor.py` — `push(records)` (aceita `layers: [{norm}]` ou `hidden_norms: [...]`), `rehydrate()` (seed do tail `.jsonl` pós-restart), `features()` por modelo e `glial_verdict()`.
  - **Normalização por escala:** `drift_scale = max(10.0, 0.25 * norm_mean)`, evitando saturação artificial em `0.4` para modelos de norma elevada (ex. `E4B` com `norm_mean ≈ 117`).
  - `attractor_score = 0.6 * entropy_collapse + 0.4 * min(1.0, norm_drift_mean / drift_scale)`.
- `phi_layer.py` — Proxies informacionais e espectrais MPS por modelo (`eff_rank_mean`, `ipr_dim_mean`, `bond_dim_max_mean`).
- `spiking_glial.py` — Portão glial de habituação/sensibilização (`glial_gate`, fail-open ou fail-closed via `OMNI_GATE_FAIL_CLOSED=1`).
- `dendritic_morphology.py`, `dendritic_scan.py`, `hidden_spectral.py`, `neuroanatomy.py`, `framing_detector.py`, `attractor_bench.py`.
