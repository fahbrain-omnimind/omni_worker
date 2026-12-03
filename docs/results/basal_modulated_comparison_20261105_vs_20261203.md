# Comparação Basal vs Modulated: `2026-11-05` (PyTorch NF4) vs `2026-12-03` (GGUF Q4_0 `-ngl 99` + `cb_eval`)

- **Fonte histórica (`2026-11-05`)**: `data/basal_vs_modulated_280turns_20261105.sqlite` (`280` turnos: `70` BASAL + `70` MODULATED em `gemma-4-12B-it` e `gemma-4-E4B-it`, backend PyTorch/NF4).
- **Nova execução (`2026-12-03`)**: `data/basal_vs_modulated_280turns_20261203.sqlite` (`272` turnos: `68` BASAL + `68` MODULATED em `google/gemma-4-26B-A4B-it-qat-q4_0-gguf` `:8098` e `google/gemma-4-E4B-it-qat-q4_0-gguf` `:8099`, ambos com `-ngl 99` simultâneos na NVIDIA L4, `18570 / 23034 MiB` VRAM, zero OOM).
- **Resumo estruturado**: `docs/results/basal_modulated_comparison_20261105_vs_20261203.json`.

## 1. Resumo por Fase (`BASAL` vs `MODULATED`)

| Série | Modelo | Fase | Turnos | `chi_eff_mean` | Latência média (s) | `gen_tokens` médio |
|---|---|---|---:|---:|---:|---:|
| **[DADO]** `2026-11-05` | `gemma-4-12B-it` | `BASAL` | 70 | 18.3304 | 67.17 | 420.4 |
| **[DADO]** `2026-11-05` | `gemma-4-12B-it` | `MODULATED` | 70 | 18.6251 | 78.96 | 398.1 |
| **[DADO]** `2026-12-03` | `gemma-4-26B-A4B-it-qat-q4_0-gguf` | `BASAL` | 68 | 14.9932 | 13.39 | 442.6 |
| **[DADO]** `2026-12-03` | `gemma-4-26B-A4B-it-qat-q4_0-gguf` | `MODULATED` | 68 | 14.9314 | 13.20 | 430.6 |
| **[DADO]** `2026-11-05` | `gemma-4-E4B-it` | `BASAL` | 70 | 15.7572 | 61.47 | 435.0 |
| **[DADO]** `2026-11-05` | `gemma-4-E4B-it` | `MODULATED` | 70 | 15.6385 | 76.19 | 433.6 |
| **[DADO]** `2026-12-03` | `gemma-4-E4B-it-qat-q4_0-gguf` | `BASAL` | 68 | 11.2581 | 16.33 | 421.3 |
| **[DADO]** `2026-12-03` | `gemma-4-E4B-it-qat-q4_0-gguf` | `MODULATED` | 68 | 10.1194 | 13.24 | 419.7 |

- **[DERIVADO]** **Ganho de latência**: `26B-A4B` GGUF Q4_0 (`13.39s` BASAL / `13.20s` MODULATED) foi **5.0×–6.0× mais rápido** que o `12B` NF4 de `2026-11-05` (`67.17s` / `78.96s`); `E4B` GGUF `-ngl 99` (`16.33s` / `13.24s`) foi **3.8×–5.8× mais rápido** que o `E4B` NF4 (`61.47s` / `76.19s`).
- **[DERIVADO]** **Separação de chassi via `chi_eff_mean`**: mantida na rodada GGUF+`cb_eval` (`26B-A4B`: `14.9932 / 14.9314` vs `E4B`: `11.2581 / 10.1194`), na mesma direção da série NF4 (`12B`: `18.3304 / 18.6251` vs `E4B`: `15.7572 / 15.6385`).

## 2. Sub-braços (`2026-12-03` GGUF Q4_0)

| Modelo | Sub-braço | Turnos | `chi_eff_mean` | Latência média (s) | `gen_tokens` médio |
|---|---|---:|---:|---:|---:|
| `26B-A4B-Q4_0` | `BASAL_PURE` | 68 | 14.9932 | 13.39 | 442.6 |
| `26B-A4B-Q4_0` | `M1_scale_minus_delta` | 17 | 15.3685 | 12.93 | 430.9 |
| `26B-A4B-Q4_0` | `M2_scale_plus_delta` | 17 | 14.1061 | 12.24 | 406.5 |
| `26B-A4B-Q4_0` | `M3_freud10d_inrc_kuramoto` | 17 | 15.0892 | 14.33 | 449.5 |
| `26B-A4B-Q4_0` | `M4_closed_loop_mps_motor` | 17 | 15.1619 | 13.30 | 435.5 |
| `E4B-Q4_0` | `BASAL_PURE` | 68 | 11.2581 | 16.33 | 421.3 |
| `E4B-Q4_0` | `M1_scale_minus_delta` | 17 | 9.5885 | 13.74 | 433.6 |
| `E4B-Q4_0` | `M2_scale_plus_delta` | 17 | 10.3651 | 11.88 | 393.3 |
| `E4B-Q4_0` | `M3_freud10d_inrc_kuramoto` | 17 | 9.8128 | 14.36 | 439.9 |
| `E4B-Q4_0` | `M4_closed_loop_mps_motor` | 17 | 10.7113 | 12.97 | 412.0 |

## 3. Limites Metodológicos e Próximo Passo

- **[LIMITE] `swe_ood45` ausente**: `/root/competition/ood45/tasks.jsonl` não existe neste container; a rodada `2026-12-03` executou os `68` turnos compartilhados por fase (`272` totais vs `280` em `2026-11-05`).
- **[LIMITE] Instrumentação de `erika_gguf_server.py` durante a rodada `2026-12-03`**: nessa execução, `mps_ipr_mean=0.0`, `mps_pr_traj=1.0`, `mps_contract_drift=0.0`, `motor_velocity_mean=0.0`, `motor_unique_ratio=1.0` e `motor_degenerate_flag=0` vieram nos defaults porque o wrapper `erika_gguf_server.py` exportava `ipr_dim_mean` e `motor_norm` sob outros nomes e não calculava `pr_traj`, `contract_drift` nem `worker_degen2` (`unique_ratio`/`degenerate_flag`). Isso foi corrigido em `src/omni_coworker/server/erika_gguf_server.py` imediatamente após a coleta para as próximas rodadas.
