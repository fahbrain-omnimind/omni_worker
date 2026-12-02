# ESTUDO KILO — IIT/Φ em Rust nativo: viabilidade para os blankets empíricos

**Data:** 2026-12-02  
**Escopo:** Mapeamento do repo Rust (`/content/Doxihewu-OmniMind-Kernel`), análise do pipeline IIT atual em `omni_worker`, e recomendação arquitetural. **NÃO implementação — só estudo + veredito.**

---

## 1. MAPA DO REPO RUST (`Doxihewu-OmniMind-Kernel`)

### 1.1 Estrutura do workspace `src/kernel/`

| Crate | Tipo | Principais exports (PyO3) | Relevância p/ IIT |
|-------|------|---------------------------|-------------------|
| `kernel_compute` | PyO3 cdylib | `compute_maat_balance`, `compute_sigma_operational_support`, `build_temporal_internal_scale`, `DesireEngine`, `compute_epsilon_axes`, **`calculate_shadow_phi`**, `compute_affect_vector_28d`, `phi_constants` (clamp/normalize/denormalize/psi_gaussian), `neutrosophic` (6 fns), `scoring` | **Único crate com "phi"** — mas é heurística, não IIT |
| `sovereign_kuramoto` | PyO3 cdylib | `SovereignKuramotoSolver`, `PsychoanalyticLIF`, `PsychoanalyticLIFBatch`, `HopfBifurcationMonitor` | Tier `omnimind_native` (commit `72d6b8b`) — dinâmica oscilatória, não IIT |
| `layered_transition/engine` | Rust lib | — | Transições em camadas — potencial para TPM empírica |
| `expectation_rs` | Rust lib | — | Expectativa/predição — pode alimentar `S` (erro preditivo) |
| `freud10d` | Rust lib | — | Aparato freudiano 10D — estado interno `I` |
| `entropic_memory` | Rust lib | — | Memória entrópica — histórico para TPM |
| `metrics` | Rust lib + Python bench | — | Métricas de desempenho |
| `langue` | Rust lib | — | Linguagem/tokens |
| `ebpf_monitor` | Rust lib + C | — | Monitoramento eBPF — sinais de HW |
| `memory_tier_guardian` | Rust bin | — | Guardião de tier de memória |
| `somatic_daemon` | Rust bin | — | Daemon somático (HW telemetria) |
| `sovereign_module` | Kernel module (C) | — | Módulo de kernel Linux — fora de escopo PyO3 |

### 1.2 `phi_engine.rs` — **NÃO é IIT-3.0**

```rust
// src/kernel/kernel_compute/src/phi_engine.rs:5-39
pub fn calculate_shadow_phi(
    total_processes: usize,
    system_scale_factor: f64,
    thermodynamic_factor: f64,
    structural_factor: f64,
    topology_potentiator: f64,
    triad_boost: f64,
    vital_flame_boost: f64,
    quantum_phi_adjustment: f64,
) -> PyResult<f64>
```

**Veredito [DADO]:** Fórmula ponderada heurística ("shadow phi") com 8 parâmetros livres. **Não implementa:**
- Repertórios causa-efeito (cause/effect repertoires)
- Avaliação de partições (cut evaluation)
- Busca do MIP (Minimum Information Partition)
- `major_complex` sobre subsistemas
- Controle nulo marginal (`phi_null`)

É uma **proxy escalar** para "integração percebida", calibrada por constantes (`0.18`, `0.30`, pesos `0.40/0.35/0.25`), **sem fundamento IIT-3.0**.

### 1.3 Padrão PyO3 / Build / Empacotamento

**Cargo.toml (`kernel_compute`):**
```toml
[lib]
name = "omnimind_kernel_compute"
crate-type = ["cdylib", "rlib"]

[dependencies]
pyo3 = { version = "0.20", features = ["extension-module"] }
ndarray = "0.15"
```

**pyproject.toml (`cxx_workspace/`):** Usa `pybind11` + `setuptools` (C++), **não** maturin/PyO3 padrão. O build real do `omnimind_kernel_compute` é via **maturin** (evidenciado pelo `crate-type = ["cdylib"]` e `pyo3.extension-module`).

**Commits relevantes:**
- `3acd185`: pin Python 3.12 + ABI3 compat para PyO3
- `72d6b8b`: kuramoto prefere tier `omnimind_native` (aceleração Rust)
- `75cceb3`: 7 crates evoluídas + CHANGELOG

**Como `omni_worker` consumiria hoje:**
```bash
cd /content/Doxihewu-OmniMind-Kernel/src/kernel/kernel_compute
maturin develop --release  # instala omnimind_kernel_compute no .venv
```
Ou `pip install -e .` se houver `pyproject.toml` maturin na raiz do crate (não há — só no `cxx_workspace/` C++).

**Gap:** Não há `pyproject.toml` maturin no `kernel_compute/` — precisa ser adicionado para build/publish padrão.

---

## 2. MAPA DO LADO `omni_worker` (IIT ATUAL)

### 2.1 Pipeline empírico (`worker_blanket_empirical.py`)

| Função | Papel | Complexidade |
|--------|-------|--------------|
| `quantile_thresholds` / `binarize` | Binarização Schmitt com histerese | O(T) |
| `segments_to_bitseqs` | Alinhamento multi-nó → (T, n) bits | O(T·n) |
| `estimate_joint_tpm` | TPM conjunta 2^n × 2^n com Dirichlet | O(T + 2^2n) mem |
| `state_by_node` | Joint → SBN (2^n × n) | O(n·2^n) |
| `connectivity_empirical` | Matriz de conectividade FEP/RSN | O(n²) |
| `phi_null` | TPM marginal-independente + PyPhi | O(2^n) + PyPhi |
| `compute_phi_empirical` | **PyPhi `major_complex`** + `phi_null` | **Exponencial** |

### 2.2 Blankets em produção

| Blanket | Nós (phi core) | Nós (diagnóstico) | Fonte TPM | Status |
|---------|----------------|-------------------|-----------|--------|
| `system_blanket` | 6 (`hw_cpu`, `hw_ram`, `hw_vram`, `hw_temp`, `sys_coherence`, `sys_pressure`) | 8 (+ `hw_disk`, `sys_synergy`) | `shared_workspace.sqlite` (kernel.cycle + soma + metastability + workspace) | **Produção** — 6 nós |
| `service_blanket` | 6 (`svc_an_entropy`, `svc_ex_entropy`, `svc_hidden`, `svc_pred_err`, `svc_arousal`) | 8 (+ `svc_meaning`, `svc_activations`, `dodeca_energy`) | `shared_workspace.sqlite` (affect + feedback.loop + soul.dodeca) | **Produção** — 6 nós |
| `blanket_calibration` | 4 (Z, M, R, T clínico) | — | `kernel.phi_iit` events | **Calibração offline** |
| `phi_iit.py` (daemon) | 4 (Z, M, R, T coagido) | — | `markov_blanket.build_tpm` (Monte Carlo clínico) | **Daemon 60s** — cache hit 0.6s, miss 11s |

### 2.3 Gargalo real medido [DADO] (AGY_REPORT §5.1)

| Operação | Tempo | Condição |
|----------|-------|----------|
| `build_tpm` Monte Carlo (k=200, rejection sampling) | **9.3s** frio/quente | 98% rejection sampling `d_H(μ, TARGET) ≤ 0.3` |
| `pyphi.compute.major_complex` (4 nós, sbn, cm esparso) | **2.1s** | `PARALLEL_CUT_EVALUATION=True` (default) |
| **Total cache miss** | **11.0s** | Dentro do ciclo 60s do daemon |
| `major_complex` grafo denso 4 nós | **12.9s** | `cm=ones(4,4)` |
| `major_complex` anel esparso 5 nós | **>15s** (abortado) | Grau 2 |
| 6 nós (`system_blanket`/`service_blanket`) | **>10 min** | Contando — inviável online |
| 8 nós | **Inviável** | 256 estados, subamostragem severa |

**Causa raiz:** Duplo gargalo — (1) Monte Carlo `O(k·2^n)` com rejection sampling para TPM clínica; (2) PyPhi `major_complex` `O(3^n / n^5)` sobre partições + repertórios causa-efeito (`sbn × cm`).

---

## 3. VEREDITO: Viabilidade de portar IIT-3.0 `major_complex` para Rust nativo

### 3.1 O que seria necessário (implementação fiel IIT-3.0)

| Componente | Descrição | Esforço estimado (pessoa-semanas) | Dependências Rust |
|------------|-----------|-----------------------------------|-------------------|
| **Repertórios causa-efeito** | `cause_repertoire(past|current)`, `effect_repertoire(future|current)` para cada mecanismo e purview | 3-4 | `ndarray`, álgebra linear, EMD/Wasserstein |
| **Medição de distância (EMD)** | Earth Mover's Distance entre distribuições (PyPhi usa `pyemd` / implementação própria) | 2-3 | `ndarray`, otimização linear |
| **Avaliação de corte (cut evaluation)** | Para cada partição bipartida: `φ = EMD(repertoire_uncut, repertoire_cut)` | 2-3 | Combinatória de partições (Bell numbers) |
| **Busca MIP** | Exaustiva sobre todos os subsistemas (2^n - 1) e todas as partições | 3-4 | Podas heurísticas (ex.: `pyphi`'s `cut_evaluation` ordering) |
| **`major_complex`** | Argmax φ sobre subsistemas; tie-breaking por tamanho | 1-2 | — |
| **Controle nulo (`phi_null`)** | TPM marginal-independente tileada + mesmo pipeline | 1 | — |
| **Validação de paridade numérica** | Testes contra PyPhi 1.2.0 em TPMs conhecidas (ex.: `pyphi.examples`) | 2-3 | `pyphi` como reference oracle |

**Total estimado: 14-19 pessoa-semanas** para implementação fiel, testada, com paridade numérica 1e-6 vs PyPhi.

### 3.2 O que dá para APROXIMAR bem (ataques práticos)

| Aproximação | Ganho | Perda / Risco | Esforço |
|-------------|-------|---------------|---------|
| **Subset evaluation** (só subsistemas candidatos, não 2^n) | Evita `major_complex` exaustivo | Pode perder complexo verdadeiro | 2-3 sem |
| **Cut pruning** (só partições que separam nós com alta MI) | Reduz partições de `O(2^n)` → `O(n·k)` | Heurística — pode cortar MIP real | 1-2 sem |
| **Geo/EMD bounds** (limites analíticos no EMD via TV / KL) | EMD exato → bound rápido | Aproximação — viés sistemático | 1-2 sem |
| **Φ geométrico (Oizumi 2016 / Φ*)** | Gaussiano — O(n³) sem exponencial | Não é IIT-3.0; medida diferente | **JÁ EXISTE** no AGY_REPORT §6.4 — `Φ*` gaussiano contínuo |
| **TE/Φ* contínuo** (Transfer Entropy multivariada) | O(T·n²) streaming, sem discretização binária | Não é IIT; proxy de integração causal | 2-3 sem (pode usar `expectation_rs` + `entropic_memory`) |

**Veredito [INTERPRETAÇÃO]:** **Portar IIT-3.0 fiel é VIÁVEL mas CARO (14-19 sem)**. **Aproximações parciais são PARCIALMENTE VIÁVEIS** (2-6 sem) mas perdem garantias IIT. **Alternativa contínua (Φ*/TE) é JÁ VIÁVEL e BARATA** — reusa crates existentes.

---

## 4. ALTERNATIVAS MAIS BARATAS COM CONTROLE NULO (Resposta B)

| Opção | Descrição | Custo computacional | Preserva `phi_null`? | Esforço |
|-------|-----------|---------------------|----------------------|---------|
| **A. Φ por corte específico (não MIP completo)** | Fixar partição candidata (ex.: `{W,S} vs {I,A}` FEP) e avaliar só ela | `O(n·2^n)` → ~1-2s para n=6 | Sim (mesmo corte no null) | 2-3 sem |
| **B. Φ geométrico / Φ* gaussiano** (AGY_REPORT §6.4) | Covariância contínua → `Φ* = 0.5 log det(Σ) - 0.5 log det(Σ_cut)` | `O(n³)` matrix ops — **< 10ms** para n=8 | Sim (null = diagonal Σ) | **JÁ DISPONÍVEL** — reusa `ndarray`/`nalgebra` |
| **C. Transfer Entropy multivariada** | `TE(X→Y|Z)` sobre séries contínuas (Kraskov/kozachenko) | `O(T·n²·k)` — streaming | Sim (shuffle null) | 3-4 sem (pode usar `entropic_memory`) |
| **D. Manter 4-6 nós offline + aceitar custo** | Rodar PyPhi `major_complex` em job assíncrono (cron 15-60 min) | **Offline** — sem impacto no ciclo 60s | Sim (já implementado) | **ZERO** — já funciona |
| **E. TPM empírica + PyPhi assíncrono** | Substituir Monte Carlo clínico por TPM empírica (O(T)) + PyPhi em worker separado | Build TPM: <50ms; PyPhi: 2-15s assíncrono | Sim | 1-2 sem (refatorar `phi_iit.py` → async worker) |

**Recomendação primária [INTERPRETAÇÃO]:** **Opção D + E (híbrido)** — manter PyPhi para validação offline/exata, mover para worker assíncrono desacoplado do ciclo 60s, e **adotar Φ* gaussiano (Opção B) como métrica online contínua** no ciclo do daemon. O Φ* dá sinal contínuo, barato, com `phi_null` trivial (covariância diagonal), e serve de gate/trigger para rodar o IIT-3.0 exato offline quando `Φ*` cruza limiar.

---

## 5. DESENHO MODULADO PARA ARQUITETURA LOCAL DA VM (Resposta C)

### 5.1 Camadas que se beneficiam de Rust nativo

| Camada | Benefício Rust | Crate(s) reutilizáveis | Padrão PyO3 |
|--------|----------------|------------------------|-------------|
| **Kernel daemon (ciclo 60s)** | **Φ* gaussiano online** < 10ms, sem GIL, determinístico | `kernel_compute` (adicionar `phi_star`), `ndarray`, `nalgebra` | PyO3 `cdylib` + maturin — **já validado** |
| **Scripts offline (calibração, auditoria)** | TPM empírica O(T) + IIT-3.0 exato (se portado) | `layered_transition/engine` (TPM streaming), `entropic_memory` (histórico), `expectation_rs` (pred_err) | CLI Rust binário (`cargo run --release`) — **sem PyO3** |
| **Daemon novo (async Φ worker)** | `major_complex` Rust nativo futuro + `phi_null` | `kernel_compute` (core), `sovereign_kuramoto` (estado `I`), `metrics` (observabilidade) | PyO3 opcional — pode ser processo separado gRPC/TCP |

### 5.2 Arquitetura recomendada (3 tiers)

```
┌─────────────────────────────────────────────────────────────────┐
│                    OMNI_WORKER RUNTIME (Python)                 │
│  KernelDaemon (60s cycle)                                       │
│    ├── Collector / Soma / Soul / Homeostasis / Desire           │
│    ├── Regime / Metastability / Freud10d / Kuramoto / Ignition  │
│    ├── φ* GAUSSIANO ONLINE (Rust via PyO3) ← NOVO, <10ms        │
│    │     W, S, I, A contínuos → Φ* + phi_null → phi_above_null  │
│    └── Async Φ Worker (background)                              │
│          ├── TPM empírica (Rust bin: layered_transition)        │
│          ├── IIT-3.0 major_complex (Rust nativo FUTURO ou PyPhi)│
│          └── Results → shared_workspace.sqlite / bus            │
└─────────────────────────────────────────────────────────────────┘
```

### 5.3 Passos concretos (ordem de prioridade)

| # | Ação | Crate alvo | Esforço | Entregável |
|---|------|------------|---------|------------|
| 1 | **Adicionar `phi_star` em `kernel_compute`** — Φ* gaussiano contínuo + `phi_null` diagonal | `kernel_compute/src/phi_star.rs` + export PyO3 | 1-2 sem | `omnimind_kernel_compute.phi_star(cov, cut)` |
| 2 | **Mover `phi_iit.py` para worker assíncrono** — desacoplar do ciclo 60s, usar TPM empírica | `kernel_daemon/phi_worker.py` (novo) | 1 sem | Daemon cycle < 3s p95 |
| 3 | **TPM empírica streaming em Rust** — `layered_transition/engine` → TPM janela deslizante | `layered_transition/engine/src/tpm.rs` | 2-3 sem | Binário `tpm_streamer` + PyO3 opcional |
| 4 | **Portar IIT-3.0 core para Rust** (se necessário após 1-3) | `kernel_compute/src/iit3.rs` | 14-19 sem | `omnimind_kernel_compute.major_complex(sbn, cm, state)` |
| 5 | **Integração FEP blanket** — nós `W,S,I,A` reais, quantis rolantes, histerese | `system_blanket.py` → Rust | 2-3 sem | Blanket operacional 4/6 nós online |

### 5.4 Reaproveitamento do padrão PyO3 existente

- **Já validado:** `pyo3 0.20`, `extension-module`, `crate-type = ["cdylib", "rlib"]`, ABI3, Python 3.12 pin (`3acd185`).
- **Falta:** `pyproject.toml` maturin em `kernel_compute/` para `maturin develop` / `maturin publish` padrão.
- **Adicionar no `kernel_compute/pyproject.toml`:**
```toml
[build-system]
requires = ["maturin>=1.4,<2.0"]
build-backend = "maturin"

[project]
name = "omnimind-kernel-compute"
requires-python = ">=3.12"
classifiers = ["Programming Language :: Rust", "Programming Language :: Python :: 3.12"]

[tool.maturin]
features = ["pyo3/extension-module"]
compatibility = "abi3"
```

---

## 6. RESUMO EXECUTIVO PARA DECISÃO

| Pergunta | Resposta | Evidência |
|----------|----------|-----------|
| **O `phi_engine.rs` atual é IIT?** | **NÃO** — heurística "shadow phi" ponderada | Código lido: 8 parâmetros livres, sem repertórios/partições/MIP |
| **Portar IIT-3.0 fiel é viável?** | **SIM, mas caro** — 14-19 pessoa-semanas | Mapeamento completo de componentes necessários |
| **Há alternativas baratas com `phi_null`?** | **SIM** — Φ* gaussiano (já no AGY_REPORT), TE, corte fixo, async PyPhi | AGY_REPORT §6.4 + medições de latência §5.1 |
| **Qual camada Rust first?** | **Kernel daemon online → Φ* gaussiano** (<10ms, reusa `kernel_compute`) | Orçamento 60s, PyO3 já validado, `ndarray`/`nalgebra` disponíveis |
| **Próximo passo imediato?** | Adicionar `phi_star` em `kernel_compute` + maturin pyproject | 1-2 sem, desbloqueia métrica online contínua com controle nulo |

---

## 7. ESTIMATIVA DE ESFORÇO POR OPÇÃO

| Opção | Escopo | Esforço (pessoa-semanas) | Risco técnico | Valor entregue |
|-------|--------|--------------------------|---------------|----------------|
| **Φ* gaussiano em `kernel_compute` (RECOMENDADO 1º)** | Novo módulo `phi_star.rs` + PyO3 export + maturin | **1-2** | Baixo (álgebra linear padrão) | Métrica online contínua <10ms, `phi_null` trivial, gate para IIT exato |
| **Worker assíncrono PyPhi + TPM empírica** | Refator `phi_iit.py` → background, TPM streaming | **1-2** | Baixo (já funciona offline) | Daemon 60s livre; IIT-3.0 exato offline sem bloqueio |
| **TPM streaming Rust (`layered_transition`)** | Binário `tpm_streamer` + janela deslizante + Dirichlet | **2-3** | Médio (streaming stateful) | TPM empírica O(T) sem Monte Carlo; base para IIT Rust futuro |
| **Corte fixo FEP (W,S vs I,A)** | Avaliar só partição candidata + null | **2-3** | Médio (heurística pode perder MIP) | Φ com `phi_null` em ~1-2s para n=6; sem `major_complex` exaustivo |
| **IIT-3.0 fiel em Rust (`kernel_compute/iit3.rs`)** | Repertórios, EMD, partições, MIP, major_complex, paridade PyPhi | **14-19** | Alto (numérico complexo, validação extensa) | IIT-3.0 nativo <1s para n=6; independência total de PyPhi |
| **TE multivariada contínua** | Kraskov KNN em `entropic_memory`/`expectation_rs` | **3-4** | Médio (estimativa entropia contínua) | Proxy causal contínuo, streaming, sem discretização |

---

**Conclusão final [INTERPRETAÇÃO]:**  
**Não portar IIT-3.0 completo agora.** O ROI é baixo dado o orçamento de 60s do daemon e a existência de alternativas contínuas (Φ*/TE) que dão sinal acionável *hoje* com esforço 1-2 sem. **Roteiro pragmático:**

1. **Semana 1-2:** `phi_star` em `kernel_compute` + maturin → métrica online no daemon.
2. **Semana 2-3:** Worker assíncrono PyPhi + TPM empírica → IIT-3.0 exato offline sem travar ciclo.
3. **Semana 3-6:** TPM streaming Rust (`layered_transition`) → base sólida para futuro IIT nativo.
4. **Reavaliar** aos 3 meses: se Φ* online + IIT offline offline cobrem as necessidades, **não investir** nas 14-19 sem do IIT-3.0 Rust. Se houver requisito hard de IIT-3.0 nativo online (ex.: edge sem Python), então investir no port fiel.

**Arquivos de evidência citados:**
- `/content/Doxihewu-OmniMind-Kernel/src/kernel/kernel_compute/src/phi_engine.rs` (shadow phi)
- `/content/Doxihewu-OmniMind-Kernel/src/kernel/kernel_compute/Cargo.toml` (PyO3 0.20, cdylib)
- `/content/omni_worker/src/omni_coworker/psychoanalysis/worker_blanket_empirical.py` (pipeline empírico)
- `/content/omni_worker/src/omni_coworker/psychoanalysis/system_blanket.py` (6 nós produção)
- `/content/omni_worker/src/omni_coworker/psychoanalysis/service_blanket.py` (6 nós produção)
- `/content/omni_worker/src/omni_coworker/kernel_daemon/phi_iit.py` (daemon 4 nós + cache)
- `/content/omni_worker/staging/audit_markov_blanket_20261202/AGY_REPORT.md` (medições §5, proposta §6)

---

*Fim do relatório — `KILO_IIT_RS.md` gerado em `staging/audit_markov_blanket_20261202/`*