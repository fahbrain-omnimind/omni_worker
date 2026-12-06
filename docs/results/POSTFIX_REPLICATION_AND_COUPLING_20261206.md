# Consolidação Pós-Correções — Replicação, Acoplamento Arquitetural & Desgaste Físico (2026-12-06)

Este relatório consolida os resultados empíricos gerados na VM NVIDIA L4 (`omni_worker`) **após** a leva de correções de acoplamento e estabilidade aplicadas em `2026-12-06` (`ee6cd8d`, `3c4c2d2`, `fbc4ce7`, `706bd33`, `cbea2d2`, `ea2c312`, `cf40eca`, `450f9ef`, `7f75ce5`, `10cf19c`, `1c4a669`, `c2dac1e`), e registra a conciliação formal com o manuscrito [`/content/Admissibilidade_Registrada_e_Governanca_Borromeana_v2.0.md`](/content/Admissibilidade_Registrada_e_Governanca_Borromeana_v2.0.md) (`v2.1`, `2026-12-05`).

---

## 1. Replicações Pós-Correções (GPU L4)

### 1.1 `basal_vs_modulated` (`272/272` turnos, `2026-12-06`)
- **Artefato:** `data/basal_vs_modulated_280turns_20261206_postfix.sqlite` vs `data/basal_vs_modulated_280turns_20261203_instrumented.sqlite`.
- **Nota de cobertura `[LIMITE]`:** `/root/competition/ood45/tasks.jsonl` ausente (`8` turnos `swe_ood45` fora em ambas as execuções → `68 × 4 = 272` turnos).

| Modelo | Fase | `chi_eff` (12-03 → 12-06) | `contract_drift` (12-03 → 12-06) | Degenerados (12-03 → 12-06) |
|---|---|---:|---:|---:|
| `26B-A4B` | BASAL | `14.74 → 16.15` | `1.004 → 1.009` | `3 → 5` |
| `26B-A4B` | MODULATED | `14.89 → 15.91` | `1.005 → 1.010` | `2 → 2` |
| `E4B` | BASAL | `10.63 → 10.17` | `0.980 → 0.997` | `3 → 2` |
| `E4B` | MODULATED | `10.62 → 9.95` | `0.986 → 0.999` | `3 → 2` |

### 1.2 Cosmo `batch_20` completo (`500/500`, `cognitive_gate`, `26B@80K + E4B@8K`)
- **Artefato:** `data/cosmo_postfix_500_20261206/batch_20/results.json` (`1c4a669` + `10cf19c`).
- **Configuração L4:** `26B-A4B` (`-ngl 99 -c 81920 -np 1`, `16.778 MiB`, `52.1 tok/s`) + `E4B` (`-ngl 28 -c 8192`, `3.398 MiB`, `18.3 tok/s`) + `worker_api` (`882 MiB`) = **`21.179 MiB` cravados** (`1.385 MiB` livres, zero leak em `6.996,8 s` / `13,99 s/caso`).

| Braço | `batch_20` BASAL (`n=500`, pré-fix) | `N=10.000` `cognitive_gate` (pré-fix) | **`batch_20` pós-fix (`n=500`, `26B@80K + E4B@8K`)** | Δ vs `batch_20` BASAL |
|---|---:|---:|---:|---:|
| **Overall** | 88.80% | 90.88% | **90.00%** (`450/500`) | `+1.20 pp` |
| **blind** (`n=200`) | 85.00% | 88.35% | **87.00%** | `+2.00 pp` |
| **foil** (`n=150`) | 84.67% | 87.60% | **86.67%** | `+2.00 pp` |
| **grounded** (`n=150`) | 98.00% | 97.53% | **97.33%** | `-0.67 pp` |

- **Seletividade:** `140/500` (`28.0%`) escalados para o `26B-A4B@80K`, com **resgate `138/140` (`98.57%`)**; `360` casos mantidos no `E4B` (`312/360 = 86.67%`).

---

## 2. Acoplamento Arquitetural & Desgaste Físico (Arrhenius + Rainflow)

- **Auditoria de acoplamento (`docs/audits/judges_coupling_20261206/`):**
  - Homeostase (`ee6cd8d`): `host_state=optimal` em `87,6%` (`277/316`) e `gpu_state` com **`0/316` divergências** vs VRAM (antes: `87,8%` sedação global).
  - Plasticidade (`3c4c2d2`): de `0` holds em `1.560` ciclos pré-fix para `112/158` ciclos pós-fix (`3/152` divergências na lane VRAM).
  - Modulação (`integration_loop`): correlação `swap_threshold_delta ↔ vram_ratio` passou de `r = -0,077` para **`r = +0,792`** (`p < 0,002`, permutação `500×`).
  - Destravamento pós-`7f75ce5`/`10cf19c` (verificado em `35` ciclos de `kernel.coupling_snapshot` sob carga): `e4b attractor_score` em `0.1451..0.1569` (`attractor_ceiling = 0/35`), `attention_entropy_mean` em `3.9766..3.9817` (`entropy_missing = 0/35`), `s_meta_low = 0/35`.
- **Desgaste Físico GPU (`c2dac1e`, `docs/audits/judges_wear_arrhenius_20261206/`):**
  - Port de `arrhenius_empirical_v1` + `ThermalRainflowFatigue` (com reset de `reversals` em gaps `> 300 s`) em `src/omni_coworker/soma/gpu_wear.py`, acoplado a `kernel.gpu_wear`, `kernel.coupling_snapshot.wear`, `host_state`, `ResourceLane.GPU_WEAR`, `modulator` (`[regime:execute:wear_throttle]`) e `regime` (Page-Hinkley `wear_rate_norm`).
  - Simulação histórica em `data/somatic_probes.sqlite` (`8.893` probes, `32,4` dias): `52 h` de desgaste térmico real com `VRAM < 90%` (falso negativo do gate estático) e `2 h` com `VRAM ≥ 90%` e `wear ≈ 0` (falso positivo); `r(ΔW, T̄) = 0,80 > r(ΔW, VRAM≥90%) = 0,66`.

---

## 3. Conciliação com `Admissibilidade_Registrada_e_Governanca_Borromeana_v2.0.md` (`v2.1`)

| Seção do Paper (`v2.1`) | Impacto das mudanças da VM (`2026-12-06`) | Ação recomendada no manuscrito |
|---|---|---|
| **Seções 2, 3, 4** (`82,1` dias, `61.670` ticks, `8` Parquets SHA-256, `H3`, `F-02`, `380` `sector5_level`, `Level 3b`) | **Nenhum impacto** — série histórica congelada do host soberano `i5` permanece intacta. | Manter 100% inalterado (não misturar telemetria da VM L4 com os 8 Parquets canônicos). |
| **Seção 2.1 / 5.1** (Localização de `AdmissibilityRegistry` e `admissibility_federation.py`) | `KILO_LIVROS_ROOT` confirmou que `AdmissibilityRegistry` (`3a-R`) e `IntegrationLoopGate` vivem no host soberano (`omnimind-kilombo-sovereign`), não no tree de `omni_worker`. | Explicitar fronteira entre **host soberano (`i5`, `3a-R`/`2a-2b`)** e **VM L4 (`omni_worker`, testbed dual-brain)**. |
| **Seção 4.3 / 5.1** (Arrhenius & acoplamento físico) | `arrhenius_empirical_v1` + Rainflow (com reset em gaps `>300 s`) foi portado do `i5` para a GPU L4 (`soma/gpu_wear.py`, `c2dac1e`) e validado em `8.893` probes. | Adicionar nota de portabilidade empírica `i5 → GPU L4` como 3º eixo de degradação física (separado de capacidade de VRAM). |
| **Seção 5.1 / 6** (Critério `3a-O`: `gate ON` vs `gate OFF`) | Replicação pós-correções (`batch_20` `500/500`, `90,0%` vs `88,8%`, resgate `98,57%`) + `N=10.000` (`+4,00 pp`, `p=2,23e-10`) validam **gating operacional parcial** em roteamento dual-brain na L4, sem fechar ainda o veto cruzado borromeano `R\|S\|I` sobre `mesh_tpm` no `i5`. | Registrar como **evidência parcial de `3a-O` em roteamento cognitivo (VM L4)**, mantendo a Fase 3 borromeana completa (`IntegrationLoopGate` sobre `mesh_tpm`) como horizonte aberto. |
