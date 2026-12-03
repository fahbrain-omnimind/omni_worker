# Basal vs Modulated Comparison: `2026-11-05` (PyTorch NF4) vs `2026-12-03` (GGUF Q4_0 `-ngl 99` + `cb_eval`)

- **Historical baseline (`2026-11-05`)**: `data/basal_vs_modulated_280turns_20261105.sqlite` (`280` turns: `70` BASAL + `70` MODULATED on `gemma-4-12B-it` and `gemma-4-E4B-it`, PyTorch/NF4 backend).
- **New run (`2026-12-03`)**: `data/basal_vs_modulated_280turns_20261203.sqlite` (`272` turns: `68` BASAL + `68` MODULATED on `google/gemma-4-26B-A4B-it-qat-q4_0-gguf` `:8098` and `google/gemma-4-E4B-it-qat-q4_0-gguf` `:8099`, both running simultaneously on GPU with `-ngl 99` on NVIDIA L4, `18570 / 23034 MiB` VRAM, zero OOM).
- **Structured summary**: `docs/results/basal_modulated_comparison_20261105_vs_20261203.json`.

## 1. Phase Summary (`BASAL` vs `MODULATED`)

| Series | Model | Phase | Turns | `chi_eff_mean` | Mean Latency (s) | Mean `gen_tokens` |
|---|---|---|---:|---:|---:|---:|
| **[DADO]** `2026-11-05` | `gemma-4-12B-it` | `BASAL` | 70 | 18.3304 | 67.17 | 420.4 |
| **[DADO]** `2026-11-05` | `gemma-4-12B-it` | `MODULATED` | 70 | 18.6251 | 78.96 | 398.1 |
| **[DADO]** `2026-12-03` | `gemma-4-26B-A4B-it-qat-q4_0-gguf` | `BASAL` | 68 | 14.9932 | 13.39 | 442.6 |
| **[DADO]** `2026-12-03` | `gemma-4-26B-A4B-it-qat-q4_0-gguf` | `MODULATED` | 68 | 14.9314 | 13.20 | 430.6 |
| **[DADO]** `2026-11-05` | `gemma-4-E4B-it` | `BASAL` | 70 | 15.7572 | 61.47 | 435.0 |
| **[DADO]** `2026-11-05` | `gemma-4-E4B-it` | `MODULATED` | 70 | 15.6385 | 76.19 | 433.6 |
| **[DADO]** `2026-12-03` | `gemma-4-E4B-it-qat-q4_0-gguf` | `BASAL` | 68 | 11.2581 | 16.33 | 421.3 |
| **[DADO]** `2026-12-03` | `gemma-4-E4B-it-qat-q4_0-gguf` | `MODULATED` | 68 | 10.1194 | 13.24 | 419.7 |

- **[DERIVADO]** **Latency speedup**: `26B-A4B` GGUF Q4_0 (`13.39s` BASAL / `13.20s` MODULATED) ran **5.0×–6.0× faster** than `2026-11-05` `12B` NF4 (`67.17s` / `78.96s`); `E4B` GGUF `-ngl 99` (`16.33s` / `13.24s`) ran **3.8×–5.8× faster** than `E4B` NF4 (`61.47s` / `76.19s`).
- **[DERIVADO]** **Chassis separation via `chi_eff_mean`**: preserved under GGUF+`cb_eval` (`26B-A4B`: `14.9932 / 14.9314` vs `E4B`: `11.2581 / 10.1194`), consistent with the NF4 baseline direction (`12B`: `18.3304 / 18.6251` vs `E4B`: `15.7572 / 15.6385`).

## 2. Methodological Limits & Instrumentation Fix

- **[LIMITE] Missing `swe_ood45`**: `/root/competition/ood45/tasks.jsonl` is not present in this container; the `2026-12-03` run executed the `68` shared turns per phase (`272` total vs `280` in `2026-11-05`).
- **[LIMITE] `erika_gguf_server.py` telemetry schema during `2026-12-03`**: in this run, `mps_ipr_mean=0.0`, `mps_pr_traj=1.0`, `mps_contract_drift=0.0`, `motor_velocity_mean=0.0`, `motor_unique_ratio=1.0`, and `motor_degenerate_flag=0` recorded default values because `erika_gguf_server.py` emitted `ipr_dim_mean` and `motor_norm` under different keys and did not compute `pr_traj`, `contract_drift`, or `worker_degen2` (`unique_ratio`/`degenerate_flag`). This has been instrumented in `src/omni_coworker/server/erika_gguf_server.py` immediately after this run for future batteries.
