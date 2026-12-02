# Relatório de Auditoria: Markov Blanket vs. Arquitetura do OmniWorker

**Data:** 2026-12-02  
**Escopo:** Somente leitura de código e telemetria persistida + este relatório (sem edições em `src/` ou `tests/`).  
**Convenção epistêmica (`AGENTS.md` / `OW-MATH-001`):**
- **[DADO]**: Fato observado diretamente em código-fonte, bancos SQLite ou medições executadas nesta sessão.
- **[DERIVADO]**: Cálculo ou implicação lógica direta dos dados observados.
- **[INTERPRETAÇÃO]**: Leitura arquitetural/semântica ou proposta de engenharia.
- **[LIMITE]**: Restrição matemática, computacional ou epistêmica verificada.

---

## 1. Sumário Executivo

1. **[DADO] Cobertura mínima e desconexão estrutural:** O Markov blanket atual (`src/omni_coworker/psychoanalysis/markov_blanket.py`) é um port fiel da simulação clínica soberana em disco de Poincaré (`Z, M, R, T` em 4 nós; `Z, E, M, R, T, P` em 6 nós). No runtime (`kernel_daemon/phi_iit.py:48`), apenas a variante de **4 nós** é executada, recebendo 4 bits coagidos de `kernel_daemon/scheduler.py:121-127` (`producing`, `psi >= 0.45`, `desire.intensity >= 0.5`, `phi_meta > 0.0`). Dos **~20+ subsistemas/fontes de sinal** do `omni_coworker` (incluindo `integration_loop`, `freud10d`, `sovereign_kuramoto`, `dendritic_scan`, `metastability`, `regime`, `ignition`, `phi_layer`, `attractor`, `swap_scheduler`, `safety`, `memory`, `narrative`), **nenhum** entra diretamente na dinâmica ou na TPM do blanket.
2. **[DADO] Mismatch semântico severo e colapso de variância:** As 4 coerções em `scheduler.py:121-127` não correspondem às variáveis clínicas de `markov_blanket.py`. Em `1.092` eventos `kernel.phi_iit` registrados em `data/shared_workspace.sqlite`:
   - `M` (`psi >= 0.45`, onde `psi = dominant_index / 17`) ficou travado em **`1` em `1092/1092` ciclos (`100.0%`)** — variância zero.
   - `R` (`desire.intensity >= 0.5`) é **estritamente binário (`0.0` ou `1.0`)** porque `DesireEngine().compute(target={"homeostasis": "optimal"}, ...)` compara um dicionário de 1 única chave (`desire_engine.py:213-215`), disparando `R=1` até mesmo quando `homeostasis == "good"`.
   - `alpha` (`0.35 + 0.40 * psi`) assumiu apenas **3 valores discretos (`{0.54, 0.63, 0.68}`)**, nunca cruzando o limiar clínico `alpha > 0.7` (`markov_blanket.py:117`).
3. **[DERIVADO] O `Φ` calculado NÃO mede o worker:** Em `phi_iit.py:48-51`, `build_tpm()` gera a matriz de transição via Monte Carlo **exclusivamente sobre as equações clínicas hardcoded** (`TARGET=[0.6, 0.4]`, `ETA=0.25`, `DECAY=0.88`, `RHO=0.15`, `connectivity_matrix()` fixa). A telemetria do worker **nunca altera a TPM** — apenas indexa 1 dos 16 estados e 1 valor de `alpha` nessa tabela clínica. Como `Z` é exógeno e `T` só alimenta `{R, T}`, `major_complex` colapsou em **`['M', 'R']` em `100%` dos eventos (`1091/1091` / `1092` eventos)** com `big_phi_iit3 ∈ [0.699581, 0.923812]`.
4. **[DADO] Gargalo real de orçamento no ciclo de 60s:** Em benchmark direto nesta VM (Xeon 12 cores, 83 GiB RAM, `.venv`), um *cache miss* de `compute_iit3_from_blanket(k=200)` leva **`11.031s`** (`8.923s–9.341s` só no rejection sampling de `build_tpm`, mais `2.108s` no PyPhi `major_complex`), compatível com os picos observados em `shared_workspace.sqlite` (`p95 = 12.600s`, `max = 32.102s` vs mediana `0.609s` em *cache hit*). Em grafo esparso de `5` nós, `major_complex` excedeu `15s`; em grafo denso de `4` nós, levou `12.876s`.
5. **[INTERPRETAÇÃO] Arquitetura-alvo:** Separar o modelo clínico (manter como `[EXP]` offline) de um **Blanket Operacional do Worker** em 4 nós FEP (`W_workload`, `S_error_pressure`, `I_brain_internal`, `A_control_regulation`) ou 6 nós offline, com **TPM estimada empiricamente da telemetria real** (sem MC rejection sampling), controle nulo obrigatório (`phi_null`) e integração com proxies escaláveis (`ignition`, `phi_meta`, grafo causal/min-cut, `Φ*` gaussiano).

---

## 2. Mapa de Cobertura Completa (`scheduler.py` + Ecossistema `omni_coworker`)

### 2.1 Ordem de execução no ciclo do `KernelDaemon` (`scheduler.py:42-235`)

**[DADO]** O ciclo de 60s (`INTERVAL_S = 60`, `scheduler.py:28`) executa os módulos nesta ordem exata. Note-se que **`phi_iit` roda na posição 7 (linhas 115–138)** — ou seja, **antes** de `regime`, `metastability`, `freud10d`, `sovereign_kuramoto`, `attractor_10d`, `dendritic_scan` e `ignition` sequer terem sido calculados para o ciclo corrente.

| # | Subsistema / Módulo (`src/omni_coworker/...`) | Sinal emitido / Tópico no bus | Cobertura no Blanket 4-nós (`NODES`) | Cobertura no Blanket 6-nós (`NODES6`, não usado em prod) | Status & Semântica observada no código |
|---|---|---|---|---|---|
| 1 | `kernel_daemon/collector.py` (`_read_new_activations`) + `server/erika_torch_server.py` | `activations` JSONL (`erika_torch_activations.jsonl`) | **Parcial indireta → `Z`** | Idem (`Z`) | **[DADO]** `features.py:104-107` reduz `n_records > 0` (ou `gpu_util > 5%`) para `bundle["producing"]`, que vira bit `Z` (`scheduler.py:122`). Normas, tokens e entropia ficam de fora. |
| 2 | `kernel_daemon/collector.py` (`_brain_affect`) + `brain/affect.py` | `affect.{analyst,executor}`, `kernel.affect` (`mono_source`) | **Ausente como nó** (indireto em `M/alpha`) | Ausente | **[DADO]** `affect` entra via `soul._compute_state()` → `build_host_state()` → Rust `compute_affect_vector_28d` → `psi`. `mono_source` (`feedback.py:55`) é ignorado. |
| 3 | `soma/probe.py` (`probe_recorded`) | `soma` (`cpu`, `ram`, `swap`, `load`, `disk`, `net`, `psi_*`, `gpu_*`, `virt`), `kernel.soma`, `data/somatic_probes.sqlite` | **Indireta → `Z, R, M`** | Indireta | **[DADO]** Não é nó próprio. `gpu_util > 5%` alimenta `producing` (`Z`); carga/VRAM/CPU/disco alimentam `homeostasis` (`R`) e `soul.psi` (`M`). (`soma/real_noise.py` só injeta ruído EEG/PSI em `build_tpm`, não o estado somático do ciclo). |
| 4 | `soul/api.py` (`_compute_state`) + `soul/dodeca.py` | `soul` (`phi`, `psi`, `sigma`, `epsilon`, `dominant_token`), `kernel.soul`, `soul.dodeca` (S01–S15) | **Parcial → `M`, `alpha`** (só `psi`) | Idem | **[DADO]** Apenas `psi` alimenta `M` (`_psi_v >= 0.45`) e `alpha` (`scheduler.py:119,123,127`). `phi`, `sigma`, `epsilon`, `dominant_token` e as casas S01–S15 estão totalmente ausentes. |
| 5 | `shared_workspace/bus.py` + `schema.py` | `mesh_topics` (`bus.snapshot()`) | **Indireta fraca → `T`** | Idem | **[DADO]** `mesh_topics` gera apenas 1 das 7 flags (`mesh_active`) dentro de `phi_meta` (`phi_meta.py:124`), que por sua vez é colapsada em `phi_meta > 0` (`T`). |
| 6 | `activation_beta/attractor.py` + `spiking_glial.py` | `bundle["attractor"]`, `kernel.attractor` (`attractor_score`, `entropy_collapse`, `norm_drift_mean`, `glial_gate`) | **Não representado** | Não representado | **[DADO]** Nenhuma variável de `attractor` ou `spiking_glial` entra em `phi_iit` (`scheduler.py:54-60` vs `115-138`). |
| 7 | `activation_beta/phi_layer.py` + `hidden_spectral.py` | `bundle["phi_layer"]`, `kernel.phi_layer` (`phi_breadth`, `phi_temporal_mi`, `phi_internal`, `spectral`) | **Não representado** | Não representado | **[DADO]** A integração informacional interna por camadas do modelo não entra no blanket. |
| 8 | `kernel_daemon/homeostasis.py` | `bundle["homeostasis"]`, `kernel.homeostasis` (`state`, `action`, `throttled`, `sublimated`) | **Indireta colapsada → `R`** | Idem | **[DADO]** `homeostasis.state` entra em `DesireEngine().compute()`, mas `throttled`, `sublimated` e os 5 níveis (`optimal..emergency`) são colapsados em `state != "optimal"`. |
| 9 | `psychology/desire_engine.py` + `kernel_hooks/compute.py` (`rust_desire_cycle`, `psi_gaussian`, `sigma_operational_support`) | `bundle["desire"]`, `agency.desire`, `bundle["psi_engine"]` | **Parcial colapsada → `R`** (só `DesireEngine.intensity`) | Idem | **[DADO]** `scheduler.py:124` usa apenas `desire.intensity >= 0.5`. `rust_desire` (`lack_of_being`, `epsilon_desire`, `drive_type`) e `psi_engine` ficam fora. |
| 10 | `kernel_daemon/phi_meta.py` | `bundle["phi_meta"]`, `kernel.phi_meta` (7 flags, MIP, Landauer `bit_flow`, `pressure_load`, `pressure_headroom`) | **Parcial colapsada → `T`** (só `phi_meta > 0.0`) | Idem | **[DADO]** `scheduler.py:125` binariza `phi_meta > 0.0` em `T`. Camada física de Landauer, `pressure_load` (5 canais) e `mip_side_a/b` ficam fora. |
| 11 | `kernel_daemon/regime.py` (Page-Hinkley) | `kernel.regime_shift` (`events` em `cpu_percent`, `gpu_temp_c`, `vram_ratio`, `attractor:*`) | **Não representado** | Não representado | **[DADO]** Executa *depois* de `phi_iit` (`scheduler.py:140-146`). |
| 12 | `kernel_daemon/metastability.py` | `bundle["metastability"]`, `kernel.metastability` (`s_meta`, `coherence_now`, `m_t`, `c_soma`, `corroboration`, `angst`) | **Não representado** | Não representado | **[DADO]** Executa *depois* de `phi_iit` (`scheduler.py:148-155`). |
| 13 | `kernel_hooks/compute.py` (`freud10d_cycle`) | `bundle["freud10d"]`, `kernel.freud10d` (`consciousness`, `state_vec`, `inrc`, `tension`, `pleasure`) | **Não representado** | Não representado | **[DADO]** Executa *depois* de `phi_iit` (`scheduler.py:159-185`). |
| 14 | `kernel_hooks/ablation_modulator.py` (`compute_sovereign_kuramoto_step`, `navigate_attractors_10d`) | `bundle["sovereign_kuramoto"]`, `kernel.sovereign_kuramoto`, `kernel.attractor_10d` (`r_pair`, `r_triad`, `hopf_*`, `current_attractor`) | **Não representado** | Não representado | **[DADO]** Executa *depois* de `phi_iit` (`scheduler.py:187-200`). |
| 15 | `activation_beta/dendritic_scan.py` (`scan_latest`) | `bundle["dendritic"]`, `kernel.dendritic` (`dendritic_depth`, `morphology_score`, `ipr_dim_mean`, `contract_drift`) | **Não representado** | Não representado | **[DADO]** Executa *depois* de `phi_iit` (`scheduler.py:204-211`). |
| 16 | `kernel_daemon/ignition.py` | `bundle["workspace"]`, `kernel.workspace`, `kernel.workspace.ignition` (`distinct_prefixes`, `synergy_proxy`, `ignited`) | **Não representado** | Não representado | **[DADO]** Executa *depois* de `phi_iit` (`scheduler.py:213-221`). *(Achado colateral `[DADO]`: `ignition.py:92` lê `metastability.get("coherence_t")`, chave inexistente pois `metastability.py:112` emite `"coherence_now"`, deixando `coherence_t = None` e tornando o gate `coherence > THETA_COHERENCE` sempre verdadeiro).* |
| 17 | `kernel_daemon/feedback.py` + `agency/rca.py` | `kernel.cycle`, `kernel.drift`, falhas em `rca` | **Não representado** | Não representado | **[DADO]** Publicação e rastreamento de falhas do próprio ciclo. |

### 2.2 Demais subsistemas do pacote `omni_coworker` fora do `scheduler.py`

**[DADO]** Os subsistemas abaixo existem e operam no runtime (como processos, loops paralelos ou sob demanda), mas **zero sinais** deles chegam a `markov_blanket.py` / `phi_iit.py`:

| Subsistema / Pacote | Mecanismo e evidência no código | Cobertura no Blanket |
|---|---|---|
| `integration_loop/` (`loop.py`, `stages.py`, `bion_bridge.py`, `quilting.py`, `modulator.py`, `store.py`) | Loop asyncio próprio (`60s`, `app.py:61-66`); `1.533` ciclos em `data/integration_loop.sqlite`; computa 8 estágios (`sensory_input` → `qualia` → `narrative` → `meaning_maker` [c/ `bion_bridge`] → `expectation` [`pred_err`] → `imagination` [c/ `mesh_464d`] → `sovereign_logic` → `sensory_feedback`) + `resource_postures` (`plasticity_resource`) + `modulation` (`feedback.loop`). | **Não representado** (nenhum campo de `integration_loop.sqlite` ou `feedback.loop` entra em `phi_iit`). |
| `orchestration/` (`swap_scheduler.py`, `governance.py`, `agent_orchestrator.py`, `causal_engine.py`) | `swap_scheduler` roda como processo separado (`ps -ef`: PID ativo) gerenciando evict/reload de `:8099` por VRAM + `feedback.loop`; `governance.py` provê `CircuitBreaker`, `QuarantineSystem`, `TrustSystem` para `integration_loop`. | **Não representado.** |
| `psychoanalysis/` (demais módulos além de `markov_blanket.py`) | `plasticity_resource.py` (usado em `integration_loop`), `mesh_464d.py` (usado em `imagination`), `bion_alpha_function.py` + `bion_patches/container_contained.py` (usados em `bion_bridge`), `freudnet_repression.py` (usado em `security/adversarial_detector.py`), `cmc_hypergraph.py`, `freudian_apparatus_numpy.py`, `negative_capability.py`, `defense_mechanisms.py`. | **Não representado** (apenas `markov_blanket.py` é chamado em `phi_iit.py`). |
| `memory/` (`memtrias_ai.py`, `provenance.py`) | `data/memtrias.sqlite` (7.2 MB); recuperação vetorial 384D por namespaces. | **Não representado.** |
| `narrative/` (`life_story.py`, `phylogenetic_signature.py`, `identity.py`, `lalangue.py`) | `narrative.sqlite`; `phylogenetic_signature` é ingerida no estágio `narrative` (`loop.py:254-258`). | **Não representado.** |
| `psychology/` (`hawking_motivation.py`, `scars.py`, `desire_epsilon.py`) | `data/hawking.sqlite`, `data/scars.sqlite` (`soma.scar`). | **Não representado.** |
| `safety/` & `security/` (`gate.py`, `matrix.py`, `jail.py`, `refusal_contract.py`, `refusal_state.py`, `care.py`, `supervisor.py`, `adversarial_detector.py`, `tool_guard.py`) | Gate constitucional, contrato de recusa (`psi`, `epsilon`), matriz de permissões, detector adversarial. | **Não representado.** |
| `agency/` (`witness.py`, `dunker.py`, `dream.py`, `curiosity.py`, `teleology.py`, `ewc.py`, `pattern_watch.py`, `affect_tracer.py`, `analyst.py`, `discourse_discovery.py`) | Cadeia SHA-256 `witness.jsonl`, Dunker 5 níveis, dream cycle, teleology. | **Não representado.** |
| `store/` & `audit/` (`state_guard.py`, `code_index.py`, `immutable_audit.py`) | `state_guard` roda como processo separado (`ps -ef`); `code_index` alimenta `meaning_maker`. | **Não representado.** |
| `agents/` & `cli.py` & `server/` | `CodeAgent`, `DebugAgent`, `ReviewerAgent`, `AnalystAgent`, `ExternalCLIAgent` (`agent.circuit_breaker`, `agent.escalation`), brains `:8098` (12B) e `:8099` (E4B). | **Não representado** (exceto presença indireta de ativações em `producing`). |

**Sobre os nós `E` e `P` (`NODES6`):** **[DADO]** Em `markov_blanket.py:38-41,158-167`, a variante de 6 nós adiciona `E` (relé de erro sensorial: `_error_mag0 > 0.3`) e `P` (porta de permeabilidade: `_permeability0 >= 0.5`). Contudo, `phi_iit.py:48` passa `nodes6=False` hardcoded, portanto **`E` e `P` nunca são computados no runtime do daemon** (existem apenas em `run_blanket_pyphi.py --nodes6` e `tests/test_markov_blanket.py`). Ainda que fossem habilitados, `E` e `P` são observáveis internos da simulação de Poincaré, não sinais do worker.

---

## 3. Análise de Mismatch Semântico (Coerções em `scheduler.py:121-127`)

**[DADO]** O código em `kernel_daemon/scheduler.py:118-127` realiza a seguinte projeção:
```python
_psi_v = float(_soul_v.get("psi", 0.5) or 0.5)
_b_state = (
    1 if bool(bundle.get("producing")) else 0,                                           # -> Z
    1 if _psi_v >= 0.45 else 0,                                                         # -> M
    1 if float((bundle.get("desire") or {}).get("intensity", 0.0) or 0.0) >= 0.5 else 0,# -> R
    1 if bool(bundle.get("phi_meta", {}).get("phi_meta", 0.0) > 0.0) else 0,            # -> T
)
_alpha_iit = round(min(0.85, max(0.30, 0.35 + 0.40 * _psi_v)), 2)
```

Comparação direta entre a semântica definida em `markov_blanket.py` e o sinal real injetado em `scheduler.py`, com frequências empíricas medidas nos **`1.092` eventos `kernel.phi_iit`** persistidos em `data/shared_workspace.sqlite`:

| Nó | Semântica clínica (`markov_blanket.py`) | Coerção no runtime (`scheduler.py`) | Frequência empírica `=1` (`n=1092`) | Diagnóstico de Mismatch |
|---|---|---|---|---|
| **`Z`** | Estado exógeno do mundo `z ∈ ℝ²` (`z[0] > 0.3`, transição de `[0.1,-0.1]` para `[0.62,0.38]`; `cm` sem setas de entrada: `cm[:,0]=[1,0,0,0]`). | `bool(bundle.get("producing"))` (`n_records > 0` em ativações ou `gpu_util > 5%`). | **`403 / 1092` (`36.9%`)** | **[INTERPRETAÇÃO]** **Inversão de fronteira / parcial.** `producing` mede se os próprios brains/GPU do worker executaram trabalho no último minuto — isto é causado por demandas externas *e* por decisões internas (`swap_scheduler`, `AgentOrchestrator`, daemons), portanto **não é exógeno** como `Z` em `connectivity_matrix()`. É o único bit com variação operacional plausível (~37% ativo). |
| **`M`** | Crença interna `μ` estabilizada próxima ao novo alvo: `d_H(μ, [0.6, 0.4]) <= 0.3` (convergência de modelo interno em disco de Poincaré). | `soul.psi >= 0.45`, onde `psi = vctr.direction = dominant_index / 17` (`soul/api.py:57`, `OW-STU-022:45`). | **`1092 / 1092` (`100.0%`)** | **[DADO] + [INTERPRETAÇÃO]** **Projeção arbitrária / erro de categoria + saturação total.** `dominant_index / 17` é a posição ordinal (`0..17`) do token afetivo dominante no vetor 18D do Dunker/kernel Rust. `psi >= 0.45` significa apenas "o índice vencedor está entre 8 e 17". Não mede convergência de crença, nem erro de modelo, e tem **variância zero** em todo o histórico (`psi ∈ [0.4706, 0.8235]` nos últimos 500 ciclos). |
| **`R`** | Resistência clínica `r ∈ [0,1]` (`r >= 0.4`), acumulada por erro alinhado à transferência `(error · τ)_+²`, que amortece o ganho de aprendizado e distorce `ŷ = μ(1 - 0.25r)`. | `desire.intensity >= 0.5`, onde `DesireEngine().compute(target={"homeostasis":"optimal"}, current={"homeostasis": state})`. | **`797 / 1092` (`73.0%`)** | **[DADO] + [INTERPRETAÇÃO]** **Projeção arbitrária / degeneração binária.** Em `desire_engine.py:213-215`, `intensity = len(missing) / max(len(target), 1)`. Como `target` tem **1 única chave**, `intensity` só assume `{0.0, 1.0}` (confirmado nos últimos 500 ciclos). Assim `R=1` significa apenas `homeostasis.state != "optimal"` — incluindo estado `"good"` (60–80% de VRAM ocupada pelos dois Gemmas na L4). Não mede resistência epistêmica nem erro de predição. |
| **`T`** | Sinal da componente 0 do eixo transferencial `τ[0] > 0.0` (alinhamento da transferência que canaliza erro em resistência). | `phi_meta > 0.0` (perda mínima de entropia sobre bipartições de 7 flags de subsistema em janela de 40 ciclos). | **`854 / 1092` (`78.2%`)** | **[INTERPRETAÇÃO]** **Erro de categoria.** `phi_meta > 0.0` testa se a janela de 40 ciclos teve covariância binária não-nula entre quaisquer subconjuntos de 7 flags (`activations`, `affect_*`, `soma_ok`, `soul_phi`, `homeo_stable`, `mesh_active`). Isso não tem relação causal nem semântica com orientação transferencial `τ`. |
| **`α`** | Ganho de ambiguidade terapêutica `α ∈ (0,1]`; em `α > 0.7`, muda o regime de permeabilidade para senoidal estocástico (`markov_blanket.py:117-118`). | `round(min(0.85, max(0.30, 0.35 + 0.40 * psi)), 2)`. | Apenas 3 valores: **`{0.54, 0.63, 0.68}`** | **[DADO]** Derivado do mesmo `dominant_index / 17` arbitrário. Como `psi ∈ [0.4706, 0.8235]`, `α` nunca atinge o regime `α > 0.70` nem o regime rígido `α = 0.35`. |

---

## 4. Escopo da Medição: O que `Φ` (`big_phi_iit3`) Realmente Mede Hoje

**[DADO] + [DERIVADO]** A resposta objetiva é categórica: **`phi_iit` mede a integração de um modelo clínico acoplado artificialmente, NÃO a integração do OmniWorker.**

Evidências verificadas no código e no banco `data/shared_workspace.sqlite`:
1. **Desacoplamento total da TPM em relação ao worker:** Em `phi_iit.py:48-51`, a rede passada ao PyPhi é `pyphi.Network(sbn, cm=cm)` onde `sbn` vem de `markov_blanket.build_tpm(alpha, k=200, seed=42)` e `cm` vem de `markov_blanket.connectivity_matrix()`. Ambas as matrizes descrevem **exclusivamente** a dinâmica de Möbius + resistência + transferência de `simulate_prior_conflict_hyperbolic.py`. Se todos os subsistemas do worker mudassem suas regras causais (ex.: `integration_loop`, `swap_scheduler`, `freud10d`), a TPM usada pelo PyPhi permaneceria **bit-a-bit idêntica** para um mesmo `alpha`.
2. **Invariância estrutural absoluta (`major_complex = ['M', 'R']`):** Em `connectivity_matrix(nodes6=False)` (`markov_blanket.py:297-302`), `Z` não recebe arestas de entrada (`cm[:, 0] = [1, 0, 0, 0]`) e `T` só aponta para `{R, T}` (`cm[3, :] = [0, 0, 1, 1]`). Pela exclusão IIT 3.0, apenas o par recíproco `{M, R}` forma um complexo irredutível. Nos **`1.092` eventos** de `kernel.phi_iit` em `data/shared_workspace.sqlite`, `major_complex` foi `['M', 'R']` em **`100%` dos casos**, com `big_phi_iit3` variando apenas entre `0.699581` e `0.923812` conforme o índice de estado `(Z,M,R,T)` e os 3 valores de `alpha`. Os nós `Z` (`producing`) e `T` (`phi_meta`) jamais integram o complexo medido (atuam apenas como condições de fundo sobre `{M, R}`).
3. **Divergência metodológica `sbn` vs `joint` (`[DADO]`):** O experimento offline `scripts/experiments/run_blanket_pyphi.py:135,142` usa a TPM **conjunta** `16×16` (registrando `Φ_sistema = 0.0` e `E[Φ(M,R)] ∈ [0.00144, 0.00375]` em `blanket_pyphi.sqlite`, porque `Z` é exógeno e o grão binário torna ~90% dos estados auto-persistentes). Já `phi_iit.py:50` passa `sbn` (`16×4`, marginais por nó assumindo independência condicional) para `pyphi.compute.major_complex(net, state)`, produzindo `big_phi_iit3 ≈ 0.70–0.92`. Ou seja, além de medir o modelo clínico e não o worker, o valor publicado em `kernel.phi_iit` usa a aproximação marginal `sbn` enquanto `blanket_pyphi.md` alertava que a estrutura conjunta tinha `Φ ~ 10⁻³`.

**O que seria necessário para o blanket medir a arquitetura real do worker:**
1. **Nós = macrovariáveis reais do worker**, organizadas numa partição FEP genuína (ambiente/carga externa ↔ fronteira sensório-ativa ↔ estado interno recorrente do worker).
2. **TPM = estimada empiricamente sobre transições reais `S_t → S_{t+1}`** registradas pelo próprio runtime (`kernel.cycle`, `integration_loop.sqlite`, `shared_workspace.sqlite`), validada contra controle nulo de independência marginal (`null_tpm`) e com taxa de cobertura explícita.
3. **Conectividade `cm` = derivada do grafo causal real** da malha (arestas fortes produtor→consumidor verificadas em código/dados, conforme `OW-STU-017 §4.2`), nunca copiada de equações clínicas.

---

## 5. Limites Computacionais e Orçamento no Ciclo de ~60s

### 5.1 Medições empíricas de latência (`[DADO]`)

Medições realizadas diretamente no ambiente ativo (`/content/omni_worker/.venv/bin/python`, Xeon 12 cores @ 2.20GHz, 83 GiB RAM) e comparadas ao histórico de produção em `data/shared_workspace.sqlite` e `scripts/experiments/blanket_pyphi.sqlite`:

| Operação medida | Tempo observado | Origem / Condição |
|---|---|---|
| `kernel.cycle` em produção (`n=191` últimos 200 ciclos) | **`0.609s` mediana** / `12.600s` p95 / **`32.102s` máx** | `data/shared_workspace.sqlite` (mediana = *cache hit* em `_IIT3_CACHE`; p95/máx = *cache miss*) |
| `integration_loop` (`n=200` últimos ciclos) | **`0.428s` mediana** / `22.904s` máx (`CYCLE_TIMEOUT_S = 25s`) | `data/integration_loop.sqlite` |
| `markov_blanket.build_tpm(0.5, k=200, nodes6=False)` (frio / quente) | **`9.341s` frio / `9.215s` quente** | Benchmark `.venv` (98% do tempo é rejection sampling de `d_H(mu, TARGET) <= 0.3` em `_sample_consistent`) |
| `pyphi.compute.major_complex` (4 nós, `sbn`, `cm4` esparso) | **`2.108s`** (total c/ `build_tpm`: **`11.031s`**) | Benchmark `.venv` (`seed=42`, `k=200`) |
| `run_blanket_pyphi.py` (4 nós, `joint` 16×16, `k=600`) | **`38.61s – 38.83s`** por `alpha` | `scripts/experiments/blanket_pyphi.sqlite` |
| `pyphi.compute.major_complex` em grafo **denso** `cm=ones(4,4)` (`N=4`) | **`12.876s`** | Benchmark `.venv` (`pyphi` com `PARALLEL_CUT_EVALUATION=True` default) |
| `pyphi.compute.major_complex` em anel **esparso** (`N=4` vs `N=5`) | `N=4`: **`1.789s`** · `N=5`: **`>15s`** (abortado) | Benchmark `.venv` (`cm_sparse` grau 2) |

### 5.2 Análise de orçamento e maior `n` viável (`[DERIVADO]` + `[LIMITE]`)

1. **Orçamento do daemon (`60s`):** Embora `INTERVAL_S = 60s` (`scheduler.py:28`), o ciclo do `KernelDaemon` compartilha CPU/event-loop da API `:8081` (com `asyncio.to_thread(run_cycle)`) e deveria manter orçamento `< 5–10s` por ciclo (e `IntegrationLoop` já impõe `CYCLE_TIMEOUT_S = 25s`). Hoje, `phi_iit.py` só não estoura o ciclo todo minuto graças ao `_IIT3_CACHE` em RAM (32 entradas, perdido a cada restart; cada combinação inédita de `(alpha, state)` entre 56×16 = 896 possíveis custa `~11s`). Além disso, `phi_iit.py` **não desativa `pyphi.config.PARALLEL_CUT_EVALUATION`** (que é `True` por padrão no PyPhi `1.2.0`), abrindo risco de fork/multiprocessing dentro do processo FastAPI.
2. **Gargalo duplo (`2^n` estados × `k` amostras × `3^n / O(n^5 3^n)` PyPhi):**
   - **Lado da TPM (`2^n · k`):** Se a TPM continuar sendo Monte Carlo com rejection sampling (`_sample_consistent`), `n=6` (`64` estados) com `~27` estados inalcançáveis (`6000 × 4` tentativas por estado inalcançável!) já ultrapassa facilmente `60s`. Se a TPM for **empírica a partir de logs reais**, o custo de construção cai para **`< 0.05s`** (`O(T)` sobre `T` ciclos), mas surge o **limite estatístico**: para estimar `2^n` linhas com cobertura `>= 50%` e `>= 10–20` transições/estado visitado sobre uma janela de ~24h (`~1.440` ciclos a 1/min; hoje há `4.268` eventos `kernel.cycle` e `1.533` em `integration_loop.sqlite`), **`n=4` (`16` estados)** e **`n=5` (`32` estados)** são bem cobertos; **`n=6` (`64` estados)** é limítrofe; **`n >= 8` (`256` estados)** fica subamostrado (maioria dos estados não visitados → artefatos de auto-loop).
   - **Lado do PyPhi (`major_complex` vs `sia`):**
     - **Online síncrono no ciclo de `60s`:** O maior `n` viável com segurança é **`n = 4`** (com conectividade esparsa e TPM empírica sem MC: `~1.8–2.1s`; se pré-computada fora do loop, `0ms` no hot path). **`n = 5`** com `major_complex` (`> 15s` mesmo em anel esparso) já consome >25% do ciclo e ameaça o teto de 25s em grafos com grau >= 3.
     - **Assíncrono / periódico offline (ex.: janela móvel a cada 15–60 min):** **`n = 5` a `6`** com `cm` esparso (ou avaliando `sia` no subsistema candidato em vez de `major_complex` exaustivo sobre `2^n` subconjuntos). **`n = 7–8`** é viável apenas offline em minutos (`OW-STU-016`: teto prático PyPhi ~10–12 nós IIT 3.0 / ~6–8 nós com estrutura completa; `pyphi_validator.py` trunca em 8 nós). **`n >= 10`** é **inviável** no orçamento do daemon (`[LIMITE]` estrutural do PyPhi).

---

## 6. Proposta Concreta de Arquitetura-Alvo para o Blanket do OmniWorker

**[INTERPRETAÇÃO]** Recomenda-se **desacoplar** a dinâmica clínica de Poincaré (mantida como experimento isolado `[EXP]` em `psychoanalysis/markov_blanket.py`) de um **Worker Operational Blanket** dedicado a medir a arquitetura real do `omni_worker`.

### 6.1 Candidatos a Nós (Partição FEP Real sobre o Runtime)

**Núcleo Online (`n = 4`, compatível com orçamento `< 3s` em cálculo periódico/assíncrono e cobertura estatística em `1.440` ciclos/dia):**

| Nó | Papel FEP | Sinal real do OmniWorker (fontes verificadas) | Critério de binarização (com histerese / não-degenerado) |
|---|---|---|---|
| **`W`** | **External** (Demanda / Ambiente de trabalho) | `producing` (`n_records > 0` ou `gpu_util > 5%`) combinado com chegada de requisições/eventos externos (`models`, `mesh_topics` fora do `kernel.*`). | `1` se ativo/demandado no ciclo (taxa histórica observada ~37%). |
| **`S`** | **Blanket — Sensory** (Erro preditivo & Pressão material) | Composto contínuo de erro e pressão de entrada: `expectation.pred_err` (`integration_loop.sqlite`) + `phi_meta.pressure_load` (`psi_io/vram/mem/cpu/load`, `phi_meta.py:52`) + `metastability.c_soma`. | `1` se acima da mediana móvel (ou `pressure_load >= P_hi` / `pred_err` alto), com banda morta de Schmitt para evitar *chattering*. |
| **`I`** | **Internal** (Estado recorrente interno: Brains + Aparato) | Estado interno de processamento/acoplamento: `phi_layer.phi_internal` + `freud10d.tension` (ou `sovereign_kuramoto.kuramoto_r_pair` / `attractor_score`). *(Requer ordenar `phi_iit` para o **fim** de `scheduler.run_cycle()`, após `freud10d`/`kuramoto`/`ignition`).* | `1` se acima da mediana/quantil da janela (garantindo entropia marginal `H(I) > 0.3` bits — evitando o colapso `M=1` em 100%). |
| **`A`** | **Blanket — Active** (Ação regulatória & Broadcast) | Ação efetora do runtime sobre si e sobre os brains: `homeostasis.throttled` OR `swap_scheduler` eviction OR `abs(modulation.swap_threshold_delta) > 0` OR `workspace.ignited` / `sovereign_logic.gate == "pass"`. | `1` quando o sistema exerce regulação/broadcast ativo no ciclo. |

**Extensão Offline (`n = 6`, janela de 24h–72h, atualização assíncrona a cada 30–60 min):**
- **External:** `W_demand` (carga/ativações dos brains) + `W_soma` (pressão de hardware `pressure_load` / temperatura / PSI).
- **Blanket:** `S_err` (`expectation.pred_err` + `dendritic.contract_drift`) + `A_ctrl` (`homeostasis`/`swap_scheduler`/`modulator` + `ignition`).
- **Internal:** `I_brain` (`phi_layer.phi_internal` + `attractor_score`) + `I_basal` (`freud10d.tension` + `kuramoto_r_pair` + `meaning_maker.meaning_score`).

### 6.2 Fonte de Dados para TPM, Conectividade e Calibração Online

1. **Fonte da TPM (sem constantes simuladas):**
   - Extrair séries alinhadas por timestamp de `data/shared_workspace.sqlite` (`kernel.cycle`, `4.268` eventos disponíveis) cruzadas com `data/integration_loop.sqlite` (`cycles`, `1.533` ciclos disponíveis).
   - Construir a TPM empírica `P(S_{t+1} | S_t)` sobre janela deslizante (ex.: últimos `W = 360` a `1.440` ciclos = 6h–24h), com:
     - **Suavização de Dirichlet / fallback documentado** (prior marginal ou Dirichlet `ε_dir` apenas se cobertura `>= 0.50`, evitando auto-loops absorventes artificiais quando `coverage < 0.50` — mesmo padrão de qualidade de `relatorios/sync_20261201/mesh_pyphi_neural_projection.py:145-155`).
     - **Controle nulo obrigatório (`phi_null`):** calcular `Φ` também sobre a TPM marginal independente (`tile(marginal_p)`) e reportar `phi_above_null = phi_emp - phi_null`.
2. **Conectividade `cm` baseada no grafo real:**
   - Derivar `cm` apenas de acoplamentos fortes reais do código (ex.: `W → S`, `S ↔ I`, `I → A`, `A → W` via feedback/swap/throttling — fechando o loop ativo para permitir que o próprio blanket `S, A` e `I` integrem o complexo sem exogeneidade forçada onde há feedback real) e validar empiricamente com *Transfer Entropy* / causalidade de Granger entre séries contínuas.
3. **Calibração online de limiares (substituindo constantes hardcoded):**
   - Substituir limiares estáticos (`0.45`, `0.50`, `TARGET=[0.6, 0.4]`) por quantis rolantes (mediana / P25–P75 sobre janela de `W` ciclos) com histerese (banda Schmitt), mantendo as constantes clínicas antigas isoladas no módulo teórico.
4. **Camada contínua complementar (mitigando a perda da discretização binária):**
   - Como demonstrado em `docs/results/blanket_pyphi.md`, binarizar variáveis contínuas destrói informação (`Φ ~ 10⁻³` no `joint`). Portanto, manter `Φ_IIT` empírico (4–6 nós) como métrica `[EXP]` periódica **acompanhada** de medidas contínuas sem teto exponencial: `Φ*` gaussiano (Oizumi 2016) ou *Transfer Entropy* multivariada sobre `(W, S, I, A)` contínuos, `phi_meta` (subsistemas) e `ignition` GWT-lite.

---

## 7. Riscos e Limitações Epistêmicas

| Risco | Classificação | Evidência / Impacto | Mitigação |
|---|---|---|---|
| **Falsa atribuição de integração do worker** | **[DADO]** | Hoje `kernel.phi_iit` publica `big_phi_iit3 ∈ [0.70, 0.92]` sugerindo medição IIT do worker, quando 100% da TPM vem de `simulate_prior_conflict_hyperbolic.py` e `major_complex` é sempre `['M', 'R']`. | Rotular explicitamente a origem da TPM no payload (`tpm_source: "poincare_clinical_prior"` vs `"empirical_runtime"`) até migrar para TPM empírica. |
| **Não-Markovianidade do runtime** | **[LIMITE]** | O worker possui memória persistente (`memtrias.sqlite`, `scars.sqlite`, `narrative.sqlite`, `freud10d` singleton, `attractor` deque de 256). A propriedade de Markov `P(S_{t+1} | S_t, S_{<t}) = P(S_{t+1} | S_t)` é apenas aproximada na escala de 60s. | Reportar `big_phi_iit3` estritamente como `[EXP]` / `[PRX]` sobre abstração Markoviana de 1º ordem + `phi_above_null`. |
| **Bloqueio do daemon por *cache miss* e paralelismo PyPhi** | **[DADO]** | `compute_iit3_from_blanket` leva `11.0s` (cache miss) e `phi_iit.py` não desliga `PARALLEL_CUT_EVALUATION = True`. | Mover o cálculo PyPhi para worker assíncrono / cadência desacoplada (ou TPM empírica sem MC) e setar `PARALLEL_* = False` no `pyphi.config`. |
| **Desordem de execução no `scheduler.py`** | **[DADO]** | `phi_iit` roda na linha 115, antes de `regime`, `metastability`, `freud10d`, `sovereign_kuramoto`, `dendritic` e `ignition` (linhas 140–221). | Qualquer nó do blanket que consuma esses sinais exige executar o blanket no **final** de `run_cycle()` (antes apenas de `publish_feedback`). |
| **Bug silencioso em `ignition.py`** | **[DADO]** | `ignition.py:92` lê `metastability.get("coherence_t")`, mas `metastability.py:112` publica `"coherence_now"`. Assim `coherence_t` é sempre `None` e o critério de coerência nunca barra ignição. | Corrigir a leitura para `coherence_now` em etapa de implementação futura (fora do escopo read-only desta auditoria). |
| **Perda de informação por binarização & `sbn` vs `joint`** | **[DADO] + [LIMITE]** | `phi_iit.py:50` usa `sbn` (independência condicional forçada → `0.70–0.92`) enquanto `run_blanket_pyphi.py` com `joint` dá `0.001–0.004`. Além disso, `M=1` constante (`100%`) zera qualquer poder discriminativo desse bit. | Exigir entropia mínima por bit (`0.1 < p < 0.9`), validar `joint` vs `sbn`, e parear com `Φ*` gaussiano contínuo. |
