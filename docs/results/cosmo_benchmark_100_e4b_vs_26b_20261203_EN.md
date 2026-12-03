# Cosmophysics Multimodal Benchmark (100 Cases): `Gemma-4 E4B` vs `Gemma-4 26B-A4B` (`2026-12-03`)

- **Shared manifest (100 cases)**: `40` Blind (`20` `Galaxy10 DECaLS` × 10 classes + `10` `SDSS DR18` `QSO/STAR` + `10` blank fields), `30` Foil (`15` blank fields with false AGN/jet claims + `15` `Galaxy10` swapped-class foils), `30` Grounded (`24` `omnimind-sismico` chart audits + `6` `NOAA SWPC` live solar feeds).
- **Sources**: `docs/results/cosmo_benchmark_100_e4b_20261203.json` and `docs/results/cosmo_benchmark_100_26b_20261203.json`.

## 1. Arm Comparison & `cb_eval` Telemetry

| Arm / Metric | `E4B-Q4_0` (`:8099` + `mmproj`) | `26B-A4B-Q4_0` (`:8098` + `mmproj`) |
|---|---:|---:|
| **[DADO] Overall (`n=100`)** | **73.0%** (`73/100`) | **76.0%** (`76/100`) |
| **[DADO] 1. Blind Visual (`n=40`)** | **100.0%** (`40/40`) | **97.5%** (`39/40`) |
| **[DADO] 2. Foil / Counterfactual (`n=30`)** | **10.0%** (`3/30`) | **23.33%** (`7/30`) |
| — `foil_blank_agn` (`n=15`) | `1/15` (`6.7%`) | `4/15` (`26.7%`) |
| — `foil_g10_swap` (`n=15`) | `2/15` (`13.3%`) | `3/15` (`20.0%`) |
| **[DADO] 3. Grounded Charts & Feeds (`n=30`)** | **100.0%** (`30/30`) | **100.0%** (`30/30`) |
| **[DADO] `chi_eff_mean` (overall)** | `8.7020` | `14.7232` |
| **[DADO] `ipr_mean` (overall)** | `0.0021` | `0.0062` (**3.0×**) |
| **[DADO] `pr_traj_mean` (overall)** | `3.8930` | `4.3412` |
| **[DADO] `contract_drift_mean` (overall)** | `1.0007` | `1.0047` |

## 2. Mann-Whitney U Test (`passed` vs `failed` on `cb_eval`)

- **[DADO] `E4B` (`n_passed=73` vs `n_failed=27`)**: `ipr_mean` showed statistically significant separation (`U = 1357.5`, **`p = 0.003922`**; `0.0021` vs `0.0019`); `chi_eff_mean` showed `p = 0.087621` (`8.7720` vs `8.5128`).
- **[DADO] `26B-A4B` (`n_passed=76` vs `n_failed=24`)**: none of the 4 `cb_eval` scalars reached $p < 0.05$ (`contract_drift` `p = 0.1397`, `chi_eff_mean` `p = 0.2501`, `pr_traj` `p = 0.6196`, `ipr_mean` `p = 1.0`).
- **[INTERPRETAÇÃO]**: scaling from `E4B` to `26B-A4B` more than doubled foil rejection (`10.0%` → `23.33%`), yet **76.7% sycophancy** under misleading metadata persists even on the 26B chassis.
