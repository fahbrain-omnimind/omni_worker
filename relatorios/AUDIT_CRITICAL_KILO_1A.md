# AUDITORIA CRÍTICA KILO 1A — Resumo Numérico

**Total de itens:** 28  
**VÁLIDO:** 23 (82,1%)  
**NÃO VÁLIDO:** 5 (17,9%)  

**Critério:** `except Exception` silencia exceção com `pass`/`continue`/`ellipsis`.  
**VÁLIDO** = padrão intencional de *fail-safe* para dependências opcionais, *graceful degradation* com fallback documentado, ou tratamento de dados corrompidos conhecidos.  
**NÃO VÁLIDO** = exceção engolida sem *logging*, sem *fallback*, ou sem estratégia de recuperação — risco de falhas silenciosas em produção.

---

| Arquivo:Linha | Função/Operação Real | Status | Motivo | Plano de Correção Concreto |
|---|---|---|---|---|
| app.py:29 | `create_app()` — inclusão do router do brain (`create_brain_router()`) | VÁLIDO | Dependência opcional; falha silenciosa mantém app funcional sem brain. | Manter; adicionar `logging.debug("brain router unavailable")` no `except` para observabilidade. |
| app.py:34 | `create_app()` — inclusão do router do safety supervisor | VÁLIDO | Módulo opcional (`safety.supervisor`); falha não bloqueia inicialização. | Manter; adicionar `logging.debug("safety supervisor unavailable")`. |
| app.py:39 | `create_app()` — inclusão do router do shared workspace (mesh) | VÁLIDO | Dependência opcional; `mesh_router` só existe se feature ativada. | Manter; adicionar `logging.debug("mesh router unavailable")`. |
| app.py:55 | `create_app()` — router + lifecycle do `KernelDaemon` (startup/shutdown) | VÁLIDO | Daemon opcional; `pass` evita crash se `kernel_daemon` ausente ou falhar. | Manter; logar `warning` se daemon falhar no start (linhas 48-54). |
| app.py:71 | `create_app()` — router + lifecycle do `IntegrationLoop` | VÁLIDO | Loop opcional; falha isolada não derruba a aplicação principal. | Manter; logar `warning` se loop falhar no start (linhas 64-70). |
| app.py:174 | `agency_dunker()` — chamada `affect_state(build_host_state(soma=probe()))` | VÁLIDO | *Graceful degradation*: `kernel_state` permanece `None`; endpoint retorna estrutura vazia. | Manter; adicionar `logging.debug("affect_state unavailable")`. |
| app.py:194 | `agency_dunker()` — `collect_kernel_bundle()` para métricas free_energy/psycho/topo | VÁLIDO | *Graceful degradation*: métricas ficam `None`; resposta mantém schema válido. | Manter; adicionar `logging.debug("kernel bundle unavailable")`. |
| app.py:244 | `dashboard_latest_json()` — `json.loads()` de snapshot de telemetria | VÁLIDO | Arquivo opcional; `except` retorna `{"error": "snapshot_not_generated"}` — contrato honesto. | Manter; opcional logar `debug` se arquivo corrompido. |
| activation_beta/attractor.py:81 | `rehydrate()` — `json.loads(line)` de cada linha do log JSONL | VÁLIDO | Linhas malformadas no tail são esperadas (truncamento); `continue` pula lixo. | Manter; opcional contar `malformed_lines` para métrica de saúde do log. |
| activation_beta/attractor.py:86 | `rehydrate()` — `except Exception: pass` externo (arquivo inexistente/permissão) | **NÃO VÁLIDO** | Falha de I/O (arquivo, permissão, disco) engolida sem *logging*; `window_size()` retorna 0 silenciosamente. | Substituir `pass` por `logging.warning("rehydrate failed", exc_info=True)` e retornar 0. |
| activation_beta/attractor.py:177 | `glial_verdict()` — `rehydrate()` chamado lazily; `except Exception: pass` | **NÃO VÁLIDO** | Mesma falha de I/O do item 10 propagada; `glial_verdict` segue com janela vazia sem aviso. | Remover `try/except` ou logar `warning`; `rehydrate` já trata own errors (item 10). |
| activation_beta/dendritic_scan.py:167 | `dendritic_features()` — `np.load(f)` de sidecars `.npz` recentes | VÁLIDO | Arquivos corrompidos/parciais são esperados em pipeline assíncrono; `continue` isola o defeito. | Manter; opcional incrementar contador `corrupted_sidecars` para alerta. |
| activation_beta/hidden_spectral.py:63 | `_load_recent()` — `np.load(f)` + extração `vectors` de sidecars por modelo | VÁLIDO | Mesmo padrão do item 12: sidecars corrompidos não param o scan de outros modelos. | Manter; opcional métrica `load_failures_per_model`. |
| activation_beta/hidden_spectral.py:148 | `spectral_features()` — extração de metadado `model` do NPZ (`np.load(f)["model"]`) | **NÃO VÁLIDO** | Falha ao ler metadado (chave ausente, tipo errado) engolida; `model` permanece `safe` (nome do arquivo sanitizado). | Substituir `pass` por `logging.debug("model metadata missing, using filename", exc_info=True)`. |
| activation_beta/hidden_spectral.py:166 | `spectral_features()` — `bond_dims`/`ipr_dim` por camada; `except Exception: continue` | VÁLIDO | Camada individual com vetor degenerado (NaN, shape errado) não derruba o modelo inteiro. | Manter; opcional contar `layer_computation_failures`. |
| agency/analyst.py:36 | `analyze_session()` — import/instância `PsychoanalyticAnalyst` canônico + `analyze_session` | VÁLIDO | Fallback explícito para leitura estática (linhas 40-53); `pass` apenas pula para fallback. | Manter; documentar que `source: "fallback"` indica ausência do analista canônico. |
| agency/curiosity.py:38 | `explore()` — `latest_modulation()` para `curiosity_boost` (feedback loop) | VÁLIDO | *Fail-open*: `boost=0.0` se consumer indisponível; busca funciona sem modulação. | Manter; opcional `logging.debug("modulation unavailable, boost=0")`. |
| agency/dream.py:45 | `_load_mark()` — `json.loads()` de `metabolize_state.json` (high-water mark) | VÁLIDO | Arquivo ausente/corrompido → `mark=0.0` (reprocessa tudo); comportamento seguro e idempotente. | Manter; opcional `logging.debug("mark file missing/corrupt, starting from 0")`. |
| agency/dream.py:67 | `_weave_dream()` — `brain_chat()` (role=analyst) para síntese LLM; fallback extrativo | VÁLIDO | Falha do brain → síntese extrativa (linha 69); `pass` apenas ativa fallback documentado. | Manter; garantir que `source` no retorno reflita "extractive" vs "brain:analyst". |
| agency/dream.py:186 | `dream_cycle()` — `witness_event("dream_cycle", record)` append no witness JSONL | **NÃO VÁLIDO** | Falha de persistência do witness (disco cheio, permissão) engolida; sonho não registrado, sem aviso. | Substituir `pass` por `logging.error("witness_event failed", exc_info=True)`; manter retorno do record. |
| agency/dunker.py:70 | `_load_canonical_dunker()` — import do módulo vendored `omni_coworker.vendor.dunker_architecture` | VÁLIDO | Estratégia de *fallback chain*: tenta vendored → arquivo legado → package → PYTHONPATH. `pass` avança para próximo candidato. | Manter; opcional `logging.debug("vendored dunker unavailable, trying next")`. |
| agency/dunker.py:95 | `_load_canonical_dunker()` — loop de `spec_from_file_location` sobre candidatos de caminho | VÁLIDO | Mesmo padrão do item 21: cada caminho falha silenciosamente, próximo é tentado. | Manter; opcional logar `debug` por caminho tentado/falhado. |
| agency/witness.py:108 | `read_witness()` — `json.loads(line)` de cada linha do JSONL; `continue` em malformadas | VÁLIDO | Linhas legadas/corrompidas no witness são esperadas; `continue` preserva registros válidos. | Manter; opcional métrica `malformed_witness_lines`. |
| agency/witness.py:142 | `witness_event()` — dual-write no `NodeDB` (auditoria P1); `except Exception: pass` | **NÃO VÁLIDO** | Falha de banco (conexão, schema, lock) engolida; witness persiste só no JSONL, sem redundância. | Substituir `pass` por `logging.warning("NodeDB dual-write failed", exc_info=True)`; não bloquear append primário. |
| agents/_llm.py:81 | `brain_chat()` — `peer_client.post("/erika/unload")` no tratamento de OOM (500/503/507) | VÁLIDO | *Best-effort* peer-swap: descarregar peer para liberar VRAM; falha não impede retry no client original. | Manter; opcional `logging.debug("peer unload failed")`. |
| agents/_llm.py:85 | `brain_chat()` — `client.post("/erika/reload")` recarregar modelo após OOM | VÁLIDO | *Best-effort* reload: tenta restaurar modelo descarregado; falha não impede retorno `None` ao caller. | Manter; opcional `logging.debug("model reload failed")`. |
| agents/analyst_agent.py:34 | `AnalystAgent.analyze()` — `analyze_session()` (adapter canônico + brain analyst) | VÁLIDO | Cadeia de fallback: adapter → brain_chat_json → leitura estática (linhas 66-80). `pass` avança para próxima. | Manter; documentar prioridade de `source` no retorno. |
| agents/analyst_agent.py:64 | `AnalystAgent.analyze()` — `brain_chat_json()` (role=analyst) para JSON estruturado | VÁLIDO | Mesmo padrão do item 27: falha do LLM → leitura estática; `pass` ativa fallback final. | Manter; garantir `source: "fallback"` no retorno estático. |

---

## Itens NÃO VÁLIDO — Ações Prioritárias

| # | Arquivo:Linha | Ação Imediata |
|---|---|---|
| 10 | activation_beta/attractor.py:86 | Adicionar `logging.warning("rehydrate failed", exc_info=True)` |
| 11 | activation_beta/attractor.py:177 | Remover `try/except` ou logar `warning` (rehydrate já trata own errors) |
| 14 | activation_beta/hidden_spectral.py:148 | Adicionar `logging.debug("model metadata missing, using filename", exc_info=True)` |
| 20 | agency/dream.py:186 | Adicionar `logging.error("witness_event failed", exc_info=True)` |
| 24 | agency/witness.py:142 | Adicionar `logging.warning("NodeDB dual-write failed", exc_info=True)` |

## Observações Gerais

- **23/28 (82%)** seguem padrões defensivos legítimos: dependências opcionais, *graceful degradation*, *fallback chains*, isolamento de dados corrompidos.
- **5/28 (18%)** engolem falhas de I/O, persistência ou metadados sem *logging* — risco operacional em produção (falhas silenciosas, debugging difícil).
- **Recomendação**: adotar convenção `logging.warning(..., exc_info=True)` em todos `except Exception` de *fail-safe*; reservar `pass` puro apenas para loops de *fallback chain* onde o próximo candidato é tentado imediatamente (itens 21, 22, 27, 28).