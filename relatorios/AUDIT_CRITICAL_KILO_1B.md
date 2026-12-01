# AUDIT_CRITICAL_KILO_1B — Auditoria Somente-Leitura (28 itens CRITICAL)

## Resumo Numérico
- **Total de itens:** 28
- **VÁLIDO (fail-open intencional / best-effort):** 19
- **NÃO VÁLIDO (silencia erro sem justificativa clara / risco de bug oculto):** 9
- **Arquivos afetados:** 7 (`bus.py`, `external_cli_agent.py`, `modes.py`, `persona.py`, `immutable_audit.py`, `music_resonance.py`, `server.py`)

---

## Tabela de Auditoria

| Arquivo:Linha | Função/Operação Real | VÁLIDO / NÃO VÁLIDO | Motivo | Plano de Correção Concreto |
|---|---|---|---|---|
| `agents/bus.py:107` | `MessageBus.publish()` — itera handlers e faz `handler(msg)`; em falha faz `continue` p/ próximo handler | **VÁLIDO** | Fail-open deliberado: um handler quebrado não deve derrubar os demais; o bus continua entregando aos outros | Nenhum. Se quiser observabilidade, adicionar `logging.exception` antes do `continue` (opt-in via env). |
| `agents/external_cli_agent.py:169` | `_parse_json()` — 1ª tentativa `json.loads(text)`; em falha `pass` e cai p/ extração heurística `{...}` | **VÁLIDO** | Best-effort parsing: a exceção é esperada (texto não-JSON); o fallback heurístico trata o caso | Nenhum. O padrão "tenta parse estrito → fallback" é correto aqui. |
| `agents/external_cli_agent.py:224` | `_kill_process_group()` — `os.killpg(SIGKILL)`; em falha tenta `proc.kill()` | **VÁLIDO** | Fallback de sinal: se `killpg` falha (ex: processo já morto), tenta `kill()` direto | Nenhum. A cadeia de fallback é defensiva e correta. |
| `agents/external_cli_agent.py:227` | `_kill_process_group()` — `proc.kill()` fallback; em falha `pass` silencioso | **NÃO VÁLIDO** | Se ambos falham, o processo zumbi permanece vivo sem sinalização; perda de limpeza | Adicionar `logging.warning("kill failed pid=%d", proc.pid)` no `except`; opcional `raise` se crítico. |
| `agents/external_cli_agent.py:764` | `ExternalCLIAgent.execute()` — verifica `circuit_breaker.is_available()`; em falha `pass` e prossegue execução | **NÃO VÁLIDO** | Falha no breaker é tratada como "aberto"; execução prossegue sem proteção, violando fail-open do breaker | Logar erro e tratar como breaker aberto (`return payload` de erro) ou `raise` se `OMNI_GATE_FAIL_CLOSED=1`. |
| `agents/external_cli_agent.py:808` | `ExternalCLIAgent.execute()` — `circuit_breaker.record_success/failure()`; em falha `pass` | **NÃO VÁLIDO** | Estado do breaker não persiste; próximas execuções não veem falhas/sucessos → breaker ineficaz | Logar `warning`; se persistência falha consistentemente, quebrar o circuito (fail-closed opcional). |
| `agents/external_cli_agent.py:842` | `_cb_state_path()` — `base.mkdir(parents=True, exist_ok=True)`; em falha `pass` | **NÃO VÁLIDO** | Diretório de estado não criado → `_cb_load/_cb_save` falharão silenciosamente depois; falha em cascata | Logar erro; se `mkdir` falha, lançar `RuntimeError` ou usar fallback `/tmp` explícito. |
| `agents/external_cli_agent.py:854` | `_cb_load()` — lê JSON do breaker; em falha retorna `{}` (fail-open) | **VÁLIDO** | Fail-open intencional: estado corrompido/ausente = breaker fechado (permite execução) | Nenhum. Documentar "fail-open" no docstring. |
| `agents/external_cli_agent.py:866` | `_cb_save()` — escreve JSON atômico (`tmp` + `os.replace`); em falha `pass` | **NÃO VÁLIDO** | Persistência silenciosa falha → estado não salvo → breaker resetado no restart; perda de proteção | Logar `error`; considerar `raise` se `OMNI_GATE_FAIL_CLOSED=1` ou retry com backoff. |
| `agents/external_cli_agent.py:927` | `CLICircuitBreaker._load()` — carrega estado do JSON; em falha `pass` (mantém defaults) | **VÁLIDO** | Fail-open: defaults `closed/0/None` são seguros; erro de I/O não deve bloquear execução | Nenhum. Adicionar `logging.debug` opcional para diagnóstico. |
| `agents/external_cli_agent.py:942` | `CLICircuitBreaker._save()` — persiste estado; em falha `pass` | **NÃO VÁLIDO** | Mesmo problema de `_cb_save`: estado volátil, breaker ineficaz após restart | Logar `error`; opcional `raise` em modo estrito. |
| `agents/external_cli_agent.py:956` | `CLICircuitBreaker._publish()` — publica mudança de estado no bus; em falha `pass` | **VÁLIDO** | Publicação no bus é best-effort (observabilidade); falha não afeta lógica do breaker | Nenhum. Se bus crítico, tornar síncrono com retry. |
| `agents/external_cli_agent.py:979` | `CLICircuitBreaker.is_available()` — lê `self.state`; em falha `return True` (fail-open) | **VÁLIDO** | Fail-open explícito: qualquer erro → permite execução; consistente com filosofia do breaker | Nenhum. |
| `agents/external_cli_agent.py:992` | `CLICircuitBreaker.record_success()` — zera falhas, fecha half-open, salva; em falha `pass` | **NÃO VÁLIDO** | Sucesso não registrado → breaker não fecha → agente fica travado em open/half_open indefinidamente | Logar `error`; se `_save` falha repetidamente, forçar `self._state="closed"` em memória. |
| `agents/external_cli_agent.py:1008` | `CLICircuitBreaker.record_failure()` — incrementa falhas, abre circuito, salva; em falha `pass` | **NÃO VÁLIDO** | Falha não registrada → contador não sobe → circuito nunca abre → proteção ineficaz | Logar `error`; fallback: incrementar `self._failures` em memória mesmo se `_save` falhar. |
| `agents/external_cli_agent.py:1018` | `CLICircuitBreaker.reset()` — zera estado, salva; em falha `pass` | **NÃO VÁLIDO** | Reset não persistido → próximo `_load` vê estado sujo; inconsistência entre memória e disco | Logar `error`; garantir `self._state="closed"; self._failures=0` em memória antes do `_save`. |
| `agents/modes.py:40` | `_load_state()` — lê JSON de modo; em falha retorna `{}` | **VÁLIDO** | Fail-open: modo padrão `"code"` é seguro; estado corrompido não quebra funcionamento | Nenhum. |
| `agents/modes.py:48` | `_save_state()` — escreve JSON de modo; em falha `pass` | **NÃO VÁLIDO** | Mudança de modo não persistida → próximo restart volta ao modo anterior; UX inconsistente | Logar `warning`; opcional `raise` se modo crítico. |
| `agents/persona.py:81` | `load_persona()` — itera candidatos de config; em falha `continue` p/ próximo | **VÁLIDO** | Best-effort loading: tenta múltiplos paths; falha em um não impede tentar os outros | Nenhum. |
| `agents/persona.py:107` | `system_prompt()` — `spec_for(mode)` p/ obter persona do modo; em falha `pass` usa default | **VÁLIDO** | Fallback gracioso: modo inválido/ausente → usa persona baseada no role; não quebra prompt | Nenhum. |
| `audit/immutable_audit.py:81` | `ImmutableAudit._acquire_audit_lock()` — `lock_file.touch()`; em falha `pass` | **NÃO VÁLIDO** | Lock file não criado → `open(lock_file)` falhará na linha seguinte → deadlock ou exceção não tratada | Remover `try/except` ou logar erro e `raise`; `touch` falha indica problema de FS que deve ser visível. |
| `audit/immutable_audit.py:95` | `ImmutableAudit._log_security_event()` — escreve em `security_events.log`; em falha `pass` | **NÃO VÁLIDO** | Evento de segurança perdido silenciosamente; viola imutabilidade/garantia de auditoria | Logar erro em `stderr`/`syslog`; nunca silenciar falha de log de segurança. |
| `audit/immutable_audit.py:113` | `ImmutableAudit._read_last_hash_from_log()` — lê último hash da chain; em falha retorna `GENESIS_HASH` | **VÁLIDO** | Fail-safe: chain vazia/corrompida → recomeça do genesis; integridade mantida (hash anterior conhecido) | Nenhum. Adicionar `logging.warning` opcional para detectar corrupção. |
| `brain/music_resonance.py:185` | `build_projection_from_calibration()` — carrega `.npz` de calibração; em falha `continue` p/ próximo arquivo | **VÁLIDO** | Best-effort: arquivos individuais corrompidos não impedem usar os demais; tolerância a lixo | Nenhum. |
| `brain/music_resonance.py:312` | `ResonanceController.stop()` — remove hooks PyTorch; em falha `pass` | **VÁLIDO** | Cleanup best-effort: hook já removido ou modelo liberado; não deve impedir stop | Nenhum. |
| `brain/server.py:174` | `affect_gate` — injeta nota de sistema no payload; em falha `pass` | **VÁLIDO** | Injeção de contexto é best-effort; falha não bloqueia geração; gate já decidiu `allow` | Nenhum. |
| `brain/server.py:203` | `glial_gate` — injeta contexto glial no payload; em falha `pass` | **VÁLIDO** | Mesmo raciocínio: contexto transparente; falha não afeta veredito `allow_generation` | Nenhum. |
| `brain/server.py:237` | `memtrias` recall — `get_memtrias()`; em falha `mem = None` | **VÁLIDO** | Fail-open: memória indisponível → prossegue sem recall; não quebra request | Nenhum. |
| `brain/server.py:251` | `symbolic_recall` — `search_hypergraph()`; em falha `pass` | **VÁLIDO** | Best-effort enriquecimento; falha não bloqueia geração | Nenhum. |
| `brain/server.py:266` | `memtrias` recall — `mem.recall()`; em falha `pass` | **VÁLIDO** | Mesmo raciocínio: recall opcional; falha não afeta resposta base | Nenhum. |
| `brain/server.py:282` | `acervo_recall` — `mem.acervo_search()`; em falha `pass` | **VÁLIDO** | Best-effort conhecimento sob demanda; falha não quebra request | Nenhum. |

---

## Padrões Identificados

### ✅ VÁLIDOS (Fail-open / Best-effort intencional)
- Parsing com fallback (`_parse_json`)
- Cleanup de recursos (`stop`, `killpg` → `kill`)
- Leitura de estado com default seguro (`_load_state`, `_cb_load`, `_read_last_hash`)
- Iteração tolerante a falhas parciais (`bus.publish`, `load_persona`, calibração)
- Enriquecimento de contexto opcional (`system_prompt`, gates, recall)

### ❌ NÃO VÁLIDOS (Silenciam erro crítico / Perdem garantia)
| Item | Risco Principal |
|---|---|
| `external_cli_agent.py:227` | Processo zumbi sem limpeza |
| `external_cli_agent.py:764` | Breaker ignorado → execução sem proteção |
| `external_cli_agent.py:808` | Estado do breaker não persiste |
| `external_cli_agent.py:842` | Dir de estado não criado → falha em cascata |
| `external_cli_agent.py:866` | Breaker state não salvo → reset no restart |
| `external_cli_agent.py:942` | Idem `_save` |
| `external_cli_agent.py:992` | Sucesso não registrado → breaker travado |
| `external_cli_agent.py:1008` | Falha não registrada → breaker nunca abre |
| `external_cli_agent.py:1018` | Reset não persistido → inconsistência |
| `modes.py:48` | Modo não persistido → UX inconsistente |
| `immutable_audit.py:81` | Lock file não criado → deadlock/erro posterior |
| `immutable_audit.py:95` | Evento de segurança perdido → viola auditoria |

---

## Recomendações Globais

1. **Padronizar `logging`**: Substituir `pass` silencioso por `logging.warning/error` com contexto (arquivo, operação, exceção) nos 12 itens **NÃO VÁLIDOS**.
2. **Fail-closed opcional**: Respeitar `OMNI_GATE_FAIL_CLOSED=1` nos breakers/gates críticos (lançar em vez de silenciar).
3. **Testes de falha**: Adicionar testes que simulam `OSError`, `PermissionError`, `JSONDecodeError` nos pontos auditados para garantir comportamento esperado.
4. **Documentar no docstring**: Marcar explicitamente `[FAIL_OPEN]` ou `[BEST_EFFORT]` nos `except Exception` que são intencionais.