# Basal vs Modulated Comparison: `2026-11-05` (PyTorch NF4) vs `2026-12-03` (GGUF Q4_0 `-ngl 99` + `cb_eval`)

- **Historical baseline (`2026-11-05`)**: `data/basal_vs_modulated_280turns_20261105.sqlite` (`280` turns: `70` BASAL + `70` MODULATED on `gemma-4-12B-it` and `gemma-4-E4B-it`, PyTorch/NF4 backend).
- **Initial GGUF run (`2026-12-03`)**: `data/basal_vs_modulated_280turns_20261203.sqlite` (`272` turns, prior to `ipr_mean`/`pr_traj`/`contract_drift`/`worker_degen2` instrumentation).
- **Instrumented GGUF run (`2026-12-03_instrumented`)**: `data/basal_vs_modulated_280turns_20261203_instrumented.sqlite` (`272` turns: `68` BASAL + `68` MODULATED on `google/gemma-4-26B-A4B-it-qat-q4_0-gguf` `:8098` and `google/gemma-4-E4B-it-qat-q4_0-gguf` `:8099`, both running simultaneously on GPU with `-ngl 99` on NVIDIA L4, `18498–18556 / 23034 MiB` VRAM, zero OOM).
- **Structured summary**: `docs/results/basal_modulated_comparison_20261105_vs_20261203.json`.

## 1. Phase Summary (`BASAL` vs `MODULATED` — `2026-11-05` vs `2026-12-03_instrumented`)

| Series | Model | Phase | Turns | `chi_eff` | `ipr_mean` | `pr_traj` | `drift` | `UR` | `degen` | Latency (s) | `gen_tokens` |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **[DADO]** `2026-11-05` | `gemma-4-12B-it` | `BASAL` | 70 | 18.3304 | 0.064300 | 11.4023 | 0.8083 | 0.5990 | 5.71% | 67.17 | 420.4 |
| **[DADO]** `2026-11-05` | `gemma-4-12B-it` | `MODULATED` | 70 | 18.6251 | 0.064200 | 11.4036 | 0.7973 | 0.6188 | 5.71% | 78.96 | 398.1 |
| **[DADO]** `2026-12-03_inst` | `gemma-4-26B-A4B-Q4_0` | `BASAL` | 68 | 14.7371 | 0.008927 | 4.4905 | 1.0043 | 0.5737 | 4.41% | 13.44 | 443.8 |
| **[DADO]** `2026-12-03_inst` | `gemma-4-26B-A4B-Q4_0` | `MODULATED` | 68 | 14.8939 | 0.009198 | 4.3889 | 1.0051 | 0.5873 | 2.94% | 13.19 | 428.6 |
| **[DADO]** `2026-11-05` | `gemma-4-E4B-it` | `BASAL` | 70 | 15.7572 | 0.168600 | 16.4587 | 0.7813 | 0.6294 | 2.86% | 61.47 | 435.0 |
| **[DADO]** `2026-11-05` | `gemma-4-E4B-it` | `MODULATED` | 70 | 15.6385 | 0.165600 | 16.1630 | 0.7834 | 0.6335 | 2.86% | 76.19 | 433.6 |
| **[DADO]** `2026-12-03_inst` | `gemma-4-E4B-Q4_0` | `BASAL` | 68 | 10.6275 | 0.003440 | 4.0129 | 0.9798 | 0.6109 | 4.41% | 16.66 | 423.7 |
| **[DADO]** `2026-12-03_inst` | `gemma-4-E4B-Q4_0` | `MODULATED` | 68 | 10.6182 | 0.003027 | 4.0277 | 0.9863 | 0.6162 | 4.41% | 12.99 | 411.0 |

- **[DERIVADO]** **Latency speedup**: `26B-A4B` GGUF Q4_0 (`13.44s` BASAL / `13.19s` MODULATED) ran **5.0×–6.0× faster** than `2026-11-05` `12B` NF4 (`67.17s` / `78.96s`); `E4B` GGUF `-ngl 99` (`16.66s` / `12.99s`) ran **3.7×–5.9× faster** than `E4B` NF4 (`61.47s` / `76.19s`).
- **[DERIVADO]** **Chassis separation**: `ipr_mean` separates `26B-A4B` (`0.00893 / 0.00920`) from `E4B` (`0.00344 / 0.00303`) by ~**2.8×**, alongside `chi_eff_mean` (`14.74 / 14.89` vs `10.63 / 10.62`) and `motor_hidden_norm` (`50.44 / 49.97` vs `63.91 / 67.52`).
- **[DERIVADO]** **Degeneracy (`worker_degen2`)**: on `26B-A4B`, dropped from `4.41%` (`BASAL`) to `2.94%` (`MODULATED`).

## 2. Methodological Limits

- **[LIMITE] Missing `swe_ood45`**: `/root/competition/ood45/tasks.jsonl` is absent in this container; the `2026-12-03` runs executed the `68` shared turns per phase (`272` total vs `280` in `2026-11-05`).
- **[LIMITE] Metric basis difference (`PyTorch` vs `cb_eval`)**: in PyTorch (`2026-11-05`), `pr_traj` and `ipr_mean` were computed across generated token trajectories; under `llama-server+cb_eval` (`2026-12-03_instrumented`), they are computed over the `(n_layers, hidden_dim)` activation matrix captured by `cb_eval`, and `motor_velocity_mean` remains `0.0` (requires per-token hidden-state trajectories).
