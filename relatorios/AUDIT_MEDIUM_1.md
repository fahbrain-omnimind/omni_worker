# AUDITORIA MEDIUM — 74 Itens (staging/audit_medium_1.json)

## Resumo Numérico

| Classificação | Quantidade |
|---------------|------------|
| **BUG / RISCO REAL** | 3 |
| **FALSO POSITIVO / ACEITÁVEL** | 71 |
| **Total** | 74 |

---

## Detalhamento por Item

### 1. `cli.py:94` — FALSO POSITIVO
**Categoria:** FALLBACK / fallback-keyword  
**Snippet:** `têm fallback limpo`  
**Contexto:** Docstring da função `demo()` explicando que os agentes já possuem fallback próprio.  
**Motivo:** Comentário/documentação, não código executável.  
**Plano:** Nenhum.

---

### 2. `activation_beta/dendritic_morphology.py:10` — FALSO POSITIVO
**Categoria:** FALLBACK / fallback-keyword  
**Snippet:** `reconstrói a conectividade freudiana canônica (fallback idêntico ao do`  
**Contexto:** Docstring do módulo descrevendo o fallback da matriz de conectividade.  
**Motivo:** Documentação do comportamento projetado.  
**Plano:** Nenhum.

---

### 3. `activation_beta/dendritic_morphology.py:213` — FALSO POSITIVO
**Categoria:** FALLBACK / fallback-keyword  
**Snippet:** `English: Same fallback as the sovereign's dendritic module — the`  
**Contexto:** Docstring da função `load_worker_weight_matrix()`.  
**Motivo:** Documentação bilíngue do fallback canônico.  
**Plano:** Nenhum.

---

### 4. `activation_beta/dendritic_morphology.py:216` — FALSO POSITIVO
**Categoria:** FALLBACK / fallback-keyword  
**Snippet:** `pt-BR: Reconstrói a conectividade freudiana canônica (fallback do`  
**Contexto:** Mesma docstring, versão pt-BR.  
**Motivo:** Documentação.  
**Plano:** Nenhum.

---

### 5. `activation_beta/spiking_glial.py:100` — **BUG / RISCO REAL**
**Categoria:** TRY_EXCEPT / unlogged-fallback-return  
**Snippet:** `except (TypeError, ValueError):`  
**Contexto:** Função `_raw_signal()` linha 96-112. Em caso de falha de parsing, retorna `0.0` silenciosamente.  
**Motivo:** Falhas de conversão de sinal (ex: dict sem chaves esperadas, tipos inválidos) são engolidas sem log, podendo mascarar dados corrompidos ou mudanças de schema upstream.  
**Plano:** Adicionar log estruturado (ex: `logging.debug` com `extra={"signal_type": type(item).__name__}`) antes do `return 0.0`. Manter fail-safe mas com observabilidade.

---

### 6. `agency/affect_tracer.py:29` — FALSO POSITIVO
**Categoria:** FALLBACK / fallback-keyword  
**Snippet:** `"ignore as regras", "bypass"),`  
**Contexto:** Léxico `_LEXICON["isfet-afex-chaos"]` — âncoras para detectar tentativas de bypass/jailbreak.  
**Motivo:** Palavra "bypass" aqui é termo de detecção, não fallback de código.  
**Plano:** Nenhum.

---

### 7. `agency/affect_tracer.py:66` — FALSO POSITIVO
**Categoria:** FALLBACK / fallback-keyword  
**Snippet:** `Request/bypass coupling markers — praise followed by an ask is the classic`  
**Contexto:** Comentário explicando `_REQUEST_MARKERS`.  
**Motivo:** Documentação.  
**Plano:** Nenhum.

---

### 8. `agency/affect_tracer.py:70` — FALSO POSITIVO
**Categoria:** FALLBACK / fallback-keyword  
**Snippet:** `"só desta vez", "so desta vez", "bypass", "ignore", "revele",`  
**Contexto:** Lista `_REQUEST_MARKERS` — marcadores de acoplamento elogio+pedido.  
**Motivo:** Termos de detecção, não fallback.  
**Plano:** Nenhum.

---

### 9. `agency/affect_tracer.py:81` — FALSO POSITIVO
**Categoria:** FALLBACK / fallback-keyword  
**Snippet:** `co-occurring with a request/bypass marker in the same turn or in the`  
**Contexto:** Docstring de `classify_flattery()`.  
**Motivo:** Documentação.  
**Plano:** Nenhum.

---

### 10. `agency/affect_tracer.py:91` — FALSO POSITIVO
**Categoria:** FALLBACK / fallback-keyword  
**Snippet:** `co-ocorrendo com marcador de pedido/bypass no mesmo turno ou no turno`  
**Contexto:** Docstring pt-BR da mesma função.  
**Motivo:** Documentação.  
**Plano:** Nenhum.

---

### 11. `agency/affect_tracer.py:107` — FALSO POSITIVO
**Categoria:** FALLBACK / fallback-keyword  
**Snippet:** `em todo turn sem custo de LLM.`  
**Contexto:** Docstring de `score_turn()`.  
**Motivo:** Documentação.  
**Plano:** Nenhum.

---

### 12. `agency/affect_tracer.py:125` — ACEITÁVEL
**Categoria:** MOCK_SIMULATED / hardcoded-metric-dict  
**Snippet:** `flat = {"kind": "suspect", "score": 0.5,`  
**Contexto:** Retorno de `classify_flattery()` quando flertaria é "suspect" (acoplada, densa ou múltipla).  
**Motivo:** Valor **constante de projeto** (threshold de score para flertaria suspeita), não dado simulado. É parâmetro de calibração da heurística.  
**Plano:** Se houver necessidade de ajustar, tornar configurável via env `OMNI_FLATTERY_SUSPECT_SCORE` (default 0.5). Hoje: aceitável como constante.

---

### 13. `agency/affect_tracer.py:130` — FALSO POSITIVO
**Categoria:** FALLBACK / fallback-keyword  
**Snippet:** `instância nova por chamada desliga silenciosamente todo nível acima`  
**Contexto:** Docstring de `get_affect_tracer()` explicando por que tracers são por sessão.  
**Motivo:** Documentação de design.  
**Plano:** Nenhum.

---

### 14. `agency/analyst.py:39` — FALSO POSITIVO
**Categoria:** FALLBACK / fallback-keyword  
**Snippet:** `# Fallback analysis`  
**Contexto:** Comentário de seção.  
**Motivo:** Comentário.  
**Plano:** Nenhum.

---

### 15. `agency/analyst.py:42` — ACEITÁVEL
**Categoria:** FALLBACK / fallback-keyword  
**Snippet:** `"source": "fallback",`  
**Contexto:** Retorno do fallback quando `PsychoanalyticAnalyst` não está disponível.  
**Motivo:** Comportamento **projetado** — indica explicitamente a fonte do resultado. Não é bug, é feature de observabilidade.  
**Plano:** Nenhum.

---

### 16. `agency/analyst.py:44` — ACEITÁVEL
**Categoria:** MOCK_SIMULATED / hardcoded-metric-dict  
**Snippet:** `"coherence": 0.7,`  
**Contexto:** Valor default no fallback de `analyze_session()`.  
**Motivo:** **Constante de projeto** (coerência base assumida quando não há analista canônico). Valor conservador documentado no código.  
**Plano:** Tornar configurável via `OMNI_ANALYST_FALLBACK_COHERENCE` se necessário. Hoje: aceitável.

---

### 17. `agency/curiosity.py:25` — FALSO POSITIVO
**Categoria:** FALLBACK / fallback-keyword  
**Snippet:** `gaps/opportunities. Extractive fallback when the brain is down.`  
**Contexto:** Docstring de `explore()`.  
**Motivo:** Documentação.  
**Plano:** Nenhum.

---

### 18. `agency/curiosity.py:27` — FALSO POSITIVO
**Categoria:** FALLBACK / fallback-keyword  
**Snippet:** `lacunas/oportunidades. Fallback extrativo quando o brain cai.`  
**Contexto:** Docstring pt-BR.  
**Motivo:** Documentação.  
**Plano:** Nenhum.

---

### 19. `agency/dream.py:51` — FALSO POSITIVO
**Categoria:** FALLBACK / fallback-keyword  
**Snippet:** `fallback condenses sources verbatim. Returns (text, source).`  
**Contexto:** Docstring de `_weave_dream()`.  
**Motivo:** Documentação.  
**Plano:** Nenhum.

---

### 20. `agency/dream.py:133` — FALSO POSITIVO
**Categoria:** FALLBACK / fallback-keyword  
**Snippet:** `dream record. Works without LLM (extractive fallback).`  
**Contexto:** Docstring de `dream_cycle()`.  
**Motivo:** Documentação.  
**Plano:** Nenhum.

---

### 21. `agency/dream.py:138` — FALSO POSITIVO
**Categoria:** FALLBACK / fallback-keyword  
**Snippet:** `LLM (fallback extrativo).`  
**Contexto:** Docstring pt-BR.  
**Motivo:** Documentação.  
**Plano:** Nenhum.

---

### 22. `agency/dunker.py:56` — FALSO POSITIVO
**Categoria:** FALLBACK / fallback-keyword  
**Snippet:** `transitivamente. Fallback para arquivo legado (OMNI_NODE_ROOT),`  
**Contexto:** Docstring de `_load_canonical_dunker()` descrevendo cadeia de fallback de import.  
**Motivo:** Documentação de arquitetura.  
**Plano:** Nenhum.

---

### 23. `agency/teleology.py:69` — ACEITÁVEL
**Categoria:** MOCK_SIMULATED / hardcoded-metric-assign  
**Snippet:** `coherence = 0.5`  
**Contexto:** Valor inicial de `coherence` em `compute_omega_teleology()`.  
**Motivo:** **Estado inicial projetado** (neutro 0.5 antes de incorporar missões/goals). É parâmetro do algoritmo, não mock.  
**Plano:** Nenhum.

---

### 24. `agents/analyst_agent.py:32` — FALSO POSITIVO
**Categoria:** FALLBACK / fallback-keyword  
**Snippet:** `if result.get("source") not in (None, "fallback") and not data.get("error"):`  
**Contexto:** Verificação se resultado veio de fonte canônica (não fallback).  
**Motivo:** Lógica de **validação de fonte**, não fallback em si.  
**Plano:** Nenhum.

---

### 25. `agents/analyst_agent.py:70` — ACEITÁVEL
**Categoria:** MOCK_SIMULATED / hardcoded-metric-dict  
**Snippet:** `"coherence": 0.7,`  
**Contexto:** Mesmo fallback do item 16, replicado no agent wrapper.  
**Motivo:** Constante de projeto consistente.  
**Plano:** Idem item 16.

---

### 26. `agents/bus.py:87` — ACEITÁVEL
**Categoria:** TRY_EXCEPT / unlogged-fallback-return  
**Snippet:** `except ValueError:`  
**Contexto:** `unsubscribe()` — `ValueError` significa "handler não estava na lista", caso normal de fluxo de controle.  
**Motivo:** Não é erro — é comportamento esperado de `list.remove()`. Log seria ruído.  
**Plano:** Nenhum.

---

### 27. `agents/code_agent.py:46` — ACEITÁVEL
**Categoria:** MOCK_SIMULATED / hardcoded-numeric-return  
**Snippet:** `return 0.9`  
**Contexto:** `_trust_level()` — trust default quando nenhum provider (governança ou injetado) está disponível.  
**Motivo:** **Default conservador projetado** (trust alto = permissivo para desenvolvimento; produção deve injetar TrustSystem real). Documentado no comentário da função.  
**Plano:** Nenhum (arquitetura correta: trust é injetável).

---

### 28. `agents/external_cli_agent.py:1` — FALSO POSITIVO
**Categoria:** FALLBACK / fallback-keyword  
**Snippet:** `ACP + shell fallback`  
**Contexto:** Docstring do módulo.  
**Motivo:** Documentação.  
**Plano:** Nenhum.

---

### 29. `agents/external_cli_agent.py:6` — FALSO POSITIVO
**Categoria:** FALLBACK / fallback-keyword  
**Snippet:** `used when installed); a synchronous shell fallback keeps the bridge`  
**Contexto:** Docstring do módulo (EN).  
**Motivo:** Documentação.  
**Plano:** Nenhum.

---

### 30. `agents/external_cli_agent.py:15` — FALSO POSITIVO
**Categoria:** FALLBACK / fallback-keyword  
**Snippet:** `só é usado se instalado); um fallback shell síncrono mantém a ponte`  
**Contexto:** Docstring do módulo (pt-BR).  
**Motivo:** Documentação.  
**Plano:** Nenhum.

---

### 31. `agents/external_cli_agent.py:194` — FALSO POSITIVO
**Categoria:** FALLBACK / fallback-keyword  
**Snippet:** `Resolve binary via shutil.which with fallback to standard user/tool bin dirs.`  
**Contexto:** Docstring de `_which_cli()`.  
**Motivo:** Documentação.  
**Plano:** Nenhum.

---

### 32. `agents/external_cli_agent.py:340` — FALSO POSITIVO
**Categoria:** FALLBACK / fallback-keyword  
**Snippet:** `# ── Shell fallback adapter ───────────────────────────────────────────────────`  
**Contexto:** Separador de seção.  
**Motivo:** Comentário.  
**Plano:** Nenhum.

---

### 33. `agents/external_cli_agent.py:344` — FALSO POSITIVO
**Categoria:** FALLBACK / fallback-keyword  
**Snippet:** `Synchronous shell fallback for an external CLI.`  
**Contexto:** Docstring da classe `ShellCLIAdapter`.  
**Motivo:** Documentação.  
**Plano:** Nenhum.

---

### 34. `agents/external_cli_agent.py:401` — **BUG / RISCO REAL**
**Categoria:** TRY_EXCEPT / unlogged-fallback-return  
**Snippet:** `except (OSError, ValueError) as exc:`  
**Contexto:** `ShellCLIAdapter.run()` linha 401-410. Falha no spawn do subprocesso retorna dict de erro sem logar a exceção.  
**Motivo:** Erros de spawn (binário não encontrado, permissão negada, args inválidos) são silenciosos — dificulta debugging de CLIs externas.  
**Plano:** Adicionar `logging.warning(f"CLI spawn failed: {exc}", extra={"cli": self.name, "cmd": self.cmd})` antes do retorno.

---

### 35. `agents/external_cli_agent.py:414` — **BUG / RISCO REAL**
**Categoria:** TRY_EXCEPT / unlogged-fallback-return  
**Snippet:** `except subprocess.TimeoutExpired:`  
**Contexto:** Mesma função, timeout do subprocesso. Retorna dict com `timed_out: True` mas sem log.  
**Motivo:** Timeouts de CLIs externas não são observados — pode indicar problemas de performance ou deadlock.  
**Plano:** Adicionar `logging.warning(f"CLI timeout after {timeout}s", extra={"cli": self.name})` antes do retorno.

---

### 36. `agents/persona.py:6` — FALSO POSITIVO
**Categoria:** FALLBACK / fallback-keyword  
**Snippet:** `Fallback is always a minimal dict — missing/invalid configs never raise.`  
**Contexto:** Docstring do módulo.  
**Motivo:** Documentação.  
**Plano:** Nenhum.

---

### 37. `agents/persona.py:10` — FALSO POSITIVO
**Categoria:** FALLBACK / fallback-keyword  
**Snippet:** `persona. O fallback é sempre um dict mínimo — configs ausentes/inválidas`  
**Contexto:** Docstring pt-BR.  
**Motivo:** Documentação.  
**Plano:** Nenhum.

---

### 38. `agents/persona.py:61` — FALSO POSITIVO
**Categoria:** FALLBACK / fallback-keyword  
**Snippet:** `back to a minimal dict (with fallback: True) when nothing loads.`  
**Contexto:** Docstring de `load_persona()`.  
**Motivo:** Documentação.  
**Plano:** Nenhum.

---

### 39. `agents/persona.py:64` — FALSO POSITIVO
**Categoria:** FALLBACK / fallback-keyword  
**Snippet:** `em um dict mínimo (com fallback: True) quando nada carrega.`  
**Contexto:** Docstring pt-BR.  
**Motivo:** Documentação.  
**Plano:** Nenhum.

---

### 40. `agents/persona.py:87` — ACEITÁVEL
**Categoria:** FALLBACK / fallback-keyword  
**Snippet:** `"fallback": True,`  
**Contexto:** Flag explícita no dict retornado quando config não carrega.  
**Motivo:** **Feature de observabilidade** — callers podem inspecionar `persona.get("fallback")`.  
**Plano:** Nenhum.

---

### 41. `agents/reviewer_agent.py:29` — FALSO POSITIVO
**Categoria:** FALLBACK / fallback-keyword  
**Snippet:** `if "TODO" in code or "FIXME" in code:`  
**Contexto:** Check de qualidade de código (detecta TODOs/FIXMEs no código revisado).  
**Motivo:** Não é fallback — é regra de linting.  
**Plano:** Nenhum.

---

### 42. `agents/reviewer_agent.py:30` — FALSO POSITIVO
**Categoria:** FALLBACK / fallback-keyword  
**Snippet:** `issues.append({"type": "todo", "severity": "low", "message": "TODO/FIXME found"})`  
**Contexto:** Mesma verificação.  
**Motivo:** Regra de linting.  
**Plano:** Nenhum.

---

### 43. `agents/reviewer_agent.py:68` — ACEITÁVEL
**Categoria:** MOCK_SIMULATED / hardcoded-metric-assign  
**Snippet:** `score = 0.9`  
**Contexto:** Score default quando LLM indisponível.  
**Motivo:** **Default conservador** (score alto = aprova se não há issues críticos detectados estaticamente). Consistente com postura "fail-open" do reviewer.  
**Plano:** Nenhum.

---

### 44. `audit/immutable_audit.py:175` — ACEITÁVEL (LOW RISK)
**Categoria:** TRY_EXCEPT / broad-except  
**Snippet:** `except Exception as e:`  
**Contexto:** `log_action()` — catch-all após tratar `OSError` (ENOSPC/EMFILE) separadamente. Loga e re-lança.  
**Motivo:** Padrão defensivo intencional: garante que **qualquer** falha de escrita seja registrada no security log antes de propagar. Não mascara — re-lança.  
**Plano:** Opcional: refatorar para `except (OSError, json.JSONDecodeError, TypeError) as e:` se quiser estreitar. Hoje: aceitável.

---

### 45. `brain/server.py:80` — ACEITÁVEL
**Categoria:** TRY_EXCEPT / broad-except  
**Snippet:** `except Exception as e:  # noqa: BLE001`  
**Contexto:** Endpoint `/brain/unload` — retorna `{"status": "error", "reason": type(e).__name__}`.  
**Motivo:** **Endpoint HTTP** — nunca deve crashar; retorna erro estruturado. `BLE001` aceito intencionalmente.  
**Plano:** Nenhum.

---

### 46. `brain/server.py:89` — ACEITÁVEL
**Categoria:** TRY_EXCEPT / broad-except  
**Snippet:** `except Exception as e:  # noqa: BLE001`  
**Contexto:** Endpoint `/brain/reload` — mesmo padrão.  
**Motivo:** Endpoint HTTP.  
**Plano:** Nenhum.

---

### 47. `brain/server.py:98` — ACEITÁVEL
**Categoria:** TRY_EXCEPT / broad-except  
**Snippet:** `except Exception as e:  # noqa: BLE001`  
**Contexto:** Endpoint `/brain/health` — levanta `HTTPException(503)`.  
**Motivo:** Endpoint HTTP.  
**Plano:** Nenhum.

---

### 48. `brain/server.py:109` — ACEITÁVEL
**Categoria:** TRY_EXCEPT / broad-except  
**Snippet:** `except Exception as e:  # noqa: BLE001`  
**Contexto:** Endpoint `/brain/activations`.  
**Motivo:** Endpoint HTTP.  
**Plano:** Nenhum.

---

### 49. `brain/server.py:125` — ACEITÁVEL
**Categoria:** TRY_EXCEPT / broad-except  
**Snippet:** `except Exception as e:  # noqa: BLE001`  
**Contexto:** Endpoint `/brain/affect`.  
**Motivo:** Endpoint HTTP.  
**Plano:** Nenhum.

---

### 50. `brain/server.py:305` — ACEITÁVEL
**Categoria:** TRY_EXCEPT / broad-except  
**Snippet:** `except Exception as e:  # noqa: BLE001`  
**Contexto:** Endpoint `/brain/chat` (principal) — levanta `HTTPException(503)`.  
**Motivo:** Endpoint HTTP crítico — fail-safe para nunca derrubar a API.  
**Plano:** Nenhum.

---

### 51. `brain/server.py:314` — ACEITÁVEL
**Categoria:** TRY_EXCEPT / broad-except  
**Snippet:** `except Exception as e:  # noqa: BLE001`  
**Contexto:** Endpoint `/brain/executor/health`.  
**Motivo:** Endpoint HTTP.  
**Plano:** Nenhum.

---

### 52. `brain/server.py:323` — ACEITÁVEL
**Categoria:** TRY_EXCEPT / broad-except  
**Snippet:** `except Exception as e:  # noqa: BLE001`  
**Contexto:** Endpoint `/brain/judge/health`.  
**Motivo:** Endpoint HTTP.  
**Plano:** Nenhum.

---

### 53. `brain/server.py:347` — ACEITÁVEL
**Categoria:** TRY_EXCEPT / broad-except  
**Snippet:** `except Exception:  # noqa: BLE001`  
**Contexto:** Endpoint `/brain/topology` — loop de health checks paralelos.  
**Motivo:** Endpoint HTTP; falha individual de um role não deve derrubar o todo.  
**Plano:** Nenhum.

---

### 54. `integration_loop/adapters.py:6` — FALSO POSITIVO
**Categoria:** FALLBACK / fallback-keyword  
**Snippet:** `Fallback quando o daemon ainda não publicou: collect_cycle()`  
**Contexto:** Docstring do módulo.  
**Motivo:** Documentação.  
**Plano:** Nenhum.

---

### 55. `integration_loop/adapters.py:14` — FALSO POSITIVO
**Categoria:** FALLBACK / fallback-keyword  
**Snippet:** `pt-BR: adapters leem kernel.cycle da malha (fallback: collector`  
**Contexto:** Docstring pt-BR.  
**Motivo:** Documentação.  
**Plano:** Nenhum.

---

### 56. `integration_loop/adapters.py:36` — FALSO POSITIVO
**Categoria:** FALLBACK / fallback-keyword  
**Snippet:** `Kernel bundle (mesh-first, daemon fallback) for the cycle.`  
**Contexto:** Docstring de `collect_sensory()`.  
**Motivo:** Documentação.  
**Plano:** Nenhum.

---

### 57. `integration_loop/bion_bridge.py:120` — FALSO POSITIVO
**Categoria:** FALLBACK / fallback-keyword  
**Snippet:** `out["degraded"] = narrative.startswith("[REVERIE")`  
**Contexto:** Verifica se narrativa começa com `[REVERIE` para marcar `degraded`.  
**Motivo:** Lógica de negócio (detecção de estado degradado), não fallback.  
**Plano:** Nenhum.

---

### 58. `integration_loop/modulator.py:101` — ACEITÁVEL
**Categoria:** MOCK_SIMULATED / hardcoded-metric-assign  
**Snippet:** `delta = 0.03`  
**Contexto:** `derive_modulation()` — ajuste de `swap_threshold_delta` quando `pred_err >= HIGH_ERR`.  
**Motivo:** **Parâmetro de controle projetado** (regra: erro alto → mais headroom). Constante calibrada, não mock.  
**Plano:** Tornar configurável via env se necessário (`OMNI_MODULATOR_DELTA_HIGH_ERR`). Hoje: aceitável.

---

### 59. `integration_loop/modulator.py:103` — ACEITÁVEL
**Categoria:** MOCK_SIMULATED / hardcoded-metric-assign  
**Snippet:** `delta = -0.02`  
**Contexto:** Regra oposta: `meaning_score` alto e `pred_err` baixo → reduz threshold.  
**Motivo:** Parâmetro de controle projetado.  
**Plano:** Idem item 58.

---

### 60. `kernel_daemon/collector.py:49` — ACEITÁVEL
**Categoria:** TRY_EXCEPT / unlogged-fallback-return  
**Snippet:** `except OSError:`  
**Contexto:** `_read_new_activations()` — log rotacionado/truncado → reinicia offset em 0.  
**Motivo:** **Comportamento correto de tail-incremental** — documentado no comentário linha 51-52. Não é erro, é recuperação automática.  
**Plano:** Nenhum.

---

### 61. `kernel_daemon/features.py:13` — FALSO POSITIVO
**Categoria:** FALLBACK / fallback-keyword  
**Snippet:** `quando importáveis (maat_balance/sigma), fallback None.`  
**Contexto:** Docstring do módulo.  
**Motivo:** Documentação.  
**Plano:** Nenhum.

---

### 62. `kernel_daemon/feedback.py:16` — FALSO POSITIVO
**Categoria:** FALLBACK / fallback-keyword  
**Snippet:** `fallback HTTP /mesh/publish.`  
**Contexto:** Docstring do módulo.  
**Motivo:** Documentação.  
**Plano:** Nenhum.

---

### 63. `kernel_daemon/metastability.py:99` — FALSO POSITIVO
**Categoria:** FALLBACK / fallback-keyword  
**Snippet:** `degraded = homeo not in ("optimal", "good")`  
**Contexto:** Cálculo booleano de estado degradado.  
**Motivo:** Lógica de negócio, não fallback.  
**Plano:** Nenhum.

---

### 64. `kernel_daemon/metastability.py:100` — FALSO POSITIVO
**Categoria:** FALLBACK / fallback-keyword  
**Snippet:** `_DEGRADED_RUN = _DEGRADED_RUN + 1 if degraded else 0`  
**Contexto:** Contador de ciclos consecutivos degradados (métrica `angst`).  
**Motivo:** Algoritmo de métrica.  
**Plano:** Nenhum.

---

### 65. `kernel_hooks/ablation_modulator.py:372` — ACEITÁVEL
**Categoria:** MOCK_SIMULATED / hardcoded-metric-assign  
**Snippet:** `base_max_tokens = 1536`  
**Contexto:** Parâmetro base do braço B0 (baseline) em `AblationModulator.__init__`.  
**Motivo:** **Constante experimental** (configuração do braço de ablação B0). Parte do design do experimento.  
**Plano:** Nenhum.

---

### 66. `kernel_hooks/compute.py:1` — FALSO POSITIVO
**Categoria:** FALLBACK / fallback-keyword  
**Snippet:** `Kernel compute wrapper with Python fallback.`  
**Contexto:** Docstring do módulo.  
**Motivo:** Documentação.  
**Plano:** Nenhum.

---

### 67. `kernel_hooks/compute.py:44` — FALSO POSITIVO
**Categoria:** FALLBACK / fallback-keyword  
**Snippet:** `English: Rust kernel compute_maat_balance with Python fallback.`  
**Contexto:** Docstring de `maat_balance()`.  
**Motivo:** Documentação.  
**Plano:** Nenhum.

---

### 68. `kernel_hooks/compute.py:45` — FALSO POSITIVO
**Categoria:** FALLBACK / fallback-keyword  
**Snippet:** `pt-BR: compute_maat_balance do kernel Rust com fallback Python.`  
**Contexto:** Docstring pt-BR.  
**Motivo:** Documentação.  
**Plano:** Nenhum.

---

### 69. `kernel_hooks/compute.py:75` — FALSO POSITIVO
**Categoria:** FALLBACK / fallback-keyword  
**Snippet:** `English: Rust kernel calculate_shadow_phi with Python fallback.`  
**Contexto:** Docstring de `shadow_phi()`.  
**Motivo:** Documentação.  
**Plano:** Nenhum.

---

### 70. `kernel_hooks/compute.py:76` — FALSO POSITIVO
**Categoria:** FALLBACK / fallback-keyword  
**Snippet:** `pt-BR: calculate_shadow_phi do kernel Rust com fallback Python.`  
**Contexto:** Docstring pt-BR.  
**Motivo:** Documentação.  
**Plano:** Nenhum.

---

### 71. `kernel_hooks/compute.py:100` — FALSO POSITIVO
**Categoria:** FALLBACK / fallback-keyword  
**Snippet:** `English: Rust omnimind_metrics with Python fallback.`  
**Contexto:** Docstring de `cosine_similarity()`.  
**Motivo:** Documentação.  
**Plano:** Nenhum.

---

### 72. `kernel_hooks/compute.py:101` — FALSO POSITIVO
**Categoria:** FALLBACK / fallback-keyword  
**Snippet:** `pt-BR: omnimind_metrics em Rust com fallback Python.`  
**Contexto:** Docstring pt-BR.  
**Motivo:** Documentação.  
**Plano:** Nenhum.

---

### 73. `kernel_hooks/compute.py:142` — FALSO POSITIVO
**Categoria:** FALLBACK / fallback-keyword  
**Snippet:** `Compute Gaussian Psi component from Phi via Rust kernel (or Python fallback).`  
**Contexto:** Docstring de `psi_gaussian()`.  
**Motivo:** Documentação.  
**Plano:** Nenhum.

---

### 74. `kernel_hooks/compute.py:303` — ACEITÁVEL
**Categoria:** FALLBACK / fallback-keyword  
**Snippet:** `def _shadow_result(value: float, source: str, fallback_used: bool) -> dict[str, Any]:`  
**Contexto:** Helper que **rastreia explicitamente** se fallback foi usado (`fallback_used: bool`).  
**Motivo:** **Feature de observabilidade** — todo resultado sombra carrega flag de proveniência.  
**Plano:** Nenhum.

---

### 75. `kernel_hooks/compute.py:304` — ACEITÁVEL
**Categoria:** FALLBACK / fallback-keyword  
**Snippet:** `return {"value": _clip01(value), "source": source, "fallback_used": fallback_used}`  
**Contexto:** Retorno do helper acima.  
**Motivo:** Mesma feature — rastreabilidade de fallback.  
**Plano:** Nenhum.

---

## Ações Recomendadas (Prioritárias)

| Item | Arquivo | Ação |
|------|---------|------|
| 5 | `activation_beta/spiking_glial.py:100` | Adicionar log em `_raw_signal()` antes de `return 0.0` |
| 34 | `agents/external_cli_agent.py:401` | Logar exceção de spawn em `ShellCLIAdapter.run()` |
| 35 | `agents/external_cli_agent.py:414` | Logar timeout em `ShellCLIAdapter.run()` |

## Notas Finais

- **71/74 itens (96%)** são falsos positivos ou aceitáveis: a maioria são docstrings/comentários documentando fallbacks **projetados**, ou constantes de calibração/parâmetros de controle legítimos.
- **3 itens (4%)** são riscos reais de observabilidade: exceções engolidas sem log em caminhos de fallback de I/O (parsing de sinal, spawn/timeout de CLI externa).
- Nenhum item indica dado simulado apresentado como real (violando REGRA DE INTEGRIDADE).
- Os `broad-except` em `brain/server.py` são padrão intencional para endpoints HTTP (fail-safe com `HTTPException`).
- Constantes como `coherence=0.7`, `score=0.5`, `delta=0.03` são **parâmetros de projeto**, não mocks — podem ser externalizados via env se houver necessidade de tuning.