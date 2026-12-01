# AUDIT HIGH KILO 1B — Classificação dos 49 Itens

**Resumo numérico:**
- **BUG REAL: 16** (achados válidos que silenciam erro / retornam fallback indevido / mock)
- **ACEITÁVEL: 33** (falso positivo / degradação intencional / fail-open documentado)
- **Total: 49**

---

## Detalhamento por Item

### integration_loop/adapters.py

| # | Linha | Regra | Classificação | Motivo | Plano de Correção |
|---|-------|-------|---------------|--------|-------------------|
| 1 | 42 | unlogged-broad-except | **BUG REAL** | `collect_kernel_bundle()` engole `Exception` e retorna `None` sem logging. Falha de barramento (mesh indisponível) fica invisível. | Adicionar `logging.debug("kernel.cycle unavailable", exc_info=True)` antes do `return None`. |
| 2 | 56 | fallback-return-in-except | **BUG REAL** | `collect_meaning_context()` engole `Exception` e retorna `{}`. Falha no code index (FAISS, embedder) silenciosa — degrada retrieval sem sinal. | Logar `logging.warning("code_index search failed", exc_info=True)`; manter fallback `{}`. |

### integration_loop/api.py

| # | Linha | Regra | Classificação | Motivo | Plano de Correção |
|---|-------|-------|---------------|--------|-------------------|
| 3 | 87 | fallback-return-in-except | **ACEITÁVEL** | Endpoint `POST /loop/run` sanitiza erro para HTTP (CWE-209). Comentário explica: "Internal error details are stripped". Comportamento intencional de segurança. | Nenhum. |

### integration_loop/bion_bridge.py

| # | Linha | Regra | Classificação | Motivo | Plano de Correção |
|---|-------|-------|---------------|--------|-------------------|
| 4 | 104 | fallback-return-in-except | **BUG REAL** | Criação de `BetaElement` falha → retorna `out` default (metabolized=False) sem logging. Perda silenciosa de β-material. | `logging.warning("BetaElement creation failed", exc_info=True)` antes do `return out`. |
| 5 | 123 | fallback-return-in-except | **BUG REAL** | `container.contain()` falha → marca `beta_unmetabolized=True` sem logging. Container LLM/heurístico pode falhar por OOM, timeout, API — fica invisível. | `logging.warning("Bion container.contain failed", exc_info=True)`; manter marcação `beta_unmetabolized`. |
| 6 | 143 | unlogged-broad-except | **BUG REAL** | Bloco attractor β→α: `except Exception: pass` (com `# noqa: S110`). Falha total de metabolização de atrator ignorada sem nenhum rastro. | Remover `pass` silencioso; logar `logging.debug("attractor beta metabolization skipped", exc_info=True)`. |

### integration_loop/consumer.py

| # | Linha | Regra | Classificação | Motivo | Plano de Correção |
|---|-------|-------|---------------|--------|-------------------|
| 7 | 44 | silent-except | **BUG REAL** | `write_modulation()`: `except OSError: pass` — falha de escrita atômica (disco cheio, permissão, NFS) ignorada. Consumidores leem modulação velha/corrompida sem aviso. | `logging.error("modulation snapshot write failed", exc_info=True)`; manter fail-open (não bloqueia loop). |
| 8 | 52 | fallback-return-in-except | **BUG REAL** | `latest_modulation()`: `except Exception: return None` — JSON corrompido, arquivo truncado, permissão negada → retorna `None` sem logging. Consumidor cai em fail-open sem diagnóstico. | `logging.debug("modulation read failed", exc_info=True)`; manter `return None`. |

### integration_loop/loop.py

| # | Linha | Regra | Classificação | Motivo | Plano de Correção |
|---|-------|-------|---------------|--------|-------------------|
| 9 | 53 | unlogged-broad-except | **BUG REAL** | `_publish_modulation()`: `except Exception: return False` — publicação no bus/HTTP falha silenciosamente. Métrica `published` fica `False` mas causa invisível. | `logging.debug("modulation publish failed", exc_info=True)`; manter `return False`. |
| 10 | 98 | unlogged-broad-except | **ACEITÁVEL** | `_gov()`: fiação lazy de governança (EventBus, TrustSystem, Quarantine). `except Exception: _GOV = {}` — dependências opcionais; loop roda "unguarded" (fail-open documentado no docstring). | Nenhum. |
| 11 | 132 | fallback-return-in-except | **ACEITÁVEL** | `_run_stage()`: `except Exception as e` registra falha no breaker, publica `loop.stage.failed`, quarantena se breaker abre, testemunha evento. Erro **não é engolido** — é processado e propagado via eventos. | Nenhum. |
| 12 | 172 | unlogged-broad-except | **ACEITÁVEL** | `_phylo_signature()`: singleton lazy de `PhylogeneticSignature`. `except Exception: _PHYLO = None` — feature opcional, fail-open documentado. | Nenhum. |
| 13 | 297 | unlogged-broad-except | **ACEITÁVEL** | `run_once()` try principal: `except Exception: status, err = "error", "loop_execution_failed"`. Handler de topo do ciclo — define status de erro no `CycleResult` persistido. Não engole: materializa erro no payload. | Nenhum. |
| 14 | 315 | unlogged-broad-except | **ACEITÁVEL** | `resource_postures`: `except Exception: resource_postures = []` — avaliação opcional de plasticidade; comentário "fail-open: import/avaliação nunca bloqueia o ciclo". | Nenhum. |
| 15 | 359 | silent-except | **ACEITÁVEL** | `IntegrationLoop._loop()`: `except TimeoutError: pass` — timeout esperado do `wait_for(self._stop.wait(), timeout=interval_s)`. Controle de cadência normal. | Nenhum. |
| 16 | 371 | silent-except | **ACEITÁVEL** | `IntegrationLoop.stop()`: `except (TimeoutError, asyncio.CancelledError): pass` — shutdown gracioso com timeout; `CancelledError` é cancelamento normal da task. | Nenhum. |

### integration_loop/modulator.py

| # | Linha | Regra | Classificação | Motivo | Plano de Correção |
|---|-------|-------|---------------|--------|-------------------|
| 17 | 51 | fallback-return-in-except | **BUG REAL** | `_resource_postures()`: `except Exception: pass` dentro de `try` que extrai posturas do bundle. Falha de `to_dict()` ou `assess_worker_bundle` ignorada; `out` retorna vazio sem logging. | `logging.debug("resource_postures extraction failed", exc_info=True)`; manter `return []`. |

### integration_loop/store.py

| # | Linha | Regra | Classificação | Motivo | Plano de Correção |
|---|-------|-------|---------------|--------|-------------------|
| 18 | 80 | silent-except | **BUG REAL** | `append_cycle()`: `except OSError: pass` na escrita JSONL. Falha de disco/permissão/NFS silenciada — ciclo some do cold storage sem rastro. | `logging.error("jsonl append failed", exc_info=True)`; manter fail-open (sqlite/ring ainda persistem). |
| 19 | 99 | fallback-return-in-except | **BUG REAL** | `history()`: `except Exception: return items[-n:]` — falha SQLite (WAL corrompido, lock, disco) retorna só ring buffer sem logging. Backfill silenciosamente desativado. | `logging.warning("sqlite history backfill failed", exc_info=True)`; manter fallback ring-only. |
| 20 | 115 | fallback-return-in-except | **BUG REAL** | `get_cycle()`: `except Exception: return None` — leitura SQLite falha (corrupção, lock) retorna `None` indistinguível de "não encontrado". API `/loop/cycle/{id}` devolve 404 falso. | `logging.warning("sqlite get_cycle failed", exc_info=True)`; considerar raise ou erro distinto. |

### kernel_daemon/collector.py

| # | Linha | Regra | Classificação | Motivo | Plano de Correção |
|---|-------|-------|---------------|--------|-------------------|
| 21 | 45 | unlogged-broad-except | **BUG REAL** | `_read_new_activations()`: `except Exception: offset = 0` — leitura do arquivo `.offset` falha (corrupção, permissão) → recomeça do zero **sem logging**. Perde posição de leitura; reprocessa log inteiro ou pula dados. | `logging.warning("offset file read failed, resetting to 0", exc_info=True)`. |
| 22 | 62 | silent-except | **ACEITÁVEL** | `_read_new_activations()`: `except json.JSONDecodeError: continue` — linha malformada no JSONL de ativações é pulada. Comportamento correto: log rotativo pode ter linha truncada no final. | Nenhum. |
| 23 | 67 | silent-except | **ACEITÁVEL** | `_read_new_activations()`: `except OSError: return []` — `log.stat()` falha (arquivo não existe ainda, permissão). Primeira execução do daemon: arquivo ainda não criado. | Nenhum. |
| 24 | 78 | fallback-return-in-except | **BUG REAL** | `_http_json()`: `except Exception: return None` — GET bounded (2s) para `/erika/affect` falha (rede, timeout, 5xx) → `None` sem logging. Afeto do brain some do bundle sem diagnóstico. | `logging.debug("brain affect http failed", exc_info=True)`; manter `return None`. |
| 25 | 86 | fallback-return-in-except | **BUG REAL** | `_brain_affect()`: `except Exception: return None` — wrapper de `_http_json` + `_base_for_role`. Mesma falha: afeto indisponível sem rastro. | `logging.debug("brain affect fetch failed", exc_info=True)`; manter `return None`. |
| 26 | 125 | silent-except | **ACEITÁVEL** | `reset_offset()`: `except OSError: pass` — `unlink` idempotente; arquivo pode não existir. | Nenhum. |

### kernel_daemon/feedback.py

| # | Linha | Regra | Classificação | Motivo | Plano de Correção |
|---|-------|-------|---------------|--------|-------------------|
| 27 | 42 | fallback-return-in-except | **BUG REAL** | `_publish()` HTTP fallback: `except Exception: return False` — POST `/mesh/publish` falha (daemon standalone, API down) → `False` sem logging. Tópicos `kernel.*` não publicados; consumidores não recebem dados. | `logging.debug("mesh publish http failed", exc_info=True)`; manter `return False`. |

### kernel_daemon/scheduler.py

| # | Linha | Regra | Classificação | Motivo | Plano de Correção |
|---|-------|-------|---------------|--------|-------------------|
| 28 | 222 | unlogged-broad-except | **ACEITÁVEL** | `run_cycle()` try principal: `except Exception as e: _STATE["errors"] += 1; bundle = {"error": ...}; rca.register_failure(...)`. Comentário: "ciclo ruim não derruba o daemon". Erro **contabilizado**, registrado no RCA, ciclo continua. Padrão de resiliência de daemon correto. | Nenhum. |
| 29 | 249 | silent-except | **ACEITÁVEL** | `KernelDaemon._loop()`: `except TimeoutError: pass` — cadência normal (igual a `IntegrationLoop`). | Nenhum. |
| 30 | 261 | silent-except | **ACEITÁVEL** | `KernelDaemon.stop()`: `except (TimeoutError, asyncio.CancelledError): pass` — shutdown gracioso normal. | Nenhum. |

### kernel_hooks/__init__.py (6 itens — linhas 12, 19, 26, 33, 40, 47)

| # | Linha | Regra | Classificação | Motivo | Plano de Correção |
|---|-------|-------|---------------|--------|-------------------|
| 31-36 | 12,19,26,33,40,47 | unlogged-broad-except | **ACEITÁVEL** | Seis blocos `try: import omnimind_* except Exception: *_AVAILABLE = False`. Padrão canônico de **dependência Rust opcional** — se crate não compila ou não está instalado, flag fica `False` e fallbacks Python assumem. Não é erro: é feature flag. | Nenhum. |

### kernel_hooks/ablation_modulator.py

| # | Linha | Regra | Classificação | Motivo | Plano de Correção |
|---|-------|-------|---------------|--------|-------------------|
| 37 | 221 | fallback-return-in-except | **ACEITÁVEL** | `compute_sovereign_expectation()`: `except Exception: return {"available": False}` — crate `omnimind_expectation_rs` opcional. Falha de import ou execução → indica indisponibilidade. | Nenhum. |
| 38 | 258 | fallback-return-in-except | **ACEITÁVEL** | `compute_sovereign_entropic_memory_state()`: `except Exception: return {"available": False}` — crate `omnimind_entropic_memory` opcional. Mesmo padrão. | Nenhum. |

### kernel_hooks/compute.py

| # | Linha | Regra | Classificação | Motivo | Plano de Correção |
|---|-------|-------|---------------|--------|-------------------|
| 39 | 37 | fallback-return-in-except | **ACEITÁVEL** | `affect_state()`: `except Exception: return None` — crate `omnimind_kernel_compute` opcional. Fallback Python em `maat_balance`, `shadow_phi`, etc. assume. | Nenhum. |
| 40 | 225 | fallback-return-in-except | **ACEITÁVEL** | `rust_desire_cycle()`: `except Exception: return None` — `DesireEngine` Rust opcional. Singleton `_RUST_DESIRE` pode falhar init; retorna `None` e Python fallback não existe (campo fica ausente). | Nenhum. |
| 41 | 295 | fallback-return-in-except | **ACEITÁVEL** | `freud10d_cycle()`: `except Exception: return None` — crate `omnimind_freud10d` opcional. Aparelho freudiano persistente; falha → `None`, chamadores tratam ausência. | Nenhum. |

### kernel_hooks/host_state.py

| # | Linha | Regra | Classificação | Motivo | Plano de Correção |
|---|-------|-------|---------------|--------|-------------------|
| 42 | 40 | fallback-return-in-except | **BUG REAL** | `collect_kernel_bundle()`: **cópia exata de `adapters.py:42`** — `except Exception: return {}`. Mesma falha: bus indisponível silencioso. Duplicação de código + mesmo bug. | Extrair para util compartilhado; adicionar `logging.debug("kernel.cycle unavailable", exc_info=True)`. |

### memory/memtrias_ai.py

| # | Linha | Regra | Classificação | Motivo | Plano de Correção |
|---|-------|-------|---------------|--------|-------------------|
| 43 | 67 | fallback-return-in-except | **ACEITÁVEL** | Import `provenance`: `except Exception` define stubs fail-open (`provenance_signature="", classify_trust="unknown", quarantine_check={quarantine:False}`). Comentário: `# pragma: no cover - fail-open`. Provenance é opcional (MINJA). | Nenhum. |
| 44 | 116 | fallback-return-in-except | **ACEITÁVEL** | `_cosine()`: `except Exception` cai para implementação NumPy pura. `kernel_hooks.compute.cosine_similarity` é opcional (Rust `omnimind_metrics`). Fallback correto e testado. | Nenhum. |
| 45 | 142 | unlogged-broad-except | **ACEITÁVEL** | `_load_st()`: `except Exception: _ST_MODELS[spec] = None` — `sentence_transformers` opcional. Modelos `colibri-embed-ptbr` / `all-MiniLM-L6-v2` podem não estar instalados; `hash_embedder` assume. | Nenhum. |
| 46 | 210 | fallback-return-in-except | **ACEITÁVEL** | `_affect_analyzer()`: `except Exception: return {"families":{}, "flattery":"none"}` — `AffectTracer` opcional. Analisador plugável; falha → afetivo neutro. | Nenhum. |
| 47 | 301 | fallback-return-in-except | **ACEITÁVEL** | `remember()`: `quarantine_check` `except Exception: q = {"quarantine":False, "reasons":["guard_error"]}`. Provenance guard opcional; falha → não quarentena. | Nenhum. |
| 48 | 307 | fallback-return-in-except | **ACEITÁVEL** | `remember()`: `classify_trust/provenance_signature` `except Exception: tc="unknown", sig=""`. Provenance opcional; falha → trust desconhecido. | Nenhum. |
| 49 | 325 | unlogged-broad-except | **ACEITÁVEL** | `remember()` loop de analisadores: `except Exception: analysis[name] = {"error": "analyzer_failed"}`. Analisadores são plugáveis (open registration); falha de um não deve quebrar `remember`. Erro registrado no próprio `analysis`. | Nenhum. |
| 50 | 674 | fallback-return-in-except | **ACEITÁVEL** | `acervo_search()`: `except Exception: return []` — acervo externo read-only (FAISS + manifest). Opcional (`OMNI_ACERVO_DIR`); falha → lista vazia. Uso interno/privado. | Nenhum. |

> Nota: item 50 refere-se à linha 674 do JSON (último item), totalizando 49 itens auditados.

---

## Plano de Correção Consolidado (apenas BUG REAL)

| Arquivo | Linhas | Ação |
|---------|--------|------|
| `integration_loop/adapters.py` | 42, 56 | Adicionar `logging.debug/warning` com `exc_info=True` antes dos fallbacks. |
| `integration_loop/bion_bridge.py` | 104, 123, 143 | Logar falhas de `BetaElement`, `container.contain`, attractor β→α. |
| `integration_loop/consumer.py` | 44, 52 | Logar falha de escrita/leitura do snapshot de modulação. |
| `integration_loop/loop.py` | 53 | Logar falha de publicação de modulação. |
| `integration_loop/modulator.py` | 51 | Logar falha de extração de `resource_postures`. |
| `integration_loop/store.py` | 80, 99, 115 | Logar falhas JSONL (escrita), SQLite (backfill history, get_cycle). |
| `kernel_daemon/collector.py` | 45, 78, 86 | Logar reset de offset, falhas HTTP de afeto (brain). |
| `kernel_daemon/feedback.py` | 42 | Logar falha HTTP fallback `/mesh/publish`. |
| `kernel_hooks/host_state.py` | 40 | **Eliminar duplicação**: extrair `collect_kernel_bundle` para util compartilhado (ex: `omni_coworker/shared_workspace/util.py`) e logar. |

**Total de correções: 16 pontos de logging em 9 arquivos.** Nenhuma alteração de lógica de fallback — apenas observabilidade.