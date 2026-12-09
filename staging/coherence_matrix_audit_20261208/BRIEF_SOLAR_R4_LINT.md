# BRIEF SOLAR (Nous) ROUND 4 — Mapa completo de lint/qualidade (2026-12-08)

**Escopo**: read-only (NÃO edite código, NÃO commite). Escreva o
resultado em `staging/coherence_matrix_audit_20261208/SOLAR_RESULT_R4_LINT.md`.
Estatuto epistêmico [DADO]/[DERIVADO]/[INTERPRETAÇÃO].

## Contexto [DADO]

O repo `/content/omni_worker` tem 4 erros ruff conhecidos em
`src/omni_coworker/kernel_daemon/scheduler.py` (BLE001 linhas 52, 71, 91
+ S110 linha 91) e `host_state.py` (BLE001 ~732). A regra do projeto é
"não deveríamos ter nenhum" — legado ou novo. Queremos o mapa COMPLETO
para corrigir em lote depois.

## Perguntas obrigatórias

1. **Censo completo**: rode
   `.venv/bin/ruff check src/ scripts/ tests/ --output-format=concise`
   (e `--statistics` se disponível) em `/content/omni_worker`. Tabela:
   `código → n ocorrências → arquivos afetados (top 10) → descrição`.

2. **Classificação por risco**: agrupe os códigos em:
   (a) **segurança/correção real** (BLE001 catch-cego pode engolir
   falhas reais, S110 except-pass, B bugbear, F841 não-usado);
   (b) **estilo mecânico** (UP035/UP006/UP045 modernização de tipos,
   SIM, RET, etc.) — autofixável via `ruff check --fix`;
   (c) **formato** (E501, W) — provavelmente ruído.

3. **Hotspots**: os 10 arquivos com mais violações (não-testes) —
   para cada: top 3 códigos + 1 exemplo com file:line.

4. **Proposta de correção em lote**: ordem de ataque segura —
   (i) quais códigos podem ir por `--fix` automático sem revisão;
   (ii) quais exigem revisão manual caso-a-caso (BLE001/S110 —
   catch-cego pode esconder bugs REAIS como o que achamos no
   pipeline-order); (iii) quais configurar como ignore no
   `pyproject.toml`/`ruff.toml` se o projeto decidir não corrigir
   (ex.: modernizações de tipo que exigem py3.10+ — verificar
   `requires-python` antes de propor).

5. **Verificação de configuração**: leia `pyproject.toml`/`ruff.toml`
   (ou seção `[tool.ruff]`) — quais regras já estão selecionadas/
   ignoradas? Os UP* apontados são compatíveis com `target-version`?

Formato: markdown, tabelas com contagens reais do ruff (não estimadas),
comandos reproduzíveis.
