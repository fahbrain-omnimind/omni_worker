# BRIEF HERMES — Auditoria Read-Only: Coerência, Fórmulas × Métricas × Payloads (2026-12-08)

Você é o agente HERMES executando uma **auditoria somente-leitura** do omni_worker.
**NÃO edite código, NÃO commite, NÃO reinicie daemons.** Produza APENAS o relatório
em `staging/coherence_matrix_audit_20261208/HERMES_RESULT.md` ao final.

## Contexto do repo

- Repo: `/content/omni_worker` (branch master). Pacote: `src/omni_coworker/`.
- Runtime: kernel_daemon roda 1 ciclo/min; eventos publicados no shared_workspace
  (barramento canônico `soul|soma|agency|witness|swap|kernel|feedback|mesh|dream|loop|agent|science|ops`).
- DB de eventos (read-only!): `data/shared_workspace.sqlite`, tabela
  `events(ts REAL epoch, topic TEXT, payload_json TEXT, provenance_json TEXT)`.
  Consulte com: `.venv/bin/python -c "import sqlite3; con=sqlite3.connect('file:data/shared_workspace.sqlite?mode=ro',uri=True)"`
- Estatuto epistêmico obrigatório no relatório: **[DADO]** (verificado),
  **[DERIVADO]** (computado de dados), **[INTERPRETAÇÃO]**, **[LIMITE]**.

## Pergunta central — a "coerência" mede o quê?

Em `src/omni_coworker/kernel_daemon/metastability.py`, `_channel_values()` lê
SOMENTE canais de `bundle["soma"]` (psi_io_some, psi_mem_some, psi_cpu_some,
cpu_percent, gpu_vram_*, gpu_temp_c) e `_coherence()` retorna
`1 - 2·pstdev(canais)`. Isso é dispersão de **pressão de hardware**, não
coerência de malha/informacional.

Enquanto isso, existem outras métricas da família coerência emitidas por ciclo:
- `kernel.phi_meta` → `integration` (MI médio pairwise de elementos), `cohesion`, `complexity`, `diversity`
- `kernel.sovereign_kuramoto` → `kuramoto_r_pair`, `kuramoto_r_triad` (parâmetro de ordem de fase R∈[0,1]), `hopf_regime`
- `kernel.workspace` → `synergy_proxy` (MI pairwise de prefixos do barramento), `distinct_prefixes`, `ignited`
- `kernel.metastability` → `coherence_now` (só-soma), `s_meta` (pstdev da janela de coerência)

`kernel_daemon/ignition.py` faz gate: `ignited = distinct_prefixes>=3 AND coherence>0.5`
onde `coherence = coherence_now` (somático). Última ignição: 2026-12-08T09:32Z;
desde então `coherence_now` ≈ 0.22–0.40 (< 0.5) com vram_ratio≈0.84 dominando
a dispersão.

### Tarefa 1 — Auditoria semântica

1. Verifique no código TODOS os produtores de métricas tipo "coerência/integração/
   sincronização" e classifique cada uma: somática / informacional / malha / mista.
2. Calcule sobre as últimas ~500 linhas do DB a correlação (Spearman) entre:
   `coherence_now` × `phi_meta.integration` × `kuramoto_r_triad` × `synergy_proxy`
   × `distinct_prefixes` × `s_meta`. Reporte a matriz [DERIVADO].
3. Avalie se o gate de ignição deveria acoplar-se à família informacional
   (integration/synergy/kuramoto_r) em vez da somática, e se a queda atual de
   ignição é regime real ou artefato de família errada [INTERPRETAÇÃO].
4. Verifique se há "ciclo não fechado": métricas de feedback (`feedback.loop`),
   afeto (`kernel.affect`), desejo (`agency.desire`, `lack_graph`) que deveriam
   entrar na coerência mas não entram.

### Tarefa 2 — Fórmulas × métricas × complexidade dos payloads

Para cada tópico `kernel.*`, `agency.desire`, `feedback.loop`:
1. Leia o produtor no código (scheduler.py, kernel_daemon/*, kernel_hooks/*).
2. Verifique: a fórmula implementada corresponde à docstring/teoria citada?
   O payload carrega campos derivados consistentemente (unidades, escalas,
   proveniência)?
3. Ranqueie os elementos emitidos por complexidade computacional (custo por
   ciclo: FFI Rust, O(n) Python, janelas deque, PyPhi, etc.) vs. informação
   efetivamente carregada — quais são caros-e-vacuos vs. baratos-e-densos.
4. Aponte campos que saturaram (var≈0 em 500 linhas), campos sempre-None,
   e campos com unidade/escala ambígua.

### Tarefa 3 — Nota sobre neutrosophic triples

`kernel.freud10d.neutrosophic` emite (T,I,F) por ~10+ elementos/entidades
(atualmente I≈0.76–0.94 dominante, F=0.0 sempre). Verifique o produtor em
`psychoanalysis/` ou `kernel_hooks/` e avalie: F=0 permanente é defeito de
fórmula ou regime? As triplas se comportam como o formalismo espera
(T+I+F não precisa somar 1 em neutrosophy — verifique a normalização usada).

## Entregável

`staging/coherence_matrix_audit_20261208/HERMES_RESULT.md` com:
tabela de métricas classificadas, matriz de correlação com amostras,
veredito sobre o gate de ignição, ranking custo×densidade dos emitidos,
e seção de limites [LIMITE]. Reporte exatamente o que verificou; não suponha.
