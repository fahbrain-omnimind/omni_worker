# BRIEF HERMES — Mapa de providers/plugins/TUI/eventos do opencode (fork Omni_Neuro_System_Gemma)

## Contexto

Estamos estudando forkar `anomalyco/opencode` (MIT, v2.4.3, source em `/content/opencode-src`, monorepo Bun/TypeScript+Effect) para rebatizar como **Omni_Neuro_System_Gemma** e adaptar à malha OmniMind VM. Sua tarefa é **SOMENTE LEITURA/ESTUDO** — produza um relatório técnico preciso, não modifique código.

Já sabemos (verificado):
- Servidor HTTP em `/api/*` com OpenAPI (`/openapi.json`), auth basic `opencode:<senha>` em `~/.config/opencode/service.json`
- `GET /api/event` SSE stream, sessions/messages/agents/models/permissions/MCP
- `/api/experimental/*` — persistent-pty, artifacts, automation, generate, fs watch/write, session export
- TUI plugins: `.ts` em `~/.config/opencode/tui/` (NÃO `plugin/`), `api.command.register`, `api.route.register` (full-screen), `api.slots`, `api.state` — ver `packages/tui/`, `packages/plugin/`
- Config `opencode.json(c)`: `providers`/`provider` com `package:"@opencode/ai/providers/openai-compatible"` + `settings.baseURL`
- Nossos brains: `http://127.0.0.1:8098` (analyst gemma-4-12B) e `:8099` (executor gemma-4-E4B), ambos OpenAI-compatible `/v1/chat/completions` + `/health` + `/erika/*` telemetria
- API OmniMind :8081 com `/soul/state`, `/soul/dodeca`, `/soul/stream` (SSE), `/brain/motor`, `/brain/activations`, `/brain/affect`

## Perguntas a responder (com paths + linhas de código como evidência)

1. **Providers**: como um provider OpenAI-compatible custom é declarado em config (schema exato em `packages/schema/src/config/` ou similar)? Como models são listados/registrados? O endpoint `/v1/models` é chamado ou models são declarados manualmente? Suporta headers custom (auth)? Streaming SSE funciona com provider genérico?
2. **Plugin hooks (server)**: lista COMPLETA dos hooks disponíveis para server plugins (`packages/plugin/`, `packages/core/src/plugin/`) — especialmente os que interceptam: prompt assembly, mensagem do usuário antes do modelo, resposta do modelo (para extrair métricas/tokens/tempo), tool calls, eventos de sessão. Nomes exatos + assinaturas.
3. **Event stream**: quais eventos o `/api/event` emite (tipos)? Dá para reconstruir "cada resposta do modelo com tokens/custo/tempo/modelo" a partir dele? Existe webhook/plugin event para `message.part.updated`?
4. **TUI plugins**: mecanismo exato de carregamento (`tui.json`? diretório?), API surface (`api.command/route/slots/state`), como um plugin TS local é buildado/carregado (bun? sem build?), restrições (sem JSX?). Um plugin pode fazer fetch HTTP para :8081? Pode desenhar canvas/gráficos (opentui)?
5. **Custom tools**: como definir uma tool custom que o modelo pode chamar (plugin `tool` hook? MCP server é mais simples?) — queremos uma tool `omni_remember` que retorna o digest `/soul/state`+`/brain/motor`.
6. **MCP**: o opencode suporta MCP servers config — seria o caminho mais limpo para expor OmniMind como tools (remember, soul_state, brain_chat)? Verificar formato config.

## Entregável

`/content/omni_worker/staging/opencode_fork_20261202/HERMES_OPENCODE_SURFACE.md` com:
- Resposta numerada às 6 perguntas, cada claim com `[path:line]` evidência
- Tabela: hook/evento → o que nos dá (tokens? texto? timing?)
- Recomendação: caminho mais limpo para (a) provider→brains, (b) tool omni_remember, (c) extração MPS por resposta, (d) painel científico no TUI
- Riscos e o que é experimental/instável

Seja exaustivo — outro agente vai implementar em cima do seu mapa.
