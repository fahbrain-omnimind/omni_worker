# AUDIT HIGH 2A2 — Read-only Audit of 24 HIGH Severity Items

**Total items:** 24  
**BUG REAL:** 11  
**ACEITÁVEL:** 13  

---

| Arquivo:Linha | Regra | Classificação | Motivo | Plano |
|---|---|---|---|---|
| swap_scheduler.py:96 | unlogged-broad-except | BUG REAL | `except Exception` no bloco de modulação falha em silêncio (`self.state["modulation"] = None`) sem logar erro; falha de integração com feedback.loop fica invisível. | Adicionar `logger.debug("modulation failed: %s", e)` antes do fallback. |
| swap_scheduler.py:106 | unlogged-broad-except | BUG REAL | `except Exception` em `_executor_activations()` retorna `None` sem log; falha de saúde do executor fica oculta, prejudicando busy detection. | Logar `logger.debug("executor health check failed: %s", e)` antes de `return None`. |
| swap_scheduler.py:118 | unlogged-broad-except | BUG REAL | `except Exception` no POST `/erika/unload` define `ok=False` sem log; erro de rede/servidor não rastreado. | Logar `logger.warning("unload POST failed: %s", e)` antes de `ok=False`. |
| swap_scheduler.py:132 | unlogged-broad-except | BUG REAL | `except Exception` no POST `/erika/reload` define `ok=False` sem log; falha de reload silenciosa. | Logar `logger.warning("reload POST failed: %s", e)` antes de `ok=False`. |
| bion_alpha_function.py:45 | fallback-return-in-except | ACEITÁVEL | Fallback deliberado: `_default_llm_symbolize` retorna `str(raw_data)` como última instância; loga `debug` com o erro. Comportamento esperado de cadeia de fallback LLM→MiniLM→heurístico. | Nenhum — manter fallback documentado. |
| bion_alpha_function.py:78 | fallback-return-in-except | ACEITÁVEL | `transform()` retorna `None` em erro com `logger.error`; falha propagada via retorno `None` (contrato da API). Log existe. | Nenhum — padrão válido para função de transformação. |
| bion_alpha_function.py:120 | unlogged-broad-except | BUG REAL | `except Exception` no cálculo de `entropy_factor` define `1.0` sem log; erro em `neutrosophic_triplet` fica invisível. | Adicionar `logger.debug("entropy_factor fallback: %s", e)`. |
| container_contained.py:197 | fallback-return-in-except | ACEITÁVEL | `_degraded_reverie` loga `logger.exception("Degraded reverie falhou")` com stack trace completo; retorna `None` apenas em falha total do caminho degradado. Log adequado. | Nenhum. |
| bion_symbolizer.py:73 | unlogged-broad-except | ACEITÁVEL | `_content_hash` falha no `json.dumps` → usa `str(raw_data)`; fallback benigno p/ hash de cache, sem impacto semântico. | Nenhum. |
| bion_symbolizer.py:96 | fallback-return-in-except | ACEITÁVEL | `_cosine_similarity` tenta `kernel_hooks.compute.cosine_similarity` → cai para implementação numpy; loga `debug` no nível superior (`_allmini_fallback:139`). Arquitetura de fallback explícita. | Nenhum. |
| bion_symbolizer.py:168 | fallback-return-in-except | ACEITÁVEL | `_brain_symbolize` retorna `None` em erro de `brain_chat`; loga `debug`; chamador (`_symbolize_worker`) trata `None` e prossegue p/ próximo fallback. Cadeia LLM→MiniLM→heurístico funcionando. | Nenhum. |
| bion_symbolizer.py:186 | fallback-return-in-except | ACEITÁVEL | `_symbolize_worker` captura erro no worker thread, loga `debug`, retorna `_simple_fallback`; garante que `symbolize()` nunca retorne `None`. Contrato cumprido. | Nenhum. |
| bion_symbolizer.py:227 | fallback-return-in-except | ACEITÁVEL | `BionAsyncSymbolizer.symbolize` em timeout/erro de future retorna `_allmini_fallback`; loga implícito via fallback; comportamento assíncrono correto. | Nenhum. |
| freudian_apparatus_numpy.py:68 | fallback-return-in-except | ACEITÁVEL | `to_numpy` tenta conversão torch→numpy→list/dict; em falha total retorna input original `x` (fail-open para helper de conveniência). Sem efeito colateral. | Nenhum. |
| markov_blanket.py:4 | mock-keyword | ACEITÁVEL | Comentário documental citando arquivo soberano de origem (`poincare_markov_blanket.py + simulate_prior_conflict_hyperbolic.py`); não é mock no código. | Nenhum. |
| markov_blanket.py:43 | mock-keyword | ACEITÁVEL | Constantes soberanas documentadas (`# DO NOT tune: they reproduce the livro §19/B§9 simulation`); valores calibrados, não simulados. | Nenhum. |
| markov_blanket.py:44 | mock-keyword | ACEITÁVEL | Mesmo item anterior — continuação do comentário de calibração. | Nenhum. |
| mesh_464d.py:44 | fallback-return-in-except | ACEITÁVEL | `sqlite_conn` retorna `None` em falha de conexão/arquivo; padrão fail-open explícito p/ anchor opcional; chamador trata `None`. | Nenhum. |
| mesh_464d.py:168 | fallback-return-in-except | ACEITÁVEL | `read_anchor` retorna `None` em qualquer erro SQL/IO; loga implícito via retorno; anchor é opcional (fail-open). | Nenhum. |
| desire_engine.py:169 | fallback-return-in-except | ACEITÁVEL | `ingest_observables` retorna `self.lack_of_being` atual se `_ingest` falha; estado preservado, sem perda; log ausente mas fallback é estado corrente. | Opcional: adicionar `logger.debug("ingest_observables fallback: %s", e)`. |
| desire_engine.py:193 | fallback-return-in-except | ACEITÁVEL | `epsilon_desire` retorna `self.epsilon_desire_value` atual se `compute_epsilon_desire` falha; valor anterior mantido. | Opcional: adicionar `logger.debug("epsilon_desire fallback: %s", e)`. |
| desire_engine.py:218 | unlogged-broad-except | BUG REAL | `compute` define `intensity=0.0` em qualquer exceção na comparação target/current; erro de tipo/dado oculto, retorna desejo nulo. | Adicionar `logger.warning("desire compute failed: %s", e)` antes de `intensity=0.0`. |
| hawking_motivation.py:75 | fallback-return-in-except | ACEITÁVEL | `_dt` retorna `datetime.now(UTC)` em falha de parse ISO; fallback seguro p/ timestamp, não mascara erro de negócio. | Nenhum. |
| hawking_motivation.py:184 | random-synthetic-value | BUG REAL | `random.random()` em `_extract_correlations` decide quais correlações preservar na evaporação; introduz não-determinismo em lógica de persistência de conhecimento. | Substituir por hash determinístico (ex.: `hash(corr_id) % 1000 < threshold`). |