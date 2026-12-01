# AUDIT_HIGH_2B1 — Auditoria de Itens HIGH (Somente-Leitura)

**Total de itens:** 25  
**BUG REAL:** 11  
**ACEITÁVEL:** 14  
**Falsos positivos (mock-keyword em comentários/documentação):** 3  
**Silent-except (ValueError):** 1  
**Unlogged-broad-except / fallback-return-in-except reais:** 7

---

| Arquivo:Linha | Regra | BUG REAL ou ACEITÁVEL | Motivo | Plano |
|---|---|---|---|---|
| psychology/hawking_motivation.py:222 | random-synthetic-value | ACEITÁVEL | Uso intencional de `random.random()` para simulação estocástica de evaporação de conhecimento (modelo matemático), não mock de dados externos. | Nenhum — comportamento correto do domínio. |
| psychology/scars.py:115 | fallback-return-in-except | BUG REAL | `except Exception` engole erro de BD e retorna `[]` sem logging; perda de visibilidade em falhas de persistência. | Adicionar `logger.exception` antes do retorno; considerar propagar ou retornar erro estruturado. |
| safety/gate.py:18 | unlogged-broad-except | BUG REAL | Import opcional de `ConstitutionalGate` falha silenciosamente; sem log, impossível diagnosticar ausência do módulo canônico. | Logar `logger.warning` com `exc_info=True` no bloco `except`. |
| safety/gate.py:42 | fallback-return-in-except | BUG REAL | Falha ao instanciar gate (ex.: BD inacessível) define `_GATE_FAILED` mas não loga; retorno `None` mascara causa raiz. | Logar erro com contexto (`db_path`, tipo de exceção) antes de retornar `None`. |
| safety/gate.py:71 | fallback-return-in-except | BUG REAL | Em `_apply_refusal_contract`, erro no `classify_refusal_context` cai em fallback que tenta tags duras; qualquer erro interno some sem log. | Logar erro do primeiro `try`; no fallback, logar se segunda tentativa também falhar. |
| safety/gate.py:79 | fallback-return-in-except | BUG REAL | Segundo `except Exception` (linha 79) engole erro do fallback de tags duras com `pass`; recusa rígida pode ser ignorada silenciosamente. | Remover `pass`; logar e, em caso de dúvida, falhar fechado (`fail_closed`). |
| safety/gate.py:100 | fallback-return-in-except | BUG REAL | `except Exception` no `_apply_refusal_contract` externo engole tudo com `pass`; contrato de recusa pode ser bypassado sem rastro. | Logar erro; decidir política (fail-open vs fail-closed) e aplicá-la explicitamente. |
| safety/gate.py:140 | fallback-return-in-except | BUG REAL | Em `_apply_pedagogical`, erro no motor pedagógico engolido com `pass`; camada TEACH/REFUSE pode ser desativada silenciosamente. | Logar `logger.exception`; manter resultado anterior (fail-open documentado) mas com rastro. |
| safety/gate.py:168 | fallback-return-in-except | ACEITÁVEL | Registro de veredito "best-effort" — falha não deve bloquear caminho principal; `record_verdict` é auxiliar. | Opcional: logar em nível DEBUG para auditoria. |
| safety/gate.py:189 | fallback-return-in-except | ACEITÁVEL | Igual ao acima: `record_verdict` best-effort após avaliação do gate canônico. | Opcional: logar em DEBUG. |
| safety/gate.py:199 | fallback-return-in-except | ACEITÁVEL | `except Exception as e` captura erro do `gate.evaluate()`, usa `type(e).__name__` no retorno e registra veredito `gate_error`. Tratamento explícito. | Nenhum — já trata e expõe tipo de erro. |
| safety/gate.py:205 | fallback-return-in-except | ACEITÁVEL | Best-effort de `record_verdict` após erro do gate; falha não afeta retorno ao chamador. | Opcional: logar em DEBUG. |
| safety/jail.py:11 | mock-keyword | ACEITÁVEL (falso positivo) | Comentário diz explicitamente "real policy — no placeholder" / "política real — sem placeholder"; termo "mock" aparece apenas na negação. | Ajustar regra de detecção para ignorar negações ("no mock", "not a mock", "real policy"). |
| safety/matrix.py:16 | unlogged-broad-except | BUG REAL | Import opcional de `PermissionMatrix` falha silenciosamente; sem log, ambiente sem módulo canônico passa despercebido. | Logar `logger.warning` com `exc_info=True`. |
| safety/matrix.py:73 | fallback-return-in-except | ACEITÁVEL | `except Exception as e` loga `logger.warning` com a exceção; tem fallback explícito com `OMNI_GATE_FAIL_CLOSED` e registra veredito. | Nenhum — já loga e tem política clara. |
| safety/matrix.py:89 | fallback-return-in-except | ACEITÁVEL | `_record_matrix_verdict` é best-effort; `pass` silencioso aceitável para telemetria não bloqueante. | Opcional: logar em DEBUG. |
| safety/supervisor.py:56 | fallback-return-in-except | ACEITÁVEL | `except Exception as e` retorna `{"affect_level": "L0", "reasons": [type(e).__name__]}` — expõe tipo de erro ao chamador. | Nenhum — tratamento informativo adequado. |
| safety/supervisor.py:60 | fallback-return-in-except | ACEITÁVEL | Falha ao importar `fastapi`/`APIRouter` cria router mínimo com `/health` retornando `supervisor_init_failed`; degradação graciosa com sinalização. | Nenhum — padrão de fallback correto. |
| server/erika_torch_server.py:8 | mock-keyword | ACEITÁVEL (falso positivo) | Comentário histórico: "the previous stub never loaded a model" — documenta versão anterior, não código atual. | Ajustar regra para ignorar comentários históricos/versões anteriores. |
| server/erika_torch_server.py:15 | mock-keyword | ACEITÁVEL (falso positivo) | Mesmo item acima, versão pt-BR do comentário histórico. | Idem anterior. |
| server/erika_torch_server.py:294 | fallback-return-in-except | BUG REAL | `_summarize_attention` engole qualquer erro e retorna `{}`; telemetria de atenção perdida sem rastro. | Logar `logger.exception` (ou DEBUG) antes de retornar `{}`. |
| server/erika_torch_server.py:581 | unlogged-broad-except | ACEITÁVEL | Erro ao computar atenção em janela tail capturado em `attn_tail_note` ("attn_skipped:TypeError"); informação preservada na telemetria. | Nenhum — erro vira dado observável. |
| server/erika_torch_server.py:642 | unlogged-broad-except | ACEITÁVEL | `_chat_prompt`: falha no `apply_chat_template` cai para template manual funcional; fallback operacional correto. | Opcional: logar em DEBUG a exceção original. |
| server/erika_torch_server.py:628 | fallback-return-in-except | BUG REAL | Captura de `prompt_hidden` (feature opcional) engole erro com `pass`; falha silenciosa em debug/telemetria avançada. | Logar `logger.debug` ou `logger.warning` com contexto. |
| shared_workspace/store.py:81 | fallback-return-in-except | BUG REAL | `_provenance`: erro ao gerar envelope MINJA (assinatura/trust/quarantine) retorna envelope default com `reasons: ["guard_error"]` mas **não loga**; falha de proveniência passa despercebida. | Logar `logger.exception`; envelope default é fail-open mas deve ser auditável. |
| shared_workspace/store.py:105 | fallback-return-in-except | ACEITÁVEL | `_unpack_provenance`: linha legada (NULL) ou JSON inválido cai para envelope `legacy`; comportamento correto para compatibilidade. | Nenhum — tratamento de legado adequado. |
| soma/fluid_storage.py:92 | unlogged-broad-except | ACEITÁVEL | `get_disk_health`: falha ao criar pool loga `warning` e define status `READ_ONLY/ACCESS_DENIED`; estado exposto no retorno. | Nenhum — já loga e reporta status. |
| soma/fluid_storage.py:100 | unlogged-broad-except | ACEITÁVEL | Teste de escrita falha define status `READ_ONLY`; erro não logado mas status reflete causa. | Opcional: logar `logger.debug` para rastro. |
| soma/fluid_storage.py:110 | unlogged-broad-except | ACEITÁVEL | Erro genérico em `psutil.disk_usage` define status `ERROR` com mensagem; estado observável. | Opcional: logar `logger.warning` com `exc_info=True`. |
| soma/fluid_storage.py:166 | fallback-return-in-except | ACEITÁVEL | `_transplant`: `except Exception as e` loga `logger.error` com órgão e erro; retorna `False` para sinalizar falha. | Nenhum — tratamento correto com log. |
| soma/fluid_storage.py:175 | unlogged-broad-except | ACEITÁVEL | `_update_map`: erro ao ler mapa corrompido reseta para `{}` e sobrescreve; recuperação automática de estado inválido. | Opcional: logar `logger.warning` antes de resetar. |
| soma/probe.py:92 | silent-except | BUG REAL | `except ValueError` ao parsear `power_w` do `nvidia-smi` engole com `pass`; métrica de potência perdida sem rastro. | Logar `logger.debug` ou tratar especificamente (ex.: `None` explícito). |
| soma/probe.py:96 | fallback-return-in-except | ACEITÁVEL | Fallback completo do `_gpu_probe` (pynvml + nvidia-smi) retorna `None`; chamador trata ausência de GPU como normal. | Nenhum — ausência de GPU é estado válido. |