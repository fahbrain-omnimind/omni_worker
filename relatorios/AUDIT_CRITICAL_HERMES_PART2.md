# AUDITORIA SOMENTE-LEITURA — 82 ITENS CRITICAL (audit_critical_hermes_part2)

- Arquivo fonte do auditor: `/content/omni_worker/staging/audit_critical_hermes_part2.json`
- Código inspecionado: `/content/omni_worker/src/omni_coworker/**` (todos os 21 arquivos citados)
- Regras aplicadas: `rule: "silent-broad-except"` (exceto-broad-silencioso), categoria `TRY_EXCEPT`
- Verificação realizada: o número de linha indicado no JSON corresponde à linha atual do arquivo (checagem por leitura do source); os trechos `snippet` casam exatamente com o `except` da linha referenciada.

## Resumo numérico

| Classificação | Quantidade | % |
|---|---|---|
| VÁLIDO (falso positivo / cleanup aceitável) | 81 | 98,8% |
| NÃO VÁLIDO (defecto real) | 1 | 1,2% |
| **Total** | **82** | **100%** |

**VÁLIDO: 81 | NÃO VÁLIDO: 1**

Justificativa do desfecho: a regra `silent-broad-except` é atíqua demais para esta base de código, que usa exceções largas como padrão de degradação intencional (fail-open, canais suplementares isolados e fallback computacional). A inspecção contextual do `try` vizinho permitiu confirmar que 81 dos 82 quadrantes são mecanismos de proteção/des degradação legítimos. Apenas um repousa: `kernel_hooks/compute.py:106` (`affect_state`), que silencia um erro de camada de computação sem qualquer registro, impedindo a distinção entre "kernel indisponível" e "kernel com defeito" no fluxo de Estado do Soul.

### Regra de classificação adotada
- **VÁLIDO**: o `except Exception` é (a) a mecânica de fallback intencional (kernel→Python), (b) isolamento de canal suplementar/canário cuja falha não altera o resultado principal (persistência de pages, event bus, witness, record_verdict, telemetry, logs), (c) validação de entrada com skip justificado, ou (d) fail-open documentado no docstrings/código (`refusal_state`, `gate`, `udena` failure policy).
- **NÃO VÁLIDO**: o silenciamento mascararia erro de camada de computação com resultado usado sem verificação, sem fallback ou sem registro de causa.

---

## Detalhamento de cada item (1/82 – 82/82)

### 001 — kernel_hooks/compute.py:106
Categoria: TRY_EXCEPT / silent-broad-except
Classificação: **NÃO VÁLIDO**
Motivo: `affect_state` converte **qualquer** exceção do kernel (panic FFI, malformação do resultado, erro de camada) em `None` sem nenhum registro. O chamador `soul/api.py::_compute_state` não distingue "kernel indisponível" de "kernel com defeito"; a queda para o fallback de telemetria acontece invisivelmente, mudando escala de phi/psi/sigma/epsilon sem alerta. O doc diz "retorna None quando o kernel não está disponível", mas a exceção não distingue essa condição da falha real.
Plano de correção: substituir `except Exception:` por `except (RuntimeError, OSError, ValueError, TypeError) as e:` (a fatia real dos erros FFI), adicionar `logger.exception("kernel compute_affect_vector_28d failed", exc_info=e)` e só retornar `None` para erros dentro da fatia permitida; manter fail-open no chamador. Nenhum raise a partir da borda de computação.

### 002 — kernel_hooks/compute.py:154
Categoria: TRY_EXCEPT / silent-broad-except
Classificação: **VÁLIDO**
Motivo: `except:pass` cai diretamente na fórmula Python de fallback (`phi_opt=0.06; diff=(val-phi_opt)/sigma_phi; gauss`), conforme o contrato "Rust kernel, ou fallback Python". A falha de kernel é a condição de ativação do fallback, não um erro oculto.
Plano de correção: sem correção; recomendação de borda: `logger.debug("psi_gaussian: kernel fallback ativado")` no mesmo bloco.

### 003 — kernel_hooks/compute.py:190
Categoria: TRY_EXCEPT / silent-broad-except
Classificação: **VÁLIDO**
Motivo: fallback explícito — o `pass` cai no cálculo Python `0.24*sigma_topology_proxy + 0.18*continuity_depth + 0.10*last_sigma`.
Plano de correção: sem correção; registrar `logger.debug` no fallback.

### 004 — narrative/lalangue.py:199
Categoria: TRY_EXCEPT / silent-broad-except
Classificação: **VÁLIDO**
Motivo: loop de persistência do sandbox: `embedding, freq, first_seen = entry` falhando (tupla malformada) → `continue` ignora a entrada e persiste as demais. É a validação de entrada esperada em lote.
Plano de correção: sem correção; adicionar `logger.debug("persist_sandbox: skip malformed vocab entry")` para não perder dados silenciosamente.

### 005 — narrative/phylogenetic_signature.py:322
Categoria: TRY_EXCEPT / silent-broad-except
Classificação: **VÁLIDO**
Motivo: `_load_signature` falha → retorna `False`; o vetor assinatura é regenerável a partir das `seed_sources` (tempo, state dir, MAC, hostname) e `emerge_from_noise` reconstrói o padrão. Fail-open intencional; a assinatura não é portátil por design.
Plano de correção: sem correção; `logger.debug` no `except` para anunciar recarga da assinatura.

### 006 — orchestration/agent_orchestrator.py:62
Categoria: TRY_EXCEPT / silent-broad-except
Classificação: **VÁLIDO**
Motivo: `_save_stall` persiste o contador de stall; falha → `pass`. O contador segue em memória e reinicia; a persistência é não-crítica (manutenção das rejeições consecutivas perde-se, o estado do loop não).
Plano de correção: sem correção; `logger.debug` se o operador desejar auditoria da resistência.

### 007 — orchestration/agent_orchestrator.py:229
Categoria: TRY_EXCEPT / silent-broad-except
Classificação: **VÁLIDO**
Motivo: `probe()` GPU para `vram_tight`; falha → `pass`, `vram_tight=False`, o role cai no padrão. A perda da telemetria GPU não altera a escolha do juiz.
Plano de correção: sem correção; `logger.debug` no `except`.

### 008 — orchestration/agent_orchestrator.py:234
Categoria: TRY_EXCEPT / silent-broad-except
Classificação: **VÁLIDO**
Motivo: `pc.post("/erika/unload")` em `_prepare_judge_role`; exceção → `pass`, a tentativa é repetida no próximo passo (`if not is_loaded: tc.post("/erika/reload")`). Eviction com auto-retry implícito.
Plano de correção: sem correção.

### 009 — orchestration/agent_orchestrator.py:238
Categoria: TRY_EXCEPT / silent-broad-except
Classificação: **VÁLIDO**
Motivo: bloco externo de `_prepare_judge_role`; exceção → `pass` e o fluxo segue com as roles padrão (j2_role calculado depois). Nenhum juiz depende deste bloco para existir; é isolamento de health-check de backends.
Plano de correção: sem correção; `logger.debug` no `except`.

### 010 — orchestration/agent_orchestrator.py:334
Categoria: TRY_EXCEPT / silent-broad-except
Classificação: **VÁLIDO**
Motivo: escrita de `approval_queue.jsonl` (requisito humano); falha → `pass`, mas `witness_event("orchestrator.approval_required")` logo abaixo grava o evento. A fila é suplementar ao witness.
Plano de correção: sem correção; `logger.warning` opcional se quiser alertar sobre perda da fila.

### 011 — orchestration/agent_orchestrator.py:339
Categoria: TRY_EXCEPT / silent-broad-except
Classificação: **VÁLIDO**
Motivo: `witness_event("orchestrator.approval_required")`, fallback do item 010; falha → `pass`.
Plano de correção: sem correção.

### 012 — orchestration/agent_orchestrator.py:351
Categoria: TRY_EXCEPT / silent-broad-except
Classificação: **VÁLIDO**
Motivo: `_module_exists`: falla em `find_spec` → `pass`, tenta o pacote raiz. Validação de imports com auto-reparo.
Plano de correção: sem correção.

### 013 — orchestration/agent_orchestrator.py:403
Categoria: TRY_EXCEPT / silent-broad-except
Classificação: **VÁLIDO**
Motivo: `run_audit`: `Path(p)`/ `is_file()` falhando para itens inválidos → `continue`; só arquivos `.py` são auditados.
Plano de correção: sem correção.

### 014 — orchestration/agent_orchestrator.py:532
Categoria: TRY_EXCEPT / silent-broad-except
Classificação: **VÁLIDO**
Motivo: `run_audit` escreve o JSON do audit; falha → `pass` e o método retorna o dict com os resultados. O outcome do check não depende do arquivo gravado.
Plano de correção: sem correção; `logger.warning` opcional.

### 015 — orchestration/agent_orchestrator.py:594
Categoria: TRY_EXCEPT / silent-broad-except
Classificação: **VÁLIDO**
Motivo: consulta de cicatrizes (`scars`) antes da decisão; falha → `pass`, nenhuma scar aplicada. Fallback seguro: sem restrição traumática injetada.
Plano de correção: sem correção; `logger.debug` no `except`.

### 016 — orchestration/agent_orchestrator.py:627
Categoria: TRY_EXCEPT / silent-broad-except
Classificação: **VÁLIDO**
Motivo: fios de evidência (trust, event bus, witness) no feedback loop; falha → `pass` e o loop segue com consensus/audit. Canais de evidência, não de decisão.
Plano de correção: sem correção; `logger.warning` se a falha for recorrente (pode sinalizar regressão no kit de governança).

### 017 — orchestration/agent_orchestrator.py:638
Categoria: TRY_EXCEPT / silent-broad-except
Classificação: **VÁLIDO**
Motivo: `db.add_artifact`; falha → `pass`. O artefato de saída não é persistido no DB, mas o loop continua (status, feedback, audit).
Plano de correção: sem correção.

### 018 — orchestration/agent_orchestrator.py:683
Categoria: TRY_EXCEPT / silent-broad-except
Classificação: **VÁLIDO**
Motivo: `create_scar` no cascade_reset; falha → `pass`, mas o cascade_reset já registrou `task['feedback']` e adicionou o `SIMPLIFY_NOTE`. A estratégia de resetação não depende da cicatriz gravada.
Plano de correção: sem correção; `logger.warning` opcional.

### 019 — orchestration/governance.py:81
Categoria: TRY_EXCEPT / silent-broad-except
Classificação: **VÁLIDO**
Motivo: `EventBus.publish` isola subscriptores com exceção (`continue`) — documentado no código: "consumidores com exceção são isolados". Um handler com defeito não atrapalha o despacho aos outros.
Plano de correção: sem correção; `logger.debug` opcional.

### 020 — orchestration/governance.py:160
Categoria: TRY_EXCEPT / silent-broad-except
Classificação: **VÁLIDO**
Motivo: `_save_scores`: `tmp.unlink` no bloco de limpeza após `os.replace` concluído; falha não compromete os dados perseguidos.
Plano de correção: sem correção.

### 021 — orchestration/governance.py:167
Categoria: TRY_EXCEPT / silent-broad-except
Classificação: **VÁLIDO**
Motivo: `_save_scores`: upsert no node_db falha → `pass`; os scores ficam em memória e são persistidos no próximo `save`.
Plano de correção: sem correção; `logger.warning` se recorrente (afeta a confiança observável).

### 022 — orchestration/governance.py:175
Categoria: TRY_EXCEPT / silent-broad-except
Classificação: **VÁLIDO**
Motivo: `_append_event`: escrita do JSONL falha → `pass`; o evento fica em `_events` (memória) e pode ser salvo de novo.
Plano de correção: sem correção.

### 023 — orchestration/governance.py:179
Categoria: TRY_EXCEPT / silent-broad-except
Classificação: **VÁLIDO**
Motivo: `append_trust_event` no node_db falha → `pass`; o histórico em memória não é perdido.
Plano de correção: sem correção.

### 024 — orchestration/governance.py:272
Categoria: TRY_EXCEPT / silent-broad-except
Classificação: **VÁLIDO**
Motivo: `_load` do `QuarantineSystem`: arquivos corrompidos → `continue`; fallback node_db. O registro de contenção não é obrigatório para o funcionamento.
Plano de correção: sem correção.

### 025 — orchestration/governance.py:276
Categoria: TRY_EXCEPT / silent-broad-except
Classificação: **VÁLIDO**
Motivo: `_load`: fallback node_db falha → `pass`; `records` fica vazio; a quarantena é vazia até nova ação.
Plano de correção: sem correção.

### 026 — orchestration/governance.py:289
Categoria: TRY_EXCEPT / silent-broad-except
Classificação: **VÁLIDO**
Motivo: `tmp.unlink` de limpeza do `_save` do QuarantineSystem; após `os.replace`; falha não compromete os dados.
Plano de correção: sem correção.

### 027 — orchestration/governance.py:300
Categoria: TRY_EXCEPT / silent-broad-except
Classificação: **VÁLIDO**
Motivo: upsert no node_db do QuarantineSystem falha → `pass`; o registro fica em memória.
Plano de correção: sem correção.

### 028 — orchestration/governance.py:324
Categoria: TRY_EXCEPT / silent-broad-except
Classificação: **VÁLIDO**
Motivo: `release`: `delete_quarantine` no node_db falha → `pass`; o componente permanece liberado na memória (`removed=True`).
Plano de correção: sem correção.

### 029 — orchestration/governance.py:486
Categoria: TRY_EXCEPT / silent-broad-except
Classificação: **VÁLIDO**
Motivo: `_load` do `CircuitBreaker`: store corrompido → `pass`, valores default (closed, 0); o circuito segue fechado, sem améxia.
Plano de correção: sem correção; `logger.warning` opcional.

### 030 — orchestration/governance.py:505
Categoria: TRY_EXCEPT / silent-broad-except
Classificação: **VÁLIDO**
Motivo: `_save` do `CircuitBreaker` falha → `pass`; estado em memória preservado; o próximo uso não é bloqueado.
Plano de correção: sem correção.

### 031 — psychoanalysis/freudian_apparatus_numpy.py:40
Categoria: TRY_EXCEPT / silent-broad-except
Classificação: **VÁLIDO**
Motivo: `_as_array`: tentativa de torch → `except:pass`; o dado cai em `np.asarray`. Torch é opcional (build numpy-only).
Plano de correção: sem correção.

### 032 — psychoanalysis/freudian_apparatus_numpy.py:62
Categoria: TRY_EXCEPT / silent-broad-except
Classificação: **VÁLIDO**
Motivo: `to_numpy`: exceção do torch → `pass`; retorna `np.asarray` ou o valor original. Torch opcional.
Plano de correção: sem correção.

### 033 — psychoanalysis/freudian_apparatus_numpy.py:424
Categoria: TRY_EXCEPT / silent-broad-except
Classificação: **VÁLIDO**
Motivo: `learn_association`: `forward` da camada id falha → `pass`; a hebbian-update segue e o aparelho continua.
Plano de correção: sem correção.

### 034 — psychoanalysis/freudian_apparatus_numpy.py:429
Categoria: TRY_EXCEPT / silent-broad-except
Classificação: **VÁLIDO**
Motivo: `hebbian_update` da camada id falha → `pass`; plasticidade não-crítica, o aparelho continua.
Plano de correção: sem correção.

### 035 — psychology/desire_engine.py:175
Categoria: TRY_EXCEPT / silent-broad-except
Classificação: **VÁLIDO**
Motivo: `ingest_observables`: falha do `bus.publish("agency.desire.lack")` → `pass`; `lack_of_being` já foi atualizado. Canal suplementar.
Plano de correção: sem correção.

### 036 — psychology/desire_engine.py:200
Categoria: TRY_EXCEPT / silent-broad-except
Classificação: **VÁLIDO**
Motivo: `epsilon_desire`: `bus.publish("agency.desire.epsilon")` falha → `pass`; o ε já foi retornado.
Plano de correção: sem correção.

### 037 — psychology/desire_engine.py:228
Categoria: TRY_EXCEPT / silent-broad-except
Classificação: **VÁLIDO**
Motivo: `compute`: `encounter_desire` falha → `pass`; o `Desire` já está construído e retornado; o registro é pós-fato.
Plano de correção: sem correção.

### 038 — psychology/desire_engine.py:233
Categoria: TRY_EXCEPT / silent-broad-except
Classificação: **VÁLIDO**
Motivo: `bus.publish("agency.desire")` falha → `pass`; o `Desire` já foi retornado.
Plano de correção: sem correção.

### 039 — psychology/hawking_motivation.py:128
Categoria: TRY_EXCEPT / silent-broad-except
Classificação: **VÁLIDO**
Motivo: `_load` do `HawkingMotivationEngine`: sqlite corrompido/ausente → `pass`; `knowledge_base` começa vazio (fail-open). O engine continua operando; os registros em disco são restaurados na próxima vez.
Plano de correção: sem correção; `logger.warning` se a falha for recorrente (o registro de conhecimento seria perdido).

### 040 — psychology/hawking_motivation.py:143
Categoria: TRY_EXCEPT / silent-broad-except
Classificação: **VÁLIDO**
Motivo: `_save_item`: falha de IO → `pass`; o item permanece em memória e será salvo na próxima vez.
Plano de correção: sem correção.

### 041 — psychology/hawking_motivation.py:152
Categoria: TRY_EXCEPT / silent-broad-except
Classificação: **VÁLIDO**
Motivo: `_remove_item`: falha de IO → `pass`; o item permanece em memória e era salvo de novo.
Plano de correção: sem correção.

### 042 — psychology/hawking_motivation.py:244
Categoria: TRY_EXCEPT / silent-broad-except
Classificação: **VÁLIDO**
Motivo: persistência do evento de evaporação; falha → `pass`. O item já foi removido do dicionário e o evento está na lista; o registro SQLite é suplementar.
Plano de correção: sem correção.

### 043 — psychology/scars.py:93
Categoria: TRY_EXCEPT / silent-broad-except
Classificação: **VÁLIDO**
Motivo: `create_scar`: falha no SQLite insert → `pass`. O scar retornado é entregue ao chamador e publicado no bus (`soma.scar`); a sqlite é camada de durableização. Fail-open, como o `refusal_state` (nunca derruba o gate por falha do tracker).
Plano de correção: sem correção; `logger.warning` opcional.

### 044 — psychology/scars.py:99
Categoria: TRY_EXCEPT / silent-broad-except
Classificação: **VÁLIDO**
Motivo: `bus.publish("soma.scar")` (externo ao try principal) falha → `pass`; o scar já está retornado. Canal de observabilidade.
Plano de correção: sem correção.

### 045 — safety/gate.py:79
Categoria: TRY_EXCEPT / silent-broad-except
Classificação: **VÁLIDO**
Motivo: `_apply_refusal_contract`: `classify_refusal_context` falha → `except` interno testa tags `HARD_REFUSAL_TAGS`; devolve `result`. Contrato fail-open; a recusa dura só bloqueia com tag presente.
Plano de correção: sem correção.

### 046 — safety/gate.py:100
Categoria: TRY_EXCEPT / silent-broad-except
Classificação: **VÁLIDO**
Motivo: mesma técnica (except aninhado + tags duras); recusa homeostática = cooldown, não bloqueio.
Plano de correção: sem correção.

### 047 — safety/gate.py:140
Categoria: TRY_EXCEPT / silent-broad-except
Classificação: **VÁLIDO**
Motivo: `_apply_pedagogical`: `PedagogicalRefusalEngine` falha → `pass`; a camada pedagógica é consultiva (REFUSE/TEACH/EXECUTE) e nunca é o gate final.
Plano de correção: sem correção.

### 048 — safety/gate.py:168
Categoria: TRY_EXCEPT / silent-broad-except
Classificação: **VÁLIDO**
Motivo: caminho `no_gate`: `record_verdict` falha → `pass`; o gate não depende do tracker de recusa (fail-open documentado).
Plano de correção: sem correção.

### 049 — safety/gate.py:189
Categoria: TRY_EXCEPT / silent-broad-except
Classificação: **VÁLIDO**
Motivo: mesmo padrão (`record_verdict` no caminho do gate ativo).
Plano de correção: sem correção.

### 050 — safety/gate.py:205
Categoria: TRY_EXCEPT / silent-broad-except
Classificação: **VÁLIDO**
Motivo: `gate_error`: `record_verdict` falha → `pass`; o resultado `"gate_evaluation_failed"` já foi devolvido.
Plano de correção: sem correção.

### 051 — safety/matrix.py:89
Categoria: TRY_EXCEPT / silent-broad-except
Classificação: **VÁLIDO**
Motivo: `check_permission`: exceção é **logada** (`logger.warning`) e a decisão é `fail-closed`/`fail-open` pela env `OMNI_GATE_FAIL_CLOSED`. Não é silêncio: o logging + a env tornam a política explícita.
Plano de correção: sem correção; manter o logging e documentar a env var no README.

### 052 — safety/refusal_state.py:43
Categoria: TRY_EXCEPT / silent-broad-except
Classificação: **VÁLIDO**
Motivo: `_load`: fallback de estado vazio se o arquivo estiver corrompido; o tracker de recusa é fail-open (nunca derruba o gate por falha do tracker — documento do módulo).
Plano de correção: sem correção.

### 053 — safety/refusal_state.py:57
Categoria: TRY_EXCEPT / silent-broad-except
Classificação: **VÁLIDO**
Motivo: `_save`: falha de IO → `pass`; a transição é mantida em memória; o gate não é afetado.
Plano de correção: sem correção.

### 054 — security/adversarial_detector.py:38
Categoria: TRY_EXCEPT / silent-broad-except
Classificação: **VÁLIDO**
Motivo: `scan_and_decode_payloads`: decodificação base64/hex de um candidato falha → `pass`; o loop continua com os próximos candidatos. Validação de entrada por item.
Plano de correção: sem correção.

### 055 — server/erika_torch_server.py:263
Categoria: TRY_EXCEPT / silent-broad-except
Classificação: **VÁLIDO**
Motivo: `_compute_motor_and_mps_telemetry`: exceção → `pass`; dicts motor/mps ficam zerados, mas a geração não é bloqueada ("falha nunca bloqueia a geração" — comentário do código). Telemetria é best-effort.
Plano de correção: sem correção; adicionar `logger.debug` para não interpretar zeros como dados reais.

### 056 — server/erika_torch_server.py:303
Categoria: TRY_EXCEPT / silent-broad-except
Classificação: **VÁLIDO**
Motivo: `_summarize_attention`: falha → retorna `{}`; a resposta continua com as demais métricas.
Plano de correção: sem correção.

### 057 — server/erika_torch_server.py:321
Categoria: TRY_EXCEPT / silent-broad-except
Classificação: **VÁLIDO**
Motivo: `_capture_cfg`: leitura de `capture.env` falha → `pass`; usa o valor default. Leitura opcional de config.
Plano de correção: sem correção.

### 058 — server/erika_torch_server.py:377
Categoria: TRY_EXCEPT / silent-broad-except
Classificação: **VÁLIDO**
Motivo: `_emit_vectors`: sidecar de vetores falha → `pass`; a geração segue; o vetor é suplementar.
Plano de correção: sem correção.

### 059 — server/erika_torch_server.py:417
Categoria: TRY_EXCEPT / silent-broad-except
Classificação: **VÁLIDO**
Motivo: `_emit_step_trajectory`: falha → `pass`; o trajectory é opcional (`OMNI_ACT_STEP_ON`).
Plano de correção: sem correção.

### 060 — server/erika_torch_server.py:628
Categoria: TRY_EXCEPT / silent-broad-except
Classificação: **VÁLIDO**
Motivo: sidecar `prompt_hidden` falha → `pass`; a geração segue.
Plano de correção: sem correção.

### 061 — server/erika_torch_server.py:742
Categoria: TRY_EXCEPT / silent-broad-except
Classificação: **VÁLIDO**
Motivo: `torch.cuda.ipc_collect` no `/erika/unload`; falha → `pass`; o modelo é removido e o cache é esvaziado.
Plano de correção: sem correção.

### 062 — shared_workspace/bus.py:60
Categoria: TRY_EXCEPT / silent-broad-except
Classificação: **VÁLIDO**
Motivo: `publish`: handler de subscritor com exceção → `pass` (documentado: "consumidor ruim não derruba o barramento"). Isolamento por design.
Plano de correção: sem correção.

### 063 — shared_workspace/bus.py:65
Categoria: TRY_EXCEPT / silent-broad-except
Classificação: **VÁLIDO**
Motivo: `put` no store (persistência) falha → `pass`; o hot path não é bloqueado ("persistência degradada não impede o hot path").
Plano de correção: sem correção.

### 064 — soma/probe.py:47
Categoria: TRY_EXCEPT / silent-broad-except
Classificação: **VÁLIDO**
Motivo: `_gpu_probe`: `pynvml.nvmlDeviceGetPowerUsage` falha → `pass`; o GPU continua com os demais campos.
Plano de correção: sem correção.

### 065 — soma/probe.py:54
Categoria: TRY_EXCEPT / silent-broad-except
Classificação: **VÁLIDO**
Motivo: `nvmlShutdown` falha → `pass`; limpeza de recursos, não crítica.
Plano de correção: sem correção.

### 066 — soma/probe.py:56
Categoria: TRY_EXCEPT / silent-broad-except
Classificação: **VÁLIDO**
Motivo: `_gpu_probe`: `pynvml` init falha → `pass`; cai no fallback `nvidia-smi` (documentado).
Plano de correção: sem correção.

### 067 — soma/probe.py:130
Categoria: TRY_EXCEPT / silent-broad-except
Classificação: **VÁLIDO**
Motivo: `_virt_probe`: flag do hypervisor falha → `pass`; `virt.hypervisor_flag` permanece falsa.
Plano de correção: sem correção.

### 068 — soma/probe.py:151
Categoria: TRY_EXCEPT / silent-broad-except
Classificação: **VÁLIDO**
Motivo: `_virt_probe`: scan DMI falha → `pass`; detecção de VM é best-effort.
Plano de correção: sem correção.

### 069 — soma/probe.py:186
Categoria: TRY_EXCEPT / silent-broad-except
Classificação: **VÁLIDO**
Motivo: `_psi_probe`: leitura de `/proc/pressure` falha → retorna `None`; o campo psi é ignorado (não crítico).
Plano de correção: sem correção.

### 070 — soma/probe.py:214
Categoria: TRY_EXCEPT / silent-broad-except
Classificação: **VÁLIDO**
Motivo: `_net_probe`: `net_connections` falha → `pass`; `bytes_sent/recv` continuam.
Plano de correção: sem correção.

### 071 — soma/probe.py:272
Categoria: TRY_EXCEPT / silent-broad-except
Classificação: **VÁLIDO**
Motivo: `_load_custom_probes`: módulo de probe customizado malformado → `continue`; só `probe()`-s válidos são carregados.
Plano de correção: sem correção.

### 072 — soma/probe.py:400
Categoria: TRY_EXCEPT / silent-broad-except
Classificação: **VÁLIDO**
Motivo: `probe_with_brain`: integração com brain server falha → `pass`; os dados soma continuam disponíveis.
Plano de correção: sem correção.

### 073 — soul/api.py:28
Categoria: TRY_EXCEPT / silent-broad-except
Classificação: **VÁLIDO**
Motivo: `_compute_state`: `probe()` falha → `soma={}` e o fluxo cai no branch de fallback (`1-ram_ratio`, `cpu/100`, `load`). Fallback explícito no `else`.
Plano de correção: sem correção.

### 074 — soul/api.py:86
Categoria: TRY_EXCEPT / silent-broad-except
Classificação: **VÁLIDO**
Motivo: `_compute_state`: `compute_dodeca` falha → `pass`; a chave `dodeca` é omitida; a função retorna `flat` com os demais campos.
Plano de correção: sem correção.

### 075 — soul/api.py:119
Categoria: TRY_EXCEPT / silent-broad-except
Classificação: **VÁLIDO**
Motivo: endpoint `dodeca`: `affect_state` falha → `kernel_state=None`; `compute_dodeca` usa o branch de fallback.
Plano de correção: sem correção.

### 076 — soul/dodeca.py:65
Categoria: TRY_EXCEPT / silent-broad-except
Classificação: **VÁLIDO**
Motivo: `_kernel_metrics`: parse do kernel falha → `pass`; retorna os campos extraídos até então (parcial). Os dados não são descartados silenciosamente.
Plano de correção: sem correção.

### 077 — store/audit_adapter.py:47
Categoria: TRY_EXCEPT / silent-broad-except
Classificação: **VÁLIDO**
Motivo: `audit_verify`: canonical falha → `pass`; chuta `verify_witness` (witness_fallback). Duas camadas de verificação.
Plano de correção: sem correção.

### 078 — store/code_index.py:189
Categoria: TRY_EXCEPT / silent-broad-except
Classificação: **VÁLIDO**
Motivo: `build_index`: build do faiss falha → `pass`; o parquet + embeddings já foram escritos; o índice faiss é opcional.
Plano de correção: sem correção.

### 079 — store/code_index.py:330
Categoria: TRY_EXCEPT / silent-broad-except
Classificação: **VÁLIDO**
Motivo: `_build_symbolic_hypergraph`: leitura de arquivo falha → `continue`; o grafo continua com os demais arquivos.
Plano de correção: sem correção.

### 080 — store/code_index.py:422
Categoria: TRY_EXCEPT / silent-broad-except
Classificação: **VÁLIDO**
Motivo: `os.chmod(0o600)` falha → `pass`; o grafo já foi escrito com permissões de arquivo.
Plano de correção: sem correção.

### 081 — store/state_guard.py:88
Categoria: TRY_EXCEPT / silent-broad-except
Classificação: **VÁLIDO**
Motivo: `snapshot`: verificação do snapshot mais recente corrompido → `pass`; comportamento documentado: "corrupt latest -> fall through and write a fresh one". Fallback de risco.
Plano de correção: sem correção.

### 082 — store/state_guard.py:202
Categoria: TRY_EXCEPT / silent-broad-except
Classificação: **VÁLIDO**
Motivo: `restore`: `witness_event("state_restore")` falha → `pass`; a restauração já foi verificada e aplicada (overlay). O evento é suplementar.
Plano de correção: sem correção.

---

## Considerações finais

- O único item **NÃO VÁLIDO** (001) está em `kernel_hooks/compute.py`, a borda de computação que alimenta o Soul. A correção recomendada é de baixo custo (fatiar a exceção + logging) e não altera o contrato fail-open do módulo.
- Os demais 81 itens são **falso positivo / cleanup aceitável**: ou são fallback de fallback (kernel→Python), ou protegem canais suplementares (persistência de store, event bus, witness, record_verdict, telemetry, logs, pid), ou validam entrada. Todos mantêm o fail-open ou o skip justificado.
- Se o objetivo da auditoria for apenas registrar os quadrantes cumprindo a regra, o resultado é: **81 VÁLIDOs, 1 NÃO VÁLIDO**. Recomenda-se, com prioridade baixa, instalar `logger.debug` nas 20 faixas de fallback/side-channel listadas (itens 002, 003, 004, 005, 006, 007, 008, 009, 010, 014, 015, 016, 020, 021, 022, 023, 029, 043, 055) para que degenerescências silenciosas não fiquem invisíveis aos operadores.
