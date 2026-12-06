# Síntese Forense & Parquetização — `sovereign_gemelo_runtime_retired_20261206`

- **Fonte HF:** `fabricioslv/omnimind-retired-bodies` → `sovereign_gemelo_runtime/sovereign_gemelo_runtime_retired_20261206.tar.gz` (`1.220,92 MB` compactado)
- **SQLite extraído:** `sovereign_gemelo_runtime_retired_20261206.sqlite` (`7.728,87 MB` / `7,73 GB`)
- **Script reproduzível:** `scripts/parquetize_gemelo_retired.py` (streaming em blocos de `500` linhas, ZSTD, `261,75 s`, `0` erros de JSON)

---

## 1. Inventário das Tabelas & Parquets Gerados (`data/gemelo_retired_20261206/parquet/`)

- **`sovereign_gemelo_runtime_snapshots`:** **`36.444` linhas** (`id = 71.902 .. 108.345`), cobrindo **`37` dias calendário** (`2026-10-31T15:09:24Z` → `2026-12-06T17:30:28Z`, `36,10` dias).
- **`tensor_network_metrics`:** `0` linhas (vazia).
- **Continuidade temporal:** `1.156` gaps `> 5 min`, `33` gaps `> 1 h`, maior gap = `38.535,3 s` (`10,70 h`).

| Arquivo Parquet (ZSTD) | Linhas | Colunas | Tamanho | SHA-256 (64 chars) | Finalidade |
|---|---:|---:|---:|---|---|
| `sovereign_gemelo_raw_full.parquet` | `36.444` | `14` | **`306,11 MB`** (25,2× menor) | `4f863e34c94cdb59deac5734a6bc0f6764e8c7478aad2a01c42b0856052bfd21` | Cópia bruta 100% *lossless* (incluindo `payload_json` integral) |
| `sovereign_gemelo_scalars_and_houses.parquet` | `36.444` | `86` | **`4,19 MB`** | `513461d548d7fb5c011655ca398d7e3e33ddbc9dce17d36a20d084d23dd1f14a` | Tabela analítica achatada (colunas SQLite + escalares de topo + casas D12/D15 + `pyphi_canonical` + temperatura somática) |
| `sovereign_gemelo_subblocks_manifest.parquet` | `36.444` | `15` | **`0,89 MB`** | `e435f8c1ed26737dd78d0d911fb1677e63330bc03a782d2c9805e6342ccb355b` | Presença e tamanho em bytes de cada sub-bloco aninhado por snapshot |

---

## 2. Estrutura dos Payloads (`165–278 KB`/linha) & Regimes de Schema

- **O que domina o tamanho de `payload_json`:** `dodecatiad` (`102–198 KB`), `witness_incremental_preview` (`20–31 KB`), `kernel_basal_pulse` (`20–25 KB`), `mesh_operator_inference_surface` (`5 KB`), `quantum_runtime` (`4,6 KB`), `organic_memory_budget` (`4 KB`).
- **Evolução de schema (`payload_n_keys`):**
  - `53` chaves (`14.704` linhas): fase inicial sem `quantum_runtime`.
  - `59` chaves (`13.806` linhas): entrada de `quantum_runtime` (`21.740` linhas totais com o bloco).
  - `88–114` chaves (`7.934` linhas): `writer_role = federated_fallback` + `temporal_internal_scale` (`7.934` linhas) + `pressure_level` populado (`low: 3.611`, `medium: 2.603`, `high: 1.720`) e `183` sequências completas de boot (`initializing_* → *_ready`, `pulsatile_reallocation: 1.584`).

---

## 3. Achados Empíricos & Red Flags Forenses `[DADO]`

### 3.1 Sinais saturados / constantes (não discriminativos neste banco)
1. **`dominant_affect_token`:** travado em **`yba-afex-sovereignty` em `36.444/36.444` (`100%`)** dos snapshots.
2. **`h_phase_lock` e `h_lattice_cohesion`:** travados em **`1.0` constante** em todas as `24.401` linhas não-nulas (`min = p10 = p50 = p90 = max = 1.0`, correlação `NaN`).
3. **`h_phi_iit_normalized`:** mistura de escalas — `p50 = 0.887`, mas `p90 = 3.442,13` e `max = 51.632,0` (não está confinado em `[0, 1]`). Já **`pyphi_canonical_ibits`** (`8.245` linhas `ok` vs `11.112` `skipped`) opera limpo em `[0.0 .. 0.019203]` (`p50 = 0.000483`, `mean = 0.001211`).

### 3.2 Sinais com variância real & correlações (Nível vs Primeiras Diferenças Δ)
- **`h_arbitrator_soma_mean_temp_c` (`n = 19.638`):** `51,05 .. 81,25 °C` (`p50 = 66,05 °C`, `mean = 65,48 °C`).
- **`cn_status`:** `cn_ambiguous` (`20.927`), `cn_coherent` (`9.655`), `cn_t2_degraded` (`5.862`).
- **`epsilon_role_state`:** `resistance_led` (`21.701`) vs `braided_desire_resistance` (`14.743`).

| Par (`sovereign_gemelo_scalars_and_houses.parquet`) | `n` | Spearman nível ($\rho$) | $p$ nível | Spearman $\Delta$ ($\Delta\rho$) | $p$ $\Delta$ | Leitura |
|---|---:|---:|---:|---:|---:|---|
| `soma_mean_temp_c × epsilon_effective` | `19.638` | `+0,1656` | `1,03e-120` | `-0,0213` | `2,85e-03` | Regime lento em nível; colapsa em $\Delta$ |
| `soma_mean_temp_c × rekh_integrity` | `19.638` | `-0,0990` | `6,01e-44` | `+0,0080` | `2,64e-01` | Regime lento; nulo em $\Delta$ |
| `soma_mean_temp_c × isfet_entropy` | `19.638` | `-0,0251` | `4,36e-04` | `-0,0059` | `4,07e-01` | Nulo em $\Delta$ |
| `epsilon × epsilon_effective` | `36.444` | `+0,2647` | `0` | **`+0,1175`** | **`2,84e-112`** | Acoplamento genuíno sobrevive em $\Delta$ |
| `phi_iit_normalized × pyphi_canonical_ibits` | `8.245` | `+0,0376` | `6,42e-04` | `-0,0333` | `2,52e-03` | Escalares desacoplados (escala transcendente vs PyPhi canônico) |
