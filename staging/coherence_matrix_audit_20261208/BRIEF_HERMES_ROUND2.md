# BRIEF HERMES ROUND 2 — Degenerescência das métricas de coerência (2026-12-08)

**Escopo**: read-only. Auditoria técnica de *por que* `phi_meta.integration≈0` e
`synergy_proxy≈0` — são degenerescências de medição ou incoerência real?
Escreva resultado em `staging/coherence_matrix_audit_20261208/HERMES_RESULT_ROUND2.md`.

**NÃO edite código. NÃO reinicie daemons. Leitura apenas.**

## Contexto [DADO]

- `kernel_daemon/phi_meta.py`: SystemState = 7 flags binárias por ciclo
  (`activations, affect_analyst, affect_executor, homeo_stable, mesh_active,
  soma_ok, soul_phi`). `integration` = média MI pairwise sobre janela de 40.
  Medido: `n_distinct_states=2`, `diversity=0.05`, `integration≈0.003`.
  Hipótese: flags quase sempre ON → entropia ~0 → MI pairwise ~0 por construção.
- `kernel_daemon/ignition.py`: `synergy_proxy` = MI média entre séries binárias
  de ativação por prefixo (janela 40). Medido: `distinct_prefixes` 0–5/ciclo,
  `synergy≈0.004`. Hipótese: o bus só tem tráfego quando agentes CLI delegam —
  nesta VM há ~1 terminal e subagentes Devin não publicam no bus → série vazia.
- `kernel_daemon/ignition.py` (commit 2c7e836): `mesh_coherence = 1−2·pstdev`
  sobre {phi_integration, phi_cohesion, kuramoto_r, somatic, synergy}.
  Valor vivo: 0.116. **Pergunta central**: a composição confunde
  "canal-degenerado-em-zero" com "malha incoerente"?

## Dados disponíveis

- DB: `data/shared_workspace.sqlite` — `sqlite3.connect("file:...?mode=ro", uri=True)`,
  tabela `events(ts REAL, topic TEXT, payload_json TEXT)`. Tópicos:
  `kernel.phi_meta`, `kernel.workspace`, `kernel.metastability`,
  `kernel.sovereign_kuramoto`, `kernel.freud10d`, `kernel.coupling_snapshot`.
- Código: `src/omni_coworker/kernel_daemon/{phi_meta,ignition,metastability,scheduler}.py`,
  `src/omni_coworker/kernel_hooks/ablation_modulator.py`.
- Bibliografia (consultar fundamentos): `/content/neuro_system_engineering_mathematics/txt/`
  (45 obras .pdf.txt), `staging/coherence_matrix_audit_20261208/neutrosophic_book.txt`,
  `docs/design/OW-STU-016*` (GWT-lite audit), `docs/design/OW-MATH-001*`.

## Perguntas obrigatórias (responder cada uma com [DADO]/[DERIVADO]/[INTERPRETAÇÃO]/[LIMITE])

1. Qual a taxa de ativação (frequência de ON) de cada uma das 7 flags de
   `phi_meta` nos últimos ~200 ciclos? Confirme/refute a hipótese de
   entropia degenerada por elemento.
2. Qual a densidade real de tráfego no bus (eventos/hora por tópico nas
   últimas 24h)? `synergy_proxy` mede malha ou mede "presença de agentes
   CLI"? Sob a regime desta VM (bus quieto), synergy é uma medida válida
   de coerência de malha? Fundamente com a bibliografia (medidas em
   regimes esparsos/event-driven).
3. `1 − 2·pstdev` sobre canais com distribuições distintas (saturados
   ~1.0 vs degenerados ~0) é uma composição defensável? Que alternativa
   formal a bibliografia sugere (ex.: média geométrica, min, ordem
   parcial ⪯ do livro neutrosófico, Kuramoto order parameter,
   Lempel-Ziv complexity, transfer entropy)?
4. `kuramoto_r_triad` está saturado ~0.97 — verifique se é genuíno
   (fonte: `ablation_modulator.compute_sovereign_kuramoto_step` sobre
   `freud10d.state_vec`). Phases de um vetor de estado 10D quase
   constante produzem r≈1 trivialmente? É degenerescência também?
5. Liste correções concretas (ordem de prioridade) para tornar as
   métricas informacionais não-degeneradas, com custo estimado
   (linhas/complexidade). Ex.: flags multi-nível em vez de binárias,
   threshold adaptativo, substituir MI por Lempel-Ziv, janela por
   tempo em vez de ciclos.

Formato de saída: markdown, cada afirmação marcada com o estatuto
epistêmico, código-fonte citado por arquivo:linha, SQL reproduzível
incluído para cada [DADO] de DB.
