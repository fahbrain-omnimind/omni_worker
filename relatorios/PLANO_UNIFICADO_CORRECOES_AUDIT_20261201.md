# Plano Unificado de Correções — Auditoria OmniWorker (2026-12-01)

- **Itens únicos com falha/risco real extraídos:** `87`
- **Relatórios pendentes:** `nenhum (100% completo)`

## Status de execução (atualizado 2026-12-08, Devin)

- **Item 50 — `kernel_hooks/compute.py` (AUDIT_CRITICAL_HERMES_PART2, item 001 `affect_state`)**: ✅ **RESOLVIDO** no commit `3c85434` — `except (RuntimeError, OSError, ValueError, TypeError)` + `logger.exception` (fatia FFI exata recomendada pelo Hermes). Linha atual: `compute.py:39-43`.
- **Item 28 — `d.py:202` (AUDIT_CRITICAL_HERMES_PART2)**: ✅ **RESOLVIDO** — mesma correção do item 001 do relatório Hermes (ver item 50); a linha extraída era a síntese do relatório, não um defecto separado.
- **Novo (2026-12-08, fora dos 87)**: tipagem mista `events.ts` em `shared_workspace.sqlite` → `coerce_ts()` em `store.py`/`bus.publish` + migração de 998 linhas ISO→epoch. Ver `docs/results/OMNI_WORKER_FULL_AUDIT_ROADMAP_20261208.md` §5.
- **Demais 85 itens**: ⬜ permanecem ABERTOS conforme tabela abaixo.

| # | Severidade | Arquivo:Linha | Relatório | Trecho |
|---:|---|---|---|---|
| 1 | `MOCK_SIMULATED` | `agency/affect_tracer.py:177` | `AUDIT_MOCK_SIMULATED_KILO.md` | ¦ 2 ¦ `agency/affect_tracer.py:177` ¦ hardcoded-metric-dict ¦ `"score": 0.5` ¦ **SIMULAÇÃO** ¦ Fallback hardcoded para `kind="suspect"` quando detecta flattery+ |
| 2 | `MOCK_SIMULATED` | `agency/analyst.py:44` | `AUDIT_MOCK_SIMULATED_KILO.md` | ¦ 3 ¦ `agency/analyst.py:44` ¦ hardcoded-metric-dict ¦ `"coherence": 0.7` ¦ **SIMULAÇÃO** ¦ Fallback do `analyze_session` quando LLM falha; coherence 0.7 + tens |
| 3 | `MOCK_SIMULATED` | `agency/dream.py:147` | `AUDIT_MOCK_SIMULATED_KILO.md` | ¦ 1 ¦ `agency/dream.py:147` ¦ random-synthetic-value ¦ `random.sample(chunks, min(n_chunks, len(chunks)))` ¦ **SIMULAÇÃO** ¦ Seleção aleatória de chunks para "s |
| 4 | `MOCK_SIMULATED` | `agents/analyst_agent.py:70` | `AUDIT_MOCK_SIMULATED_KILO.md` | ¦ 4 ¦ `agents/analyst_agent.py:70` ¦ hardcoded-metric-dict ¦ `"coherence": 0.7` ¦ **SIMULAÇÃO** ¦ Mesmo fallback do item 3, replicado no agent wrapper; vaza par |
| 5 | `MOCK_SIMULATED` | `agents/code_agent.py:46` | `AUDIT_MOCK_SIMULATED_KILO.md` | ¦ 5 ¦ `agents/code_agent.py:46` ¦ hardcoded-numeric-return ¦ `return 0.9` ¦ **SIMULAÇÃO** ¦ Fallback de `_get_trust` quando `get_trust_system()` falha; trust 0. |
| 6 | `MOCK_SIMULATED` | `agents/reviewer_agent.py:68` | `AUDIT_MOCK_SIMULATED_KILO.md` | ¦ 6 ¦ `agents/reviewer_agent.py:68` ¦ hardcoded-metric-assign ¦ `score = 0.9` ¦ **SIMULAÇÃO** ¦ Fallback quando `brain_chat_json` não retorna verdict; score 0.9 |
| 7 | `MOCK_SIMULATED` | `orchestration/agent_orchestrator.py:478` | `AUDIT_MOCK_SIMULATED_KILO.md` | ¦ 8 ¦ `orchestration/agent_orchestrator.py:478` ¦ hardcoded-metric-dict ¦ `"scalability": {"passed": True, "score": 0.9}` ¦ **SIMULAÇÃO** ¦ Mesma auditoria, mes |
| 8 | `MOCK_SIMULATED` | `psychoanalysis/markov_blanket.py:43` | `AUDIT_MOCK_SIMULATED_KILO.md` | ¦ 13 ¦ `psychoanalysis/markov_blanket.py:43` ¦ mock-keyword ¦ `# Sovereign constants (simulate_prior_conflict_hyperbolic.py —` ¦ Comentário de proveniência das  |
| 9 | `MOCK_SIMULATED` | `psychoanalysis/markov_blanket.py:44` | `AUDIT_MOCK_SIMULATED_KILO.md` | ¦ 9 ¦ `psychoanalysis/markov_blanket.py:44` ¦ mock-keyword ¦ Constantes `TARGET`, `ETA`, `DECAY`, `RHO`, `ETA_TRANS`, `TAU0`, `Z_FLIP_P`, `NOISE_STD` marcadas c |
| 10 | `CRITICAL` | `activation_beta/attractor.py:177` | `AUDIT_CRITICAL_KILO_1A.md` | ¦ activation_beta/attractor.py:177 ¦ `glial_verdict()` — `rehydrate()` chamado lazily; `except Exception: pass` ¦ **NÃO VÁLIDO** ¦ Mesma falha de I/O do item 10 |
| 11 | `CRITICAL` | `activation_beta/attractor.py:86` | `AUDIT_CRITICAL_KILO_1A.md` | ¦ activation_beta/attractor.py:86 ¦ `rehydrate()` — `except Exception: pass` externo (arquivo inexistente/permissão) ¦ **NÃO VÁLIDO** ¦ Falha de I/O (arquivo, p |
| 12 | `CRITICAL` | `activation_beta/hidden_spectral.py:148` | `AUDIT_CRITICAL_KILO_1A.md` | ¦ activation_beta/hidden_spectral.py:148 ¦ `spectral_features()` — extração de metadado `model` do NPZ (`np.load(f)["model"]`) ¦ **NÃO VÁLIDO** ¦ Falha ao ler m |
| 13 | `CRITICAL` | `agency/dream.py:186` | `AUDIT_CRITICAL_KILO_1A.md` | ¦ agency/dream.py:186 ¦ `dream_cycle()` — `witness_event("dream_cycle", record)` append no witness JSONL ¦ **NÃO VÁLIDO** ¦ Falha de persistência do witness (di |
| 14 | `CRITICAL` | `agency/witness.py:142` | `AUDIT_CRITICAL_KILO_1A.md` | ¦ agency/witness.py:142 ¦ `witness_event()` — dual-write no `NodeDB` (auditoria P1); `except Exception: pass` ¦ **NÃO VÁLIDO** ¦ Falha de banco (conexão, schema |
| 15 | `CRITICAL` | `agents/external_cli_agent.py:1008` | `AUDIT_CRITICAL_KILO_1B.md` | ¦ `agents/external_cli_agent.py:1008` ¦ `CLICircuitBreaker.record_failure()` — incrementa falhas, abre circuito, salva; em falha `pass` ¦ **NÃO VÁLIDO** ¦ Falha |
| 16 | `CRITICAL` | `agents/external_cli_agent.py:1018` | `AUDIT_CRITICAL_KILO_1B.md` | ¦ `agents/external_cli_agent.py:1018` ¦ `CLICircuitBreaker.reset()` — zera estado, salva; em falha `pass` ¦ **NÃO VÁLIDO** ¦ Reset não persistido → próximo `_lo |
| 17 | `CRITICAL` | `agents/external_cli_agent.py:227` | `AUDIT_CRITICAL_KILO_1B.md` | ¦ `agents/external_cli_agent.py:227` ¦ `_kill_process_group()` — `proc.kill()` fallback; em falha `pass` silencioso ¦ **NÃO VÁLIDO** ¦ Se ambos falham, o proces |
| 18 | `CRITICAL` | `agents/external_cli_agent.py:764` | `AUDIT_CRITICAL_KILO_1B.md` | ¦ `agents/external_cli_agent.py:764` ¦ `ExternalCLIAgent.execute()` — verifica `circuit_breaker.is_available()`; em falha `pass` e prossegue execução ¦ **NÃO VÁ |
| 19 | `CRITICAL` | `agents/external_cli_agent.py:808` | `AUDIT_CRITICAL_KILO_1B.md` | ¦ `agents/external_cli_agent.py:808` ¦ `ExternalCLIAgent.execute()` — `circuit_breaker.record_success/failure()`; em falha `pass` ¦ **NÃO VÁLIDO** ¦ Estado do b |
| 20 | `CRITICAL` | `agents/external_cli_agent.py:842` | `AUDIT_CRITICAL_KILO_1B.md` | ¦ `agents/external_cli_agent.py:842` ¦ `_cb_state_path()` — `base.mkdir(parents=True, exist_ok=True)`; em falha `pass` ¦ **NÃO VÁLIDO** ¦ Diretório de estado nã |
| 21 | `CRITICAL` | `agents/external_cli_agent.py:866` | `AUDIT_CRITICAL_KILO_1B.md` | ¦ `agents/external_cli_agent.py:866` ¦ `_cb_save()` — escreve JSON atômico (`tmp` + `os.replace`); em falha `pass` ¦ **NÃO VÁLIDO** ¦ Persistência silenciosa fa |
| 22 | `CRITICAL` | `agents/external_cli_agent.py:942` | `AUDIT_CRITICAL_KILO_1B.md` | ¦ `agents/external_cli_agent.py:942` ¦ `CLICircuitBreaker._save()` — persiste estado; em falha `pass` ¦ **NÃO VÁLIDO** ¦ Mesmo problema de `_cb_save`: estado vo |
| 23 | `CRITICAL` | `agents/external_cli_agent.py:992` | `AUDIT_CRITICAL_KILO_1B.md` | ¦ `agents/external_cli_agent.py:992` ¦ `CLICircuitBreaker.record_success()` — zera falhas, fecha half-open, salva; em falha `pass` ¦ **NÃO VÁLIDO** ¦ Sucesso nã |
| 24 | `CRITICAL` | `agents/modes.py:48` | `AUDIT_CRITICAL_KILO_1B.md` | ¦ `agents/modes.py:48` ¦ `_save_state()` — escreve JSON de modo; em falha `pass` ¦ **NÃO VÁLIDO** ¦ Mudança de modo não persistida → próximo restart volta ao mo |
| 25 | `CRITICAL` | `audit/immutable_audit.py:81` | `AUDIT_CRITICAL_KILO_1B.md` | ¦ `audit/immutable_audit.py:81` ¦ `ImmutableAudit._acquire_audit_lock()` — `lock_file.touch()`; em falha `pass` ¦ **NÃO VÁLIDO** ¦ Lock file não criado → `open( |
| 26 | `CRITICAL` | `audit/immutable_audit.py:95` | `AUDIT_CRITICAL_KILO_1B.md` | ¦ `audit/immutable_audit.py:95` ¦ `ImmutableAudit._log_security_event()` — escreve em `security_events.log`; em falha `pass` ¦ **NÃO VÁLIDO** ¦ Evento de segura |
| 27 | `CRITICAL` | `brain/server.py:302` | `AUDIT_CRITICAL_KILO_1C.md` | ¦ brain/server.py:302 ¦ `mem.remember()` — gravação de memória do usuário e resposta no banco de memória ¦ **NÃO VÁLIDO** ¦ Falha na persistência de memória é s |
| 28 | `CRITICAL` | `d.py:202` | `AUDIT_CRITICAL_HERMES_PART2.md` | - Se o objetivo da auditoria for apenas registrar os quadrantes cumprindo a regra, o resultado é: **81 VÁLIDOs, 1 NÃO VÁLIDO**. Recomenda-se, com prioridade bai |
| 29 | `CRITICAL` | `integration_loop/bion_bridge.py:143` | `AUDIT_CRITICAL_KILO_1C.md` | ¦ integration_loop/bion_bridge.py:143 ¦ Processamento de atratores (`attractor.digest` + `BetaElement` + `contain`) ¦ **NÃO VÁLIDO** ¦ Falha no pipeline de atra |
| 30 | `CRITICAL` | `integration_loop/loop.py:149` | `AUDIT_CRITICAL_KILO_1C.md` | ¦ integration_loop/loop.py:149 ¦ `witness_event("stage_quarantined", ...)` — registro de evento de quarentena ¦ **NÃO VÁLIDO** ¦ Falha na testemunha impede audi |
| 31 | `CRITICAL` | `integration_loop/modulator.py:117` | `AUDIT_CRITICAL_KILO_1C.md` | ¦ integration_loop/modulator.py:117 ¦ `_resource_postures(cycle, bundle)` — avaliação de posturas de recurso (VRAM/thermal) ¦ **NÃO VÁLIDO** ¦ Pressão de VRAM/t |
| 32 | `CRITICAL` | `integration_loop/modulator.py:42` | `AUDIT_CRITICAL_KILO_1C.md` | ¦ integration_loop/modulator.py:42 ¦ `rp.to_dict()` — serialização de postura de recurso vinda do bundle ¦ **NÃO VÁLIDO** ¦ Dado vindo de fonte externa; falha i |
| 33 | `CRITICAL` | `integration_loop/store.py:75` | `AUDIT_CRITICAL_KILO_1C.md` | ¦ integration_loop/store.py:75 ¦ Persistência SQLite (`INSERT OR REPLACE INTO cycles`) + limpeza por retenção ¦ **NÃO VÁLIDO** ¦ Falha de persistência do ciclo  |
| 34 | `CRITICAL` | `kernel_daemon/collector.py:103` | `AUDIT_CRITICAL_KILO_1C.md` | ¦ kernel_daemon/collector.py:103 ¦ `probe_recorded()` via `soma.probe` — métricas somáticas (CPU, RAM, VRAM, thermal) ¦ **NÃO VÁLIDO** ¦ Telemetria somática é b |
| 35 | `CRITICAL` | `kernel_daemon/collector.py:109` | `AUDIT_CRITICAL_KILO_1C.md` | ¦ kernel_daemon/collector.py:109 ¦ `bus.snapshot()` via `shared_workspace` — snapshot da malha de tópicos ¦ **NÃO VÁLIDO** ¦ Snapshot da malha é observabilidade |
| 36 | `CRITICAL` | `kernel_daemon/collector.py:97` | `AUDIT_CRITICAL_KILO_1C.md` | ¦ kernel_daemon/collector.py:97 ¦ `_compute_state()` via `soul.api` — estado da alma (phi, psi, sigma, epsilon) ¦ **NÃO VÁLIDO** ¦ Estado da alma é núcleo do ci |
| 37 | `CRITICAL` | `kernel_daemon/feedback.py:33` | `AUDIT_CRITICAL_KILO_1C.md` | ¦ kernel_daemon/feedback.py:33 ¦ `bus.publish(topic, payload)` — publicação in-process no barramento ¦ **NÃO VÁLIDO** ¦ Falha no bus in-process quebra comunicaç |
| 38 | `CRITICAL` | `kernel_daemon/ignition.py:48` | `AUDIT_CRITICAL_KILO_1C.md` | ¦ kernel_daemon/ignition.py:48 ¦ `bus.subscribe(p, handler)` — inscrição nos prefixos canônicos ¦ **NÃO VÁLIDO** ¦ Inscrição falha = componente surdo a eventos  |
| 39 | `CRITICAL` | `kernel_daemon/scheduler.py:103` | `AUDIT_CRITICAL_KILO_1C.md` | ¦ kernel_daemon/scheduler.py:103 ¦ `DesireEngine().compute(...)` + `rust_desire_cycle` — motor de desejo homeostático ¦ **NÃO VÁLIDO** ¦ Desejo impulsiona agênc |
| 40 | `CRITICAL` | `kernel_daemon/scheduler.py:111` | `AUDIT_CRITICAL_KILO_1C.md` | ¦ kernel_daemon/scheduler.py:111 ¦ `phi_meta.update(bundle)` — IIT simplificado sobre flags de subsistemas ¦ **NÃO VÁLIDO** ¦ `phi_meta` é proxy de consciência  |
| 41 | `CRITICAL` | `kernel_daemon/scheduler.py:135` | `AUDIT_CRITICAL_KILO_1C.md` | ¦ kernel_daemon/scheduler.py:135 ¦ `compute_iit3_cached(alpha, state, k=200, seed=42)` — IIT 3.0 estrito (4-nós Markov blanket) ¦ **NÃO VÁLIDO** ¦ IIT 3.0 é mét |
| 42 | `CRITICAL` | `kernel_daemon/scheduler.py:143` | `AUDIT_CRITICAL_KILO_1C.md` | ¦ kernel_daemon/scheduler.py:143 ¦ `regime.cycle(bundle)` — detecção Page-Hinkley de mudança de regime ¦ **NÃO VÁLIDO** ¦ Detecção de mudança de regime é alerta |
| 43 | `CRITICAL` | `kernel_daemon/scheduler.py:152` | `AUDIT_CRITICAL_KILO_1C.md` | ¦ kernel_daemon/scheduler.py:152 ¦ `metastability.cycle(bundle)` — textura do regime (s_meta, m_t, c_soma, angst) ¦ **NÃO VÁLIDO** ¦ Metastabilidade quantifica  |
| 44 | `CRITICAL` | `kernel_daemon/scheduler.py:197` | `AUDIT_CRITICAL_KILO_1C.md` | ¦ kernel_daemon/scheduler.py:197 ¦ `compute_sovereign_kuramoto_step()` + `navigate_attractors_10d()` — Kuramoto soberano + atratores 10D ¦ **NÃO VÁLIDO** ¦ Sinc |
| 45 | `CRITICAL` | `kernel_daemon/scheduler.py:199` | `AUDIT_CRITICAL_KILO_1C.md` | ¦ kernel_daemon/scheduler.py:199 ¦ Bloco `freud10d` completo — aparelho freudiano persistente ¦ **NÃO VÁLIDO** ¦ Freud10D é estado interno vivo; falha externa s |
| 46 | `CRITICAL` | `kernel_daemon/scheduler.py:208` | `AUDIT_CRITICAL_KILO_1C.md` | ¦ kernel_daemon/scheduler.py:208 ¦ `dendritic_scan.scan_latest()` — morfologia do grafo de camadas MPS ¦ **NÃO VÁLIDO** ¦ Escaneamento dendrítico é observabilid |
| 47 | `CRITICAL` | `kernel_daemon/scheduler.py:218` | `AUDIT_CRITICAL_KILO_1C.md` | ¦ kernel_daemon/scheduler.py:218 ¦ `ignition.cycle(bundle)` — GWT-lite broadcast diversity + synergy ¦ **NÃO VÁLIDO** ¦ Ignition é broadcast global de workspace |
| 48 | `CRITICAL` | `kernel_daemon/scheduler.py:228` | `AUDIT_CRITICAL_KILO_1C.md` | ¦ kernel_daemon/scheduler.py:228 ¦ `rca.register_failure("kernel.cycle", str(e), t0)` — registro de causa raiz ¦ **NÃO VÁLIDO** ¦ Falha no próprio RCA impede ap |
| 49 | `CRITICAL` | `kernel_daemon/scheduler.py:65` | `AUDIT_CRITICAL_KILO_1C.md` | ¦ kernel_daemon/scheduler.py:65 ¦ `attractor.rehydrate() + attractor.push() + attractor.features()` + `phi_layer.features()` ¦ **NÃO VÁLIDO** ¦ Atratores e phi_ |
| 50 | `CRITICAL` | `kernel_hooks/compute.py` | `AUDIT_CRITICAL_HERMES_PART2.md` | - O único item **NÃO VÁLIDO** (001) está em `kernel_hooks/compute.py`, a borda de computação que alimenta o Soul. A correção recomendada é de baixo custo (fatia |
| 51 | `HIGH` | `adapters.py:42` | `AUDIT_HIGH_KILO_1B.md` | ¦ 42 ¦ 40 ¦ fallback-return-in-except ¦ **BUG REAL** ¦ `collect_kernel_bundle()`: **cópia exata de `adapters.py:42`** — `except Exception: return {}`. Mesma fal |
| 52 | `HIGH` | `bion_alpha_function.py:120` | `AUDIT_HIGH_2A2.md` | ¦ bion_alpha_function.py:120 ¦ unlogged-broad-except ¦ BUG REAL ¦ `except Exception` no cálculo de `entropy_factor` define `1.0` sem log; erro em `neutrosophic_ |
| 53 | `HIGH` | `desire_engine.py:218` | `AUDIT_HIGH_2A2.md` | ¦ desire_engine.py:218 ¦ unlogged-broad-except ¦ BUG REAL ¦ `compute` define `intensity=0.0` em qualquer exceção na comparação target/current; erro de tipo/dado |
| 54 | `HIGH` | `e.py` | `AUDIT_HIGH_KILO_1B.md` | ¦ 4 ¦ 104 ¦ fallback-return-in-except ¦ **BUG REAL** ¦ Criação de `BetaElement` falha → retorna `out` default (metabolized=False) sem logging. Perda silenciosa  |
| 55 | `HIGH` | `hawking_motivation.py:184` | `AUDIT_HIGH_2A2.md` | ¦ hawking_motivation.py:184 ¦ random-synthetic-value ¦ BUG REAL ¦ `random.random()` em `_extract_correlations` decide quais correlações preservar na evaporação; |
| 56 | `HIGH` | `i.py` | `AUDIT_HIGH_KILO_1B.md` | ## Plano de Correção Consolidado (apenas BUG REAL) |
| 57 | `HIGH` | `k.py` | `AUDIT_HIGH_KILO_1B.md` | ¦ 27 ¦ 42 ¦ fallback-return-in-except ¦ **BUG REAL** ¦ `_publish()` HTTP fallback: `except Exception: return False` — POST `/mesh/publish` falha (daemon standal |
| 58 | `HIGH` | `memory/provenance.py:25` | `AUDIT_HIGH_2A1.md` | ¦ memory/provenance.py:25 ¦ unlogged-broad-except ¦ BUG REAL ¦ `provenance_signature` engole erro de encoding e usa `b""` — gera hash determinístico mas vazio,  |
| 59 | `HIGH` | `orchestration/governance.py:148` | `AUDIT_HIGH_2A1.md` | ¦ orchestration/governance.py:148 ¦ unlogged-broad-except ¦ BUG REAL ¦ `_load` trust scores: engole exceção e zera `self._scores = {}` — perde scores persistido |
| 60 | `HIGH` | `orchestration/governance.py:157` | `AUDIT_HIGH_2A1.md` | ¦ orchestration/governance.py:157 ¦ unlogged-broad-except ¦ BUG REAL ¦ `_save_scores` falha escrita atômica; `pass` após cleanup de tmp — falha de persistência  |
| 61 | `HIGH` | `orchestration/governance.py:286` | `AUDIT_HIGH_2A1.md` | ¦ orchestration/governance.py:286 ¦ unlogged-broad-except ¦ BUG REAL ¦ `_save` quarantine records: mesmo padrão — falha de persistência de quarentena engolida.  |
| 62 | `HIGH` | `orchestration/governance.py:476` | `AUDIT_HIGH_2A1.md` | ¦ orchestration/governance.py:476 ¦ fallback-return-in-except ¦ BUG REAL ¦ `CircuitBreaker._read_store` retorna `{}` em falha — estado de circuit breaker perdid |
| 63 | `HIGH` | `p.py` | `AUDIT_HIGH_KILO_1B.md` | ¦ 9 ¦ 53 ¦ unlogged-broad-except ¦ **BUG REAL** ¦ `_publish_modulation()`: `except Exception: return False` — publicação no bus/HTTP falha silenciosamente. Métr |
| 64 | `HIGH` | `psychology/scars.py:115` | `AUDIT_HIGH_2B1.md` | ¦ psychology/scars.py:115 ¦ fallback-return-in-except ¦ BUG REAL ¦ `except Exception` engole erro de BD e retorna `[]` sem logging; perda de visibilidade em fal |
| 65 | `HIGH` | `r.py` | `AUDIT_HIGH_KILO_1B.md` | ¦ 7 ¦ 44 ¦ silent-except ¦ **BUG REAL** ¦ `write_modulation()`: `except OSError: pass` — falha de escrita atômica (disco cheio, permissão, NFS) ignorada. Consum |
| 66 | `HIGH` | `s.py` | `AUDIT_HIGH_KILO_1B.md` | ¦ 1 ¦ 42 ¦ unlogged-broad-except ¦ **BUG REAL** ¦ `collect_kernel_bundle()` engole `Exception` e retorna `None` sem logging. Falha de barramento (mesh indisponí |
| 67 | `HIGH` | `safety/gate.py:100` | `AUDIT_HIGH_2B1.md` | ¦ safety/gate.py:100 ¦ fallback-return-in-except ¦ BUG REAL ¦ `except Exception` no `_apply_refusal_contract` externo engole tudo com `pass`; contrato de recusa |
| 68 | `HIGH` | `safety/gate.py:140` | `AUDIT_HIGH_2B1.md` | ¦ safety/gate.py:140 ¦ fallback-return-in-except ¦ BUG REAL ¦ Em `_apply_pedagogical`, erro no motor pedagógico engolido com `pass`; camada TEACH/REFUSE pode se |
| 69 | `HIGH` | `safety/gate.py:18` | `AUDIT_HIGH_2B1.md` | ¦ safety/gate.py:18 ¦ unlogged-broad-except ¦ BUG REAL ¦ Import opcional de `ConstitutionalGate` falha silenciosamente; sem log, impossível diagnosticar ausênci |
| 70 | `HIGH` | `safety/gate.py:42` | `AUDIT_HIGH_2B1.md` | ¦ safety/gate.py:42 ¦ fallback-return-in-except ¦ BUG REAL ¦ Falha ao instanciar gate (ex.: BD inacessível) define `_GATE_FAILED` mas não loga; retorno `None` m |
| 71 | `HIGH` | `safety/gate.py:71` | `AUDIT_HIGH_2B1.md` | ¦ safety/gate.py:71 ¦ fallback-return-in-except ¦ BUG REAL ¦ Em `_apply_refusal_contract`, erro no `classify_refusal_context` cai em fallback que tenta tags dur |
| 72 | `HIGH` | `safety/gate.py:79` | `AUDIT_HIGH_2B1.md` | ¦ safety/gate.py:79 ¦ fallback-return-in-except ¦ BUG REAL ¦ Segundo `except Exception` (linha 79) engole erro do fallback de tags duras com `pass`; recusa rígi |
| 73 | `HIGH` | `safety/matrix.py:16` | `AUDIT_HIGH_2B1.md` | ¦ safety/matrix.py:16 ¦ unlogged-broad-except ¦ BUG REAL ¦ Import opcional de `PermissionMatrix` falha silenciosamente; sem log, ambiente sem módulo canônico pa |
| 74 | `HIGH` | `server/erika_torch_server.py:294` | `AUDIT_HIGH_2B1.md` | ¦ server/erika_torch_server.py:294 ¦ fallback-return-in-except ¦ BUG REAL ¦ `_summarize_attention` engole qualquer erro e retorna `{}`; telemetria de atenção pe |
| 75 | `HIGH` | `server/erika_torch_server.py:628` | `AUDIT_HIGH_2B1.md` | ¦ server/erika_torch_server.py:628 ¦ fallback-return-in-except ¦ BUG REAL ¦ Captura de `prompt_hidden` (feature opcional) engole erro com `pass`; falha silencio |
| 76 | `HIGH` | `shared_workspace/store.py:81` | `AUDIT_HIGH_2B1.md` | ¦ shared_workspace/store.py:81 ¦ fallback-return-in-except ¦ BUG REAL ¦ `_provenance`: erro ao gerar envelope MINJA (assinatura/trust/quarantine) retorna envelo |
| 77 | `HIGH` | `soma/probe.py:92` | `AUDIT_HIGH_2B1.md` | ¦ soma/probe.py:92 ¦ silent-except ¦ BUG REAL ¦ `except ValueError` ao parsear `power_w` do `nvidia-smi` engole com `pass`; métrica de potência perdida sem rast |
| 78 | `HIGH` | `swap_scheduler.py:106` | `AUDIT_HIGH_2A2.md` | ¦ swap_scheduler.py:106 ¦ unlogged-broad-except ¦ BUG REAL ¦ `except Exception` em `_executor_activations()` retorna `None` sem log; falha de saúde do executor  |
| 79 | `HIGH` | `swap_scheduler.py:118` | `AUDIT_HIGH_2A2.md` | ¦ swap_scheduler.py:118 ¦ unlogged-broad-except ¦ BUG REAL ¦ `except Exception` no POST `/erika/unload` define `ok=False` sem log; erro de rede/servidor não ras |
| 80 | `HIGH` | `swap_scheduler.py:132` | `AUDIT_HIGH_2A2.md` | ¦ swap_scheduler.py:132 ¦ unlogged-broad-except ¦ BUG REAL ¦ `except Exception` no POST `/erika/reload` define `ok=False` sem log; falha de reload silenciosa. ¦ |
| 81 | `HIGH` | `swap_scheduler.py:96` | `AUDIT_HIGH_2A2.md` | ¦ swap_scheduler.py:96 ¦ unlogged-broad-except ¦ BUG REAL ¦ `except Exception` no bloco de modulação falha em silêncio (`self.state["modulation"] = None`) sem l |
| 82 | `MEDIUM` | `activation_beta/spiking_glial.py:100` | `AUDIT_MEDIUM_1.md` | ### 5. `activation_beta/spiking_glial.py:100` — **BUG / RISCO REAL** |
| 83 | `MEDIUM` | `agents/external_cli_agent.py:401` | `AUDIT_MEDIUM_1.md` | ### 34. `agents/external_cli_agent.py:401` — **BUG / RISCO REAL** |
| 84 | `MEDIUM` | `agents/external_cli_agent.py:414` | `AUDIT_MEDIUM_1.md` | ### 35. `agents/external_cli_agent.py:414` — **BUG / RISCO REAL** |
| 85 | `MEDIUM` | `e.py` | `AUDIT_MEDIUM_2.md` | ¦ 5 ¦ 26 ¦ `except (TypeError, ValueError):` (em `_f`) ¦ **BUG / RISCO REAL** ¦ Função `_f` usada em **todo o `build_host_state`** para converter campos crítico |
| 86 | `MEDIUM` | `r.py` | `AUDIT_MEDIUM_2.md` | ¦ 14 ¦ 477 ¦ `"modularity": {"passed": True, "score": 0.9},` ¦ MOCK_SIMULATED ¦ **BUG / RISCO REAL** ¦ **Métrica hardcoded** `0.9` — auditoria real (linhas 465- |
| 87 | `MEDIUM` | `y.py` | `AUDIT_MEDIUM_2.md` | ¦ 9 ¦ 106 ¦ `except Exception as e:  # noqa: BLE001` (em `_persist`) ¦ **BUG / RISCO REAL** ¦ Persistência **append-only WAL** do SQLite. Falha silenciosa **per |

---

## ENCERRAMENTO — reconciliação 2026-12-09 [DADO]

Auditoria cruzada (Solar/Nous + Devin) reconciliou este plano contra o
histórico de commits:

- **84 RESOLVIDA · 3 OBSOLETA · 0 PARCIAL · 0 ABERTA** — nenhum defeito do
  plano sobrevive em HEAD. Commits de fechamento: `3c85434` (maioria),
  `d12d9fb` (16 módulos restantes), mais a campanha de lint de 2026-12-09
  (`de781ac` waves 1–7, `b13000c` EXE001, `117397d` manual src/, `e263e0f`
  scripts+tests, `753943c` vendor/) → `ruff check .` = 0 achados.
- Itens 10–50 marcados NÃO VÁLIDO foram corrigidos por hardening nos
  mesmos commits — estado efetivo "resolvido", não reabrir.
- Item 56 (`integration_loop/api.py:87`): conflito plano×fonte — a fonte
  classificava como ACEITÁVEL (sanitização CWE-209). Registrado como
  falso positivo do plano.
- 9 linhas tinham célula de arquivo corrompida (`e.py`…`y.py`) —
  reconstruídas por conteúdo no relatório interno de reconciliação.
- **Ressalva honesta**: o censo 629→0 contém ~400 `noqa: BLE001`, apenas
  ~22 com justificativa textual — ~237 supressões nuas pendentes de
  revisão (nova pendência editorial, P1).
- Mapeamento de módulos sem wiring (70/956 símbolos sem referência
  externa; 7 mortos sem teste, 33 test-only) registrado internamente.
