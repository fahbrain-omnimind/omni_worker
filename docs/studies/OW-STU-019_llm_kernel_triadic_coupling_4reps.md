<!-- doc_id: OW-STU-019 | title: LLM-Kernel Triadic Coupling & Per-Layer Spectral Geometry (4 Calibrated Repetitions) | project: omni-agent-coworker | status: active -->

# OW-STU-019 — Acoplamento LLM–Kernel Triádico e Geometria Espectral por Camada (4 Repetições Calibradas)

**Resumo executivo:** Este estudo público sintetiza os resultados agregados de **144 execuções** (`4` repetições completas × `3` braços × `12` tarefas canônicas) acoplando os cérebros residentes em NVIDIA L4 (`google/gemma-4-12B-it` *analyst* e `google/gemma-4-E4B-it` *executor*) aos 6 crates Rust (`omnimind_kernel_compute`, `omnimind_metrics`, `omnimind_freud10d`, `omnimind_entropic_memory`, `omnimind_expectation_rs`, `omnimind_sovereign_kuramoto`) via [`scripts/circuit_experiment_orchestrator.py`](../../scripts/circuit_experiment_orchestrator.py).

> **Escopo de publicação:** Este documento contém exclusivamente estatísticas agregadas, testes pareados e resumos espectrais. Bancos SQLite brutos, trajetórias `.npz` e transcrições completas permanecem em armazenamento privado.

---

## 1. Desenho Experimental (`B0 / B1 / B2`) e Calibração de `R_triad`

- **Braço `B0` (Baseline):** geração dual-model com telemetria MPS/espectral por camada, sem modulação do kernel (`R_pair = R_triad = 0`).
- **Braço `B1` (Sombra / Auto-observação):** cálculo completo do kernel em modo sombra (`kernel_shadow`) sem injeção ativa na geração.
- **Braço `B2` (Acoplamento Triádico Ativo):** ativação do `Freud10DApparatus`, porta de histerese de Schmitt (`[0.35, 0.50]`) e `SovereignKuramotoSolver` com hipergrafo triádico.

### Calibração do Hipergrafo Kuramoto
Na rodada piloto pré-calibração (`36` runs), `post_act["norm_mid"]` estava ausente, reduzindo o vetor `omega` de `4` para `3` osciladores (`1` única hiperaresta `(0, 1, 2)`), o que saturava `R_triad = 1.0` por identidade matemática. A calibração aplicada em `scripts/circuit_experiment_orchestrator.py`:
1. Extração de `norm_q1`, `norm_mid`, `norm_q3` em `capture_activations`, elevando para **6 osciladores** (`C(6, 3) = 20` hiperarestas triádicas);
2. Escala física `omega = norm / 50.0 + 0.02`, pesos não uniformes em `[0.05, 0.20]`, `k_hyper = 0.15`, `n_steps = 128` (`dt = 0.12`) e *seed-rolling* determinístico (`crc32(run_id:task_id:arm) & 0xFFFF`).

---

## 2. Resultados Agregados nas 4 Repetições Calibradas (`n = 48` por braço)

| Braço | `n` | `chi_eff` (média ± DP) | `contract_drift` (média ± DP) | `r_pair` (média ± DP) | `r_triad` (média ± DP) | `degeneration` | Latência média |
|---|---:|---:|---:|---:|---:|---:|---:|
| `B0` | 48 | `17.6449 ± 1.5745` | `0.7742 ± 0.0504` | `0.0000 ± 0.0000` | `0.0000 ± 0.0000` | **0.0000** (`0/48`) | `48.23s` |
| `B1` | 48 | `17.3259 ± 1.5157` | **`0.8020 ± 0.0911`** | `0.0000 ± 0.0000` | `0.0000 ± 0.0000` | 0.0625 (`3/48`) | `57.79s` |
| `B2` | 48 | `17.4411 ± 1.6380` | **`0.7681 ± 0.0528`** | **`0.3887 ± 0.2189`** | **`0.2096 ± 0.1832`** | 0.0625 (`3/48`) | `68.64s` |

### Por eixo no braço `B2`

| Eixo (`B2`) | `n` | `chi_eff` | `contract_drift` | `r_pair` | `r_triad` | `degeneration` |
|---|---:|---:|---:|---:|---:|---:|
| `coding` | 8 | `17.5300` | `0.7521` | `0.26707` | `0.08055` | `0.0000` |
| `exec` | 16 | `17.9902` | `0.7961` | `0.34858` | `0.19275` | `0.1875` (`3/16`) |
| `ple` | 4 | `15.8378` | `0.7663` | `0.35374` | `0.13706` | `0.0000` |
| `self` | 12 | `17.6569` | `0.7586` | `0.36600` | `0.23704` | `0.0000` |
| `writing` | 8 | `16.7320` | `0.7433` | `0.64239` | `0.36743` | `0.0000` |

---

## 3. Testes-t Pareados (`n = 48` pares) e Critérios de Falseamento

| Comparação | Métrica | Diferença média | `t` | `p-valor` |
|---|---|---:|---:|---:|
| `B2 vs B0/B1` | `r_pair` | `+0.38875` | `12.3057` | **`2.631e-16`** |
| `B2 vs B0/B1` | `r_triad` | `+0.20960` | `7.9277` | **`3.266e-10`** |
| `B2 vs B1` | `contract_drift` | `-0.03391` | `-3.1055` | **`3.216e-03`** |
| `B2 vs B0` | `contract_drift` | `-0.00606` | `-0.8320` | `0.4096` (n.s.) |
| `B1 vs B0` | `contract_drift` | `+0.02784` | `2.3208` | **`0.02469`** |
| `B2 vs B0` | `psi` | `+0.06818` | `5.4964` | **`1.543e-06`** |
| `B2 vs B1` | `psi` | `+0.03061` | `3.4278` | **`1.275e-03`** |
| `B1 vs B0` | `psi` | `+0.03757` | `2.8393` | **`6.659e-03`** |

**Conclusões sobre os critérios de falseamento:**
1. **F1 (Acoplamento ativo não inerte):** confirmado (`|ΔR| > 0.05` e `p < 1e-9` em `r_pair` e `r_triad`).
2. **F2/F5 (Paridade Rust ↔ Python ≤ `1e-9`):** validada em `tests/test_kernel_parity.py` (`3 passed`, `abs_diff = 0.0`).
3. **F4 (Sombra `B1` neutra):** refutado estatisticamente — a auto-observação em `B1` eleva `contract_drift` (`p = 0.0247`) e `psi` (`p = 0.0067`) frente a `B0`, enquanto o acoplamento triádico `B2` reverte esse excesso de deriva (`B2 vs B1`: `-0.03391`, `p = 0.0032`), restaurando o patamar de `B0`.

---

## 4. Geometria Espectral por Camada (`.npz`, Repetição 0 — `36/36` pareados)

Na extração completa por camada (`traj` em `float16`, `49` camadas no *analyst* e `43` no *executor*):
- **`B2 | executor`:** `final_eff_rank` médio salta para **`37.64572`** (vs `22.38427` em `B0` e `22.35722` em `B1`), `final_pr = 24.15327`, mantendo `degeneration = 0.0`.
- **`B2 | analyst`:** `final_eff_rank` médio sobe para **`22.20248`** (vs `20.19032` em `B0` e `18.02323` em `B1`) com menor `contract_drift` (`0.79792`).
- **Assinaturas distintas de degeneração no eixo `exec`:** todos os `6` eventos nas `144` rodadas concentraram-se em `EXEC-IGT` (`B0: 0/4`, `B1: 2/4`, `B2: 1/4`) e `EXEC-WCST` (`B0: 0/4`, `B1: 1/4`, `B2: 2/4`), com `0/96` nos demais eixos (`coding`, `ple`, `self`, `writing`). No `B1 | EXEC-IGT`, observa-se explosão anômala de rank nas camadas médias (`mid_eff_rank = 91.7155`, `ipr = 0.07601`, `contract_drift = 0.8936`), enquanto no `B2 | EXEC-WCST` ocorre travamento repetitivo sob deriva alta (`contract_drift = 0.9172`, `final_step_cos_mean = 0.54035`).
