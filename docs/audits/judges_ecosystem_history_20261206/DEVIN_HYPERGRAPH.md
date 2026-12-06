# DEVIN_HYPERGRAPH — Mapa Navegável do Ecossistema `omni_worker`

**Juiz:** DEVIN_HYPERGRAPH · **Data:** 2026-12-06 · **Fatia:** item 3 do BRIEF
(inspecionar `data/symbolic_hypergraph.json`, serviços/daemons em `scripts/`,
rotas FastAPI, tabelas SQLite e `docs/`).

**Método:** somente leitura. Fontes primárias verificadas nesta sessão:
`data/symbolic_hypergraph.json` (parse JSON), `src/omni_coworker/**` (AST/grep),
`scripts/start_omni_worker.sh`, `scripts/omni_supervisor.sh`,
`runtime_config/pids/` + `ps` (processos vivos), `sqlite3 mode=ro` nos bancos
de `data/`, `docs/DOCS_INDEX.md` e árvore `docs/`. Toda afirmação factual leva
marca **[DADO]**; inferências estão marcadas **[INTERPRETAÇÃO]**.

---

## 1. O artefato: `data/symbolic_hypergraph.json`

| Campo | Valor [DADO] |
|---|---|
| version | `1.0` |
| node_count | `1623` (metadado — o JSON **não** persiste o mapa `nodes`) |
| hyperedge_count | `164` |
| redactions_total | `0` |
| tamanho / mtime | 186.884 bytes · 2026-12-06 23:08:45 UTC · `git status`: ` M` (modificado, não commitado) |

**Cobertura de módulos [DADO]:** 164 hiperarestas = 164 arquivos `.py`
indexados de 167 existentes em `src/omni_coworker/` (**98,2%**). Faltam apenas
três `__init__.py`: `kernel_hooks/`, `metacognition/`, `server/`.

**Composição dos membros** (refs totais 1897 / refs únicas 1485):

| kind | refs | observação |
|---|---|---|
| `mod:` | 164 | 1 por hiperaresta |
| `function:` | 966 | cap `defs[:12]` por módulo na membresia |
| `concept:` | 297 | só 8 conceitos únicos → ~289 refs compartilhadas |
| `import:` | 228 | imports internos `omni_coworker.*` ou relativos |
| `class:` | 142 | cap `defs[:12]` idem |
| `route:` | 79 | 64 paths únicos → 15 paths duplicados entre módulos (`/health` ×4, `/v1/chat/completions` ×2, `/v1/models` ×2, `/erika/*` gguf×torch) |
| `table:` | 21 | 21 tabelas únicas |

**Conceitos (8) [DADO]** e nº de módulos tagueados: `quadrupla_federativa` 66,
`mps_spectral` 62, `dual_brain_swap` 54, `governance_witness` 45,
`memtrias_recalcado` 20, `affect_care` 19, `dodecatiad` 18,
`markov_blanket` 13. São detectados por presença de palavra-chave no fonte
(`_CONCEPT_KEYWORDS`), não por semântica.

**Geração e consumidores [DADO]:**
`store/code_index.py::build_symbolic_hypergraph()` (AST + `redact_token_patterns`,
arquivo `0o600`). Único produtor em runtime:
`scripts/rehydrate_memtrias.py` (roda no boot só quando `memtrias.sqlite` está
vazio; ingere cada hiperaresta como memória `symbolic_body:module:*`). Consumidor
vivo: `search_hypergraph()` é chamado em `brain/server.py` (`/brain/chat`) para
injetar contexto `[symbolic_hypergraph]` no prompt do LLM.

**Limitações verificadas do formato** (relevantes para a ferramenta da §5):

1. **Membresia truncada** — `members = [mod, *defs[:12], *imports[:8], *tables,
   *routes, *concepts]`; `defs` em si para em 25. Funções/classes além do cap
   entram em `node_count` mas **não** em nenhuma hiperaresta → ~138 nós
   (1623 − 1485) inalcançáveis via membros.
2. **Sem mapa `nodes` persistido** — o JSON é só a lista de hiperarestas;
   `node_count` é metadado. Kind/nome de um membro só se infere do prefixo.
3. **Imports relativos perdem contexto** — `from .beta_element import X` dentro
   de `psychoanalysis/` vira `import:beta_element` (sem o pacote). O grafo
   módulo→módulo só é resolvível com segurança para imports absolutos
   `omni_coworker.*`.
4. **Rotas sem prefixo de router** — o regex captura só o path do decorator;
   `APIRouter(prefix=...)` não é registrado (ver §3.4).
5. **Rotas parciais** — regex `@(app|router).(get|post|put|delete)("...")`
   não cobre `websocket`, `add_api_route`, `@app.route`, `APIRouter` montado
   com prefixo dinâmico.
6. **Tabelas só via `CREATE TABLE IF NOT EXISTS` literal** — DDL dinâmico
   (`executescript`, f-strings) escapa.
7. **Staleness** — não há rebuild agendado; o arquivo depende do boot com
   memtrias vazia ou execução manual. Hoje está fresco (23:08) mas pode
   defasar entre boots.

---

## 2. Camada de processos e daemons (verificado em runtime)

`runtime_config/pids/` contém 8 pidfiles; `ps` confirma todos vivos [DADO].
`runtime_config/hw_profile.json`: `{"tier":"std","gpu":"NVIDIA L4","vram_mb":23034}`.
`runtime_config/supervisor_status.json`: `state=ok`, `vram_mib=21179,23034`.

| Processo (pidfile) | Comando real [DADO] | Porta(s) | Função |
|---|---|---|---|
| `worker_api` | `.venv/bin/python -m omni_coworker.cli serve --port 8081` | **:8081** | FastAPI `app.create_app()` + **KernelDaemon** (ciclo ~60s, `OMNI_KERNEL_DAEMON_INTERVAL_S`) + **IntegrationLoop** (ciclo ~60s, `OMNI_LOOP_INTERVAL_S`) in-process via lifespan hooks |
| `brain_executor` | `python -m omni_coworker.server.erika_gguf_server` (gemma-4-E4B-it-qat-q4_0) | API **:8099** · llama.cpp **:18099** | cérebro executor/tático; wrapper Python → `llama-server` CUDA + captura cb_eval → `data/monitor/activation_vectors/*.npz` |
| `brain_analyst` | `python -m omni_coworker.server.erika_gguf_server` (gemma-4-26B-A4B-it-qat-q4_0) | API **:8098** · llama.cpp **:18098** | cérebro analista; mesmo contrato HTTP do executor |
| `brain_judge` | `erika_torch_server` (só tier `xl` ≥60GB ou `OMNI_JUDGE_BRAIN=1`) | :8100 | **NÃO está rodando** — tier std/L4 [DADO] |
| `state_guard` | `python -m omni_coworker.store.state_guard` | — | snapshots/restore de `$OMNI_STATE_DIR` com retenção `N_SNAPSHOTS`, cópia segura de SQLite (exclui `-wal/-shm`, `sqlite3.Connection.backup()`) |
| `swap_scheduler` | `python -m omni_coworker.orchestration.swap_scheduler` | — | despeja/recarrega executor :8099 por pressão de VRAM (evict ≥0.94, reload <0.75, cooldown 300s) |
| `archive_loop` | `bash scripts/archive_worker_state.sh --loop 3600` | — | tarball horário do estado → Drive (`/content/drive/MyDrive/omni_worker_backups`) |
| `pulse_sync` | `bash scripts/pulse_dashboard_sync.sh --loop 1800` | — | exporta `data/dashboard/latest.json` + `docs/data/dashboard/latest.json`, commit+push GitHub+GitLab a cada 30min |
| `omni_supervisor` | `bash scripts/omni_supervisor.sh --loop 60` | — | watchdog: sonda endpoints/pidfiles, publica `ops.supervisor` no barramento, re-executa `start_omni_worker.sh up` idempotente com rate-limit (300s) e circuit-breaker (5 falhas) |

**Orquestração [DADO]:** `scripts/start_omni_worker.sh` é o bring-up único
(`up|--no-brains|--reindex|status|stop`): bootstrap `restore_env.sh` → venv/deps
→ kernel Rust (`vendor/kernel`, 6 crates Cargo) → restore de estado → assets HF
→ code index (384D+768D, `omni_code_index/`) → brains sequenciais (GGUF via
`llama-server` compilado com patch `vendor/llama_cb_eval.patch`; fallback torch
NF4) → API → daemons auxiliares → reidratação `memtrias` se vazia.
`ensure_llama_server` clona/compila `/content/llama.cpp` se necessário.

**Kernel Rust [DADO]:** `vendor/kernel/` contém 6 crates (`kernel_compute`,
`metrics`, `freud10d`, `sovereign_kuramoto`, `entropic_memory`,
`expectation_rs`). Sem os `.so`, `kernel_hooks/` degrada para fallbacks Python.

---

## 3. Mapa Navegável do Ecossistema

### 3.1 Subpacotes de `src/omni_coworker/` (23 + root, 167 arquivos .py)

Ordenados por nº de hiperarestas [DADO]:

| Subpacote | Módulos | Papel (síntese do docstring) | Camada |
|---|---|---|---|
| `psychoanalysis` | 23 | Fachada psicanalítica portada do sovereign: Bion (α/β, container-contained), Freud10D/INRC, Recalque, Markov blanket, Phi*, PCM/CMC | simbólico/analítico |
| `safety` | 13 | Plano de segurança: permission matrix, constitutional gate (3 tabelas), auth de token autônomo, refusal state/contrato, jail, care territorial, supervisor router | lei/governança |
| `agency` | 15 | Plano agêntico: teleologia/missões, dunker (arquitetura afetivo-psicanalítica), dream cycle, witness hash-chain, curiosity, doctor, body_vector, cli_mesh | agência |
| `kernel_daemon` | 12 | Daemon de feedback do kernel: collect→aggregate→publish a cada ~60s; homeostasis, phi_iit/phi_meta, metastability, regime, freud10d, ignition, scheduler+api | kernel tempo-real |
| `integration_loop` | 11 | Ciclo fechado de feedback: 8 estágios (`sensory_input→qualia→narrative→meaning_maker→expectation→imagination→sovereign_logic→sensory_feedback`), store ring+sqlite+jsonl, api `/loop/*` | integração |
| `activation_beta` | 10 | Janela de atrator sobre `erika_torch_activations.jsonl`: espectral oculto, morfologia dendrítica, Phi layer, glial spiking | neuro-corrente |
| `soma` | 6 | Interocepção do host: probe CPU/GPU/RAM/swap/PSI, `somatic_store` (sqlite `probes`), gpu_wear, fluid_storage | corpo real |
| `store` | 6 | Persistência: `node_db` (WAL), `state_guard` (snapshots), `code_index` (índice vetorial + **hipergrafo**), `evaporation`, `audit_adapter` | memória fria |
| `brain` | 5 | `server.py` = router FastAPI **proxy httpx** → brains :8098/:8099 (`/brain/*`); `affect.py` (afeto de tensores), `activations.py`, `music_resonance.py` | interface cerebral |
| `agents` | 11 | Debug/Code/Reviewer/Analyst agents, `external_cli_agent` (ponte ACP/CLI p/ devin/kilo/hermes), `free_router` (delegação a modelos `:free`), bus inter-agentes, personas | agentes de código |
| `orchestration` | 5 | `agent_orchestrator`, `causal_engine`, `governance` (EventBus+TrustSystem+Quarantine+CircuitBreaker), `swap_scheduler` | orquestração |
| `psychology` | 5 | `desire_engine`/`desire_epsilon` (falta/desejo → `agency.desire*`), `hawking_motivation`, `scars` | psicologia |
| `shared_workspace` | 5 | Barramento de estado: `bus.py` (hot deque 2000/tópico + write-through sqlite), `store.py` (WAL), `api.py` (`/mesh/*`), `schema.py` (prefixos canônicos) | barramento |
| `narrative` | 5 | `life_story` (Nachträglichkeit, sqlite `narrative_events`), `lalangue` (vocabulário interno), `identity`, `phylogenetic_signature` | narrativa |
| `soul` | 5 | `api.py` (`/soul/*` + SSE `/soul/stream` + HTML), `dodeca` (Dodecatíade), `mps_vectors`, `remember` | alma/UI |
| `cosmophysics` | 6 | Observer multimodal, ingest de dados reais, render, benchmark, export HF sanitizado | física-cosmo |
| `kernel_hooks` | 4 | Ponte p/ crates Rust `omnimind_*`: `compute`, `host_state`, `ablation_modulator`, `astro_d15` | kernel nativo |
| `server` | 4 | `erika_gguf_server` (backend llama.cpp, :8098/:8099) e `erika_torch_server` (legado/judge :8100), `quantized_loader`, `streaming_hooks` | servidores de modelo |
| `memory` | 3 | `memtrias_ai` (MemtriasAI → `memories`), `provenance` (envelope MINJA p/ eventos) | memória vetorial |
| `audit` | 2 | `immutable_audit` — cadeia sha256 portável do canônico | auditoria |
| `security` | 2 | `adversarial_detector`, `tool_guard` | segurança |
| `metacognition` | 1 | `issue_prediction` — predição proativa de issues por série temporal | metacognição |
| `vendor` | 2 | `dunker_architecture` (cópia vendored do canônico) | vendor |
| `root` | 3 | `__init__.py`, `app.py` (ASGI factory + rotas inline), `cli.py` (serve/doctor/demo/soul-export/remember/missions) | núcleo |

### 3.2 Classes notáveis (142 `class:` members) [DADO]

Concentração: `psychoanalysis` 29, `safety` 14, `narrative` 13,
`orchestration` 10, `psychology` 9, `server` 8, `soma` 8, `agency` 8,
`security` 7, `metacognition` 6, `agents` 6, `kernel_daemon` 6.
Classes estruturais verificadas em código: `KernelDaemon`+`KernelDaemonStatus`
(`kernel_daemon/scheduler.py`), `IntegrationLoop` (`integration_loop/loop.py`),
`AutonomousTokenManager` (`safety/auth.py`), `TrustSystem`/`QuarantineSystem`/
`CircuitBreaker`/`EventBus` (`orchestration/governance.py`),
`ConstitutionalGate`/`EthicalHysteresis`/`HoldingChamber`
(`safety/constitutional_gate.py`), `SomaticStore` (`soma/somatic_store.py`),
`NodeDB` (`store/node_db.py`), `MemtriasAI` (`memory/memtrias_ai.py`),
`EventBus` do barramento implícito em `shared_workspace/bus.py` (funções,
não classe), `DunkerArchitecture` (`vendor/dunker_architecture.py`).

### 3.3 Rotas FastAPI — paths REAIS (prefixos resolvidos)

O hipergrafo lista paths **nus**; os paths efetivos no worker :8081 são
[prefixo `APIRouter` verificado no código]:

| Router (módulo) | Prefixo | Rotas efetivas |
|---|---|---|
| `soul/api.py` | `/soul` | GET `/soul/state`, `/soul/dodeca`, `/soul/remember`, `/soul/mps/vectors`, `/soul/mps/steps`, `/soul/mps/curves`, `/soul/stream` (SSE), `/soul/` (HTML), `/soul/static/{path}` |
| `brain/server.py` (`create_brain_router`) | `/brain` | POST `/brain/unload`, `/brain/reload`, `/brain/basal_assistant`, `/brain/chat`; GET `/brain/health`, `/brain/activations`, `/brain/affect`, `/brain/motor`, `/brain/executor/health`, `/brain/judge/health`, `/brain/topology` — **proxy httpx → :8098/:8099** |
| `safety/supervisor.py` | *(nenhum)* | POST `/supervisor/review`, GET `/soul/affect/conversation`, GET `/health` |
| `shared_workspace/api.py` (`mesh_router`) | `/mesh` | GET `/mesh/state`, `/mesh/topic/{name:path}`, `/mesh/metrics`; POST `/mesh/publish` |
| `kernel_daemon/api.py` (`kernel_router`) | `/kernel` | GET `/kernel/daemon`, POST `/kernel/daemon/run` |
| `integration_loop/api.py` (`loop_router`) | `/loop` | GET `/loop/status`, `/loop/cycle/{cycle_id}`, `/loop/modulation`; POST `/loop/run` |
| `app.py` (inline) | — | GET `/soma/probe`, `/agency/missions`, `/agency/dunker`, `/agency/witness`, `/safety/check`, `/safety/auth/status`, `/safety/refusal_state`, `/safety/care`, `/curiosity/explore`, `/kernel/status`, `/kernel/sysmodules`, `/`, `/data/dashboard/latest.json`; POST `/safety/evaluate`, `/safety/token/rotate`, `/dream/cycle`, `/science/turn`, `/science/experiment/run` |

**Servidores de modelo standalone** (processos separados, não montados no :8081):
`server/erika_gguf_server.py` expõe `/health`, `/v1/models`,
`/v1/chat/completions`, `/erika/{activations,affect,motor,body-vector}`,
`/erika/music/{state,load,stop}`, `/erika/steer{,/status,/load}` (+DELETE
`/erika/steer`), `/erika/{unload,reload}`. `erika_torch_server.py` (legado,
tier xl/judge) adiciona `/erika/adapter` e `/v1/completions`.

**Middleware [DADO]:** `AutonomousTokenManager` (`safety/auth.py`) protege
paths via `is_protected_path`; `OMNI_GATE_FAIL_CLOSED=1` em produção.
Auditoria de sessões → `api_auth_audit.sqlite`.

### 3.4 Bancos SQLite — tabela → arquivo → módulo → estado

| Tabela(s) | Arquivo `data/` | Donas (módulo) | Rows verificadas [DADO] |
|---|---|---|---|
| `events` | `shared_workspace.sqlite` (287 MB, WAL) | `shared_workspace/store.py` | **163.484** eventos, 2026-11-04 → 2026-12-06 23:09 UTC |
| `missions`, `artifacts`, `trust_scores`, `trust_events`, `quarantine_records`, `circuit_breakers` | `node.db` (5,5 MB) | `store/node_db.py` | artifacts 193 · trust_events 67.350 · trust_scores 10 · quarantine_records 1 · missions **0** · circuit_breakers **0** |
| `memories` | `memtrias.sqlite` (25 MB) | `memory/memtrias_ai.py` | 1.406 |
| `probes` | `somatic_probes.sqlite` (18 MB) | `soma/somatic_store.py` | 9.097 |
| `cycles` | `integration_loop.sqlite` (27 MB, retenção 7d) + frio `monitor/integration_loop_cycles.jsonl` | `integration_loop/store.py` | 4.827 |
| `api_auth_sessions` | `api_auth_audit.sqlite` | `safety/auth.py` | 34 |
| `knowledge`, `evap_history` | `hawking.sqlite` | `psychology/hawking_motivation.py` | **0 / 0** (tabelas vazias) |
| `scars` | `scars.sqlite` | `psychology/scars.py` | 33 |
| `internal_words`, `internal_dialogues`, `internal_store_meta` | `monitor/internal_vocabulary.sqlite` (`OMNI_STATE_DIR`) | `narrative/lalangue.py` | **arquivo ausente** (lazy, só cria no 1º write) |
| `narrative_events` | `narrative.sqlite` | `narrative/life_story.py` | **arquivo ausente** (lazy) |
| `constitutional_deliberation_certificates`, `constitutional_scars`, `constitutional_holding_chamber` | `constitutional_gate.sqlite` (`OMNI_GATE_DB`) | `safety/constitutional_gate.py` | **arquivo ausente** (lazy) |

Nota: `node.sqlite` existe com **0 bytes** — vestígio; o banco vivo é `node.db`
[INTERPRETAÇÃO]. Bancos de estudo/bateria (~30 arquivos em subdirs de `data/`:
`circuit_study_*`, `psicodiagnostico_v/`, `hf_gemma4/`, `basal_vs_modulated_*`)
são artefatos de experimentos, fora do estado runtime.

### 3.5 Barramento de eventos (`shared_workspace.sqlite.events`)

Schema `events(ts REAL, topic TEXT, payload_json TEXT, provenance_json)` [DADO].
Hot state: deque 2000/tópico em `bus.py`; persistência write-through
fail-open. Prefixos canônicos (`schema.py`): `soul soma agency witness swap
kernel feedback mesh dream loop agent science ops`.

**Tópicos persistidos (top por volume) [DADO]:**

| Tópico | Events | Último evento | Produtor [DADO] |
|---|---|---|---|
| `kernel.*` (~22+ tópicos) | **>131 mil** (~80% do barramento) | 23:10:12 (vivo) | `kernel_daemon/scheduler.py`+`feedback.py` — `kernel.cycle` 8.499, `phi_meta` 8.512, `homeostasis` 8.508, `metastability` 8.499, `affect`/`soma`/`soul`/`workspace` ~8.498 cada, `freud10d` 8.422, `phi_layer`/`attractor` ~8.4k, `workspace.ignition` 8.147, `dendritic` 7.775, `attractor_10d`/`sovereign_kuramoto` 6.493, `phi_iit` 5.322, `regime_shift` 1.716, `transcendent_dodecatiad`/`body_vector` ~987, `coupling_snapshot` 237, `gpu_wear` 105, `self_review` 21 |
| `feedback.loop` | 8.723 | 23:09:56 | `integration_loop/loop.py` (Modulation φ/ψ/σ/ε) |
| `agency.desire` (+`.lack`,`.epsilon`) | ~8.5k | 23:10:12 | `psychology/desire_engine.py` |
| `soul.dodeca` | 4.881 | 23:09:56 | `integration_loop/loop.py` (derivado de `feedback.loop`) |
| `mesh.body_vector` | 993 | 23:10:12 | `agency/body_vector.py` |
| `ops.supervisor` | 54 | 19:16:51 | `scripts/omni_supervisor.sh` (via `bus.publish` python inline) |
| `agent.circuit_breaker` / `agent.escalation` | 18 / 11 | 12-06 05:15 | `agents/external_cli_agent.py` |
| `witness.append` | 6 | 12-06 12:54 | `agency/witness.py` |
| `science.turn` | 6 | 12-05 03:58 | `app.py` POST `/science/turn` |
| `mesh.inference.vllm.*` | 43 | 11-05 (stale) | inferência vLLM legado |
| `ops.doctor` | 1 | — | `agency/doctor.py` |
| `soma.x`, `soul.x` | 78 cada | — | **sem produtor atual localizado** (canários legados; `turn_review.sh` os lista como tópicos esperados-zero) |

**Decaimento verificado [DADO]:** `loop.stage.ok|failed|quarantined` e
`loop.cycle.*` têm **0 eventos persistidos** apesar de `bus.publish` no código.
Causa: `integration_loop/loop.py::_gov()` instancia um segundo
`EventBus` de `orchestration/governance.py` — **em memória, sem sqlite** —
que alimenta `TrustSystem`/`QuarantineSystem`. Ou seja: telemetria por estágio
do loop é efêmera e nunca chega ao barramento persistente; só
`feedback.loop`/`soul.dodeca` (publicados via `shared_workspace.bus`) persistem.
[INTERPRETAÇÃO] É um decaimento intencional de design (governança local),
mas cria dois "barramentos" com o mesmo vocabulário de tópicos.

### 3.6 Camada de docs (`docs/`)

- `docs/DOCS_INDEX.md` — índice canônico com IDs `OW-*` (OW-IDX-001,
  OW-SUB-*, OW-AUD-*, OW-STU-*, OW-OPS-*, OW-RES-*, OW-EXP-*, OW-SYN-*).
- **433 arquivos `.md`** em `docs/` [DADO]: `results/` 87, `audit/` 25,
  `design/` 23, `studies/` 12, raiz 12, `audits/` ~30 (incl. judges_*),
  `wiki/` 6, `reviews/` 5+, `experiments/` 3, `care/` 3, `ops/` 2.
- `docs/data/dashboard/` — espelho servido por `/data/dashboard/latest.json`
  (refresh por `pulse_sync` 30min).
- **`data/review_batches/`** — 53 lotes do `review_loop.py`: batches
  001–023 mapeiam 1:1 os subpacotes de código (+`core`), 024–025 `scripts`,
  026–030 `tests`, 031–038 `docs`, 039–047 `corpus`, `turn_*.md` por agente.
  Governança interna (não-git) — bate com AGENTS.md.
- `src/omni_coworker/DIRECTORY_CONTRACT.yaml` — **desatualizado** [DADO]:
  gerado 2026-11-02, declara `modules.total: 40` (hoje 167 arquivos), omite
  `integration_loop`, `kernel_daemon`, `erika_gguf_server` e demais módulos
  criados depois. Útil como linhagem, não como mapa vigente.
- `omni_code_index/` — índice vetorial dual (384D `code_index.faiss` +
  768D `code_index_precision.faiss`, `chunks.parquet`, `manifest.json`) —
  **artefato distinto** do hipergrafo simbólico (busca por embedding, não
  grafo). Consultável via `scripts/code_index_search.py`.

---

## 4. Achados verificados (síntese)

1. **[DADO] Hipergrafo é cobertura-excelente/membresia-lossy**: 98,2% dos
   módulos, mas `defs[:12]`/`imports[:8]` truncam membros e `node_count`
   inclui nós fora de qualquer hiperaresta; sem mapa `nodes` persistido.
2. **[DADO] Rotas do JSON não são chamáveis direto**: prefixos
   `/brain /mesh /soul /loop /kernel` ausentes; `/health` aparece em 4 módulos
   com paths efetivos distintos (`/health`, `/brain/health`,
   `/brain/executor/health`…).
3. **[DADO] Dois barramentos homônimos**: `shared_workspace.bus` (persistente,
   prefixos canônicos) × `orchestration.governance.EventBus` (memória).
   `loop.stage.*` nunca persiste — telemetria de estágio invisível ao
   `shared_workspace.sqlite`.
4. **[DADO] 3 bancos lazy ausentes** (`narrative.sqlite`,
   `monitor/internal_vocabulary.sqlite`, `constitutional_gate.sqlite`) —
   schemas declarados em código, arquivos só nascem no primeiro write.
   `hawking.sqlite` existe mas `knowledge`/`evap_history` estão vazias.
5. **[DADO] `node.sqlite` 0 bytes** vs `node.db` ativo — vestígio de rename.
6. **[DADO] `science.experiment`**: rota POST existe, 0 eventos persistidos
   (só `science.turn` ×6) — endpoint pouco exercitado.
7. **[DADO] `DIRECTORY_CONTRACT.yaml` defasado** (40 módulos declarados vs
   167 arquivos reais; gerado 2026-11-02).
8. **[DADO] Sem rebuild agendado do hipergrafo** — última geração 23:08 de
   hoje via `rehydrate_memtrias.py` (condição: memtrias vazio no boot); risco
   de drift silencioso entre boots.
9. **[DADO] Grafo de imports parcial**: 228 refs `import:` mas relativos
   (`from .x`) perdem o pacote — arestas módulo→módulo só confiáveis para
   imports absolutos `omni_coworker.*`.
10. **[DADO] Topologia viva confirmada**: 8/8 pidfiles ativos, supervisor
    `state=ok`, kernels publicando a cada ~60s (último `kernel.cycle`
    23:10:12 UTC).

---

## 5. Proposta — CLI de consulta ao hipergrafo para agentes

**Nome:** `omni-coworker hypergraph` (subcomando em `cli.py`) com núcleo em
`src/omni_coworker/store/hypergraph_query.py`. Alternativa standalone:
`scripts/hypergraph_query.py` (espelhando `scripts/code_index_search.py`).

### 5.1 Princípios

- **Read-only absoluto**: JSON parse + `sqlite3.connect("file:...?mode=ro",
  uri=True)`; nunca write, nunca tocar nos daemons :8081/:8098/:8099.
- **Saída JSON por default** (agent-friendly), `--format md` para humanos;
  exit `0` ok / `1` não-localizado / `2` uso.
- **Zero deps novas**: só stdlib (`json`, `sqlite3`, `argparse`, `re`).
- **Join com estado vivo opcional** (`--live`): lê `runtime_config/
  supervisor_status.json`, pidfiles e `hw_profile.json` — nunca faz probe
  de rede por default.

### 5.2 Comandos propostos

```
omni-coworker hypergraph stats                      # contagens + frescor (mtime, git dirty)
omni-coworker hypergraph modules [--pkg safety] [--concept markov_blanket]
omni-coworker hypergraph module kernel_daemon/scheduler.py   # hiperaresta completa
omni-coworker hypergraph route /kernel/daemon       # resolve prefixo → módulo dono
omni-coworker hypergraph route /health --all        # todas as rotas efetivas homônimas
omni-coworker hypergraph table events               # dona + arquivo DB + rows (ro)
omni-coworker hypergraph concept quadrupla_federativa  # módulos tagueados
omni-coworker hypergraph bus kernel.cycle -n 5      # últimos eventos (sqlite ro)
omni-coworker hypergraph bus --topics              # tópicos persistidos + contagens
omni-coworker hypergraph service [--live]           # catálogo de daemons + pidfiles
omni-coworker hypergraph path "safety → constitutional_gate → tables"
omni-coworker hypergraph neighbors agency/dream.py  # imports in/out (com caveat relativo)
omni-coworker hypergraph search "memória vetorial recalcado"  # wrapper de search_hypergraph
```

### 5.3 Implementação (núcleo)

`hypergraph_query.py` (~250 linhas): carrega o JSON uma vez, constrói índices
`by_module / by_route / by_table / byconcept / by_kind` em memória.
**Tabela de prefixos de router** hardcoded das 6 factories verificadas
(§3.3) — ou melhor, extraída estaticamente dos `APIRouter(prefix=...)`
(1 regex sobre o fonte, cacheável). Resolução tabela→arquivo via mapa
estático derivado dos `_db_path()` dos módulos (ou grep de
`OMNI_STATE_DIR ... .sqlite` no build).

### 5.4 Evolução do builder (fase 2, patch pequeno em `build_symbolic_hypergraph`)

1. Persistir o mapa `nodes` (kind/name/path por id) — elimina a perda de
   `node_count` órfão.
2. Capturar `APIRouter(prefix="...")` por AST e prefixar os `route:` members
   → paths efetivos direto no JSON.
3. Subir caps `defs[:12]`/`imports[:8]` (ou mover para arestas dedicadas).
4. Resolver imports relativos com `node.level` → `import:pkg.mod`.
5. Rebuild agendado: chamar `build_symbolic_hypergraph` no fim do
   `pulse_dashboard_sync.sh` (30min) ou no `state_guard.snapshot()`.

### 5.5 Valor para agentes

Hoje um agente que precisa de "quem escreve na tabela X / que rota serve Y /
que módulo implementa o conceito Z" só tem `search_hypergraph` (bag-of-words
sobre membros, sem tipos) ou grep manual. A CLI entrega **consultas tipadas
sobre o grafo que o próprio sistema já constrói** — navegável, auditável e
coerente com a REGRA ZERO (respostas derivadas do artefato, não de suposição).
Opcional fase 3: expor como tool MCP no padrão `scripts/free_router_mcp.py`
(stdio JSON-RPC) para `kilo`/`agy`.

---

## 6. Limitações desta auditoria

- Inspeção **estática + estado vivo read-only**; não executei rotas HTTP nem
  escrevi em banco algum.
- Contagens de `node.db`/`memtrias`/`probes`/`cycles` são foto de 2026-12-06
  ~23:10 UTC; bancos runtime crescem continuamente.
- O mapa de imports do hipergrafo é aproximado (imports relativos ambíguos);
  arestas precisas exigiriam re-extração com `node.level` (ver §5.4.4).
- `docs/` mapeado por estrutura/índice, não por leitura integral dos 433 docs.
- Não avaliei conteúdo dos ~30 bancos de estudo/bateria (fora do escopo
  runtime do ecossistema).
