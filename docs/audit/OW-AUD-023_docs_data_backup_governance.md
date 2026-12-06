# OW-AUD-023 — Governança docs↔dados↔backup (2026-12-06)

**Escopo:** separar público (git) × interno (produção), ligações
docs↔dados, e a camada de backup interna. [DADO] = verificado;
[INTERPRETAÇÃO] = mapeamento proposto.

## 1. Camada de backup interna (já existente)

**[DADO]** `scripts/archive_worker_state.sh` (loop 3600s, PID 18591):
- Membros do tar: `data logs omni_code_index runtime_config staging`
  (+ `state` se existir) + `scripts/*/*.sqlite|*.db`.
- Destino: `/content/drive/MyDrive/omni_worker_backups` (fallback
  `data/backups`); retenção `BACKUP_KEEP=5`; checkpoint WAL antes do
  tar; `manifest.json` (entry_count/hash) + `.sha256` por ciclo.
- Exclui segredos (`*.env/*token*/*secret*/*.pem/*.key/*credential*`)
  e datasets científicos grandes re-baixáveis.
- **[DADO]** `docs/` NÃO entra no tar — docs vivem no git. Logo:
  **detalhe interno deve morar em `data/`** (ex.: `data/review_batches/`)
  para ser coberto pelo backup horário; **git público = sínteses**.

## 2. Estado dos documentos (censo)

**[DADO]** 184 md de referência (179 em `docs/` + 5 na raiz):
`results/` 86 (relatórios fase-a-fase), `audit/` 24 + `audits/` 9,
`design/` 23, `studies/` 12, `experiments/` 3, `care/` 2, `wiki/` 2,
`ops/` 2, `reviews/` 2, `datasets/` 1.
**[INTERPRETAÇÃO]** `results/` e a maioria de `audit/audits/studies`
são detalhe histórico — candidatos a consolidar/mover para `data/`
**após leitura** (não por script; ver §4).

## 3. Ligações docs↔dados (auditoria)

**[DADO]** `docs/DOCS_INDEX.md`: 66 links, **3 quebrados** — corrigidos
nesta auditoria (008a/008b/009 consolidados em
`design/OW-STU-008_psychoanalytic_frame.md`).
**[DADO]** Referências a `data/...` inexistentes em docs (amostra):
`activation_beta.sqlite`, `code_quality/priors.sqlite`,
`consciousness/dodecatiad_live.json`, `consciousness/life_story.jsonl`,
`cosmo_audio/shard_042.parquet`, `erika_torch_activations.jsonl`,
`dashboard/semiotics_latest.json`, `cosmo_queue_10k/batch_*/results.json`.
**[INTERPRETAÇÃO]** parte é caminho planejado (não gerado nesta VM),
parte é drift de nome. Ação: cada síntese pública deve citar a fonte
real (arquivo/endpoint) ou marcar NÃO LOCALIZADO; o loop de cobertura
relê os docs e registra as ligações válidas.

## 4. Regra de governança (decisão)

- **Público (git):** apenas sínteses de trabalho — sem repetição de
  informação, sem fase-a-fase de relatórios, sem orquestração interna
  de agentes. Limite alvo ≤100 documentos de referência (o "1000" era
  figura de linguagem).
- **Interno (produção):** detalhe bruto, lotes de revisão, saídas de
  agentes → `data/review_batches/` (backup Drive horário) e artefatos
  afins em `data/`.
- **Seleção de docs NÃO é por script** (perde a conexão dado↔sistema):
  é por leitura/auditoria. O loop `scripts/review_loop.py` relê todo o
  código+docs+corpus em lotes e sintetiza; a consolidação de docs
  redundantes acontece só depois dessa leitura.
- **Orquestração interna de agentes fica local** (não vira doc público).

## 5. Estado do loop

**[DADO]** `scripts/review_loop.py`: 494 code/docs + 774 corpus em
lotes (~30); saídas brutas em `data/review_batches/` (interno); ledgers
públicos recebem só síntese (≤30 linhas/lote); tracker
`docs/reviews/review_coverage.json` + commit/push por lote (sobrevive à
VM de 24h). Deadline 22:30Z; watchdog cron 2h.
