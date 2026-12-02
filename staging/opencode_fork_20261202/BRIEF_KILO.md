# BRIEF KILO — Mapa do pipeline de prompt/sessão do opencode (fork Omni_Neuro_System_Gemma)

## Contexto

Estamos estudando forkar `anomalyco/opencode` (MIT, v2.4.3, source em `/content/opencode-src`, monorepo Bun/TypeScript+Effect) para rebatizar como **Omni_Neuro_System_Gemma** e adaptar à malha OmniMind VM. Sua tarefa é **SOMENTE LEITURA/ESTUDO** — produza um relatório técnico preciso, não modifique código.

Já sabemos (verificado):
- `packages/core/src/instructions/builtins.ts` — instruções built-in composáveis (`core/date`, `core/environment`) via `Instructions.make({key, codec, read, render:{initial,changed,removed}})` com semântica delta (só re-renderiza quando o valor muda)
- `packages/core/src/instructions/index.ts` — framework `Instructions` (Source, List, Admission, Delta, Hash)
- `packages/core/src/agent.ts` — Agent.Service (registry de agents, default "build")
- `packages/core/src/plugin/system-prompt/*.txt` — prompts por provider (anthropic.txt, gpt.txt, trinity.txt, meta.txt...)
- `packages/core/src/session/system-prompt.ts`, `packages/core/src/session/model-request.ts` — montagem do system prompt

## Perguntas a responder (com paths + linhas de código como evidência)

1. **Consumption**: onde `Instructions.List` é lida e convertida em system prompt? Trace o fluxo: session.prompt → model-request → provider call. Quem chama `InstructionBuiltIns.load`? Como `initial`/`changed` viram mensagens (system? user? snapshot de contexto?)
2. **Agents**: como agents são definidos (config `agent` no opencode.json? builtins? subagents `mode:"subagent"`?)? Onde ficam os prompts de cada agent (build/plan/general)? Como tools são registradas e concedidas por agent?
3. **Comandos**: como slash commands custom são definidos (config `command`? `packages/core/src/command.ts`)?
4. **Ponto de injeção "system remember"**: avalie 3 opções e recomende a melhor com justificativa:
   a. Novo `Instructions.make` built-in (`omni/state`) que lê `http://127.0.0.1:8081/soul/state`+`/brain/motor` e renderiza digest — aproveita delta semantics
   b. Plugin hook (qual? `chat.message`/`experimental.*`?)
   c. System-prompt txt por provider
   Considere: o read é HTTP para localhost — Effects são async, ok; o valor muda a cada turno (timestamp) — o delta `changed` pode spammar; como o framework lida com isso (hash do valor canônico)?
5. **Rebrand**: onde "opencode" aparece como identidade visível (nome do app, TUI title, prompts que se referem a "OpenCode", agent names)? Liste os pontos de rebrand para Omni_Neuro_System_Gemma.
6. **Session/message model**: como mensagens ficam persistidas (sqlite? event-sourced?) — relevante para extrair "MPS state das respostas" depois.

## Entregável

`/content/omni_worker/staging/opencode_fork_20261202/KILO_OPENCODE_PROMPT.md` com:
- Fluxo de prompt assembly (diagrama textual + paths/linhas)
- Resposta numerada às 6 perguntas, cada claim com `[path:line]` como evidência
- Recomendação final do ponto de injeção + riscos
- Estimativa de esforço por fatia de adaptação

Seja exaustivo na precisão — outro agente vai implementar em cima do seu mapa.
