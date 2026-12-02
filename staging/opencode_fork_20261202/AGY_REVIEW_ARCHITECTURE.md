# AGY_REVIEW_ARCHITECTURE.md — Revisão Técnica e Arquitetura de Repaginação (`Omni_Neuro_System_Gemma`)

**Data:** 2026-12-02  
**Escopo:** Revisão técnica de `KILO_OPENCODE_PROMPT.md` contra `/content/opencode-src` (dev branch, Bun/TS+Effect) e arquitetura de repaginação de `/content/omni_worker/src/omni_coworker/` para o fork `Omni_Neuro_System_Gemma`.  
**Estado de `HERMES_OPENCODE_SURFACE.md`:** **NÃO LOCALIZADO** em `/content/omni_worker/staging/opencode_fork_20261202/` (`hermes.log` com 0 bytes no momento da auditoria).

---

## §1 Veredito da revisão (`KILO_OPENCODE_PROMPT.md`)

### 1.1 Auditoria de claims `[path:line]` (22 claims verificados)

| # | Claim em `KILO_OPENCODE_PROMPT.md` | Veredito | Evidência real em `/content/opencode-src` |
|---|---|---|---|
| 1 | `SessionRunner.drain` em `session/runner/llm.ts:71` ("uma execução = um turno") | **Verificado** | `packages/core/src/session/runner/llm.ts:70-71` (`// Each drain is one turn... const drain = Effect.fn("SessionRunner.drain")`). |
| 2 | `SessionRunner.prepareContext` em `runner/llm.ts:229` chama `InstructionState.prepare` em `llm.ts:234` | **Verificado** | `packages/core/src/session/runner/llm.ts:229-236` (`InstructionState.prepare` na linha 234). |
| 3 | `SessionRunner.runStep` em `runner/llm.ts:239` | **Verificado** | `packages/core/src/session/runner/llm.ts:239`. |
| 4 | `experimental.idle` disparado em `runner/llm.ts:188` | **Verificado** | `packages/core/src/session/runner/llm.ts:188` (`hooks.trigger("session", "experimental.idle", ...)`). |
| 5 | `SessionContext.select` em `session/context.ts:160`, chama `builtins.load` em `context.ts:199` e `Instructions.combine` em `context.ts:216` | **Verificado** | `packages/core/src/session/context.ts:160, 199, 216`. |
| 6 | `Tool.Service.snapshot` em `session/context.ts:184-195` com `Permission.Policy.fromRules` em `context.ts:170` | **Verificado** | `packages/core/src/session/context.ts:170, 184-195`. |
| 7 | `InstructionBuiltIns.load` em `instructions/builtins.ts:30`, com `core/date` e `core/environment` em `builtins.ts:33-60` | **Verificado** | `packages/core/src/instructions/builtins.ts:30-60`. |
| 8 | `Instructions.read` (`index.ts:136`), `diff` (`144`), `hash` sha256 (`156, 205`), `renderInitial` (`169`), `join` (`178`), `renderUpdate` (`182`), `DuplicateKeyError` (`130`) | **Verificado** | `packages/core/src/instructions/index.ts:130, 136, 144, 156, 169, 178, 182, 205`. |
| 9 | `InstructionState.observe` (`21`), `commit` (`38`), `SessionEvent.InstructionsUpdated` (`49`), `prepare` (`80`), `initial` (`160`) | **Verificado** | `packages/core/src/session/instruction-state.ts:21, 38, 49, 80, 160`. |
| 10 | `SessionHistory.entriesForRunner` (`history.ts:290`) chama `InstructionState.initial` (`history.ts:301`) | **Verificado** | `packages/core/src/session/history.ts:290, 301`. |
| 11 | `SessionModelRequest.baseTranscript` (`model-request.ts:106`), `system` (`118-126`), `ai.request` (`320`), headers `x-opencode-*` (`324-333`), `model.request` (`357`), `http.request/response` (`378/392`), `agentHook` (`459-461`) | **Verificado** | `packages/core/src/session/model-request.ts:106, 118-126, 320, 324-333, 357, 378, 392, 459-461`. |
| 12 | `initial` e `changed` "nunca viram mensagem... ambos viajam no array `system`" (KILO l.51, l.82) | **REFUTADO (erro factual)** | Apenas `initial` vai em `baseTranscript.system` (`model-request.ts:122-126`). `changed` gera `SessionEvent.InstructionsUpdated` com `text` (`instruction-state.ts:47-54`), que é projetado em `session_message` como `type: "system"` (`message-updater.ts:154-166`) e entra em `baseTranscript.messages` via `toLLMMessages` (`to-llm-message.ts:280-281`: `Message.system(message.text)`). |
| 13 | `unavailable` em falha HTTP "(remover) ... `unavailable` mantém o valor armazenado, para não travar a sessão" (KILO l.136) | **REFUTADO (lacuna crítica)** | Em `instructions/index.ts:145-146`, se `previous` for indefinido (1º turno da sessão) e qualquer fonte retornar `isUnavailable`, `Instructions.diff` falha com `InitializationBlocked`, **bloqueando** `InstructionState.prepare` (`runner/llm.ts:233-234`) e travando o início da sessão. |
| 14 | Tabelas `session/sql.ts`: `session_v2` (`28`), `session_message` (`86`), `session_part` (`107`), `session_inbox` (`130`), `instruction_entry` (`155`), `instruction_blob` (`170`), `instruction_state` (`175`), `blob` (`186`), `blob_ref` (`198`) | **Verificado** | `packages/core/src/session/sql.ts:28-209`. |
| 15 | `Agent.Service` (`agent.ts:47`), `defaultID = "build"` (`13`), `selectable` (`54`), built-ins em `plugin/agent.ts:56-116` | **Verificado** | `packages/core/src/agent.ts:13, 47, 54`; `packages/core/src/plugin/agent.ts:56-116`. |
| 16 | `ConfigAgentPlugin` em `config/plugin/agent.ts`: `legacySources` (`22`), `id: "opencode.config.agent"` (`37`), `default_agent` (`68-69`), `mode` (`97`), `system: body` (`176`) | **Verificado** | `packages/core/src/config/plugin/agent.ts:22-25, 37, 68-69, 97, 176`. |
| 17 | `Command.Service` (`command.ts:51`), `Definition` (`22-26`), `Editor.add` (`29`), `State.create` (`62`), `NotFoundError` (`86-87`), `parseArguments` (`104-109`) | **Verificado** | `packages/core/src/command.ts:22-30, 51, 62, 86-87, 104-109`. |
| 18 | `Session.fork` copia `InstructionState.current` (`session.ts:388`) e `Session.command` chama `SessionCommand.execute` (`session.ts:530`) | **Verificado (com ressalva)** | Refere-se a `packages/core/src/session.ts:388, 530` (não `session/session.ts`, que tem 428 linhas). |
| 19 | `system.txt:1` contém `"You are an AI agent running in OpenCode..."` | **Verificado** | `packages/core/src/session/runner/prompt/system.txt:1`. |
| 20 | `wellknown/plugin.ts:9` tem `id: "opencode.wellknown"` | **Verificado** | `packages/core/src/wellknown/plugin.ts:9`. |
| 21 | `packages/console-access.ts:7` define `defaultServer = "https://opencode.ai/console"` | **REFUTADO (path inexistente)** | O arquivo não existe em `packages/console-access.ts`. O path real é `packages/core/src/console-access.ts:7`. |
| 22 | `SessionHooks` em `packages/plugin/src/effect/session.ts:207-223` | **Verificado** | `packages/plugin/src/effect/session.ts:207-223`. |

### 1.2 Avaliação técnica da injeção `<omni_state>` (`Instructions.make` vs `session.context` hook)

A pergunta central é se `Instructions.make` (`omni/state`) é correto e suficiente para `<omni_state>` dinâmico por turno:

1. **Quando nada muda:** `Instructions.diff` (`packages/core/src/instructions/index.ts:155-156`) compara `sha256(canonicalJson(value))`. Se o hash for idêntico, pula o delta — **não re-injeta** `changed` e não grava em `session_message`.
2. **Quando MUDA (ex.: timestamp, afeto L0-L4, telemetria MPS `chi_eff`/`drift`/`ipr`):**
   - `InstructionState.commit` (`instruction-state.ts:47-54`) renderiza `changed` e publica `SessionEvent.InstructionsUpdated`.
   - `message-updater.ts:154-166` **persiste um novo `SessionMessage.System`** na tabela `session_message`!
   - Esse delta permanece no histórico cronológico de `messages` (`to-llm-message.ts:280-281`) em **todos os turnos subsequentes** até a próxima compaction (`history.ts:236`, `advanceEpoch`).
   - **Consequência:** para estado volátil por turno (`<omni_state>`), `Instructions.make` gera **acúmulo histórico de deltas** na conversa (cada mudança vira uma mensagem `system` permanente na janela até compactar), além de **bloquear o turno 1** (`InitializationBlocked`) se retornar `unavailable` quando a API `:8081` estiver offline.
3. **Alternativa nativa já usada pelo próprio `opencode`:** `ctx.session.hook("context", ...)` (como faz `IdentityPlugin` em `packages/core/src/plugin/identity.ts:19-30`), anexando `SystemPart.make(rememberText)` ao **final** de `event.system` (`event.system.push(...)`).
   - **Vantagem:** injeta `<omni_state>` fresco a cada chamada LLM sem poluir `session_message`, preserva o prompt-cache do prefixo anterior em `event.system`, e pode fazer fail-soft (`unavailable` textual ou no-op) sem nunca disparar `InitializationBlocked`.
   - **Uso híbrido ideal:** `Instructions.make` (`omni/identity`) apenas para baseline estável da sessão (casa dominante inicial / persona); `session.hook("context")` (`omni.remember`) para o `<omni_state>` dinâmico por turno.

### 1.3 Lacunas no mapa de rebrand de `KILO_OPENCODE_PROMPT.md`

O relatório KILO listou `system.txt`, `oauth/page.ts`, `wellknown`, `config.agent`, `build`/`Build`, `console-access.ts`, e headers `x-opencode-*`, mas deixou lacunas importantes:
- **Título do terminal TUI:** `packages/tui/src/mini/runtime.lifecycle.ts:180` (`setTerminalTitle(renderer, "OpenCode")`).
- **Temas padrão TUI:** `packages/tui/src/theme/index.ts:29-45` (`getOpenCodeTheme`, keys `opencode`, `opencode-classic`).
- **Outros agents built-in:** além de `build`/`Build`, faltou citar `general`/`General`, `explore`/`Explore`, `compaction`/`Compaction`, `title`/`Title`, `summary`/`Summary` (`packages/core/src/plugin/agent.ts:63-116`).
- **Catálogo completo de plugin IDs `opencode.*`:** existem ~55 plugins internos com prefixo `opencode.*` (ex.: `opencode.tools`, `opencode.tool.*`, `opencode.config.*`, `opencode.provider.*`, `opencode.prompt.identity` em `plugin/identity.ts:20`, `opencode.prompt.verbosity` em `plugin/verbosity.ts:23`).
- **Provider IDs:** `opencode.provider.opencode` (`packages/core/src/plugin/provider/opencode.ts:193`), `opencode.provider.ollama` (`ollama.ts:45`), `opencode.provider.vllm` (`vllm.ts:15`), `opencode.provider.lmstudio` (`lmstudio.ts:26`), além de `local.ts` (`createLocalProviderPlugin`, `packages/core/src/plugin/provider/local.ts:30`) que é a base natural para os brains locais `:8098/:8099`.

---

## §2 Mapa de repaginação (`omni_worker` → `opencode-src`)

Mapeamento dos módulos de `/content/omni_worker/src/omni_coworker/` para conceitos nativos do `opencode`:

| Módulo `omni_worker` | Papel atual (verificado) | Conceito `opencode` correspondente | Path alvo no fork (`packages/core/src/...`) | TS no fork vs Python HTTP | Esforço e dependências |
|---|---|---|---|---|---|
| `agents/` (`analyst_agent.py`, `reviewer_agent.py`, `code_agent.py`, `debug_agent.py`, `persona.py`, `modes.py`) | Roles (`architect`, `ask`, `debug`, `code`, `reviewer`, `orchestrator`, `judge`) + personas JSON + modelo sticky (`modes.py:22-30`, `persona.py:24-39`) | **Custom Agents** (`Agent.Service` + `Mode` primary/subagent) + **Config markdown** | `plugin/omni-agents.ts` (registrando via `ctx.agent.transform`, espelho de `plugin/agent.ts:52-119`) + `.opencode/agents/*.md` (`config/plugin/agent.ts:22-25`) | **100% TS no fork** (substitui `modes.py`/`persona.py` e `_llm.py`) | **Pequeno (1–2 dias)**. Depende apenas do provider local (`:8098/:8099`). |
| `agents/external_cli_agent.py` | Dispatch para CLIs externos | **Built-in `shell` tool** + **Subagent** (`CodeModeAgents`) | `tool/plugin/shell.ts` + `codemode/agents.ts` | **TS no fork** (usar `shell` / `subagent` nativos) | **Pequeno (0.5 dia)**. Sem deps externas. |
| `orchestration/` (`agent_orchestrator.py`) | Loop multi-agente com juízes, auditor, `stall_state.json` e `CASCADE_STALL_THRESHOLD = 3` (`agent_orchestrator.py:15-42`) | **Primary Orchestrator Agent + Subagents** (`general`, `reviewer`, `analyst`, `debug`) + **Command** (`/orchestrate`) | `plugin/omni-orchestrator.ts` (usando `Command.Editor.add` em `command.ts:29` + `ctx.session.hook("experimental.idle")` em `runner/llm.ts:188`) | **TS no fork** para o loop/disparo de subagents; auditoria pesada pode chamar `:8081` | **Médio (3–4 dias)**. Depende dos custom agents e `Command.Service`. |
| `safety/` (`gate.py`, `matrix.py`, `supervisor.py`, `jail.py`, `refusal_contract.py`, `pedagogical_refusal.py`) | `ConstitutionalGate` SQLite + `classify_refusal_context` (`hard_refusal` / `homeostatic_refusal`) (`gate.py:17-69`) | **Permission Hook** (`hooks.trigger("permission", "evaluate", ...)`) + **Tool/Prompt Guard** | `plugin/omni-safety.ts` consumindo `permission.evaluate` (`permission.ts:212`) e `session.prompt` | **Híbrido**: hook TS no fork consultando Python `:8081/safety/evaluate` (fail-closed se `OMNI_GATE_FAIL_CLOSED=1`) | **Médio (2–3 dias)**. Mantém `ConstitutionalGate` e contrato soberano em Python sem duplicar lógica. |
| `agency/affect_tracer.py` | Scoring léxico EN/pt-BR em janela rolante (`WINDOW = 8`) com níveis `L0–L4` (`affect_tracer.py:20-60`) | **Session Hook** (`session.prompt` / `session.context`) + **Event subscriber** | `plugin/omni-affect.ts` (ou mantido em Python via `/soul/remember`) | **Manter em Python (`:8081`)** e expor via `/soul/remember` | **Pequeno (0.5 dia)**. Já integrado em `soul/remember.py:51-57`. |
| `soul/remember.py` | Digest `<omni_state>` (soul + dodeca + `/erika/motor` `:8098/:8099` + `affect_tracer` L0-L4) via `GET /soul/remember` (`remember.py:88-185`, `soul/api.py:128-148`) | **Plugin `session.context` hook** (dinâmico por turno, estilo `plugin/identity.ts:22-29`) + **Optional `Instructions.make`** (baseline estável) | `plugin/omni-remember.ts` (novo plugin em `packages/core/src/plugin/`) | **Híbrido**: cálculo em Python (`:8081/soul/remember`), injeção via plugin TS no fork | **Pequeno (1 dia)**. Endpoint `/soul/remember` já existe. |
| `server/erika_torch_server.py` | Inference Gemma (`gemma-4-12B-it` :8098, `gemma-4-E4B-it` :8099) com `/v1/chat/completions`, `/erika/motor`, `/erika/activations`, sidecars `.npz` (`erika_torch_server.py:369, 684, 705, 841`) | **Local Provider Plugin** (`createLocalProviderPlugin`, espelho de `vllm.ts`/`ollama.ts`) | `plugin/provider/omni-brain.ts` (usando `plugin/provider/local.ts:30`) | **Python HTTP (`:8098/:8099`)** para PyTorch/CUDA/MPS; **TS plugin** no fork para discovery/roteamento | **Pequeno-Médio (1–2 dias)**. `/v1/chat/completions` e `/v1/models` já existem. |
| `shared_workspace/store.py` | SQLite WAL `data/shared_workspace.sqlite` com `events(ts, topic, payload_json, provenance_json)` (`store.py:9-65`) | **Não migrar para `session_v2`**; expor via **MCP Server ou Custom Tool** + **Bus bridge** | `plugin/omni-workspace.ts` (custom tools `omni_bus_publish` / `omni_bus_query` via `tool/plugin/`) | **Manter em Python (`:8081`)** como barramento da malha; ponte via HTTP/MCP | **Pequeno (1–2 dias)**. Evita acoplar SQLite de sessão (`session/sql.ts`) ao barramento de proveniência MINJA. |

---

## §3 Arquitetura alvo `Omni_Neuro_System_Gemma`

### 3.1 Diagrama de integração

```
+-------------------------------------------------------------------------+
|                    Omni_Neuro_System_Gemma (Fork TS/Bun)                |
|                                                                         |
|  [TUI / CLI / App]  (rebrand: "Omni Neuro System", theme, title)        |
|         │                                                               |
|         ▼                                                               |
|  [Session.prompt] ──► [SessionRunner.drain]                             |
|         │                    │                                          |
|         │                    ├──► [omni-agents.ts] (architect, analyst, |
|         │                    │     code, debug, reviewer, orchestrator) |
|         │                    │                                          |
|         │                    ├──► [omni-safety.ts]                      |
|         │                    │     └── hook("permission","evaluate") ───┼──► HTTP :8081 (/safety/gate)
|         │                    │                                          |
|         │                    ├──► [omni-remember.ts]                    |
|         │                    │     └── hook("session","context") ───────┼──► HTTP :8081 (/soul/remember)
|         │                    │         append SystemPart(<omni_state>)    |     (agrega soul + dodeca +
|         │                    │         ao final de event.system         |      affect_tracer + :8098/:8099)
|         │                    │                                          |
|         │                    └──► [provider/omni-brain.ts]              |
|         │                          └── createLocalProviderPlugin ───────┼──► HTTP :8098 (analyst 12B)
|         │                              (/v1/chat/completions)           |      HTTP :8099 (executor E4B)
|         │                                                               |
|  [SQLite session_v2 / session_message / instruction_state]              |
+-------------------------------------------------------------------------+
```

### 3.2 Ordem de implementação sugerida (fases incrementais)

1. **Fase 1 — Provider local + Rebrand mínimo (2 dias):**
   - Criar `packages/core/src/plugin/provider/omni-brain.ts` via `createLocalProviderPlugin` (`local.ts:30`) apontando para `127.0.0.1:8098` e `127.0.0.1:8099`.
   - Rebrand de `system.txt:1`, `runtime.lifecycle.ts:180`, `oauth/page.ts`, e `console-access.ts`.
2. **Fase 2 — `<omni_state>` dinâmico via `session.context` (1 dia):**
   - Criar `packages/core/src/plugin/omni-remember.ts` (modelo `plugin/identity.ts:19-30`) fazendo `GET http://127.0.0.1:8081/soul/remember?format=text` com timeout curto (ex.: 1.5s) e fail-soft, anexando `SystemPart.make(text)` ao **final** de `event.system`.
3. **Fase 3 — Agents + Safety Gate (3–4 dias):**
   - Registrar `architect`, `analyst`, `code`, `debug`, `reviewer`, `orchestrator` em `plugin/omni-agents.ts` com `permissions` granulares (ex.: `debug`/`reviewer` sem `edit`/`write`).
   - Criar `plugin/omni-safety.ts` no hook `permission.evaluate` (`permission.ts:212`) consultando o gate Python (`:8081`), respeitando `OMNI_GATE_FAIL_CLOSED=1`.
4. **Fase 4 — Orquestração + Workspace tools (2–3 dias):**
   - Registrar `/orchestrate` via `Command.Editor.add` (`command.ts:29`) + tools de consulta ao `shared_workspace` e `/soul/mps/*`.

---

## §4 Pipeline `npz` / MPS expose

### 4.1 Estado atual verificado no código

- **Captura e quarentena (`server/erika_torch_server.py:355-379`):**
  - `_emit_vectors` grava `activation_vectors/{ts}_{model}.npz` com `vectors` (`[n_layers, hidden]`, `float16`) e metadados `model`, `ts`, `run_id`, `turn`, `task`.
  - `_step_dir()` grava `activation_steps/*.npz` com `traj` (`[n_steps, n_layers, hidden]`).
- **Sanitização já implementada (`soul/mps_vectors.py:80-203`):**
  - `summarize_vectors` (`mps_vectors.py:80-124`) e `summarize_steps` (`127-169`) usam `np.load(path, allow_pickle=False)`.
  - Descartam `vectors`/`traj` brutos e metadados sensíveis (`run_id`, `turn`, `task`), retornando apenas escalares agregados (`norm_mean/std/min/max`, `adjacent_cos_mean/min`, `radius_mean/std`, `centroid_norm`, `eff_rank`, `eff_rank_ratio`, `endpoint_cos`, `speed_*`, `path_length`, `drift_ratio`).
- **Endpoints já existentes (`soul/api.py:151-179`):**
  - `GET /soul/mps/vectors?limit=16` (cap 64) e `GET /soul/mps/steps?limit=16` (cap 64), além do dashboard HTML em `/soul/` (`soul/api.py:225`).

### 4.2 Por que floats crus não são seguros e o que falta no pipeline

1. **Risco de floats crus:** vetores hidden `[n_layers, hidden]` do último token permitem ataques de inversão de ativação / linear probing (reconstrução parcial de tokens de prompt ou estado latente privado). **Regra:** tensores crus nunca saem da quarentena (`data/monitor/activation_*` + GDrive).
2. **Sanitização reforçada (allowlist):**
   - Validar nomes de arquivo contra path traversal e garantir que `task`/`prompt` nunca entre no nome do arquivo ou no JSON exposto (allowlist estrita de metadados: `{"model", "ts", "shape", "n_layers", "hidden", "n_steps"}`).
3. **Curvas 1D seguras para visualização (lacuna atual):**
   - Hoje `mps_vectors.py` só expõe escalares médios. Para gráficos ricos no dashboard sem expor `[n_layers, hidden]`, adicionar endpoint `GET /soul/mps/curves?file=...` retornando apenas **arrays 1D de escalares**:
     - `layer_norms: float[n_layers]` (`np.linalg.norm(vecs, axis=1)`)
     - `adjacent_cos: float[n_layers - 1]` (perfil camada-a-camada)
     - `step_speeds: float[n_steps - 1]` (cinemática por passo)
4. **Cache / export estático (lacuna de performance):**
   - Hoje `GET /soul/mps/vectors` roda `np.linalg.svd` sincronamente para até 64 arquivos por request.
   - **Proposta:** worker/hook pós-emissão gravar um sidecar JSON sanitizado (`data/monitor/mps_summaries/{file}.json`) ou cache LRU por `(filename, mtime)`, e opcionalmente exportar `static/mps_latest.json` para leitura sem custo de CPU na API.

---

## §5 Riscos e questões em aberto para decisão do usuário

1. **Injeção de `<omni_state>` (`session.context` vs `Instructions.make`):** recomendamos `session.context` (`plugin/omni-remember.ts`) para evitar acúmulo de `SessionMessage.System` a cada turno e evitar `InitializationBlocked` no turno 1 se `:8081` estiver offline. Confirmar se algum caso de uso exige histórico auditável de `<omni_state>` dentro de `session_message`.
2. **Política de falha do `Safety Gate` no fork:** se `OMNI_GATE_FAIL_CLOSED=1` estiver ativo e `:8081` ficar indisponível, o hook `permission.evaluate` deve negar todas as tools (`deny`) ou cair em `ask` interativo na TUI?
3. **Nível de rebrand:** manter compatibilidade com `.opencode/` e `@opencode/*` internamente (recomendado para facilitar rebase com `upstream/dev`) e rebrandear apenas superfície visível (`system.txt`, TUI title, themes, `oauth/page.ts`, CLI binary), ou renomear também namespaces/headers `x-opencode-*`?
4. **Visibilidade de `HERMES_OPENCODE_SURFACE.md`:** não estava gerado quando esta revisão rodou; assim que o Hermes concluir, cruzar a superfície de CLI/TUI/Server dele com o §1.3 e §2 deste documento.
