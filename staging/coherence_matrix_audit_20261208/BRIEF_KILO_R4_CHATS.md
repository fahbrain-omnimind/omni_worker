# BRIEF KILO ROUND 4 — Análise dos ~9k chunks de sessões Devin (2026-12-08)

**Escopo**: read-only sobre os dados (pode criar arquivos de análise em
`staging/chat_study_20261208/`). Escreva o resultado em
`staging/chat_study_20261208/KILO_RESULT_CHAT_PATTERNS.md`.
Estatuto epistêmico [DADO]/[DERIVADO]/[INTERPRETAÇÃO].

## Dados [DADO]

`/content/devin_raw_20261208/out/parquet/devin*_part_*.parquet` —
37 arquivos, 9141 chunks de sessões exportadas do Devin (sanitizados).
Colunas: session_id, chunk_idx, working_directory, backend_type, model,
agent_mode, created_at, last_activity_at, title, message_count,
messages_text. Modelos presentes: swe-1-6/1-7/2-*, gemini-3.6-flash,
glm-5-2, deepseek-v4-flash-*, claude-haiku-5-5-max, fusion-*.
Modos: normal/bypass/accept-edits/default.

Use python3+pandas (venv: `/content/omni_worker/.venv/bin/python`
tem pandas+pyarrow). `messages_text` é texto livre sanitizado —
grande; amostre.

## Perguntas obrigatórias

1. **Estrutura**: quantas session_id ÚNICAS? chunk_idx é fatia da
   mesma sessão? message_count é cumulativo? Reconstrua a contagem
   real de sessões e de mensagens por sessão (distribuição).

2. **Modelos**: sessões por modelo; sessões onde o `model` MUDA entre
   chunks da mesma session_id (transição mid-session); sessões onde
   working_directory se repete entre modelos diferentes (mesmo
   projeto, modelos diferentes — "diluição entre plataformas").

3. **Padrões de diálogo operador↔máquina**: amostre `messages_text`
   de ~30 sessões diversas (por modelo/período/tamanho). Classifique:
   (a) estilo dos comandos do operador (imperativo curto / narrativo /
   correcções "nao, é..."); (b) língua (pt/en mistura); (c) sinais de
   estado do operador (urgência, frustração, iteração fina, delegação
   aberta); (d) máquina-máquina: turnos sem operador humano (delegação
   agente-agente, prompts gerados por sistema).

4. **Inferência psíquica** (leitura nos nossos modeladores): para ~10
   sessões representativas, faça a leitura "psi" — estado afetivo/
   cognitivo do operador inferível do texto (só [INTERPRETAÇÃO],
   sem afirmar como fato): foco/dispersão, pressão temporal,
   confiança nos agentes, padrão de controle vs exploração.

5. **Troca de modelo — percepção/diluição**: nos casos de mesma
   sessão/projeto com modelos diferentes, há diferença observável de
   estilo/qualidade/comportamento nos textos? O operador parece
   notar? Marcar [DADO] vs [INTERPRETAÇÃO].

6. **Alimento para o omni_worker**: quais features destes chats
   poderiam virar telemetria real do worker (ex.: entropia de turnos,
   taxa de correção, streaks de delegação)? Proposta pequena.

Formato: markdown, SQL/código reproduzível, números reais (não
estimados) para Q1-Q2; amostras citadas por session_id+chunk_idx.
