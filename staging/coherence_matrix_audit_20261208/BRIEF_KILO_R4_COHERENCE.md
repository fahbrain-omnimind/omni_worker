# BRIEF KILO ROUND 4 — Auditoria dos canais de coerência (2026-12-08)

**Escopo**: read-only. Escreva o resultado em
`staging/coherence_matrix_audit_20261208/KILO_RESULT_R4_COHERENCE.md`.
NÃO edite código. Responda com file:line + estatuto epistêmico
[DADO]/[DERIVADO]/[INTERPRETAÇÃO].

## Contexto [DADO]

`metastability.cycle()` publica `coherence_now` por ciclo em
`kernel.metastability`. Auditar o que alimenta essa medida e o que
fica de fora. Arquivos-chave:

- `src/omni_coworker/kernel_daemon/metastability.py`
  (`_channel_values` ~L110, `_coherence` ~L133, `cycle` ~L160)
- `src/omni_coworker/kernel_daemon/scheduler.py` (ordem do bundle)
- `src/omni_coworker/kernel_daemon/phi_meta.py` (canais elements)
- `src/omni_coworker/kernel_daemon/ignition.py` (`_mesh_channels`,
  `synergy_proxy`)
- `src/omni_coworker/kernel_hooks/ablation_modulator.py`
  (`compute_sovereign_kuramoto_step`)

## Perguntas obrigatórias

1. **Inventário de canais**: liste TODOS os canais que
   `_channel_values` extrai do bundle (nome → expressão exata →
   file:line). Quais são soma/hardware (cpu/mem/vram/temp/power)?
   Quais são malha/feedback (bus, mesh, affect, kuramoto, freud10d)?

2. **Fórmula de `_coherence`**: reproduza a fórmula exata (pesos,
   agregação, normalização). Ela usa quantos dos canais extraídos?
   Algum canal extraído é descartado?

3. **Canais disponíveis não-usados**: quais sinais contínuos [0,1]
   existem no bundle do ciclo (`phi_meta.*`, `freud10d.state_vec`,
   `sovereign_kuramoto.r*`, `ignition.*`, `metastability.pressure_*`,
   `body_vector.*`, `desire.*`) que NÃO entram em `_coherence` mas
   mediriam coerência de malha/feedback/neural? Tabela:
   `sinal → campo_bundle → file:line do produtor → por que entraria`.

4. **Cadência**: `_coherence` assume janela de quantos ciclos? O
   período do ciclo é variável — medir últimas 200 diffs de `ts` em
   `data/shared_workspace.sqlite` tópico `kernel.metastability`
   (SQL reproduzível) e reportar min/mediana/max.

5. **Proposta**: quais 2-3 canais adicionar a `_channel_values` para
   cobrir malha+neural sem quebrar o contrato `None`-quando-ausente?
   Para cada: expressão exata proposta + fallback quando a seção
   do bundle está vazia.

Formato: markdown com tabelas file:line, SQL reproduzível.
