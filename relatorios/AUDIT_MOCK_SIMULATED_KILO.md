# AUDITORIA MOCK_SIMULATED — Kilo (somente-leitura)

**Total de itens:** 27  
**SIMULAÇÃO/MOCK REAL (afeta métrica, experimento ou produção):** 9  
**FALSO POSITIVO (comentário, docstring, parâmetro opcional, política anti-mock):** 18

---

## 1. SIMULAÇÃO/MOCK REAL — DEVE SER CORRIGIDO

| # | Arquivo:Linha | Regra | Trecho | Classificação | Motivo Objetivo | Plano de Substituição |
|---|---------------|-------|--------|---------------|-----------------|----------------------|
| 1 | `agency/dream.py:147` | random-synthetic-value | `random.sample(chunks, min(n_chunks, len(chunks)))` | **SIMULAÇÃO** | Seleção aleatória de chunks para "sonho" — gera corpus sintético não determinístico que alimenta saída do agente. | Substituir por amostragem determinística (ex.: top-k por relevância BM25/embedding) ou remover se "sonho" não for requisito de produção. |
| 2 | `agency/affect_tracer.py:177` | hardcoded-metric-dict | `"score": 0.5` | **SIMULAÇÃO** | Fallback hardcoded para `kind="suspect"` quando detecta flattery+request; valor fixo entra em telemetria de afeto. | Calcular `score` a partir de features reais (intensidade do flattery, histórico de requests, gradiente de angst/chaos) ou propagar `None` para upstream decidir. |
| 3 | `agency/analyst.py:44` | hardcoded-metric-dict | `"coherence": 0.7` | **SIMULAÇÃO** | Fallback do `analyze_session` quando LLM falha; coherence 0.7 + tension 0.3 são placeholders que vazam para API. | Remover fallback ou delegar para heurística leve (ex.: contagem de módulos, profundidade de imports, cobertura de testes) que produza métrica real. |
| 4 | `agents/analyst_agent.py:70` | hardcoded-metric-dict | `"coherence": 0.7` | **SIMULAÇÃO** | Mesmo fallback do item 3, replicado no agent wrapper; vaza para `AnalystAgent.reading`. | Unificar com item 3: remover fallback hardcoded e usar heurística real compartilhada. |
| 5 | `agents/code_agent.py:46` | hardcoded-numeric-return | `return 0.9` | **SIMULAÇÃO** | Fallback de `_get_trust` quando `get_trust_system()` falha; trust 0.9 infla score do CodeAgent. | Retornar `None`/`NaN` e tratar ausência de trust system como "desconhecido" no consumidor; ou calcular trust via proxy (ex.: taxa de aprovação de PRs recentes). |
| 6 | `agents/reviewer_agent.py:68` | hardcoded-metric-assign | `score = 0.9` | **SIMULAÇÃO** | Fallback quando `brain_chat_json` não retorna verdict; score 0.9 aprovado por default vaza para `ReviewerAgent.score`. | Propagar `score: null` e exigir verdict real; se LLM indisponível, marcar `llm: false` e não emitir score numérico. |
| 7 | `orchestration/agent_orchestrator.py:477` | hardcoded-metric-dict | `"modularity": {"passed": True, "score": 0.9}` | **SIMULAÇÃO** | Auditoria `run_audit` preenche modularity/scalability com 0.9 fixo sem análise real de acoplamento/coesão. | Implementar análise real: modularity = 1 - (import cycles / total imports), scalability = f(arquitetura, dependências externas). |
| 8 | `orchestration/agent_orchestrator.py:478` | hardcoded-metric-dict | `"scalability": {"passed": True, "score": 0.9}` | **SIMULAÇÃO** | Mesma auditoria, mesmo hardcoded para scalability. | Ver item 7. |
| 9 | `psychoanalysis/markov_blanket.py:44` | mock-keyword | Constantes `TARGET`, `ETA`, `DECAY`, `RHO`, `ETA_TRANS`, `TAU0`, `Z_FLIP_P`, `NOISE_STD` marcadas como "reproduce the livro §19/B§9 simulation" | **SIMULAÇÃO** | Parâmetros do Markov blanket derivados de simulação offline (simulate_prior_conflict_hyperbolic.py) e gravados como constantes soberanas; não vêm de calibração com dados reais do worker. | Substituir por calibração online: estimar parâmetros via maximum likelihood / Bayesian inference sobre telemetria real (Z, M, R, T observados) a cada N ciclos; manter valores atuais apenas como prior inicial. |

---

## 2. FALSO POSITIVO — NÃO REQUER AÇÃO

| # | Arquivo:Linha | Regra | Trecho | Motivo Objetivo |
|---|---------------|-------|--------|-----------------|
| 1 | `app.py:220` | mock-keyword | `# docs/dashboard.html virou stub de redirect — não servir aqui` | Comentário explicativo sobre roteamento; não gera dado simulado. |
| 2 | `agency/teleology.py:69` | hardcoded-metric-assign | `coherence = 0.5` | Valor inicial de algoritmo determinístico que acumula missões/goals reais; não é fallback nem mock. |
| 3 | `agents/debug_agent.py:24` | mock-keyword | `falls back to a stub payload when the backend is down.` | Docstring descreve comportamento de fallback; não é o fallback em si. |
| 4 | `agents/debug_agent.py:26` | mock-keyword | `cai em payload stub quando o backend está fora.` | Tradução PT da mesma docstring. |
| 5 | `agents/external_cli_agent.py:246` | mock-keyword | `# Registered CLIs are defined by env (no hardcoded keys in code). The` | Comentário afirma explicitamente **ausência** de hardcoded keys. |
| 6 | `brain/server.py:353` | mock-keyword | `# Return a dummy router if dependencies missing` | Fallback gracioso que retorna `status: "unavailable"` — não fabrica métrica falsa. |
| 7 | `integration_loop/modulator.py:101` | hardcoded-metric-assign | `delta = 0.03` | Parâmetro de ajuste (gain) do controlador PID-like; constante de projeto, não mock. |
| 8 | `integration_loop/modulator.py:103` | hardcoded-metric-assign | `delta = -0.02` | Mesmo do item 7: ganho negativo para regime de baixa erro. |
| 9 | `kernel_hooks/ablation_modulator.py:372` | hardcoded-metric-assign | `base_max_tokens = 1536` | Constante de configuração do sampler; não é métrica simulada. |
| 10 | `orchestration/agent_orchestrator.py:366` | mock-keyword | `metrics instead of hardcoded values.` | Docstring diz que a função **retorna métricas honestas EM VEZ DE** hardcoded — é anti-mock. |
| 11 | `orchestration/agent_orchestrator.py:369` | mock-keyword | `métricas honestas em vez de valores hardcoded.` | Tradução PT do item 10. |
| 12 | `psychoanalysis/markov_blanket.py:4` | mock-keyword | `dynamics (poincare_markov_blanket.py + simulate_prior_conflict_hyperbolic.py,` | Comentário de proveniência do modelo; não executa simulação. |
| 13 | `psychoanalysis/markov_blanket.py:43` | mock-keyword | `# Sovereign constants (simulate_prior_conflict_hyperbolic.py —` | Comentário de proveniência das constantes; ver item 9 (SIMULAÇÃO real) para as próprias constantes. |
| 14 | `psychology/hawking_motivation.py:184` | random-synthetic-value | `if random.random() < self.correlation_strength:` | Algoritmo estocástico legítimo (preservação probabilística de correlações); `correlation_strength` é parâmetro real. |
| 15 | `psychology/hawking_motivation.py:222` | random-synthetic-value | `if random.random() < evap_prob:` | Algoritmo estocástico legítimo (evaporação probabilística); `evap_prob` deriva de score real (`evaporation_score`). |
| 16 | `safety/jail.py:11` | mock-keyword | `"""Check if a command is safe to run (real policy — no placeholder).` | Docstring afirma explicitamente **política real — sem placeholder**. |
| 17 | `server/erika_torch_server.py:8` | mock-keyword | `self-contained — the previous stub never loaded a model and the` | Comentário histórico: versão **anterior** era stub; esta versão carrega modelo real. |
| 18 | `server/erika_torch_server.py:15` | mock-keyword | `autocontido — o stub anterior nunca carregava modelo e o caminho` | Tradução PT do item 17. |

---

## 3. RESUMO NUMÉRICO

| Categoria | Contagem | % do Total |
|-----------|----------|------------|
| **SIMULAÇÃO/MOCK REAL** | 9 | 33.3% |
| **FALSO POSITIVO** | 18 | 66.7% |
| **Total** | 27 | 100% |

---

## 4. PRIORIZAÇÃO DE CORREÇÃO

| Prioridade | Itens | Racional |
|------------|-------|----------|
| **Crítica** | 2, 3, 4, 7, 8 | Fallbacks hardcoded vazam direto para telemetria/APIs de produção (affect, analyst, auditoria). |
| **Alta** | 1, 5, 6 | Randomização em dream, trust/Reviewer score inflados por default. |
| **Média** | 9 | Constantes do Markov blanket derivadas de simulação offline; afeta computação de Φ/IIT. |

---

## 5. OBSERVAÇÕES GERAIS

- A regra `mock-keyword` gerou 12 falsos positivos (44%) por detectar termos em comentários/docstrings que **descrevem** ou **negam** mocks, não os implementam.
- A regra `hardcoded-metric-dict/assign` flagou 5 itens legítimos (parâmetros de controle, valores iniciais de algoritmos) junto aos 4 mocks reais.
- A regra `random-synthetic-value` flagou 2 algoritmos estocásticos legítimos (Hawking motivation) junto ao 1 mock real (dream.py).
- Recomenda-se refinar as regras de detecção para ignorar: comentários, docstrings, parâmetros de algoritmos determinísticos/estocásticos com fonte real, e constantes de configuração declaradas.