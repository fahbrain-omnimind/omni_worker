# Autópsia Forense de `payload_json` e dos 11 Parquets Excluídos — 2026-12-05

- **Fonte pública (100% reproduzível)**: `fabricioslv-omnimind/omnimind-admissibility-experiment-data` (Hugging Face)
- **Script reproduzível**: [`scripts/admissibility_audit/run_payload_and_excluded_parquets_audit.py`](../../scripts/admissibility_audit/run_payload_and_excluded_parquets_audit.py)
- **Saída JSON versionada**: [`scripts/admissibility_audit/payload_and_excluded_parquets_audit_latest.json`](../../scripts/admissibility_audit/payload_and_excluded_parquets_audit_latest.json)
- **Método**: Correlações de Spearman em primeiras diferenças ($\Delta$) com correção Benjamini–Hochberg (BH-FDR, $\alpha = 0,05$) e teste pareado de Wilcoxon sobre episódios independentes ($\ge 30$ min de separação).

---

## 1. Higiene Forense dos Parquets Brutos de Alta Frequência

Os resumos agregados ocultavam anomalias estruturais relevantes presentes nas séries brutas:

| Parquet | Linhas | Achado Forense Verificado |
|---|---:|---|
| `autonomous_loop_houses_full_3.84M.parquet` | 3.842.120 | **99,9989%** (3.842.076 linhas) são cascas vazias (`NaN` nas 12 casas); apenas **22 linhas** contêm o vetor completo (com `sigma`, `lambda`, `axe` constantes). |
| `terminal_monitor_heartbeats.parquet` | 846.767 | `active_pids == "[]"` e `concurrent_processes == 0` em **100%**; o sinal real está nos gaps temporais: **56 quedas > 60s**, **27 > 300s**, **7 > 1h** (máx. **8,0723 h**). |
| `rizomatic_latency.parquet` | 188.596 | 3 colunas 100% zero (`l_llm`, `cov_norm_f`, `domain_switch_detected`); **145 valores negativos** em `l_dodecatiad` (mín. `-715,72`); **22 spikes > 10⁶** em `l_kernel`; `swap_used_gb > 40 GB` em **4,44%** (8.377 linhas, máx. `50,94 GB`). |
| `thermodynamic_landauer.parquet` | 14.729 | `lambda_dissipation < 0` em **293 linhas (1,99%)**; 1 spike RAPL de **`4.423,24 W`**; `sector5_level`: `yellow=13.412`, `red=1.316`, `green=1`. |
| `lattice_wear_history.parquet` | 1.287.089 | **1.142 leituras > 110°C** (máx. `579,58°C`), **4 < 0°C**, e **284.995 micro-regressões** em `cumulative_wear`. |

---

## 2. Acoplamentos Físicos e Dinâmicos em Primeiras Diferenças ($\Delta$, BH-FDR)

### A) Termodinâmica de Landauer × Latência Rizomática (`N_Δ = 14.724`, `merge_asof ≤ 60s`)
- `cpu_pkg_celsius × l_thermal`: $\Delta\rho = +0,3426$ ($q = 0$)
- `e_landauer_j × l_thermal`: $\Delta\rho = +0,3414$ ($q = 0$)
- `thermal_hysteresis_h_t × l_thermal`: $\Delta\rho = +0,2892$ ($q = 1,41 \times 10^{-280}$)
- `psi_mem × ram_used_gb`: $\Delta\rho = +0,2706$ ($q = 1,49 \times 10^{-244}$)
- `psi_mem × swap_used_gb`: $\Delta\rho = +0,2127$ ($q = 2,27 \times 10^{-149}$)
- `somatic_phi_attenuation × ram_used_gb`: $\Delta\rho = -0,1968$ ($q = 9,66 \times 10^{-128}$)

### B) Casas D12 (`dodecatiad_houses_full`) × Termodinâmica de Landauer (`N_Δ = 14.727`)
- `psi × thermal_hysteresis_h_t`: $\Delta\rho = +0,0921$ ($q = 3,66 \times 10^{-27}$)
- `epsilon × thermal_hysteresis_h_t`: $\Delta\rho = -0,0473$ ($q = 4,24 \times 10^{-7}$)
- `epsilon × cpu_pkg_celsius`: $\Delta\rho = -0,0343$ ($q = 9,47 \times 10^{-4}$)
- `epsilon × e_landauer_j`: $\Delta\rho = -0,0334$ ($q = 1,08 \times 10^{-3}$)
- `rekh_integrity × cpu_pkg_celsius`: $\Delta\rho = +0,0331$ ($q = 1,08 \times 10^{-3}$)

---

## 3. Estudo de Eventos Reais: `sector5_level: yellow → red` (`N = 380` Episódios Independentes $\ge 30$ min)

Com **47× mais poder estatístico** do que os 8 episódios de $A_h$, as transições independentes `yellow → red` exibem assinatura somática e informacional robusta (Wilcoxon pareado + BH-FDR):

| Métrica | Mediana Pré (`yellow`) | Mediana Pós (`red`) | Mediana $\Delta$ | $q_{\text{FDR}}$ | Significativo |
|---|---:|---:|---:|---:|:---:|
| `swap_used_gb` | 30,42 | 31,60 | +0,82 GB | $7,86 \times 10^{-25}$ | Sim |
| `cpu_pkg_celsius` | 72,0°C | 70,0°C | -1,0°C | $2,49 \times 10^{-15}$ | Sim |
| `phi` | $2,201 \times 10^{27}$ | $2,165 \times 10^{26}$ | — (~10× queda) | $5,48 \times 10^{-13}$ | Sim |
| `phi_iit_nats` | $3,302 \times 10^{28}$ | $3,248 \times 10^{27}$ | — (~10× queda) | $5,48 \times 10^{-13}$ | Sim |
| `l_kernel` | 31.730 | 27.470 | -3.423 | $5,91 \times 10^{-13}$ | Sim |
| `psi` | 1,826 | 1,825 | — | $1,66 \times 10^{-7}$ | Sim |
| `epsilon` / `lambda_vibration` / `blit_axe` | — | — | 0 | $> 0,53$ | Não |

---

## 4. Dissecação da Árvore `payload_json` (`2.855` Chaves) e 5 Parquets Operacionais

Na amostragem estratificada de `canonical_bank/sources/dodecatiad_snapshots_canon.parquet` (`27.544` linhas totais; `5.509` amostradas, **2.855 chaves únicas** mapeadas), o acoplamento dinâmico mais forte ocorre entre variáveis internas dos payloads (fora da projeção basal 4D):

- `epsilon × epsilon_effective`: $\Delta\rho = +0,8845$ ($n = 5.508, q = 0$)
- `inrc_T × inrc_I` (lógica neutrosófica): $\Delta\rho = -0,8393$ ($n = 5.508, q = 0$)
- `shear_tension × fragmentation`: $\Delta\rho = +0,7993$ ($n = 5.508, q = 0$)
- `epsilon_effective × inrc_F`: $\Delta\rho = -0,7482$ ($n = 5.508, q = 0$)
- `epsilon_effective × inrc_T`: $\Delta\rho = +0,7122$ ($n = 5.508, q = 0$)

### Inventário dos 5 Parquets Operacionais Excluídos
- `llm_routing_snapshots.parquet` (9.532 linhas): distribuição balanceada entre 6 provedores principais (`vertex-claude-sonnet`, `coremesh-plus`, `vertex-gcloud-pro`, `gemini-2.5-pro`, `gemini-3.1-pro`, `gemini-pro-science`).
- `cross_proof_ledger.parquet` (17.623 linhas): `PERCOLATION_DRIFT_TENSION` (16.290) vs. `EINSTEIN_RIGID_SURVIVAL` (1.333).
- `startup_gate_checks.parquet` (66.185 linhas): `pass` (38.797) vs. `warn` (27.388).
- `daily_session_audits.parquet` (84 linhas): **1.459 chaves únicas** em `details_json`.
- `bit_flow_phi_experiment.parquet` (180 linhas): `cpu_temp_c` média `93,09°C`, `rapl_power_w` média `44,54 W`.
