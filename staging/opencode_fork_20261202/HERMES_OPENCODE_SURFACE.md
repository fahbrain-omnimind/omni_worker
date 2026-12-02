# HERMES_OPENCODE_SURFACE.md

**Origem:** BRIEF_HERMES.md (`/content/omni_worker/staging/opencode_fork_20261202/BRIEF_HERMES.md`)
**Escopo:** LEITURA/ESTUDO do fork `anomalyco/opencode` (MIT, v2.4.3, source `/content/opencode-src`) para o rebranding **Omni_Neuro_System_Gemma** — entregável é este relatório, **sem modificação de código**.
**Idioma:** português (relatório) | **Evidência:** caminhos `[path:line]` citam o source tree `/content/opencode-src` (ver nota de caminho, seção 0.1).

---

## 0. Metodologia

- Somente leitura de arquivos do source tree, buscas `grep`, leitura de esquemas (Effect Schema), handlers HTTP e documentação de parity (`packages/cli-rs/docs/*.md`).
- **Verificações cruzadas:** cada resposta foi corroborada por pelo menos dois artefactos (ex.: handler HTTP + schema + documento de parity).
- **Tudo o que não virou citação explícita é deduzido diretamente do código citado.**

### 0.1 Nota de caminhos

- O source tree acessível e lido é `/content/opencode-src` (a partir daqui veio toda a evidência acima e na prática esse é o repositório `anomalyco/opencode` — o `/content/omni_worker` é a pasta de staging/entrega, que contém `BRIEF_HERMES.md` e o arquivo de saída).
- As linhas citadas são do source tree `/content/opencode-src`.

---

## 1. Providers — declaração custom OpenAI-compatible, listagem de models, headers, streaming

### 1.1 Como declarar um provider custom OpenAI-compatible

Configuração no `opencode.json` (JSONC; schema `Config.Info` em `[schema/src/config.ts:26-121]`):

```jsonc
{
  "providers": {
    "my-omni": {
      "package": "@opencode/ai/providers/openai-compatible",
      "settings": {
        "baseURL": "http://127.0.0.1:8098/v1",   // analyst
        "apiKey": "***"                          // opcional (false para omitir)
      }
    }
  }
}
```

Evidência:
- `providers` é `Schema.Record(Schema.String, ConfigProvider.Info)` → `[schema/src/config.ts:119]`.
- A entrada do provider (`ConfigProvider.Info`) tem `canonical`, `name`, `env`, `package`, `compatibility` e overlays `settings`/`headers`/`body` → `[schema/src/config/provider.ts:113-122]` e `[schema/src/config/provider.ts:22-32]`.
- O provider v2 (`@opencode/ai/providers/openai-compatible`) é a porta padrão para endpoints compatíveis: `configure()` monta o endpoint `{ baseURL }` e auth Bearer (`apiKey` opcional, `false` para não enviar) → `[ai/src/providers/openai-compatible.ts:19,37-47]`; o protocolo repete o endpoint em `/chat/completions` → `[ai/src/protocols/openai-compatible-chat.ts:14-20]`.

### 1.2 Como os models são listados/registrados — `/v1/models` **não é chamado** pelo servidor

- Server-side: `model.list` → `Model.Service.available(ctx.query.types)` que lê o catálogo de **configuração de providers/models**, não de uma chamada HTTP → `[server/src/handlers/model.ts:11-16]`; `[core/src/model.ts:90]`.
- Os models são declarados **manualmente**, dentro da entrada do provider:

```jsonc
"providers": {
  "my-omni": {
    "package": "@opencode/ai/providers/openai-compatible",
    "models": {
      "gpt-oss:default": { "name": "GPT-OSS 20B", "settings": { "baseURL": "http://127.0.0.1:8098/v1" } }
    }
  }
}
```

Evidência: `Info.models: Schema.Record(Schema.String, ModelConfig)` → `[schema/src/config/provider.ts:121]`; `ModelConfig` (id/type/family/name/releaseDate/compatibility/package, `variants`, `cost`, `disabled`, `limit`, overlays `settings`/`headers`/`body`) → `[schema/src/config/provider.ts:75-111]`.
- O opencode **não expõe `/v1/models`** como endpoint do servidor. O servidor expõe `/api/*` e `/openapi.json` → `[server/src/routes.ts:247]`; o protocolo `openai-compatible-chat` não faz descoberta de `/v1/models` (nenhum `fetch`/`GET models` no protocol `ai/src/protocols/openai-chat.ts`).
- Se o modelo for uma variant de outro provider, use a chave `provider#model` (ou `provider/model#variant`, se houver variant) → `Selection` de `packages/schema/src/config/model.ts:8-37` (parse `providerID#model` e `provider/model#variant`).

### 1.3 Headers custom (auth)

Duas camadas, ambas suportadas:

1. **No provider/model config:** `settings.headers` (`Record<string,string>`) e `settings.body` — overrides por modelo, herdados do provider → `[schema/src/config/provider.ts:22-32,85-95]`.
2. **No plugin (hook `session.http.request`/`http.response`):** o plugin pode ler/alterar `Request` e `Response` completos, incluindo headers e corpo (útil para injetar auth dinâmico) → `[plugin/src/effect/session.ts:93-108]`.

### 1.4 Streaming SSE com provider genérico

- O fluxo é o do protocolo `OpenAIChat` (AI SDK: `streamText`/SSE) reutilizado pelo `OpenAICompatibleChat` → `[ai/src/protocols/openai-compatible-chat.ts:14-20]`; os modelos usam `configure()` que coloca `baseURL` no endpoint e tenta o streaming via o protocolo → `[ai/src/providers/openai-compatible.ts:37-47]`.
- Requisito: o backend (os brains `127.0.0.1:8098/:8099`) deve responder `Content-Type: text/event-stream` nos `/chat/completions` e seguir o formato SSE do OpenAI. **Não verificamos o comportamento SSE do brain** — é o único requisito de integração a confirmar com o runtime do brain (ver seção 8c).

---

## 2. Hooks de plugins server — lista completa e assinaturas

Toda a infraestrutura: `PluginHooks.Service` (register/trigger/has) → `[core/src/plugin/hooks.ts:45-109]`; o contexto do plugin server é montado no `PluginHost` → `[core/src/plugin/host.ts:57-109]` (line 81: `hooks = yield* PluginHooks.Service`).

### 2.1 Domínios disponíveis para plugins (`packages/plugin/`, `packages/core/src/plugin/`)

| Domínio | Interface | Hooks (nomes exatos) | Arquivo |
|---|---|---|---|
| `session` | `SessionHooks` (line 207-223) | `fork`, `prompt`, `context`, `compaction`, `generate`, `title`, `experimental.model.resolve`, `model.request` (baseURL/headers), `http.request`, `http.response`, `experimental.ws.handshake|send|receive`, `retry`, `experimental.idle` | `[plugin/src/effect/session.ts:207-223]` |
| `tool` | `ToolHooks` + `ToolEditor` | `execute.before` (input), `execute.after` (completed/result ou error) — **só execute.before pode falhar** | `[plugin/src/effect/tool.ts:25-61,8-23]` |
| `aisdk` | `AISDKHooks` | `sdk`, `language` | `[plugin/src/effect/aisdk.ts:5-22]` |
| `model` | `ModelEditor` + `ModelDomain` | `transform` (list/get/update/remove/default), `reload` | `[plugin/src/effect/model.ts:7-28]` |
| `provider` | `ProviderEditor` + `ProviderDomain` | `transform` (list/get/add/update/remove), `reload` | `[plugin/src/effect/provider.ts:8-33]` |
| `command` | `CommandEditor` | `transform` (add), `reload` | `[plugin/src/effect/command.ts:8-27]` |
| `event` | `EventDomain` | `subscribe(types?)` → stream de eventos | `[plugin/src/effect/event.ts:6-10]` |
| `mcp` | `MCPEditor` + `MCPDomain` | `transform` (list/get/set/update/remove), `reload` | `[plugin/src/effect/mcp.ts:6-17]` |
| `permission` | `PermissionHooks` | `evaluate`, `assert` | `[plugin/src/effect/permission.ts:21-33]` |
| `push` | `PushHooks` + `ExperimentalPushDomain` | `send`, `experimental.push.send`, `clear` | `[plugin/src/effect/push.ts:33-56]` |
| `shell` | `ShellHooks` | `create.before` | `[plugin/src/effect/shell.ts:11-17]` |
| `agent` | `AgentEditor` | `list/get/default/update/remove`, `transform` | `[plugin/src/effect/agent.ts:6-17]` |
| `mcp` | `MCPEditor` | (mesmo do mcp acima) | `[plugin/src/effect/mcp.ts:6-17]` |
| `integration`, `reference`, `rpc`, `skill`, `storage`, `vcs`, `websearch`, `worktree` | `Transform<Editor>` + `*Api` | cada um expõe as *editor* e *api* de sua área; o `rpc` registra handlers de método com `register(definition, handlers)` | `[plugin/src/effect/rpc.ts:24-29]` etc. |

Camada de contexto (página 1 de 1, `packages/plugin/src/effect/plugin.ts:28-65`): `app`, `location`, `options`, `agent`, `aisdk`, `command`, `credential`, `event`, `integration`, `mcp`, `model`, `permission`, `plugin`, `provider`, `reference`, `rpc`, `session`, `shell`, `skill`, `storage`, `tool`, `vcs`, `websearch`, `worktree`, `generate` (deprecated).

### 2.2 O que cada hook intercepta (relacionado ao brief)

- **Prompt assembly:** `session.prompt` (o `PromptInput.Prompt` já montado; editável), `session.context` (system/messages/options do contexto). → `[plugin/src/effect/session.ts:207-223]`.
- **Mensagem de usuário antes do modelo:** o `session.prompt` contém o `messages` reais; `session.model.request` entrega `baseURL` e `headers` por requisição (overrides do modelo selecionado).
- **Resposta do modelo (métricas/tokens/tempo):** `session.http.response` recebe a `Response` bruta (status, headers, body — opcional de extrair `usage` do corpo), e a camada AI SDK entrega `aisdk.language`/`sdk` (modelo, opções); o `model.request` entrega `baseURL`/`headers` do provider.
- **Tool calls:** `tool.execute.before` (antes de rodar, pode falhar → `Tool.Error`) e `tool.execute.after` (resultado ou erro) → `[plugin/src/effect/tool.ts:25-61]`.
- **Eventos de sessão:** `session.*` (durais e ephemerais, ver seção 3); o plugin lê o bus via `context.event.subscribe(types)` (domain `event`) → `[plugin/src/effect/event.ts:6-10]`.

### 2.3 Código do plugin

```ts
// packages/plugin/src/effect/plugin.ts:67-70 — shape básico
export interface Plugin<R = Scope.Scope> {
  readonly id: string
  readonly effect: (context: Context) => Effect.Effect<void, never, R>
}

// packages/plugin/src/effect/plugin.ts:72-74 — helper
export function define<R = Scope.Scope>(plugin: Plugin<R>) { return plugin }
```

Plugin server (em TS/JS, sem build) initia o `effect` com o `Context` exposto acima.

---

## 3. Event stream (`/api/event`)

### 3.1 Endpoint

`GET /api/event?types=...` → `EventHandler` (`[server/src/handlers/event.ts:8-43]`) → `EventFeed.subscribe(types)` (`[server/src/event-feed.ts:47-142]`):
- Frame inicial `server.connected` com o `id` do stream;
- Cada evento: `data: {JSON}\n\n` (`[event-feed.ts:43-45]`);
- Heartbeat a cada 15s (`[event.ts:28]`);
- `Content-Type: text/event-stream`, `Cache-Control: no-cache, no-transform`, `X-Accel-Buffering: no`.
- Filtramento: `types` restringe aos tipos permitidos; sem `types`, stream dos **eventos públicos** (manifesto `Server` + `rpc.*`) → `[core/src/plugin/host.ts:55-56,276-292]`.

### 3.2 Tipos emitidos (manifesto `Server`, `[schema/src/event-manifest.ts:76-90]`)
- **Durais (replayáveis):** `session.created`, `session.model.selected`, `session.step.started/first-token/streamed/ended`, `session.text.ended`, `session.reasoning.*`, `session.tool.called/success/failed/input.started/delta/ended`, `session.usage.recorded`, `session.message.content.updated`, `session.compaction.*`, `session.retry.scheduled`, etc. → `[schema/src/session-event.ts:665-738]`.
- **Ephemerais (somente em tempo real):** `session.text.delta`, `session.reasoning.delta`, `session.tool.input.delta`, `session.tool.progress`, `session.compaction.delta`, `session.usage.updated`, `session.status`, `session.idle`, `session.error` → `[schema/src/session-event.ts:172-180,420-429,536-543,610-617,726-728]`.

### 3.3 Reconstruir "cada resposta do modelo com tokens/custo/tempo/modelo"

Sim — por par de eventos, sem depender de `message.part.updated` (veja abaixo):
- `session.model.selected` (`[schema/src/session-event.ts:71-80]`) → modelo/provider da requisição.
- `session.step.started`, `session.step.first-token` (`[schema/src/session-event.ts:349-358]`), `session.step.streamed` (`[schema/src/session-event.ts:361-369]`) → latência por token (tempo de início, tempo do primeiro token, próximo chunk).
- `session.step.ended` (`[schema/src/session-event.ts:371-385]`) → `cost` (Money.USD), `tokens` (input/output/reasoning/cache), `finish`, `native` → métricas por resposta.
- `session.text.ended` (`[schema/src/session-event.ts:431-443]`) → texto completo; `session.text.delta` (`[schema/src/session-event.ts:420-429]`) → deltas ao vivo para ultrapassar.
- `session.usage.recorded` (`[schema/src/session-event.ts:160-170]`) → custo/tokens agregados por source (`title|compaction|generate`).
- `session.message.updated`/`message.part.updated` (nomes **v1**, herdados em `[schema/src/v1/session.ts:587-621]`) — não fazem parte do manifesto atual; no código atual o event correspondente de "conteúdo do modelo" é `session.message.content.updated` (`[schema/src/session-event.ts:148-158]`) e `session.text.ended`.

### 3.4 Existe webhook/plugin event para `message.part.updated`?

- **Sim, mas só como `message.part.delta` (v1) / `session.text.delta` (v2, ephemerais).** O `message.part.updated` do código atual está apenas nos events v1 (`[schema/src/v1/session.ts:603-611]`) — **não está no manifesto publicado** do `/api/event`.
- No plugin, o canal é `context.event.subscribe({ types: ["session.text.delta", ...] })` (domain `event` → `[plugin/src/effect/event.ts:6-10]`), mais o `session.text.delta` (delta ao vivo) e `session.step.*` (fim de resposta com métricas).

---

## 4. TUI plugins — carregamento, API, build, restrições, canvas, HTTP

### 4.1 Carregamento

Ordem de descoberta (docs: `[cli-rs/docs/plugins.md:485-500]`):
1. Diretórios `plugins/`: global `~/.config/opencode/plugins` (ou `$OPENCODE_CONFIG_DIR/plugins`) e projetos `.opencode/plugins` (do `.git/.hg` mais próximo até o cwd) → `[tui/src/plugin/discovery.ts:8-22]`.
2. Partes TUI dos plugins ativos do servidor (`GET /api/plugin` com `features.tui`).
3. Entradas `plugins` do `cli.json` global (string ou `{ package, options }`).

Configuração: **`tui.json`** no diretório de config (schema `$schema: https://opencode.ai/tui.json`; usado em testes `config/opencode/tui.json` → `[cli-rs/crates/local/tests/all/config_interop.rs:505]`), com:

```jsonc
{
  "$schema": "https://opencode.ai/tui.json",
  "plugins": ["omni-mind-panel", "my-local-plugin"],
  "plugins": [
    { "package": "./plugins/omni-mind-panel", "options": { "apiBase": "http://127.0.0.1:8081" } },
    "./plugins/anoutro"   // caminho local absoluto/relativo
  ]
}
```

Esquema TUI: `[tui/src/config/index.tsx:48-82]` (`Plugin = string | { package, options }`, `plugins: Array`).

### 4.2 Módulo do plugin e carregamento

- Shape: `Plugin.Definition = { id: string, setup(context) }` → `[plugin/src/tui/plugin.ts:7-10]`.
- Carregamento: o JS host é **um processo Bun** que executa os plugins TS diretamente (sem build separado) → `[cli-rs/docs/plugins.md:513]`; o TUI usa `bun` como runtime (`bun test`, `bun check` em `[tui/package.json:9-11]`; `"type":"module"` `[tui/package.json:6]`).
- Hot-reload: o TUI watcha os diretórios `plugins` e recarrega **100ms após o último mudança**; se o reload falhar, a versão em execução permanece e o `/plugins` mostra o erro → `[cli-rs/docs/plugins.md:557-560]`; `[tui/src/plugin/context.tsx:252-263]`.
- Plugins de projeto exigem **aprovação** no `/plugins` (`plugin-approvals.json`); globais não precisam → `[cli-rs/docs/plugins.md:533-553]`.
- Reiniciação do TUI necessária para mudanças estruturais (não é HMR puro; `reconcile` reinicia apenas os plugins alterados).

### 4.3 API do plugin TUI (context informado a `setup(context)`)

Veem-se em `[tui/src/plugin/api.tsx:170-332]`:
- `context.options`, `context.app` ({version, channel}), `context.renderer`, `context.client` (client OpenCode REST da conexão do TUI), `context.data` (sessão), `context.theme`, `context.app`;
- `context.markdown.registerCodeBlockRenderer(language, render)`;
- `context.keymap.layer(factory)`, `dispatch`, `commands`, `shortcuts`;
- `context.storage.store(key, opts)` / `memory(key, opts)`;
- `context.ui.dialog` (show/alert/confirm/prompt/select), `toast`, `format.path`, `router` (register/navigate/current — páginas por `render`), `panel` (open/close/current), `tabs`, `model` (current/variant), `slot(claim)` (registro de slots).
- **Não existem** `api.command.register`/`api.route.register` como no breve: comandos slash são registrados via `context.ui.router.register` (página/plugin) + `context.keymap.layer` (commands), e tools via `context.tool` (sempre no plugin server, não no TUI). A base do breve sobre "TUI plugins em `~/.config/opencode/tui/`" está **incorreta quanto ao diretório** — o plugin roda em `plugins/` do diretório de config (`~/.config/opencode/plugins/`), com `tui.json` como arquivo de config.

### 4.4 JSX / canvas

- **JSX é suportado e usado no código-base** (ex.: `[tui/src/feature-plugins/system/stats.tsx:61-137]` e `[tui/src/plugin/builtins.ts:1-13]`). Não há restrição de JSX.
- **Sem canvas gráfico (GPU).** OpenTUI é UI de terminal: o desenho é só boxes/text (o `StatsPoster` desenha números grandes com textos e um calendário com boxes) → `[tui/src/feature-plugins/system/stats.tsx:12-28,61-137]`.
- **HTTP para :8081:** sim — o plugin roda no processo do TUI (Bun/Node), tem `fetch` global e `context.client` (OpenCode REST). `fetch("http://127.0.0.1:8081/soul/state")` funciona (mesma máquina, localhost). Se precisar de um canal mais rígido, expõe os endpoints do OmniMind como *tools* via plugin (seção 5) e maneje a renderização do painel no TUI com `box`/`text` ou abre uma *page* via `context.ui.router.register`.

---

## 5. Custom tools — o `omni_remember`

### 5.1 Caminho mais simples: plugin `tool` (recomendado para este caso)

- Registrar: `context.tool.transform(editor => editor.add(Tool.Info<Input, Output>))` com schemas JSON-Schema (`input`/`output`) → `[plugin/src/effect/tool.ts:8-23]`.
- Interceptar/validar: `tool.execute.before` (input, pode falhar com `Tool.Error`) e `tool.execute.after` (resultadro/erro) → `[plugin/src/effect/tool.ts:25-61]`.
- O modelo vê a tool pelo provider (IA SDK) e a chama; o plugin faz `fetch("http://127.0.0.1:8081/soul/state")` e/ou `/brain/motor` dentro do processo do servidor e devolve JSON.
- Vantagem: um processo, sem servidor MCP extra; autocontém a lógica de chamadas ao OmniMind.

### 5.2 Caminho MCP

- Suporte nativo: `mcp.servers.<name>` no `opencode.json` → `[schema/src/config/mcp.ts:19-22]`.
- Formato (validado): `ServerConfig = LocalConfig | RemoteConfig` → `[schema/src/mcp.ts:74-75]`; campos:
  - local: `{ type: "local", command: string[], cwd?, environment?, disabled?, codemode?, timeout?, protocol?, pool? }` → `[schema/src/mcp.ts:26-43]`;
  - remote: `{ type: "remote", url, headers?, oauth?, disabled?, codemode?, timeout?, protocol?, pool? }` → `[schema/src/mcp.ts:57-72]`.
- Handler REST: `server.mcp.list/add/remove/connect/disconnect/resource.catalog`, `clientToken`, `client` (WebSocket) → `[server/src/handlers/mcp.ts:19-160]`.
- **Cuidado:** o opencode consuma protocolos MCP (stdio ou HTTP). Os endpoints `/soul/*` do OmniMind **não são MCP nativos** — expor os três como MCP exige um *bridge* (servidor MCP local que chama o OmniMind). Para `omni_remember` (retorna digest), o plugin `tool` é mais limpo; use MCP só se for expor muitos recursos/rotas de forma padronizada.

---

## 6. Tabela — o que cada hook/evento entrega

| Hook/evento | O que ele entrega |
|---|---|
| `session.prompt` | Prompt já montado (system + messages) — interceptável antes de enviar ao modelo |
| `session.model.request` | `baseURL`/`headers` por modelo (overrides) |
| `session.http.request` / `http.response` | `Request`/`Response` brutas (headers, status, corpo — extrair `usage` se o brain colocar) |
| `aisdk.language` / `aisdk.sdk` | Modelo/language aberto no AI SDK (opções, headers, `sdk`) |
| `session.step.started` | Momento de dispatch da requisição (milisegundos) |
| `session.step.first-token` | Momento do primeiro token (latência de output) |
| `session.step.streamed` | Fronteira de corpo da resposta |
| `session.step.ended` | **tokens, cost, finish, native** (dados MPS por resposta) |
| `session.text.delta` (ephemeral) | Texto streamado ao vivo |
| `session.text.ended` | Texto completo do modelo |
| `session.reasoning.*`, `session.tool.*` | Razão do modelo e cada tool call (input/result/erro) |
| `session.usage.recorded` | Custo/tokens agregados por source |
| `session.model.selected` | Provider + modelo da requisição |
| `session.status` / `session.diff` / `session.tool.progress` | UI ao vivo (idle/retry/busy), diffs de arquivos, progresso de tool |

---

## 7. Recomendações de arquitetura

### (a) Provider → brains
- Entranhar `providers.my-omni` (v2 `openai-compatible`) com `settings.baseURL` apontando para `127.0.0.1:8098` (analyst) e `:8099` (executor), `apiKey` conforme o brain, e declare os models em `providers.my-omni.models` com `settings.baseURL` por modelo (override por modelo). Catálogo vem do config, não de `/v1/models` → `[server/src/handlers/model.ts:11-16]`; `[ai/src/providers/openai-compatible.ts:37-47]`.
- Verificar com o brain que `POST /v1/chat/completions` responde `text/event-stream` (detalhe de integração, não verificável aqui).

### (b) Tool `omni_remember`
- Plugin server `tool` (`ToolEditor.add` + `execute.before/after`) chamando `fetch("http://127.0.0.1:8081/soul/state")` (digest de tokens/timing/atividades) e `fetch("http://127.0.0.1:8081/brain/motor")`; devolve JSON sintetizado. Mais simples que MCP para um único endpoint de serviço.
- Se o horizonte for maior (múltiplos recursos/rotas do OmniMind), implementar um **bridge MCP local** (`mcp.servers.omni: { type: "local", command: [..., "bridge.js"] }`) — mas mantenha o `omni_remember` como tool primeiro.

### (c) Extração MPS por resposta
- Subscrever `/api/event` do opencode (no TUI plugin: `context.event.subscribe` ou via server REST `client.event`) e agregar `session.step.{started,first-token,streamed,ended}` (latência + tokens + cost + finish), `session.text.delta` (progresso ao vivo) e `session.model.selected` (modelo). Persistir no próprio state do opencode/DB ou no OmniMind — o canal é robusto (durais para replay, ephemerais para live).

### (d) Painel científico no TUI
- TUI plugin `Plugin.Definition { id, setup(context) }` (olhar `packages/tui/src/feature-plugins/system/stats.tsx:182-217`), renderizando com boxes/text (não canvas), consumindo os dados do MPS via `context.event.subscribe` (bus do opencode) ou `context.client` (`/api/event`), abrindo uma *page* com `context.ui.router.register` e *slots* com `context.ui.slot`.
- Como limite do TUI: terminal-only; gráficos reais só se renderizados como arte ASCII/grid (próximo ao `StatsPoster`).

---

## 8. Riscos e o que é experimental/instável

1. **SSE do brain (analyst/executor):** não verificamos se os endpoints retornam `text/event-stream` — o streaming depende disso. Confirmar com uma requisição `curl` no runtime.
2. **Nomes de eventos:** os nomes `message.part.updated`, `session.msg.text.delta`, etc. citados no brief são **v1/legados** (`[schema/src/v1/session.ts]`); o manifesto atual é `session.*` (`[schema/src/session-event.ts]`). O `/api/event` emite a versão atual.
3. **MCP **não** conversa em REST:** apenas via bridge MCP; `mcp` config é apenas `mcp.servers.<name>`, não um *proxy* genérico de REST.
4. **`api.command.register` / `api.route.register` do brief:** **não existem** no TUI atual — o registro de comandos é via `keymap.layer`/`router.register`; o breve referia-se a um contrato anterior.
5. **Aprovação de plugins de projeto:** `.opencode/plugins` precisam ser aprovados manualmente (`[cli-rs/docs/plugins.md:533-553]`) — duplo-check na implantação.
6. **JS host:** os plugins TS são carregados por um Bun separado, allows-only environment e sem acesso ao projeto — dependências do plugin devem vir de `node_modules` do host (não do projeto) → `[cli-rs/docs/plugins.md:513-531]`.
7. **TUI plugins runno no mesmo processo do TUI:** um plugin que travou poderia correr o TUI (sem guarda de crash no momento) → `[cli-rs/docs/plugins.md:577-578]`.
8. **TUI config V1:** `tui.json` é a config de nível TUI; `cli.json` mantém `plugins` (server-side fold-in) e `providers`/`models` (pela camada `Config.Service`) → `[core/src/config.ts]`, `[core/src/config/normalize.ts:180-208]`.

---

*Relatório gerado para Omni_Neuro_System_Gemma; leitura somente. Paths e linhas referem-se ao source tree `/content/opencode-src`.*
