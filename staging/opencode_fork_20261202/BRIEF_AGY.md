# BRIEF AGY — Revisão do estudo opencode + arquitetura de repaginação Omni_Neuro_System_Gemma

## Contexto

Fork planejado de `anomalyco/opencode` (MIT, v2.4.3) → **Omni_Neuro_System_Gemma**. Source em `/content/opencode-src` (Bun/TypeScript+Effect, dev branch). NÃO é "hackear" — é estudar estruturas internas (prompt assembly, agents, providers, plugins) e adaptar de verdade à malha OmniMind VM.

Já existe: `/content/omni_worker/staging/opencode_fork_20261002/` — não, o dir correto é `staging/opencode_fork_20261202/` contendo:
- `KILO_OPENCODE_PROMPT.md` — relatório KILO: fluxo completo de assembly de prompt (`Session.prompt` → `SessionRunner.drain` → `SessionContext.select` → `Instructions.combine` → `InstructionState` → `model-request.ts`), 3 pontos de injeção avaliados, mapa de rebrand, modelo de sessão SQLite, estimativa ~1 semana
- `HERMES_OPENCODE_SURFACE.md` — pode ou não existir ainda (agente HERMES rodando em background; se existir, revise também; se não, registre "NÃO LOCALIZADO" e siga)
- `BRIEF_KILO.md`, `BRIEF_HERMES.md` — os briefs originais

## Parte 1 — Revisão técnica (obrigatória)

Audite `KILO_OPENCODE_PROMPT.md` (e HERMES se presente) contra o código real em `/content/opencode-src`:
- Verifique por amostragem (mínimo 15 claims) os `[path:line]` citados — o path existe? a linha faz o que o relatório diz?
- A recomendação de injeção (novo `Instructions.make` `omni/state`) é correta e suficiente para injetar `<omni_state>` dinâmico por turno? O mecanismo de diff/hash (`instruction-state.ts`) realmente evita re-injeção quando nada mudou? E quando MUDA (timestamp)?
- O mapa de rebrand está completo? O que falta (ids de provider, nomes de agente built-in, strings visíveis ao usuário)?
- Liste erros factuais, claims não verificáveis e lacunas.

## Parte 2 — Estudo de repaginação (o objetivo real)

O usuário quer **repaginar** — não importar o opencode inteiro, mas fazer nossos módulos virarem módulos dele. Mapeie a correspondência entre o ecossistema omni_worker e os conceitos do opencode:

**Nossos módulos** (`/content/omni_worker/src/omni_coworker/`):
- `orchestration/` — orquestrador de tarefas multi-agente
- `agents/` — `analyst_agent.py`, `reviewer_agent.py`, `code_agent.py`, `debug_agent.py`, `external_cli_agent.py`, `persona.py`, `modes.py`
- `safety/` — `gate.py`, `matrix.py`, `supervisor.py`, `jail.py`, `refusal_contract.py`, `pedagogical_refusal.py`
- `agency/affect_tracer.py` — malha afetiva L0-L4
- `soul/remember.py` — digest `<omni_state>` (já implementado, endpoint `/soul/remember` na API :8081)
- `server/erika_torch_server.py` — brains :8098/:8099 + telemetria MPS (`/brain/motor`, `/brain/activations`)
- `shared_workspace/store.py` — sqlite compartilhado

**Para cada módulo relevante**, responda:
1. Qual conceito opencode corresponde (agent? plugin hook? custom tool? MCP server? command? instruction source?)
2. Fica em TypeScript dentro do fork, ou continua Python atrás de HTTP (:8081/:8098/:8099)?
3. Esforço estimado e dependências

**Arquitetura alvo proposta**: como orchestrator/reviewer/analyst/safety-gate viram "módulos do opencode" — ex.: agents custom no registry (`packages/core/src/agent.ts`), tools via plugin, safety via permission hooks, affect via instruction injection. Desenhe o mapa módulo→módulo com paths concretos do opencode-src.

## Parte 3 — Pipeline npz/MPS expose

Os `.npz` de `activation_vectors/`/`activation_steps/` estão em quarentena por design (sanitização pendente, backup GDrive). Proponha o pipeline de expose: sanitização (o que remover? floats crus são seguros? metadados?) → endpoint `/soul/mps/*` ou estático → visualização. Verifique o que `soul/mps_vectors.py` já faz (existe, retorna eff_rank etc).

## Entregável

`/content/omni_worker/staging/opencode_fork_20261202/AGY_REVIEW_ARCHITECTURE.md`:
- §1 Veredito da revisão (tabela: claim → verificado/refutado/não-localizado)
- §2 Mapa de repaginação (tabela módulo omni → conceito opencode → path → esforço)
- §3 Arquitetura alvo Omni_Neuro_System_Gemma (diagrama textual + ordem de implementação sugerida)
- §4 Pipeline npz expose
- §5 Riscos/questões em aberto para decisão do usuário

Evidência `[path:line]` obrigatória. SOMENTE LEITURA — não modifique código em nenhum repo.
