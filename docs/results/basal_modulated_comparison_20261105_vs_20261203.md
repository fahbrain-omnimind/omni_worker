# Comparação Basal vs Modulated: `2026-11-05` (PyTorch NF4) vs `2026-12-03` (GGUF Q4_0 `-ngl 99` + `cb_eval`)

- **Fonte histórica (`2026-11-05`)**: `data/basal_vs_modulated_280turns_20261105.sqlite` (`280` turnos: `70` BASAL + `70` MODULATED em `gemma-4-12B-it` e `gemma-4-E4B-it`, backend PyTorch/NF4).
- **Execução inicial (`2026-12-03`)**: `data/basal_vs_modulated_280turns_20261203.sqlite` (`272` turnos, pré-instrumentação de `ipr_mean`/`pr_traj`/`contract_drift`/`worker_degen2`).
- **Execução instrumentada (`2026-12-03_instrumented`)**: `data/basal_vs_modulated_280turns_20261203_instrumented.sqlite` (`272` turnos: `68` BASAL + `68` MODULATED em `google/gemma-4-26B-A4B-it-qat-q4_0-gguf` `:8098` e `google/gemma-4-E4B-it-qat-q4_0-gguf` `:8099`, ambos com `-ngl 99` simultâneos na NVIDIA L4, `18498–18556 / 23034 MiB` VRAM, zero OOM).
- **Resumo estruturado**: `docs/results/basal_modulated_comparison_20261105_vs_20261203.json`.

## 1. Resumo por Fase (`BASAL` vs `MODULATED` — `2026-11-05` vs `2026-12-03_instrumented`)

| Série | Modelo | Fase | Turnos | `chi_eff` | `ipr_mean` | `pr_traj` | `drift` | `UR` | `degen` | Latência (s) | `gen_tokens` |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **[DADO]** `2026-11-05` | `gemma-4-12B-it` | `BASAL` | 70 | 18.3304 | 0.064300 | 11.4023 | 0.8083 | 0.5990 | 5.71% | 67.17 | 420.4 |
| **[DADO]** `2026-11-05` | `gemma-4-12B-it` | `MODULATED` | 70 | 18.6251 | 0.064200 | 11.4036 | 0.7973 | 0.6188 | 5.71% | 78.96 | 398.1 |
| **[DADO]** `2026-12-03_inst` | `gemma-4-26B-A4B-Q4_0` | `BASAL` | 68 | 14.7371 | 0.008927 | 4.4905 | 1.0043 | 0.5737 | 4.41% | 13.44 | 443.8 |
| **[DADO]** `2026-12-03_inst` | `gemma-4-26B-A4B-Q4_0` | `MODULATED` | 68 | 14.8939 | 0.009198 | 4.3889 | 1.0051 | 0.5873 | 2.94% | 13.19 | 428.6 |
| **[DADO]** `2026-11-05` | `gemma-4-E4B-it` | `BASAL` | 70 | 15.7572 | 0.168600 | 16.4587 | 0.7813 | 0.6294 | 2.86% | 61.47 | 435.0 |
| **[DADO]** `2026-11-05` | `gemma-4-E4B-it` | `MODULATED` | 70 | 15.6385 | 0.165600 | 16.1630 | 0.7834 | 0.6335 | 2.86% | 76.19 | 433.6 |
| **[DADO]** `2026-12-03_inst` | `gemma-4-E4B-Q4_0` | `BASAL` | 68 | 10.6275 | 0.003440 | 4.0129 | 0.9798 | 0.6109 | 4.41% | 16.66 | 423.7 |
| **[DADO]** `2026-12-03_inst` | `gemma-4-E4B-Q4_0` | `MODULATED` | 68 | 10.6182 | 0.003027 | 4.0277 | 0.9863 | 0.6162 | 4.41% | 12.99 | 411.0 |

- **[DERIVADO]** **Ganho de latência**: `26B-A4B` GGUF Q4_0 (`13.44s` BASAL / `13.19s` MODULATED) foi **5.0×–6.0× mais rápido** que o `12B` NF4 de `2026-11-05` (`67.17s` / `78.96s`); `E4B` GGUF `-ngl 99` (`16.66s` / `12.99s`) foi **3.7×–5.9× mais rápido** que o `E4B` NF4 (`61.47s` / `76.19s`).
- **[DERIVADO]** **Separação de chassi**: `ipr_mean` separa `26B-A4B` (`0.00893 / 0.00920`) de `E4B` (`0.00344 / 0.00303`) por ~**2.8×**, acompanhado de `chi_eff_mean` (`14.74 / 14.89` vs `10.63 / 10.62`) e `motor_hidden_norm` (`50.44 / 49.97` vs `63.91 / 67.52`).
- **[DERIVADO]** **Degenerescência (`worker_degen2`)**: em `26B-A4B`, caiu de `4.41%` (`BASAL`) para `2.94%` (`MODULATED`).

## 2. Sub-braços (`2026-12-03_instrumented`)

| Modelo | Sub-braço | Turnos | `chi_eff` | `ipr_mean` | `pr_traj` | `drift` | `UR` | `degen` | Latência (s) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `26B-A4B-Q4_0` | `BASAL_PURE` | 68 | 14.7371 | 0.008927 | 4.4905 | 1.0043 | 0.5737 | 4.41% | 13.44 |
| `26B-A4B-Q4_0` | `M1_scale_minus_delta` | 17 | 14.4784 | 0.008231 | 4.4164 | 1.0025 | 0.5824 | 5.88% | 12.94 |
| `26B-A4B-Q4_0` | `M2_scale_plus_delta` | 17 | 14.2307 | 0.007900 | 4.2375 | 1.0026 | 0.5862 | 0.00% | 12.77 |
| `26B-A4B-Q4_0` | `M3_freud10d_inrc_kuramoto` | 17 | 15.6650 | 0.009803 | 4.3081 | 1.0085 | 0.5942 | 5.88% | 14.18 |
| `26B-A4B-Q4_0` | `M4_closed_loop_mps_motor` | 17 | 15.2016 | 0.010859 | 4.5935 | 1.0068 | 0.5866 | 0.00% | 12.89 |
| `E4B-Q4_0` | `BASAL_PURE` | 68 | 10.6275 | 0.003440 | 4.0129 | 0.9798 | 0.6109 | 4.41% | 16.66 |
| `E4B-Q4_0` | `M1_scale_minus_delta` | 17 | 11.5260 | 0.003359 | 4.2618 | 1.0038 | 0.6275 | 5.88% | 13.55 |
| `E4B-Q4_0` | `M2_scale_plus_delta` | 17 | 10.9762 | 0.003599 | 4.1797 | 1.0056 | 0.5910 | 5.88% | 11.66 |
| `E4B-Q4_0` | `M3_freud10d_inrc_kuramoto` | 17 | 9.7397 | 0.002459 | 3.5800 | 0.9413 | 0.6474 | 0.00% | 13.73 |
| `E4B-Q4_0` | `M4_closed_loop_mps_motor` | 17 | 10.2310 | 0.002692 | 4.0893 | 0.9946 | 0.5989 | 5.88% | 12.99 |

## 3. Limites Metodológicos

- **[LIMITE] `swe_ood45` ausente**: `/root/competition/ood45/tasks.jsonl` não existe neste container; a rodada `2026-12-03` executou os `68` turnos compartilhados por fase (`272` totais vs `280` em `2026-11-05`).
- **[LIMITE] Escala diferente de `ipr_mean`, `pr_traj` e `drift` entre PyTorch e `cb_eval`**: no PyTorch (`2026-11-05`), `pr_traj` e `ipr_mean` eram calculados ao longo da trajetória de tokens gerados; no `llama-server+cb_eval` (`2026-12-03_instrumented`), são calculados sobre a matriz `(n_layers, hidden_dim)` capturada pelo callback `cb_eval`, e `motor_velocity_mean` permanece `0.0` (requer série temporal por token).
