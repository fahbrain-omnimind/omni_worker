# KILO_OPENCODE_PROMPT.md — Mapa do pipeline de prompt/sessão do opencode (fork Omni_Neuro_System_Gemma)

Fonte: `/content/opencode-src` (anomalyco/opencode v2.4.3, monorepo Bun/TypeScript+Effect).
Tarefa: leitura/estudo apenas. Nenhum código modificado.

---

## 1. Fluxo de prompt assembly (diagrama textual + evidências)

```
Session.prompt (Session.Service.prompt, session.ts:517)
  └── SessionRunner.drain (session/runner/llm.ts:71) — uma execução = um turno
        ├── SessionRunner.prepareContext (runner/llm.ts:229)
        │     ├── SessionContext.select (session/context.ts:160)
        │     │     ├── InstructionBuiltIns.load({cwd})          context.ts:199  -> builtins.ts:30
        │     │     ├── CodeModeInstructions, CodeModeAgents, mcp, references,
        │     │     │   skills, machines, discovery, cwd, entries   context.ts:197-209
        │     │     └── AgentInstructions.make(agent.info)          context.ts:231
        │     │     => Instructions.combine([...]) -> Instructions.List  context.ts:216
        │     └── InstructionState.prepare (runner/llm.ts:234)  -> instruction-state.ts:80
        │           ├── InstructionState.observe (instruction-state.ts:21)
        │           │     ├── Instructions.read(instructions)    index.ts:136  (reads every source)
        │           │     └── Instructions.diff(observed, previous) index.ts:144  (sha256 compare, index.ts:205)
        │           └── InstructionState.commit (instruction-state.ts:38)
        │                 -> publica SessionEvent.InstructionsUpdated (instruction-state.ts:48)
        │                 -> renderUpdateText -> Instructions.renderUpdate (index.ts:182) -> texto do delta
        └── SessionContext.load (context.ts:237)
              └── SessionHistory.entriesForRunner (history.ts:290)
                    ├── messageEntries -> mensagens persistidas (sql.ts:86 SessionMessageTable)
                    └── InstructionState.initial (history.ts:301, instruction-state.ts:160)
                          -> Instructions.renderInitial (index.ts:169) -> inicial de cada fonte
        └── SessionRunner.runStep (runner/llm.ts:239)
              ├── SessionCompaction.estimate / compact (runner/llm.ts:255-261)
              ├── SessionModelRequest.baseTranscript (model-request.ts:106)
              │     system := [
              │       agent.system ? agent.system : SessionSystemPrompt.make(tools)   model-request.ts:118-120
              │                                        ^ session/system-prompt.ts:5 (runner/prompt/system.txt:1)
              │       SystemPart.make(Instructions.join(input.initial)) + metadata    model-request.ts:122-126
              │                                        ^ index.ts:178  (instruções = system parts)
              │     ]
              │     messages := history entries -> toLLMMessages (model-request.ts:128)
              └── context.request.primary (model-request.ts:264)
                    ├── prepare("primary", input, agentHook("context", agent))  model-request.ts:264,459
                    │     -> hooks.trigger("session","context", ...)            model-request.ts:461
                    │     -> ai.request({ system: shaped.system, ... })         model-request.ts:320  (chamada ao provider)
                    │     -> hooks.trigger("session","model.request", ...)      model-request.ts:357
                    │     -> hooks.trigger("session","http.request/response")   model-request.ts:378/392
                    └── Prepared { request, options, executeTool, retry }
```

**Onde `initial` e `changed` viram mensagem:** nunca viram uma mensagem de usuário. Eles são renderizados como partes `system` da requisição LLM (`baseTranscript`, model-request.ts:116-126). O `initial` é o baseline da sessão (renderizado uma vez, `InstructionState.initial`, instruction-state.ts:160); o `changed` é o texto do delta quando o hash do valor muda (`Instructions.renderUpdate`, index.ts:182, disparado por `diff` em index.ts:144). Ambos viajam no array `system`, com `metadata.experimental.instructions` contendo `[{key, text}]` (model-request.ts:124).

**Quem chama `InstructionBuiltIns.load`?** `SessionContext.select`, em `session/context.ts:199` (`builtins.load({ cwd: ... })`). O serviço é `InstructionBuiltIns.Service` (`@opencode/InstructionBuiltIns`), implementado em `instructions/builtins.ts:22-63`; `load` está em `builtins.ts:30`.

---

## 2. Respostas às perguntas

### 1. Consumption — onde `Instructions.List` é lida e convertida em system prompt

Trace completo, com `[path:line]`:

a) Fontes são montadas em `Instructions.List` por `SessionContext.select` (`session/context.ts:160`). Combina, de mais compartilhado para mais volátil (`context.ts:213-232`):
   - `CodeModeInstructions.make` (`context.ts:217`)
   - `CodeModeAgents.instructions` (`context.ts:218`, `codemode/agents.ts:235`)
   - mcp, references, skills, machines, discovery, builtins (`context.ts:222-227`)
   - cwd entries (`context.ts:228-229`)
   - `AgentInstructions.make(agent.info)` por último (`context.ts:231`, `instructions/agent.ts:16`)

b) Leitura e diff: `InstructionState.observe` (`session/instruction-state.ts:21`) chama `Instructions.read(instructions)` (`instructions/index.ts:136`, lê todas as fontes com concurrency unbounded) e `Instructions.diff(observed, previous)` (`index.ts:144`). `diff` compara `hash(value)` (`index.ts:156`, sha256 do canonical JSON, `index.ts:205`); se `previous[key] === next`, ignora (`index.ts:156`) — só re-renderiza quando muda (semântica delta, confirma o brief).

c) Commit/persistência: `InstructionState.prepare` (`instruction-state.ts:80`) → `observe` + `commit` (`instruction-state.ts:38`), que publica `SessionEvent.InstructionsUpdated` (`instruction-state.ts:48`) e renderiza o texto do delta via `renderUpdateText` → `Instructions.renderUpdate` (`index.ts:182`). Valores são guardados em `instruction_state` (`session/sql.ts:175`) e blobs em `instruction_blob` (`session/sql.ts:170`).

d) Conversão em system prompt: `SessionContext.load` (`context.ts:237`) → `SessionHistory.entriesForRunner` (`history.ts:290`) → `InstructionState.initial` (`instruction-state.ts:160`, chamado em `history.ts:301`) → `Instructions.renderInitial` (`index.ts:169`) renderia o `initial` de cada fonte.

e) Montagem da requisição: `SessionModelRequest.baseTranscript` (`session/model-request.ts:106`) monta `system`:
   - `agent.system` senão `SessionSystemPrompt.make(tools)` (`model-request.ts:118-120`; prompt base em `session/runner/prompt/system.txt:1`)
   - `SystemPart.make(Instructions.join(input.initial))` com metadata `experimental.instructions` (`model-request.ts:122-126`; join em `index.ts:178`).

f) Chamada ao provider: `context.request.primary` → `prepare` → `ai.request({ system: shaped.system, ... })` (`model-request.ts:320`). Hooks intermediam: `session.model.request` (`model-request.ts:357`), `session.http.request` (`model-request.ts:378`), `session.http.response` (`model-request.ts:392`). Transporte: HTTP direto ou WebSocket (`model-request.ts:405-429`).

Resumo: `initial` = baseline do system prompt no início da sessão/fork; `changed` = delta textual injetado nas partes `system` de cada requisição quando o hash muda. Não se tornam mensagens `user` nem snapshots de contexto; viajam como partes `system`.

### 2. Agents — definição, prompts e concessão de tools

**Definição/registro:** `Agent.Service` (`packages/core/src/agent.ts:47`), registry `Map<ID, Info>`. Default `"build"` (`agent.ts:13`, `ID.make("build")`). Seleção em `agent.ts:54-70`: `selectable` exclui `mode === "subagent"` e `hidden`; fallback `build` → primeiro agente disponível.

Modos (schema): `"subagent" | "primary" | "all"` (`packages/schema/src/agent.ts:39`). `Info.system` (`agent.ts:28`) é o prompt fixo do agent (usado direto como system part em `model-request.ts:118`). `Info.instructions` (`agent.ts:35`) é `{selected, unselected}` (ou string), renderizado como fonte de instrução `core/agent` via `AgentInstructions.make` (`packages/core/src/instructions/agent.ts:16-30`), com `initial`/`changed`/`removed`.

**Agents built-in** registrados em `packages/core/src/plugin/agent.ts`:
- `build` (default, primary, nome "Build", plugin/agent.ts:56-61)
- `general` (subagent, plugin/agent.ts:63-72)
- `explore` (subagent, system `PROMPT_EXPLORE` linha 7, plugin/agent.ts:74-94)
- `compaction` (primary, hidden, plugin/agent.ts:96-100)
- `title` (primary, hidden, system `PROMPT_TITLE` linha 19, plugin/agent.ts:102-108)
- `summary` (primary, hidden, system `PROMPT_SUMMARY` linha 40, plugin/agent.ts:110-116)

**Agents via config:** `packages/core/src/config/plugin/agent.ts` lê arquivos markdown em `{agent,agents}/**/*.md` e `{mode,modes}/*.md` (legacySources, linha 22). Frontmatter `mode` define o modo (linha 97), `system` recebe o corpo do markdown (linha 176). Default agent configurável via `default_agent` (linha 68-69). Subagents `mode:"subagent"` (ex. `general`, `explore`) não são selecionáveis como agent principal da sessão (`agent.ts:54`) mas são disparáveis via Code Mode `agent()`/`agents.start()` (`codemode/agents.ts:252-277`), que cria child sessions (duráveis, `METADATA_KEY = "codemodeAgent"`, `codemode/agents.ts:23`).

**Concessão de tools:** `Tool.Service.snapshot(policy, { mode, services, api, agents, tools })` (`session/context.ts:184-195`). `policy` = `Permission.Policy.fromRules(agent.info.permissions, session.permissions ?? [])` (`context.ts:170`). Tools são concedidas por agent através do ruleset de permissões (`Agent.Info.permissions`, `schema/agent.ts:43`); subagents têm restrições próprias (ex. `explore` nega quase tudo e libera apenas leitura/grep/glob/web, plugin/agent.ts:80-93). Code Mode expõe `agent()`, `agents.start()`, `llm()` como globals de script (`codemode/agents.ts:248-354`).

### 3. Comandos — definição de slash commands custom

`packages/core/src/command.ts`:
- `Command.Service` (`command.ts:51`), registro in-memory (`State.create<Map<string, Definition>>`, linha 62).
- `Definition` = `{ name, description?, execute(input: Invocation) => Effect<void> }` (`command.ts:22-26`).
- Plugins registram via `Command.Editor.add(definition)` (`command.ts:29-30`); `get`/`list`/`execute` em `command.ts:77-92`. `execute` falha com `NotFoundError` se não existir (`command.ts:86-87`).
- `Invocation = { sessionID, prompt: PromptInput.Prompt, delivery }` (`command.ts:17-20`).
- Exposição à sessão: `Session.command` (`session.ts:526-533`) → `SessionCommand.execute`. Argumentos parseados por `parseArguments` (`command.ts:104-109`).
- Não há config `command` em `opencode.json` nesse fonte; comandos são registrados programaticamente por plugins via `Command.Editor`.

### 4. Ponto de injeção "system remember" — avaliação de 3 opções

Contexto do framework relevante:
- HTTP para localhost é async/Effect — compatível com `read: Effect.Effect<...>` de `Instructions.Source` (`instructions/index.ts:36`).
- O valor muda a cada turno (timestamp) → `diff` compara `hash(value)` canonical (`index.ts:156`); valor diferente => novo hash => `delta` preenchido => `changed` renderizado (`index.ts:197-199`). Se o valor for exatamente igual (stale), não há delta e nada é renderizado. O que evita spam é a canonicidade do valor lido, não o Effect ser sync.

**a) Novo `Instructions.make` built-in (`omni/state`) lendo `http://127.0.0.1:8081/soul/state` + `/brain/motor` e renderizando digest**
- Prós: nativo ao framework; delta/hash já trata "só re-renderiza se mudou" (`index.ts:144-161`); valores persistem em `instruction_state` + `instruction_blob` (`session/sql.ts:170,175`), sobrevivem a restart e são herdados por forks (`session.ts:388-392` copia `InstructionState.current` + `InstructionEntry.snapshot`); `initial`/`changed`/`removed` já existem; fica no cache de prefixo de prompt (ordenado em `context.ts:213-232`).
- Contras/riscos: se `read` retornar um valor diferente a cada turno (ex. inclui timestamp), o hash muda a cada turno e `changed` dispara a cada turno → spam de system-updates. Mitigação: o built-in deve canonizar (ignorar timestamp/campos voláteis) e retornar `undefined`/igual quando o digest não mudou, ou limitar a leitura (cache TTL/ETag). HTTP dentro de Effect é aceitável (`effect/http`, já usado em `model-request.ts:34`).
- Evidência de viabilidade: `core/date` e `core/environment` são exatamente built-ins desse tipo (`builtins.ts:33-60`).

**b) Plugin hook** (`session.context` / `session.model.request` / `experimental.*`)
- `session.context` (`plugin/effect/session.ts:210`, disparado em `model-request.ts:461` via `agentHook("context", agent)`) — roda na preparação do contexto; um hook pode injetar partes em `system`. Não tem persistência própria nem delta: o plugin gerencia estado.
- `session.model.request` (`plugin/effect/session.ts:215`, disparado em `model-request.ts:357`) — pode alterar `baseURL`, `headers`, e teoricamente `system`, mas `system` vem do `shape` anterior e não é re-construído depois do hook; injetar texto aí exige manipular `shaped.system` antes de `ai.request`.
- `experimental.idle` (`plugin/effect/session.ts:222`, disparado em `runner/llm.ts:188`) — só quando a sessão vai ficar ociosa; não serve para injeção por turno.
- Contras: não herda a semântica delta do framework; não persiste automaticamente; fica fora do `instruction_state`/`instruction_blob`; não aproveita o cache de prefixo de prompt da mesma forma.

**c) System-prompt txt por provider** (`packages/core/src/plugin/system-prompt/*.txt`, `session/system-prompt.ts`)
- Estático, carregado em `make(tools)` (`system-prompt.ts:5`) e usado como `agent.system` fallback (`model-request.ts:120`). Não há leitura HTTP, não há delta, não há per-turn state. Descartado para "system remember".

**Recomendação:** opção **(a)** — novo built-in `Instructions.make` com key `omni/state` (ou similar, respeitando o padrão de key `^[a-z0-9][a-z0-9._-]*\/[a-z0-9][a-z0-9._/-]*$`, `schema/instruction.ts:5`). Ler os dois endpoints HTTP dentro do `read`, construir um digest estável (canonicalizar, excluir timestamp se não for significativo), e deixar o `diff`/`hash` do framework decidir se houve mudança. Usar `initial` para a apresentação inicial e `changed` para atualizações; `changed` deve retornar `undefined` quando o digest não mudou para evitar spam.

Riscos:
- Timestamp no valor => `changed` a cada turno => spam de system parts. Mitigação: canonização/ETag; se necessário, throttling de leitura no built-in.
- HTTP síncrono dentro de um turno bloqueia o passo até resolver; usar timeout curto e `unavailable` (remover) em falha, para não travar a sessão (`instructions/index.ts:21-26`, `unavailable` mantém o valor armazenado).
- Duplicated key: `Instructions.combine` lança `DuplicateKeyError` (`index.ts:130`); garantir key única.

### 5. Rebrand — pontos onde "opencode"/"OpenCode" é identidade visível

- `packages/core/src/session/runner/prompt/system.txt:1`: `"You are an AI agent running in OpenCode, a coding agent harness."` (system prompt base).
- `packages/core/src/oauth/page.ts`: title `... · OpenCode` (l:117), mensagens "OpenCode is now connected/authorized..." (l:28,43,46,58,133,134).
- `packages/core/src/wellknown/plugin.ts:9`: id `"opencode.wellknown"`.
- `packages/core/src/config/plugin/agent.ts:37`: plugin id `"opencode.config.agent"`; `packages/core/src/plugin/agent.ts:53`: plugin id `"opencode.agent"`.
- Agent default: id `"build"` (`agent.ts:13`), name `"Build"` (`plugin/agent.ts:57`).
- `packages/console-access.ts:7`: `defaultServer = "https://opencode.ai/console"`.
- TUI: perf benchmarks esperam `title: "OpenCode"` (`packages/app/perf/*.bench.ts`, ex. `composer.bench.ts:21`); `packages/sdk/test/contract-identity.test.ts:56`: `"OpenCode"`.
- Providers: `provider("opencode", "OpenCode")` (`packages/app/src/composer/model-label.test.ts:32`), `"OpenCode Console"`, `"OpenCode Go"` (parity C.5).
- Nomes de pacotes/imports (`@opencode/...`, `opencode.ai`) são identidade de domínio, não necessariamente visível ao usuário final, mas aparecem em logs/headers (`x-opencode-*`, `model-request.ts:324-333`).

Pontos de rebrand para `Omni_Neuro_System_Gemma`: `system.txt:1`; `oauth/page.ts` (title + mensagens); ids de plugin `opencode.*` (se desejado); nome do agent default "build"/"Build"; título da janela TUI; headers `x-opencode-*` (opcional; são técnicos).

### 6. Session/message model — persistência

- Banco: **SQLite via drizzle-orm** (`session/sql.ts`). Tabelas: `session_v2` (`sql.ts:28`), `session_message` (`sql.ts:86`, coluna `data` JSON), `session_part` (`sql.ts:107`, conteúdo do assistant dividido por partes/ordinal), `session_inbox` (`sql.ts:130`), `blob` + `blob_ref` (`sql.ts:186,198`, mídia), `instruction_entry` (`sql.ts:155`), `instruction_blob` (`sql.ts:170`), `instruction_state` (`sql.ts:175`: `epoch_start`, `through_seq`, `initial_values`, `current_values`).
- Modelo: não é puro event-sourcing; é **estado projetado + barramento de eventos duráveis** (`Session.Event`, `session/event.ts`; `bus.log` em `session.ts:506-516`). Mensagens são persistidas como linhas `session_message` com `seq` ordenado (`sql.ts:86-105`). Assistants dividem conteúdo em `session_part` (`history.ts:96-124` `withParts`).
- Histórico de uma requisição: `SessionHistory.entriesForRunner` (`history.ts:290`) lê mensagens a partir da última compaction (`latestCompaction`, `history.ts:55`), filtra system-instructions antes do epoch (`history.ts:231-238`) e expande texto recente de referências (`withRecentText`, `history.ts:246`). Relevante para extrair "MPS state das respostas": o estado de instruções fica em `instruction_state` (`current_values`/`initial_values`, hashes -> `instruction_blob`); as respostas/model output ficam em `session_message.data` (JSON) + `session_part`.
- Compactions: `session_compaction` / mensagens de tipo `"compaction"` com `native.messages` (janela de substituição do provider) ou `summary` (`history.ts:35-53`, `isNativeCompaction`).
- Inbox (adiração durável antes de entrar no histórico): `session_inbox` (`sql.ts:130`), delivery `input|control|steer` (`session/inbox.ts`).

---

## 5. Recomendação final do ponto de injeção + riscos

**Adotar a opção (a):** novo built-in `Instructions.make` com key `omni/state` (ou `omni/remember`), registrado em `packages/core/src/instructions/builtins.ts` ao lado de `core/date` e `core/environment`, com `load` efetuando GETs a `http://127.0.0.1:8081/soul/state` e `/brain/motor`, produzindo um digest estável (JSON canonico sem campos voláteis/timestamp, salvo se significativos).

Justificativa: é o único que aproveita nativamente a semântica delta do framework (`Instructions.diff` por hash sha256, `index.ts:144-161`), persiste automaticamente (`instruction_state` + `instruction_blob`, `session/sql.ts:170,175`), sobrevive a restarts, é herdado por forks (`session.ts:388-392`) e entra no prefixo de prompt-cache ordenado em `session/context.ts:213-232`. As opções (b) e (c) não oferecem delta nem persistência automática.

**Riscos e mitigações:**
1. Valor diferente a cada turno (timestamp) → `changed` a cada turno → spam de system parts. Mitigação: canonizar o digest (remover timestamp) e retornar o mesmo valor quando não houver mudança real; `changed` retorna `undefined` se igual.
2. HTTP lento/indisponível trava o turno. Mitigação: timeout curto, Effect `unavailable` em falha (o valor armazenado se mantém, `index.ts:21-26`).
3. Key duplicada em `combine` lança `DuplicateKeyError` (`index.ts:130`). Escolher key não colidida.
4. Cabeçalhos `x-opencode-*` enviados na chamada ao provider (`model-request.ts:324-333`) podem vazar o session id para o localhost se esse for o provider — avaliar se desejável.

---

## 6. Estimativa de esforço por fatia de adaptação

| Fatia | Atividades | Esforço (indicativo) |
|---|---|---|
| Rebrand | `system.txt:1`, `oauth/page.ts`, ids/plugins, título TUI, headers `x-opencode-*` | Pequeno (1-2 dias) |
| Agents | Agents built-in já existem (`plugin/agent.ts`); adicionar agent Omni via config markdown ou plugin; revisar modos/subagents | Pequeno-Médio |
| Comandos | Comandos custom via `Command.Editor.add` (`command.ts:29`); nenhum config a mudar | Pequeno |
| Injeção "system remember" | Novo `Instructions.make` em `builtins.ts`; registro em `context.ts` (já chama `builtins.load`); canonização de digest; testes de delta/spam | Médio (2-4 dias) |
| Persistência/MPS | Nenhuma mudança obrigatória: `instruction_state`/`instruction_blob` e `session_message` já existem; apenas leitura para extração | Pequeno (leituras/consultas) |
| Total estimado | | Médio (~1 semana) |

**Evidências-chave para implementação:**
- `packages/core/src/instructions/builtins.ts:30-62` — modelo de built-in (`Instructions.make`, `read`, `render.initial/changed/removed`).
- `packages/core/src/instructions/index.ts:144-161` — `diff` por hash; `index.ts:182-203` — `renderUpdate`; `index.ts:169-175` — `renderInitial`.
- `packages/core/src/session/context.ts:160-235` — montagem da `Instructions.List` e chamada `builtins.load`.
- `packages/core/src/session/model-request.ts:106-135` — `baseTranscript` (system parts + instruções); `model-request.ts:264-354` — chamada ao provider.
- `packages/core/src/session/instruction-state.ts:21-87` — observe/commit/persistência de instruções.
- `packages/core/src/session/sql.ts:170-184` — `instruction_blob` e `instruction_state`.
- `packages/plugin/src/effect/session.ts:207-223` — `SessionHooks` (disponíveis: `context`, `model.request`, `http.request/response`, `experimental.idle`, `retry`, `fork`, etc.).
- `packages/core/src/plugin/agent.ts` — agents built-in; `packages/core/src/config/plugin/agent.ts` — agents via config markdown.
- `packages/core/src/command.ts` — registro de comandos.
