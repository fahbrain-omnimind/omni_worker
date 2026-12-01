# Auditoria HIGH — 2A1 (Read-Only)

**Total itens:** 25  
**BUG REAL:** 5  
**ACEITÁVEL:** 20  

---

| Arquivo:Linha | Regra | Classificação | Motivo | Plano |
|---|---|---|---|---|
| memory/memtrias_ai.py:699 | fallback-return-in-except | ACEITÁVEL | `_acervo_faiss_search` — busca vetorial opcional; retornar `[]` em falha é fail-open documentado (linha 705-707). Falta logging. | Adicionar `logger.warning` antes do `return []`. |
| memory/memtrias_ai.py:739 | fallback-return-in-except | ACEITÁVEL | `_acervo_lexical_search` — fallback léxico opcional; `[]` é comportamento seguro. Falta logging. | Adicionar `logger.warning` antes do `return []`. |
| memory/provenance.py:25 | unlogged-broad-except | BUG REAL | `provenance_signature` engole erro de encoding e usa `b""` — gera hash determinístico mas vazio, mascarando falhas de serialização. | Logar exceção + re-raise ou retornar sentinela explícita (`"encoding_error"`). |
| memory/provenance.py:41 | fallback-return-in-except | ACEITÁVEL | `classify_trust` retorna `"unknown"` em falha — classificação defensiva aceitável. Falta logging. | Adicionar `logger.debug` com a exceção. |
| memory/provenance.py:51 | unlogged-broad-except | ACEITÁVEL | `quarantine_check` trata `decode` de bytes non-UTF-8 propositalmente (anexa `"non_utf8_bytes"`). `except Exception` é amplo demais mas comportamento é intencional. | Trocar para `except UnicodeDecodeError` e logar. |
| memory/provenance.py:63 | unlogged-broad-except | ACEITÁVEL | Guarda externa de `quarantine_check` retorna `["guard_error"]` — fail-safe para função de segurança. Falta logging. | Adicionar `logger.error` com traceback. |
| narrative/lalangue.py:92 | fallback-return-in-except | ACEITÁVEL | `_cosine` cai para cálculo manual se hook de kernel (`cosine_similarity`) indisponível — degradação graciosa de otimização. | Adicionar `logger.debug` informando fallback. |
| narrative/phylogenetic_signature.py:183 | fallback-return-in-except | ACEITÁVEL | `ingest_from_activation_windows` — docstring linha 177: "Fail-open: sem features, não faz nada". Retornar contagem atual é design intencional. | Adicionar `logger.debug` informando que features indisponíveis. |
| narrative/phylogenetic_signature.py:342 | fallback-return-in-except | ACEITÁVEL | `load` retorna `False` em falha de leitura/parse — sinaliza falha de carregamento corretamente. Falta logging. | Adicionar `logger.warning` com detalhe da exceção. |
| orchestration/agent_orchestrator.py:52 | fallback-return-in-except | ACEITÁVEL | `_load_stall` retorna `0` se arquivo de estado ausente/corrompido — default seguro para contador de stall. Falta logging. | Adicionar `logger.debug` se arquivo não existe, `logger.warning` se corrompido. |
| orchestration/agent_orchestrator.py:180 | unlogged-broad-except | ACEITÁVEL | Judge 1 captura exceção e registra erro no resultado (`judges.append` com `reason`) — erro não é engolido, vai para output. | OK; considerar logar também para observabilidade. |
| orchestration/agent_orchestrator.py:191 | unlogged-broad-except | ACEITÁVEL | Import opcional de `latest_modulation`; `_rec = None` desliga modulação — feature flag gracioso. | Adicionar `logger.debug` se import falhar. |
| orchestration/agent_orchestrator.py:203 | unlogged-broad-except | ACEITÁVEL | `_role_up` health-check retorna `False` assumindo role down — fail-safe correto para orquestração. | Adicionar `logger.debug` com exceção. |
| orchestration/agent_orchestrator.py:357 | fallback-return-in-except | ACEITÁVEL | `_module_exists` retorna `False` se `importlib` falhar — verificação de existência, `False` é resposta correta. | Adicionar `logger.debug` se especificado. |
| orchestration/agent_orchestrator.py:366 | mock-keyword | ACEITÁVEL | Comentário "metrics instead of hardcoded values" — documenta propósito da auditoria real, não é mock/simulação. | Nenhum — falso positivo do scanner. |
| orchestration/agent_orchestrator.py:369 | mock-keyword | ACEITÁVEL | Comentário pt-BR "métricas honestas em vez de valores hardcoded" — mesma documentação acima. | Nenhum — falso positivo do scanner. |
| orchestration/agent_orchestrator.py:379 | unlogged-broad-except | ACEITÁVEL | `run_auduit` carrega task opcional; `task = {}` em falha permite auditoria prosseguir com defaults. | Adicionar `logger.warning` se task_path existe mas falha parse. |
| orchestration/agent_orchestrator.py:415 | unlogged-broad-except | ACEITÁVEL | Leitura de arquivo de fonte; `""` vazio permite AST continuar nos demais arquivos — degradação parcial aceitável. | Adicionar `logger.warning` com path do arquivo. |
| orchestration/agent_orchestrator.py:553 | unlogged-broad-except | ACEITÁVEL | `execute_task` obtém `prompt_suffix` opcional; `""` default não quebra execução. | Adicionar `logger.debug` se modulação indisponível. |
| orchestration/governance.py:148 | unlogged-broad-except | BUG REAL | `_load` trust scores: engole exceção e zera `self._scores = {}` — perde scores persistidos silenciosamente. | Logar `logger.error` + preservar scores em memória ou re-raise. |
| orchestration/governance.py:157 | unlogged-broad-except | BUG REAL | `_save_scores` falha escrita atômica; `pass` após cleanup de tmp — falha de persistência silenciosa. | Logar `logger.error` + considerar re-raise ou retry. |
| orchestration/governance.py:286 | unlogged-broad-except | BUG REAL | `_save` quarantine records: mesmo padrão — falha de persistência de quarentena engolida. | Logar `logger.error` + re-raise (quarentena é crítico). |
| orchestration/governance.py:476 | fallback-return-in-except | BUG REAL | `CircuitBreaker._read_store` retorna `{}` em falha — estado de circuit breaker perdido, gate pode abrir indevidamente. | Logar `logger.error` + re-raise ou fallback com estado "closed" explícito. |
| orchestration/governance.py:610 | unlogged-broad-except | ACEITÁVEL | `MetricsCollector.__init__` fallback para engine local se canonical indisponível — degradação graciosa documentada. | Adicionar `logger.info` informando uso de fallback. |
| orchestration/swap_scheduler.py:48 | fallback-return-in-except | ACEITÁVEL | `_executor_activations` retorna `None` se health-check falhar — `None` sinaliza "unreachable" corretamente para scheduler. | Adicionar `logger.debug` com exceção. |

---

## Resumo por Categoria

| Categoria | BUG REAL | ACEITÁVEL | Total |
|---|---|---|---|
| fallback-return-in-except | 1 | 11 | 12 |
| unlogged-broad-except | 4 | 7 | 11 |
| mock-keyword | 0 | 2 | 2 |
| **Total** | **5** | **20** | **25** |

> **Nota:** A contagem acima considera "BUG REAL" apenas onde a ausência de logging/propagação causa perda de estado crítico, mascara falhas de persistência, ou viola fail-safe de segurança (governance/provenance). Itens com fail-open documentado ou degradação graciosa intencional são ACEITÁVEL, porém **todos** carecem de logging — recomendado adicionar `logger.{debug,warning,error}` conforme criticidade.