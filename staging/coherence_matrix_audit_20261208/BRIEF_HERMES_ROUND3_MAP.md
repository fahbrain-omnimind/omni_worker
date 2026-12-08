# BRIEF HERMES ROUND 3 — Mapeamento para de-degeneração (2026-12-08)

**Escopo**: read-only, mapeamento estrutural. Resultado em
`staging/coherence_matrix_audit_20261208/HERMES_RESULT_ROUND3_MAP.md`.
Sem edições. Responda com file:line + estatuto epistêmico.

## Contexto

Vamos de-degenerar as métricas informacionais (round-2 confirmou:
phi_meta flags → 2 estados/40 ciclos; prefixos binários constantes;
kuramoto saturado). Antes de implementar, precisamos do mapa completo
de consumidores e fontes.

## Perguntas obrigatórias

1. **Consumidores de `kernel.phi_meta`**: quem lê cada campo do payload?
   Mapear: `integration`, `cohesion`, `phi_meta`, `complexity`,
   `diversity`, `n_distinct_states`, `elements`, `mip_*`,
   `element_states` (novo), `saturation_warning` (novo),
   `pressure_load`, `pressure_headroom`, `phi_effective_bits_s`,
   `bit_flow_real_bits_s`. Onde cada um é lido (src/, scripts/,
   docs/design, soul/static/*.html dashboards)? Algum consumidor
   assume flags BINÁRIAS (bool)?

2. **Fontes contínuas por elemento**: para cada uma das 7 flags de
   `phi_meta.elements_from_bundle` (`activations, affect_analyst,
   affect_executor, homeo_stable, mesh_active, soma_ok, soul_phi`),
   qual o melhor sinal CONTÍNUO [0,1] disponível no bundle do ciclo?
   (ex.: `affect_analyst` → `affect.analyst.attention_entropy_mean`/max;
   `mesh_active` → `len(mesh_topics)/max_esperado`; `activations` →
   `n_records/total`). Listar campo exato no bundle + range observado
   nos últimos 100 ciclos do `data/shared_workspace.sqlite`.

3. **Consumidores de `kernel.workspace` (ignition)**: quem lê
   `ignited`, `synergy_proxy`, `distinct_prefixes`, `mesh_coherence`,
   `degenerate_channels`, `synergy_counts`, `prefix_event_counts`?
   (system_blanket, dashboards, service_blanket, app.py?)

4. **WINDOW por ciclos vs tempo**: `phi_meta.WINDOW=40`,
   `ignition.WINDOW=40`, `metastability.WINDOW=40` usam N ciclos.
   O ciclo do kernel tem período variável? Medir últimas 200
   diffs de `ts` em `kernel.metastability`/`kernel.workspace` e
   reportar distribuição (min/mediana/max). Quem assume cadência
   fixa e quebraria se a janela virar temporal?

5. **Neutrosophic por canal (viabilidade)**: para implementar (T,I,F)
   por canal em `ignition._mesh_channels`, quais campos existem hoje
   para derivar F (evidência CONTRA coerência) por canal — não o
   global `tension_penalty` do freud10d? Sugerir derivações
   elemento-específicas possíveis (ex.: phi_integration baixa → F alto;
   pred_err alto → F alto; kuramoto hopf_regime='chaotic' → F alto).

Formato: markdown com tabelas file:line, SQL reproduzível, e para a
Q2 uma tabela `elemento → campo_bundle → tipo → range_observado →
fonte (arquivo:linha)`.
