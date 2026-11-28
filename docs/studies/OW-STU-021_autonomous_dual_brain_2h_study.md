<!-- doc_id: OW-STU-021 | title: Autonomous 2h Dual-Brain Study (12B <-> E4B), MPS/NPZ Telemetry & CMC Damping | project: omni-agent-coworker | status: active -->

# OW-STU-021 — Sessão Autônoma Dual-Brain (2h), Telemetria MPS/NPZ e Modelo `CMC + Γ + PRC_i`

**Resumo executivo:** Registro técnico sanitizado de uma sessão autônoma de **2 horas (`7200s`)** em que `google/gemma-4-12B-it` (*Analyst* / coordenador) e `google/gemma-4-E4B-it` (*Executor*) auditaram livremente o código de `omni_worker`, o acervo (`2.402.192` vetores FAISS, `acervo_hypergraph.sqlite` com `610.040` nós) e `neuro_system_engineering_mathematics`, produzindo **39 turnos (`20` ciclos)** com **`degen_flag = 0/39`**, **`loop_nudge = 0/39`** e **39/39** trajetórias `.npz` por camada.

> **Escopo de publicação:** Este documento contém apenas métricas agregadas, correlações e a formalização técnica resultante (`src/omni_coworker/psychoanalysis/cmc_hypergraph.py`). Transcrições completas e bancos SQLite permanecem exclusivamente em backup privado.

---

## 1. Telemetria Agregada por Papel e por Fase (`39` turnos, `39/39` `.npz`)

| Grupo | `n` | `chi_eff` | `ipr` | `contract_drift` | `r_pair` | `r_triad` | `big_phi_iit3` | `final_eff_rank` | `final_step_cos` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `analyst` (`12B`) | 20 | `19.4688` | `0.07079` | `0.78505` | `0.36622` | `0.17123` | **`0.83096`** | `44.7932` | `0.33589` |
| `executor` (`E4B`) | 19 | `15.3102` | `0.06186` | `0.86269` | **`0.38487`** | **`0.18604`** | `0.72813` | **`72.3730`** | `0.26333` |
| `P1_CODE_KERNEL_AUDIT` | 10 | `17.2759` | `0.07675` | `0.85344` | **`0.48295`** | **`0.26174`** | `0.78910` | **`60.1344`** | `0.29473` |
| `P2_CROSS_ACERVO_NEURO` | 10 | **`17.9277`** | **`0.05223`** | **`0.74510`** | `0.27596` | `0.12394` | `0.74652` | `56.0965` | `0.29974` |
| `P3_FREE_HYPOTHESES` | 10 | `16.7446` | `0.06819` | `0.83955` | `0.40234` | `0.15174` | `0.79188` | `58.4037` | `0.30390` |
| `P4_CONCRETE_PROPOSALS` | 9 | `17.8655` | `0.06885` | `0.85681` | `0.33607` | `0.17612` | **`0.79763`** | `58.2895` | **`0.30416`** |

- **Correlações observadas (`39` turnos):** `r_pair ↔ r_triad = +0.814`, `chi_eff ↔ contract_drift = -0.555`, `chi_eff ↔ pr_traj = -0.770`, `big_phi_iit3 ↔ chi_eff = +0.434`.

---

## 2. Linha de Pesquisa Co-criada (`CMC + Γ + PRC_i`)

Nos ciclos finais (`c17`–`c19`), os dois modelos convergiram para o **Custo de Manutenção de Coerência (CMC)** amortecido por $\Gamma > 0$ e acoplado à vizinhança ($PRC_i$), implementado em [`src/omni_coworker/psychoanalysis/cmc_hypergraph.py`](../../src/omni_coworker/psychoanalysis/cmc_hypergraph.py) e validado em [`tests/test_cmc_hypergraph.py`](../../tests/test_cmc_hypergraph.py):

- `S_local = sqrt(0.5 * (R_pair^2 + R_triad^2))`
- `CMC = (1 + P_E) / (S_local + Gamma)` (evita singularidade em entropia máxima `S_local -> 0`)
- `PRC_i = alpha_nbr * S_local + (1 - alpha_nbr) * S_global` (evita "bolhas" isoladas de baixa sincronia)

---

## 3. Validação Empírica em Bateria Multi-Atividade (`21` execuções: `coding`, `writing`, `exec`, `ple`)

| Braço | `n` | `contract_drift` | `degeneration` | `cmc` (`Γ=0.15`) | `s_local` | `big_phi_iit3` |
|---|---:|---:|---:|---:|---:|---:|
| `B0` | 7 | `0.7446` | `1/7` | `11.6310` | `0.0000` | `0.68829` |
| `B1` | 7 | `0.7740` | `2/7` | `11.8268` | `0.0000` | `0.69275` |
| `B2` | 7 | `0.7619` | `1/7` | **`5.0232`** | **`0.2150`** | **`0.85053`** |

Em `B2`, o acoplamento Kuramoto reduz o `CMC` médio em **57,5%** frente a `B1` (`11.8268 → 5.0232`) enquanto eleva `big_phi_iit3` (`0.69275 → 0.85053`), com `0/14` degenerações em `coding`, `writing`, `ple` e `EXEC-IGT`.

