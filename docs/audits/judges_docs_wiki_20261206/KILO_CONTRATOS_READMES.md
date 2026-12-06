<!-- doc_id: OW-JUDGE-KCR-001 | title: Juiz KILO_CONTRATOS_READMES — Compilado de Contratos e READMEs (Fatia 1) | author: kilo | date: 2026-12-06 | status: proposal -->
# KILO_CONTRATOS_READMES — Compilado de Contratos e READMEs derivados do código/FAISS

**Mandato:** BRIEF (`docs/audits/judges_docs_wiki_20261206/BRIEF.md`). Regra: SOMENTE LEITURA em `src/`, `README.md`, `docs/wiki/`, `docs/results/`, `omni_code_index/`. Nenhum contrato automático genérico. Nenhuma edição de `README.md` ou `docs/wiki/` ainda. Este arquivo é proposta para decisão conjunta posterior.

## 1. Fatia 1 — Mapeamento dos 23 subpacotes de `src/omni_coworker/`

Contagem verificada via `ls src/omni_coworker/` (excluindo `__pycache__` e arquivos soltos do nível raiz: `__init__.py`, `app.py`, `cli.py`, `DIRECTORY_CONTRACT.yaml`).

### 1.1 Com README.md (10)

| Subpacote | Caminho | README | Status |
|---|---|---|---|
| agency | `src/omni_coworker/agency/` | sim | revisado em CODE_README_CONFORMANCE (§4, tabela agency) |
| agents | `src/omni_coworker/agents/` | sim | — |
| brain | `src/omni_coworker/brain/` | sim | `server.py` é adapter proxy para `:8098/:8099` (DIRECTORY_CONTRACT.yaml:18-20) |
| kernel_hooks | `src/omni_coworker/brain/` → `kernel_hooks/` | sim | host_state.py:295, compute.py |
| orchestration | `src/omni_coworker/orchestration/` | sim | swap_scheduler.py:47-112 com `__main__` |
| safety | `src/omni_coworker/safety/` | sim | gate.py:55-57 `OMNI_GATE_FAIL_CLOSED`, care.py::escalate |
| server | `src/omni_coworker/server/` | sim | erika_torch_server.py real, não-stub |
| soma | `src/omni_coworker/soma/` | sim | probe.py:182-183 retorna `gpu`/`virt` sempre |
| soul | `src/omni_coworker/soul/` | sim | api.py prefixo `/soul`, dodeca.py casas S01-S15 |
| store | `src/omni_coworker/store/` | sim | code_index.py constrói o índice FAISS/parquet |

### 1.2 Sem README.md (13)

| Subpacote | Caminho | Motivo de destaque |
|---|---|---|
| activation_beta | `src/omni_coworker/activation_beta/` | attractor.py alterado pós-07:10 (10cf19c, 7f75ce5) |
| audit | `src/omni_coworker/audit/` | immutable_audit.py (canonical audit bridge) |
| cosmophysics | `src/omni_coworker/cosmophysics/` | benchmark/ingest/observer/render/export |
| integration_loop | `src/omni_coworker/integration_loop/` | loop/modulator/schema alterados pós-07:10 (c2dac1e, 7f75ce5) |
| kernel_daemon | `src/omni_coworker/kernel_daemon/` | regime.py, scheduler.py, phi_iit.py alterados pós-07:10 |
| memory | `src/omni_coworker/memory/` | memtrias_ai.py, provenance.py |
| metacognition | `src/omni_coworker/metacognition/` | issue_prediction.py |
| narrative | `src/omni_coworker/narrative/` | identity/lalangue/life_story/phylogenetic_signature |
| psychoanalysis | `src/omni_coworker/psychoanalysis/` | plasticity_resource.py alterado pós-07:10 (cegueira VRAM) |
| psychology | `src/omni_coworker/psychology/` | scars.py (tópico soma.scar no bus) |
| security | `src/omni_coworker/security/` | adversarial_detector.py, tool_guard.py |
| shared_workspace | `src/omni_coworker/shared_workspace/` | bus/schema/store/api (data/shared_workspace.sqlite) |
| vendor | `src/omni_coworker/vendor/` | excluído do índice FAISS (manifest.json:18) |

**[DADO]** 10/23 têm README; 13/23 não têm. [LIMITE] A contagem de "166 arquivos .py" do BRIEF não foi recontada aqui; `DIRECTORY_CONTRACT.yaml` declara `modules.total: 40` vs 49 reais (CODE_README_CONFORMANCE.md:35) — já desatualizado em 2026-11-02.

## 2. Inspeção de `omni_code_index/` — cobertura FAISS vs commits pós-07:10

### 2.1 manifest.json (verificado)

`omni_code_index/manifest.json:1-20`:
- model: `sentence-transformers/all-MiniLM-L6-v2`, dim 384
- chunks: 4111, files: 585, `faiss: true`
- precision: `tardellirs/colibri-embed-ptbr`, dim 768, precision_chunks: 2529
- `incremental_hits: 0`, `incremental_misses: 4111` (build do zero, não incremental)
- `built_utc: 2026-12-06T07:10:32.918230+00:00`
- `excluded`: secret paths + `.cache, .git, .kernel_target, .kilo, .kilocode, .mypy_cache, .pytest_cache, .ruff_cache, .venv, __pycache__, build, data, dist, logs, node_modules, omni_code_index, runtime_config, site-packages, staging, state, vendor, venv`

### 2.2 chunks.parquet (verificado)

`omni_code_index/chunks.parquet`: 4111 rows × 4 colunas (`path`, `kind`, `name`, `text`). Subpacotes indexados confirmados: todos os 23 acima (mais arquivos soltos raiz). [DADO] Consulta direta ao parquet via `pandas`.

### 2.3 Cobertura FAISS vs commits pós-07:10

O índice foi built em `07:10:32Z`. `git log --since="2026-12-06 07:10:32"` mostra que **todos** os commits de código do dia são posteriores (16:23–22:34). Logo, **nenhuma alteração de código de hoje está coberta pelo FAISS**. [LIMITE] O índice está estático em relação ao estado de trabalho atual.

Arquivos de código alterados após 07:10 e **ausentes/desatualizados no FAISS** (via `git log --since` + conferência no parquet):

| Commit | Hora | Arquivos de código alterados | Cobertura FAISS |
|---|---|---|---|
| c2dac1e | 20:01:33 | `src/omni_coworker/soma/gpu_wear.py` (**NOVO**) | **0 chunks** — ausente do índice |
| c2dac1e | 20:01:33 | `integration_loop/modulator.py`, `kernel_daemon/regime.py`, `kernel_daemon/scheduler.py`, `kernel_hooks/host_state.py`, `psychoanalysis/plasticity_resource.py` | desatualizados (built 07:10) |
| 7f75ce5 | 18:50:46 | `activation_beta/attractor.py`, `integration_loop/modulator.py`, `integration_loop/schema.py`, `kernel_daemon/scheduler.py`, `server/erika_gguf_server.py` | desatualizados |
| 1c4a669 | 19:26:50 | `server/erika_gguf_server.py` (`--parallel`) | desatualizado |
| 10cf19c | 18:57:59 | `activation_beta/attractor.py` | desatualizado |
| 450f9ef | 16:43:33 | `agency/doctor.py` (**NOVO**), `kernel_daemon/scheduler.py`, `scripts/omni_supervisor.sh` | doctor.py ausente; scheduler desatualizado |
| cf40eca | 16:39:58 | `kernel_daemon/phi_iit.py` | desatualizado |

**[DADO]** `soma/gpu_wear.py` tem 21.292 bytes (criado 19:59) e **zero chunks** no `chunks.parquet` (consulta `path.str.contains('gpu_wear')` → 0 rows). [LIMITE] Não foi possível reindexar (regra de somente leitura em `omni_code_index/`).

## 3. Cruzamento com revisões anteriores

### 3.1 CODE_README_CONFORMANCE.md (OW-OPS-003, 2026-11-02)

12 READMEs reescritos bilíngues (pt-BR primário); 11 divergências corrigidas (tabela §1). Lacunas §2:
- `DIRECTORY_CONTRACT.yaml`: `modules.total: 40` vs 49 reais; omite `agency/dunker.py`, `swap_scheduler.py:105`, `state_guard.py:131` (`__main__`); `systemd_units: []`.
- `scripts/` sem README (`build_kernel.sh`, `guard_sanitize.py`, `refactor_battery/run_battery.py`, `supervisor_battery/run_supervisor_battery.py`).
- `tests/` sem mapa.
- Módulos não re-exportados nos `__init__.py`: `agency/affect_tracer`, `agency/dunker`, `orchestration/swap_scheduler`, `store/state_guard`, `store/audit_adapter`, `safety/care`.
- Endpoints propostos e inexistentes: `/gate/pending`, `/gate/decide`, `/supervisor/review`, `/soul/affect/conversation` (AUDIT_CLINE.md:79, CONVERSATIONAL_AFFECT_STUDY.md:140).
- Continuidade: `node.db` fora de `OMNI_STATE_DIR` (orchestrator `agent_orchestrator.py:19`); swap busy-detection monotônica (`swap_scheduler.py:41-43`); witness hardcoded `data/witness.jsonl` (`app.py:107`); `_manifest_hash` trunca 1MB (`state_guard.py:47`); gate falha permanente (`gate.py:39-41`); `app.py:29-32` `except: pass`; soma probe sem loop periódico; `affect_tracer` não wireado em `/brain/chat` (`server.py:94-103`); `external_cli_agent.py:52` `OPENAI_BASE_URL` hardcoded; `cpu_percent(interval=0.0)` primeiro hit frio (`probe.py:177`).

### 3.2 DOCS_INDEX.md (OW-IDX-001)

Índice ativo dos docs: submissões (PAPER_WRITEUP*), auditorias (AUDIT_*), estudos (OW-STU-*), ops (KAGGLE_SETUP_VALIDATION, PENDING_ROADMAP, CODE_README_CONFORMANCE), care, meta. Topologia dual-model: worker API `:8081`, analyst `:8098`, executor `:8099`.

### 3.3 docs/reviews/ (2026-12-06)

- `FINAL_REPORT_2026-12-06.md`: 494 code/docs + 771 corpus, 47 lotes, 0 pendentes.
- `review_coverage.json`: todos os arquivos de `src/omni_coworker/**` revisados por `kilo-free` em lotes 1-30 (último `13:27:04`); scripts batch 24-25; tests batch 26-30; docs batch 31. Revisão por arquivo ≠ README existente.
- `TURN_REVIEW_2026-12-06.md`: runtime :8081/:8098/:8099 vivos; bus `shared_workspace.sqlite` 149.636 eventos; 12 tópicos zero em 4h; P0 cegueira VRAM em `plasticity_resource.py:343-357` (lê `vram_ratio`/`temp_ratio` mas `kernel.soma` emite `gpu_vram_used_gb`/`gpu_vram_total_gb`/`gpu_temp_c`); P1 observabilidade; P2 modulação executor↔analyst.
- `ACERVO_SYNTHESIS_2026-12-06.md`: síntese do livro + Admissibilidade v2.0; 10 conceitos operacionalizáveis (entrada→processamento→saída em tópicos de bus).
- `docs/results/POSTFIX_REPLICATION_AND_COUPLING_20261206.md`: replicação pós-correções (`batch_20` 500/500, 90,0% vs 88,8%; resgate 98,57%); desgaste físico GPU (`soma/gpu_wear.py`, Arrhenius+Rainflow, 8.893 probes); conciliação com Admissibilidade v2.1 (fronteira host soberano i5 vs VM L4).

## 4. Propostas de contratos reais e READMEs (derivados do código/FAISS, não genéricos)

Abaixo, contratos extraídos do código real (arquivo:linha) e READMEs propostos para os 13 subpacotes sem README + atualizações para os 10 que já têm. Cada proposta cita a fonte no código. Não são contratos automáticos genéricos: cada cláusula mapeia para símbolos, rotas, env vars ou schema reais do repositório.

### 4.1 Contratos de camada (api/rotas/env/CLI) já existentes — inventário de referência

Do `app.py:17` (`create_app()`) e CODE_README_CONFORMANCE.md §4:

| Rota | Método | Handler real | Fonte |
|---|---|---|---|
| `/soma/probe` | GET | `soma.probe.probe_recorded()` | app.py:34-38 |
| `/agency/missions` | GET | `teleology.generate_missions` + `compute_omega_teleology` | app.py |
| `/agency/dunker` | GET | `dunker.dunker_architecture` | app.py:89 |
| `/agency/witness` | GET | `read_witness` + `verify_witness` (`data/witness.jsonl`) | app.py:102 |
| `/safety/check?action=` | GET | `matrix.check_permission` + `gate.evaluate_action` | app.py |
| `/safety/care?reason=&state_uf=&age=` | GET | `care.escalate` → `{level, resources, referral_text}` | app.py:60 |
| `/dream/cycle` | POST | `agency.dream.dream_cycle()` | app.py |
| `/curiosity/explore?topic=&k=` | GET | `agency.curiosity.explore` | app.py |
| `/kernel/status` | GET | `kernel_hooks.compute.kernel_status` | app.py |
| `/soul/state`, `/soul/dodeca`, `/soul/stream`, `/soul/`, `/soul/static/` | GET | `soul/api.py` | soul/api.py |
| `/brain/*` (health, activations, affect, executor/health, topology, chat, unload, reload) | GET/POST | `brain/server.py` → `erika_torch_server.py` `:8098/:8099` | brain/server.py |

Env vars lidas no código (todas): `ERIKA_HOST/PORT`, `ERIKA_EXECUTOR_PORT`, `ERIKA_ACTIVATIONS_LOG`, `OMNI_STATE_DIR`, `OMNI_CODE_INDEX_DIR`, `OMNI_ORCHESTRATOR_DIR`, `OMNI_GATE_DB`, `OMNI_GATE_FAIL_CLOSED`, `OMNI_SOMA_INJECT`, `OMNI_SWAP_EVICT_THRESHOLD`, `OMNI_SWAP_RELOAD_THRESHOLD`, `OMNI_SWAP_MAX_UNLOADED_MIN`, `OMNI_ANALYST_CONFIG`, `OMNI_NODE_ROOT`, `OMNI_AGENTS_CONFIG_DIR`, `OMNI_MODES_STATE`, `OMNI_EXTERNAL_CLI_WORKDIR`, `OMNI_CLI_<NAME>`, `KAGGLE_*`, `COLAB_*`, `OMNI_KERNEL_SRC`, `OMNI_KERNEL_CRATES` (CODE_README_CONFORMANCE.md:149-157).

CLI: `omni-coworker serve [--port]`, `doctor`, `demo [--task]`, `soul-export [--out]`, `missions`; `__main__`: `swap_scheduler [--interval-s|--once]`, `state_guard [--once|--interval-hours|--restore]`, `agent_orchestrator` (CODE_README_CONFORMANCE.md:144-147).

### 4.2 READMEs propostos para os 13 subpacotes sem README

Cada entrada: contrato (o que o subpacote expõe) + fonte de código + seções sugeridas do README.

#### 4.2.1 `activation_beta/` — SEM README
**Contrato:** spectral/attractor/dendritic tools para o subsistema de ativação beta. `attractor.py` expõe `push()` (aceita `hidden_norms` após 10cf19c) e é lido por `kernel.coupling_snapshot` (`attention_entropy_last`, `attractor_score`, `drift_scale` pós 7f75ce5). `phi_layer.py`, `hidden_spectral.py`, `spiking_glial.py`, `dendritic_morphology.py`, `dendritic_scan.py`, `neuroanatomy.py`, `framing_detector.py`, `attractor_bench.py`.
**Fonte:** `src/omni_coworker/activation_beta/attractor.py` (alterado 10cf19c, 7f75ce5 — pós-07:10, fora do FAISS).
**README sugerido:** Files/Arquivos; `push(hidden_norms)` schema; relação com `kernel.coupling_snapshot` e `attractor_ceiling`; `__init__.py` re-exports; limitações (sem `__main__`, não é serviço standalone).

#### 4.2.2 `audit/` — SEM README
**Contrato:** `immutable_audit.py` — sistema de auditoria imutável canônico; ponte via `store/audit_adapter.py:43-49` (`audit_verify()` verifica witness local, não cadeia canônica). Fallback para `agency.witness` hash-chain.
**Fonte:** `src/omni_coworker/audit/immutable_audit.py`; `store/audit_adapter.py:43-49`.
**README sugerido:** `audit_append`/`audit_verify` assinaturas; política de fallback; relação com `data/witness.jsonl`; não há `__main__`.

#### 4.2.3 `cosmophysics/` — SEM README
**Contrato:** benchmark/export/ingest/observer/render para o estudo cosmofísico (PLE, trajetórias `.npz`, poles por camada). `build_cosmo_benchmark_100.py`, `cosmo_queue_10k.py`, `run_layer_pole_study.py` (scripts).
**Fonte:** `src/omni_coworker/cosmophysics/{benchmark,export,ingest,observer,render}.py`.
**README sugerido:** Files/Arquivos; pipeline de ingestão → parquet ZSTD; relação com `docs/results/GEMELO_RETIRED_20261206_SYNTHESIS.md` (32f3a8e).

#### 4.2.4 `integration_loop/` — SEM README
**Contrato:** `loop.py` publica `feedback.loop`; `modulator.py` aplica `hold_boundary` e `swap_threshold_delta` (P0: cegueira VRAM — lê `vram_ratio`/`temp_ratio` mas `kernel.soma` emite `gpu_vram_used_gb`/`gpu_vram_total_gb`/`gpu_temp_c`, plasticity_resource.py:343-357); `schema.py` (alterado 7f75ce5); `adapters.py`, `api.py`, `consumer.py`, `quilting.py`, `stages.py`, `store.py`, `bion_bridge.py`.
**Fonte:** `integration_loop/modulator.py:117`; `plasticity_resource.py:343-357`; `loop.py`; `schema.py`.
**README sugerido:** tópicos de bus publicados/consumidos; contrato `feedback.loop` → consumidores (`swap_scheduler.py:150`, `agent_orchestrator.py:186`, `curiosity.py:32`); adapter de soma (derivar `vram_ratio = gpu_vram_used_gb / gpu_vram_total_gb`, `temp_ratio = gpu_temp_c / 85.0`); `bion_bridge.py` ponte com `psychoanalysis/`.

#### 4.2.5 `kernel_daemon/` — SEM README
**Contrato:** daemon in-process do worker `:8081`. `scheduler.py` (ciclos ~60/h, publica `kernel.homeostasis/metastability/affect/soma/soul/attractor/phi_*`); `api.py`; `collector.py`; `features.py`; `feedback.py`; `homeostasis.py`; `ignition.py`; `metastability.py`; `phi_iit.py` (PyPhi fork deadlock desabilitado cf40eca); `phi_meta.py`; `regime.py` (Page-Hinkley `wear_rate_norm`, alterado c2dac1e); `scheduler.py` (alterado c2dac1e, 7f75ce5, 450f9ef).
**Fonte:** `kernel_daemon/scheduler.py`; `kernel_daemon/regime.py`; `kernel_daemon/phi_iit.py`; `kernel_hooks/host_state.py:295`.
**README sugerido:** ciclo do daemon; tópicos publicados; `regime` e Page-Hinkley; `phi_iit` limitações (fork deadlock); relação com `kernel_hooks/compute.kernel_status`.

#### 4.2.6 `memory/` — SEM README
**Contrato:** `memtrias_ai.py` (rehidratação via `scripts/rehydrate_memtrias.py`), `provenance.py` (proveniência de dados/acervo).
**Fonte:** `src/omni_coworker/memory/{memtrias_ai,provenance}.py`.
**README sugerido:** API de leitura/gravação de memtrias; provenance keys; relação com `data/` e `OMNI_STATE_DIR`.

#### 4.2.7 `metacognition/` — SEM README
**Contrato:** `issue_prediction.py` — predição de problemas (`kernel.self_review`, 1 evento na janela 4h per TURN_REVIEW).
**Fonte:** `src/omni_coworker/metacognition/issue_prediction.py`.
**README sugerido:** entrada/saída do preditor; limiares; integração com `feedback.loop`.

#### 4.2.8 `narrative/` — SEM README
**Contrato:** `identity.py`, `lalangue.py`, `life_story.py`, `phylogenetic_signature.py` — camada narrativa/identitária (assinatura filogenética de ingestão via `brain/activations.py` `10cf19c`).
**Fonte:** `src/omni_coworker/narrative/{identity,lalangue,life_story,phylogenetic_signature}.py`.
**README sugerido:** conceitos narrativos; `phylogenetic_signature` relação com `hidden_norms`/`attractor.py`.

#### 4.2.9 `psychoanalysis/` — SEM README
**Contrato:** aparelho freudiano numpy, Bion (α/β, container-contained, symbolizer), manta de Markov, CMC hypergraph, defesa, plasticidade. `plasticity_resource.py:343-357` (P0 cegueira VRAM). `freudian_apparatus_numpy.py` tem seções orch/arch/theo mas falta pt (CODE_README_CONFORMANCE §5). `soul/dodeca.py` casas S05/S06/S08/S09/S14/S15 → `unavailable_standalone` (`dodeca.py:44`).
**Fonte:** `psychoanalysis/plasticity_resource.py:343-357`; `psychoanalysis/freudian_apparatus_numpy.py`; `soul/dodeca.py:44`.
**README sugerido:** mapa de módulos → conceitos (α/β, defesa, manta, CMC); `plasticity_resource` `assess_worker_bundle()` contrato de entrada/saída; casas indisponíveis do dodeca.

#### 4.2.10 `psychology/` — SEM README
**Contrato:** `desire_engine.py` (ε_desire = α_lack·β_potential·γ_novelty), `desire_epsilon.py`, `hawking_motivation.py`, `scars.py` (tópico `soma.scar` no bus, scars.py:100).
**Fonte:** `src/omni_coworker/psychology/{desire_engine,desire_epsilon,hawking_motivation,scars}.py`.
**README sugerido:** vetor ε (floor/desire/resistance/novelty/cap); scars tópico de bus; relação com `agency/desire` e `soma`.

#### 4.2.11 `security/` — SEM README
**Contrato:** `adversarial_detector.py`, `tool_guard.py` — detecção adversarial e guarda de ferramentas. Parte da superfície de segurança com `safety/` (gate, matrix, care, jail, supervisor, refusal_*).
**Fonte:** `src/omni_coworker/security/{adversarial_detector,tool_guard}.py`.
**README sugerido:** detecção adversarial fluxo; `tool_guard` escopo; relação com `safety/gate.py` `OMNI_GATE_FAIL_CLOSED`.

#### 4.2.12 `shared_workspace/` — SEM README
**Contrato:** `data/shared_workspace.sqlite` — barramento semântico (149.636 eventos, 26 tópicos ativos/4h, 12 tópicos zero). `api.py`, `bus.py`, `schema.py`, `store.py`. Tópicos zero: `agency.x`, `kernel.x`, `soma.x`, `soul.x`, `soma.probe`, `soul.phi`, `witness.append` (resíduos de teste), `mesh.inference.vllm...` (legado aposentado), `agent.circuit_breaker`, `agent.escalation`, `soma.scar`, `science.turn` (legítimos, zero = ausência de falha).
**Fonte:** `shared_workspace/{api,bus,schema,store}.py`; TURN_REVIEW §2.
**README sugerido:** schema de tópicos; produtores → consumidores; política de tópicos zero (isolamento `OMNI_STATE_DIR` em testes, archivar legado); `store.py` persistência.

#### 4.2.13 `vendor/` — SEM README
**Contrato:** excluído do índice FAISS (`manifest.json:18` excluded). Código de terceiros/vendorizado.
**Fonte:** `manifest.json:18`.
**README sugerido:** nota de exclusão do índice; origem dos vendorizados; não há re-export esperado.

### 4.3 Atualizações propostas para os 10 READMEs existentes (cláusulas derivadas de código pós-07:10)

| README | Atualização proposta | Fonte |
|---|---|---|
| `soma/README.md` | Adicionar `gpu_wear.py` à tabela Files (novo módulo pós-c2dac1e): desgaste térmico GPU (Arrhenius+Rainflow, reset gaps >300s), acoplado a `kernel.gpu_wear`, `kernel.coupling_snapshot.wear`, `modulator` `[regime:execute:wear_throttle]`. Simulação: 8.893 probes, 32,4 dias, 52h wear com VRAM<90%, 2h VRAM≥90% wear≈0. | `soma/gpu_wear.py` (c2dac1e); POSTFIX_REPLICATION §2 |
| `soma/README.md` | Corrigir: `probe()` retorna `gpu`/`virt` sempre (já corrigido, CONFORMANCE #9); adicionar que não há loop periódico de sonda (gap CONFORMANCE #7). | `probe.py:182-183`; CONFORMANCE §3 item 7 |
| `orchestration/README.md` | `swap_scheduler.py` busy-detection monotônica (`activations_buffered > 0` cumulativo) → evict nunca dispara após primeiro uso. Gap conhecido. | `swap_scheduler.py:41-43`; CONFORMANCE §3 item 2 |
| `safety/README.md` | gate falha permanente (`_GATE_FAILED` nunca reseta); `care.py::escalate` existe e serve `/safety/care`. | `gate.py:39-41`; `care.py`; CONFORMANCE #4, #6 |
| `server/README.md` | `erika_gguf_server.py` novo flag `--parallel` (1c4a669) para slots high-context llama-server. | `server/erika_gguf_server.py` (1c4a669) |
| `brain/README.md` | `server.py` proxy httpx p/ `:8098/:8099` (adapter real, não stub). `/brain/unload|reload` → `/erika/unload|reload`. | `brain/server.py:45-65`; CONFORMANCE #3 |
| `agency/README.md` | adicionar `doctor.py` (novo, 450f9ef) e `dunker.py`/`affect_tracer.py` já existentes. | `agency/doctor.py`; CONFORMANCE #5 |
| `store/README.md` | `code_index.py` pipeline e parquet/faiss (já documentado); adicionar `node.db` fora de `OMNI_STATE_DIR` (orchestrator `agent_orchestrator.py:19`) — fora do snapshot. | CONFORMANCE §3 item 1 |
| `soul/README.md` | casas S05/S06/S08/S09/S14/S15 `unavailable_standalone` (`dodeca.py:44`). | `soul/dodeca.py:44`; CONFORMANCE §2 |
| `kernel_hooks/README.md` | `host_state.py:295` separa `host_state="optimal"` de `gpu_state="critical"`; `compute.py` `kernel_status`. | `host_state.py:295`; `compute.py` |

### 4.4 `DIRECTORY_CONTRACT.yaml` — atualização proposta (não é README, mas contrato de diretório)

- `modules.total: 40` → `49` (reais, verificado via `ls src/omni_coworker/*/`).
- `with_main`: adicionar `swap_scheduler.py:105`, `state_guard.py:131` (ambos `__main__`).
- `stubs_and_shims`: adicionar `agency/dunker.py` (adapter real, `dunker.py:1-19`).
- `systemd_units: []` → preencher ou declarar explicitamente que não há units entregues (README raiz declara units não entregues).
- `generated_at` → `2026-12-06` (atual de `2026-11-02T08:00:00Z`).

## 5. Cobertura FAISS vs código — lacunas críticas para decisão

| Item | Evidência | Classificação |
|---|---|---|
| `soma/gpu_wear.py` (novo, c2dac1e 20:01) | 0 chunks em `chunks.parquet` | [LIMITE] não indexado; contrato não derivável via FAISS hoje |
| Todos os `.py` alterados 16:23–22:34 | `built_utc 07:10:32Z` < commit times | [LIMITE] índice estático vs working tree |
| `vendor/` | `manifest.json:18` excluded | [DADO] excluído propositalmente |
| `scripts/` + `tests/` | não raiz de `src/omni_coworker`; fora do escopo do parquet de código do pacote | [LIMITE] coberto por review_coverage.json batches 24-30, mas sem código-faiss |

## 6. Recomendação de próximos passos (para decisão conjunta, sem executar agora)

1. Reindexar `omni_code_index/` (build incremental) para incluir `soma/gpu_wear.py`, `agency/doctor.py` e todos os `.py` alterados pós-07:10 — **somente se a regra de leitura for suspensa**.
2. Escrever READMEs para os 13 subpacotes sem README seguindo o padrão bilíngue pt-BR/EN dos 10 existentes (modelo: `soma/README.md`, `store/README.md`).
3. Atualizar `DIRECTORY_CONTRACT.yaml` (total 49, with_main, dunker, systemd_units, generated_at).
4. Corrigir as 10 lacunas de CONFORMANCE §3 (node.db fora do state dir, swap monotonic, witness path, manifest hash 1MB, gate latch, app except:pass, soma probe loop, affect_tracer wire, ERIKA_PORT hardcode, cpu_percent primeiro hit).
5. Implementar endpoints propostos e inexistentes (`/gate/pending`, `/gate/decide`, `/supervisor/review`, `/soul/affect/conversation`) ou declará-los como não entregues.

**[DADO]** Todas as afirmações acima foram verificadas contra `ls`, `git log`, `manifest.json`, `chunks.parquet` (via pandas), `CODE_README_CONFORMANCE.md`, `DOCS_INDEX.md`, `docs/reviews/*`, `docs/results/POSTFIX_REPLICATION_AND_COUPLING_20261206.md`. Nenhuma edição foi feita em `src/`, `README.md`, `docs/wiki/` ou `omni_code_index/`.
