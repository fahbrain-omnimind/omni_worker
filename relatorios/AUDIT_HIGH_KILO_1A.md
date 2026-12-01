# AUDIT HIGH — KILO 1A (somente-leitura)

**Total de itens:** 50  
**BUG REAL:** 5  
**ACEITÁVEL:** 45  
&nbsp;&nbsp;&nbsp;• falso positivo: 5  
&nbsp;&nbsp;&nbsp;• degradação intencional: 38  
&nbsp;&nbsp;&nbsp;• comportamento correto: 2

---

## 1. app.py:220 — MOCK_SIMULATED (mock-keyword)
**Classificação:** ACEITÁVEL (falso positivo)  
**Motivo:** Comentário explicativo: "docs/dashboard.html virou stub de redirect — não servir aqui". Não há código de mock/simulação; apenas documenta decisão de arquitetura (redirect stub não servido).  
**Plano:** Nenhum.

## 2. cli.py:29 — TRY_EXCEPT (fallback-return-in-except)
**Classificação:** ACEITÁVEL (degradação intencional)  
**Motivo:** Entry-point CLI `serve()` — em falha de `uvicorn.run`, imprime erro e retorna código 1. Comportamento correto para CLI principal.  
**Plano:** Nenhum.

## 3. cli.py:51 — TRY_EXCEPT (unlogged-broad-except)
**Classificação:** ACEITÁVEL (degradação intencional)  
**Motivo:** Função `doctor()` — diagnostica dependências; cada import falho é registrado em `checks` com `"ERROR: {e}"`. A função **nunca falha** (retorna 0), apenas reporta.  
**Plano:** Nenhum.

## 4. cli.py:58 — TRY_EXCEPT (unlogged-broad-except)
**Classificação:** ACEITÁVEL (degradação intencional)  
**Motivo:** `doctor()` — falha ao obter `kernel_status()` registrada como `"ERROR: {e}"` em `checks`. Mesmo padrão do item 3.  
**Plano:** Nenhum.

## 5. cli.py:78 — TRY_EXCEPT (unlogged-broad-except)
**Classificação:** ACEITÁVEL (degradação intencional)  
**Motivo:** `doctor()` — health check dos brains (analyst/executor); falha registrada como `"down ({base})"`. Função não lança.  
**Plano:** Nenhum.

## 6. activation_beta/attractor.py:190 — TRY_EXCEPT (fallback-return-in-except)
**Classificação:** ACEITÁVEL (degradação intencional)  
**Motivo:** `glial_gate()` — safety gate de geração. Em erro, respeita `OMNI_GATE_FAIL_CLOSED`: fail-closed (bloqueia) ou fail-open (permite). Comportamento configurável e intencional.  
**Plano:** Nenhum.

## 7. activation_beta/dendritic_scan.py:194 — TRY_EXCEPT (fallback-return-in-except)
**Classificação:** BUG REAL  
**Motivo:** `scan_file()` — em erro de parsing/loading de `.npz`, retorna `None` **sem logging**. Chamador recebe `None` indistinguível de "arquivo vazio/processado". Silencia falha de I/O ou formato.  
**Plano:** Adicionar `logging.warning("scan_file failed: %s", f, exc_info=True)` antes de `return None`.

## 8. activation_beta/framing_detector.py:38 — TRY_EXCEPT (fallback-return-in-except)
**Classificação:** BUG REAL  
**Motivo:** `_load()` — falha ao carregar centroides (`np.load`) retorna `None` silenciosamente. Classificador downstream recebe `None` e propaga `None` sem indicar causa (arquivo ausente, corrompido, permissão).  
**Plano:** Logar `logging.error("centroids load failed: %s", _CENTROIDS_PATH, exc_info=True)` e retornar `None`.

## 9. activation_beta/framing_detector.py:83 — TRY_EXCEPT (fallback-return-in-except)
**Classificação:** BUG REAL  
**Motivo:** `classify_latest()` — falha ao glob/load do sidecar mais recente retorna `None` sem logging. Indistinguível de "nenhum arquivo".  
**Plano:** Logar `logging.warning("classify_latest failed in %s", step_dir, exc_info=True)`.

## 10. activation_beta/hidden_spectral.py:79 — TRY_EXCEPT (fallback-return-in-except)
**Classificação:** BUG REAL  
**Motivo:** `_eff_rank()` — falha ao stackear vetores por camada retorna `None` silencioso. Perda de diagnóstico de entropia/espectro sem rastro.  
**Plano:** Logar `logging.debug("_eff_rank failed for layer %d", layer, exc_info=True)` (debug level pois é feature opcional).

## 11. activation_beta/phi_layer.py:94 — TRY_EXCEPT (unlogged-broad-except)
**Classificação:** ACEITÁVEL (degradação intencional)  
**Motivo:** Import opcional de `hidden_spectral.spectral_features`; falha → `spectral = {}` e continua computando `phi_breadth`/`phi_temporal_mi`. Feature graciosa.  
**Plano:** Nenhum.

## 12. activation_beta/spiking_glial.py:100 — TRY_EXCEPT (silent-except)
**Classificação:** ACEITÁVEL (degradação intencional)  
**Motivo:** `_raw_signal()` — tenta múltiplas chaves num dict; `TypeError/ValueError` ao converter para float → tenta próxima chave. Último fallback `return 0.0`. Extração best-effort com default sensato.  
**Plano:** Nenhum.

## 13. activation_beta/spiking_glial.py:148 — TRY_EXCEPT (silent-except)
**Classificação:** ACEITÁVEL (degradação intencional)  
**Motivo:** Parsing opcional de campos `pressure`/`stress` no item; falha de conversão → `pass` (ignora esse item). Campo opcional, não crítico.  
**Plano:** Nenhum.

## 14. activation_beta/spiking_glial.py:182 — TRY_EXCEPT (fallback-return-in-except)
**Classificação:** ACEITÁVEL (degradação intencional)  
**Motivo:** `glial_gate()` — mesmo padrão do item 6: safety gate com `OMNI_GATE_FAIL_CLOSED`. Fail-open por default (disponibilidade), fail-closed opcional.  
**Plano:** Nenhum.

## 15. agency/affect_tracer.py:277 — TRY_EXCEPT (fallback-return-in-except)
**Classificação:** ACEITÁVEL (degradação intencional)  
**Motivo:** `classify_turn()` — chamada LLM opcional (`brain_chat`); falha → `None` e caller usa fallback extrativo. LLM é enhancement, não crítico.  
**Plano:** Nenhum.

## 16. agency/curiosity.py:66 — TRY_EXCEPT (unlogged-broad-except)
**Classificação:** ACEITÁVEL (degradação intencional)  
**Motivo:** Síntese LLM opcional; falha → `synthesis = None` e `source = "extractive"`. Retorna resultado honesto com `source` indicando fallback.  
**Plano:** Nenhum.

## 17. agency/dream.py:36 — TRY_EXCEPT (fallback-return-in-except)
**Classificação:** ACEITÁVEL (degradação intencional)  
**Motivo:** `_load_mark()` — falha ao ler marca d'água → retorna `0.0` (processa todos os registros). Default seguro, reprocessa em vez de pular.  
**Plano:** Nenhum.

## 18. agency/dream.py:45 — TRY_EXCEPT (fallback-return-in-except)
**Classificação:** ACEITÁVEL (degradação intencional)  
**Motivo:** `_save_mark()` — falha ao persistir marca → `pass` silencioso. Marca é otimização (high-water mark); falha apenas causa reprocessamento no próximo ciclo, não perda de dados.  
**Plano:** Nenhum.

## 19. agency/dream.py:67 — TRY_EXCEPT (fallback-return-in-except)
**Classificação:** ACEITÁVEL (degradação intencional)  
**Motivo:** `_weave_dream()` — LLM opcional; falha → `pass` e usa fallback extrativo (`" | ".join(...)`). Retorna `source = "extractive"`.  
**Plano:** Nenhum.

## 20. agency/dream.py:85 — TRY_EXCEPT (fallback-return-in-except)
**Classificação:** ACEITÁVEL (degradação intencional)  
**Motivo:** `metabolize()` — falha ao obter `memtrias` → retorna dict com `"reason": str(e)` e `"source": "unavailable"`. Erro **reportado** no payload de retorno.  
**Plano:** Nenhum.

## 21. agency/dream.py:172 — TRY_EXCEPT (unlogged-broad-except)
**Classificação:** ACEITÁVEL (degradação intencional)  
**Motivo:** `dream_cycle()` — LLM opcional (`brain_chat`); falha → `dream_text = None` e usa fallback extrativo. Mesma lógica do item 19.  
**Plano:** Nenhum.

## 22. agency/dream.py:186 — TRY_EXCEPT (fallback-return-in-except)
**Classificação:** BUG REAL  
**Motivo:** `dream_cycle()` — falha ao gravar no witness log (`witness_event`) → `pass` **silencioso**. Witness é log de auditoria imutável; falha de escrita deve ser logada (pelo menos warning).  
**Plano:** Substituir `pass` por `logging.warning("witness_event failed for dream_cycle", exc_info=True)`.

## 23. agency/dunker.py:43 — TRY_EXCEPT (fallback-return-in-except)
**Classificação:** ACEITÁVEL (degradação intencional)  
**Motivo:** `_families_from_kernel()` — falha ao extrair famílias do kernel_state → retorna `[]`. Estrutura de retorno mantida (`families=[]`), caller continua.  
**Plano:** Nenhum.

## 24. agency/dunker.py:70 — TRY_EXCEPT (unlogged-broad-except)
**Classificação:** ACEITÁVEL (degradação intencional)  
**Motivo:** `_load_canonical_dunker()` — estratégia 1 (vendored) falha → `pass` e tenta próxima. Cadeia de fallback com múltiplas tentativas; silêncio esperado em cada etapa falha.  
**Plano:** Nenhum.

## 25. agency/dunker.py:101 — TRY_EXCEPT (fallback-return-in-except)
**Classificação:** ACEITÁVEL (degradação intencional)  
**Motivo:** Estratégia final (package import) falha → retorna `(None, None)`. Caller trata `compute_fn is None` e retorna `status="unavailable"` com reason explicativo.  
**Plano:** Nenhum.

## 26. agency/dunker.py:146 — TRY_EXCEPT (fallback-return-in-except)
**Classificação:** ACEITÁVEL (degradação intencional)  
**Motivo:** `dunker_architecture()` — falha na computação canônica → retorna dict com `status="error"`, `reason="computation_failed"`, `error_type=type(e).__name__`. Erro **totalmente reportado** no payload.  
**Plano:** Nenhum.

## 27. agency/witness.py:77 — TRY_EXCEPT (unlogged-broad-except)
**Classificação:** ACEITÁVEL (degradação intencional)  
**Motivo:** `write_witness()` — falha ao computar provenance → `prov = {"signature": "", "trust_class": "unknown"}`. Registro **ainda é escrito** (provenance best-effort). Não silencia o evento principal.  
**Plano:** Nenhum.

## 28. agents/_llm.py:37 — TRY_EXCEPT (fallback-return-in-except)
**Classificação:** ACEITÁVEL (degradação intencional)  
**Motivo:** `_soma_inject()` — injeção de telemetria SOMA opcional; falha → retorna `messages` original sem injeção. Não bloqueia chat.  
**Plano:** Nenhum.

## 29. agents/_llm.py:109 — TRY_EXCEPT (fallback-return-in-except)
**Classificação:** ACEITÁVEL (degradação intencional)  
**Motivo:** `brain_chat()` — função central de chamada LLM; falha → retorna `None`. **Todos os callers** (DebugAgent, CodeAgent, ReviewerAgent, etc.) verificam `None` e têm fallbacks explícitos. Contrato claro.  
**Plano:** Nenhum.

## 30. agents/_llm.py:133 — TRY_EXCEPT (fallback-return-in-except)
**Classificação:** ACEITÁVEL (falso positivo)  
**Motivo:** Linha 133 do arquivo é `if start < 0 or end <= start:` — **não há try/except**. Auditoria detectou padrão em linha adjacente (linha 109) e deslocou. `brain_chat_json` chama `brain_chat` (item 29) e trata `None` corretamente.  
**Plano:** Nenhum (ferramenta de auditoria gerou falso positivo por proximidade).

## 31. agents/bus.py:43 — TRY_EXCEPT (unlogged-broad-except)
**Classificação:** ACEITÁVEL (degradação intencional)  
**Motivo:** Verificação de disponibilidade do módulo canônico `src.agentes.agent_protocol`; falha → `_canonical_available = False`. Check de disponibilidade, não erro.  
**Plano:** Nenhum.

## 32. agents/code_agent.py:45 — TRY_EXCEPT (fallback-return-in-except)
**Classificação:** ACEITÁVEL (degradação intencional)  
**Motivo:** `get_trust()` — falha ao obter trust system → retorna `0.9` (default alto). Trust é heurística; default conservador.  
**Plano:** Nenhum.

## 33. agents/debug_agent.py:24 — MOCK_SIMULATED (mock-keyword)
**Classificação:** ACEITÁVEL (falso positivo)  
**Motivo:** Comentário na docstring: "falls back to a stub payload when the backend is down." Documenta comportamento de fallback real (linha 46: `brain_chat_json(...) or {}`), não é mock/simulação de dados.  
**Plano:** Nenhum.

## 34. agents/debug_agent.py:26 — MOCK_SIMULATED (mock-keyword)
**Classificação:** ACEITÁVEL (falso positivo)  
**Motivo:** Mesmo item 33, versão pt-BR: "cai em payload stub quando o backend está fora." Comentário apenas.  
**Plano:** Nenhum.

## 35. agents/external_cli_agent.py:178 — TRY_EXCEPT (fallback-return-in-except)
**Classificação:** ACEITÁVEL (degradação intencional)  
**Motivo:** `_parse_json()` — falha ao extrair JSON da saída do CLI → retorna `None`. Caller trata `None` (ex: linha 179). Parse best-effort.  
**Plano:** Nenhum.

## 36. agents/external_cli_agent.py:224 — TRY_EXCEPT (unlogged-broad-except)
**Classificação:** ACEITÁVEL (degradação intencional)  
**Motivo:** `_kill_process_group()` — best-effort kill de process group; falha no `killpg` → tenta `proc.kill()`; falha novamente → `pass`. Cleanup de subprocesso, não crítico.  
**Plano:** Nenhum.

## 37. agents/external_cli_agent.py:246 — MOCK_SIMULATED (mock-keyword)
**Classificação:** ACEITÁVEL (falso positivo)  
**Motivo:** Comentário: "Registered CLIs are defined by env (no hardcoded keys in code). The..." — explica design (config via env), não mock.  
**Plano:** Nenhum.

## 38. agents/external_cli_agent.py:492 — TRY_EXCEPT (fallback-return-in-except)
**Classificação:** ACEITÁVEL (degradação intencional)  
**Motivo:** `ACPClient.available()` — check de disponibilidade do SDK `acp`; falha no import → `False`. Check booleano, silêncio esperado.  
**Plano:** Nenhum.

## 39. agents/external_cli_agent.py:510 — TRY_EXCEPT (fallback-return-in-except)
**Classificação:** ACEITÁVEL (degradação intencional)  
**Motivo:** `ACPClient.run()` — falha no `asyncio.run(_spawn())` → retorna dict com `"ok": False`, `"stderr": f"acp_error: {exc}"`, `"exit": -1`. Erro **totalmente reportado** no payload de retorno.  
**Plano:** Nenhum.

## 40. agents/external_cli_agent.py:637 — TRY_EXCEPT (fallback-return-in-except)
**Classificação:** ACEITÁVEL (degradação intencional)  
**Motivo:** `_ACPSessionHandler._inside_cwd()` — resolução de caminho realpath; falha → `False` (deny conservativo). Segurança: em erro de path, nega acesso.  
**Plano:** Nenhum.

## 41. agents/external_cli_agent.py:724 — TRY_EXCEPT (unlogged-broad-except)
**Classificação:** ACEITÁVEL (degradação intencional)  
**Motivo:** `ExternalCLIAgent.__init__` — criação de `CLICircuitBreaker` opcional; falha → `self.circuit_breaker = None` com comentário "fail-open: breaker ausente não bloqueia". Circuit breaker é proteção extra, não requisito.  
**Plano:** Nenhum.

## 42. agents/external_cli_agent.py:764 — TRY_EXCEPT (fallback-return-in-except)
**Classificação:** ACEITÁVEL (degradação intencional)  
**Motivo:** `execute()` — check `circuit_breaker.is_available()`; falha → `pass` (ignora breaker). Fail-open intencional: breaker não deve bloquear execução se estiver quebrado.  
**Plano:** Nenhum.

## 43. agents/external_cli_agent.py:808 — TRY_EXCEPT (fallback-return-in-except)
**Classificação:** ACEITÁVEL (degradação intencional)  
**Motivo:** `execute()` — registro de sucesso/falha no circuit breaker; falha → `pass`. Breaker é best-effort; falha de telemetria não afeta execução principal.  
**Plano:** Nenhum.

## 44. agents/reviewer_agent.py:56 — TRY_EXCEPT (unlogged-broad-except)
**Classificação:** ACEITÁVEL (degradação intencional)  
**Motivo:** `review()` — LLM opcional (`brain_chat`); falha → `llm_verdict = None` e usa análise estática (fallback nos `issues`/`suggestions` já coletados). Retorna `llm: False` honesto.  
**Plano:** Nenhum.

## 45. audit/immutable_audit.py:111 — TRY_EXCEPT (silent-except)
**Classificação:** ACEITÁVEL (comportamento correto)  
**Motivo:** `_get_latest_hash()` — leitura de JSONL (append-only); `json.JSONDecodeError` em linha malformada → `continue` (pula linha). **Comportamento correto** para JSONL: linhas corruptas são ignoradas, hash do último evento válido é retornado.  
**Plano:** Nenhum.

## 46. brain/affect.py:50 — TRY_EXCEPT (fallback-return-in-except)
**Classificação:** ACEITÁVEL (degradação intencional)  
**Motivo:** `derive_affect_from_mps()` — falha ao computar affect a partir de MPS → retorna `derive_affect()` (versão sem args com defaults `phi=0.25, psi=0.25, sigma=0.1, epsilon=0.15`). Defaults seguros.  
**Plano:** Nenhum.

## 47. brain/server.py:60 — TRY_EXCEPT (fallback-return-in-except)
**Classificação:** ACEITÁVEL (degradação intencional)  
**Motivo:** Endpoint `/unload` — falha no POST ao brain → retorna `{"role": role, "status": "error", "reason": type(e).__name__}`. Erro **reportado** no response JSON.  
**Plano:** Nenhum.

## 48. brain/server.py:71 — TRY_EXCEPT (fallback-return-in-except)
**Classificação:** ACEITÁVEL (degradação intencional)  
**Motivo:** Endpoint `/reload` — mesmo padrão do item 47: erro reportado no response.  
**Plano:** Nenhum.

## 49. brain/server.py:237 — TRY_EXCEPT (unlogged-broad-except)
**Classificação:** ACEITÁVEL (degradação intencional)  
**Motivo:** Endpoint `/chat` — falha ao obter `memtrias` → `mem = None` e continua sem memória. Memória é opcional (recall/log/acervo/symbolic).  
**Plano:** Nenhum.

## 50. brain/server.py:347 — TRY_EXCEPT (unlogged-broad-except)
**Classificação:** ACEITÁVEL (comportamento correto)  
**Motivo:** Endpoint `/health` (agregado) — falha no health check de cada role → `out[role] = {"status": "down", "base": base}`. **Comportamento correto**: health check deve reportar "down" em falha, não lançar.  
**Plano:** Nenhum.

---

## Resumo de Ações Requeridas (BUG REAL)

| Item | Arquivo:Linha | Ação Concreta |
|------|---------------|---------------|
| 7 | activation_beta/dendritic_scan.py:194 | Adicionar `logging.warning("scan_file failed: %s", f, exc_info=True)` antes de `return None` |
| 8 | activation_beta/framing_detector.py:38 | Adicionar `logging.error("centroids load failed: %s", _CENTROIDS_PATH, exc_info=True)` |
| 9 | activation_beta/framing_detector.py:83 | Adicionar `logging.warning("classify_latest failed in %s", step_dir, exc_info=True)` |
| 10 | activation_beta/hidden_spectral.py:79 | Adicionar `logging.debug("_eff_rank failed for layer %d", layer, exc_info=True)` |
| 22 | agency/dream.py:186 | Substituir `pass` por `logging.warning("witness_event failed for dream_cycle", exc_info=True)` |

**Total de correções:** 5 (todas adição de logging em falhas silenciosas)