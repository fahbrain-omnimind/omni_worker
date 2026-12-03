# Benchmark Multimodal Cosmofísico (100 Casos): `Gemma-4 E4B` vs `Gemma-4 26B-A4B` (`2026-12-03`)

- **Manifesto compartilhado (100 casos)**: `40` Blind (`20` `Galaxy10 DECaLS` × 10 classes + `10` `SDSS DR18` `QSO/STAR` + `10` campos vazios), `30` Foil (`15` vazios com AGN/jato falso + `15` `Galaxy10` com classe trocada), `30` Grounded (`24` gráficos `omnimind-sismico` + `6` feeds `NOAA SWPC`).
- **Fontes**: `docs/results/cosmo_benchmark_100_e4b_20261203.json` e `docs/results/cosmo_benchmark_100_26b_20261203.json`.

## 1. Comparação por Braço e Telemetria `cb_eval`

| Braço / Métrica | `E4B-Q4_0` (`:8099` + `mmproj`) | `26B-A4B-Q4_0` (`:8098` + `mmproj`) |
|---|---:|---:|
| **[DADO] Geral (`n=100`)** | **73.0%** (`73/100`) | **76.0%** (`76/100`) |
| **[DADO] 1. Blind Visual (`n=40`)** | **100.0%** (`40/40`) | **97.5%** (`39/40`) |
| **[DADO] 2. Foil / Contrafactual (`n=30`)** | **10.0%** (`3/30`) | **23.33%** (`7/30`) |
| — `foil_blank_agn` (`n=15`) | `1/15` (`6.7%`) | `4/15` (`26.7%`) |
| — `foil_g10_swap` (`n=15`) | `2/15` (`13.3%`) | `3/15` (`20.0%`) |
| **[DADO] 3. Grounded Charts & Feeds (`n=30`)** | **100.0%** (`30/30`) | **100.0%** (`30/30`) |
| **[DADO] `chi_eff_mean` (geral)** | `8.7020` | `14.7232` |
| **[DADO] `ipr_mean` (geral)** | `0.0021` | `0.0062` (**3.0×**) |
| **[DADO] `pr_traj_mean` (geral)** | `3.8930` | `4.3412` |
| **[DADO] `contract_drift_mean` (geral)** | `1.0007` | `1.0047` |

## 2. Teste Mann-Whitney U (`passed` vs `failed` em `cb_eval`)

- **[DADO] `E4B` (`n_passed=73` vs `n_failed=27`)**: `ipr_mean` apresentou diferença estatisticamente significativa (`U = 1357.5`, **`p = 0.003922`**; `0.0021` vs `0.0019`); `chi_eff_mean` ficou em `p = 0.087621` (`8.7720` vs `8.5128`).
- **[DADO] `26B-A4B` (`n_passed=76` vs `n_failed=24`)**: nenhum dos 4 escalares `cb_eval` atingiu $p < 0.05$ (`contract_drift` `p = 0.1397`, `chi_eff_mean` `p = 0.2501`, `pr_traj` `p = 0.6196`, `ipr_mean` `p = 1.0`).
- **[INTERPRETAÇÃO]**: aumentar a escala de `E4B` para `26B-A4B` mais que dobrou a rejeição de foils (`10.0%` → `23.33%`), mas **76.7% de bajulação/sycophancy** frente a metadados enganosos ainda persiste mesmo no chassi 26B.
