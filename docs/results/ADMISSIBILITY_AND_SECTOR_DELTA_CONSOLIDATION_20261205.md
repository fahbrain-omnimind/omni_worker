# Consolidação da Auditoria de Admissibilidade, Block-CV (`[F-02]`), Setores (D12/D13/D15/Rust) e Primeiras Diferenças ($\Delta$, §7.6) — 2026-12-05

**Estatuto epistêmico:** todas as medições abaixo são **`[DADO]`** reproduzido diretamente dos Parquets originais no Hugging Face (`fabricioslv-omnimind/omnimind-admissibility-experiment-data` e `fabricioslv/omnimind-retired-parquets`), sob correção **Benjamini-Hochberg FDR** (`q_fdr`). Scripts reprodutíveis em [`scripts/admissibility_audit/`](../../scripts/admissibility_audit/).

---

## 1. Reprodução Independente do Scan de 12 Casas (`run_12_houses_full_scan.py`)
- Executado em diretório isolado contra `dodecatiad_snapshots_canon.parquet` (`N = 27.544`, HF público).
- **Paridade numérica 100%** com `d12_full_houses_empirical_scan_latest.json` (única variação de `1,6×10⁻¹³` relativo IEEE-754 em `phi_iit_nats.std`).
- **Variância efetiva**: `10/12` casas variam; `aleph_resonance = 0,5` (`std = 0`) e `plitogenic_contradiction = 0,1` (`std = 0`) são constantes nesse recorte.
  - **Causa-raiz auditada no código basal (`omnimind-kilombo-sovereign`):** `plitogenic_contradiction=0.1` era literal *hardcoded* na construção da tríade (`integration_loop.py:7629`); `aleph_resonance` permanecia no *default* `0,5` porque `integration_loop.py:7369` chamava `read_module_state("quantum_sovereignty")` (retornando `np.ndarray` sem `.metadata`, silenciado no `except`) em vez de `get_module_state`.

---

## 2. Auditoria Rigorosa de `[F-02]` sob Block-CV e Controle Não-Linear (`run_f02_block_cv_audit.py`)
Fonte: `f02_block_cv_audit_latest.json` (`N = 27.544`, ordenado por `(ts, cycle)`).

| Modelo | Random 5-fold CV ($R^2$) | Contiguous 5-fold Block-CV ($R^2$) |
|---|---:|---:|
| `cycle_only` (linear) | `0,54614` | `0,01546` |
| `12_houses_only` (linear) | `0,17180` | **`-1,82667`** |
| `cycle_plus_12_houses` (linear) | `0,63590` ($\Delta = +0,08976$) | `0,12383` (folds c/ var > 0 todos negativos) |
| `qbins_50_cycle_only` | `0,98389` | `0,62571` |
| `qbins_50_cycle + 12_houses` | `0,98397` (**$\Delta = +0,00008$**) | resíduo Block-CV: **`-0,00910`** |

- **Predição binária de `near_ah` (Block-CV, taxa base `0,09236`):** `cycle_only` (`ROC-AUC = 0,81592`, `PR-AUC = 0,59154`), `12_houses_only` (`ROC-AUC = 0,57856`, `PR-AUC = 0,14440`), `cycle_plus_12_houses` **degrada** (`ROC-AUC = 0,79362`, `PR-AUC = 0,27712`).
- **Conclusão `[F-02]`:** **Refutado** como evidência de predição de época $A_h$ além de `cycle`; o ganho `+0,08977` decorria de *random-split* + especificação linear.

---

## 3. Estrutura Modular Par-a-Par (D12 / D13 / D15 / Rust Shadow)
- **Python D12+3 (`dodecatiad_houses_full.parquet`, `N = 35.921` ciclos únicos):**
  - **Módulo A (6 setores):** `{epsilon, maat_balance, isfet_entropy, rekh_integrity, seshet_record, zeta_void}` (`maat × isfet` $\rho = -0,9944$, $\Delta\rho = -0,9980$; `rekh × seshet` $\Delta\rho = +0,8373$; `epsilon × maat` $\Delta\rho = +0,7788$).
  - **Módulo B (2 setores):** `{lambda_vibration, blit_axe}` ($\rho = -0,9637$, $\Delta\rho = -0,9562$).
  - **Singletons:** `phi`, `psi`, `sigma`, `omega_teleology`, `gamma_flow`.
- **Rust Shadow (`rust_shadow_houses_full.parquet`, `N = 11.596` ciclos):** `0` casas constantes (`aleph`, `sigma`, `psi` com variância real); todas as `11` casas unificam-se em **1 super-módulo** (`sigma × aleph` $\rho = +0,9112, \Delta\rho = +0,8725$; `blit_axe × maat` $\Delta\rho = +0,9235$).
- **D13 (`kernel_basal_clean.parquet`, `N = 135.537`):** `Δphi_ecosystem × Δd13_kernel_mean` ($\Delta\rho = +0,5862$), `Δd12_functional_mean × Δd13_kernel_mean` ($\Delta\rho = +0,5564$, $q_{\mathrm{FDR}} = 0$).
- **D15 (`aegis_d15_sanitized.parquet`, `N = 307.207`):** tétrade dinâmica em $\Delta$ `{d15_1, d15_2, d15_8, d15_9}` (`Δd15_8 × Δd15_9` $\Delta\rho = -0,4308$).
- **D27:** **NÃO LOCALIZADO** nos repositórios Hugging Face auditados.

---

## 4. Fechamento Confirmatório §7.6 ($\Delta\text{wear} \times \Delta\Phi$) e Divisão Somática em $\Delta$
Cruzamento `hysteresis_full.parquet × kernel_basal_clean.parquet` (`10 s`, `N = 53.389`) + `dodecatiad_houses_full × multi_lattice_history` (`N = 14.066`):
- **`cumulative_wear × phi_ecosystem`:** nível $\rho = +0,5699 \to \Delta\rho = +0,0244$ ($q = 3,05\times 10^{-8}$) — **colapso de ~95%**, confirmando domínio de co-tendência secular em nível.
- **Especialização somática genuína em $\Delta$ (BH-FDR):**
  - **Térmico/Histerese ($H_t, T$, PCH) & `phase_lock_score`:** **`d13_kernel_mean`** ($\Delta\rho = -0,1429$ $H_t$, $+0,1426$ `phase_lock`, $q < 10^{-237}$) e **Módulo A** (`rekh_integrity` $\Delta\rho = +0,1157$ $H_t$, $-0,1148$ `phase_lock`, `seshet_record`, `maat_balance`).
  - **I/O (`io_some_avg10`) & Memória PSI (`memory_full_avg10`):** **Módulo B** (`blit_axe` $\Delta\rho = -0,0661$ I/O, `lambda_vibration` $+0,0601$, $q \le 4,2\times 10^{-11}$).
  - **Swap (`swap_used_gib`):** `psi` ($\Delta\rho = +0,0366$) e `omega_teleology` ($\Delta\rho = +0,0343$, $q \le 3,6\times 10^{-4}$).
