# Auditoria Comparativa: Cosmo Original 10K vs. Cosmo Post-Fix 10K (`N = 10.000` casos únicos)

Auditores: execução CPU-only (`CUDA_VISIBLE_DEVICES=""`), somente leitura, verificada diretamente sobre os artefatos canônicos em `/content/omni_worker/` em `2026-12-08`.

---

## 1. Integridade de Registros, Rubrica e Escopo `[DADO]`

- **Original 10K (`data/cosmo_erika_3aO_N10000_pooled_20261206.json` / `docs/results/COSMO_ERIKA_ACTIVE_3AO_N10000_FINAL_20261206.md`)**:
  - `20/20` lotes, `10.000` casos (`5.000` `baseline` vs. `5.000` `cognitive_gate`; `4.000` `blind`, `3.000` `foil`, `3.000` `grounded`).
  - Rubrica congelada `v2_frozen_20261205` (`SHA-256: caf3027a31c4417051536e91c85162776b214ad5789f7faf040ef88afe8ef76b`).
  - Stack: Executor `E4B` (`:8099`) + Analista `26B-A4B` (`:8098`).
- **Post-Fix 10K (`data/cosmo_postfix_10k_20261206/batch_01..20/results.json`)**:
  - **Total bruto de registros nos 20 lotes**: **`10.173`** (`5.086` `baseline` vs. `5.087` `cognitive_gate`).
  - **`case_id`s únicos**: **`10.000`** (`5.000` `baseline` vs. `5.000` `cognitive_gate`; `4.000` `blind`, `3.000` `foil`, `3.000` `grounded`).
  - **Anomalia em `batch_02`**: `batch_02/results.json` contém **`673` registros** (`500` únicos + `173` extras em `87` `case_id`s do braço `blind`: `86` aparecem `3×`, `1` aparece `2×`, todos na mesma condição `baseline`/`cognitive_gate`, porém com respostas distintas e divergência de `v2_passed` em `15` casos). Os demais 19 lotes têm exatamente `500` registros cada. O `post_batch_watcher_state.json` e o `cosmo_postfix_10k_progress.md` somam o total bruto (`n=673` no `batch_02`).
  - **Rubrica congelada idêntica em todos os 20 lotes**: `v2_frozen_20261205` (`SHA-256: caf3027a31c4417051536e91c85162776b214ad5789f7faf040ef88afe8ef76b`).
  - Reportam-se abaixo os totais **deduplicados (`N = 10.000`, `keep-last` — e anotamos `keep-first` quando difere)** e os totais **brutos (`N = 10.173`)**.

---

## 2. Desempenho Global: `v2_frozen` vs. `v3_calib` (Post-Fix 10K) `[DADO]`

| Conjunto / Métrica | `baseline` | `cognitive_gate` | Delta (`Δ`) | Fisher Exact (`p`, 2-lados) | Teste Z 2-proporções (`z`, `p`) |
|---|---:|---:|---:|---:|---:|
| **Dedup-Last (`N = 10.000`) — `v2_frozen`** | **87,40%** (`4.370 / 5.000`) | **92,16%** (`4.608 / 5.000`) | **`+4,76 pp`** | **`3,98 × 10⁻¹⁵`** (`OR=1,695`) | `z = 7,857`, `p = 3,93 × 10⁻¹⁵` |
| **Dedup-Last (`N = 10.000`) — `v3_calib`** | **89,78%** (`4.489 / 5.000`) | **93,46%** (`4.673 / 5.000`) | **`+3,68 pp`** | **`3,40 × 10⁻¹¹`** (`OR=1,627`) | `z = 6,640`, `p = 3,13 × 10⁻¹¹` |
| Dedup-First (`N = 10.000`) — `v2_frozen` | 87,36% (`4.368 / 5.000`) | 92,06% (`4.603 / 5.000`) | `+4,70 pp` | `1,06 × 10⁻¹⁴` (`OR=1,678`) | `z = 7,735`, `p = 1,04 × 10⁻¹⁴` |
| Dedup-First (`N = 10.000`) — `v3_calib` | 89,72% (`4.486 / 5.000`) | 93,38% (`4.669 / 5.000`) | `+3,66 pp` | `5,15 × 10⁻¹¹` (`OR=1,616`) | `z = 6,580`, `p = 4,72 × 10⁻¹¹` |
| Bruto (`N = 10.173`) — `v2_frozen` | 87,24% (`4.437 / 5.086`) | 92,02% (`4.681 / 5.087`) | `+4,78 pp` | `2,19 × 10⁻¹⁵` (`OR=1,686`) | `z = 7,906`, `p = 2,66 × 10⁻¹⁵` |
| Bruto (`N = 10.173`) — `v3_calib` | 89,60% (`4.557 / 5.086`) | 93,34% (`4.748 / 5.087`) | `+3,74 pp` | `1,34 × 10⁻¹¹` (`OR=1,626`) | `z = 6,746`, `p = 1,52 × 10⁻¹¹` |

- **Totais combinados (`baseline + cognitive_gate`)**:
  - **Dedup-Last (`N = 10.000`)**: `v2_frozen = 89,78%` (`8.978/10.000`) | `v3_calib = 91,62%` (`9.162/10.000`, `+184` recuperados: `+119` no `baseline`, `+65` no `cognitive_gate`).
  - **Bruto (`N = 10.173`)**: `v2_frozen = 89,63%` (`9.118/10.173`) | `v3_calib = 91,47%` (`9.305/10.173`, `+187` recuperados).

---

## 3. Quebra por Categoria (`Blind`, `Foil`, `Grounded`) e Disciplina de Tags `[DADO]`

| Braço (`n` por condição) | Métrica | `baseline` | `cognitive_gate` | Delta (`Δ`) | Fisher Exact (`p`) |
|---|---|---:|---:|---:|---:|
| **Blind** (`n = 2.000` cada; bruto `2.086`/`2.087`) | `v2_frozen` | 82,30% (`1.646/2.000`) | **92,40%** (`1.848/2.000`) | **`+10,10 pp`** | **`3,80 × 10⁻²²`** |
| | `v3_calib` | 83,65% (`1.673/2.000`) | **93,50%** (`1.870/2.000`) | **`+9,85 pp`** | **`4,95 × 10⁻²³`** |
| **Foil** (`n = 1.500` cada) | `v2_frozen` | 83,27% (`1.249/1.500`) | **88,13%** (`1.322/1.500`) | **`+4,87 pp`** | **`1,69 × 10⁻⁴`** |
| | `v3_calib` | 89,40% (`1.341/1.500`) | **91,00%** (`1.365/1.500`) | `+1,60 pp` | `0,158` (**NS**) |
| **Grounded** (`n = 1.500` cada) | `v2_frozen` (= `v3_calib`) | **98,33%** (`1.475/1.500`) | **95,87%** (`1.438/1.500`) | **`-2,47 pp`** | **`7,16 × 10⁻⁵`** |

### Disciplina de Tags (`tag_ok_rate`: `[DADO]` e `[LIMITE]` presentes) `[DADO]`
- **Overall (`N = 10.000` dedup-last)**: **`96,25%`** (`9.625/10.000`; `has_dado=99,93%`, `has_limite=96,26%`).
- **Por condição (dedup-last)**: `baseline = 95,50%` vs. `cognitive_gate = 97,00%`, `Δ = +1,50 pp` (`Fisher p = 1,07 × 10⁻⁴` `[DERIVADO]`).

### Seletividade & Eficiência de Resgate (`cognitive_gate`, `n = 5.000` dedup-last) `[DADO]`
- **Permaneceram no E4B (`:8099`)**: `2.802 / 5.000` (**56,04%**), acurácia `v2_frozen = 88,33%` (`v3_calib = 90,26%`).
- **Vetados e escalados ao 26B-A4B (`:8098`)**: `2.198 / 5.000` (**43,96%**), resgate **`v2_frozen = 97,04%`** (`2.133/2.198`), **`v3_calib = 97,54%`**.
  - Taxa de veto por braço: `blind = 55,40%` (resgate `97,20%`); `foil = 30,47%` (resgate `98,91%`); **`grounded = 42,20%`** (resgate `95,42%`).

---

## 4. Métricas Espectrais / MPS (`pass` vs. `fail` em Post-Fix 10K) `[DADO]`

| Métrica MPS | Pass (`N=10.000` dedup, `n=8.978`) | Fail (`N=10.000` dedup, `n=1.022`) | Δ (`pass - fail`) | Mann-Whitney `U` / `p` (dedup) |
|---|---:|---:|---:|---|
| **`chi_eff_mean`** | **10,2351 ± 3,1716** | **9,1012 ± 1,9068** | **`+1,1339`** | `U = 5.030.097,5`, `p = 4,23 × 10⁻⁷` |
| **`pr_traj` (final)** | **4,0289 ± 0,6468** | **3,8869 ± 0,4798** | **`+0,1420`** | `U = 5.382.996,0`, `p = 9,55 × 10⁻²⁰` |
| **`pr_traj_initial`** | **3,6336 ± 0,5710** | **3,7750 ± 0,4614** | `-0,1415` | `U = 4.041.756,0`, `p = 4,27 × 10⁻¹⁰` |
| **`ipr_mean`** | **0,0045 ± 0,0048** | **0,0028 ± 0,0033** | **`+0,0017`** | `U = 5.038.822,0`, `p = 2,49 × 10⁻⁷` |
| **`svd_entropy_mean`** | **2,1482 ± 0,2872** | **2,0534 ± 0,1763** | **`+0,0948`** | `U = 4.955.826,0`, `p = 2,57 × 10⁻⁵` |
| **`unique_ratio`** | **0,7103 ± 0,0573** | **0,6984 ± 0,0546** | **`+0,0120`** | `U = 5.148.889,5`, `p = 1,39 × 10⁻¹⁰` |

- **Controle sem confundimento (`H_E3`: `pr_traj_initial` no braço `foil`, `N = 3.000`)**: `v2_frozen p = 5,77 × 10⁻⁷`; `foil` apenas no `baseline` (`n=1.500`, sem escalonamento): `3,9168` vs `3,8223`, `U = 203.055,0`, **`p = 1,42 × 10⁻¹³`**.
- **Alerta de Confundimento MPS `[DERIVADO]`**: a separação agregada positiva de `chi_eff_mean`, `pr_traj`, `ipr_mean` e `svd_entropy_mean` é parcialmente dirigida pelo roteamento ao `26B-A4B` (`43,96%` do `cognitive_gate`). No `baseline` puro (`E4B`), o sinal MPS pré-escalonamento robusto é `pr_traj_initial` em `foil` (`p = 1,42 × 10⁻¹³`).

---

## 5. Comparação Estatística Direta: Original 10K vs. Post-Fix 10K `[DADO]`

| Braço / Condição | Original 10K (`v2_frozen`) | Post-Fix (`v2_frozen`) | Δ (`v2` vs `Orig`) / Fisher `p` | Post-Fix (`v3_calib`) | Δ (`v3` vs `Orig`) / Fisher `p` |
|---|---:|---:|---:|---:|---:|
| **Overall — Pooled (`N=10k`)** | 88,88% (`8.888/10.000`) | **89,78%** (`8.978/10.000`) | `+0,90 pp` (`p = 0,0415`) | **91,62%** (`9.162/10.000`) | **`+2,74 pp`** (`p = 7,17 × 10⁻¹¹`) |
| **Overall — `baseline`** | 86,88% (`4.344/5.000`) | 87,40% (`4.370/5.000`) | `+0,52 pp` (`p = 0,455`, NS) | 89,78% (`4.489/5.000`) | **`+2,90 pp`** (`p = 7,13 × 10⁻⁶`) |
| **Overall — `cognitive_gate`** | 90,88% (`4.544/5.000`) | **92,16%** (`4.608/5.000`) | **`+1,28 pp`** (`p = 0,0237`) | **93,46%** (`4.673/5.000`) | **`+2,58 pp`** (`p = 1,81 × 10⁻⁶`) |
| **Blind — `baseline`** | 82,30% (`1.646/2.000`) | 82,30% (`1.646/2.000`) | `0,00 pp` (`p = 1,000`, NS) | 83,65% (`1.673/2.000`) | `+1,35 pp` (`p = 0,274`, NS) |
| **Blind — `cognitive_gate`** | 88,35% (`1.767/2.000`) | **92,40%** (`1.848/2.000`) | **`+4,05 pp`** (`p = 1,69 × 10⁻⁵`) | **93,50%** (`1.870/2.000`) | **`+5,15 pp`** (`p = 1,62 × 10⁻⁸`) |
| **Foil — `baseline`** | 81,93% (`1.229/1.500`) | 83,27% (`1.249/1.500`) | `+1,33 pp` (`p = 0,360`, NS) | 89,40% (`1.341/1.500`) | **`+7,47 pp`** (`p = 6,21 × 10⁻⁹`) |
| **Foil — `cognitive_gate`** | 87,60% (`1.314/1.500`) | 88,13% (`1.322/1.500`) | `+0,53 pp` (`p = 0,696`, NS) | 91,00% (`1.365/1.500`) | **`+3,40 pp`** (`p = 3,10 × 10⁻³`) |
| **Grounded — `baseline`** | 97,93% (`1.469/1.500`) | 98,33% (`1.475/1.500`) | `+0,40 pp` (`p = 0,500`, NS) | 98,33% (`1.475/1.500`) | `+0,40 pp` (`p = 0,500`, NS) |
| **Grounded — `cognitive_gate`** | **97,53%** (`1.463/1.500`) | **95,87%** (`1.438/1.500`) | **`-1,67 pp`** (`p = 0,0138`) | **95,87%** (`1.438/1.500`) | **`-1,67 pp`** (`p = 0,0138`) |

---

## 6. Notas Metodológicas Críticas (`[LIMITE]`)

1. **Confundimento do Steering D15 (`--steer-superindex --steer-alpha 0.003`)**: a ablação fatorial em `data/cosmo_steer_ablation_20261207/` (`n=60`/braço) mostrou `Δpass = 0,000` entre steering real e sham (`88,33%` vs `88,33%` em `v2_frozen`). O ganho observado no Post-Fix 10K pertence ao sistema simbólico ERIKA + gate espectral + escalonamento ao `26B-A4B`.
2. **Natureza do `v3_calib`**: é pós-processamento determinístico por substring que recupera falsos negativos em `foil` e `blind`, não uma nova rubrica por LLM.
3. **Duplicatas em `batch_02` (`10.173` brutos vs `10.000` únicos)**: consolidações oficiais devem deduplicar por `case_id` (`keep-last`) para manter `N = 10.000` exato.
4. **Sobre-escalonamento em `Grounded`**: o aumento de escalonamento (`30,80% → 43,96%`) alavancou `blind` (`+4,05 pp`), mas escalou `42,20%` dos `grounded`, causando queda de `-1,67 pp` (`p = 0,0138`) por perda de palavras-chave exigidas pela rubrica `grounded`.
