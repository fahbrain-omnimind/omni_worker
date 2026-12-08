# BRIEF OPENCODE — Mapeamento Formalismo Neutrosófico × Dados omni_worker (2026-12-08)

Tarefa **somente-leitura**: estudar o livro extraído e mapear os dados emitidos
pelo omni_worker nos formalismos do livro. **NÃO edite código.** Entregável:
`staging/coherence_matrix_audit_20261208/OPENCODE_RESULT.md`.

## Material

- Livro extraído: `staging/coherence_matrix_audit_20261208/neutrosophic_book.txt`
  (377 págs., "Neutrosophic Cybersecurity", Jafari/Smarandache/Nordo).
  Capítulos-chave: 1–4 (conjuntos (T,I,F), evidência contraditória, evidência
  intervalar, fusão com proveniência), 5 (abstenção), 22–24 (grafos de
  dependência, topologia neutrosófica, métricas/calibração).
- Código: `/content/omni_worker/src/omni_coworker/`
  - `psychoanalysis/` e `kernel_hooks/` — produtor das triplas (T,I,F) em `kernel.freud10d.neutrosophic`
  - `orchestration/governance.py` — TrustSystem (deltas +0.1/−0.2, clamp)
  - `agency/witness.py` — cadeia hash de testemunho (análoga à "chain of custody" do cap. 15)
  - `shared_workspace/` — malha de tópicos (análoga ao monitoring do cap. 23)
- Dados vivos (read-only): `data/shared_workspace.sqlite` (`events(ts,topic,payload_json)`),
  `data/node.db` (`trust_scores`, `trust_events`, `artifacts`, `quarantine_records`).
  `.venv/bin/python -c "import sqlite3; sqlite3.connect('file:...?mode=ro',uri=True)"`

## O que produzir

1. **Inventário dos formalismos do livro** relevantes para sistemas emitindo
   telemetria contínua: registro de evidência (linhas fonte×(T,I,F)),
   operadores de fusão (conjuntivo/disjuntivo/convexo com proveniência),
   evidência intervalar, regra de abstenção, calibração. Extraia as fórmulas
   exatas com números de seção [DADO do livro].
2. **Mapeamento concreto**: mostre como os payloads atuais se encaixam —
   - `kernel.freud10d.neutrosophic` (10+ entidades × (T,I,F)) já é um
     "evidence register" por elemento: demonstre a fusão dessas triplas
     com os operadores do livro sobre UMA amostra real do DB.
   - `trust_scores`/`trust_events` em node.db como evidência com
     proveniência (cap. 4).
   - O abstention/tri-state dos judges (`consensus=None` → approval_queue)
     como regra de abstenção do cap. 5.
3. **Proposta de matriz neutrosófica operacional** para o worker: defina a
   tabela (linhas=elementos emitidos, colunas=T/I/F + proveniência) e os
   passos de fusão para um "neutrosophic system state" por ciclo, indicando
   quais campos atuais alimentam T, I e F e o que falta instrumentar.
4. **Lacunas** [LIMITE]: o que o livro formaliza e o worker não tem ainda
   (e.g., interval-valued evidence, sensitivity bounds, partial evidence order).

Estatuto: marque afirmações como [DADO], [DERIVADO], [INTERPRETAÇÃO], [LIMITE].
