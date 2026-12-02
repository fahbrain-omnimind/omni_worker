# AGY_OPENCODE_SURFACE — Mapa Técnico de Providers, Plugins, TUI e Eventos (`anomalyco/opencode` v2.4.3)

**Alvo estudado:** `/content/opencode-src` (monorepo Bun/TypeScript + Effect, leitura apenas).  
**Objetivo:** Mapear a superfície real da v2.4.3 para o fork **Omni_Neuro_System_Gemma** integrado à malha OmniMind VM (`:8098` analyst gemma-4-12B, `:8099` executor gemma-4-E4B, `:8081` API OmniMind).  
**Estatuto epistêmico:** Toda afirmação baseada em leitura direta do código-fonte está marcada com `[DADO]` e referência `[path:line]`. Recomendações arquiteturais estão marcadas com `[INTERPRETAÇÃO]` ou `[DERIVADO]`; lacunas ou instabilidades observadas estão marcadas com `[LIMITE]`.

---

## 1. Providers (OpenAI-Compatible Custom)

### 1.1 Schema exato em `opencode.json(c)`
`[DADO]` No schema v2 (`Config.Info`), o campo de topo é **`providers`** (plural, `Record<string, ConfigProvider.Info>`) [`packages/schema/src/config.ts:119`]. (O campo legado `provider` no singular ainda é migrado via `migrateProviders` em `packages/core/src/config/normalize.ts:180,616-634`, mas o schema canônico usa `providers`).

`[DADO]` Campos de `ConfigProvider.Info` [`packages/schema/src/config/provider.ts:113-122`]:
- `canonical`: `Provider.ID` opcional (herda configurações de um provider base) [`packages/schema/src/config/provider.ts:114`].
- `name`: `string` opcional (nome de exibição).
- `env`: `string[]` opcional (variáveis de ambiente para API key; registra método `"env"` na integração) [`packages/core/src/config/plugin/provider.ts:38-43`].
- `package`: `string` opcional — para OpenAI-compatible usar `"@opencode/ai/providers/openai-compatible"` [`packages/ai/src/providers/openai-compatible.ts:19,89-90`].
- `compatibility`: `ProviderCompatibility` opcional (herdada por todos os models do provider).
- `settings`: `Config.Provider.Settings` — aceita campos conhecidos (`timeout`, `headerTimeout`, `chunkTimeout`, `compaction`, `cache`, `transport`, `encoding`, `tls`) **mais** `Record<string, Json | undefined>` [`packages/schema/src/provider.ts:91-103`, `packages/schema/src/config/provider.ts:10-12`]. Para `openai-compatible`, `settings` recebe `baseURL` (obrigatório), `apiKey` (`string | false`, opcional), `provider` (opcional) e `OpenAIProviderOptionsInput` [`packages/ai/src/providers/openai-compatible.ts:28-33`].
- `headers`: `Record<string, string>` opcional (overlays de headers HTTP no nível do provider) [`packages/schema/src/config/provider.ts:24`].
- `body`: `Record<string, Json>` opcional (overlays no corpo JSON da requisição) [`packages/schema/src/config/provider.ts:25`].
- `models`: `Record<string, ModelConfig>` opcional [`packages/schema/src/config/provider.ts:121`], onde cada modelo pode definir `modelID`, `name`, `type` (`"chat"` | `"decision"` | etc.), `family`, `package`, `settings`, `headers`, `body`, `capabilities` (`tools`, `freeform`, `input`, `output`, `temperature`, `reasoning`), `variants`, `cost`, `disabled`, `limit` (`context`, `input`, `output`) [`packages/schema/src/config/provider.ts:75-111`].

### 1.2 Registro de modelos e `/v1/models`
`[DADO]` **Providers declarados manualmente em `opencode.json(c)` com `package: "@opencode/ai/providers/openai-compatible"` NÃO chamam `/v1/models`.** Seus modelos precisam ser declarados explicitamente em `providers.<id>.models` [`packages/core/src/config/plugin/provider.ts:59-83,102-139`].  
`[DADO]` A descoberta automática via `/v1/models` só existe nos **plugins dedicados de provider local** que usam `createLocalProviderPlugin` [`packages/core/src/plugin/provider/local.ts:30-120`]:
- `vllm` consulta `/health` e `/v1/models` (filtrando `owned_by === "vllm"`) a cada 30s [`packages/core/src/plugin/provider/vllm.ts:14-32`].
- `lmstudio` consulta `/api/v1/models` [`packages/core/src/plugin/provider/lmstudio.ts:25-50`].
- Ambos injetam `provider.package = "@opencode/ai/providers/openai-compatible"` automaticamente [`packages/core/src/plugin/provider/local.ts:70`].

### 1.3 Headers custom e Auth
`[DADO]` Suporta headers custom em três níveis (provider, model, variant), mesclados via `Provider.mergeHeaders` [`packages/core/src/config/plugin/provider.ts:201,231,257`].  
`[DADO]` Na camada HTTP (`packages/ai/src/route/transport/http.ts:44-54`), `Auth.toEffect(input.auth)` aplica Bearer auth (ou ignora auth se `apiKey: false` em `settings` [`packages/ai/src/route/auth-options.ts:39-60`]), e os headers do `request.http.headers` sobrepõem os headers estáticos.

### 1.4 Streaming SSE com provider genérico
`[DADO]` Sim, funciona nativamente. `OpenAICompatibleChat.route` reutiliza `OpenAIChat.protocol` e `Framing.sseWithDone` no endpoint `/chat/completions` [`packages/ai/src/protocols/openai-compatible-chat.ts:14-20`, `packages/ai/src/protocols/openai-chat.ts:1410-1411`].  
`[DADO]` Por padrão, envia `stream: true` e `stream_options: { include_usage: true }` (controlado por `model.capabilities?.streamUsage ?? true`) [`packages/ai/src/protocols/openai-chat.ts:907-908`]. Se o servidor OpenAI-compatible (ex.: llama.cpp / vLLM) retornar `usage` no último chunk SSE (ou em `choice.usage`), o protocolo decodifica normalmente.

---

## 2. Plugin Hooks (Server)

`[DADO]` Plugins de servidor são definidos com `Plugin.define({ id, effect })` (API Effect em `@opencode/plugin/effect`) [`packages/plugin/src/effect/plugin.ts:67-74`] ou `Plugin.define({ id, setup })` (API Promise em `@opencode/plugin/promise`) [`packages/plugin/src/promise/plugin.ts:69-76`].  
`[DADO]` Descoberta de plugins locais de servidor varre diretórios `plugin/` e `plugins/` (arquivos `.ts`/`.js` ou diretórios) [`packages/core/src/plugin/source-directory.ts:7-33`].

### 2.1 Lista COMPLETA de Runtime Hooks (`PluginHooks.Domains`)
`[DADO]` O registro central `PluginHooks` define exatamente **6 domínios** de runtime hooks [`packages/core/src/plugin/hooks.ts:14-21`]. Assinatura geral: `ctx.<domain>.hook(name, (event) => Effect.Effect<void, Error>, options?)` [`packages/plugin/src/effect/registration.ts:12-25`], onde `options?: { providerID?: string }` está disponível quando `event` possui `model` [`packages/core/src/plugin/hooks.ts:38-43,93`].

#### Domínio `session` (`SessionHooks` — `packages/plugin/src/effect/session.ts:207-223`)
1. `fork`: `{ readonly sessionID: Session.ID }` — disparado em `packages/core/src/session.ts:410`.
2. `prompt`: `SessionPrompt` (`{ readonly sessionID, readonly messageID, prompt: DeepMutable<PromptInput.Prompt>, metadata?, delivery }`) — **intercepta a mensagem do usuário antes de entrar na fila/modelo** [`packages/core/src/session/prompt.ts:42`].
3. `context`: `SessionContext` (`{ readonly sessionID, readonly model, system: Array<SystemPart>, messages: Array<SessionRequestMessage>, options: SessionRequestOptions, readonly agent, tools: Record<string, { description, input }> }`) — **intercepta prompt assembly (system, messages, tools, options) antes da chamada ao modelo** [`packages/core/src/session/model-request.ts:461`].
4. `compaction`: `SessionCompaction` (estende `SessionContext` + `result?: SessionCompactionResult`) — permite substituir a sumarização de compactação [`packages/core/src/session/model-request.ts:461`].
5. `generate`: `SessionGenerate` (estende `SessionContext`) — disparado em chamadas auxiliares `generate` [`packages/core/src/session/model-request.ts:461`].
6. `title`: `SessionTitle` (estende `SessionRequest` + `result?: string`) — geração de título da sessão [`packages/core/src/session/model-request.ts:467`].
7. `experimental.model.resolve`: `SessionModelResolve` (`{ readonly sessionID, readonly agent, readonly kind, model: Model.Ref }`) — roteamento dinâmico de modelo antes de montar a requisição [`packages/core/src/session/runner/model.ts:117`].
8. `model.request`: `SessionModelRequest` (`{ readonly sessionID, readonly agent, readonly model, readonly kind, baseURL?: string, headers: Record<string, string> }`) — sobrescreve `baseURL` e `headers` por requisição [`packages/core/src/session/model-request.ts:357`].
9. `http.request`: `SessionHttpRequest` (`{ readonly sessionID, readonly agent, readonly model, readonly kind, request: Request }`) — inspeciona/substitui o `Web Request` antes do envio HTTP [`packages/core/src/session/model-request.ts:378`].
10. `http.response`: `SessionHttpResponse` (`{ readonly sessionID, readonly agent, readonly model, readonly kind, readonly request: Request, response: Response }`) — **intercepta o `Web Response` bruto (incluindo stream SSE!) logo após `handler(sent)`** [`packages/core/src/session/model-request.ts:392-400`].
11. `experimental.ws.handshake`: `SessionWebSocketHandshake` (`{ sessionID, agent, model, kind, url, headers }`) [`packages/core/src/session/model-request.ts:412`].
12. `experimental.ws.send`: `SessionWebSocketSend` (`{ ..., frame: string }`) [`packages/core/src/session/model-request.ts:420`].
13. `experimental.ws.receive`: `SessionWebSocketReceive` (`{ ..., frame: string }`) [`packages/core/src/session/model-request.ts`].
14. `retry`: `SessionRetry` (`{ readonly sessionID, readonly agent, readonly model, readonly error, readonly attempt, decision: SessionRetryDecision }`) [`packages/core/src/session/model-request.ts:436`].
15. `experimental.idle`: `SessionIdle` (`{ readonly sessionID, readonly background: ReadonlyArray<SessionIdleBackground> }`) — roda quando a sessão termina trabalho do modelo e está prestes a ficar ociosa [`packages/core/src/session/runner/llm.ts:188`].

#### Domínio `tool` (`ToolHooks` — `packages/plugin/src/effect/tool.ts:25-61`)
1. `execute.before`: `{ tool: string, readonly info?, readonly codemode, readonly sessionID, readonly agent, readonly messageID, readonly id: Tool.CallID, input: unknown }` — **único hook que pode falhar** (lançando `Tool.Error` para rejeitar a chamada antes da execução) [`packages/core/src/plugin/hooks.ts:25,32`, `packages/core/src/tool.ts:168`].
2. `execute.after`: `{ readonly tool, readonly info?, readonly codemode, readonly sessionID, readonly agent, readonly messageID, readonly id, readonly input } & ({ status: "completed", result: Tool.Result } | { status: "error", error: Tool.Error })` [`packages/core/src/tool.ts:212,224`].

#### Domínio `aisdk` (`AISDKHooks` — `packages/plugin/src/effect/aisdk.ts:5-18`)
1. `sdk`: `{ readonly model: Model.Info, readonly package: string, readonly options: Record<string, any>, sdk?: any }` — intercepta instanciação de provider `@ai-sdk/*` legado.
2. `language`: `{ readonly model: Model.Info, readonly sdk: any, readonly options: Record<string, any>, language?: LanguageModelV3 }` — intercepta instanciação do `LanguageModelV3`.

#### Domínio `permission` (`PermissionHooks` — `packages/plugin/src/effect/permission.ts:10-23`)
1. `evaluate`: `PermissionEvaluation` (`{ readonly sessionID, readonly agent?, readonly action, readonly resources, readonly metadata?, readonly source?, effect: Permission.Effect, message? }`) [`packages/core/src/permission.ts:212`].

#### Domínio `shell` (`ShellHooks` — `packages/plugin/src/effect/shell.ts:3-13`)
1. `create.before`: `ShellCreateBefore` (`{ command: string, cwd: string, timeout: number, shell: string, env: Record<string, string | undefined> }`) [`packages/core/src/shell.ts:832`].

#### Domínio `push` (`PushHooks` — `packages/plugin/src/effect/push.ts:10-35`)
1. `send`: `PushSend` (`{ readonly id, readonly type, readonly sessionID, readonly directory, readonly time, attention, data, title, body, skip }`) [`packages/core/src/plugin/host.ts:356`].

### 2.2 Transform Hooks e Event Subscription (Server)
`[DADO]` Além de `hook`, o `Context` do plugin de servidor expõe `transform` síncronos para mutar registros em memória [`packages/plugin/src/effect/README.md:50-64`]:
- `ctx.agent.transform`, `ctx.command.transform`, `ctx.integration.transform`, `ctx.mcp.transform`, `ctx.model.transform`, `ctx.provider.transform`, `ctx.reference.transform`, `ctx.skill.transform`, `ctx.tool.transform`, `ctx.vcs.transform`, `ctx.websearch.transform`.
`[DADO]` E `ctx.event.subscribe({ types? })` retorna um `Effect.Stream` tipado com os eventos do barramento interno (os mesmos publicados no SSE `/api/event`) [`packages/plugin/src/effect/event.ts:6-10`].

---

## 3. Event Stream (`GET /api/event`)

### 3.1 Mecanismo e Lista de Eventos
`[DADO]` `GET /api/event` (opcionalmente filtrado por `?types=...`) abre um stream `text/event-stream` com heartbeat a cada 15s, emitindo `server.connected` seguido de todos os eventos em `EventManifest.ServerDefinitions` mais eventos `rpc.*` e `space.*` [`packages/protocol/src/groups/event.ts:24-89`, `packages/server/src/handlers/event.ts:11-39`]. Buffer por subscriber: 4096 eventos (overflow encerra o stream) [`packages/server/src/event-feed.ts:8,66-70`].

`[DADO]` Principais famílias em `EventManifest.ServerDefinitions` [`packages/schema/src/event-manifest.ts:43-87`]:
- **Session lifecycle & execution:** `session.created`, `session.deleted`, `session.forked`, `session.renamed`, `session.archived`, `session.unarchived`, `session.agent.selected`, `session.model.selected`, `session.moved`, `session.metadata.updated`, `session.permissions`, `session.viewed`, `session.execution.started`, `session.execution.succeeded`, `session.execution.failed`, `session.execution.interrupted`, `session.status`, `session.idle` [`packages/schema/src/session-event.ts:39-264`, `packages/schema/src/session-status-event.ts:36-47`].
- **Session step & streaming (cada chamada LLM):** `session.step.started`, `session.step.first-token`, `session.step.streamed`, `session.step.ended`, `session.step.failed` [`packages/schema/src/session-event.ts:333-405`].
- **Session content parts:** `session.text.started`, `session.text.delta` (efêmero), `session.text.ended`, `session.reasoning.started`, `session.reasoning.delta` (efêmero), `session.reasoning.ended`, `session.tool.input.started`, `session.tool.input.delta`, `session.tool.input.ended`, `session.tool.called`, `session.tool.progress`, `session.tool.success`, `session.tool.failed` [`packages/schema/src/session-event.ts:407-580`].
- **Usage:** `session.usage.updated` (efêmero) e `session.usage.recorded` (para `title`, `compaction`, `generate`) [`packages/schema/src/session-event.ts:160-181`].
- **Outros domínios:** `location.*`, `models-dev.*`, `credential.*`, `integration.*`, `provider.updated`, `model.*`, `agent.*`, `permission.asked`, `permission.replied`, `plugin.updated`, `mcp.status.changed`, `mcp.resources.changed`, `experimental.mcp.event`, `tui.*`, `file-system.*`, `shell.*`, `job.*`, `form.*`, `artifact.*`, `vcs.*`.

### 3.2 Reconstrução de métricas por resposta (tokens / custo / tempo / modelo)
`[DADO]` **Sim, é 100% reconstruível** via `/api/event` (ou `ctx.event.subscribe` em plugin de servidor) correlacionando por `assistantMessageID`:
1. `session.step.started` traz `sessionID`, `assistantMessageID`, `agent`, `model` (`{ providerID, modelID }`) e `started` (timestamp de despacho) [`packages/schema/src/session-event.ts:334-347`].
2. `session.step.first-token` traz `assistantMessageID` + `event.created` (permite calcular **TTFT** = `firstToken.created - started`) [`packages/schema/src/session-event.ts:350-358`].
3. `session.step.streamed` marca o fim do corpo da resposta antes da resolução de tools [`packages/schema/src/session-event.ts:361-369`].
4. `session.step.ended` traz `assistantMessageID`, `finish`, `cost` (`Money.USD`), `tokens` (`{ input, output, reasoning, cache: { read, write } }`) e `event.created` [`packages/schema/src/session-event.ts:371-386`, `packages/schema/src/token-usage.ts:6-14`].

### 3.3 `message.part.updated` ainda existe?
`[DADO]` **NÃO na API pública v2.** `message.part.updated` pertence exclusivamente ao schema legado V1 [`packages/schema/src/v1/session.ts:604`, `packages/schema/test/legacy-event.test.ts:15`]. Ele **não** está incluído em `EventManifest.ServerDefinitions` [`packages/schema/src/event-manifest.ts:76-87`] e portanto **não** é emitido por `/api/event` nem por `ctx.event.subscribe`. O equivalente V2 são `session.text.*`, `session.reasoning.*` e `session.tool.*`.

---

## 4. TUI Plugins

### 4.1 Mecanismo exato de carregamento (Correção importante sobre o Brief!)
`[DADO]` Diferente da premissa do brief (`~/.config/opencode/tui/*.ts` com `api.command.register`):
1. **Diretórios varridos:** `localPluginDirectories` busca `<configDir>/plugins` (ex.: `~/.config/opencode/plugins/` e `.opencode/plugins/`), **NÃO** `tui/` [`packages/tui/src/plugin/discovery.ts:8-22`].
2. **Apenas diretórios (não arquivos `.ts` avulsos):** `discoverPluginTargets` só admite **subdiretórios** (ou symlinks para diretórios) [`packages/tui/src/plugin/discovery.ts:34-49`], e `reconcile` explicitamente ignora arquivos regulares (`if (info.isFile()) continue`) [`packages/tui/src/plugin/context.tsx:334-341`].
3. **Resolução de entrypoint:** `Host.resolve` procura em cada diretório (ou pacote declarado em `plugins` do config TUI [`packages/tui/src/config/index.tsx:48-56,80`]) o entrypoint `./tui` (via `package.json` `exports["./tui"]` ou arquivo `tui.{ts,tsx,js,mjs}`) [`packages/plugin/src/host.ts:31-59`].
4. **Transpilação / Hot Reload:** Carregado em runtime pelo Bun (`importModule` + `Bun.Transpiler` em `packages/plugin/src/source.bun.ts:29-32` e `@opentui/solid/runtime-plugin-support/configure` em `packages/tui/src/plugin/runtime-plugin-support.bun.ts:6-11`). **Não requer build prévio** e **suporta `.ts` e `.tsx` (JSX SolidJS)** nativamente [`packages/plugin/src/source.bun.ts:30`].

### 4.2 API Surface real (v2.4.3)
`[DADO]` Um plugin TUI exporta `Plugin.define({ id, setup(ctx) })` de `@opencode/plugin/tui` [`packages/plugin/src/tui/plugin.ts:7-14`]. O objeto `ctx` (`Context` em `packages/plugin/src/tui/context.ts:549-565`) fornece:
- `ctx.keymap`: `layer(factory)` (registra comandos com `id`, `title`, `bind`, `palette: true`, `slash: { name, aliases, arguments }`, `run`), `dispatch`, `mode` [`packages/plugin/src/tui/context.ts:412-493`]. (Substitui `api.command.register`).
- `ctx.ui.router`: `register({ name, render })`, `navigate(...)`, `current()` [`packages/plugin/src/tui/context.ts:159-162,501-505`]. (Substitui `api.route.register`).
- `ctx.ui.panel`: `open(name, { presentation: "panel" | "fullscreen" })`, `close()`, `current()` — controla o slot `session.panel` lateral ou tela cheia dentro de uma sessão [`packages/plugin/src/tui/context.ts:170-183,506-513`].
- `ctx.ui.slot(claim)`: injeta componentes JSX (`prepend`, `append`, `before`, `after`, `replace`) nos slots da árvore `SlotMap`: `app`, `home.footer`, `home.footer.status`, `prompt.footer`, `prompt.footer.status`, `prompt.footer.file`, `session.composer.top`, `session.panel`, `sidebar.content`, `sidebar.footer` [`packages/plugin/src/tui/context.ts:196-207,229-267,546`].
- `ctx.storage`: `store(key, { initial })` (JSON persistido em disco e sincronizado) e `memory(key, { initial })` (em memória, sobrevive hot-reload) [`packages/plugin/src/tui/context.ts:32-54`]. (Substitui `api.state`).
- `ctx.data`: acesso reativo a `session`, `project`, `job`, `shell`, `location` + listeners `on(type, handler)` / `listen(handler)` [`packages/plugin/src/tui/context.ts:64-145`].
- `ctx.client`: `OpenCodeClient` completo.
- `ctx.renderer`: `CliRenderer` (`@opentui/core`).
- `ctx.markdown.registerCodeBlockRenderer(lang, render)`: renderizador customizado de blocos de código.

### 4.3 `fetch` HTTP para `:8081` e Gráficos/Canvas
`[DADO]` **Fetch HTTP:** O plugin roda no processo Bun do TUI, portanto `fetch("http://127.0.0.1:8081/...")` e `EventSource`/SSE streaming para `:8081/soul/stream` funcionam diretamente.  
`[DADO]` **Canvas / Gráficos:** A TUI renderiza componentes SolidJS de `@opentui/solid` (`<box>`, `<text>`, etc.) e tem acesso direto a `CliRenderer` (`@opentui/core`). Para gráficos Unicode/ASCII ou buffers customizados, o próprio repo usa `OptimizedBuffer` / `drawFrameBuffer` [`packages/tui/src/component/masked-text.ts:51`, `packages/tui/src/component/title-shimmer.tsx:253`] e o pacote interno `@opencode/merman` (`DiagramCanvas` em `packages/merman/src/core/canvas.ts`).

---

## 5. Custom Tools (ex.: `omni_remember`)

`[DADO]` Existem dois caminhos nativos para expor `omni_remember`:
1. **Via Server Plugin (`ctx.tool.transform`)**:
   - No `effect` (ou `setup` Promise) do plugin de servidor, chama-se `ctx.tool.transform((editor) => { editor.add({ name: "omni_remember", description: "...", input: Schema.Struct({...}), execute: (input, ctx) => ... }) })` [`packages/plugin/src/effect/tool.ts:12-23,63-69`, `packages/schema/src/tool.ts:142-158`].
   - `input` aceita `Effect Schema`, `StandardSchemaV1` (Zod, Valibot, etc.) ou `JsonSchema` [`packages/schema/src/tool.ts:92`].
   - Permite configurar `options: { permission, codemode: { pinned, idempotent, ... } }` [`packages/schema/src/tool.ts:69-90`].
2. **Via MCP Server** (ver seção 6).

`[INTERPRETAÇÃO]` Para uma única tool leve que apenas consulta `http://127.0.0.1:8081/soul/state` + `/brain/motor`, um **server plugin** com `ctx.tool.transform` evita spawnar um processo/servidor MCP extra e integra diretamente com `codemode`. Porém, se você já for expor várias tools OmniMind (`remember`, `soul_state`, `brain_chat`) reutilizáveis por outros clientes além do opencode, **MCP** é mais desacoplado.

---

## 6. MCP (Model Context Protocol)

`[DADO]` O opencode suporta configuração declarativa de servidores MCP em `opencode.json(c)` sob a chave **`mcp.servers`** [`packages/schema/src/config.ts:89-91`, `packages/schema/src/config/mcp.ts:19-22`].

`[DADO]` Formato exato do schema [`packages/schema/src/mcp.ts:7-75`]:
```jsonc
{
  "mcp": {
    "timeout": { "startup": 10000, "catalog": 10000, "execution": 30000 },
    "servers": {
      "omnimind": {
        "type": "local", // ou "remote"
        "command": ["python3", "/path/to/omnimind_mcp.py"],
        "cwd": "/content/omni_worker",
        "environment": { "OMNI_API_URL": "http://127.0.0.1:8081" },
        "codemode": true, // default true
        "protocol": "auto", // "legacy" | "auto" | "2026-07-28"
        "pool": false
      }
      // Exemplo remote:
      // "omnimind-http": {
      //   "type": "remote",
      //   "url": "http://127.0.0.1:8081/mcp",
      //   "headers": { "Authorization": "Bearer ..." },
      //   "oauth": false
      // }
    }
  }
}
```
`[DADO]` Também é possível registrar servidores MCP programaticamente via `ctx.mcp.transform` em server plugins [`packages/plugin/src/effect/mcp.ts`, `packages/plugin/src/effect/README.md:56`].

---

## Tabela Resumo: Hook / Evento → Métricas & Dados

| Hook / Evento | Origem | Texto / Payload | Tokens | Timing / Latência | Modelo / Custo |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `session` hook `"prompt"` | Server Plugin | Prompt do usuário (mutável antes da fila) | Não | Não | Não |
| `session` hook `"context"` | Server Plugin | `system[]`, `messages[]`, `tools{}`, `options` (mutáveis) | Não | Não | `model` (`Model.Ref`), `agent` |
| `session` hook `"model.request"` | Server Plugin | `baseURL`, `headers` (mutáveis) | Não | Não | `model`, `agent`, `kind` |
| `session` hook `"http.request"` | Server Plugin | Web `Request` completo (mutável) | Não | Timestamp manual | `model`, `agent`, `kind` |
| `session` hook `"http.response"` | Server Plugin | Web `Response` (body/SSE stream) | Se extraído do SSE | Timestamp manual | `model`, `agent`, `kind` |
| `tool` hook `"execute.before"` | Server Plugin | `tool`, `input` (mutável), pode abortar (`Tool.Error`) | Não | Timestamp manual | `sessionID`, `agent`, `messageID` |
| `tool` hook `"execute.after"` | Server Plugin | `tool`, `input`, `result` ou `error` | Não | Timestamp manual | `sessionID`, `agent`, `messageID` |
| SSE `session.step.started` | `/api/event` & `ctx.event` | `assistantMessageID`, `agent` | Não | `started` (epoch ms) | `model` (`Model.Ref`) |
| SSE `session.step.first-token` | `/api/event` & `ctx.event` | `assistantMessageID` | Não | `event.created` (TTFT) | Não (correlacionar por ID) |
| SSE `session.step.streamed` | `/api/event` & `ctx.event` | `assistantMessageID` | Não | `event.created` (fim stream) | Não (correlacionar por ID) |
| SSE `session.step.ended` | `/api/event` & `ctx.event` | `assistantMessageID`, `finish` | `input`, `output`, `reasoning`, `cache.{read,write}` | `event.created` | `cost` (`Money.USD`) |
| SSE `session.text.delta` / `ended` | `/api/event` & `ctx.event` | `delta` / `text` completo | Não | `event.created` | Não |
| SSE `session.usage.updated` | `/api/event` & `ctx.event` | `sessionID` | `TokenUsage.Info` | `event.created` | `cost` |

---

## Recomendações de Arquitetura (Omni_Neuro_System_Gemma)

1. **(a) Provider → Brains (`:8098` e `:8099`) `[INTERPRETAÇÃO]`:**
   - Para uso imediato sem alterar código-fonte do opencode, declarar em `opencode.jsonc` sob `providers` (plural) duas entradas (`omnimind-analyst` em `http://127.0.0.1:8098/v1` e `omnimind-executor` em `http://127.0.0.1:8099/v1`) com `package: "@opencode/ai/providers/openai-compatible"`, `settings: { baseURL, apiKey: false }`, e declarar os modelos manualmente em `models`.
   - No fork **Omni_Neuro_System_Gemma**, criar um built-in `createLocalProviderPlugin` (nos moldes de `packages/core/src/plugin/provider/vllm.ts`) que consulte `/health` + `/v1/models` + `/erika/*` em `:8098`/`:8099` automaticamente.

2. **(b) Tool `omni_remember` `[INTERPRETAÇÃO]`:**
   - Se o objetivo for um pacote unificado de ferramentas OmniMind (`remember`, `soul_state`, `brain_chat`), expor um **MCP server** local (`stdio` ou HTTP em `:8081/mcp`) configurado via `mcp.servers` em `opencode.jsonc` — zero acoplamento ao fork e reutilizável por outros agentes.
   - Se for apenas `omni_remember` in-process com baixa latência e acesso direto ao contexto de sessão (`sessionID`/`agent`), registrar via `ctx.tool.transform` em um **server plugin** em `~/.config/opencode/plugins/omnimind/server.ts`.

3. **(c) Extração MPS / Métricas por Resposta `[DERIVADO]`:**
   - **Caminho mais limpo:** Consumir `GET /api/event` (ou `ctx.event.subscribe({ types: ["session.step.started", "session.step.first-token", "session.step.streamed", "session.step.ended"] })` no server plugin) e calcular TTFT, duração de geração, `tokens.output / duração_stream` (TPS) e custo por `assistantMessageID`, sem precisar parsear chunks SSE manualmente.
   - **Alternativa para telemetria `/erika/*`:** Se precisar correlacionar métricas proprietárias de headers HTTP ou payloads custom retornados pelo `:8098`/`:8099`, usar o hook `session` `"http.response"` (`packages/core/src/session/model-request.ts:392`).

4. **(d) Painel Científico no TUI `[INTERPRETAÇÃO]`:**
   - Criar um diretório de plugin TUI em `~/.config/opencode/plugins/omnimind-hud/` com `package.json` (`exports: { "./tui": "./tui.tsx" }`).
   - Usar `ctx.ui.slot({ append: "sidebar.content", ... })` para um HUD compacto ao vivo (afetividade/dodecaedro via `fetch`/`EventSource` em `127.0.0.1:8081/soul/stream`) **e** `ctx.ui.panel.open("omnimind-lab", { presentation: "panel" | "fullscreen" })` + `ctx.keymap.layer(...)` (comando `/hud` ou keybind) para o painel científico expandido, usando SolidJS JSX + `DiagramCanvas` / caracteres Unicode.

---

## Riscos e Superfícies Experimentais / Instáveis `[LIMITE]`

- **V1 vs V2 (armadilha de documentação antiga):** `message.part.updated`, `provider` (singular), `tui/*.ts` (arquivo único) e `api.command.register / api.route.register / api.slots / api.state` são **V1/obsoletos**. A v2.4.3 usa `providers`, `session.step.*` / `session.text.*`, `plugins/<dir>/` e `ctx.keymap / ctx.ui.router / ctx.ui.panel / ctx.ui.slot / ctx.storage`.
- **Hooks marcados como `Experimental`:** `session` hooks `experimental.model.resolve`, `experimental.idle`, `experimental.ws.*`, e `push` domain podem mudar assinatura sem garantia de compatibilidade entre versões (`packages/plugin/src/effect/session.ts:75,112,200`).
- **`http.response` em streaming:** Em `packages/core/src/session/model-request.ts:392-400`, o hook recebe `new Response(ReadableStream, ...)` — se um plugin ler `after.response.body` sem clonar (`response.clone()`), consumirá o stream e quebrará o parser SSE do opencode.
- **Buffer do SSE `/api/event`:** `SubscriberCapacity = 4_096` com `Queue.dropping` e falha do stream em overflow (`packages/server/src/event-feed.ts:8,66-70,101`). Consumidores lentos precisam tratar reconexão.
- **Endpoints `/api/experimental/*` e feature flags:** Todos os flags em `packages/schema/src/config/flag.ts` (ex.: `full_codemode`, `artifacts`, `opencode_api`) têm comportamento dependente de build (`local/dev` vs `release`) e podem ser removidos ou alterados sem aliases.
