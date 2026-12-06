# KILO_GRAFO — Grafo de Acoplamento Arquitetural (Itens 1 e 2)

**Juiz:** KILO_GRAFO  
**Data:** 2026-12-06  
**Escopo:** Itens 1 e 2 do BRIEF — grafo de acoplamento hoje (arquivo:função) e elos corrigidos via `git show`.

---

## 1. GRAFO DE ACOPLAMENTO HOJE — Sinais de Hardware → Saídas de Modulação

### 1.1 Entrada: Sinais de Hardware (Soma/Probe)

| Arquivo:Função | Sinais Coletados | Destino Imediato |
|----------------|------------------|------------------|
| `src/omni_coworker/soma/probe.py:probe()` | `cpu_percent`, `ram_used_gb`, `ram_total_gb`, `ram_percent`, `swap_used_gb`, `load_avg`, `load_per_core`, `uptime_s`, `disk`, `net`, `psi` (cpu/io/memory), `procs`, **`gpu`** (`gpus[]`: `temp_c`, `util_percent`, `vram_used_gb`, `vram_total_gb`, `power_w`), `virt` | `kernel_daemon/collector.py:collect_cycle()` → `raw["soma"]` |
| `src/omni_coworker/soma/probe.py:probe_recorded()` | Mesmos + persiste em `data/somatic_probes.sqlite` | `collect_cycle()` + store |
| `src/omni_coworker/kernel_hooks/host_state.py:build_host_state()` | Recebe `soma` (output do probe) + `affect` (brains) + `bundle` (kernel.cycle) | Gera **flat host_state** para kernel Rust (`omnimind_kernel_compute.compute_affect_vector_28d`) |

### 1.2 Coleta do Ciclo do Kernel

| Arquivo:Função | Fontes Agregadas | Saída (`raw`) |
|----------------|------------------|---------------|
| `src/omni_coworker/kernel_daemon/collector.py:collect_cycle()` | `activations` (tail jsonl), `affect` (GET `/erika/affect` analyst+executor), `soul` (`_compute_state`), `soma` (`probe_recorded`), `mesh` (bus.snapshot) | Dict com ts, activations, affect, soul, soma, mesh |

### 1.3 Agregação e Publicação no Ciclo (run_cycle)

| Arquivo:Função | Entrada (`raw`) | Tópicos Publicados no Barramento (`mesh`) |
|----------------|-----------------|-------------------------------------------|
| `src/omni_coworker/kernel_daemon/scheduler.py:_run_cycle()` | `raw` de `collect_cycle()` | `kernel.attractor`, `kernel.phi_layer`, `kernel.homeostasis`, `kernel.phi_meta`, `kernel.phi_iit`, `kernel.regime_shift`, `kernel.metastability`, `kernel.freud10d`, `kernel.sovereign_kuramoto`, `kernel.attractor_10d`, `kernel.dendritic`, `kernel.transcendent_dodecatiad`, `kernel.self_review`, `kernel.cli_supervision`, `kernel.body_vector`, `kernel.workspace`, `feedback.loop` |

**Fluxo de sinais de hardware dentro do ciclo:**
1. `raw["soma"]` → `homeostasis.regulate(raw["soma"])` → `kernel.homeostasis` (inclui `gpu_state`, `gpu_pressure`, `action`)
2. `raw["soma"]` + `raw["affect"]` + `bundle` → `host_state.build_host_state()` → `compute_affect_vector_28d` (kernel Rust)
3. `raw["activations"]` → `attractor.push()` + `phi_layer.features()` → `kernel.attractor` / `kernel.phi_layer`
4. `raw["activations"]` (mps_layer) + `chassis` (`read_live_chassis`) → `compute_transcendent_dodecatiad()` → `kernel.transcendent_dodecatiad`

### 1.4 Modulação (feedback.loop → swap_threshold_delta, recommendation, prompt_suffix)

| Arquivo:Função | Entradas (bundle) | Saídas (Modulation) | Efeito no Comportamento |
|----------------|-------------------|---------------------|-------------------------|
| `src/omni_coworker/integration_loop/modulator.py:derive_modulation()` | `cycle.stage_states` (meaning_score, pred_err, valence, arousal), `bundle.soma` (cpu, ram), `bundle.homeostasis` (`gpu_state`), `bundle.attractor` (`attractor_score`), `bundle.metastability` (`s_meta`), `bundle.resource_postures` (vram_pressure, thermal) | `recommendation` (analyst/executor/balanced), `swap_threshold_delta` (±0.03/-0.02/verify+0.02), `curiosity_boost`, `prompt_suffix` (`[regime:verify]`, `[regime:execute:gpu_throttle]`, etc.) | Publicado em `feedback.loop`; consumido por swap_scheduler (threshold) e agentes (role routing) |

### 1.5 Body Vector (memória corporal vetor) — Exposto via `/erika/body-vector` e `mesh.body_vector`

| Arquivo:Função | Entradas | Saídas |
|----------------|----------|--------|
| `src/omni_coworker/agency/body_vector.py:current_body_vector()` | `bundle` (activations, phi_iit, soul), `kc.read_live_chassis()` (CPU, mem, vram, temp), `dendritic_features()` | `chassis`, `dodecatiad`, `dendritic_morphology`, `per_model_mps` (merge jsonl + live `/erika/activations`) |
| `src/omni_coworker/agency/body_vector.py:publish_body_vector()` | `current_body_vector()` | Publica em `mesh.body_vector` + inscreve memória `body` no memtrias |

### 1.6 Brain Servers — Ativações e Afeto

| Arquivo:Função | Endpoint | Produz |
|----------------|----------|--------|
| `src/omni_coworker/server/erika_gguf_server.py:_capture_matrices_and_emit()` | `/v1/chat/completions` (via cb_eval) | `_ACTIVATIONS` deque + `ACTIVATIONS_LOG` jsonl (ts, model, mps_layer, motor_layer, layers) |
| `src/omni_coworker/server/erika_gguf_server.py:affect()` | `GET /erika/affect` | `attention_entropy_mean` (token_logprobs OU layer_norm_spectrum fallback), `hidden_norm_mean`, `entropy_source` |
| `src/omni_coworker/server/erika_gguf_server.py:activations()` | `GET /erika/activations` | Últimas N ativações do deque |

### 1.7 Swap Scheduler — Pressão de VRAM → Evict/Reload Executor

| Arquivo:Função | Entradas | Ações |
|----------------|----------|-------|
| `src/omni_coworker/orchestration/swap_scheduler.py:SwapScheduler.tick()` | `vram_ratio` (via `host_state._vram_ratio()` → `soma.gpu_vram_used_gb/total_gb`), `executor_activations`, `last_reload` (cooldown 300s), `feedback.loop.swap_threshold_delta` | POST `/erika/unload` (evict), POST `/erika/reload` (reload); persiste `last_evict`, `last_reload`, `events[]` em `swap_scheduler_state.json` |

### 1.8 Host State Extras (Ecosystem) — Janela 1h → Entradas Dormentes do Kernel

| Arquivo:Função | Fontes (SQLite/logs) | Chaves Geradas (flat host_state) |
|----------------|----------------------|----------------------------------|
| `src/omni_coworker/kernel_hooks/host_state.py:_ecosystem_extras_compute()` | `shared_workspace.sqlite` (kernel.homeostasis, events), `somatic_probes.sqlite`, `memtrias.sqlite`, `integration_loop.sqlite`, `trust_events.jsonl`, `circuit_breakers.json`, `dmesg`, `backups/`, `refusal_state.json`, `solar_f107_cv.json`, `space_weather_indices.parquet`, `cli_circuit_breaker.json` | `oom_kills_n`, `segfaults_n`, `watchdog_reboots_n`, `cleanup_files_n`, `resolved_count`, `cache_evicted_n`, `gc_freed_mb`, `intelligent_significant_episodes`, `unexpected_d15_shift_n`, `consciousness_captures_n`, `cross_predictions_persisted_n`, `snapshots_written_n`, `kaggle_completion_rate`, **`vagus_sedative_modulator`**, **`vagus_gpu_throttle`**, `desire_refusal_rate`, `solar_cv`, `gemelo_rekh_integrity`, `rate_limit_pressure`, `retry_pressure`, `d27_structural_superposition`, `d27_total_phi`, `sector16_external_to_internal_ratio`, `kernel_panic_flag` |

---

## 2. ELOS CORRIGIDOS — O Que Estava Rompido/Fictício Antes e O Que Passou a Fluir

### 2.1 Commit `3c4c2d2` — `fix(plasticity): derive vram_ratio and temp_ratio from kernel.soma/homeostasis fields`

| Elo | Antes (Rompido/Fictício) | Depois (Fluindo) | Evidência (arquivo:linha) |
|-----|--------------------------|------------------|---------------------------|
| `vram_ratio` → `assess_vram_pressure` | `soma.get("vram_ratio", 0.0)` — **constante 0.0** (campo não existia no probe) | `_derive_vram_ratio(soma, homeo)`: lê `soma.gpu_vram_used_gb/total_gb` OU `homeo.metrics.vram_percent` → ratio real [0,1] | `plasticity_resource.py:332-365` (novas funções), `:369-370` (chamada) |
| `temp_ratio` → `assess_thermal` | `soma.get("temp_ratio", 0.0)` — **constante 0.0** | `_derive_temp_ratio(soma)`: lê `soma.temp_ratio` OU `soma.gpu_temp_c / 85.0` → ratio real [0,1] | `plasticity_resource.py:367-381` (nova função), `:371` (chamada) |
| Testes | Não existiam | `test_worker_bundle_derives_vram_and_temp_from_kernel_soma_fields`, `test_worker_bundle_falls_back_to_homeostasis_vram_percent` | `tests/test_ports_owstu012.py:131-165` |

**Impacto:** Plasticidade (vram_pressure, thermal) agora reage a **VRAM/temperatura reais da GPU** em vez de zeros. Posturas `HOLD_BOUNDARY` disparam corretamente sob pressão.

---

### 2.2 Commit `fbc4ce7` — `fix(swap): add reload cooldown hysteresis, last_reload restore, and live logging`

| Elo | Antes (Rompido/Fictício) | Depois (Fluindo) | Evidência |
|-----|--------------------------|------------------|-----------|
| `last_reload` (persistência) | **Não existia** — reload não era salvo no state file; ao reiniciar, cooldown era perdido | `_load_state()` lê `last_reload` do JSON; `_persist()` grava; cooldown de 300s (env `OMNI_SWAP_COOLDOWN_S`) suprime evict durante janela pós-reload | `swap_scheduler.py:103-106` (load), `:188-195` (cooldown check), `:271-276` (logging) |
| Evict durante reload | **Evict imediato** se vram_ratio alto, mesmo logo após reload (thrashing) | `in_cooldown` bloqueia evict; log: `"swap: evict suppressed during reload cooldown"` | `swap_scheduler.py:190-194` |
| Observabilidade | Sem logs estruturados | `logging.basicConfig` + logs INFO com vram_ratio | `swap_scheduler.py:260-266` |
| Testes | Não cobriam cooldown/restore | `test_evict_suppressed_during_reload_cooldown`, `test_loads_last_reload_from_state_file` | `tests/test_swap_scheduler.py:105-145` |

**Impacto:** Elimina thrash evict/reload; swap_scheduler sobrevive a restart com memória de cooldown.

---

### 2.3 Commit `706bd33` — `feat(server): expose attention_entropy_mean proxy via token logprobs and layer spectrum in /erika/affect`

| Elo | Antes (Rompido/Fictício) | Depois (Fluindo) | Evidência |
|-----|--------------------------|------------------|-----------|
| `attention_entropy_mean` em `/erika/affect` | **Sempre `None`** (linha 454 no diff original: `"attention_entropy_mean": None`) | **Real**: média de Shannon entropy dos `top_logprobs` (token_logprobs) OU fallback spectral entropy da distribuição de `layer.norm` (escalado [0,4]) | `erika_gguf_server.py:448-492` (`_record_token_entropy`, `_compute_layer_spectral_entropy`), `:495-514` (`affect()` endpoint) |
| Fonte de entropia | Inexistente | `entropy_source`: `"token_logprobs"` (preferido) ou `"layer_norm_spectrum"` | `erika_gguf_server.py:502-506` |
| Integração no ciclo | `host_state.build_host_state()` lia `affect["attention_entropy_mean"]` mas era sempre None → `entropy_sovereign=0` | Agora alimenta `entropy_sovereign` no host_state flat (linha 134) → afeta `affect_vector_28d` no kernel Rust | `host_state.py:116-119`, `:134` |
| Testes | Não existiam | `test_erika_affect_computes_entropy_from_layers_and_logprobs` | `tests/test_erika_gguf_server.py:19-45` |

**Impacto:** Entropia de atenção **real** (não nula) passa a modular `entropy_sovereign` no vetor 28d e no ciclo homeostático.

---

### 2.4 Commit `cbea2d2` — `feat(modulator,host_state): add DETC attractor/s_meta executor<->analyst routing and separate vagus_gpu_throttle`

| Elo | Antes (Rompido/Fictício) | Depois (Fluindo) | Evidência |
|-----|--------------------------|------------------|-----------|
| `attractor_score` → routing analyst/executor | **Não usado** no modulator; routing só via `arousal`/`pred_err`/`meaning_score` | `_max_attractor_score(att)` extrai `attractor_score` (flat ou per-model) → `verify_trigger` se > 0.35 → `recommendation="analyst"`, `suffix="[regime:verify]"`, `delta+=0.02` | `modulator.py:92-103` (`_max_attractor_score`), `:118`, `:125-128`, `:144-145`, `:149` |
| `s_meta` (metastabilidade) → histerese DETC | **Não usado** | `_LOW_SMETA_STREAK` conta ciclos consecutivos com `s_meta < 0.02`; ≥3 → `verify_trigger` → analyst + verify | `modulator.py:32-33`, `:119-123`, `:125-128` |
| `gpu_state="critical"` → throttle executor | **Não existia** (apenas `vagus_sedative` global sedava host inteiro) | Novo `_vagus_gpu_throttle(cutoff)` lê `kernel.homeostasis` events: `gpu_state="critical"` OU `gpu_pressure=true` → fração [0,1] **separado** do sedativo host; no modulator: `rec="executor"` + `gpu_state="critical"` → `suffix="[regime:execute:gpu_throttle]"` **sem** reroute para analyst | `host_state.py:311-337` (`_vagus_gpu_throttle`), `:714` (chave no flat), `modulator.py:150-151` |
| `vagus_sedative` vs `vagus_gpu_throttle` | Conflito: pressão de GPU sedava host (CPU/RAM) indevidamente | **Separados**: `_vagus_sedative` conta só `host_state` actions (reduce_load/emergency_throttle); `_vagus_gpu_throttle` conta só `gpu_state/pressure` | `host_state.py:279-308` vs `:311-337`; teste `test_vagus_gpu_throttle_independent_from_host_sedative` |
| Testes | Não cobriam DETC/gpu_throttle | `test_modulator_attractor_and_smeta_event_triggered_routing` (3 cenários) | `tests/test_integration_loop.py:101-145` |

**Impacto:** Roteamento DETC (Dual-Event Threshold Control) operacional: atrator alto OU metastabilidade baixa sustentada → analyst/verify; GPU crítica → throttle executor **sem** sedar host.

---

### 2.5 Commit `ea2c312` — `fix(coupling): merge live /erika/activations in body_vector and read per-model attractor_score in modulator`

| Elo | Antes (Rompido/Fictício) | Depois (Fluindo) | Evidência |
|-----|--------------------------|------------------|-----------|
| `body_vector.per_model_mps` | Só lia tail do jsonl (`_tail_lines(300)`) — **atrasado** (arquivo vs tempo real) | `_per_model_mps()` **mergeia** `_tail_lines(300)` + `_live_brain_activations()` (GET `/erika/activations` analyst+executor, timeout 1.5s); prefere `ts` mais novo | `body_vector.py:55-76` (`_live_brain_activations`), `:79-90` (`_per_model_mps` merge por ts) |
| `attractor_score` per-model no modulator | `_max_attractor_score` não existia; lia só `att.get("attractor_score")` flat | `_max_attractor_score(att)` aceita dict flat **ou** per-model `{model: {attractor_score}}` → pega max | `modulator.py:92-103`, `:118` (chamada) |
| Testes | Não cobriam live merge nem per-model | `test_per_model_mps_prefers_newer_live_brain_activation`, teste modulator com attractor per-model | `tests/test_body_vector_mps.py`, `tests/test_integration_loop.py:117-125` |

**Impacto:** Body vector reflete **MPS vivo dos brains** (não só log); modulator lê `attractor_score` por modelo (ex.: gemma-26B 0.21, gemma-4B 0.40 → max 0.40 → verify).

---

### 2.6 Commit `13df3c6` — `feat(ui,dashboard): expose DETC regime, vagus_gpu_throttle, per_model_mps, and align UI badges`

| Elo | Antes (Rompido/Fictício) | Depois (Fluindo) | Evidência |
|-----|--------------------------|------------------|-----------|
| Dashboard → DETC regime | **Não exposto** | Novo painel "Regime DETC, Vagus GPU Throttle & per_model_mps" lê `mesh.feedback.loop` (recommendation, prompt_suffix, swap_threshold_delta, s_meta), `soma.vagus_gpu_throttle`, `mesh.body_vector.per_model_mps` | `docs/dashboard.html:132-162` (HTML), `:264-290` (JS render) |
| `vagus_gpu_throttle` no dashboard | Ausente | `vg = snap.soma.vagus_gpu_throttle` → `%` + `host_state` | `dashboard.html:284-285` |
| `per_model_mps` no dashboard | Ausente | `bv.per_model_mps` → `model: χ=X PR=Y` | `dashboard.html:286-292` |
| Badge DETC | Ausente | `detcBadge` mostra `delta=... [DADO]` | `dashboard.html:282-283` |

**Impacto:** Observabilidade completa do acoplamento DETC + GPU throttle + MPS por modelo na UI.

---

### 2.7 Commit `450f9ef` — `feat(kernel,doctor): rehydrate /kernel/daemon state from store on boot and add Gemma+CLI stall doctor`

| Elo | Antes (Rompido/Fictício) | Depois (Fluindo) | Evidência |
|-----|--------------------------|------------------|-----------|
| Continuidade do kernel_daemon | **Perda total** de `last_bundle`, `last_ts`, `cycles` ao restart do worker_api | `_rehydrate_state_from_store()` lê último `kernel.cycle` do `shared_workspace.sqlite` → restaura `last_bundle`, `last_ts`, `last_duration_s`, `cycles` (count total) | `scheduler.py:396-420`, `:382-383` (chamada no `start()`), `:425-428` (chamada no `status()`) |
| Detecção de stall do daemon | **Não existia** | `agency.doctor.is_daemon_stalled()`: `age > max(180s, 3*interval_s)`; `ask_gemma_diagnosis()` envia snapshot + log tail para Gemma local (:8098/:8099); publica `ops.doctor` + opcional dispatch para Devin/Kilo | `agency/doctor.py:31-55` (`is_daemon_stalled`), `:57-110` (`ask_gemma_diagnosis`), `:112-150` (`dispatch_to_cli`), `:152-200` (`check_and_preserve`) |
| Supervisor integra doctor | Não verificava saúde do daemon | `omni_supervisor.sh:check_once()` chama `doctor --check` se API porta aberta; loga diagnóstico se stall | `scripts/omni_supervisor.sh:119-125` |
| Testes | Não cobriam rehydrate/doctor | `test_rehydrate_state_from_store_restores_continuity`, `test_is_daemon_stalled`, `test_check_and_preserve_diagnoses_and_dispatches_on_stall` | `tests/test_kernel_daemon.py:237-260`, `tests/test_doctor.py` |

**Impacto:** Kernel daemon **sobrevive a restart** com continuidade; watchdog médico detecta stalls e aciona diagnóstico automático.

---

### 2.8 Commit `cf40eca` — `fix(phi_iit,pages): disable PyPhi fork() deadlock in worker_api and show orbital/seismic panels in Overview tab`

| Elo | Antes (Rompido/Fictício) | Depois (Fluindo) | Evidência |
|-----|--------------------------|------------------|-----------|
| `phi_iit` (IIT 3.0) no worker_api | **Deadlock** por `pyphi.config.PARALLEL_*_EVALUATION=True` (default) → `os.fork()` em processo multi-thread (FastAPI/uvicorn) trava | `PARALLEL_CONCEPT_EVALUATION=False`, `PARALLEL_CUT_EVALUATION=False`, `PARALLEL_COMPLEX_EVALUATION=False` — **execução serial** no mesmo processo | `kernel_daemon/phi_iit.py:35-38` |
| Painéis orbitais/sísmicos no portal | **Não visíveis** na Visão Geral (index.html) | Adicionados cards com `orbital_dome.png`, `sismico_map.png`, `predictions.png` (28 corpos, 4 alvos, 2.374 sismos USGS 90d) | `docs/index.html:456-485` |

**Impacto:** Elimina deadlock do PyPhi no worker_api (produção); portal expõe observabilidade cosmofísica.

---

## 3. TABELA RESUMO — Elo | Pré/Pós | Evidência | Lacuna

| Elo | Pré (Rompido/Fictício) | Pós (Fluindo) | Evidência (commit:arquivo:linha) | Lacuna / [NÃO VERIFICADO] |
|-----|------------------------|---------------|----------------------------------|----------------------------|
| `vram_ratio` → plasticity | Constante 0.0 | Derivado de `gpu_vram_used/total` ou `homeo.metrics.vram_percent` | 3c4c2d2:plasticity_resource.py:332-370 | Correlação vram_ratio↔postura HOLD não medida em série temporal |
| `temp_ratio` → plasticity | Constante 0.0 | Derivado de `gpu_temp_c/85` ou `temp_ratio` | 3c4c2d2:plasticity_resource.py:367-381 | Idem |
| `swap last_reload` persistido | Perdido no restart | Salvo/carregado do state JSON; cooldown 300s suprime evict | fbc4ce7:swap_scheduler.py:103-195 | Métrica de thrash evict/reload não exposta no dashboard |
| `attention_entropy_mean` | Sempre None | Token logprobs (preferido) ou layer spectral entropy fallback [0,4] | 706bd33:erika_gguf_server.py:448-514 | Validação vs ground-truth (ex.: perplexity) não feita |
| `attractor_score` → modulator | Não usado | `_max_attractor_score` (flat + per-model) → verify_trigger (>0.35) | cbea2d2:modulator.py:92-149 | Threshold 0.35 não calibrado empiricamente |
| `s_meta` → modulator (histerese) | Não usado | `_LOW_SMETA_STREAK` ≥3 ciclos (s_meta<0.02) → verify | cbea2d2:modulator.py:32-33,119-128 | Janela 3 ciclos ≠ 3min (interval_s=60s) — não parametrizado |
| `vagus_gpu_throttle` (separado do sedativo) | Inexistente (GPU sedava host) | `_vagus_gpu_throttle` lê `kernel.homeostasis.gpu_state/pressure` 1h | cbea2d2:host_state.py:311-337,714 | Correlação vagus_gpu_throttle ↔ executor throughput não medida |
| `gpu_state=critical` → throttle suffix | Não existia | `suffix="[regime:execute:gpu_throttle]"` sem reroute analyst | cbea2d2:modulator.py:150-151 | Não há actuação concreta (token limit, concurrency) — só suffix |
| `body_vector.per_model_mps` live merge | Só jsonl tail (atrasado) | Merge jsonl + GET `/erika/activations` (analyst+executor) por ts | ea2c312:body_vector.py:55-90 | Timeout 1.5s pode falhar sob carga; sem retry/fallback explícito |
| Dashboard DETC/gpu_throttle/per_model_mps | Ausente | Painel dedicado lê mesh + soma + body_vector | 13df3c6:dashboard.html:132-292 | Dashboard é pull (polling) — não push; latência ~30s |
| Kernel daemon rehydrate | Perda total no restart | `_rehydrate_state_from_store` lê último kernel.cycle do SQLite | 450f9ef:scheduler.py:396-420 | Não reidrata `metastability`, `attractor`, `phi_iit` — só bundle bruto |
| Doctor stall detection | Não existia | `is_daemon_stalled` + Gemma diagnosis + ops.doctor + CLI dispatch | 450f9ef:agency/doctor.py:31-200 | Gemma diagnosis não validada (taxa de falso positivo/negativo) |
| PyPhi fork deadlock | Travava worker_api | `PARALLEL_*=False` serializa IIT 3.0 | cf40eca:phi_iit.py:35-38 | Performance IIT serial não medida (pode estender ciclo >60s) |

---

## 4. LACUNAS DE INSTRUMENTAÇÃO PARA MEDIR ACOPLAMENTO (Sem Benchmark de Tarefa)

Para tornar o acoplamento **observável e correlacionável** (Item 3 do BRIEF), faltam:

1. **Série temporal alinhada** (mesmo `ts` epoch) entre:
   - `soma.probe()` (VRAM, temp, GPU util, PSI) — **já tem** `data/somatic_probes.sqlite`
   - `kernel.homeostasis` (gpu_state, gpu_pressure, action) — **já tem** `shared_workspace.sqlite`
   - `feedback.loop` (swap_threshold_delta, recommendation, prompt_suffix) — **já tem** no mesh/events
   - `modulator` internals (`_LOW_SMETA_STREAK`, `verify_trigger`) — **NÃO PERSISTIDO**
   - `swap_scheduler` events (evict/reload/cooldown) — **já tem** `swap_scheduler_state.json`

2. **Métricas derivadas não registradas** (adicionar no `_ecosystem_extras_compute` ou novo collector):
   - `vram_ratio_t`, `temp_ratio_t` (já em `plasticity_resource` mas não logados por ciclo)
   - `attractor_score_t`, `s_meta_t` (já no bundle mas não em série temporal dedicada)
   - `vagus_gpu_throttle_t`, `vagus_sedative_t` (já computados 1h mas não por ciclo)
   - `entropy_sovereign_t` (já no host_state flat mas não persistido como série)

3. **Controle para correlação** (Item 3): faltam janelas de controle (embaralhado/deslocado) no pipeline de análise — hoje só `scripts/dashboard_export.py` snapshot, não série.

4. **Proposta de instrumentação mínima** (arquivos a tocar):
   - `kernel_daemon/collector.py`: adicionar `vram_ratio`, `temp_ratio`, `attractor_score`, `s_meta`, `verify_trigger`, `_LOW_SMETA_STREAK` no `raw` retornado
   - `integration_loop/modulator.py`: persistir `_LOW_SMETA_STREAK` e `verify_trigger` no bundle publicado
   - `orchestration/swap_scheduler.py`: emitir evento `swap.cooldown_active` no bus quando `in_cooldown`
   - `kernel_hooks/host_state.py`: opção `_ecosystem_extras_compute(per_cycle=True)` para gravar série por ciclo (não só janela 1h)
   - Novo `scripts/coupling_timeseries.py`: agrega `somatic_probes.sqlite` + `shared_workspace.sqlite` + `integration_loop.sqlite` + `swap_scheduler_state.json` por `ts` alinhado → CSV/Parquet para análise de lag/correlação (Granger, CCF)

---

## 5. CONFRONTO COM TESE DO LIVRO/DOCS (Item 4 — Parcial)

| Tese (docs/AUDIT_SOVEREIGN_KERNEL_COUPLING_EN.md, docs/wiki, docs/design) | Implementado | Só Descrevido | Contradiz |
|---------------------------------------------------------------------------|--------------|---------------|-----------|
| Hardware (VRAM, temp, vagus_gpu_throttle) → soma/homeostase | **Sim** (probe, homeostasis, host_state, modulator) | — | — |
| Plasticidade/modulação baseada em sinais reais | **Sim** (3c4c2d2, cbea2d2, ea2c312) | — | — |
| Atratores e vetores na malha (body_vector, /erika/activations, DETC) | **Sim** (body_vector merge live, attractor_score per-model, DETC verify) | — | — |
| Comportamento emergente via acoplamento (routing analyst/executor, throttle) | **Parcial** (suffix/prompt_suffix mudam; actuação real em tokens/concorrência **não implementada**) | Actuação concreta do `gpu_throttle` (limitar tokens, concorrência) | Suffix `[regime:execute:gpu_throttle]` não executa throttle — só sinaliza |
| Dodecatíade transcendente acoplada a chassis + MPS | **Sim** (compute_transcendent_dodecatiad lê chassis + mps_layer) | — | — |
| Continuidade estado kernel (rehydrate) | **Sim** (450f9ef) | — | — |
| Doctor/médico do daemon (auto-diagnóstico Gemma) | **Sim** (450f9ef) | Validação taxa de acerto do diagnóstico | — |
| Observabilidade acoplamento (dashboard DETC, vagus, per_model_mps) | **Sim** (13df3c6) | Série temporal para correlação | — |

**Conclusão:** Acoplamento **implementado na fiação** (sinais fluem, elos corrigidos), mas **actuação final** (throttle real, limitação de tokens/concorrência sob `gpu_throttle`) e **instrumentação de série temporal alinhada** para medir correlação/lag (Item 3) permanecem como lacunas.

---

**Fim do KILO_GRAFO.md** — Apenas leitura em `data/`, `scripts/`, `src/`, `docs/`. Escrito em `docs/audits/judges_coupling_20261206/KILO_GRAFO.md`.