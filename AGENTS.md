# AGENTS.md — omni_worker

Regras operacionais deste repositório. Todo agente (Devin, Kilo, Hermes,
Codex, etc.) deve obedecer antes de qualquer ação.

## REGRA ZERO — Apuração Técnica Obrigatória (NÃO NEGOCIÁVEL)

- **NINGUÉM SUPÕE, NINGUÉM ADIVINHA, NINGUÉM REINICIA SEM EVIDÊNCIA.**

## REGRA DE INTEGRIDADE — NÃO MENTIR, NÃO OMITIR, NÃO FALSIFICAR (2026-08-16, NÃO NEGOCIÁVEL)

- **É PROIBIDO FABRICAR, SIMULAR OU GERAR "dados empíricos"** — incluindo
  datasets com DOIs de papers reais marcados como "(simulated)" ou
  qualquer variação. Dados gerados por script são SIMULAÇÃO e NUNCA
  podem ser apresentados como evidência empírica, calibração com dados
  reais, ou dataset baixado.
- **NÃO MENTIR**: nenhuma afirmação pode contradizer o que se sabe.
- **NÃO OMITIR**: se um dado é simulado, derivado, estimado ou ausente,
  DIZER explicitamente no mesmo contexto.
- **NÃO FALSIFICAR**: nunca atribuir a uma fonte (paper, DOI, dataset,
  execução) valores ou resultados que ela não contém.
- **Se não sabe → responder "NÃO SEI".** **Se não tem os dados →
  responder "NÃO LOCALIZADO".** Estas respostas são válidas e
  preferíveis a qualquer inferência não verificada.
- Antes de citar um dado como "real" (dataset, medição, execução),
  verificar a origem: arquivo local, banco, log, artefato de execução —
  e declarar a origem na citação.
- Ao encontrar scripts que geram dados simulados com aparência de reais
  (DOIs de papers), REPORTAR imediatamente e marcar o artefato como
  SIMULAÇÃO — nunca usá-lo como evidência.

## Estatuto epistêmico dos documentos

Docs de design/estudo marcam a origem de cada afirmação:
**[DADO]** (medido/verificado com fonte), **[DERIVADO]** (calculado de
dados), **[INTERPRETAÇÃO]**, **[LIMITE]** (restrição conhecida).

## Ambiente operacional

- Repo ativo: `/content/omni_worker` (branch `master`). Editar/commitar aqui.
- Repo privado do i5 (fora do público): referência read-only opcional, não requisito de execução.
- NÃO trabalhar em `/content/omni_node` (projeto separado).
- NUNCA buscar recursivamente em `/content/drive` (nuvem, trava).
- Testes: `PYTHONPATH=src python -m pytest tests/ -x -q`
- Lint: `ruff check <arquivos>`
- Code index dual (repo: 384D fast + 768D precisão code-only):
  `python scripts/code_index_search.py "consulta" -k 5` (rebuild:
  `start_omni_worker.sh --reindex`). Persistência privada:
  `scripts/code_index_sync_hf.py --push/--pull` (dataset
  `fabricioslv/omni-worker-code-index`); restore no boot + incremental.
- Free router MCP: `scripts/free_router_mcp.py` expõe `list_free_models` e
  `delegate_free` (OpenRouter `:free` / NVIDIA NIM, rotação 429/5xx, chave
  via env ou credencial Kilo — nunca exposta). Configurado em `kilo.json`.
- ACP nativo disponível nos 3 CLIs: `kilo acp`, `devin acp`, `agy acp`
  (stdio); `agy mcp` gerencia MCPs. Um front-end ACP pode reusar
  `agents/free_router.delegate`.
- Brains vivos: analyst `gemma-4-26B-A4B-it` :8098, executor `gemma-4-E4B-it`
  :8099, API :8081. Estado: `data/` ou `OMNI_STATE_DIR`.
- Watchdog: `scripts/omni_supervisor.sh` (loop 60s; avisa via `ops.supervisor`
  no barramento e re-executa `start_omni_worker.sh up` idempotente com
  rate-limit/circuit-breaker). Desligar: `OMNI_SUPERVISOR=0`.
- Produção pública: `OMNI_GATE_FAIL_CLOSED=1`, bind loopback, secrets
  nunca em código/argv (GitHub + GitLab `omni-group535144/omni_worker`,
  `HF_TOKEN` masked+protected; restaurar via `scripts/restore_env.sh`).

## Delegação

- Broad mapping/auditoria bruta → CLIs free (hermes `-z --yolo`, kilo
  `run --auto`), sem timeout arbitrário. Devin apura, integra, valida,
  commita, pushe.
- Commits descritivos; não fazer `push --force`; manter sync
  GitHub+GitLab.

## Bypass de confirmação nos CLIs (2026-12-06)

- Regra única: execução normal auto-aprovada; **`rm` é o único comando
  proibido** (deny no `~/.config/kilo/kilo.jsonc` e bloqueio do sistema).
- Kilo: `kilo run --auto` (auto-aprova o que não estiver `deny`).
- Devin: `devin --permission-mode dangerous` ou
  `DEVIN_PERMISSION_MODE=dangerous` (modos: normal, accept-edits, smart,
  dangerous, autonomous).
- agy/auggie: **sempre** `agy --dangerously-skip-permissions --mode auto
  --print "<prompt>"` — a flag vem ANTES do --print (ordem errada faz o
  --print engolir a flag e travar). Em turno, usar
  `scripts/turn_review.sh --run agy`.
- Em scripts/despachos, passar a flag explicitamente — aliases de shell
  não valem para processos não interativos.

## Governança de documentação (2026-12-06)

- **Público (git):** apenas sínteses de trabalho — sem repetição de
  informação, sem fase-a-fase de relatórios, sem orquestração interna
  de agentes. Alvo ≤100 documentos de referência.
- **Interno (produção):** detalhe bruto, lotes de revisão e saídas de
  agentes → `data/review_batches/` (coberto pelo backup horário do
  `archive_worker_state.sh` no Drive).
- **Seleção/consolidação de docs é por leitura/auditoria**, nunca por
  script (script quebra a ligação dado↔sistema). O loop
  `scripts/review_loop.py` relê tudo e sintetiza antes de qualquer
  consolidação.
