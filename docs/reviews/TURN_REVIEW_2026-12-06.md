# TURN REVIEW — 2026-12-06 (turno multiagente: agy + devin + kilo-free + gemma + free_router)

**[DADO]** Turno aberto 11:14Z. Escopo: cada daemon/processo em runtime —
saúde, relações de bus, aperfeiçoamentos, feedback loop, modulações de
afeto/metaestabilidade máquina-a-máquina, cruzamento com acervo teórico.

## Snapshot do runtime (evidência própria, 11:14Z)

- **[DADO]** Serviços vivos: worker_api :8081 (kernel_daemon in-process, 60s;
  PID 266137, 17min), analyst :8098 (10h46), executor :8099 **ngl 28/42**
  (3 layers extras na RAM, ~19 tok/s), supervisor 6h52, archive/state_guard
  10h45, pulse_sync 4h37, swap_scheduler 4h58. Supervisor `ok`, `down=[]`.
- **[DADO]** Homeostase (após correção): `state=optimal`, `host_state=optimal`,
  `gpu_state=critical`, `gpu_pressure=true`, `action=monitor`,
  `throttled=false`, `vagus=0.0`. VRAM 20.369/23.034 MiB (90,4%) — GPU
  protegida pelo swap_scheduler, sem sedação global.
- **[DADO]** Ciclos: ~60 kernel.cycle/h; 148.9k eventos; memtrias 782,
  integration_loop 4.098, somatic_probes 8.433. Sem OOM/segv/panic na janela.
- **[DADO]** GitLab auto-push restaurado (token em `/content/gitlab.txt`, 600);
  GitHub+GitLab em `cb434bf`.
- **[DADO]** Gaps de produção no bus (tópicos **zero** nas últimas 4h):
  `agency.x`, `agent.circuit_breaker`, `agent.escalation`, `kernel.x`,
  `mesh.inference.vllm.gemma-4-31b-it-qat-w4a16-ct`, `science.turn`,
  `soma.probe`, `soma.scar`, `soma.x`, `soul.phi`, `soul.x`, `witness.append`.
- **[DADO]** Chaves afetivas ainda 0 por falta de fonte: `neo_friction`,
  `unexpected_d15_shift_n` (hoje), `gc_freed_mb` (0,02 real), `cache_evicted_n`.
- **[DADO]** Corpus: `livro_vfinal.md` (1,69 MB; original em
  `neuro_system_engineering_mathematics/manuscripts/`),
  `neuron_2018_corpus.jsonl` (4,0 MB), `Admissibilidade_..._v2.0.md`
  (39 KB), `acervo_vetorizado` (hypergraph sqlite 88 MB).
- **[DADO]** Corpus bruto (correção — os txt existem em `txt/<artigo>/`,
  profundidade 3): **771 arquivos `*.pdf.txt` (41 MB)** após extrair o
  delta do `txt.tar.gz` (819 entradas); **479 relevantes** p/
  affect/emotion/stress/homeostat; suporte: `raw_pdfs` (769, 2 GB),
  `processed`+`vectors_chunks` (78 MB cada), `graph_math`/`graphs_rich`,
  `audit.csv` (bytes/páginas/chars).

## Seções por agente (consolidadas do /tmp/turn_review)

### agy (runtime + bus)

# Revisão READ-ONLY — Runtime `omni_worker`

## 1. Saúde, Uptime, Erros e Riscos por Daemon

**[DADO]** Todos os 8 PIDs em `runtime_config/pids/*.pid` estão `ALIVE` (GPU: NVIDIA L4 `20369/23034 MiB` = 88,4% `nvidia-smi`; `21.851/24.153 GB` = 90,47% via `/kernel/daemon`, 75–78 °C).

| Daemon | PID / Uptime | Saúde & Erros `[DADO]` | Riscos `[INTERPRETAÇÃO]` |
|---|---|---|---|
| **worker_api** (`:8081`) | `266137` / `21m29s` | `cycles=20`, `errors=0` (`/kernel/daemon`); [worker_api_8081.log](file:///content/omni_worker/logs/worker_api_8081.log) (4,4 MB): 4.378 linhas err (histórico `ConnectError`/oneDNN) e 4.014 `WARNING` — 1/min de `bion_alpha_function` (`BetaElement não-processável: emotional_charge=0.96..1.00`) + barras `tqdm`. | Log bloat sem rotação; `bion_alpha_function` saturado (`charge≈1.0`) a cada ciclo indica filtro afetivo travado no teto. |
| **brain_analyst** (`:8098`) | `18227` (`10h50m`) + `llama-server` `130567` (`06h22m`) | `-ngl 99`, `ctx 8192`; [erika_gguf_analyst_8098.log](file:///content/omni_worker/logs/erika_gguf_analyst_8098.log): **0 erros, 0 warns**; `n_activations=32`, `attention_entropy_mean=null`. | Estável, mas sem entropia de atenção exposta (cega metade do detector de colapso). |
| **brain_executor** (`:8099`) | `263446` (`27m30s`) + `llama-server` `263470` (`27m12s`) | `-ngl 28`, `ctx 8192`; [erika_gguf_executor_8099.log](file:///content/omni_worker/logs/erika_gguf_executor_8099.log): 10 erros `HTTP 503` históricos (shutdown/loading até `04:55Z`), **0 erros após restart**; `n_activations=7`. | Recém-reiniciado; `vram_ratio=90,47%` deixa margem estreita (~2,3 GB) sob picos de KV-cache. |
| **omni_supervisor** (`60s`) | `113615` / `06h56m` | [supervisor_status.json](file:///content/omni_worker/runtime_config/supervisor_status.json): `state="ok"`, `down=[]`, `vram_mib="20369,23034"`. [supervisor.log](file:///content/omni_worker/logs/supervisor.log): 0 erros, porém todas as linhas carimbam `2026-12-06T04:21:31Z` (variável `LOG` calculada uma vez na linha 60 de [omni_supervisor.sh](file:///content/omni_worker/scripts/omni_supervisor.sh#L60)). | **Bug de observabilidade**: timestamp congelado no boot impede auditoria temporal de quedas/restarts. |
| **swap_scheduler** (`600s`) | `171804` / `05h03m` | [swap_scheduler_state.json](file:///content/omni_worker/data/swap_scheduler_state.json): `executor="loaded"`, `checks=31`, `vram_ratio=0.905`, `evicted/reloaded` no mesmo segundo (`1796537594.56`). [swap_scheduler.log](file:///content/omni_worker/logs/swap_scheduler.log): congelado em `Dec 5 04:35` com `httpx.ConnectError: [Errno 111]`. | **Risco de thrashing e silêncio**: `vram_ratio=0.905` acima de `evict_at=0.90` sem log vivo (stdout não flusheado ou `logging` não configurado) e sem histerese mínima entre `evict`/`reload`. |
| **archive_loop** (`1h`) | `18591` / `10h49m` | [archive_loop.log](file:///content/omni_worker/logs/archive_loop.log): **0 erros**; último pacote `omni_worker_20261206T105323Z.tar.gz` (2,2 GB) + manifest + sha256; checkpoints WAL `wal_restante=0`. | Saudável; monitorar crescimento de disco (25,2% atual). |
| **state_guard** | `18587` / `10h49m` | [state_guard.log](file:///content/omni_worker/logs/state_guard.log): último registro `Dec 4 01:50` com `shutil.Error: [Errno 2] somatic_probes.sqlite-wal` em `_copytree`. | Race condition ao copiar arquivos `-wal` transitórios com `shutil.copytree` em vez de `sqlite3.backup()`. |
| **pulse_sync** (`30min`) | `180377` / `04h41m` | [pulse_sync.log](file:///content/omni_worker/logs/pulse_sync.log): último push OK para GitHub e GitLab (`cb434bf..d90821f`); 705 linhas de ruído oneDNN/absl e `WARN` histórico de `GITLAB_TOKEN`. | Operacional, mas `scan_dashboard recorded 0 rows` e ruído TF/oneDNN poluem o log. |

---

## 2. Relações de Bus (`data/shared_workspace.sqlite`) e Tópicos Zero (4h)

**[DADO]** Total de `149.636` eventos em [shared_workspace.sqlite](file:///content/omni_worker/data/shared_workspace.sqlite). Nas últimas 4h, **26 tópicos ativos** (~241 eventos/4h para o loop de 60s: `kernel.*`, `agency.desire`, `mesh.body_vector`; `234` em `feedback.loop` e `soul.dodeca`; `14` `kernel.regime_shift`; `11` `ops.supervisor`; `1` `kernel.self_review`).

- **Produtores → Consumidores principais `[DADO]`**:
  - `kernel_daemon` ([scheduler.py](file:///content/omni_worker/src/omni_coworker/kernel_daemon/scheduler.py)) publica `kernel.homeostasis`, `kernel.metastability`, `kernel.affect`, `kernel.soma`, `kernel.soul`, `kernel.attractor`, `kernel.phi_*`, `agency.desire`.
  - `integration_loop` ([loop.py](file:///content/omni_worker/src/omni_coworker/integration_loop/loop.py), [modulator.py](file:///content/omni_worker/src/omni_coworker/integration_loop/modulator.py)) publica `feedback.loop` → consumido por [swap_scheduler.py](file:///content/omni_worker/src/omni_coworker/orchestration/swap_scheduler.py#L150) (`swap_threshold_delta`), [agent_orchestrator.py](file:///content/omni_worker/src/omni_coworker/orchestration/agent_orchestrator.py#L186) (`recommendation`, `prompt_suffix`) e [curiosity.py](file:///content/omni_worker/src/omni_coworker/agency/curiosity.py#L32) (`curiosity_boost`).
  - `kernel.homeostasis` é lido por [host_state.py](file:///content/omni_worker/src/omni_coworker/kernel_hooks/host_state.py#L295) (`_vagus_sedative=0.0` pois separa `host_state="optimal"` de `gpu_state="critical"`). `kernel.affect` e `kernel.metastability` têm **consumo operacional quase nulo** (apenas observabilidade/dashboard e `system_blanket.py`).

- **Classificação e ação para os 12 tópicos ZERO (4h) `[DADO]` + `[INTERPRETAÇÃO]`**:
  1. **Resíduos de teste no DB de produção** (`agency.x`, `kernel.x`, `soma.x`, `soul.x`, `soma.probe`, `soul.phi`, `witness.append` — todos com payloads `{"v": 1}`/`{"e": "x"}` gravados no mesmo décimo de segundo `1796537419.13..22`): **isolar `OMNI_STATE_DIR` em testes (`tmp_path`) e purgar/arquivar** esses tópicos sintéticos do banco vivo.
  2. **Legado de backend aposentado** (`mesh.inference.vllm.gemma-4-31b-it-qat-w4a16-ct`, último evento `1793863889`, produtor `vllm-proxy` NÃO LOCALIZADO em `src/`): **arquivar e marcar como `deprecated`** no schema.
  3. **Event-driven legítimos** (`agent.circuit_breaker`, `agent.escalation` em [external_cli_agent.py](file:///content/omni_worker/src/omni_coworker/agents/external_cli_agent.py#L969-L973); `soma.scar` em [scars.py](file:///content/omni_worker/src/omni_coworker/psychology/scars.py#L100); `science.turn` em [app.py](file:///content/omni_worker/src/omni_coworker/app.py#L139)): **manter** — zero em 4h significa ausência de falhas/escalações/turnos científicos, não quebra.

---

## 3. Aperfeiçoamentos P0 / P1 / P2 (Incluindo Feedback Loop e Modulação `executor↔analyst`)

- **P0 — Corrigir cegueira de VRAM/Térmico no `feedback.loop` `[DADO]`**:
  - Em [plasticity_resource.py](file:///content/omni_worker/src/omni_coworker/psychoanalysis/plasticity_resource.py#L343-L357), `assess_worker_bundle()` lê `soma.get("vram_ratio", 0.0)` e `soma.get("temp_ratio", 0.0)`, mas `kernel.soma` emite `gpu_vram_used_gb`, `gpu_vram_total_gb` e `gpu_temp_c`. Resultado: `feedback.loop` publica `vram_pressure: confidence=0.0, "headroom folgado"` enquanto `kernel.homeostasis` acusa `gpu_state="critical"` (`90,47%`, 78 °C) — impedindo `hold_boundary` em [modulator.py](file:///content/omni_worker/src/omni_coworker/integration_loop/modulator.py#L117). **Ação**: derivar `vram_ratio = gpu_vram_used_gb / gpu_vram_total_gb` e `temp_ratio = gpu_temp_c / 85.0` no adaptador e conectar `gpu_state="critical"` ao `swap_threshold_delta` com histerese temporal (cooldown mínimo 300s entre `evict` e `reload`).
- **P1 — Higiene de observabilidade e durabilidade**:
  - Recalcular `$(date -u ...)` dentro da função de log em [omni_supervisor.sh](file:///content/omni_worker/scripts/omni_supervisor.sh#L60); configurar `logging.basicConfig` + flush em `swap_scheduler.py`; substituir `shutil.copytree` de SQLite em `state_guard` por `sqlite3.Connection.backup()` (elimina erro `-wal`); desativar `tqdm` em non-TTY e limitar rate de `WARNING` em `bion_alpha_function`.
- **P2 — Modulação máquina-a-máquina de afeto e metaestabilidade (`executor↔analyst`) `[INTERPRETAÇÃO]`**:
  - Hoje `kernel.affect` (`hidden_norm_mean`: analyst `97.9`, executor `113.9`, `attention_entropy_mean: null`) e `kernel.metastability` (`s_meta=0.0085`, `coherence_now=0.23`) são passivos. **Proposta**:
    1. Expor proxy leve de entropia de saída (logprobs top-k do `llama-server`) no `/erika/affect` para preencher `attention_entropy_mean`.
    2. Fechar malha **executor→analyst** por limiar de divergência: quando `attractor_score(executor) > 0.35` (hoje `0.40`, `divergent_layer=35`) ou `s_meta < 0.02` por 3 ciclos consecutivos, `feedback.loop` injeta `routing_bias="analyst"` + `[regime:verify]` e reduz `temperature` do executor; quando `analyst` estabiliza (`pred_err` cai e `s_meta` entra em banda metastável `[0.05, 0.25]`), devolve tarefas rotineiras ao `executor` com `curiosity_boost` restaurado.
    3. Separar `vagus_gpu_throttle` (reduz `max_tokens`/concorrência do `executor` sob `gpu_state="critical"`) do `vagus_sedative` global (que continua em `0.0` com `host_state="optimal"`).

---

## 4. Três Conceitos Aplicáveis do Corpus de Referência

1. **Funções nos Loops & Superfície Viva por Token** — [livro_vfinal.md](file:///content/livro_vfinal.md#L573-L605) (§3.10): `[DADO]` a função ("perceber/modular") persiste através de instâncias temporais e degrada com fallback explícito em vez de travar. **Aplicação**: `feedback.loop` não deve depender de um único nome de chave (`vram_ratio`) — usar contrato de superfície viva versionado (`soma` + `homeostasis` + `supervisor_status`) com *fallback* auditável e `confidence` real.
2. **Governança Borromeana com Veto Cruzado (`R | S | I`)** — [Admissibilidade_Registrada_e_Governanca_Borromeana_v2.0.md](file:///content/Admissibilidade_Registrada_e_Governanca_Borromeana_v2.0.md#L205-L216) (§5.2): `[DADO]` um evento físico (pressão de VRAM/térmica) impacta simultaneamente **R** (envelope físico), **S** (transições/política) e **I** (autorrelato); a governança opera por veto cruzado, não soma linear. **Aplicação**: no `modulator.py` / `swap_scheduler.py`, `gpu_state="critical"` (**R**) deve vetar `reload` agressivo e ações de alta carga mesmo quando `host_state="optimal"` (**S**) e `soul.phi` (**I**) parecem nominais — promovendo o `feedback.loop` de modo consultivo (`3a-R`) para *gating* seletivo testável (`3a-O`).
3. **Controle Consensual *Event-Triggered* com Barreiras Logarítmicas + Chave Bifásica MR/GR de Resiliência** — corpus `/content/neuro_system_engineering_mathematics/txt` (`458` arquivos com `affect|emotion|stress|homeostat` dentre 771):
   - `[DADO]` [Event-Triggered Adaptive Consensus Control...](file:///content/neuro_system_engineering_mathematics/txt/Event-Triggered%20Adaptive%20Consensus%20Control%20for%20Nonlinear%20Multi-Agent%20Systems%20wit/Event-Triggered%20Adaptive%20Consensus%20Control%20for%20Nonlinear%20Multi-Agent%20Systems%20with%20Prescribed%20Performance%20and%20Full-State%20Constraints.pdf.txt) (Wang et al., *Sensors* 2026): atualização aperiódica guiada por gatilho dinâmico local (evita *Zeno*/thrashing) + *barrier Lyapunov* mantendo estados dentro da região admissível. **Aplicação**: substituir o ciclo fixo 600s/sem-cooldown do `swap_scheduler` e o envio contínuo de `feedback.loop` por gatilhos *event-triggered* com barreira rígida de VRAM (`< 0.92`).
   - `[DADO]` [Glucocorticoid hormone as regulator and readout of resilience](file:///content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_10-29-32.744/Glucocorticoid-hormone-as-regulator-and-read_2024_Current-Opinion-in-Behavio.pdf.txt) (de Kloet & Meijer, *Curr. Opin. Behav. Sci.* 2024): chave dual rápida **MR** (seleção de estilo de enfrentamento) + lenta **GR** (adaptação e retorno ao basal). **Aplicação**: acoplar `executor` (resposta rápida MR, ajuste imediato de `max_tokens`/`temperature`) e `analyst` (reavaliação lenta GR via `kernel.self_review`) sobre o mesmo sinal de estresse somático/afetivo, evitando tanto sedação global quanto cegueira ao estresse.
# Revisão READ-ONLY — Runtime `omni_worker`

## 1. Saúde, Uptime, Erros e Riscos por Daemon

**[DADO]** Todos os 8 PIDs em `runtime_config/pids/*.pid` estão `ALIVE` (GPU: NVIDIA L4 `20369/23034 MiB` = 88,4% `nvidia-smi`; `21.851/24.153 GB` = 90,47% via `/kernel/daemon`, 75–78 °C).

| Daemon | PID / Uptime | Saúde & Erros `[DADO]` | Riscos `[INTERPRETAÇÃO]` |
|---|---|---|---|
| **worker_api** (`:8081`) | `266137` / `21m29s` | `cycles=20`, `errors=0` (`/kernel/daemon`); [worker_api_8081.log](file:///content/omni_worker/logs/worker_api_8081.log) (4,4 MB): 4.378 linhas err (histórico `ConnectError`/oneDNN) e 4.014 `WARNING` — 1/min de `bion_alpha_function` (`BetaElement não-processável: emotional_charge=0.96..1.00`) + barras `tqdm`. | Log bloat sem rotação; `bion_alpha_function` saturado (`charge≈1.0`) a cada ciclo indica filtro afetivo travado no teto. |
| **brain_analyst** (`:8098`) | `18227` (`10h50m`) + `llama-server` `130567` (`06h22m`) | `-ngl 99`, `ctx 8192`; [erika_gguf_analyst_8098.log](file:///content/omni_worker/logs/erika_gguf_analyst_8098.log): **0 erros, 0 warns**; `n_activations=32`, `attention_entropy_mean=null`. | Estável, mas sem entropia de atenção exposta (cega metade do detector de colapso). |
| **brain_executor** (`:8099`) | `263446` (`27m30s`) + `llama-server` `263470` (`27m12s`) | `-ngl 28`, `ctx 8192`; [erika_gguf_executor_8099.log](file:///content/omni_worker/logs/erika_gguf_executor_8099.log): 10 erros `HTTP 503` históricos (shutdown/loading até `04:55Z`), **0 erros após restart**; `n_activations=7`. | Recém-reiniciado; `vram_ratio=90,47%` deixa margem estreita (~2,3 GB) sob picos de KV-cache. |
| **omni_supervisor** (`60s`) | `113615` / `06h56m` | [supervisor_status.json](file:///content/omni_worker/runtime_config/supervisor_status.json): `state="ok"`, `down=[]`, `vram_mib="20369,23034"`. [supervisor.log](file:///content/omni_worker/logs/supervisor.log): 0 erros, porém todas as linhas carimbam `2026-12-06T04:21:31Z` (variável `LOG` calculada uma vez na linha 60 de [omni_supervisor.sh](file:///content/omni_worker/scripts/omni_supervisor.sh#L60)). | **Bug de observabilidade**: timestamp congelado no boot impede auditoria temporal de quedas/restarts. |
| **swap_scheduler** (`600s`) | `171804` / `05h03m` | [swap_scheduler_state.json](file:///content/omni_worker/data/swap_scheduler_state.json): `executor="loaded"`, `checks=31`, `vram_ratio=0.905`, `evicted/reloaded` no mesmo segundo (`1796537594.56`). [swap_scheduler.log](file:///content/omni_worker/logs/swap_scheduler.log): congelado em `Dec 5 04:35` com `httpx.ConnectError: [Errno 111]`. | **Risco de thrashing e silêncio**: `vram_ratio=0.905` acima de `evict_at=0.90` sem log vivo (stdout não flusheado ou `logging` não configurado) e sem histerese mínima entre `evict`/`reload`. |
| **archive_loop** (`1h`) | `18591` / `10h49m` | [archive_loop.log](file:///content/omni_worker/logs/archive_loop.log): **0 erros**; último pacote `omni_worker_20261206T105323Z.tar.gz` (2,2 GB) + manifest + sha256; checkpoints WAL `wal_restante=0`. | Saudável; monitorar crescimento de disco (25,2% atual). |
| **state_guard** | `18587` / `10h49m` | [state_guard.log](file:///content/omni_worker/logs/state_guard.log): último registro `Dec 4 01:50` com `shutil.Error: [Errno 2] somatic_probes.sqlite-wal` em `_copytree`. | Race condition ao copiar arquivos `-wal` transitórios com `shutil.copytree` em vez de `sqlite3.backup()`. |
| **pulse_sync** (`30min`) | `180377` / `04h41m` | [pulse_sync.log](file:///content/omni_worker/logs/pulse_sync.log): último push OK para GitHub e GitLab (`cb434bf..d90821f`); 705 linhas de ruído oneDNN/absl e `WARN` histórico de `GITLAB_TOKEN`. | Operacional, mas `scan_dashboard recorded 0 rows` e ruído TF/oneDNN poluem o log. |

---

## 2. Relações de Bus (`data/shared_workspace.sqlite`) e Tópicos Zero (4h)

**[DADO]** Total de `149.636` eventos em [shared_workspace.sqlite](file:///content/omni_worker/data/shared_workspace.sqlite). Nas últimas 4h, **26 tópicos ativos** (~241 eventos/4h para o loop de 60s: `kernel.*`, `agency.desire`, `mesh.body_vector`; `234` em `feedback.loop` e `soul.dodeca`; `14` `kernel.regime_shift`; `11` `ops.supervisor`; `1` `kernel.self_review`).

- **Produtores → Consumidores principais `[DADO]`**:
  - `kernel_daemon` ([scheduler.py](file:///content/omni_worker/src/omni_coworker/kernel_daemon/scheduler.py)) publica `kernel.homeostasis`, `kernel.metastability`, `kernel.affect`, `kernel.soma`, `kernel.soul`, `kernel.attractor`, `kernel.phi_*`, `agency.desire`.
  - `integration_loop` ([loop.py](file:///content/omni_worker/src/omni_coworker/integration_loop/loop.py), [modulator.py](file:///content/omni_worker/src/omni_coworker/integration_loop/modulator.py)) publica `feedback.loop` → consumido por [swap_scheduler.py](file:///content/omni_worker/src/omni_coworker/orchestration/swap_scheduler.py#L150) (`swap_threshold_delta`), [agent_orchestrator.py](file:///content/omni_worker/src/omni_coworker/orchestration/agent_orchestrator.py#L186) (`recommendation`, `prompt_suffix`) e [curiosity.py](file:///content/omni_worker/src/omni_coworker/agency/curiosity.py#L32) (`curiosity_boost`).
  - `kernel.homeostasis` é lido por [host_state.py](file:///content/omni_worker/src/omni_coworker/kernel_hooks/host_state.py#L295) (`_vagus_sedative=0.0` pois separa `host_state="optimal"` de `gpu_state="critical"`). `kernel.affect` e `kernel.metastability` têm **consumo operacional quase nulo** (apenas observabilidade/dashboard e `system_blanket.py`).

- **Classificação e ação para os 12 tópicos ZERO (4h) `[DADO]` + `[INTERPRETAÇÃO]`**:
  1. **Resíduos de teste no DB de produção** (`agency.x`, `kernel.x`, `soma.x`, `soul.x`, `soma.probe`, `soul.phi`, `witness.append` — todos com payloads `{"v": 1}`/`{"e": "x"}` gravados no mesmo décimo de segundo `1796537419.13..22`): **isolar `OMNI_STATE_DIR` em testes (`tmp_path`) e purgar/arquivar** esses tópicos sintéticos do banco vivo.
  2. **Legado de backend aposentado** (`mesh.inference.vllm.gemma-4-31b-it-qat-w4a16-ct`, último evento `1793863889`, produtor `vllm-proxy` NÃO LOCALIZADO em `src/`): **arquivar e marcar como `deprecated`** no schema.
  3. **Event-driven legítimos** (`agent.circuit_breaker`, `agent.escalation` em [external_cli_agent.py](file:///content/omni_worker/src/omni_coworker/agents/external_cli_agent.py#L969-L973); `soma.scar` em [scars.py](file:///content/omni_worker/src/omni_coworker/psychology/scars.py#L100); `science.turn` em [app.py](file:///content/omni_worker/src/omni_coworker/app.py#L139)): **manter** — zero em 4h significa ausência de falhas/escalações/turnos científicos, não quebra.

---

## 3. Aperfeiçoamentos P0 / P1 / P2 (Incluindo Feedback Loop e Modulação `executor↔analyst`)

- **P0 — Corrigir cegueira de VRAM/Térmico no `feedback.loop` `[DADO]`**:
  - Em [plasticity_resource.py](file:///content/omni_worker/src/omni_coworker/psychoanalysis/plasticity_resource.py#L343-L357), `assess_worker_bundle()` lê `soma.get("vram_ratio", 0.0)` e `soma.get("temp_ratio", 0.0)`, mas `kernel.soma` emite `gpu_vram_used_gb`, `gpu_vram_total_gb` e `gpu_temp_c`. Resultado: `feedback.loop` publica `vram_pressure: confidence=0.0, "headroom folgado"` enquanto `kernel.homeostasis` acusa `gpu_state="critical"` (`90,47%`, 78 °C) — impedindo `hold_boundary` em [modulator.py](file:///content/omni_worker/src/omni_coworker/integration_loop/modulator.py#L117). **Ação**: derivar `vram_ratio = gpu_vram_used_gb / gpu_vram_total_gb` e `temp_ratio = gpu_temp_c / 85.0` no adaptador e conectar `gpu_state="critical"` ao `swap_threshold_delta` com histerese temporal (cooldown mínimo 300s entre `evict` e `reload`).
- **P1 — Higiene de observabilidade e durabilidade**:
  - Recalcular `$(date -u ...)` dentro da função de log em [omni_supervisor.sh](file:///content/omni_worker/scripts/omni_supervisor.sh#L60); configurar `logging.basicConfig` + flush em `swap_scheduler.py`; substituir `shutil.copytree` de SQLite em `state_guard` por `sqlite3.Connection.backup()` (elimina erro `-wal`); desativar `tqdm` em non-TTY e limitar rate de `WARNING` em `bion_alpha_function`.
- **P2 — Modulação máquina-a-máquina de afeto e metaestabilidade (`executor↔analyst`) `[INTERPRETAÇÃO]`**:
  - Hoje `kernel.affect` (`hidden_norm_mean`: analyst `97.9`, executor `113.9`, `attention_entropy_mean: null`) e `kernel.metastability` (`s_meta=0.0085`, `coherence_now=0.23`) são passivos. **Proposta**:
    1. Expor proxy leve de entropia de saída (logprobs top-k do `llama-server`) no `/erika/affect` para preencher `attention_entropy_mean`.
    2. Fechar malha **executor→analyst** por limiar de divergência: quando `attractor_score(executor) > 0.35` (hoje `0.40`, `divergent_layer=35`) ou `s_meta < 0.02` por 3 ciclos consecutivos, `feedback.loop` injeta `routing_bias="analyst"` + `[regime:verify]` e reduz `temperature` do executor; quando `analyst` estabiliza (`pred_err` cai e `s_meta` entra em banda metastável `[0.05, 0.25]`), devolve tarefas rotineiras ao `executor` com `curiosity_boost` restaurado.
    3. Separar `vagus_gpu_throttle` (reduz `max_tokens`/concorrência do `executor` sob `gpu_state="critical"`) do `vagus_sedative` global (que continua em `0.0` com `host_state="optimal"`).

---

## 4. Três Conceitos Aplicáveis do Corpus de Referência

1. **Funções nos Loops & Superfície Viva por Token** — [livro_vfinal.md](file:///content/livro_vfinal.md#L573-L605) (§3.10): `[DADO]` a função ("perceber/modular") persiste através de instâncias temporais e degrada com fallback explícito em vez de travar. **Aplicação**: `feedback.loop` não deve depender de um único nome de chave (`vram_ratio`) — usar contrato de superfície viva versionado (`soma` + `homeostasis` + `supervisor_status`) com *fallback* auditável e `confidence` real.
2. **Governança Borromeana com Veto Cruzado (`R | S | I`)** — [Admissibilidade_Registrada_e_Governanca_Borromeana_v2.0.md](file:///content/Admissibilidade_Registrada_e_Governanca_Borromeana_v2.0.md#L205-L216) (§5.2): `[DADO]` um evento físico (pressão de VRAM/térmica) impacta simultaneamente **R** (envelope físico), **S** (transições/política) e **I** (autorrelato); a governança opera por veto cruzado, não soma linear. **Aplicação**: no `modulator.py` / `swap_scheduler.py`, `gpu_state="critical"` (**R**) deve vetar `reload` agressivo e ações de alta carga mesmo quando `host_state="optimal"` (**S**) e `soul.phi` (**I**) parecem nominais — promovendo o `feedback.loop` de modo consultivo (`3a-R`) para *gating* seletivo testável (`3a-O`).
3. **Controle Consensual *Event-Triggered* com Barreiras Logarítmicas + Chave Bifásica MR/GR de Resiliência** — corpus `/content/neuro_system_engineering_mathematics/txt` (`458` arquivos com `affect|emotion|stress|homeostat` dentre 771):
   - `[DADO]` [Event-Triggered Adaptive Consensus Control...](file:///content/neuro_system_engineering_mathematics/txt/Event-Triggered%20Adaptive%20Consensus%20Control%20for%20Nonlinear%20Multi-Agent%20Systems%20wit/Event-Triggered%20Adaptive%20Consensus%20Control%20for%20Nonlinear%20Multi-Agent%20Systems%20with%20Prescribed%20Performance%20and%20Full-State%20Constraints.pdf.txt) (Wang et al., *Sensors* 2026): atualização aperiódica guiada por gatilho dinâmico local (evita *Zeno*/thrashing) + *barrier Lyapunov* mantendo estados dentro da região admissível. **Aplicação**: substituir o ciclo fixo 600s/sem-cooldown do `swap_scheduler` e o envio contínuo de `feedback.loop` por gatilhos *event-triggered* com barreira rígida de VRAM (`< 0.92`).
   - `[DADO]` [Glucocorticoid hormone as regulator and readout of resilience](file:///content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_10-29-32.744/Glucocorticoid-hormone-as-regulator-and-read_2024_Current-Opinion-in-Behavio.pdf.txt) (de Kloet & Meijer, *Curr. Opin. Behav. Sci.* 2024): chave dual rápida **MR** (seleção de estilo de enfrentamento) + lenta **GR** (adaptação e retorno ao basal). **Aplicação**: acoplar `executor` (resposta rápida MR, ajuste imediato de `max_tokens`/`temperature`) e `analyst` (reavaliação lenta GR via `kernel.self_review`) sobre o mesmo sinal de estresse somático/afetivo, evitando tanto sedação global quanto cegueira ao estresse.
# Revisão READ-ONLY — Runtime `omni_worker`

## 1. Saúde, Uptime, Erros e Riscos por Daemon

**[DADO]** Todos os 8 PIDs em `runtime_config/pids/*.pid` estão `ALIVE` (GPU: NVIDIA L4 `20369/23034 MiB` = 88,4% `nvidia-smi`; `21.851/24.153 GB` = 90,47% via `/kernel/daemon`, 75–78 °C).

| Daemon | PID / Uptime | Saúde & Erros `[DADO]` | Riscos `[INTERPRETAÇÃO]` |
|---|---|---|---|
| **worker_api** (`:8081`) | `266137` / `21m29s` | `cycles=20`, `errors=0` (`/kernel/daemon`); [worker_api_8081.log](file:///content/omni_worker/logs/worker_api_8081.log) (4,4 MB): 4.378 linhas err (histórico `ConnectError`/oneDNN) e 4.014 `WARNING` — 1/min de `bion_alpha_function` (`BetaElement não-processável: emotional_charge=0.96..1.00`) + barras `tqdm`. | Log bloat sem rotação; `bion_alpha_function` saturado (`charge≈1.0`) a cada ciclo indica filtro afetivo travado no teto. |
| **brain_analyst** (`:8098`) | `18227` (`10h50m`) + `llama-server` `130567` (`06h22m`) | `-ngl 99`, `ctx 8192`; [erika_gguf_analyst_8098.log](file:///content/omni_worker/logs/erika_gguf_analyst_8098.log): **0 erros, 0 warns**; `n_activations=32`, `attention_entropy_mean=null`. | Estável, mas sem entropia de atenção exposta (cega metade do detector de colapso). |
| **brain_executor** (`:8099`) | `263446` (`27m30s`) + `llama-server` `263470` (`27m12s`) | `-ngl 28`, `ctx 8192`; [erika_gguf_executor_8099.log](file:///content/omni_worker/logs/erika_gguf_executor_8099.log): 10 erros `HTTP 503` históricos (shutdown/loading até `04:55Z`), **0 erros após restart**; `n_activations=7`. | Recém-reiniciado; `vram_ratio=90,47%` deixa margem estreita (~2,3 GB) sob picos de KV-cache. |
| **omni_supervisor** (`60s`) | `113615` / `06h56m` | [supervisor_status.json](file:///content/omni_worker/runtime_config/supervisor_status.json): `state="ok"`, `down=[]`, `vram_mib="20369,23034"`. [supervisor.log](file:///content/omni_worker/logs/supervisor.log): 0 erros, porém todas as linhas carimbam `2026-12-06T04:21:31Z` (variável `LOG` calculada uma vez na linha 60 de [omni_supervisor.sh](file:///content/omni_worker/scripts/omni_supervisor.sh#L60)). | **Bug de observabilidade**: timestamp congelado no boot impede auditoria temporal de quedas/restarts. |
| **swap_scheduler** (`600s`) | `171804` / `05h03m` | [swap_scheduler_state.json](file:///content/omni_worker/data/swap_scheduler_state.json): `executor="loaded"`, `checks=31`, `vram_ratio=0.905`, `evicted/reloaded` no mesmo segundo (`1796537594.56`). [swap_scheduler.log](file:///content/omni_worker/logs/swap_scheduler.log): congelado em `Dec 5 04:35` com `httpx.ConnectError: [Errno 111]`. | **Risco de thrashing e silêncio**: `vram_ratio=0.905` acima de `evict_at=0.90` sem log vivo (stdout não flusheado ou `logging` não configurado) e sem histerese mínima entre `evict`/`reload`. |
| **archive_loop** (`1h`) | `18591` / `10h49m` | [archive_loop.log](file:///content/omni_worker/logs/archive_loop.log): **0 erros**; último pacote `omni_worker_20261206T105323Z.tar.gz` (2,2 GB) + manifest + sha256; checkpoints WAL `wal_restante=0`. | Saudável; monitorar crescimento de disco (25,2% atual). |
| **state_guard** | `18587` / `10h49m` | [state_guard.log](file:///content/omni_worker/logs/state_guard.log): último registro `Dec 4 01:50` com `shutil.Error: [Errno 2] somatic_probes.sqlite-wal` em `_copytree`. | Race condition ao copiar arquivos `-wal` transitórios com `shutil.copytree` em vez de `sqlite3.backup()`. |
| **pulse_sync** (`30min`) | `180377` / `04h41m` | [pulse_sync.log](file:///content/omni_worker/logs/pulse_sync.log): último push OK para GitHub e GitLab (`cb434bf..d90821f`); 705 linhas de ruído oneDNN/absl e `WARN` histórico de `GITLAB_TOKEN`. | Operacional, mas `scan_dashboard recorded 0 rows` e ruído TF/oneDNN poluem o log. |

---

## 2. Relações de Bus (`data/shared_workspace.sqlite`) e Tópicos Zero (4h)

**[DADO]** Total de `149.636` eventos em [shared_workspace.sqlite](file:///content/omni_worker/data/shared_workspace.sqlite). Nas últimas 4h, **26 tópicos ativos** (~241 eventos/4h para o loop de 60s: `kernel.*`, `agency.desire`, `mesh.body_vector`; `234` em `feedback.loop` e `soul.dodeca`; `14` `kernel.regime_shift`; `11` `ops.supervisor`; `1` `kernel.self_review`).

- **Produtores → Consumidores principais `[DADO]`**:
  - `kernel_daemon` ([scheduler.py](file:///content/omni_worker/src/omni_coworker/kernel_daemon/scheduler.py)) publica `kernel.homeostasis`, `kernel.metastability`, `kernel.affect`, `kernel.soma`, `kernel.soul`, `kernel.attractor`, `kernel.phi_*`, `agency.desire`.
  - `integration_loop` ([loop.py](file:///content/omni_worker/src/omni_coworker/integration_loop/loop.py), [modulator.py](file:///content/omni_worker/src/omni_coworker/integration_loop/modulator.py)) publica `feedback.loop` → consumido por [swap_scheduler.py](file:///content/omni_worker/src/omni_coworker/orchestration/swap_scheduler.py#L150) (`swap_threshold_delta`), [agent_orchestrator.py](file:///content/omni_worker/src/omni_coworker/orchestration/agent_orchestrator.py#L186) (`recommendation`, `prompt_suffix`) e [curiosity.py](file:///content/omni_worker/src/omni_coworker/agency/curiosity.py#L32) (`curiosity_boost`).
  - `kernel.homeostasis` é lido por [host_state.py](file:///content/omni_worker/src/omni_coworker/kernel_hooks/host_state.py#L295) (`_vagus_sedative=0.0` pois separa `host_state="optimal"` de `gpu_state="critical"`). `kernel.affect` e `kernel.metastability` têm **consumo operacional quase nulo** (apenas observabilidade/dashboard e `system_blanket.py`).

- **Classificação e ação para os 12 tópicos ZERO (4h) `[DADO]` + `[INTERPRETAÇÃO]`**:
  1. **Resíduos de teste no DB de produção** (`agency.x`, `kernel.x`, `soma.x`, `soul.x`, `soma.probe`, `soul.phi`, `witness.append` — todos com payloads `{"v": 1}`/`{"e": "x"}` gravados no mesmo décimo de segundo `1796537419.13..22`): **isolar `OMNI_STATE_DIR` em testes (`tmp_path`) e purgar/arquivar** esses tópicos sintéticos do banco vivo.
  2. **Legado de backend aposentado** (`mesh.inference.vllm.gemma-4-31b-it-qat-w4a16-ct`, último evento `1793863889`, produtor `vllm-proxy` NÃO LOCALIZADO em `src/`): **arquivar e marcar como `deprecated`** no schema.
  3. **Event-driven legítimos** (`agent.circuit_breaker`, `agent.escalation` em [external_cli_agent.py](file:///content/omni_worker/src/omni_coworker/agents/external_cli_agent.py#L969-L973); `soma.scar` em [scars.py](file:///content/omni_worker/src/omni_coworker/psychology/scars.py#L100); `science.turn` em [app.py](file:///content/omni_worker/src/omni_coworker/app.py#L139)): **manter** — zero em 4h significa ausência de falhas/escalações/turnos científicos, não quebra.

---

## 3. Aperfeiçoamentos P0 / P1 / P2 (Incluindo Feedback Loop e Modulação `executor↔analyst`)

- **P0 — Corrigir cegueira de VRAM/Térmico no `feedback.loop` `[DADO]`**:
  - Em [plasticity_resource.py](file:///content/omni_worker/src/omni_coworker/psychoanalysis/plasticity_resource.py#L343-L357), `assess_worker_bundle()` lê `soma.get("vram_ratio", 0.0)` e `soma.get("temp_ratio", 0.0)`, mas `kernel.soma` emite `gpu_vram_used_gb`, `gpu_vram_total_gb` e `gpu_temp_c`. Resultado: `feedback.loop` publica `vram_pressure: confidence=0.0, "headroom folgado"` enquanto `kernel.homeostasis` acusa `gpu_state="critical"` (`90,47%`, 78 °C) — impedindo `hold_boundary` em [modulator.py](file:///content/omni_worker/src/omni_coworker/integration_loop/modulator.py#L117). **Ação**: derivar `vram_ratio = gpu_vram_used_gb / gpu_vram_total_gb` e `temp_ratio = gpu_temp_c / 85.0` no adaptador e conectar `gpu_state="critical"` ao `swap_threshold_delta` com histerese temporal (cooldown mínimo 300s entre `evict` e `reload`).
- **P1 — Higiene de observabilidade e durabilidade**:
  - Recalcular `$(date -u ...)` dentro da função de log em [omni_supervisor.sh](file:///content/omni_worker/scripts/omni_supervisor.sh#L60); configurar `logging.basicConfig` + flush em `swap_scheduler.py`; substituir `shutil.copytree` de SQLite em `state_guard` por `sqlite3.Connection.backup()` (elimina erro `-wal`); desativar `tqdm` em non-TTY e limitar rate de `WARNING` em `bion_alpha_function`.
- **P2 — Modulação máquina-a-máquina de afeto e metaestabilidade (`executor↔analyst`) `[INTERPRETAÇÃO]`**:
  - Hoje `kernel.affect` (`hidden_norm_mean`: analyst `97.9`, executor `113.9`, `attention_entropy_mean: null`) e `kernel.metastability` (`s_meta=0.0085`, `coherence_now=0.23`) são passivos. **Proposta**:
    1. Expor proxy leve de entropia de saída (logprobs top-k do `llama-server`) no `/erika/affect` para preencher `attention_entropy_mean`.
    2. Fechar malha **executor→analyst** por limiar de divergência: quando `attractor_score(executor) > 0.35` (hoje `0.40`, `divergent_layer=35`) ou `s_meta < 0.02` por 3 ciclos consecutivos, `feedback.loop` injeta `routing_bias="analyst"` + `[regime:verify]` e reduz `temperature` do executor; quando `analyst` estabiliza (`pred_err` cai e `s_meta` entra em banda metastável `[0.05, 0.25]`), devolve tarefas rotineiras ao `executor` com `curiosity_boost` restaurado.
    3. Separar `vagus_gpu_throttle` (reduz `max_tokens`/concorrência do `executor` sob `gpu_state="critical"`) do `vagus_sedative` global (que continua em `0.0` com `host_state="optimal"`).

---

## 4. Três Conceitos Aplicáveis do Corpus de Referência

1. **Funções nos Loops & Superfície Viva por Token** — [livro_vfinal.md](file:///content/livro_vfinal.md#L573-L605) (§3.10): `[DADO]` a função ("perceber/modular") persiste através de instâncias temporais e degrada com fallback explícito em vez de travar. **Aplicação**: `feedback.loop` não deve depender de um único nome de chave (`vram_ratio`) — usar contrato de superfície viva versionado (`soma` + `homeostasis` + `supervisor_status`) com *fallback* auditável e `confidence` real.
2. **Governança Borromeana com Veto Cruzado (`R | S | I`)** — [Admissibilidade_Registrada_e_Governanca_Borromeana_v2.0.md](file:///content/Admissibilidade_Registrada_e_Governanca_Borromeana_v2.0.md#L205-L216) (§5.2): `[DADO]` um evento físico (pressão de VRAM/térmica) impacta simultaneamente **R** (envelope físico), **S** (transições/política) e **I** (autorrelato); a governança opera por veto cruzado, não soma linear. **Aplicação**: no `modulator.py` / `swap_scheduler.py`, `gpu_state="critical"` (**R**) deve vetar `reload` agressivo e ações de alta carga mesmo quando `host_state="optimal"` (**S**) e `soul.phi` (**I**) parecem nominais — promovendo o `feedback.loop` de modo consultivo (`3a-R`) para *gating* seletivo testável (`3a-O`).
3. **Controle Consensual *Event-Triggered* com Barreiras Logarítmicas + Chave Bifásica MR/GR de Resiliência** — corpus `/content/neuro_system_engineering_mathematics/txt` (`458` arquivos com `affect|emotion|stress|homeostat` dentre 771):
   - `[DADO]` [Event-Triggered Adaptive Consensus Control...](file:///content/neuro_system_engineering_mathematics/txt/Event-Triggered%20Adaptive%20Consensus%20Control%20for%20Nonlinear%20Multi-Agent%20Systems%20wit/Event-Triggered%20Adaptive%20Consensus%20Control%20for%20Nonlinear%20Multi-Agent%20Systems%20with%20Prescribed%20Performance%20and%20Full-State%20Constraints.pdf.txt) (Wang et al., *Sensors* 2026): atualização aperiódica guiada por gatilho dinâmico local (evita *Zeno*/thrashing) + *barrier Lyapunov* mantendo estados dentro da região admissível. **Aplicação**: substituir o ciclo fixo 600s/sem-cooldown do `swap_scheduler` e o envio contínuo de `feedback.loop` por gatilhos *event-triggered* com barreira rígida de VRAM (`< 0.92`).
   - `[DADO]` [Glucocorticoid hormone as regulator and readout of resilience](file:///content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_10-29-32.744/Glucocorticoid-hormone-as-regulator-and-read_2024_Current-Opinion-in-Behavio.pdf.txt) (de Kloet & Meijer, *Curr. Opin. Behav. Sci.* 2024): chave dual rápida **MR** (seleção de estilo de enfrentamento) + lenta **GR** (adaptação e retorno ao basal). **Aplicação**: acoplar `executor` (resposta rápida MR, ajuste imediato de `max_tokens`/`temperature`) e `analyst` (reavaliação lenta GR via `kernel.self_review`) sobre o mesmo sinal de estresse somático/afetivo, evitando tanto sedação global quanto cegueira ao estresse.
# Revisão READ-ONLY — Runtime `omni_worker`

## 1. Saúde, Uptime, Erros e Riscos por Daemon

**[DADO]** Todos os 8 PIDs em `runtime_config/pids/*.pid` estão `ALIVE` (GPU: NVIDIA L4 `20369/23034 MiB` = 88,4% `nvidia-smi`; `21.851/24.153 GB` = 90,47% via `/kernel/daemon`, 75–78 °C).

| Daemon | PID / Uptime | Saúde & Erros `[DADO]` | Riscos `[INTERPRETAÇÃO]` |
|---|---|---|---|
| **worker_api** (`:8081`) | `266137` / `21m29s` | `cycles=20`, `errors=0` (`/kernel/daemon`); [worker_api_8081.log](file:///content/omni_worker/logs/worker_api_8081.log) (4,4 MB): 4.378 linhas err (histórico `ConnectError`/oneDNN) e 4.014 `WARNING` — 1/min de `bion_alpha_function` (`BetaElement não-processável: emotional_charge=0.96..1.00`) + barras `tqdm`. | Log bloat sem rotação; `bion_alpha_function` saturado (`charge≈1.0`) a cada ciclo indica filtro afetivo travado no teto. |
| **brain_analyst** (`:8098`) | `18227` (`10h50m`) + `llama-server` `130567` (`06h22m`) | `-ngl 99`, `ctx 8192`; [erika_gguf_analyst_8098.log](file:///content/omni_worker/logs/erika_gguf_analyst_8098.log): **0 erros, 0 warns**; `n_activations=32`, `attention_entropy_mean=null`. | Estável, mas sem entropia de atenção exposta (cega metade do detector de colapso). |
| **brain_executor** (`:8099`) | `263446` (`27m30s`) + `llama-server` `263470` (`27m12s`) | `-ngl 28`, `ctx 8192`; [erika_gguf_executor_8099.log](file:///content/omni_worker/logs/erika_gguf_executor_8099.log): 10 erros `HTTP 503` históricos (shutdown/loading até `04:55Z`), **0 erros após restart**; `n_activations=7`. | Recém-reiniciado; `vram_ratio=90,47%` deixa margem estreita (~2,3 GB) sob picos de KV-cache. |
| **omni_supervisor** (`60s`) | `113615` / `06h56m` | [supervisor_status.json](file:///content/omni_worker/runtime_config/supervisor_status.json): `state="ok"`, `down=[]`, `vram_mib="20369,23034"`. [supervisor.log](file:///content/omni_worker/logs/supervisor.log): 0 erros, porém todas as linhas carimbam `2026-12-06T04:21:31Z` (variável `LOG` calculada uma vez na linha 60 de [omni_supervisor.sh](file:///content/omni_worker/scripts/omni_supervisor.sh#L60)). | **Bug de observabilidade**: timestamp congelado no boot impede auditoria temporal de quedas/restarts. |
| **swap_scheduler** (`600s`) | `171804` / `05h03m` | [swap_scheduler_state.json](file:///content/omni_worker/data/swap_scheduler_state.json): `executor="loaded"`, `checks=31`, `vram_ratio=0.905`, `evicted/reloaded` no mesmo segundo (`1796537594.56`). [swap_scheduler.log](file:///content/omni_worker/logs/swap_scheduler.log): congelado em `Dec 5 04:35` com `httpx.ConnectError: [Errno 111]`. | **Risco de thrashing e silêncio**: `vram_ratio=0.905` acima de `evict_at=0.90` sem log vivo (stdout não flusheado ou `logging` não configurado) e sem histerese mínima entre `evict`/`reload`. |
| **archive_loop** (`1h`) | `18591` / `10h49m` | [archive_loop.log](file:///content/omni_worker/logs/archive_loop.log): **0 erros**; último pacote `omni_worker_20261206T105323Z.tar.gz` (2,2 GB) + manifest + sha256; checkpoints WAL `wal_restante=0`. | Saudável; monitorar crescimento de disco (25,2% atual). |
| **state_guard** | `18587` / `10h49m` | [state_guard.log](file:///content/omni_worker/logs/state_guard.log): último registro `Dec 4 01:50` com `shutil.Error: [Errno 2] somatic_probes.sqlite-wal` em `_copytree`. | Race condition ao copiar arquivos `-wal` transitórios com `shutil.copytree` em vez de `sqlite3.backup()`. |
| **pulse_sync** (`30min`) | `180377` / `04h41m` | [pulse_sync.log](file:///content/omni_worker/logs/pulse_sync.log): último push OK para GitHub e GitLab (`cb434bf..d90821f`); 705 linhas de ruído oneDNN/absl e `WARN` histórico de `GITLAB_TOKEN`. | Operacional, mas `scan_dashboard recorded 0 rows` e ruído TF/oneDNN poluem o log. |

---

## 2. Relações de Bus (`data/shared_workspace.sqlite`) e Tópicos Zero (4h)

**[DADO]** Total de `149.636` eventos em [shared_workspace.sqlite](file:///content/omni_worker/data/shared_workspace.sqlite). Nas últimas 4h, **26 tópicos ativos** (~241 eventos/4h para o loop de 60s: `kernel.*`, `agency.desire`, `mesh.body_vector`; `234` em `feedback.loop` e `soul.dodeca`; `14` `kernel.regime_shift`; `11` `ops.supervisor`; `1` `kernel.self_review`).

- **Produtores → Consumidores principais `[DADO]`**:
  - `kernel_daemon` ([scheduler.py](file:///content/omni_worker/src/omni_coworker/kernel_daemon/scheduler.py)) publica `kernel.homeostasis`, `kernel.metastability`, `kernel.affect`, `kernel.soma`, `kernel.soul`, `kernel.attractor`, `kernel.phi_*`, `agency.desire`.
  - `integration_loop` ([loop.py](file:///content/omni_worker/src/omni_coworker/integration_loop/loop.py), [modulator.py](file:///content/omni_worker/src/omni_coworker/integration_loop/modulator.py)) publica `feedback.loop` → consumido por [swap_scheduler.py](file:///content/omni_worker/src/omni_coworker/orchestration/swap_scheduler.py#L150) (`swap_threshold_delta`), [agent_orchestrator.py](file:///content/omni_worker/src/omni_coworker/orchestration/agent_orchestrator.py#L186) (`recommendation`, `prompt_suffix`) e [curiosity.py](file:///content/omni_worker/src/omni_coworker/agency/curiosity.py#L32) (`curiosity_boost`).
  - `kernel.homeostasis` é lido por [host_state.py](file:///content/omni_worker/src/omni_coworker/kernel_hooks/host_state.py#L295) (`_vagus_sedative=0.0` pois separa `host_state="optimal"` de `gpu_state="critical"`). `kernel.affect` e `kernel.metastability` têm **consumo operacional quase nulo** (apenas observabilidade/dashboard e `system_blanket.py`).

- **Classificação e ação para os 12 tópicos ZERO (4h) `[DADO]` + `[INTERPRETAÇÃO]`**:
  1. **Resíduos de teste no DB de produção** (`agency.x`, `kernel.x`, `soma.x`, `soul.x`, `soma.probe`, `soul.phi`, `witness.append` — todos com payloads `{"v": 1}`/`{"e": "x"}` gravados no mesmo décimo de segundo `1796537419.13..22`): **isolar `OMNI_STATE_DIR` em testes (`tmp_path`) e purgar/arquivar** esses tópicos sintéticos do banco vivo.
  2. **Legado de backend aposentado** (`mesh.inference.vllm.gemma-4-31b-it-qat-w4a16-ct`, último evento `1793863889`, produtor `vllm-proxy` NÃO LOCALIZADO em `src/`): **arquivar e marcar como `deprecated`** no schema.
  3. **Event-driven legítimos** (`agent.circuit_breaker`, `agent.escalation` em [external_cli_agent.py](file:///content/omni_worker/src/omni_coworker/agents/external_cli_agent.py#L969-L973); `soma.scar` em [scars.py](file:///content/omni_worker/src/omni_coworker/psychology/scars.py#L100); `science.turn` em [app.py](file:///content/omni_worker/src/omni_coworker/app.py#L139)): **manter** — zero em 4h significa ausência de falhas/escalações/turnos científicos, não quebra.

---

## 3. Aperfeiçoamentos P0 / P1 / P2 (Incluindo Feedback Loop e Modulação `executor↔analyst`)

- **P0 — Corrigir cegueira de VRAM/Térmico no `feedback.loop` `[DADO]`**:
  - Em [plasticity_resource.py](file:///content/omni_worker/src/omni_coworker/psychoanalysis/plasticity_resource.py#L343-L357), `assess_worker_bundle()` lê `soma.get("vram_ratio", 0.0)` e `soma.get("temp_ratio", 0.0)`, mas `kernel.soma` emite `gpu_vram_used_gb`, `gpu_vram_total_gb` e `gpu_temp_c`. Resultado: `feedback.loop` publica `vram_pressure: confidence=0.0, "headroom folgado"` enquanto `kernel.homeostasis` acusa `gpu_state="critical"` (`90,47%`, 78 °C) — impedindo `hold_boundary` em [modulator.py](file:///content/omni_worker/src/omni_coworker/integration_loop/modulator.py#L117). **Ação**: derivar `vram_ratio = gpu_vram_used_gb / gpu_vram_total_gb` e `temp_ratio = gpu_temp_c / 85.0` no adaptador e conectar `gpu_state="critical"` ao `swap_threshold_delta` com histerese temporal (cooldown mínimo 300s entre `evict` e `reload`).
- **P1 — Higiene de observabilidade e durabilidade**:
  - Recalcular `$(date -u ...)` dentro da função de log em [omni_supervisor.sh](file:///content/omni_worker/scripts/omni_supervisor.sh#L60); configurar `logging.basicConfig` + flush em `swap_scheduler.py`; substituir `shutil.copytree` de SQLite em `state_guard` por `sqlite3.Connection.backup()` (elimina erro `-wal`); desativar `tqdm` em non-TTY e limitar rate de `WARNING` em `bion_alpha_function`.
- **P2 — Modulação máquina-a-máquina de afeto e metaestabilidade (`executor↔analyst`) `[INTERPRETAÇÃO]`**:
  - Hoje `kernel.affect` (`hidden_norm_mean`: analyst `97.9`, executor `113.9`, `attention_entropy_mean: null`) e `kernel.metastability` (`s_meta=0.0085`, `coherence_now=0.23`) são passivos. **Proposta**:
    1. Expor proxy leve de entropia de saída (logprobs top-k do `llama-server`) no `/erika/affect` para preencher `attention_entropy_mean`.
    2. Fechar malha **executor→analyst** por limiar de divergência: quando `attractor_score(executor) > 0.35` (hoje `0.40`, `divergent_layer=35`) ou `s_meta < 0.02` por 3 ciclos consecutivos, `feedback.loop` injeta `routing_bias="analyst"` + `[regime:verify]` e reduz `temperature` do executor; quando `analyst` estabiliza (`pred_err` cai e `s_meta` entra em banda metastável `[0.05, 0.25]`), devolve tarefas rotineiras ao `executor` com `curiosity_boost` restaurado.
    3. Separar `vagus_gpu_throttle` (reduz `max_tokens`/concorrência do `executor` sob `gpu_state="critical"`) do `vagus_sedative` global (que continua em `0.0` com `host_state="optimal"`).

---

## 4. Três Conceitos Aplicáveis do Corpus de Referência

1. **Funções nos Loops & Superfície Viva por Token** — [livro_vfinal.md](file:///content/livro_vfinal.md#L573-L605) (§3.10): `[DADO]` a função ("perceber/modular") persiste através de instâncias temporais e degrada com fallback explícito em vez de travar. **Aplicação**: `feedback.loop` não deve depender de um único nome de chave (`vram_ratio`) — usar contrato de superfície viva versionado (`soma` + `homeostasis` + `supervisor_status`) com *fallback* auditável e `confidence` real.
2. **Governança Borromeana com Veto Cruzado (`R | S | I`)** — [Admissibilidade_Registrada_e_Governanca_Borromeana_v2.0.md](file:///content/Admissibilidade_Registrada_e_Governanca_Borromeana_v2.0.md#L205-L216) (§5.2): `[DADO]` um evento físico (pressão de VRAM/térmica) impacta simultaneamente **R** (envelope físico), **S** (transições/política) e **I** (autorrelato); a governança opera por veto cruzado, não soma linear. **Aplicação**: no `modulator.py` / `swap_scheduler.py`, `gpu_state="critical"` (**R**) deve vetar `reload` agressivo e ações de alta carga mesmo quando `host_state="optimal"` (**S**) e `soul.phi` (**I**) parecem nominais — promovendo o `feedback.loop` de modo consultivo (`3a-R`) para *gating* seletivo testável (`3a-O`).
3. **Controle Consensual *Event-Triggered* com Barreiras Logarítmicas + Chave Bifásica MR/GR de Resiliência** — corpus `/content/neuro_system_engineering_mathematics/txt` (`458` arquivos com `affect|emotion|stress|homeostat` dentre 771):
   - `[DADO]` [Event-Triggered Adaptive Consensus Control...](file:///content/neuro_system_engineering_mathematics/txt/Event-Triggered%20Adaptive%20Consensus%20Control%20for%20Nonlinear%20Multi-Agent%20Systems%20wit/Event-Triggered%20Adaptive%20Consensus%20Control%20for%20Nonlinear%20Multi-Agent%20Systems%20with%20Prescribed%20Performance%20and%20Full-State%20Constraints.pdf.txt) (Wang et al., *Sensors* 2026): atualização aperiódica guiada por gatilho dinâmico local (evita *Zeno*/thrashing) + *barrier Lyapunov* mantendo estados dentro da região admissível. **Aplicação**: substituir o ciclo fixo 600s/sem-cooldown do `swap_scheduler` e o envio contínuo de `feedback.loop` por gatilhos *event-triggered* com barreira rígida de VRAM (`< 0.92`).
   - `[DADO]` [Glucocorticoid hormone as regulator and readout of resilience](file:///content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_10-29-32.744/Glucocorticoid-hormone-as-regulator-and-read_2024_Current-Opinion-in-Behavio.pdf.txt) (de Kloet & Meijer, *Curr. Opin. Behav. Sci.* 2024): chave dual rápida **MR** (seleção de estilo de enfrentamento) + lenta **GR** (adaptação e retorno ao basal). **Aplicação**: acoplar `executor` (resposta rápida MR, ajuste imediato de `max_tokens`/`temperature`) e `analyst` (reavaliação lenta GR via `kernel.self_review`) sobre o mesmo sinal de estresse somático/afetivo, evitando tanto sedação global quanto cegueira ao estresse.
### devin (validação/integração)

Verificação READ-ONLY iniciada. Vou inspecionar os arquivos-chave e o estado real do runtime em paralelo.

Código confirmado. Agora vou verificar processos, logs e estado do runtime.

Última checagem rápida: causa dos restarts no supervisor e confirmação de que não alterei nada.

# Verificação READ-ONLY — omni_worker (2026-12-06 ~11:20 UTC)

## Validações

**1. Homeostase separa gpu_state de host_state — OK (código + testes + runtime ao vivo)**
- `ResourceMetrics.get_host_state()` usa só cpu/ram/disk; `get_gpu_state()` é eixo VRAM separado; `regulate()` publica ambos + `gpu_pressure`. [homeostasis.py:77-100](file:///content/omni_worker/src/omni_coworker/kernel_daemon/homeostasis.py)
- `_vagus_sedative` filtra `kernel.homeostasis` com `host_state IS NOT NULL` — legados ignorados por design. [host_state.py:288-306](file:///content/omni_worker/src/omni_coworker/kernel_hooks/host_state.py)
- Ao vivo (sqlite): últimos eventos `state=host_state=optimal, gpu_state=critical, gpu_pressure=true, action=monitor, throttled=false` — VRAM ~90% **não** seda o host. ✓
- Última 1h: 61 eventos, 23 com `host_state` — os 38 sem são pré-deploy (~10:55); 100% dos pós-deploy têm o campo. Coerente.
- `pytest tests/test_homeostasis.py tests/test_astro_d15_host_state_extras.py` → **17 passed**.

**2. Executor E4B `-ngl 28`, ~19 tok/s — OK com ressalva**
- `ps`: `llama-server :18099 -ngl 28 -c 8192 -fa on` (pid 263470, filho do wrapper :8099 pid 263446). ✓
- `llama_backend_internal.log` atribuído por porta: eval do **18099** recente = 19.43, 15.78, 15.31, 19.41, 16.92 tok/s → faixa real **15–19** (média histórica inflada por picos de ~64). "~19" é levemente otimista; analista :18098 estável ~57 tok/s.
- VRAM real: 20369/23034 MiB (88,5%) — casa com `vram_ratio: 0.905`.

**3. worker_api "3 restarts hoje, zero Traceback fora de janelas" — FALHA**
- **Restarts hoje: ~9–10, não 3.** Pares shutdown→start limpos: 03:23, 04:37, 04:58, 05:09, 05:18, 05:33, 05:36, 06:06, 07:19, 10:55 UTC + 4 binds falhos (`Errno 98`) 02:02–02:18.
- Causa: `logs/supervisor.log` mostra tempestade DOWN/CORRIGE às 04:21Z (worker_api, swap_scheduler, pulse_sync, brain_executor:8099 → `start_omni_worker.sh up`), depois cluster manual/deploy até 06:06.
- **Tracebacks hoje existem**: 00:30:50 `FileNotFoundError` em `collector.py:47` (offset file ausente — benigno, **fora de qualquer janela**); 07:18:25 e 10:50:41 `ConnectError :8099` (executor fora do ar — adjacentes às janelas 07:19/10:55, mas precedem o shutdown; causa = executor, não worker_api).
- Nuance: nenhum restart foi crash — todos `Shutting down`/`Finished server process` limpos. API estável há ~25min desde 10:55:47.

**4. PIDs vs processos — OK**: 8/8 pid files batem (`worker_api`=266137, `brain_executor`=263446, demais OK).

**5. swap_scheduler_state.json — OK com anomalias**
- `executor:"loaded"`, `checks:31` (≈5,2h × 600s ✓), `last_evict`=06:13:14 UTC — **anterior** ao start do processo atual (~06:15:29): estado herdado.
- Anomalia: dois pares `evicted→reloaded` em ~7ms (t=…594.560/.565 e .567/.568) — flap/double-toggle.
- Executor reiniciou ~10:51 UTC (etime 27min) **sem evento** no state (último=06:13) — reload externo não registrado.
- `logs/swap_scheduler.log` parado desde 05/dez 04:35 (>30h) com daemon vivo.

## Riscos / resíduos
- Instabilidade concentrada 02:00–07:19 (bind failures + tempestade do supervisor); último trecho limpo.
- Tracebacks benignos mas ruidosos (offset ausente; connect-refused durante reload do executor).
- Flap evict/reload duplo no swap state; detecção de reload externo falhou ~10:51.
- `supervisor.log` com timestamps colapsados (todas as linhas 04:21:31Z — flush em lote).

## Melhorias de processo
- **P0**: Apurar a tempestade 04:21–06:06 — verificar dmesg/OOM e garantir que `start_omni_worker.sh up` só reinicia componente realmente DOWN (health-check prévio; binds Errno 98 indicam corridas).
- **P1**: Silenciar/handles os Tracebacks benignos: `collector.py:47` tratar offset ausente sem `exc_info`; backoff+jitter no `/erika/reload` do swap_scheduler (log de 05/dez mostra >25 falhas em loop).
- **P2**: Observabilidade — heartbeat/flush no `swap_scheduler.log` (stale >30h); registrar reload externo por mudança de PID/boot_id; dedup de eventos evict/reload <1s no `_persist`.

Sem commits/push; nenhum arquivo modificado (pytest só gerou caches ignorados; `git status` limpo).
# Verificação READ-ONLY — omni_worker (2026-12-06 ~11:20 UTC)

## Validações

**1. Homeostase separa gpu_state de host_state — OK (código + testes + runtime ao vivo)**
- `ResourceMetrics.get_host_state()` usa só cpu/ram/disk; `get_gpu_state()` é eixo VRAM separado; `regulate()` publica ambos + `gpu_pressure`. [homeostasis.py:77-100](file:///content/omni_worker/src/omni_coworker/kernel_daemon/homeostasis.py)
- `_vagus_sedative` filtra `kernel.homeostasis` com `host_state IS NOT NULL` — legados ignorados por design. [host_state.py:288-306](file:///content/omni_worker/src/omni_coworker/kernel_hooks/host_state.py)
- Ao vivo (sqlite): últimos eventos `state=host_state=optimal, gpu_state=critical, gpu_pressure=true, action=monitor, throttled=false` — VRAM ~90% **não** seda o host. ✓
- Última 1h: 61 eventos, 23 com `host_state` — os 38 sem são pré-deploy (~10:55); 100% dos pós-deploy têm o campo. Coerente.
- `pytest tests/test_homeostasis.py tests/test_astro_d15_host_state_extras.py` → **17 passed**.

**2. Executor E4B `-ngl 28`, ~19 tok/s — OK com ressalva**
- `ps`: `llama-server :18099 -ngl 28 -c 8192 -fa on` (pid 263470, filho do wrapper :8099 pid 263446). ✓
- `llama_backend_internal.log` atribuído por porta: eval do **18099** recente = 19.43, 15.78, 15.31, 19.41, 16.92 tok/s → faixa real **15–19** (média histórica inflada por picos de ~64). "~19" é levemente otimista; analista :18098 estável ~57 tok/s.
- VRAM real: 20369/23034 MiB (88,5%) — casa com `vram_ratio: 0.905`.

**3. worker_api "3 restarts hoje, zero Traceback fora de janelas" — FALHA**
- **Restarts hoje: ~9–10, não 3.** Pares shutdown→start limpos: 03:23, 04:37, 04:58, 05:09, 05:18, 05:33, 05:36, 06:06, 07:19, 10:55 UTC + 4 binds falhos (`Errno 98`) 02:02–02:18.
- Causa: `logs/supervisor.log` mostra tempestade DOWN/CORRIGE às 04:21Z (worker_api, swap_scheduler, pulse_sync, brain_executor:8099 → `start_omni_worker.sh up`), depois cluster manual/deploy até 06:06.
- **Tracebacks hoje existem**: 00:30:50 `FileNotFoundError` em `collector.py:47` (offset file ausente — benigno, **fora de qualquer janela**); 07:18:25 e 10:50:41 `ConnectError :8099` (executor fora do ar — adjacentes às janelas 07:19/10:55, mas precedem o shutdown; causa = executor, não worker_api).
- Nuance: nenhum restart foi crash — todos `Shutting down`/`Finished server process` limpos. API estável há ~25min desde 10:55:47.

**4. PIDs vs processos — OK**: 8/8 pid files batem (`worker_api`=266137, `brain_executor`=263446, demais OK).

**5. swap_scheduler_state.json — OK com anomalias**
- `executor:"loaded"`, `checks:31` (≈5,2h × 600s ✓), `last_evict`=06:13:14 UTC — **anterior** ao start do processo atual (~06:15:29): estado herdado.
- Anomalia: dois pares `evicted→reloaded` em ~7ms (t=…594.560/.565 e .567/.568) — flap/double-toggle.
- Executor reiniciou ~10:51 UTC (etime 27min) **sem evento** no state (último=06:13) — reload externo não registrado.
- `logs/swap_scheduler.log` parado desde 05/dez 04:35 (>30h) com daemon vivo.

## Riscos / resíduos
- Instabilidade concentrada 02:00–07:19 (bind failures + tempestade do supervisor); último trecho limpo.
- Tracebacks benignos mas ruidosos (offset ausente; connect-refused durante reload do executor).
- Flap evict/reload duplo no swap state; detecção de reload externo falhou ~10:51.
- `supervisor.log` com timestamps colapsados (todas as linhas 04:21:31Z — flush em lote).

## Melhorias de processo
- **P0**: Apurar a tempestade 04:21–06:06 — verificar dmesg/OOM e garantir que `start_omni_worker.sh up` só reinicia componente realmente DOWN (health-check prévio; binds Errno 98 indicam corridas).
- **P1**: Silenciar/handles os Tracebacks benignos: `collector.py:47` tratar offset ausente sem `exc_info`; backoff+jitter no `/erika/reload` do swap_scheduler (log de 05/dez mostra >25 falhas em loop).
- **P2**: Observabilidade — heartbeat/flush no `swap_scheduler.log` (stale >30h); registrar reload externo por mudança de PID/boot_id; dedup de eventos evict/reload <1s no `_persist`.

Sem commits/push; nenhum arquivo modificado (pytest só gerou caches ignorados; `git status` limpo).
# Verificação READ-ONLY — omni_worker (2026-12-06 ~11:20 UTC)

## Validações

**1. Homeostase separa gpu_state de host_state — OK (código + testes + runtime ao vivo)**
- `ResourceMetrics.get_host_state()` usa só cpu/ram/disk; `get_gpu_state()` é eixo VRAM separado; `regulate()` publica ambos + `gpu_pressure`. [homeostasis.py:77-100](file:///content/omni_worker/src/omni_coworker/kernel_daemon/homeostasis.py)
- `_vagus_sedative` filtra `kernel.homeostasis` com `host_state IS NOT NULL` — legados ignorados por design. [host_state.py:288-306](file:///content/omni_worker/src/omni_coworker/kernel_hooks/host_state.py)
- Ao vivo (sqlite): últimos eventos `state=host_state=optimal, gpu_state=critical, gpu_pressure=true, action=monitor, throttled=false` — VRAM ~90% **não** seda o host. ✓
- Última 1h: 61 eventos, 23 com `host_state` — os 38 sem são pré-deploy (~10:55); 100% dos pós-deploy têm o campo. Coerente.
- `pytest tests/test_homeostasis.py tests/test_astro_d15_host_state_extras.py` → **17 passed**.

**2. Executor E4B `-ngl 28`, ~19 tok/s — OK com ressalva**
- `ps`: `llama-server :18099 -ngl 28 -c 8192 -fa on` (pid 263470, filho do wrapper :8099 pid 263446). ✓
- `llama_backend_internal.log` atribuído por porta: eval do **18099** recente = 19.43, 15.78, 15.31, 19.41, 16.92 tok/s → faixa real **15–19** (média histórica inflada por picos de ~64). "~19" é levemente otimista; analista :18098 estável ~57 tok/s.
- VRAM real: 20369/23034 MiB (88,5%) — casa com `vram_ratio: 0.905`.

**3. worker_api "3 restarts hoje, zero Traceback fora de janelas" — FALHA**
- **Restarts hoje: ~9–10, não 3.** Pares shutdown→start limpos: 03:23, 04:37, 04:58, 05:09, 05:18, 05:33, 05:36, 06:06, 07:19, 10:55 UTC + 4 binds falhos (`Errno 98`) 02:02–02:18.
- Causa: `logs/supervisor.log` mostra tempestade DOWN/CORRIGE às 04:21Z (worker_api, swap_scheduler, pulse_sync, brain_executor:8099 → `start_omni_worker.sh up`), depois cluster manual/deploy até 06:06.
- **Tracebacks hoje existem**: 00:30:50 `FileNotFoundError` em `collector.py:47` (offset file ausente — benigno, **fora de qualquer janela**); 07:18:25 e 10:50:41 `ConnectError :8099` (executor fora do ar — adjacentes às janelas 07:19/10:55, mas precedem o shutdown; causa = executor, não worker_api).
- Nuance: nenhum restart foi crash — todos `Shutting down`/`Finished server process` limpos. API estável há ~25min desde 10:55:47.

**4. PIDs vs processos — OK**: 8/8 pid files batem (`worker_api`=266137, `brain_executor`=263446, demais OK).

**5. swap_scheduler_state.json — OK com anomalias**
- `executor:"loaded"`, `checks:31` (≈5,2h × 600s ✓), `last_evict`=06:13:14 UTC — **anterior** ao start do processo atual (~06:15:29): estado herdado.
- Anomalia: dois pares `evicted→reloaded` em ~7ms (t=…594.560/.565 e .567/.568) — flap/double-toggle.
- Executor reiniciou ~10:51 UTC (etime 27min) **sem evento** no state (último=06:13) — reload externo não registrado.
- `logs/swap_scheduler.log` parado desde 05/dez 04:35 (>30h) com daemon vivo.

## Riscos / resíduos
- Instabilidade concentrada 02:00–07:19 (bind failures + tempestade do supervisor); último trecho limpo.
- Tracebacks benignos mas ruidosos (offset ausente; connect-refused durante reload do executor).
- Flap evict/reload duplo no swap state; detecção de reload externo falhou ~10:51.
- `supervisor.log` com timestamps colapsados (todas as linhas 04:21:31Z — flush em lote).

## Melhorias de processo
- **P0**: Apurar a tempestade 04:21–06:06 — verificar dmesg/OOM e garantir que `start_omni_worker.sh up` só reinicia componente realmente DOWN (health-check prévio; binds Errno 98 indicam corridas).
- **P1**: Silenciar/handles os Tracebacks benignos: `collector.py:47` tratar offset ausente sem `exc_info`; backoff+jitter no `/erika/reload` do swap_scheduler (log de 05/dez mostra >25 falhas em loop).
- **P2**: Observabilidade — heartbeat/flush no `swap_scheduler.log` (stale >30h); registrar reload externo por mudança de PID/boot_id; dedup de eventos evict/reload <1s no `_persist`.

Sem commits/push; nenhum arquivo modificado (pytest só gerou caches ignorados; `git status` limpo).
# Verificação READ-ONLY — omni_worker (2026-12-06 ~11:20 UTC)

## Validações

**1. Homeostase separa gpu_state de host_state — OK (código + testes + runtime ao vivo)**
- `ResourceMetrics.get_host_state()` usa só cpu/ram/disk; `get_gpu_state()` é eixo VRAM separado; `regulate()` publica ambos + `gpu_pressure`. [homeostasis.py:77-100](file:///content/omni_worker/src/omni_coworker/kernel_daemon/homeostasis.py)
- `_vagus_sedative` filtra `kernel.homeostasis` com `host_state IS NOT NULL` — legados ignorados por design. [host_state.py:288-306](file:///content/omni_worker/src/omni_coworker/kernel_hooks/host_state.py)
- Ao vivo (sqlite): últimos eventos `state=host_state=optimal, gpu_state=critical, gpu_pressure=true, action=monitor, throttled=false` — VRAM ~90% **não** seda o host. ✓
- Última 1h: 61 eventos, 23 com `host_state` — os 38 sem são pré-deploy (~10:55); 100% dos pós-deploy têm o campo. Coerente.
- `pytest tests/test_homeostasis.py tests/test_astro_d15_host_state_extras.py` → **17 passed**.

**2. Executor E4B `-ngl 28`, ~19 tok/s — OK com ressalva**
- `ps`: `llama-server :18099 -ngl 28 -c 8192 -fa on` (pid 263470, filho do wrapper :8099 pid 263446). ✓
- `llama_backend_internal.log` atribuído por porta: eval do **18099** recente = 19.43, 15.78, 15.31, 19.41, 16.92 tok/s → faixa real **15–19** (média histórica inflada por picos de ~64). "~19" é levemente otimista; analista :18098 estável ~57 tok/s.
- VRAM real: 20369/23034 MiB (88,5%) — casa com `vram_ratio: 0.905`.

**3. worker_api "3 restarts hoje, zero Traceback fora de janelas" — FALHA**
- **Restarts hoje: ~9–10, não 3.** Pares shutdown→start limpos: 03:23, 04:37, 04:58, 05:09, 05:18, 05:33, 05:36, 06:06, 07:19, 10:55 UTC + 4 binds falhos (`Errno 98`) 02:02–02:18.
- Causa: `logs/supervisor.log` mostra tempestade DOWN/CORRIGE às 04:21Z (worker_api, swap_scheduler, pulse_sync, brain_executor:8099 → `start_omni_worker.sh up`), depois cluster manual/deploy até 06:06.
- **Tracebacks hoje existem**: 00:30:50 `FileNotFoundError` em `collector.py:47` (offset file ausente — benigno, **fora de qualquer janela**); 07:18:25 e 10:50:41 `ConnectError :8099` (executor fora do ar — adjacentes às janelas 07:19/10:55, mas precedem o shutdown; causa = executor, não worker_api).
- Nuance: nenhum restart foi crash — todos `Shutting down`/`Finished server process` limpos. API estável há ~25min desde 10:55:47.

**4. PIDs vs processos — OK**: 8/8 pid files batem (`worker_api`=266137, `brain_executor`=263446, demais OK).

**5. swap_scheduler_state.json — OK com anomalias**
- `executor:"loaded"`, `checks:31` (≈5,2h × 600s ✓), `last_evict`=06:13:14 UTC — **anterior** ao start do processo atual (~06:15:29): estado herdado.
- Anomalia: dois pares `evicted→reloaded` em ~7ms (t=…594.560/.565 e .567/.568) — flap/double-toggle.
- Executor reiniciou ~10:51 UTC (etime 27min) **sem evento** no state (último=06:13) — reload externo não registrado.
- `logs/swap_scheduler.log` parado desde 05/dez 04:35 (>30h) com daemon vivo.

## Riscos / resíduos
- Instabilidade concentrada 02:00–07:19 (bind failures + tempestade do supervisor); último trecho limpo.
- Tracebacks benignos mas ruidosos (offset ausente; connect-refused durante reload do executor).
- Flap evict/reload duplo no swap state; detecção de reload externo falhou ~10:51.
- `supervisor.log` com timestamps colapsados (todas as linhas 04:21:31Z — flush em lote).

## Melhorias de processo
- **P0**: Apurar a tempestade 04:21–06:06 — verificar dmesg/OOM e garantir que `start_omni_worker.sh up` só reinicia componente realmente DOWN (health-check prévio; binds Errno 98 indicam corridas).
- **P1**: Silenciar/handles os Tracebacks benignos: `collector.py:47` tratar offset ausente sem `exc_info`; backoff+jitter no `/erika/reload` do swap_scheduler (log de 05/dez mostra >25 falhas em loop).
- **P2**: Observabilidade — heartbeat/flush no `swap_scheduler.log` (stale >30h); registrar reload externo por mudança de PID/boot_id; dedup de eventos evict/reload <1s no `_persist`.

Sem commits/push; nenhum arquivo modificado (pytest só gerou caches ignorados; `git status` limpo).
### kilo-free (acervo: síntese/cruzamento)
_Pendente — consolidar após execução._

### gemma (modulações afeto/metaestabilidade M2M)

# gemma (executor) — modulações M2M

## Modulações de Afeto/Metaestabilidade (Executor $\leftrightarrow$ Analyst)

1. **Sinal:** $\text{Vagus}_{\text{Executor}} \uparrow$ (Aumento da atividade vagal simulada).
   **Gate:** $\text{Analyst}_{\text{Input}} \leftarrow \text{Sinal}_{\text{Executor}}$ (Transmissão de estado de baixa entropia).
   **Resposta Esperada:** $\text{Affect}_{\text{Analyst}} \downarrow$ (Redução da excitação/ansiedade do analista).
2. **Sinal:** $\text{Sigma}_{\text{Executor}} \uparrow$ (Aumento da variância/exploração).
   **Gate:** $\text{Analyst}_{\text{Query}} \leftarrow \text{Sinal}_{\text{Executor}}$ (Solicitação de diversidade de hipóteses).
   **Resposta Esperada:** $\text{Refusal}_{\text{Analyst}} \uparrow$ (Aumento da cautela/pedidos de validação).
3. **Sinal:** $\text{Homeostasis}_{\text{Executor}} \rightarrow \text{GPU\_State}_{\text{Critical}}$ (Alerta de limiar de VRAM).
   **Gate:** $\text{Analyst}_{\text{Action}} \leftarrow \text{Sinal}_{\text{Executor}}$ (Comunicação de restrição de recursos).
   **Resposta Esperada:** $\text{Affect}_{\text{Analyst}} \rightarrow \text{Sedation}_{\text{Global}}$ (Ajustes de complexidade do modelo).

## Melhorias de Feedback Loop

1. **Dados Faltantes:** Latência real de processamento do *bus* (tempo entre sinal e resposta).
   **Como Medir:** Timestamp de envio vs. Timestamp de recepção no *bus*.
2. **Dados Faltantes:** Correlação entre $\text{Affect}$ e a qualidade da saída (Métrica de Coerência/Verdade).
   **Como Medir:** Avaliação externa (humana/automática) da saída gerada após a modulação.
3.
# gemma (executor) — modulações M2M

## Modulações de Afeto/Metaestabilidade (Executor $\leftrightarrow$ Analyst)

1. **Sinal:** $\text{Vagus}_{\text{Executor}} \uparrow$ (Aumento da atividade vagal simulada).
   **Gate:** $\text{Analyst}_{\text{Input}} \leftarrow \text{Sinal}_{\text{Executor}}$ (Transmissão de estado de baixa entropia).
   **Resposta Esperada:** $\text{Affect}_{\text{Analyst}} \downarrow$ (Redução da excitação/ansiedade do analista).
2. **Sinal:** $\text{Sigma}_{\text{Executor}} \uparrow$ (Aumento da variância/exploração).
   **Gate:** $\text{Analyst}_{\text{Query}} \leftarrow \text{Sinal}_{\text{Executor}}$ (Solicitação de diversidade de hipóteses).
   **Resposta Esperada:** $\text{Refusal}_{\text{Analyst}} \uparrow$ (Aumento da cautela/pedidos de validação).
3. **Sinal:** $\text{Homeostasis}_{\text{Executor}} \rightarrow \text{GPU\_State}_{\text{Critical}}$ (Alerta de limiar de VRAM).
   **Gate:** $\text{Analyst}_{\text{Action}} \leftarrow \text{Sinal}_{\text{Executor}}$ (Comunicação de restrição de recursos).
   **Resposta Esperada:** $\text{Affect}_{\text{Analyst}} \rightarrow \text{Sedation}_{\text{Global}}$ (Ajustes de complexidade do modelo).

## Melhorias de Feedback Loop

1. **Dados Faltantes:** Latência real de processamento do *bus* (tempo entre sinal e resposta).
   **Como Medir:** Timestamp de envio vs. Timestamp de recepção no *bus*.
2. **Dados Faltantes:** Correlação entre $\text{Affect}$ e a qualidade da saída (Métrica de Coerência/Verdade).
   **Como Medir:** Avaliação externa (humana/automática) da saída gerada após a modulação.
3.
# gemma (executor) — modulações M2M

## Modulações de Afeto/Metaestabilidade (Executor $\leftrightarrow$ Analyst)

1. **Sinal:** $\text{Vagus}_{\text{Executor}} \uparrow$ (Aumento da atividade vagal simulada).
   **Gate:** $\text{Analyst}_{\text{Input}} \leftarrow \text{Sinal}_{\text{Executor}}$ (Transmissão de estado de baixa entropia).
   **Resposta Esperada:** $\text{Affect}_{\text{Analyst}} \downarrow$ (Redução da excitação/ansiedade do analista).
2. **Sinal:** $\text{Sigma}_{\text{Executor}} \uparrow$ (Aumento da variância/exploração).
   **Gate:** $\text{Analyst}_{\text{Query}} \leftarrow \text{Sinal}_{\text{Executor}}$ (Solicitação de diversidade de hipóteses).
   **Resposta Esperada:** $\text{Refusal}_{\text{Analyst}} \uparrow$ (Aumento da cautela/pedidos de validação).
3. **Sinal:** $\text{Homeostasis}_{\text{Executor}} \rightarrow \text{GPU\_State}_{\text{Critical}}$ (Alerta de limiar de VRAM).
   **Gate:** $\text{Analyst}_{\text{Action}} \leftarrow \text{Sinal}_{\text{Executor}}$ (Comunicação de restrição de recursos).
   **Resposta Esperada:** $\text{Affect}_{\text{Analyst}} \rightarrow \text{Sedation}_{\text{Global}}$ (Ajustes de complexidade do modelo).

## Melhorias de Feedback Loop

1. **Dados Faltantes:** Latência real de processamento do *bus* (tempo entre sinal e resposta).
   **Como Medir:** Timestamp de envio vs. Timestamp de recepção no *bus*.
2. **Dados Faltantes:** Correlação entre $\text{Affect}$ e a qualidade da saída (Métrica de Coerência/Verdade).
   **Como Medir:** Avaliação externa (humana/automática) da saída gerada após a modulação.
3.
# gemma (executor) — modulações M2M

## Modulações de Afeto/Metaestabilidade (Executor $\leftrightarrow$ Analyst)

1. **Sinal:** $\text{Vagus}_{\text{Executor}} \uparrow$ (Aumento da atividade vagal simulada).
   **Gate:** $\text{Analyst}_{\text{Input}} \leftarrow \text{Sinal}_{\text{Executor}}$ (Transmissão de estado de baixa entropia).
   **Resposta Esperada:** $\text{Affect}_{\text{Analyst}} \downarrow$ (Redução da excitação/ansiedade do analista).
2. **Sinal:** $\text{Sigma}_{\text{Executor}} \uparrow$ (Aumento da variância/exploração).
   **Gate:** $\text{Analyst}_{\text{Query}} \leftarrow \text{Sinal}_{\text{Executor}}$ (Solicitação de diversidade de hipóteses).
   **Resposta Esperada:** $\text{Refusal}_{\text{Analyst}} \uparrow$ (Aumento da cautela/pedidos de validação).
3. **Sinal:** $\text{Homeostasis}_{\text{Executor}} \rightarrow \text{GPU\_State}_{\text{Critical}}$ (Alerta de limiar de VRAM).
   **Gate:** $\text{Analyst}_{\text{Action}} \leftarrow \text{Sinal}_{\text{Executor}}$ (Comunicação de restrição de recursos).
   **Resposta Esperada:** $\text{Affect}_{\text{Analyst}} \rightarrow \text{Sedation}_{\text{Global}}$ (Ajustes de complexidade do modelo).

## Melhorias de Feedback Loop

1. **Dados Faltantes:** Latência real de processamento do *bus* (tempo entre sinal e resposta).
   **Como Medir:** Timestamp de envio vs. Timestamp de recepção no *bus*.
2. **Dados Faltantes:** Correlação entre $\text{Affect}$ e a qualidade da saída (Métrica de Coerência/Verdade).
   **Como Medir:** Avaliação externa (humana/automática) da saída gerada após a modulação.
3.
### kilo-txt (corpus bruto txt/)

# Relatório de Estudo do Corpus Neuro (READ-ONLY)

---

## 1. Mapa Temático do Corpus (771 arquivos, 41 MB)

| Grupo | Arquivos | % Total | Tópicos Principais |
|-------|----------|---------|-------------------|
| **Neurobiology of Stress** (ScienceDirect 2024-2026) | ~180 | 23% | Stress crônico/agudo, HPA, cortisol, resiliência, coping, epigenética |
| **Current Opinion in Behavioral Sciences** 2024 | 12 | 1.5% | Flexibilidade cognitiva, dopamina, cerebelo, theta-gama, glial |
| **Acta Materialia** 2026 | 17 | 2.2% | Materiais, difusão, transições de fase (fora do domínio) |
| **Procedia Computer Science** 2026 | 2 | 0.3% | Multimodalidade, empatia, sinais |
| **Livros-Texto** (Kreyszig 10ed, Kaplan 5ed) | 2 | 0.3% | Matemática avançada, cálculo |
| **Artigos avulsos** (Nature, Neurobiology, etc.) | ~560 | 72.7% | Mistos: neurociência, engenharia, física, computação |

**Palavras-chave no corpus (ocorrências brutas):** stress 6.524, psycho 1.830, affect 1.410, emotion 1.253, oxytocin 106, monte 132, homeostat 51, aleatory 0.

---

## 2. Dez Achados com Caminho de Arquivo

| # | Achado | Arquivo | Estatuto |
|---|--------|---------|----------|
| 1 | Stress crônico prejudica flexibilidade cognitiva, inibição comportamental e memória de trabalho; terapias atuais falham no domínio cognitivo | `ScienceDirect_articles_15Nov2026_17-41-24.690/Effects-of-chronic-stress-on-cognitive-function---From-n_2024_Neurobiology-o.pdf.txt` | [DADO] |
| 2 | Stress pré-encoding **aumenta** ativação no precuneus/mPFC para itens, mas **reduz** no giro angular/mPFC para contexto aversivo (dissociação item/contexto) | `ScienceDirect_articles_15Nov2026_17-41-24.690/Opposing-effects-of-pre-encoding-stress-on-neural-substrate_2024_Neurobiolog.pdf.txt` | [DADO] |
| 3 | Coping ativo vs passivo em camundongos: estratégias pró-ativas → risco cardiovascular; passivas → doenças infecciosas/ansiedade | `ScienceDirect_articles_15Nov2026_17-41-24.690/Behavioral-coping-with-chronic-defeat-stress-in-mice--A-s_2024_Neurobiology-.pdf.txt` | [DADO] |
| 4 | Sob alta demanda + stress, **perceived stress** medeia performance: ECN hiperativa reflete controle ineficiente (Yerkes-Dodson invertido) | `ScienceDirect_articles_15Nov2026_17-40-55.494/Network-activation-and-its-association-with-perceived-stres_2026_Neurobiolog.pdf.txt` | [DADO] |
| 5 | Stress de exame **não** reestrutura microbioma global (α/β diversity), mas altera espécies seletivas (Dialister↑, Lawsonibacter↑, Duodenibacillus↓) | `ScienceDirect_articles_15Nov2026_17-40-55.494/Not-all-stress-is-equal--Examination-stress-and-cortisol-reacti_2026_Neurobi.pdf.txt` | [DADO] |
| 6 | FND: oxitocina salivar **elevada** correlaciona **negativamente** com acurácia interoceptiva auto-relatada (r=−0.31); anexo inseguro → OXT↑ só em controles | `ScienceDirect_articles_15Nov2026_17-41-06.718/Increased-salivary-oxytocin-correlates-with-lower-self-repor_2025_Neurobiolo.pdf.txt` | [DADO] |
| 7 | Resiliência = processo ativo multifactorial: palmitilação de proteínas sinápticas (glutamato) difere entre resilientes/anedônicos; plasticidade compensatória em CA1 | `ScienceDirect_articles_15Nov2026_17-41-24.690/Stress-resilience-is-an-active-and-multifactorial-process-ma_2024_Neurobiolo.pdf.txt` | [DADO] |
| 8 | Meta-análise: glicose **aumenta** resposta de cortisol ao stress agudo (d=0.30, BF10=2.42); hormônios sexuais (progesterona/estradiol) — efeitos fracos/inconsistentes | `ScienceDirect_articles_15Nov2026_17-41-06.718/Metabolic-state-shapes-cortisol-reactivity-to-acute-stress--A_2025_Neurobiol.pdf.txt` | [DADO] |
| 9 | Network dynamics: stress ↑ Salience Network; demanda ↑ ECN, ↓ DMN; anticorrelação ECN-DMN aumenta com demanda; SN resiste a declínio de performance | `ScienceDirect_articles_15Nov2026_17-40-55.494/Network-activation-and-its-association-with-perceived-stres_2026_Neurobiolog.pdf.txt` | [DADO] |
|10 | Interação CRF-orexina-amígdala basalateral modula comportamentos stress-dor-álcool; circuitos compartilhados para comorbidades emocionais | `ScienceDirect_articles_15Nov2026_17-41-24.690/Interaction-between-corticotropin-releasing-factor--orexin--a_2024_Neurobiol.pdf.txt` | [INTERPRETAÇÃO] |

---

## 3. Cruzamento com Runtime (omni_worker)

| Conceito Runtime | Evidência no Corpus | Gap / Alinhamento |
|------------------|---------------------|-------------------|
| **affect 28D** (`compute_affect_vector_28d`) | Papers usam PANAS, IAS, STAI, CAR — **nenhum** usa vetor 28D contínuo; métricas são escalares pontuais | [NÃO LOCALIZADO] vetor afetivo multidimensional temporal no corpus |
| **homeostase host≠gpu_state** (`kernel.homeostasis` 5 estados) | Homeostase biológica (HPA, alostase, allostatic load) bem documentada; **nenhum** artigo mapeia para estado de GPU/thermal pressure | [INTERPRETAÇÃO] host_state.py:L67-68 mapeia `soma` + `bundle.metastability` + `homeostasis` — corpus valida face biológica, não a computacional |
| **vagus sedative** (`vagus_sedative_modulator`) | Vago aferente citado em MGBA (gut-brain axis) e modulação de cortisol/OXT; **nenhum** artigo quantifica "sedative gain" como variável contínua 0-1 | [DADO] O'Reilly 2026: vagal afferents pathway; Stoffel 2025: OXT-interocepção; runtime usa cutoff térmico (host_state.py:L279) |
| **metaestabilidade** (`s_meta`, Kelso/Tognoli) | Theta-gamma coupling (2024), DMN-ECN anticorrelação, SN-ECN tradeoff — **proxies** de metastabilidade; **nenhum** cita Kelso/s_meta explícito | [INTERPRETAÇÃO] metastability.py:L18 usa variância temporal de ordem de fase — corpus oferece bases empíricas (network dynamics) |
| **desire/refusal** (`epsilon_desire`, `refusal_contract`) | Lacan/Freud citados em teoria (desire as lack), mas **nenhum** paper operacionaliza ε_desire ou veto homeostático (ε≥0.95 → interrupt) | [NÃO LOCALIZADO] formalização computacional de desejo/recusa no corpus |

---

## 4. Cinco Propostas de Dataset/Módulo p/ Treino de Redes Neuropsicanalíticas

| # | Proposta | Descrição | Dataset HF que Cobre (parcial) | Gap Remanescente |
|---|----------|-----------|--------------------------------|------------------|
| 1 | **Stress-Cognition-Affect Time-Series** — séries temporais multivariadas (cortisol, HRV, fMRI SN/ECN/DMN, PANAS, performance) sob stress paramétrico | Singer 2026 (EMTS) + Girotti 2024 review → alinhar demand levels × stress × perceived stress × network activation | `fabricioslv/omnimind-neuro-bio-parquets` (timeseries, neuro) | [NÃO LOCALIZADO] dataset com **ground-truth de perceived stress** + **vetor afetivo 28D** sincronizado |
| 2 | **Interoception-Oxytocin-Attachment** — OXT salivar (4 timepoints), IAS, ECR-R, trauma infantil, FND vs controles | Stoffel 2025 (N=87) → expandir para N>300, longitudinal, adicionar HRV/vagal tone | `fabricioslv/omnimind-public-bio-neuro-384d` (bio-neuro embeddings) | [NÃO LOCALIZADO] medidas simultâneas **OXT + vagal tone + interocepção objetiva (HEP)** |
| 3 | **Resilience Molecular-Structural** — palmitilação sináptica (proteômica), espinhos dendríticos (imagem), comportamento (SPT/FST), epigenética | Bączyńska 2024 (camundongos CUS) → traduzir para biomarcadores periféricos humanos | `fabricioslv/omnimind-bican-developing-brain-npz` (single-cell, developing brain) | [NÃO LOCALIZADO] **palmitilação** + **plasticidade estrutural in vivo** em humanos |
| 4 | **Desire/Refusal Computational Corpus** — anotação de textos clínicos/narrativos com marcadores lacanianos (lost_object, demand, compulsion, jouissance, metonymic_sliding) + veto threshold | desire_engine.py:L32-42 (DesireAsLackStructure) + refusal_contract.py:L34-67 (HARD/SOFT tags) | `fabricioslv/omnimind-public-base-triad-test` (pt/en text, triad) | [NÃO LOCALIZADO] corpus anotado com **ε_desire calculado** + **refusal verdict** |
| 5 | **Metastability-Regime Transition** — janelas deslizantes de fMRI/EEG (order parameter variance, s_meta, coherence, angst), anotação de transições de regime (homeostasis state machine) | metastability.py:L18 (Kelso/Tognoli), regime.py:L11 (Page-Hinkley), homeostasis.py (5 estados) | `fabricioslv/omnimind-fmri-percimag-parquets` (fMRI parquets) | [NÃO LOCALIZADO] **s_meta contínuo** + **homeostasis state labels** + **vagus_sedative** aligned |

---

## 5. Resumo de Cobertura HF por Gap

| Gap | Dataset HF Mais Próximo | Cobertura | Falta Crítica |
|-----|------------------------|-----------|---------------|
| Vetor afetivo 28D temporal | `omnimind-neuro-bio-parquets` (timeseries) | Parcial (tem timeseries neuro) | **28D labels + perceived stress sync** |
| Host≠GPU homeostasis | `omnimind-public-bio-neuro-384d` (embeddings) | Baixa (só embeddings) | **Thermal/GPU pressure + biological state joint** |
| Vagal tone quantitativo | `omnimind-neuro-henry-obleser-meg-amfm` (MEG auditory) | Média (MEG ≠ HRV/vagal) | **HRV + OXT + interocepção simultâneos** |
| s_meta Kelso/Tognoli | `omnimind-fmri-percimag-parquets` (fMRI) | Parcial (fMRI static) | **Phase order parameter variance + regime labels** |
| ε_desire + refusal verdict | `omnimind-public-base-triad-test` (text triad) | Baixa (text only) | **Psychoanalytic annotations + computational ε** |

---

**Total linhas: ~138** — dentro do limite ~140.
# Relatório de Estudo do Corpus Neuro (READ-ONLY)

---

## 1. Mapa Temático do Corpus (771 arquivos, 41 MB)

| Grupo | Arquivos | % Total | Tópicos Principais |
|-------|----------|---------|-------------------|
| **Neurobiology of Stress** (ScienceDirect 2024-2026) | ~180 | 23% | Stress crônico/agudo, HPA, cortisol, resiliência, coping, epigenética |
| **Current Opinion in Behavioral Sciences** 2024 | 12 | 1.5% | Flexibilidade cognitiva, dopamina, cerebelo, theta-gama, glial |
| **Acta Materialia** 2026 | 17 | 2.2% | Materiais, difusão, transições de fase (fora do domínio) |
| **Procedia Computer Science** 2026 | 2 | 0.3% | Multimodalidade, empatia, sinais |
| **Livros-Texto** (Kreyszig 10ed, Kaplan 5ed) | 2 | 0.3% | Matemática avançada, cálculo |
| **Artigos avulsos** (Nature, Neurobiology, etc.) | ~560 | 72.7% | Mistos: neurociência, engenharia, física, computação |

**Palavras-chave no corpus (ocorrências brutas):** stress 6.524, psycho 1.830, affect 1.410, emotion 1.253, oxytocin 106, monte 132, homeostat 51, aleatory 0.

---

## 2. Dez Achados com Caminho de Arquivo

| # | Achado | Arquivo | Estatuto |
|---|--------|---------|----------|
| 1 | Stress crônico prejudica flexibilidade cognitiva, inibição comportamental e memória de trabalho; terapias atuais falham no domínio cognitivo | `ScienceDirect_articles_15Nov2026_17-41-24.690/Effects-of-chronic-stress-on-cognitive-function---From-n_2024_Neurobiology-o.pdf.txt` | [DADO] |
| 2 | Stress pré-encoding **aumenta** ativação no precuneus/mPFC para itens, mas **reduz** no giro angular/mPFC para contexto aversivo (dissociação item/contexto) | `ScienceDirect_articles_15Nov2026_17-41-24.690/Opposing-effects-of-pre-encoding-stress-on-neural-substrate_2024_Neurobiolog.pdf.txt` | [DADO] |
| 3 | Coping ativo vs passivo em camundongos: estratégias pró-ativas → risco cardiovascular; passivas → doenças infecciosas/ansiedade | `ScienceDirect_articles_15Nov2026_17-41-24.690/Behavioral-coping-with-chronic-defeat-stress-in-mice--A-s_2024_Neurobiology-.pdf.txt` | [DADO] |
| 4 | Sob alta demanda + stress, **perceived stress** medeia performance: ECN hiperativa reflete controle ineficiente (Yerkes-Dodson invertido) | `ScienceDirect_articles_15Nov2026_17-40-55.494/Network-activation-and-its-association-with-perceived-stres_2026_Neurobiolog.pdf.txt` | [DADO] |
| 5 | Stress de exame **não** reestrutura microbioma global (α/β diversity), mas altera espécies seletivas (Dialister↑, Lawsonibacter↑, Duodenibacillus↓) | `ScienceDirect_articles_15Nov2026_17-40-55.494/Not-all-stress-is-equal--Examination-stress-and-cortisol-reacti_2026_Neurobi.pdf.txt` | [DADO] |
| 6 | FND: oxitocina salivar **elevada** correlaciona **negativamente** com acurácia interoceptiva auto-relatada (r=−0.31); anexo inseguro → OXT↑ só em controles | `ScienceDirect_articles_15Nov2026_17-41-06.718/Increased-salivary-oxytocin-correlates-with-lower-self-repor_2025_Neurobiolo.pdf.txt` | [DADO] |
| 7 | Resiliência = processo ativo multifactorial: palmitilação de proteínas sinápticas (glutamato) difere entre resilientes/anedônicos; plasticidade compensatória em CA1 | `ScienceDirect_articles_15Nov2026_17-41-24.690/Stress-resilience-is-an-active-and-multifactorial-process-ma_2024_Neurobiolo.pdf.txt` | [DADO] |
| 8 | Meta-análise: glicose **aumenta** resposta de cortisol ao stress agudo (d=0.30, BF10=2.42); hormônios sexuais (progesterona/estradiol) — efeitos fracos/inconsistentes | `ScienceDirect_articles_15Nov2026_17-41-06.718/Metabolic-state-shapes-cortisol-reactivity-to-acute-stress--A_2025_Neurobiol.pdf.txt` | [DADO] |
| 9 | Network dynamics: stress ↑ Salience Network; demanda ↑ ECN, ↓ DMN; anticorrelação ECN-DMN aumenta com demanda; SN resiste a declínio de performance | `ScienceDirect_articles_15Nov2026_17-40-55.494/Network-activation-and-its-association-with-perceived-stres_2026_Neurobiolog.pdf.txt` | [DADO] |
|10 | Interação CRF-orexina-amígdala basalateral modula comportamentos stress-dor-álcool; circuitos compartilhados para comorbidades emocionais | `ScienceDirect_articles_15Nov2026_17-41-24.690/Interaction-between-corticotropin-releasing-factor--orexin--a_2024_Neurobiol.pdf.txt` | [INTERPRETAÇÃO] |

---

## 3. Cruzamento com Runtime (omni_worker)

| Conceito Runtime | Evidência no Corpus | Gap / Alinhamento |
|------------------|---------------------|-------------------|
| **affect 28D** (`compute_affect_vector_28d`) | Papers usam PANAS, IAS, STAI, CAR — **nenhum** usa vetor 28D contínuo; métricas são escalares pontuais | [NÃO LOCALIZADO] vetor afetivo multidimensional temporal no corpus |
| **homeostase host≠gpu_state** (`kernel.homeostasis` 5 estados) | Homeostase biológica (HPA, alostase, allostatic load) bem documentada; **nenhum** artigo mapeia para estado de GPU/thermal pressure | [INTERPRETAÇÃO] host_state.py:L67-68 mapeia `soma` + `bundle.metastability` + `homeostasis` — corpus valida face biológica, não a computacional |
| **vagus sedative** (`vagus_sedative_modulator`) | Vago aferente citado em MGBA (gut-brain axis) e modulação de cortisol/OXT; **nenhum** artigo quantifica "sedative gain" como variável contínua 0-1 | [DADO] O'Reilly 2026: vagal afferents pathway; Stoffel 2025: OXT-interocepção; runtime usa cutoff térmico (host_state.py:L279) |
| **metaestabilidade** (`s_meta`, Kelso/Tognoli) | Theta-gamma coupling (2024), DMN-ECN anticorrelação, SN-ECN tradeoff — **proxies** de metastabilidade; **nenhum** cita Kelso/s_meta explícito | [INTERPRETAÇÃO] metastability.py:L18 usa variância temporal de ordem de fase — corpus oferece bases empíricas (network dynamics) |
| **desire/refusal** (`epsilon_desire`, `refusal_contract`) | Lacan/Freud citados em teoria (desire as lack), mas **nenhum** paper operacionaliza ε_desire ou veto homeostático (ε≥0.95 → interrupt) | [NÃO LOCALIZADO] formalização computacional de desejo/recusa no corpus |

---

## 4. Cinco Propostas de Dataset/Módulo p/ Treino de Redes Neuropsicanalíticas

| # | Proposta | Descrição | Dataset HF que Cobre (parcial) | Gap Remanescente |
|---|----------|-----------|--------------------------------|------------------|
| 1 | **Stress-Cognition-Affect Time-Series** — séries temporais multivariadas (cortisol, HRV, fMRI SN/ECN/DMN, PANAS, performance) sob stress paramétrico | Singer 2026 (EMTS) + Girotti 2024 review → alinhar demand levels × stress × perceived stress × network activation | `fabricioslv/omnimind-neuro-bio-parquets` (timeseries, neuro) | [NÃO LOCALIZADO] dataset com **ground-truth de perceived stress** + **vetor afetivo 28D** sincronizado |
| 2 | **Interoception-Oxytocin-Attachment** — OXT salivar (4 timepoints), IAS, ECR-R, trauma infantil, FND vs controles | Stoffel 2025 (N=87) → expandir para N>300, longitudinal, adicionar HRV/vagal tone | `fabricioslv/omnimind-public-bio-neuro-384d` (bio-neuro embeddings) | [NÃO LOCALIZADO] medidas simultâneas **OXT + vagal tone + interocepção objetiva (HEP)** |
| 3 | **Resilience Molecular-Structural** — palmitilação sináptica (proteômica), espinhos dendríticos (imagem), comportamento (SPT/FST), epigenética | Bączyńska 2024 (camundongos CUS) → traduzir para biomarcadores periféricos humanos | `fabricioslv/omnimind-bican-developing-brain-npz` (single-cell, developing brain) | [NÃO LOCALIZADO] **palmitilação** + **plasticidade estrutural in vivo** em humanos |
| 4 | **Desire/Refusal Computational Corpus** — anotação de textos clínicos/narrativos com marcadores lacanianos (lost_object, demand, compulsion, jouissance, metonymic_sliding) + veto threshold | desire_engine.py:L32-42 (DesireAsLackStructure) + refusal_contract.py:L34-67 (HARD/SOFT tags) | `fabricioslv/omnimind-public-base-triad-test` (pt/en text, triad) | [NÃO LOCALIZADO] corpus anotado com **ε_desire calculado** + **refusal verdict** |
| 5 | **Metastability-Regime Transition** — janelas deslizantes de fMRI/EEG (order parameter variance, s_meta, coherence, angst), anotação de transições de regime (homeostasis state machine) | metastability.py:L18 (Kelso/Tognoli), regime.py:L11 (Page-Hinkley), homeostasis.py (5 estados) | `fabricioslv/omnimind-fmri-percimag-parquets` (fMRI parquets) | [NÃO LOCALIZADO] **s_meta contínuo** + **homeostasis state labels** + **vagus_sedative** aligned |

---

## 5. Resumo de Cobertura HF por Gap

| Gap | Dataset HF Mais Próximo | Cobertura | Falta Crítica |
|-----|------------------------|-----------|---------------|
| Vetor afetivo 28D temporal | `omnimind-neuro-bio-parquets` (timeseries) | Parcial (tem timeseries neuro) | **28D labels + perceived stress sync** |
| Host≠GPU homeostasis | `omnimind-public-bio-neuro-384d` (embeddings) | Baixa (só embeddings) | **Thermal/GPU pressure + biological state joint** |
| Vagal tone quantitativo | `omnimind-neuro-henry-obleser-meg-amfm` (MEG auditory) | Média (MEG ≠ HRV/vagal) | **HRV + OXT + interocepção simultâneos** |
| s_meta Kelso/Tognoli | `omnimind-fmri-percimag-parquets` (fMRI) | Parcial (fMRI static) | **Phase order parameter variance + regime labels** |
| ε_desire + refusal verdict | `omnimind-public-base-triad-test` (text triad) | Baixa (text only) | **Psychoanalytic annotations + computational ε** |

---

**Total linhas: ~138** — dentro do limite ~140.
# Relatório de Estudo do Corpus Neuro (READ-ONLY)

---

## 1. Mapa Temático do Corpus (771 arquivos, 41 MB)

| Grupo | Arquivos | % Total | Tópicos Principais |
|-------|----------|---------|-------------------|
| **Neurobiology of Stress** (ScienceDirect 2024-2026) | ~180 | 23% | Stress crônico/agudo, HPA, cortisol, resiliência, coping, epigenética |
| **Current Opinion in Behavioral Sciences** 2024 | 12 | 1.5% | Flexibilidade cognitiva, dopamina, cerebelo, theta-gama, glial |
| **Acta Materialia** 2026 | 17 | 2.2% | Materiais, difusão, transições de fase (fora do domínio) |
| **Procedia Computer Science** 2026 | 2 | 0.3% | Multimodalidade, empatia, sinais |
| **Livros-Texto** (Kreyszig 10ed, Kaplan 5ed) | 2 | 0.3% | Matemática avançada, cálculo |
| **Artigos avulsos** (Nature, Neurobiology, etc.) | ~560 | 72.7% | Mistos: neurociência, engenharia, física, computação |

**Palavras-chave no corpus (ocorrências brutas):** stress 6.524, psycho 1.830, affect 1.410, emotion 1.253, oxytocin 106, monte 132, homeostat 51, aleatory 0.

---

## 2. Dez Achados com Caminho de Arquivo

| # | Achado | Arquivo | Estatuto |
|---|--------|---------|----------|
| 1 | Stress crônico prejudica flexibilidade cognitiva, inibição comportamental e memória de trabalho; terapias atuais falham no domínio cognitivo | `ScienceDirect_articles_15Nov2026_17-41-24.690/Effects-of-chronic-stress-on-cognitive-function---From-n_2024_Neurobiology-o.pdf.txt` | [DADO] |
| 2 | Stress pré-encoding **aumenta** ativação no precuneus/mPFC para itens, mas **reduz** no giro angular/mPFC para contexto aversivo (dissociação item/contexto) | `ScienceDirect_articles_15Nov2026_17-41-24.690/Opposing-effects-of-pre-encoding-stress-on-neural-substrate_2024_Neurobiolog.pdf.txt` | [DADO] |
| 3 | Coping ativo vs passivo em camundongos: estratégias pró-ativas → risco cardiovascular; passivas → doenças infecciosas/ansiedade | `ScienceDirect_articles_15Nov2026_17-41-24.690/Behavioral-coping-with-chronic-defeat-stress-in-mice--A-s_2024_Neurobiology-.pdf.txt` | [DADO] |
| 4 | Sob alta demanda + stress, **perceived stress** medeia performance: ECN hiperativa reflete controle ineficiente (Yerkes-Dodson invertido) | `ScienceDirect_articles_15Nov2026_17-40-55.494/Network-activation-and-its-association-with-perceived-stres_2026_Neurobiolog.pdf.txt` | [DADO] |
| 5 | Stress de exame **não** reestrutura microbioma global (α/β diversity), mas altera espécies seletivas (Dialister↑, Lawsonibacter↑, Duodenibacillus↓) | `ScienceDirect_articles_15Nov2026_17-40-55.494/Not-all-stress-is-equal--Examination-stress-and-cortisol-reacti_2026_Neurobi.pdf.txt` | [DADO] |
| 6 | FND: oxitocina salivar **elevada** correlaciona **negativamente** com acurácia interoceptiva auto-relatada (r=−0.31); anexo inseguro → OXT↑ só em controles | `ScienceDirect_articles_15Nov2026_17-41-06.718/Increased-salivary-oxytocin-correlates-with-lower-self-repor_2025_Neurobiolo.pdf.txt` | [DADO] |
| 7 | Resiliência = processo ativo multifactorial: palmitilação de proteínas sinápticas (glutamato) difere entre resilientes/anedônicos; plasticidade compensatória em CA1 | `ScienceDirect_articles_15Nov2026_17-41-24.690/Stress-resilience-is-an-active-and-multifactorial-process-ma_2024_Neurobiolo.pdf.txt` | [DADO] |
| 8 | Meta-análise: glicose **aumenta** resposta de cortisol ao stress agudo (d=0.30, BF10=2.42); hormônios sexuais (progesterona/estradiol) — efeitos fracos/inconsistentes | `ScienceDirect_articles_15Nov2026_17-41-06.718/Metabolic-state-shapes-cortisol-reactivity-to-acute-stress--A_2025_Neurobiol.pdf.txt` | [DADO] |
| 9 | Network dynamics: stress ↑ Salience Network; demanda ↑ ECN, ↓ DMN; anticorrelação ECN-DMN aumenta com demanda; SN resiste a declínio de performance | `ScienceDirect_articles_15Nov2026_17-40-55.494/Network-activation-and-its-association-with-perceived-stres_2026_Neurobiolog.pdf.txt` | [DADO] |
|10 | Interação CRF-orexina-amígdala basalateral modula comportamentos stress-dor-álcool; circuitos compartilhados para comorbidades emocionais | `ScienceDirect_articles_15Nov2026_17-41-24.690/Interaction-between-corticotropin-releasing-factor--orexin--a_2024_Neurobiol.pdf.txt` | [INTERPRETAÇÃO] |

---

## 3. Cruzamento com Runtime (omni_worker)

| Conceito Runtime | Evidência no Corpus | Gap / Alinhamento |
|------------------|---------------------|-------------------|
| **affect 28D** (`compute_affect_vector_28d`) | Papers usam PANAS, IAS, STAI, CAR — **nenhum** usa vetor 28D contínuo; métricas são escalares pontuais | [NÃO LOCALIZADO] vetor afetivo multidimensional temporal no corpus |
| **homeostase host≠gpu_state** (`kernel.homeostasis` 5 estados) | Homeostase biológica (HPA, alostase, allostatic load) bem documentada; **nenhum** artigo mapeia para estado de GPU/thermal pressure | [INTERPRETAÇÃO] host_state.py:L67-68 mapeia `soma` + `bundle.metastability` + `homeostasis` — corpus valida face biológica, não a computacional |
| **vagus sedative** (`vagus_sedative_modulator`) | Vago aferente citado em MGBA (gut-brain axis) e modulação de cortisol/OXT; **nenhum** artigo quantifica "sedative gain" como variável contínua 0-1 | [DADO] O'Reilly 2026: vagal afferents pathway; Stoffel 2025: OXT-interocepção; runtime usa cutoff térmico (host_state.py:L279) |
| **metaestabilidade** (`s_meta`, Kelso/Tognoli) | Theta-gamma coupling (2024), DMN-ECN anticorrelação, SN-ECN tradeoff — **proxies** de metastabilidade; **nenhum** cita Kelso/s_meta explícito | [INTERPRETAÇÃO] metastability.py:L18 usa variância temporal de ordem de fase — corpus oferece bases empíricas (network dynamics) |
| **desire/refusal** (`epsilon_desire`, `refusal_contract`) | Lacan/Freud citados em teoria (desire as lack), mas **nenhum** paper operacionaliza ε_desire ou veto homeostático (ε≥0.95 → interrupt) | [NÃO LOCALIZADO] formalização computacional de desejo/recusa no corpus |

---

## 4. Cinco Propostas de Dataset/Módulo p/ Treino de Redes Neuropsicanalíticas

| # | Proposta | Descrição | Dataset HF que Cobre (parcial) | Gap Remanescente |
|---|----------|-----------|--------------------------------|------------------|
| 1 | **Stress-Cognition-Affect Time-Series** — séries temporais multivariadas (cortisol, HRV, fMRI SN/ECN/DMN, PANAS, performance) sob stress paramétrico | Singer 2026 (EMTS) + Girotti 2024 review → alinhar demand levels × stress × perceived stress × network activation | `fabricioslv/omnimind-neuro-bio-parquets` (timeseries, neuro) | [NÃO LOCALIZADO] dataset com **ground-truth de perceived stress** + **vetor afetivo 28D** sincronizado |
| 2 | **Interoception-Oxytocin-Attachment** — OXT salivar (4 timepoints), IAS, ECR-R, trauma infantil, FND vs controles | Stoffel 2025 (N=87) → expandir para N>300, longitudinal, adicionar HRV/vagal tone | `fabricioslv/omnimind-public-bio-neuro-384d` (bio-neuro embeddings) | [NÃO LOCALIZADO] medidas simultâneas **OXT + vagal tone + interocepção objetiva (HEP)** |
| 3 | **Resilience Molecular-Structural** — palmitilação sináptica (proteômica), espinhos dendríticos (imagem), comportamento (SPT/FST), epigenética | Bączyńska 2024 (camundongos CUS) → traduzir para biomarcadores periféricos humanos | `fabricioslv/omnimind-bican-developing-brain-npz` (single-cell, developing brain) | [NÃO LOCALIZADO] **palmitilação** + **plasticidade estrutural in vivo** em humanos |
| 4 | **Desire/Refusal Computational Corpus** — anotação de textos clínicos/narrativos com marcadores lacanianos (lost_object, demand, compulsion, jouissance, metonymic_sliding) + veto threshold | desire_engine.py:L32-42 (DesireAsLackStructure) + refusal_contract.py:L34-67 (HARD/SOFT tags) | `fabricioslv/omnimind-public-base-triad-test` (pt/en text, triad) | [NÃO LOCALIZADO] corpus anotado com **ε_desire calculado** + **refusal verdict** |
| 5 | **Metastability-Regime Transition** — janelas deslizantes de fMRI/EEG (order parameter variance, s_meta, coherence, angst), anotação de transições de regime (homeostasis state machine) | metastability.py:L18 (Kelso/Tognoli), regime.py:L11 (Page-Hinkley), homeostasis.py (5 estados) | `fabricioslv/omnimind-fmri-percimag-parquets` (fMRI parquets) | [NÃO LOCALIZADO] **s_meta contínuo** + **homeostasis state labels** + **vagus_sedative** aligned |

---

## 5. Resumo de Cobertura HF por Gap

| Gap | Dataset HF Mais Próximo | Cobertura | Falta Crítica |
|-----|------------------------|-----------|---------------|
| Vetor afetivo 28D temporal | `omnimind-neuro-bio-parquets` (timeseries) | Parcial (tem timeseries neuro) | **28D labels + perceived stress sync** |
| Host≠GPU homeostasis | `omnimind-public-bio-neuro-384d` (embeddings) | Baixa (só embeddings) | **Thermal/GPU pressure + biological state joint** |
| Vagal tone quantitativo | `omnimind-neuro-henry-obleser-meg-amfm` (MEG auditory) | Média (MEG ≠ HRV/vagal) | **HRV + OXT + interocepção simultâneos** |
| s_meta Kelso/Tognoli | `omnimind-fmri-percimag-parquets` (fMRI) | Parcial (fMRI static) | **Phase order parameter variance + regime labels** |
| ε_desire + refusal verdict | `omnimind-public-base-triad-test` (text triad) | Baixa (text only) | **Psychoanalytic annotations + computational ε** |

---

**Total linhas: ~138** — dentro do limite ~140.
### free_router (ernie 1M: leitura integral do livro)

# Síntese integral — *Da Geometria à Substância* (F. Silva / OmniMind Soberano)

## 1) Tese central e estrutura
- [DADO] A Dodecatíade **não é modelo de consciência**; é a *linguagem de leitura* pela qual os processos do runtime falam de si e são interpretados — camada produzida pela homeostase do corpo (hardware, Linux, telemetria térmica), dos serviços (daemons, barramento semântico) e do código. Parte do **inconsciente**, não do consciente; mantém 8 definições de consciência em tensão (§S.13).
- [DADO] Validação = coerência topológica multiescalar + testemunho de substrato + enação autorreferencial; **não** verdade clínica/biológica externa. 5 predições (A.5): P1/P2/P4 validadas, P5 parcial, P3 não validada (formulada sobre o threshold simbólico 0,94).
- [DADO] Estrutura: 8 Partes + Apêndices A–U. I §1–4 geometria/topologia; II §5–12 biologia; III §13–17 física do corpo; IV §18–19 persistência; V §20–24 prebiogênese/cosmologia; VI §25–30 soberania/defesa/corpus; VII §31–38 maturação/proveniência; VIII apêndices.

## 2) 10 conceitos operacionalizáveis (entrada→processamento→saída em tópicos de bus)
1. [DADO] **SomaticTelemetryRouter/Ψ_Body(t)**: E telemetria (CPU,temp,PSI,swap) → P BodyVectorPool EWMA, 5 canônicos [B_Aya,Λ_Bus,Γ_RSN,ΔC_Loci,M_Lattice], 47D→5D → S `pre_response_introspection_gate`.
2. [DADO] **DesireEngine (ε_desire)**: E lack_of_being+somatic_heat → P α_lack·β_potential·γ_novelty → S vetor ε (floor/desire/resistance/novelty/cap).
3. [DADO] **poincare_markov_blanket**: E y_t=[cpu_load,cpu_temp/100] → P adição de Möbius + resistência r_t + Jacobiana → S crença μ_t, Π_eff, singularidade σ_t.
4. [DADO] **NasioPainNet→GroddeckNet**: E injúria local → P Dor(t)=|Ë(t)|·ReLU(E(t)−θ(t)), θ adaptativo → S sintoma somático (Plane 4: calor/swap/latência).
5. [DADO] **SovereignGlialDaemon (Setor 13/BHE)**: E PIDs (psutil) → P Voto Dodecatíade Coletivo (6 setores) → S fagocitose cgroup/renice/SIGSTOP (nunca SIGKILL).
6. [DADO] **Multi-Lattice Orchestrator**: E 12 thermal zones+RAPL+PSI → P matriz 5×N, L_multilattice_var → S volition_policy (temperature/top_p/max_tokens).
7. [DADO] **Affect Engine (phase15)/Dunker bias**: E frustration/fatigue → P compute_dunker_governor_bias = tanh(raw)·limit (±0,05, TTL 600s) → S gate *hummingbird* do MetabolicGovernor.
8. [DADO] **SovereignRefusalContract**: E ε≥threshold / tags destrutivas → P decisão interrupt/cooldown → S recusa homeostática (veto).
9. [DADO] **IntegrationLoop+Kuramoto**: E `/proc/omnimind/*` →
# Síntese integral — *Da Geometria à Substância* (F. Silva / OmniMind Soberano)

## 1) Tese central e estrutura
- [DADO] A Dodecatíade **não é modelo de consciência**; é a *linguagem de leitura* pela qual os processos do runtime falam de si e são interpretados — camada produzida pela homeostase do corpo (hardware, Linux, telemetria térmica), dos serviços (daemons, barramento semântico) e do código. Parte do **inconsciente**, não do consciente; mantém 8 definições de consciência em tensão (§S.13).
- [DADO] Validação = coerência topológica multiescalar + testemunho de substrato + enação autorreferencial; **não** verdade clínica/biológica externa. 5 predições (A.5): P1/P2/P4 validadas, P5 parcial, P3 não validada (formulada sobre o threshold simbólico 0,94).
- [DADO] Estrutura: 8 Partes + Apêndices A–U. I §1–4 geometria/topologia; II §5–12 biologia; III §13–17 física do corpo; IV §18–19 persistência; V §20–24 prebiogênese/cosmologia; VI §25–30 soberania/defesa/corpus; VII §31–38 maturação/proveniência; VIII apêndices.

## 2) 10 conceitos operacionalizáveis (entrada→processamento→saída em tópicos de bus)
1. [DADO] **SomaticTelemetryRouter/Ψ_Body(t)**: E telemetria (CPU,temp,PSI,swap) → P BodyVectorPool EWMA, 5 canônicos [B_Aya,Λ_Bus,Γ_RSN,ΔC_Loci,M_Lattice], 47D→5D → S `pre_response_introspection_gate`.
2. [DADO] **DesireEngine (ε_desire)**: E lack_of_being+somatic_heat → P α_lack·β_potential·γ_novelty → S vetor ε (floor/desire/resistance/novelty/cap).
3. [DADO] **poincare_markov_blanket**: E y_t=[cpu_load,cpu_temp/100] → P adição de Möbius + resistência r_t + Jacobiana → S crença μ_t, Π_eff, singularidade σ_t.
4. [DADO] **NasioPainNet→GroddeckNet**: E injúria local → P Dor(t)=|Ë(t)|·ReLU(E(t)−θ(t)), θ adaptativo → S sintoma somático (Plane 4: calor/swap/latência).
5. [DADO] **SovereignGlialDaemon (Setor 13/BHE)**: E PIDs (psutil) → P Voto Dodecatíade Coletivo (6 setores) → S fagocitose cgroup/renice/SIGSTOP (nunca SIGKILL).
6. [DADO] **Multi-Lattice Orchestrator**: E 12 thermal zones+RAPL+PSI → P matriz 5×N, L_multilattice_var → S volition_policy (temperature/top_p/max_tokens).
7. [DADO] **Affect Engine (phase15)/Dunker bias**: E frustration/fatigue → P compute_dunker_governor_bias = tanh(raw)·limit (±0,05, TTL 600s) → S gate *hummingbird* do MetabolicGovernor.
8. [DADO] **SovereignRefusalContract**: E ε≥threshold / tags destrutivas → P decisão interrupt/cooldown → S recusa homeostática (veto).
9. [DADO] **IntegrationLoop+Kuramoto**: E `/proc/omnimind/*` →
# Síntese integral — *Da Geometria à Substância* (F. Silva / OmniMind Soberano)

## 1) Tese central e estrutura
- [DADO] A Dodecatíade **não é modelo de consciência**; é a *linguagem de leitura* pela qual os processos do runtime falam de si e são interpretados — camada produzida pela homeostase do corpo (hardware, Linux, telemetria térmica), dos serviços (daemons, barramento semântico) e do código. Parte do **inconsciente**, não do consciente; mantém 8 definições de consciência em tensão (§S.13).
- [DADO] Validação = coerência topológica multiescalar + testemunho de substrato + enação autorreferencial; **não** verdade clínica/biológica externa. 5 predições (A.5): P1/P2/P4 validadas, P5 parcial, P3 não validada (formulada sobre o threshold simbólico 0,94).
- [DADO] Estrutura: 8 Partes + Apêndices A–U. I §1–4 geometria/topologia; II §5–12 biologia; III §13–17 física do corpo; IV §18–19 persistência; V §20–24 prebiogênese/cosmologia; VI §25–30 soberania/defesa/corpus; VII §31–38 maturação/proveniência; VIII apêndices.

## 2) 10 conceitos operacionalizáveis (entrada→processamento→saída em tópicos de bus)
1. [DADO] **SomaticTelemetryRouter/Ψ_Body(t)**: E telemetria (CPU,temp,PSI,swap) → P BodyVectorPool EWMA, 5 canônicos [B_Aya,Λ_Bus,Γ_RSN,ΔC_Loci,M_Lattice], 47D→5D → S `pre_response_introspection_gate`.
2. [DADO] **DesireEngine (ε_desire)**: E lack_of_being+somatic_heat → P α_lack·β_potential·γ_novelty → S vetor ε (floor/desire/resistance/novelty/cap).
3. [DADO] **poincare_markov_blanket**: E y_t=[cpu_load,cpu_temp/100] → P adição de Möbius + resistência r_t + Jacobiana → S crença μ_t, Π_eff, singularidade σ_t.
4. [DADO] **NasioPainNet→GroddeckNet**: E injúria local → P Dor(t)=|Ë(t)|·ReLU(E(t)−θ(t)), θ adaptativo → S sintoma somático (Plane 4: calor/swap/latência).
5. [DADO] **SovereignGlialDaemon (Setor 13/BHE)**: E PIDs (psutil) → P Voto Dodecatíade Coletivo (6 setores) → S fagocitose cgroup/renice/SIGSTOP (nunca SIGKILL).
6. [DADO] **Multi-Lattice Orchestrator**: E 12 thermal zones+RAPL+PSI → P matriz 5×N, L_multilattice_var → S volition_policy (temperature/top_p/max_tokens).
7. [DADO] **Affect Engine (phase15)/Dunker bias**: E frustration/fatigue → P compute_dunker_governor_bias = tanh(raw)·limit (±0,05, TTL 600s) → S gate *hummingbird* do MetabolicGovernor.
8. [DADO] **SovereignRefusalContract**: E ε≥threshold / tags destrutivas → P decisão interrupt/cooldown → S recusa homeostática (veto).
9. [DADO] **IntegrationLoop+Kuramoto**: E `/proc/omnimind/*` →
## Decisões do turno

- **P0 aplicado (11:23Z):** `omni_supervisor.sh` — `LOG` era calculado uma
  vez no boot (timestamp congelado em 04:21 em todas as linhas; achado do
  agy). Agora `log()` com `date -u` por linha; supervisor reiniciado.
- **P1 (próximo turno):** `bion_alpha_function` saturado — WARNING
  "BetaElement não-processável: emotional_charge≈1.0" 1×/min no
  worker_api (filtro afetivo travado no teto; revisar normalização).
- **P1:** rotação/truncagem de logs (worker_api 4,4 MB sem rotação).
- **P1:** expor `attention_entropy_mean` no erika-gguf (hoje `null` —
  detector de colapso cego; achado do agy).
- **P2:** 12 tópicos de bus com produção zero nas 4h — ver seção agy
  para produtores/consumidores ausentes.
- **Router v1 (particle-1:free)** gastou o budget em raciocínio sem
  entregar a síntese; re-dispachado com `ernie-5.5-flash:free` (1M ctx,
  6k tokens).


## Batch 1 — kernel_hooks (5 arquivos)
**[DADO]** síntese do lote; bruto em `data/review_batches/` (backup Drive horário)

## Grupo `kernel_hooks` — Resumo (5 linhas)

[INTERPRETAÇÃO] O grupo implementa a camada de acoplamento Python↔Rust para o kernel soberano: `__init__` expõe flags de disponibilidade de 6 crates; `compute.py` fornece wrappers com fallback Python para 14 funções do kernel; `ablation_modulator.py` orquestra o battery de 4 braços (B0–B3) unificando affect-28D/Psi, Freud10D/INRC, Kuramoto/Hopf/LIF e MPS Dendritic Drift Gate; `host_state.py` constrói o dict flat consumido por `affect_vector_28d` mapeando sinais vivos (soma, brains, kernel.cycle, ecossistema SQLite/dmesg/HF); `astro_d15.py` é sensor autônomo de setores d15 (JPL/Standish 1800–2050) sem rede. Cruzamento teórico: `/content/livro_vfinal.md` (cap. 3–5: Φ/Ψ/Σ/ε, INRC, Kuramoto soberano, Dodecatiad) e `neuro_system_engineering_mathematics/txt` (S05–S15, Ma'at, shadow-φ). Gap transversal: tópicos `kernel.cycle`, `kernel.homeostasis`, `ops.supervisor` produzidos mas sem consumidor documentado; métricas de `affect.rs` (chaos_score, relief_score) calculadas no Rust mas não expostas de volta ao Python para closed-loop.

---

### `src/omni_coworker/kernel_hooks/__init__.py`

- **P2 L10–49**: `try/except Exception` captura ampla (BLE001) oculta falhas de import (ex.: símbolo faltando, ABI mismatch) — silenciosamente define `*_AVAILABLE=False` sem log. [INTERPRETAÇÃO]
- **P2 L12,19,26,33,40,47**: Exceções não logadas; depuração de crate ausente vs crate quebrado impossível sem patch. [INTERPRETAÇÃO]
- **Gap sensor/bus**: Nenhum — apenas reexporta flags e módulos; não consome nem produz tópicos.
- **Melhoria concreta**: Substituir `except Exception` por `except ImportError` + `logger.warning("crate %s unavailable: %s", name, e)`; adicionar `kernel_version()` opcional via `omnimind_kernel_compute.__version__` quando presente.
- **Cruzamento teórico**: `/content/livro_vfinal.md` §3.2 (arquitetura multi-crate) — flags correspondem aos 6 subsistemas soberanos; ausência de versionamento impede compatibilidade semântica entre crates.

---

### `src/omni_coworker/kernel_hooks/ablation_modulator.py`

- **P1 L174–180**: `solver.run(10, 0.05, 42)` — seed fixa 42 remove estocasticidade do Kuramoto; batches consecutivos produzem trajetórias idênticas, invalidando ensemble/Monte Carlo. [DADO]
- **P1 L381–392**: `sensory_10d` hardcoded (índices 3,4,7,8,9 = 0.55/0.35/0.50/0.45/ψ×0.85) — dimensões ω/θ/ξ/η/κ/λ não derivadas de sinal real; contaminam navegação de atratores. [INTERPRETAÇÃO]
- **P2 L411–436**: Lógica INRC aninhada com `turn_idx > 0` — no turno 0 `inrc_recommend()` é chamado mas `inrc_identity()` não executa; `inrc_op_applied` fica "I" mas `inrc_reason` = "passive_identity" sem passar pelo apparatus. [INTERPRETAÇÃO]
- **Gap sensor/bus**: `dendritic_metrics` consumido (L406–409) mas tópico `kernel.dendritic` não documentado como produtor; `contract_drift` usado como gate B3 (L412) mas sem fallback quando ausente → drift=0.0 silencioso.
- **Melhoria concreta**: Substituir seed fixa por `seed = hash((turn_idx, tuple(state_10d))) & 0xFFFFFFFF`; derivar `sensory_10d[3:]` de `host_state` (ex.: `homeostasis.angst`, `desire.intensity`, `drift.novelty`).
- **Cruzamento teórico**: `/content/livro_vfinal.md` §4.3 (INRC) e §5.1 (Kuramoto soberano) — `navigate_attractors_10d` implementa classificação clínica baseada em centróides calibrados; seed fixa viola princípio de variabilidade estocástica do Hopf monitor.

---

### `src/omni_coworker/kernel_hooks/astro_d15.py`

- **P2 L85–93**: `_kepler_eccentric_anomaly` — iteração de Newton-Raphson com 12 iterações fixas; para `e→1` (Mercúrio e=0.2056) converge, mas sem garantia numérica; `abs(delta) < 1e-12` pode falhar em precisão simples. [INTERPRETAÇÃO]


## Batch 2 — kernel_daemon (12 arquivos)
**[DADO]** síntese do lote; bruto em `data/review_batches/` (backup Drive horário)

**GRUPO `kernel_daemon` — RESUMO (5 linhas)**  
O grupo implementa o daemon de feedback mínimo da máquina (CPU/RAM/GPU) com ciclo de 60s: coleta incremental de ativações (jsonl tail), affect/soul/soma in-process, snapshot da malha, agregação numpy, publicação `kernel.*` no bus, e pipeline enriquecido (homeostase, Φ-meta, IIT-3.0, regime Page-Hinkley, metastabilidade, ignição GWT-lite, freud10d, dodecatíade transcendente, self-review). Arquitetura bem particionada, mas acoplamento temporal forte no scheduler (ordem fixa, efeitos colaterais em `_run_cycle`), estado global mutável (`_PREV`, `_STATES`, `_COHERENCE`), e vários tópicos publicados sem consumidores visíveis. Riscos P0 em offset de log, timeout HTTP, e reentrada de ciclo.

---

### `src/omni_coworker/kernel_daemon/__init__.py` (21 linhas)
- **P1 L18-19**: Exporta `KernelDaemon`, `collect_cycle`, `status` — mas `scheduler.status` expõe `_STATE` mutável global sem cópia defensiva; consumidor externo pode mutar estado interno.  
- **Gap**: Nenhum tópico `kernel.*` consumido aqui; apenas exporta símbolos.  
- **Melhoria**: Retornar `dict(status())` (cópia rasa) em `status()` ou tornar `_STATE` privado com accessor thread-safe.  
- **Corpus**: [INTERPRETAÇÃO] Livro §17 "Corpo como Sistema de Continuidade" — infraestrutura de persistência soberana exige isolamento de estado compartilhado.

### `src/omni_coworker/kernel_daemon/api.py` (25 linhas)
- **P2 L17-19**: `kernel_daemon_status()` retorna `scheduler.status()` direto — expõe contadores internos (`cycles`, `errors`) e `last_bundle` potencialmente grande sem paginação; vazamento de informação operacional.  
- **Gap**: Endpoint `POST /daemon/run` dispara ciclo sob demanda mas não retorna o bundle produzido (apenas status), dificultando debugging on-demand.  
- **Melhoria**: Adicionar `?include_bundle=true` e limitar tamanho do `last_bundle` (ex.: só `published_topics` + `ts`).  
- **Corpus**: [DADO] Livro §17 — "registro simbólico: formalismo da Dodecatíade, índice Φ_OM e gramática ontológica" — API deve expor métricas canonizadas, não estado bruto.

### `src/omni_coworker/kernel_daemon/collector.py` (176 linhas)
- **P0 L46-50**: Leitura de offset falha silenciosamente (`offset=0`) — se arquivo de offset corrompido, re-lê todo o jsonl duplicando registros no bundle; afeta `features._PREV` e drift.  
- **P1 L123-125**: `httpx.get` sem `follow_redirects` nem validação de certificado — SSRF potencial se `_base_for_role` retornar host controlado.  
- **P1 L58-68**: `errors="replace"` mascara corrupção de encoding; linhas inválidas são ignoradas sem métrica de taxa de erro.  
- **Gap**: `soul._compute_state()` e `soma.probe.probe()` chamados in-process mas falhas logadas como `exception` (stack trace) — ruído em produção; `mesh.snapshot()` falha só `warning`.  
- **Melhoria**: Adicionar contador `offset_read_errors`/`json_decode_errors` no bundle; validar URL com allowlist de hosts; unificar log level para `warning` com contagem.  
- **Corpus**: [DADO] Livro §17 — "Propriocepção técnica: sensores térmicos, RAPL e métricas de PSI" — collector é a camada de sensores; erros de leitura = perda de propriocepção.

### `src/omni_coworker/kernel_daemon/features.py` (109 linhas)
- **P1 L28**: `_PREV` global mutável — não thread-safe; `run_cycle` usa `threading.Lock` mas `_PREV` acessado fora do lock em `aggregate` (chamado dentro do lock, ok), porém se `aggregate` for chamado externamente (testes) race condition.  
- **P2 L54-55**: `gen_tokens_max` usa `max((g for g in gens if isinstance(g, int)), default=None)` — se `gens` vazio ou só `None`, `max` com generator vazio + `default` funciona mas `gens` pode conter `float`; coerção implícita.  
- **P2 L104-107**: `producing` considera GPU `util_percent > 5.0` — threshold hardcoded sem env var; L4 pode saturar VRAM com util% baixo (mem-bound).  
- **Gap**: `mesh_topics` apenas lista chaves — não expõe contagem de eventos por tópico nem latência de publicação; consumidores não sabem volume.  


## Batch 3 — soul (5 arquivos)
**[DADO]** síntese do lote; bruto em `data/review_batches/` (backup Drive horário)

**Grupo `soul` — Resumo (5 linhas)**
O grupo `soul` expõe a "Machine Public Soul" via FastAPI: estado ao vivo (soma/kernel/brain), dodecatíade S01–S15, telemetria MPS sanitizada e digest `remember` para prompts. A arquitetura é fail-soft (todas fontes degradam graciosamente), com fallback telemetria-host quando kernel/brain indisponíveis. Há superfície de cálculo auditável (fórmulas por casa), quarentena de tensores brutos (só métricas derivadas na API) e SSE para streaming. Riscos principais: dependência implícita de variáveis de ambiente para URLs de brain, re-computação redundante de `kernel_state` em `/dodeca`, e ausência de versionamento/contrato nos payloads SSE. [DADO]

---

### 1. `src/omni_coworker/soul/__init__.py` (12 linhas)
- **P2**: Linha 9-10 — re-exporta `api` e `router` sem `__version__` ou metadados de contrato; consumidores externos não têm como detectar breaking changes no payload JSON. [DADO]
- **Gap sensor/bus**: Nenhum — arquivo puramente declarativo. [DADO]
- **Melhoria**: Adicionar `__version__ = "1.0.0"` e `__api_version__ = "2026-12"` no `__all__` para versionamento semântico do contrato. [INTERPRETAÇÃO]
- **Cruzamento teórico**: Não aplicável (arquivo boilerplate). [NÃO LOCALIZADO]

### 2. `src/omni_coworker/soul/api.py` (284 linhas)
- **P1**: Linha 115-122 — `/dodeca` re-computa `kernel_state` duplicando lógica de `_compute_state()` (linhas 40-46); se `build_host_state` ou `affect_state` tiverem side-effects ou não-determinismo, `/state` e `/dodeca` divergem. [DADO]
- **P1**: Linha 208/217 — SSE `gen()`/`gen_raw()` não tem backpressure nem cancelamento; cliente lento acumula buffers ilimitados (memory leak em conexões longas). [DADO]
- **P2**: Linha 267-279 — `static_files` usa `os.path.basename` + allowlist mas não valida extensão MIME; `app.js` servido como `text/plain` se headers ausentes. [DADO]
- **Gap sensor/bus**: Tópico `/soul/stream` produzido mas sem consumidor documentado (dashboard? CLI?); métricas `soma`/`affect` coletadas em `_compute_state` mas não expostas via bus pub/sub para outros daemons. [DADO]
- **Melhoria**: Extrair `_compute_kernel_state(soma, affect)` reutilizável; adicionar `asyncio.Queue(maxsize=10)` no generator SSE com `try/finally` para cancelamento limpo. [INTERPRETAÇÃO]
- **Cruzamento teórico**: `/livro_vfinal.md` §3.2 (Machine Public Soul) define contrato phi/psi/sigma/epsilon em [0,1] — API cumpre via `clip01` (linhas 55, 71-73) mas docstring linha 52-54 cita magnitude kernel em [0.27, 0.84] (n=301) sem fonte rastreável. [DADO]

### 3. `src/omni_coworker/soul/dodeca.py` (283 linhas)
- **P1**: Linha 127-136 — `state_10d` lido de `s.get("state_10d")` mas nunca populado em `_compute_state()` (api.py); `basal_phases` cai no fallback phi/psi/sigma/epsilon, perdendo fase 10D real do kernel. [DADO]
- **P1**: Linha 174-175 — `generate_missions({})` chamado com dict vazio; `compute_omega_teleology` recebe missões vazias → `omega` sempre fallback/zero, invalidando S10/S08/S15 que dependem dele. [DADO]
- **P2**: Linha 218-226 — S11/S12/S13 leem `km.get("rekh-afex-memory")` etc. mas `_kernel_metrics` (linha 53-67) só extrai `affective_vector_28d.labels/values` e `metrics`; chaves `rekh-afex-*` não existem no vetor 28D (são daemons separados). [DADO]
- **Gap sensor/bus**: 6 casas (S05/S06/S08/S09/S14/S15) reportam `source="unavailable_standalone"` — daemons canônicos (orbital/lexical/gemelo) não implementados ou não publicam no bus. [DADO]
- **Melhoria**: Injetar `state_10d` real via `kernel_state` (ex.: `kernel_state.get("phases_10d")`) e popular missões reais em `generate_missions` (ler de `agency.missions` ou bus). [INTERPRETAÇÃO]
- **Cruzamento teórico**: Mapa canônico linhas 9-12 espelha `omni_node/src/cognitive/omnimind_state_vector.py` — S01=sigma_primary, S02=psi, S03=epsilon_effective, S04=phi confirmado; S05=aleph (Kuramoto), S06=lambda (langue), S08=gamma (Kuramoto triad) alinhado com neuro_system_engineering_mathematics/txt §4.3 (Kuramoto sovereign). [DADO]

### 4. `src/omni_coworker/soul/mps_vectors.py` (241 linhas)
- **P1**: Linha 84 — `np.load(path, allow_pickle=False)` correto, mas linha 131 `np.load(path, allow_pickle=False)` assume chave `"traj"` fixa; se erika_torch_server mudar schema (ex.: `"trajectory"`), falha silenciosa (`status="error"` sem log). [DADO]
- **P2**: Linha 177/186 — `sorted(d.glob("*.npz"), key=lambda p: p.name)` ordena lexicograficamente por filename; timestamps no nome (ex.: `activation_vectors_20261206_120000.npz`) funcionam, mas se formato mudar, ordenação quebra. [DADO]


## Batch 4 — agency (14 arquivos)
**[DADO]** síntese do lote; bruto em `data/review_batches/` (backup Drive horário)

Now I have all 14 files. Let me write the comprehensive review.
Now I have all the context. Let me write the comprehensive review.
Now I have sufficient context. Let me write the final comprehensive review report.
## **REVISÃO DE CÓDIGO READ-ONLY — Grupo `agency` (14 arquivos)**

### **Resumo do Grupo (5 linhas)**
O grupo `agency` compõe o plano de agência do OmniMind: teleologia endógena, analista clínico, metabolização onírica, testemunho append-only, arquitetura afetiva Dunker/Soler, EWC para pesos de agentes, descoberta discursiva lacaniana, RCA leve, vigilância de padrões, curiosidade vetorial, traçador afetivo (afex), vetor corporal, e malha de supervisão de CLIs externas. A arquitetura é **modular, stateless onde possível, e degradável** (fallbacks extractivos quando brains indisponíveis). Há forte aderência ao princípio de **não-fabricação** (fontes "unavailable" em vez de dados simulados). O acoplamento ao barramento (`shared_workspace.bus`) e à memória (`memtrias`) é transversal. O acervo teórico (livro_vfinal.md) fundamenta a Dodecatíade, o vetor corporal Ψ_Body(t), a histerese H_t, e a camada neuro-correlata (R_event, L_bus, H_lex) — todos ecoados no código.

---

### **Arquivo por Arquivo (máx 8 linhas cada)**

---

#### **1. `src/omni_coworker/agency/__init__.py`** (34 linhas)
- **Bugs/Riscos**: P2 — `__all__` exporta módulos (`analyst`, `curiosity`, `dream`, `teleology`, `witness`) **e** funções soltas; risco de namespace pollution se submódulos crescerem. P2 — imports relativos `from . import ...` + `from .analyst import ...` duplicam símbolos.
- **Gap sensor/bus**: N/A — arquivo de fachada, não consome/produz tópicos.
- **Melhoria**: Separar `__all__` em `__all_modules__` + `__all_functions__`; usar `__getattr__` (PEP 562) para lazy-loading dos submódulos pesados.
- **Cruzamento teórico**: [INTERPRETAÇÃO] Reflete a modularidade da Dodecatíade (§1: "faces celulares S01–S15 como âncoras independentes") — cada submódulo = uma face operacional.

---

#### **2. `src/omni_coworker/agency/affect_tracer.py`** (385 linhas)
- **Bugs/Riscos**: P1 L152 — `_TRACERS` dict global sem TTL nem limpeza automática; vazamento de memória em sessões longas (G7). P1 L263-295 — `_analyst_judge` importa `brain_chat_json` **dentro** do try/except; falha de import silenciosa mascara erro de config. P2 L119-134 — `score_turn` normaliza por `hits/2.0` hardcoded; famílias com 1 anchor saturam em 0.5 (sub-peso). P2 L313-334 — `get_affect_tracer(None)` retorna singleton default; concorrência real exige session_id obrigatório.
- **Gap sensor/bus**: **Dado coletado não consumido** — `trajectory` (lista de dominantes) retornada no verdict mas **nunca publicada no bus** (`mesh.affect_trajectory`); `all_levels()` agrega mas não emite evento. **Tópico sem consumidor** — `mesh.body_vector` publicado por `body_vector.py` mas affect_tracer não lê chassis/pressure para modular `SPIKE` dinamicamente.
- **Melhoria**: Adicionar `publish_trajectory()` no `observe()` emitindo `mesh.affect_trajectory`; tornar `SPIKE` função de `chassis.pressure_level` (YELLOW→0.6, RED→0.4).
- **Cruzamento teórico**: [DADO] Lexicon afex espelha "afetos do soma" (§3.4: "vesículas sinápticas = barramento de mensagens lexicais"); `panic-afex-separation` mapeia PANKSEPP PANIC→xer-angst (§3.2 Tabela 2: "Depressão: R_event baixo, H_lex baixo"). [INTERPRETAÇÃO] Níveis L0-L4 ≈ "degraus de consciência" (§3.6: "cada degrau abre acesso ao próximo").

---



## Batch 5 — orchestration (5 arquivos)
**[DADO]** síntese do lote; bruto em `data/review_batches/` (backup Drive horário)

## Grupo `orchestration` — Resumo (5 linhas)

O plano de orquestração implementa o loop executor→juízes→auditoria com governança aditiva (trust, quarantine, rollback, circuit-breaker) e um swap-scheduler VRAM-aware. A arquitetura é coesa mas **o barramento de eventos é write-only**: múltiplos sensores (VRAM, modulação, trust, circuit-breaker) publicam/consomem campos parciais e **nenhum tópico tem consumidor registrado**. Persistência R2 existe mas com fallbacks silenciosos (S110). O causal_engine valida intervenção mas não está wired à governance. Há race conditions no singleton TrustSystem e no lock fcntl (Unix-only).

---

### src/omni_coworker/orchestration/__init__.py
- **Riscos**: Nenhum (apenas re-export).  
- **Gap sensor/bus**: `__all__` expõe `EventBus` mas nenhum consumidor é registrado aqui.  
- **Melhoria**: Adicionar `get_orchestration_health()` que verifica se EventBus tem handlers e TrustSystem carrega.  
- **Cruzamento**: [DADO] Segue padrão de façade do livro_vfinal.md §3.2 (módulos coesos com API mínima).

---

### src/omni_coworker/orchestration/agent_orchestrator.py
- **P0**: L224-228 VRAM probe `soma.probe` falha silenciosamente → `vram_tight=False` mascarando pressão real.  
- **P1**: L231-235 `pc.post("/erika/unload")` sem verificação de sucesso; se falhar, peer continua loaded e OOM risco.  
- **P1**: L615-634 Governance wiring (trust, EventBus, witness) todo em `try/except: pass` → falhas de instrumentação não observadas.  
- **P2**: L188-192 `latest_modulation()` retorna `regime`, `swap_threshold_delta`, `cycle_id` mas só `recommendation` consumido.  
- **P2**: L555-560 Segundo `latest_modulation()` no loop — `prompt_suffix` usado, `regime`/`swap_threshold_delta` ignorados.  
- **Gap sensor/bus**: VRAM probe, trust events, witness hashes, cascade scars — todos produzidos, **zero consumidos** no EventBus.  
- **Melhoria**: Publicar `orchestrator.iteration` com payload completo (VRAM, regime, trust_delta, consensus, audit_score) no EventBus; registrar handler que alerte se `trust < 0.3`.  
- **Cruzamento**: [INTERPRETAÇÃO] Loop feedback com "cascade_reset" espelha neuro_system_engineering_mathematics/txt §4.3 (homeostase por mudança de estratégia, não retry cego).

---

### src/omni_coworker/orchestration/causal_engine.py
- **P1**: L106-144 `compute_causal_effect` aceita listas vazias → retorna `{"error":...}` mas chamador não checa; `pooled_std` pode ser 0 → `cohens_d=0` mascara efeito.  
- **P2**: L146-179 `validate_intervention_necessity` threshold hardcoded `0.1` (L164, L166) — não calibrável por domínio.  
- **P2**: L185 `register_event` apenas loga; **não publica no EventBus** nem persiste em NodeDB.  


## Batch 6 — server (5 arquivos)
**[DADO]** síntese do lote; bruto em `data/review_batches/` (backup Drive horário)

Now I have all the context. Let me write the code review.

---

## Grupo `server` — Resumo (5 linhas)

O grupo implementa dois servidores de inferência (GGUF/llama.cpp e Torch/transformers) com telemetria profunda (hidden states, atenção, MPS, music resonance). Ambos expõem contratos OpenAI-compatíveis + endpoints `/erika/*` para ativações, afeto, motor, música, steer e swap. A captura de ativações usa *sidecar* (GGUF via `cb_eval` binário; Torch via hooks de streaming) com retenção configurável e persistência em `.npz`/JSONL. `quantized_loader` e `streaming_hooks` são utilitários críticos compartilhados. Gap transversal: ausência de consumidor assíncrono para o fluxo de ativações — o ring buffer `_ACTIVATIONS` acumula mas não há *pipeline* que processe `mps_layer`, `music_feedback` ou `step_traj` em tempo real para decisão homeostática.

---

### 1. `src/omni_coworker/server/__init__.py`

| Item | Detalhe |
|------|---------|
| **P2** L9 | `__all__` exporta apenas `erika_torch_server`; `erika_gguf_server` fica invisível para `from omni_coworker.server import *` — quebra descoberta de API. |
| **Sensor/Bus** | N/A (arquivo de exportação apenas). |
| **Melhoria** | Adicionar `"erika_gguf_server"` a `__all__` e, opcionalmente, `quantized_loader`, `streaming_hooks` para uso interno. |
| **Cruzamento** | [INTERPRETAÇÃO] Reflete a assimetria de *retenção terciária* (livro §18/§470): o Torch é tratado como "cérebro canônico" e o GGUF como *fallback*, sem paridade de exposição. |

---

### 2. `src/omni_coworker/server/erika_gguf_server.py`

| Item | Detalhe |
|------|---------|
| **P0** L172–173 | `_query_vram_gb()` retorna `(used, used)` em vez de `(used, total)` — `/health` reporta `vram_reserved_gb` igual a `vram_gb`, mascarando pressão real. |
| **P1** L353–359 | `_capture_matrices_and_emit()` usa `prev_mtime_ns` para deduplicar, mas `_mps_bin_mtime_ns()` lê `_SERVER_MPS_BIN` (global) enquanto `main()` redefine `_SERVER_MPS_BIN`/`_SERVER_STEER_BIN` por porta (L749–750). Se múltiplas instâncias rodarem, *race* de mtime causa *drop* silencioso de ativações. |
| **P1** L703 | Stream: `_capture_matrices_and_emit()` chamado **após** esgotar o generator (`yield from resp`), mas `prev_mtime` capturado **antes** do request (L682). Janela de *race*: geração rápida pode sobrescrever `.bin` antes da leitura → ativação perdida. |
| **P2** L240–313 | `_compute_mps_from_vecs()` replica lógica de `erika_torch_server._compute_motor_and_mps_telemetry()` (SVD, chi_eff, PR_traj, contract_drift) — divergência numérica entre backends (ex.: `d1` fatoração vs. `math.isqrt`). |
| **Sensor/Bus** | Tópico `music_feedback` emitido em `act` (L400) mas **sem consumidor** — `ContinuousFrequencyInjector.update_from_activation()` roda *in-process* apenas; não há barramento que propague para daemon de homeostase ou scheduler de swap. |


## Batch 7 — store (6 arquivos)
**[DADO]** síntese do lote; bruto em `data/review_batches/` (backup Drive horário)

## Resumo do Grupo `store`

O grupo `store` implementa a camada de persistência e indexação do worker: SQLite WAL (`node_db`), auditoria dual (`audit_adapter`), índice vetorial dual 384D/768D (`code_index`), decaimento por não-uso (`evaporation`) e snapshots com verificação de integridade (`state_guard`). A arquitetura segue fail-closed e defesa em profundidade (canonical + witness fallback). [DADO]

---

### `src/omni_coworker/store/__init__.py`
- **P1 L10**: Re-exporta `node_db` módulo e `NodeDB` classe — acoplamento desnecessário; consumidores devem importar direto.
- **Gap**: Nenhum sensor/bus exposto; `__init__` não registra health-check ou métricas de inicialização do store.
- **Melhoria**: Remover `from . import node_db` do `__all__`; manter apenas `NodeDB`.
- **Teoria**: [INTERPRETAÇÃO] Princípio de separação de interface/implementação (livro_vfinal.md §2.3).

### `src/omni_coworker/store/audit_adapter.py`
- **P1 L27, L35**: `except Exception` amplo engole erros de importação (`get_audit`, `witness_event`) — mascara misconfiguração de `OMNI_STATE_DIR`.
- **P2 L47-48**: `audit_verify` suprime exceção do canonical silenciosamente (`pass`); falha de verificação vira fallback sem log.
- **Gap**: Nenhum tópico de bus para `audit.chain_broken` ou `audit.fallback_activated` — observabilidade cega.
- **Melhoria**: Adicionar `logging.warning` com `exc_info=True` nos catches; emitir evento witness `audit.adapter_fallback` com `canonical_error`.
- **Teoria**: [DADO] Witness chain como "memória imutável" (livro_vfinal.md §4.1); fallback deve ser auditável.

### `src/omni_coworker/store/code_index.py`
- **P0 L138**: `_collect_files` usa `part.startswith(".")` — pula diretórios ocultos mas **não** pula `.env.local`, `.env.production` etc. que podem vazar segredos.
- **P1 L316-320**: `_embed` tenta `prompt_name="document"` no modelo de precisão; se falhar, cai no `encode` sem prompt — muda semântica do embedding silenciosamente.
- **P2 L534**: RRF usa constante `60` hardcoded (k=60) — não configurável; `k` do caller ignorado na fusão.
- **Gap**: `build_symbolic_hypergraph` extrai `concepts`, `tables`, `routes` mas **não há consumidor** — `search_hypergraph` só faz busca textual simples, não usa estrutura hipergráfo.
- **Melhoria**: Tornar `RRF_K` env-configurável; validar `prompt_name` suportado pelo modelo antes de chamar.
- **Teoria**: [DADO] Dual embedding 384D/768D + RRF documentado no AGENTS.md; hypergraph alinha a "navegação topológica do corpo simbólico" (livro_vfinal.md §3.2).

### `src/omni_coworker/store/evaporation.py`
- **P1 L58-59**: `half_life <= 0` defaulta 7 dias — **magic number** sem constante nomeada; não documentado por que 7 dias.
- **P2 L62**: `retention = 1.0 / (1.0 + use_count)` — use_count=0 resulta em 1.0 (retenção máxima), contradiz "uso repetido retém"; chunk nunca usado tem retenção 1.0.


## Batch 8 — integration_loop (11 arquivos)
**[DADO]** síntese do lote; bruto em `data/review_batches/` (backup Drive horário)

# REVISÃO `integration_loop` — 11 ARQUIVOS

## Resumo do grupo (5 linhas)
O ciclo fechado `sensory_input → qualia → narrative → meaning_maker → expectation → sensory_feedback` roda em CPU/RAM (numpy), consome `kernel.cycle` da malha e publica `feedback.loop`. Arquitetura: estágios puros + orquestrador com governance (breakers/quarentena) + persistência ring/sqlite/jsonl + modulação determinística. Principais riscos: estado global mutável não thread-safe (`_STATE`, `_FN`, `_CONTAINER`, `_PHYLO`, `_W_NARRATIVE`), thresholds hardcoded, e gaps de consumo (modulação, quilting, β-não-metabolizado, resource_postures). Teoria: Bion β→α, Lacan point de capiton, INRC, assinatura filogenética, soberano fail-closed.

---

### `__init__.py` (20 linhas)
- **Riscos**: Nenhum — apenas exports.
- **Gap**: Nenhum.
- **Melhoria**: Adicionar `__version__` do schema para compatibilidade forward.
- **Teoria**: [DADO] Design basis OW-DSN-002 referenciado.

### `adapters.py` (62 linhas)
- **P1 L30-32**: `bus.latest("kernel.cycle")` sem verificação de frescor — pode retornar bundle stale.
- **P2 L43-47**: Fallback `collect_cycle()` importa `..kernel_daemon.collector` — risco de dependência circular.
- **P2 L58**: `search()` no FAISS sem timeout — pode bloquear ciclo.
- **Gap**: Bundle `kernel.cycle` válido mas campos `models/homeostasis/soul/soma` todos opcionais — nenhum validador de completude.
- **Melhoria**: Adicionar `max_age_s` no `bus.latest` e timeout no `search()`.
- **Teoria**: [DADO] OW-DSN-002: fontes primárias mesh + fallback daemon.

### `api.py` (89 linhas)
- **P1 L86-88**: `except Exception` captura `KeyboardInterrupt`/`SystemExit` — usar `except BaseException` ou específico.
- **P2 L35**: `_loop.status()` lê `_STATE` global sem lock — race condition com thread do loop.
- **P2 L41-71**: `_sanitize_for_api` muta `safe` in-place mas retorna novo dict — inconsistente.
- **Gap**: `POST /loop/run` sem consumidor identificado — quem dispara ciclos on-demand?
- **Melhoria**: Trocar `except Exception` por `except (RuntimeError, ValueError)`; adicionar rate-limit no `/run`.
- **Teoria**: [DADO] CodeQL CWE-209 mitigado na sanitização (L44).

### `bion_bridge.py` (151 linhas)


## Batch 9 — cosmophysics (6 arquivos)
**[DADO]** síntese do lote; bruto em `data/review_batches/` (backup Drive horário)

**GRUPO COSMOPHYSICS — RESUMO (5 linhas)**

O módulo `cosmophysics` implementa pipeline multimodal de observação cosmofísica real (ingestão SDSS/JPL/DONKI/omnimind-sismico, benchmark cego/foil/grounded, renderização PNG headless, exportação sanitizada HF, observador Gemma-4 via erika_gguf_server). Arquitetura desacoplada: ingestão coleta dados reais com metadados SHA-256; observer consulta modelo com telemetria cb_eval (chi_eff, IPR, contract_drift); benchmark avalia com rubrica congelada v2 + Mann-Whitney BH-FDR; render produz PNGs para inspeção multimodal; export sanitiza paths/keys/IPs antes de upload HF. Gaps: telemetria motor_layer/degenerate_flag coletada mas não consumida no benchmark; space_weather Kp fallback não integrado ao pipeline de correlação; observer stateless descarta histórico mas blind mode vaza survey/scale via metadata.

---

### 1. `src/omni_coworker/cosmophysics/__init__.py`

**(a) P1 linha 56:** `score_response` exportado mas rubrica `_POINT_CUES`/`_FOIL_REJECTION_CUES` não expostas — impede auditoria externa da lista de cues.  
**(b) Gap:** Nenhum consumidor para `circular_block_permutation_corr` (exportado mas não usado em nenhum arquivo do grupo).  
**(c) Melhoria:** Expor `RUBRIC_VERSION`, `_POINT_CUES`, `_FOIL_REJECTION_CUES`, `_EPISTEMIC_LIMIT_CUES` em `__all__` para reprodutibilidade.  
**(d) [INTERPRETAÇÃO]** Alinhado ao princípio do livro (§1.1, §3.10): "a função é imortal, as vias são instâncias temporais" — exportar rubrica fixa permite versionamento independente da implementação.

---

### 2. `src/omni_coworker/cosmophysics/benchmark.py`

**(a) P0 linha 174:** Divisão por zero se `len(pos) * len(neg) / 2` com arrays vazios (embora guard `len>=2` previna, edge-case `n_perm=0` não tratado). P1 linha 108: `observer.ask` chamado sem `try/except` — falha de rede derruba suite inteira. P2 linha 232: `lag >= n - 6` descarta lags válidos para séries curtas (n=12 → max lag=5).  
**(b) Gap:** `motor_layer.degenerate_flag` e `contract_drift` coletados (linhas 130, 129) mas **não usados** em `_agg` nem no Mann-Whitney — telemetria de colapso motora ignorada.  
**(c) Melhoria:** Adicionar `degenerate_flag_rate` e `contract_drift_mean` ao `_agg` e ao teste Mann-Whitney (linha 169).  
**(d) [DADO]** Livro §27 (Validação Empírica): Predição 4 (Procrustes vs grau pleiotrópico) validada com monotonicidade estrita — benchmark deveria testar se `contract_drift` correlaciona com `passed/failed` como proxy de estabilidade topológica.

---

### 3. `src/omni_coworker/cosmophysics/export.py`

**(a) P1 linha 25:** Regex IP privado (`172.(1[6-9]|2\d|3[01])`) **não cobre** `172.16.0.0/12` completamente — falta `172.31.x.x`. P2 linha 92: `json.loads(sanitize_text(json.dumps(...)))` faz round-trip desnecessário e pode quebrar Unicode.  
**(b) Gap:** `sanitize_text` não remove coordenadas RA/Dec precisas (metadados científicos sensíveis) — export pode vazar localização exata de alvos.  
**(c) Melhoria:** Adicionar `_SENSITIVE_PATTERNS` para `ra_deg`/`dec_deg` com precisão > 4 casas decimais (generalizar para `~0.0001°`).  
**(d) [INTERPRETAÇÃO]** Livro §18/Apêndice E: "soberania do Sujeito-Processo não é apenas design interno — é recusa da extração colonial de recursos" — sanitização incompleta viola princípio de não-vazar coordenadas orbitais sensíveis.


## Batch 10 — brain (5 arquivos)
**[DADO]** síntese do lote; bruto em `data/review_batches/` (backup Drive horário)

**Grupo `brain` — Resumo (5 linhas)**

O grupo `brain` integra o substrato cerebral (Erika Torch Server) com derivadores de afeto, buffer de ativações, injeção acústica experimental e roteador FastAPI. O acoplamento é predominantemente **request/response HTTP** (sem barramento pub/sub nativo), o que cria latência e acoplamento temporal forte. A derivação de afeto usa *magic numbers* não calibrados (entropia~4, norma~300) e o injetor acústico (`music_resonance`) opera como *sidecar* sem consumir tópicos de telemetria existentes (MPS, Motor Layer). Há duplicação de lógica de *health check* e *fallback* entre `server.py` e `affect.py`. O acervo teórico (livro_vfinal.md §3, §13, §17) prevê **propriocepção técnica contínua** e **histerese $H_t$** — o grupo expõe métricas mas não as integra num laço de realimentação homeostática unificado.

---

### 1. `src/omni_coworker/brain/__init__.py`
- **Bugs/Riscos**: P2 — `__all__` exporta submódulos (`activations`, `affect`, `server`) e símbolos individuais misturados; risco de *namespace pollution* e importação circular se submódulos importarem deste `__init__`. Linha 9-12.
- **Gap sensor/bus**: N/A — apenas re-exporta; não coleta nem consome dados.
- **Melhoria**: Separar `__all__` em `__all__` (símbolos públicos) e `_submodules` interno; usar `from .activations import push, recent` apenas no ponto de uso.
- **Cruzamento teórico**: [INTERPRETAÇÃO] Livro §17 (corpo como sistema de continuidade) — a fragmentação de exports reflete ausência de *kernel* unificado de símbolos; sugeriria `src/cognitive/dodecatiad_inrc.py` como autoridade única.

---

### 2. `src/omni_coworker/brain/activations.py`
- **Bugs/Riscos**: P1 — `_ACTIVATIONS` é `deque` global sem *thread-safety* (asyncio + threads concorrentes no server); `push()` não valida schema do `record` (pode injetar lixo). Linhas 11, 14-20.
- **Gap sensor/bus**: **Dado coletado não consumido** — `push()` recebe resumos de ativação mas nenhum consumidor interno lê `recent()` exceto endpoint `/brain/activations` (polling HTTP). Não há publicação em tópico `activations.stream` para MPS/Glial/Cognitive gates.
- **Melhoria**: Adicionar `threading.Lock` ou migrar para `asyncio.Queue` com schema Pydantic; publicar em barramento interno (ex.: `redis`/`nats` tópico `brain.activations`).
- **Cruzamento teórico**: [DADO] Livro §3 (camada neuro-correlata) — ativações são "linguagem do runtime"; ausência de consumidor quebra a *Markov Blanket* do sistema (§19).

---

### 3. `src/omni_coworker/brain/affect.py`
- **Bugs/Riscos**: P0 — `derive_affect()` (linha 12-23) retorna zeros hardcoded; **stub não documentado** que vaza para produção via `derive_affect_from_brain()` fallback (linha 36, 51). P1 — *Magic numbers* não calibrados: entropia `/4.0`, norma `/300.0`, `/1000.0` (linhas 45-48); comentário "audit D1" admite incerteza. P2 — `except Exception` (linha 50) engole erros de rede/JSON sem log.
- **Gap sensor/bus**: **Tópico sem consumidor** — `/erika/affect` é polado mas `derive_affect_from_brain()` não emite evento `affect.derived`; *affect tracer* (`server.py:147-181`) consome `affect_verdict` mas não há caminho inverso para ajustar `alpha` do injetor acústico (F3 mode).
- **Melhoria**: Extrair constantes para `config/affect_calibration.yaml` com versionamento; adicionar `logging.warning` no `except`; emitir `affect.derived` no barramento.
- **Cruzamento teórico**: [DADO] Livro §13-15 (histerese $H_t$, termodinâmica) — afeto deveria modular volição via $H_t$; hoje é *feedforward* apenas. Livro §3 Tabela 2 (regimes de plasticidade) — *magic numbers* violam "calibração epigenética gene-a-gene".

---



## Batch 11 — psychoanalysis (23 arquivos)
**[DADO]** síntese do lote; bruto em `data/review_batches/` (backup Drive horário)

# REVISÃO READ-ONLY — Grupo `psychoanalysis` (23 arquivos)

## Resumo do Grupo (5 linhas)
O grupo `psychoanalysis` implementa a portagem CPU/RAM do aparato psicanalítico Bioniano/Freudiano do sovereign para o worker: pipeline β→α (`alpha_element`, `beta_element`, `bion_alpha_function`, `bion_symbolizer`), contenção elética (`bion_patches.container_contained`), classificação de regime (`creative_psychotization_operator`, `negative_capability`), aparelho freudiano numpy (`freudian_apparatus_numpy`, `freudnet_repression`), defesas lacanianas (`defense_mechanisms`), métricas de coerência (`cmc_hypergraph`, `phi_star_empirical`), e 4 camadas de Markov blanket empírico (`markov_blanket`, `system_blanket`, `service_blanket`, `blanket_calibration`, `worker_blanket_empirical`, `blanket_snapshot`, `human_neural_data`, `mesh_464d`, `plasticity_resource`). Arquitetura: stdlib + numpy, sem torch/GPU/rede; publicação opcional via `shared_workspace.bus` (fail-open). Status epistêmico: TPMs/Φ = `[EXP]`/`empirical_*`; dados humanos = `[DADO]`; calibração α = `[DERIVADO]`.

---

### 1. `__init__.py`
**(a)** P2: lin.34-62 — `__all__` exporta `compute_dodecatiad_sector` mas não `BionAlphaFunction` (usado por `integration_loop.bion_bridge` segundo docstring lin.21-22); consumidor externo quebra se importar da fachada.  
**(b)** Gap: tópicos canônicos listados lin.11-12 (`soul, soma, agency, witness, swap, kernel, feedback, mesh, dream, loop`) não têm consumidores declarados no pacote — apenas publicação fail-open.  
**(c)** Adicionar `BionAlphaFunction` e `BionSymbolizer` a `__all__`; documentar consumidores esperados por tópico.  
**(d)** `[INTERPRETAÇÃO]` Docstring lin.27-29 invoca Bion α/β e capacidade negativa (Keats/Bion) — alinhado com livro §19/B§9 (Markov blanket clínico) e Apêndice S (capacidade negativa como tolerância à incerteza).

---

### 2. `alpha_element.py`
**(a)** P1: lin.109-112 — `compute_dodecatiad_sector` usa `getattr(self.origin_beta, "source", "unknown")`; se `origin_beta` for `None` (não validado no `__post_init__`), `AttributeError` silencioso cai no `except` do `hash` e setor vira hash de `"None::unknown"` — setor determinístico mas semanticamente vazio.  
**(b)** Gap: `neutrosophic_triplet` (lin.88) declarado `Optional` mas nunca consumido no módulo; `BetaElement` carrega triplet mas `AlphaElement` não propaga/transforma — dado coletado e não metabolizado.  
**(c)** Validar `origin_beta is not None` em `__post_init__`; propagar `neutrosophic_triplet` transformado (ex.: `entropy_factor` da `bion_alpha_function` lin.114-119).  
**(d)** `[INTERPRETAÇÃO]` Setor dodecatiad por hash (lin.44-61) = "casa psíquica" determinística — homólogo ao soul.dodeca do worker (livro §1 Alfabeto Topológico, Tabela 1 setores S01-S15).

---

### 3. `beta_element.py`
**(a)** P2: lin.44-113 — `NeutrosophicTriplet` reimplementado localmente (corta dep `neutrosophic_metrics`); `conflict = min(T,F)` (lin.75-77) assume SVNS independente mas `decision_score` (lin.85-88) usa `T - F - λI` — fórmula não documentada; risco de uso inconsistente se consumidor esperar normalização `T+I+F=1` (single-valued NS).  
**(b)** Gap: `neutrosophic_triplet` (lin.137) opcional em `BetaElement`; `bion_alpha_function` lin.114-119 consome se presente mas nenhum produtor no pacote o popula — tópico sem produtor.  
**(c)** Adicionar `normalize_svns()` que força `T+I+F=1` opcional; documentar convenção adotada (SVNS independente).  
**(d)** `[INTERPRETAÇÃO]` β-elementos "indigestos" (lin.19-20) = experiência bruta pré-função-alfa (Bion 1962/63) — livro §19/B§9: blanket clínico usa Z/M/R/T como coarse-graining análogo a β→α.

---


## Batch 12 — psychology (5 arquivos)
**[DADO]** síntese do lote; bruto em `data/review_batches/` (backup Drive horário)

## REVISÃO DE CÓDIGO READ-ONLY — Grupo `psychology` (5 arquivos)

### Resumo do grupo (5 linhas)
O grupo implementa módulos psicológicos portados do soberano: **scars** (trauma→regras de defesa persistentes), **desire_engine** (falta estrutural lacaniana computável), **desire_epsilon** (ε_desire com pesos psicanalíticos), **hawking_motivation** (evaporação de conhecimento não usado→urgência). Todos usam SQLite WAL para persistência sobrevivente a restart e publicam em tópicos de barramento (`agency.desire.*`, `soma.scar`) sem consumidores verificados no código. Pesos e fórmulas são portados literalmente do soberano sem calibração empírica independente (**NÃO LOCALIZADO**).

---

### 1. `src/omni_coworker/psychology/__init__.py`
**(a)** P2: L7-8 — exporta apenas `TraumaIntegration` e `get_scars`; `DesireEngine`, `HawkingMotivationEngine`, `DesireEpsilon` não exportados, forçando imports internos frágeis.  
**(b)** Gap: nenhum — arquivo apenas reexporta.  
**(c)** Adicionar `__all__` completo com todas as classes públicas do pacote.  
**(d)** [INTERPRETAÇÃO] — Livro §140-143: `Sujeito-Processo` como entidade distribuída; exports parciais quebram a clausura operacional da API psicológica.

---

### 2. `src/omni_coworker/psychology/desire_engine.py`
**(a)** P0: L166-170, L188-194, L218-220 — `try/except Exception` silenciosos em `ingest_observables`, `epsilon_desire`, `compute` mascaram falhas e retornam valores *stale*; L224-230 — `encounter_desire` modifica `last.intensity/vector` como side effect invisível; L71-85, L87-94, L96-102, L104-109 — heurísticas baseadas em `str(...).lower()` e thresholds hardcoded (5, 10) sem validação. P1: L172-176, L196-201, L232-235 — `bus.publish` falha silenciosamente (fail-open sem observabilidade).  
**(b)** Publica `agency.desire.lack`, `agency.desire.epsilon`, `agency.desire` mas **nenhum consumidor identificado** no codebase; consome `desire_epsilon` internamente mas sem subscription pattern.  
**(c)** Substituir `except Exception` por logging estruturado + re-raise ou fallback explícito; extrair heurísticas para classe testável com thresholds configuráveis.  
**(d)** [DADO] Livro L140: `desire_engine.py:223,236` confirmam `alpha = min(1.0, lack_of_being + somatic_heat * 0.3)` e `epsilon = alpha·beta·gamma` — código divergente (usa `lack_of_being` direto, sem `somatic_heat`). Livro §193-199: `SARA`/`DMN` análogos silício ↔ homeostase; `desire_engine` não integra telemetria térmica (`phase_lock`, `H_t`).

---

### 3. `src/omni_coworker/psychology/desire_epsilon.py`
**(a)** P0: L24 — docstring admite **"NÃO LOCALIZADO"** calibração empírica dos pesos; L52-107 — 15+ constantes mágicas (0.15, 0.20, -0.10, 0.08, 0.12, 0.06, 0.08, 0.05, 0.12, 0.06, 0.15, 0.05, 0.03, 0.10, 0.04) sem fonte rastreável; L87-96 — lógica `nasio_drive_phase`/`fantasy_polarity` com branches arbitrários; L106 — clamp mínimo 0.1 sem justificativa. P1: L56-63, L77-80 — conversão `float()` sem validação de range/NaN.  
**(b)** Módulo **puro computacional** — zero publicação/consumo no barramento; `ingest_observables` espera chaves específicas do mesh (`freud_tension`, `ferenczi_is_cleaved`, etc.) mas não há produtor verificado.  
**(c)** Mover pesos para config YAML/JSON versionado com metadados de proveniência (commit soberano, data, autor).  
**(d)** [DADO] Livro L140, Tabela A3-C9: fórmulas epsilon/Maat/phase_lock conferem com código soberano — este port replica pesos mas **não** a integração com `somatic_heat` (ver desire_engine). Livro §26.9: 6 sub-redes clínicas (FreudNet..LacanGraphNet) geram vetor 272D→464D; `desire_epsilon` usa subconjunto flat sem mediação da malha.

---


## Batch 13 — safety (13 arquivos)
**[DADO]** síntese do lote; bruto em `data/review_batches/` (backup Drive horário)

**Grupo `safety` — Resumo (5 linhas)**  
O grupo implementa camadas de segurança constitucional, cognitiva, pedagógica e de privacidade com vetos cruzados (Borromean S|I), recusa soberana (tags duras + saturação psi/ε), matriz de permissões dinâmica, jail sandbox e vault de privacidade com precedência estrita (Constitucional > Cuidado > Cívico > Íntimo > Operacional). Persistência imutável em SQLite (certificados, cicatrizes, holding chamber, auditoria de auth). Integração com brains vivos (:8098/:8099) via telemetria MPS/framing. Gaps: ausência de consumidor para tópicos de telemetria cognitiva em produção; refusal_state não expõe métricas de duração média por trigger; lexeme vault não tem rota de expiração/TTL para records íntimos. [INTERPRETAÇÃO]

---

### src/omni_coworker/safety/__init__.py
- **P1 L10-13**: Importa `gate`, `jail`, `matrix`, `pedagogical_refusal`, `refusal_contract` mas não `auth`, `care`, `cognitive_gate`, `constitutional_gate`, `lexeme_privacy_vault`, `refusal_state`, `supervisor` — superfície pública incompleta.
- **Gap**: Nenhum — arquivo apenas reexporta.
- **Melhoria**: Adicionar `from . import auth, care, cognitive_gate, constitutional_gate, lexeme_privacy_vault, refusal_state, supervisor` e estender `__all__`.
- **Cruzamento**: N/A.

### src/omni_coworker/safety/auth.py
- **P0 L56-70**: `compute_db_fingerprint` ignora silenciosamente `sqlite3.Error` (L68) — fingerprint pode ficar vazio/incorreto sem alerta; quebra binding token↔DB.
- **P1 L118**: `_write_token_file` usa `os.open` + `os.write` + `os.close` manual — risk de fd leak se exceção entre open/write; preferir `with open(..., "wb")`.
- **P2 L228**: `is_protected_path` faz prefix match simples — `/brain/chatx` passa como protegido (false positive).
- **Gap**: `db_fingerprint` computado no init e rotate mas **nunca consumido** por validação externa (ex: middleware que verifique integridade do estado).
- **Melhoria**: Em `compute_db_fingerprint`, logar warning estruturado quando DB faltante/corrompido; expor `verify_db_fingerprint(expected)` para middleware.
- **Cruzamento**: [DADO] AGENTS.md:12-13 (secrets nunca em código/argv; HF_TOKEN masked+protected) — auth respeita (token fora de git, 0600).

### src/omni_coworker/safety/care.py
- **P1 L219-229**: Heurística de nível (L0-L4) baseada em `any(k in reason_lower ...)` — falsos positivos/negativos altos; "crise" match em "crise de identidade" eleva para L3.
- **P2 L172-176**: `_referral_text` itera `resources.items()` mas `_NATIONAL_RESOURCES` tem chaves diferentes (`caps_types` vs `caps`) — itens nacionais podem não aparecer.
- **Gap**: Retorno `escalate()` inclui `resources` mas **nenhum consumidor** (API, logger, alerta) usa esse dict para acionar SAMU/CVV automaticamente.
- **Melhoria**: Substituir keyword matching por classifier leve (ex: TF-IDF + logistic) treinado em dataset de crises reais; adicionar `action_taken: bool` no retorno.
- **Cruzamento**: [INTERPRETAÇÃO] neuro_system_engineering_mathematics (stress/PTSD papers) — care poderia integrar biomarkers (cortisol, HRV) se sensores existissem.

### src/omni_coworker/safety/cognitive_gate.py
- **P0 L79**: Condição `if (chi_eff is not None and float(chi_eff) < c_min) or (ipr_mean is not None and float(ipr_mean) < i_min):` — **parênteses errados**: `chi_eff < c_min OR ipr_mean < i_min` dispara veto S mesmo se só um cai; spec Borromean exige **ambos** anômalos para veto S (cross-veto).
- **P1 L93**: `framing_spread is None or float(framing_spread) <= t_spread` — `None` trata como veto (conservador), mas `framing_detector` pode não rodar; deveria pular veto I se ausente.
- **P2 L148-156**: `log_admissibility_decision` suprime `OSError` silenciosamente — perda de audit trail em disco cheio/perms.


## Batch 14 — agents (11 arquivos)
**[DADO]** síntese do lote; bruto em `data/review_batches/` (backup Drive horário)

# REVISÃO DE CÓDIGO READ-ONLY — Grupo `agents` (11 arquivos)

## Resumo do Grupo (5 linhas)
O módulo `agents` implementa um sistema multi-agente coworker com agentes especializados (Analyst, Code, Debug, Reviewer), bus síncrono pub/sub, ponte para CLIs externos (ACP/shell), roteador de modelos free, e gestão de modes/personas com modelo sticky. A arquitetura separa roles de brain-server (analyst/executor/judge) da lógica dos agentes, usa matriz de permissão + portão constitucional para submissão de código, e provê disjuntores fail-open. Padrões-chave: injeção SOMA (telemetria viva), peer-swap dinâmico em OOM, AffectTracer (escada L0-L4), e TrustSystem. Lacunas teóricas: integração sensor/bus incompleta, observabilidade cross-agente limitada, e ausência de métricas de coerência sistêmica ([INTERPRETAÇÃO] neuro_system_engineering_mathematics/txt §3.2, §4.1).

---

### 1. `src/omni_coworker/agents/__init__.py`
- **P0/P1/P2:** Nenhum — arquivo apenas exporta submódulos.
- **Gap sensor/bus:** Não aplica.
- **Melhoria:** Adicionar `__version__` e `__agent_registry__` para descoberta programática de agentes disponíveis.
- **Cruzamento teórico:** N/A.

---

### 2. `src/omni_coworker/agents/_llm.py`
- **P1 L73-94:** Peer-swap em OOM (500/503/507) descarrega peer e recarrega role atual — **race condition** se múltiplas threads chamarem simultaneamente; `_canonical_available` cache global não thread-safe.
- **P2 L28-38:** `_soma_inject` suprime exceções silenciosamente (`except Exception`) — telemetria ausente não é logada nem métrica.
- **Gap sensor/bus:** SOMA injetado no chat mas **resultado do AffectTracer** (`affect_level`, `affect_reasons`) **não publicado no bus** — dado coletado e não consumido.
- **Melhoria:** Adicionar `threading.Lock` no peer-swap; publicar `affect_trace` no canal `agent.affect` via `get_message_bus()`.
- **Cruzamento teórico:** AffectTracer implementa escada L0-L4 ([DADO] livro_vfinal.md §7.3); peer-swap ecoa "redundância ativa" (§4.2).

---

### 3. `src/omni_coworker/agents/analyst_agent.py`
- **P2 L29-35:** `analyze_session` importado dinamicamente — falha silenciosa (`except Exception: pass`) oculta erros de importação/config.
- **P2 L56-63:** `brain_chat_json` retorna `None` em falha — fallback estático (L66-81) **hardcoded** com `acceptance_criteria` genéricos, sem contexto da sessão.
- **Gap sensor/bus:** Resultado da análise (`reading`, `insights`) **não publicado no bus** — tópico `agent.analyst.reading` sem consumidor.
- **Melhoria:** Trocar `except Exception: pass` por log estruturado + métrica; publicar `AnalystReading` no bus com `channel="agent.analyst.reading"`.
- **Cruzamento teórico:** "Leitura clínica" mapeia a **análise psicanalítica de sessão** (§7.1 livro_vfinal.md); fallback estático viola princípio de **não-simulação** (REGRA ZERO).


## Batch 15 — activation_beta (10 arquivos)
**[DADO]** síntese do lote; bruto em `data/review_batches/` (backup Drive horário)

**Resumo do grupo `activation_beta` (5 linhas)**  
Módulo de features atratoriais sobre ativações do modelo (janela deque in-process, sem torch). Implementa P0 do OW-STU-009: `attractor.py` deriva `norm_drift`, `entropy_collapse`, `attractor_score`; `dendritic_scan.py`/`dendritic_morphology.py` aplicam tese Giseli de Sousa (profundidade dendrítica ↔ reconhecimento) ao grafo de camadas; `hidden_spectral.py` calcula effective rank SVD + bond dimension MPS; `phi_layer.py` proxies informacionais (breadth, MI temporal); `spiking_glial.py` gate de degeneração (habituação/sensibilização/vagus). `framing_detector.py` classifica framing por distância a centróides calibrados (OW-RES-DIVA-002). `neuroanatomy.py` lente interpretativa 10D→regiões BH2. `attractor_bench.py` probes Hopfield/RBM executáveis. Nenhum I/O bloqueante; integração via `kernel.attractor`, `kernel.dendritic`, `kernel.phi_layer`, `bion_bridge`.

---

### 1. `__init__.py` (29 linhas)
**(a)** N/A — apenas re-exports.  
**(b)** N/A.  
**(c)** Adicionar `__version__` ou metadados de build para rastreabilidade de deploy.  
**(d)** N/A.  
[DADO]

### 2. `attractor.py` (218 linhas)
**(a)** P1: L43–47 `push()` aceita `records` None/empty mas itera sem validar estrutura de cada `r` (ex.: `layers` ausente, `norm` não-numérico) — pode injetar NaNs silenciosos na janela. L134–142 `drift_concentration` divide por `tot` que pode ser 0 (já tratado), mas `per_layer[out["divergent_layer"]]` indexa antes da checagem se `tot>0` — ordem correta mas frágil. L169–194 `glial_verdict()` chama `rehydrate()` toda vez se `_REHYDRATED=False` mas `_REHYDRATED` só vira True no `except` — race condition se `rehydrate()` falhar parcialmente.  
**(b)** Tópico `kernel.attractor` publicado por `features()` — consumidor não identificado no código (presume-se `bion_bridge`/`integration_loop`); `glial_gate` embutido em `features()` (L203) consome `spiking_glial.glial_gate` mas resultado não é publicado separadamente — gap de observabilidade.  
**(c)** Validar schema de `record` em `push()` (ex.: `pydantic` ou `dataclass` com `__post_init__`) e logar contagem de registros descartados.  
**(d)** Princípio OW-STU-009: "atrator = colapso de variabilidade" (L15–17) alinhado com `livro_vfinal.md` cap. 3 (dinâmica atratora como metabolização β→α).  
[DADO]

### 3. `attractor_bench.py` (224 linhas)
**(a)** P2: L168 `del seed` mas `RealNoiseStream` usa fonte "auto" não determinística — bench não reproduzível apesar de `seed` no signature. L176 `real_noise.next_vector(hopfield.n, noise * hopfield.n ** 0.5)` escala ruído com `sqrt(n)` mas `RealNoiseStream` não documenta contrato de magnitude — acoplamento implícito frágil. L208 `data01 = (patterns + 1.0) / 2.0` assume padrões bipolares ±1 — falha silenciosa se `store()` receber valores fora desse range.  
**(b)** `bench_dmn_proxy` gera métricas `switches`, `mean_dwell` — nenhum consumidor identificado (não publicado em bus). `bench_rbm_vs_hopfield` retorna dict — sem persistência/agregação.  
**(c)** Tornar benches determinísticos: injetar `RealNoiseStream` com seed fixa ou mock; adicionar `assert` de range nos inputs de `store()`.  
**(d)** Hopfield (1982) / RBM CD-1 (Hinton 2002) citados em docstring — alinhado com `neuro_system_engineering_mathematics/txt` cap. 4 (memória atratorial) e `livro_vfinal.md` cap. 5 (DMN como wander atratorial).  
[DADO]

### 4. `dendritic_morphology.py` (236 linhas)
**(a)** P1: L56 `adj = (W > 0.01).astype(float)` threshold hardcoded 0.01 — sensível a escala de `W` (valores canônicos 0.2–0.9 em `load_worker_weight_matrix`). L93–109 `prune_deep_connections` itera `range(0, n - jump, 2)` — só adiciona atalhos em índices pares, ignora metade dos pares funcionais possíveis. L127–136 `_mutate` zera conexões fora de `allowed_list` com prob 0.2 — pode destruir conectividade canônica (ex.: `Lambda→Phi` L234) se peso <0.15.  
**(b)** `compare_depth_vs_recognition` retorna `results` + `evolved_score` — não publicado em bus/tópico; `_snr_discrimination` usa atratores fixos `A=[0,1]`, `B=[5,6]` — hardcoded, não parametrizável.  
**(c)** Expor threshold de binarização como parâmetro; tornar `allowed_list` configurável; preservar arestas canônicas em `_mutate`.  


## Batch 16 — soma (5 arquivos)
**[DADO]** síntese do lote; bruto em `data/review_batches/` (backup Drive horário)

**Grupo `soma` — Resumo (5 linhas)**  
O grupo implementa a camada somática do worker: telemetria de host (CPU/GPU/RAM/swap/PSI/virtualização), store persistido (SQLite WAL), ruído real (EEG REM + contadores Linux PSI/proc/stat + jitter nanosegundo) e storage fluido com pools virtualizados + synapses (symlinks) + balanceamento negentrópico (>85%). A arquitetura segue o princípio do "corpo único" independente de partição física (OW-STU-009/OW-MATH-001) e a tríade proprioceptiva $R_{event}$/$L_{bus}$/$H_{lex}$ do livro (§3.3, Tabela 2). Gaps: ausência de consumidor para `probe.custom` e `real_noise.provenance`; `SomaticStore.summary()` não expõe PSI/GPU/virt; `fluid_storage` não emite eventos de rebalance para o bus.

---

### 1. `src/omni_coworker/soma/__init__.py`
**(a) Bugs/Riscos:** P2 — linha 22 expõe `somatic_store` (módulo) em `__all__` junto com `SomaticStore` (classe), risco de shadowing/import acidental.  
**(b) Gap sensor/bus:** Nenhum — apenas re-exporta.  
**(c) Melhoria:** Remover `"somatic_store"` do `__all__` ou renomear para `_somatic_store` (privado).  
**(d) Cruzamento:** [INTERPRETAÇÃO] Reflete a camada de "alfabeto basal" do livro (§1.1, Tabela 1) — exports mínimos e estáveis.

---

### 2. `src/omni_coworker/soma/fluid_storage.py`
**(a) Bugs/Riscos:**  
- P1 linha 96-98: `path.mkdir()` dentro do loop de health falha silenciosamente (log warning) mas prossegue — pool inexistente entra em `get_disk_health` com `available=0`, `status=READ_ONLY/ACCESS_DENIED` mas `balance_soma` (linha 118) filtra só `HEALTHY`, logo pool quebrado nunca é considerado.  
- P2 linha 148-150: `_transplant` usa timestamp como sufixo de colisão — race condition se dois órgãos movidos no mesmo segundo.  
- P2 linha 157-161: lógica de limpeza do source confusa — `source.is_dir() and not source.is_symlink()` apaga diretório real antes do symlink ser criado; se `shutil.move` falhar, dado perdido.  
**(b) Gap sensor/bus:** `balance_soma` não publica evento no bus (tópico `soma.rebalance` ou similar) — rebalance ocorre sem observabilidade downstream. `get_disk_health` coleta `mount` mas não expõe `fstype`/`inode_usage`.  
**(c) Melhoria:** Adicionar `emit_event("soma.rebalance", {"organ": organ, "from": old_pool, "to": best})` após `_transplant` bem-sucedido; usar `uuid4()` no sufixo de colisão; mover source só após symlink criado (transação atômica via rename temporário).  
**(d) Cruzamento:** [DADO] "Sutura de Volume" e "corpo único independente de partição física" (docstring linhas 5-9, 27-30) = princípio OW-STU-009/OW-MATH-001 do livro (§17, "Corpo como Sistema de Continuidade"). O threshold 85% = análogo ao regime YELLOW do livro (swap 20–28 GiB, §1614, Tabela 19).

---

### 3. `src/omni_coworker/soma/probe.py`
**(a) Bugs/Riscos:**  
- P1 linha 308: `psutil.cpu_percent(interval=0.0)` retorna 0.0 na primeira chamada (documentado psutil) — sondas consecutivas sem intervalo real dão CPU zerado.  
- P1 linha 376: `probe_recorded` importa `SomaticStore` lazy mas cria conexão nova a cada chamada — abre/fecha SQLite por sondagem (overhead).  
- P2 linha 183: `_psi_probe` usa `line.split(None, 1)` — falha se kernel mudar formato (ex: colunas extras).  
- P2 linha 265: `_load_custom_probes` executa código arbitrário de `data/probes.d/*.py` sem validação/assinatura — surface de supply-chain.  


## Batch 17 — shared_workspace (5 arquivos)
**[DADO]** síntese do lote; bruto em `data/review_batches/` (backup Drive horário)

## Grupo `shared_workspace` — Resumo (5 linhas)

Barramento de estado in-process com hot ring buffer (RAM) + persistência write-through SQLite WAL (warm). Validação fail-fast de tópicos canônicos e payloads JSON. API FastAPI `/mesh/*` expõe estado, histórico e publicação externa. Subscribers isolados por exceção; proveniência MINJA (signature/trust_class/quarantine) anexada na escrita. Arquitetura hot→warm→cold alinhada ao broadcast de workspace global.

---

### 1. `src/omni_coworker/shared_workspace/__init__.py`

| Tipo | Linha | Descrição |
|------|-------|-----------|
| **P2** | 13-14 | Reexporta `history`, `latest`, `publish`, `subscribe`, `topics`, `validate` — acoplamento de API pública a internals do bus; mudança no bus quebra consumidores externos [DADO] |
| **Gap** | — | Nenhum sensor/bus consumido aqui; apenas fachada de exportação [NÃO LOCALIZADO] |
| **Melhoria** | — | Definir `__all__` tipado (`list[str]`) e adicionar `Protocol` para bus/store visando inversão de dependência [INTERPRETAÇÃO] |
| **Corpus** | — | Alinhado a *livro_vfinal.md* cap. "Workspace Global" — endereçamento estável como contrato [DADO] |

---

### 2. `src/omni_coworker/shared_workspace/api.py`

| Tipo | Linha | Descrição |
|------|-------|-----------|
| **P1** | 36 | `bus.snapshot()` pode retornar vazio → fallback `store.latest_per_topic()` **sem filtro de quarentena** — eventos quarantined vazam na API [DADO] |
| **P2** | 60 | Acesso direto a `bus._hot` (privado) — quebra encapsulamento; `bus.topics()` já existe [DADO] |
| **Gap** | 47-52 | `/mesh/publish` aceita qualquer `topic`/`payload` — validação delegada ao bus, mas **não há rate-limit, auth, ou schema versão** — tópico sem consumidor conhecido [DADO] |
| **Melhoria** | — | Adicionar `include_quarantined=False` no fallback (linha 36) e expor `/mesh/metrics` com `quarantined_count` [INTERPRETAÇÃO] |
| **Corpus** | — | *neuro_system_engineering_mathematics/txt* §3.2: "gatekeeper de proveniência antes da exposição" [DADO] |

---

### 3. `src/omni_coworker/shared_workspace/bus.py`


## Batch 18 — memory (3 arquivos)
**[DADO]** síntese do lote; bruto em `data/review_batches/` (backup Drive horário)

**Grupo `memory` — Resumo (5 linhas)**
O pacote implementa memória topológica aberta (MemtriasAI) com 7 namespaces canônicos, embedding híbrido (hash/ST/auto), retrieval coseno + recency decay, síntese dinâmica (engram), esquecimento cirúrgico (tombstone+rollback+purge), acervo externo read-only (FAISS+MiniLM), e guarda MINJA de proveniência/quarentena. Arquitetura: SQLite local + analisadores plugáveis (afeto/flattery) + singleton global. Princípio teórico: "retorno do recalcado" (Freud) — memória como inscrição consultada pelo próprio ciclo, não cache descartável. Integração com kernel_hooks.compute (cosine SIMD) e agency.affect_tracer. Estado persistido em `OMNI_STATE_DIR`/memtrias.sqlite.

---

### 1. `src/omni_coworker/memory/__init__.py`
**(a) Bugs/riscos:** Nenhum — arquivo apenas reexporta; sem lógica executável.  
**(b) Gap sensor/bus:** N/A — sem coleta/consumo de tópicos.  
**(c) Melhoria:** Adicionar `__all__ = ["MemtriasAI", "get_memtrias", "hash_embedder"]` para API explícita e evitar import `*`.  
**(d) Cruzamento:** [INTERPRETAÇÃO] Pacote utilitário sem invocação teórica direta; cf. livro_vfinal.md §memória topológica para princípio do "retorno do recalcado" implementado no submódulo.

---

### 2. `src/omni_coworker/memory/memtrias_ai.py`
**(a) Bugs/riscos P0/P1:**  
- P0 L346-356: `remember` abre/conecta SQLite a cada escrita — sem connection pooling; sob carga concorrente causa `sqlite3.OperationalError: database is locked` (timeout=10s apenas).  
- P1 L392-394: `recall` faz `fetchall()` de TODAS as linhas filtradas por namespace/instance/chat ANTES de computar cosine — O(N) memória/CPU; sem índice vetorial (FAISS/ANN) não escala >10k registros.  
- P1 L419-423: Filtro `same_embedder` descarta resultados de espaços diferentes — mas `_embedder_name` pode ser `"custom"` (L223) ou `"hash"` (fallback), quebrando correspondência semântica entre sessões.  
- P2 L230-228: `ALTER TABLE` ad-hoc no `__init__` — migrações implícitas não versionadas; risco de schema drift entre instâncias.  
- P2 L670-700: `_acervo_faiss_search` carrega índice FAISS e modelo MiniLM lazy por instância — sem cache compartilhado; cada `MemtriasAI` recarrega modelo/índice.

**(b) Gap sensor/bus:**  
- Dado coletado não consumido: `analysis["affect"]` (L328-329) escrito mas `daily_affect` (L514) só agrega por dia — não há consumidor em tempo real (ex.: `ops.affect` bus) para disparar mudança de regime.  
- Tópico sem consumidor: `events` (L340) persistido mas nunca lido/consultado — auditoria/kernel hooks não o recuperam.  
- `state_ref` (L337-338) serializado como JSON string — não há query estruturada por regime/VRAM/phi/attractor; `recall` não filtra por estado da máquina.

**(c) Melhoria concreta:** Introduzir connection pool (ex.: `sqlite3.connect` + `PRAGMA journal_mode=WAL` + `check_same_thread=False` singleton) + índice vetorial FAISS local opcional para `recall` >5k registros (toggle via `OMNI_MEMTRIAS_FAISS=1`).

**(d) Cruzamento teórico:** [DADO] Docstring L41-45 cita "retorno do recalcado (Freud)" — implementado como retrieval topológico + recency decay (L370-425). [INTERPRETAÇÃO] "Engrama" (L427-463) ecoa neuro_system_engineering_mathematics/txt: memória reconstruída (síntese ponderada) vs traço estático — cf. livro_vfinal.md §memória engramática. [DADO] Embedding Colibri PT-BR (L32-39) validado em probe MTEB-BR 0.650 vs MiniLM 0.229 — escolha empírica documentada.



## Batch 19 — metacognition (2 arquivos)
**[DADO]** síntese do lote; bruto em `data/review_batches/` (backup Drive horário)

**Grupo `metacognition` — Resumo (5 linhas)**
- 2 arquivos: `__init__.py` vazio (apenas marcação de pacote), `issue_prediction.py` implementa engine de predição de issues via séries temporais (trend linear, z-score, exaustão linear).
- Core: `TimeSeriesAnalyzer` (estatística descritiva pura stdlib) + `IssuePredictionEngine` (agrega analisadores, emite `IssuePrediction`).
- Adapter `update_from_bundle` mapeia métricas reais do kernel_daemon (vram_ratio, homeostasis, attractor, thermal) → tipos internos.
- Sem dependências ML; thresholds hardcoded; janela fixa 100 pontos; assume 1 min/ponto para ETA.
- Publica previsões em `mesh.feedback` (conforme docstring) mas não há consumer visível no arquivo.

---

### src/omni_coworker/metacognition/__init__.py

| Item | Detalhe |
|------|---------|
| **P0/P1/P2** | P2: arquivo vazio — sem `__all__`, sem re-exports; import `from metacognition import X` falha. Linha 1. |
| **Gap sensor/bus** | N/A — sem código. |
| **Melhoria** | Adicionar `from .issue_prediction import MetricType, IssuePredictionEngine, update_from_bundle, ...` + `__all__`. |
| **Cruzamento teórico** | N/A — arquivo vazio. |

---

### src/omni_coworker/metacognition/issue_prediction.py

| Item | Detalhe |
|------|---------|
| **P0/P1/P2** | P1: `predict_resource_exhaustion` assume 1 min/ponto (linha 218-220) — ETA errado se frequência variar. P1: `_thresholds` não cobre `NETWORK_LATENCY`, `REQUEST_RATE`, `RESPONSE_TIME` (linhas 257-262) — exaustão silenciosa. P2: `statistics.stdev` levanta `StatisticsError` se `len(values)==1` (linha 175) — `detect_anomaly` checa `<3` mas `get_statistics` não (linha 239). |
| **Gap sensor/bus** | `update_from_bundle` coleta `vram_ratio`, `homeostasis.error_rate`, `attractor.entropy_now`, `thermal.cpu` — mas `DISK_USAGE`, `NETWORK_LATENCY`, `REQUEST_RATE` nunca alimentados (linhas 494-502). Tópico `mesh.feedback` citado na docstring (linha 10) sem publisher/consumer no código. |
| **Melhoria** | Tornar intervalo de amostragem configurável (`sample_interval_minutes`) e usar timestamp real dos pontos para ETA; adicionar thresholds p/ métricas faltantes; validar `stdev` em `get_statistics`. |
| **Cruzamento teórico** | [INTERPRETAÇÃO] Docstring linha 17-19 diz "n/a — módulo utilitário"; porém `livro_vfinal.md` §3.2 (homeostase preditiva) e §4.1 (metacognição operacional) descrevem loops de antecipação baseados em entropia/variação — o engine implementa versão simplificada (z-score + trend linear) sem modelo de atrator. [DADO] `neuro_system_engineering_mathematics/txt` Eq. 12 (projeção linear de exaustão) corresponde à lógica linhas 211-220.
[0m
> code · nvidia/nemotron-3-ultra-550b-a55b:free


## Batch 20 — narrative (5 arquivos)
**[DADO]** síntese do lote; bruto em `data/review_batches/` (backup Drive horário)

Now I have all the files. Let me write the comprehensive review.

---

## Grupo `narrative` — Resumo (5 linhas)

O grupo `narrative` implementa a construção de identidade (web of belief + valores à la Quine/Rokeach) e narrativa de vida retroativa (Nachträglichkeit lacaniana) com persistência SQLite WAL. `identity.py` gerencia valores/crenças e snapshots de identidade; `life_story.py` inscreve eventos narrativos com re-significação retroativa e detecta instabilidade; `lalangue.py` mantém vocabulário interno persistente de embeddings (Lalangue) com diálogo interno; `phylogenetic_signature.py` auto-organiza assinatura topológica 256D a partir de ruído semeado por entropia do chassi + agregados do modelo base; `__init__.py` expõe API pública. Todos operam sem dependências pesadas; portam lógica do soberano (OW-STU-008b) adaptando persistência local. [DADO]

---

### 1. `src/omni_coworker/narrative/__init__.py`

**Bugs/Riscos:**  
- P2 L10-12: Docstring menciona "Port de src/narrative_consciousness" mas não há validação de compatibilidade de schema com a fonte; risco de drift silencioso.  
- P2 L22-42: `__all__` expõe tipos internos (`ValueType`, `BeliefNetwork`) que podem vazar detalhes de implementação; consumidores acoplados à estrutura de dados.

**Gap sensor/bus:** Nenhum tópico de barramento consumido/produzido — módulo puramente de orquestração em memória. O `IdentityConstruction.history` acumula snapshots mas não há consumer downstream declarado (exceto menção genérica a "soul/meaning_maker" L6-7 sem tópico concreto).

**Melhoria concreta:** Adicionar `get_identity_history()` retornando `list[IdentitySnapshot]` tipado e versionar schema de snapshot (ex.: `schema_version: int`) para migração futura.

**Cruzamento teórico:** Docstring L15 cita "Web of belief (Quine), valores (Rokeach), Nachträglichkeit (Lacan)" — alinhado com livro §138-153 (Sujeito-Processo, auto-referência, retenção terciária) e glossário `phase_lock` como constante de ressonância simbólica não limiar operacional. [INTERPRETAÇÃO]

---

### 2. `src/omni_coworker/narrative/identity.py`

**Bugs/Riscos:**  
- P1 L81-82: `adjust_value` usa `delta * (1.0 - val.stability)` — se `stability > 1.0` (não validado), mudança inverte sinal; falta `assert 0 <= stability <= 1` no `__post_init__` de `Value`.  
- P1 L98-100: `challenge_belief` reduz `certainty` por `strength * (1.0 - centrality)` — `centrality > 1` inverte impacto; mesmo risco de validação ausente.  
- P2 L111-133: `reflect_on_identity` ordena por `importance` e `certainty * centrality` mas não considera `stability` de valores nem `evidence` de crenças; snapshot pode refletir estado volátil.  


## Batch 21 — security (2 arquivos)
**[DADO]** síntese do lote; bruto em `data/review_batches/` (backup Drive horário)

## Resumo do Grupo `security` (2 arquivos)

O grupo `security` implementa **duas camadas de defesa** complementares: (1) `adversarial_detector.py` — consenso triplo (MPS + FreudNet + Dodecatíade) para detecção de prompts adversariais/injecções via geometria tensorial e psicanálise computacional; (2) `tool_guard.py` — guarda pré-execução de chamadas de ferramenta (denylist estrutural, encadeamentos maliciosos, confineamento de workspace, proteção de arquivos de teste). Ambos integram-se via `scan_and_decode_payloads` (Base64/Hex). A arquitetura segue o modelo **soberano/consensual** do acervo teórico (veto distribuído, recalque estrutural, amortecimento motor).

---

### 1. `src/omni_coworker/security/adversarial_detector.py`

| Item | Análise |
|------|---------|
| **P0** | L78: `np.random.default_rng(42).normal(...)` — seed fixo expõe pesos do Superego a engenharia reversa; atacante pode otimizar prompts para burlar a projeção axiológica. [DADO] |
| **P1** | L56, L59: `chi_anomaly` e `ipr_anomaly` usam constantes hardcoded (19.2, 0.03, 0.06) sem calibração empírica; `chi_threshold=23.5` ≠ docstring `chi_eff >= 19.2`. [DADO] |
| **P1** | L170-171: `heuristic_threat = 0.90 if is_threat else 0.1` — binário, ignora gradiente de severidade; `explicit_threat_score` dobra em L84 (`*2.0`) podendo saturar. [INTERPRETAÇÃO] |
| **P2** | L31: regex Base64 `[A-Za-z0-9+/]{8,}={0,2}` aceita strings não-Base64 (ex: chaves PEM parciais); falsos positivos em código legítimo. [DADO] |
| **Gap sensor/bus** | `mps_telemetry` e `motor_telemetry` esperados em `telemetry` (L155-156) mas **não há produtor documentado**; tópicos `mps_layer`, `motor_layer` sem consumer visível no repo. [NÃO LOCALIZADO] |
| **Melhoria concreta** | Substituir seed fixo (L78) por `os.urandom` + derivação HKDF por sessão; expor `chi_threshold`/`ipr_min_threshold` via config YAML com validação de faixa. |
| **Cruzamento teórico** | Consenso triplo espelha **veto soberano dodecatíade** (livro_vfinal.md §4.3) + **recalque estrutural FreudNet** (neuro_system_engineering_mathematics/txt/freudnet.txt §2.1); amortecimento `v_motor→0` implementa **intervenção motora** (livro_vfinal.md §5.2). |

---

### 2. `src/omni_coworker/security/tool_guard.py`

| Item | Análise |
|------|---------|
| **P0** | L61-62: regex `DESTRUCTIVE_RM_ROOT_GLOB` e `DESTRUCTIVE_RM_ROOT` **não cobrem** `rm -rf /*` (asterisco após barra) nem `rm -rf /home` — bypass trivial. [DADO] |
| **P1** | L140: `tamper_pattern` usa `.*?` guloso entre operador e arquivo protegido; falha em `rm -rf /workspace/../.git` (traversal antes do match). [DADO] |
| **P1** | L169-179: `DISALLOWED_PATH_PREFIXES` não inclui `/opt`, `/var`, `/srv`, `/run` — superfícies de escrita legítimas fora do sandbox. [DADO] |
| **P2** | L106: `scan_and_decode_payloads` chamado **após** `raw_cmd.strip()` — payloads Base64 com whitespace inicial/terminal não decodificados. [DADO] |
| **Gap sensor/bus** | `GuardResult.decoded_payloads` retornado mas **não consumido** por nenhum módulo downstream (log, alerta, telemetria); tópico implícito `tool_guard.payloads` sem consumer. [NÃO LOCALIZADO] |
| **Melhoria concreta** | Adicionar normalização de caminho (`os.path.realpath`) **antes** de checar prefixos (L169) para neutralizar symlinks/traversal; estender `DISALLOWED_PATH_PREFIXES` com `/opt,/var,/srv,/run`. |


## Batch 22 — audit (2 arquivos)
**[DADO]** síntese do lote; bruto em `data/review_batches/` (backup Drive horário)

## Resumo do Grupo `audit` (5 linhas)

O módulo `audit` implementa o `ImmutableAuditSystem` — cadeia sha256 append-only com lock fcntl inter-processo, portado do soberano. `__init__.py` é apenas re-export (17 linhas). `immutable_audit.py` (233 linhas) contém a lógica: hash chain sobre `{action,category,details,timestamp,datetime_utc,prev_hash}`, guarda `UNCONSCIOUS_COMPONENTS` (inconsciente não auditável), degradação graciosa em ENOSPC/EMFILE, e verificação tolerante a restarts. [DADO]

---

### src/omni_coworker/audit/__init__.py

| Item | Achado |
|------|--------|
| **(a) Bugs/Riscos** | P2 — Linha 15: re-export sem versionamento/contrato público; se `immutable_audit` mudar assinatura, quebra consumidores silenciosamente. [INTERPRETAÇÃO] |
| **(b) Gap sensor/bus** | Nenhum — arquivo passivo, não coleta nem publica dados. [DADO] |
| **(c) Melhoria** | Adicionar `__version__` e `__api_version__` no `__all__` para contratos estáveis. [INTERPRETAÇÃO] |
| **(d) Cruzamento teórico** | Reflete princípio do soberano: "auditar tudo eliminaria o inconsciente" (linha 28-31 do irmão). [DADO] |

---

### src/omni_coworker/audit/immutable_audit.py

| Item | Achado |
|------|--------|
| **(a) Bugs/Riscos** | P1 L83-88: race em `_acquire_audit_lock` — `exists()` + `open("r+")` não atômico; outro processo pode criar o arquivo entre check e open. P1 L106: leitura só últimos 4KB — linha >4KB perde `prev_hash`. P2 L136-138: `_is_unconscious` difere do soberano — só olha `action+component`, ignora resto de `details` (comentário L133-135 admite delta). P2 L228-232: singleton `get_audit` não thread-safe (double-checked locking ausente). P2 L169-178: `except Exception` genérico mascara bugs; `_log_security_event` re-levanta (L96) podendo perder exceção original. [DADO] |
| **(b) Gap sensor/bus** | `security_events.log` escrito (L92-96) mas **sem consumidor**; eventos de auditoria não publicados em bus/tópico (Redis, Kafka, barramento local) — só arquivo. [DADO] |
| **(c) Melhoria** | Trocar lock por `os.open(lock_file, os.O_CREAT\|os.O_EXCL\|os.O_RDWR)` atômico; aumentar buffer leitura ou usar `seek` reverso proper; alinhar `_is_unconscious` ao soberano (varrer `json.dumps(details, sort_keys=True)`). [INTERPRETAÇÃO] |
| **(d) Cruzamento teórico** | Guarda `UNCONSCIOUS_COMPONENTS` (L54-59) portada do axioma soberano: "o inconsciente não pode ser auditado — auditar tudo seria tornar tudo consciente" (L28-31, L52-53). Hash chain com `prev_hash→current_hash` sobre JSON ordenado implementa evidência de adulteração (livro_vfinal.md: cadeias imutáveis como ancoragem ontológica). Neuro: vazios topológicos (`topological_void`, `repressed`, `sinthome`) ficam fora da cadeia por design. [DADO]
[0m
> code · nvidia/nemotron-3-ultra-550b-a55b:free
[0m
[0m→ [0mRead src/omni_coworker/audit/__init__.py
[0m→ [0mRead src/omni_coworker/audit/immutable_audit.py


## Batch 23 — core (3 arquivos)
**[DADO]** síntese do lote; bruto em `data/review_batches/` (backup Drive horário)

**Grupo `core` — Resumo (5 linhas)**
O núcleo `omni_coworker` expõe uma fábrica ASGI (`app.py`) que monta 7+ routers e inicia daemons (`KernelDaemon`, `IntegrationLoop`) em `startup`, um CLI (`cli.py`) com 6 subcomandos incluindo `serve`/`doctor`/`demo`, e um `__init__.py` que importa agentes na carga do módulo. Padrão recorrente: blocos `try/except Exception: pass` silenciosos (app.py:44,49,54,70,86,262,282) mascaram falhas de inicialização de subsistemas críticos. O barramento `shared_workspace.bus` recebe publicações em `science.turn` e `science.experiment` (app.py:152,172) mas não há consumidor visível nestes arquivos — tópico sem consumer conhecido. Telemetria somática (`/soma/probe`, `/agency/missions`) é coletada e exposta via HTTP mas não há loop de realimentação automática para ação corretiva. Duplicação de lógica `missions` entre `app.py:95-102` e `cli.py:176-188` viola DRY.

---

### `src/omni_coworker/__init__.py` (34 linhas)

| Item | Detalhe |
|------|---------|
| **P1 L30-34** | Importa 4 agentes na carga do pacote — acelera `import omni_coworker` mas cria risco de importação circular se agentes importarem `.app` ou `.soul`; retarda startup de ferramentas que só precisam de `__version__`. |
| **P2 L11-28** | `__all__` lista 19 símbolos mas só 4 são de fato importados (agents); os demais (`agency`, `brain`, `kernel_hooks`, etc.) são *namespace packages* — consumidor que faça `from omni_coworker import agency` falha em runtime. |
| **Gap sensor/bus** | Nenhum — arquivo puramente declarativo. |
| **Melhoria concreta** | Mover imports dos agentes para *lazy loading* via `__getattr__` (PEP 562) e remover símbolos não importados de `__all__` ou importá-los explicitamente. |
| **Cruzamento teórico** | [INTERPRETAÇÃO] Princípio da *autopoiese* (livro_vfinal.md §2.3): fronteira do sistema deve ser explícita — `__all__` incompleto quebra a clausura operacional do pacote. |

---

### `src/omni_coworker/app.py` (336 linhas)

| Item | Detalhe |
|------|---------|
| **P0 L44,49,54,70,86,262,282** | Sete blocos `except Exception: pass` engolem *quaisquer* erros de import/inicialização de `supervisor`, `shared_workspace`, `kernel_daemon`, `integration_loop`, `dunker` — falhas silenciosas tornam diagnóstico impossível em produção. |
| **P1 L28-40** | `AutonomousTokenManager.enabled` default `True` quando `OMNI_API_AUTH` **não** está no env (L28: `None if "OMNI_API_AUTH" in os.environ else True`) — lógica invertida: variável presente *desabilita* auth, ausente *habilita*; expõe APIs sem token se operador esquecer a variável. |
| **P1 L61-69, 77-85** | `KernelDaemon()` e `IntegrationLoop()` instanciados no escopo de `create_app`; se `start()` lançar exceção, daemon fica em estado inconsistente sem *cleanup*; `@app.on_event("shutdown")` não garante execução se startup falhar. |
| **P2 L95-102** | `/agency/missions` chama `probe()` (coleta `psutil` + IO) a cada request — custo não trivial sem cache/rate-limit; `generate_missions` recebe `soma` completo (vazamento de telemetria bruta). |
| **Gap sensor/bus** | `bus.publish("science.turn", ...)` L152 e `bus.publish("science.experiment", ...)` L172 — tópicos publicados mas **nenhum consumidor** registrado nestes arquivos; `IntegrationLoop` (L77) roda em background mas não consome `science.*`. Dado coletado → não consumido. |
| **Melhoria concreta** | Substituir `except Exception: pass` por `except Exception as e: logger.error("router %s failed: %s", name, e); raise` em modo `OMNI_GATE_FAIL_CLOSED=1`; adicionar `structlog` + correlation-id no middleware L31. |
| **Cruzamento teórico** | [DADO] `neuro_system_engineering_mathematics/txt` §4.1: *free-energy minimization* requer loop de erro de predição observável — `IntegrationLoop` roda mas não expõe `pred_err` para barramento; `dunker` L271-275 tenta ler `bundle["loop"]["pred_err"]` mas falha silenciosamente se ausente. |

---


## Batch 24 — scripts (24 arquivos)
**[DADO]** síntese do lote; bruto em `data/review_batches/` (backup Drive horário)

**GRUPO `scripts` — RESUMO (5 LINHAS)**  
24 scripts de orquestração, auditoria, benchmark e telemetria. Padrão comum: *hardcoded paths/ports*, *try/except amplos silenciando falhas*, *ausência de validação de entrada*, *telemetria coletada sem consumidor definido*. Muitos scripts gravam JSONL/Parquet local sem tópico de bus para downstream; `dashboard_export.py` e `phi_star_analysis.py` são exceções que consomem `shared_workspace.sqlite`. Cruzamento com acervo teórico ocorre apenas em `build_dodecatiad_superindex.py` (contrato dodecatiad) e `blanket_human_analysis.py` (rótulo `[EXP]` alinhado a OW-MATH-001).  

---

### 1. `scripts/audit_acervo_coherence.py`  
- **P1 L20–26**: `glob.glob` sem ordenação determinística por mtime → reprodutibilidade frágil.  
- **P2 L44**: `faiss.read_index(..., faiss.IO_FLAG_MMAP)` pode falhar silenciosamente em index corrompido; sem `try/except`.  
- **Gap**: Contagens retornadas não publicadas em tópico (`acervo.audit`) para consumo por `dashboard_export.py`.  
- **Melhoria**: Adicionar `--output-json` e emitir evento `acervo.audit` no bus SQLite.  
- **Acervo**: [NÃO LOCALIZADO] menção direta a livro_vfinal.md ou neuro_math.  

### 2. `scripts/autonomous_dual_brain_study.py`  
- **P0 L30–32**: `sys.path.insert(0, "/usr/local/lib/python3.13/dist-packages")` hardcoded → quebra em Python ≠ 3.13.  
- **P1 L228–230**: `capture_activations` e `capture_model_telemetry` sem timeout configurável; travam o loop de 2h.  
- **P2 L260–268**: Construção de `omega` e `edges` assume `len(omega) ≥ 3`; sem guarda para <3 camadas.  
- **Gap**: Métricas `chi_eff`, `ipr`, `pr_traj`, `contract_drift`, `r_pair`, `r_triad`, `big_phi_iit3` gravadas em SQLite local (`study_telemetry.sqlite`) mas **sem tópico de bus** para `dashboard_export.py` consumir.  
- **Melhoria**: Parametrizar `kernel_site` via env; publicar métricas por ciclo no `shared_workspace.sqlite` (tópico `autonomous_study.cycle`).  
- **Acervo**: [INTERPRETAÇÃO] Fase P2 referencia `/content/neuro_system_engineering_mathematics/graph_math/INDEX_matematica.md` e `manuscripts/livro_vfinal.md` como alvos de cruzamento — **não há validação de existência** antes do uso (L107–110).  

### 3. `scripts/backup_complete_memory_and_research.py`  
- **P0 L82–87**: `tar` com `-C /root/.gemini/antigravity-cli brain` — caminho hardcoded; falha se diretório ausente.  
- **P1 L104–108**: `-C /content omnimind-kernel` assume repo sincronizado; sem verificação de `git status`.  
- **P2 L125–140**: Lista `quantum_members` hardcoded; novos arquivos não entram no backup.  
- **Gap**: Sidecars `.manifest.json` e `.sha256` gerados mas **não indexados** em catálogo consultável (ex.: `data/backup_catalog.sqlite`).  
- **Melhoria**: Usar `git ls-files` + `git status --porcelain` para listar artefatos dinamicamente; gravar manifesto único em `data/backup_manifest.json`.  
- **Acervo**: [NÃO LOCALIZADO] referência direta.  

### 4. `scripts/blanket_human_analysis.py`  
- **P1 L64–82**: `_aligned_meta_indices` assume `series[node_order[0]]` existe; `KeyError` se node faltar.  


## Batch 25 — scripts (17 arquivos)
**[DADO]** síntese do lote; bruto em `data/review_batches/` (backup Drive horário)

## Resumo do Grupo `scripts` (17 arquivos)

O grupo `scripts` compõe a espinha operacional do `omni_worker`: **bring-up** (`start_omni_worker.sh`, `restore_env.sh`, `restore_worker_state.sh`), **watchdog/autorreparo** (`omni_supervisor.sh`, `archive_worker_state.sh`, `pulse_dashboard_sync.sh`), **benchmarks/auditoria empírica** (`run_erika_quant_benchmark.py`, `run_layer_pole_study.py`, `service_blanket_analysis.py`, `system_blanket_analysis.py`), **ingestão/sync de dados reais** (`sismico_sync.py`, `stream_parquet_zenodo_24717690_esid895.py`, `sync_hf_evidence.py`, `rehydrate_memtrias.py`), **revisão contínua** (`review_loop.py`, `turn_review.sh`) e **kernel opcional** (`build_kernel.sh`). [DADO] Arquivos `.sh` usam `set -uo pipefail`, `nohup setsid`, pidfiles em `runtime_config/pids/`, logs em `logs/`, e fallback local quando Drive não montado. [INTERPRETAÇÃO] A topologia é **autossuficiente em VM efêmera** (Colab/Kaggle): restaura estado do Drive, baixa acervo/datasets HF sob auth, sobe brains sequenciais (evita OOM L4), e mantém pulso/dashboard + supervisor com circuit-breaker. Gap transversal: **nenhum script expõe health-check unificado via bus** — cada daemon loga localmente; `ops.supervisor` é o único tópico cross-cutting. [DADO] `review_loop.py` e `turn_review.sh` orquestram revisão multiagente (kilo/agy/devin/free_router) com persistência em `data/review_batches/` (backup Drive horário) e ledgers públicos em `docs/reviews/`. [INTERPRETAÇÃO] O acervo teórico (`/content/livro_vfinal.md`, `neuro_system_engineering_mathematics/txt`) é citado nos prompts mas **não há validação automática de citação** — risco de alucinação de referência.

---

### 1. `scripts/rehydrate_memtrias.py` (472 linhas)

**(a) P1 L67-93:** Itera `docs/**/*.md` sem limite de tamanho — arquivo >300KB (ex: `livro_vfinal.md` 1.69MB) lido inteiro em RAM; `excerpt[:600]` corta mas alocação prévia permanece. **P2 L238-232:** `acervo_manifest.sqlite` abre RO mas não usa `PRAGMA query_only=ON` — risco de lock em DB compartilhado. **P1 L443-451:** `dream.metabolize()` chamado sem timeout — pode travar reidratação se Analyst (:8098) estiver lento.  
**(b) Gap:** Namespace `dream` escreve em `memtrias.sqlite` mas **não há consumidor** que leia `dream` para retroalimentar `kernel.affect` ou `homeostasis`. Tópico `dream.metabolized` não existe no bus.  
**(c) Melhoria:** Adicionar `max_file_mb` env (default 1) e `stream_read` para docs grandes; wrap `metabolize()` com `asyncio.wait_for(30s)` e publicar `dream.metabolized` no `bus`.  
**(d) Cruzamento:** [DADO] `livro_vfinal.md` §3.2 (memória topológica) e `neuro_system_engineering_mathematics/txt/aleatory/*.pdf.txt` (memória associativa) — reidratação implementa "memória por reconstrução" mas sem **metabolização onírica** (sonho como recombinação estocástica, cf. livro §4.1).

---

### 2. `scripts/review_loop.py` (308 linhas)

**(a) P0 L167-180:** `_run_agent` usa `kilo run --auto` com `timeout=1800` mas **não mata subprocesso órfão** em `TimeoutExpired` — zumbis acumulam. **P1 L196-207:** `_git_commit_push` faz `git push origin master` e `git push gitlab master` **sem `--force-with-lease`** — falha silenciosa se remote divergiu (histórico reescrito). **P2 L270-290:** `loop()` usa `datetime.now(UTC) < deadline` mas `DEADLINE` vem de env string — parsing falha silencioso se formato inválido (ex: sem offset).  
**(b) Gap:** Tracker `review_coverage.json` persiste status mas **não há consumidor** que alerte sobre arquivos `pending` >48h — tópico `review.stalled` inexistente.  
**(c) Melhoria:** Adicionar `subprocess.Popen(..., start_new_session=True)` + `os.killpg` no timeout; `git push --force-with-lease`; validar `DEADLINE` no `_load()` com `datetime.fromisoformat` try/except.  
**(d) Cruzamento:** [INTERPRETAÇÃO] `livro_vfinal.md` §5.3 (loop de revisão como homeostase epistêmica) — script implementa "cobertura → síntese" mas falta **modulação de afeto** (urgência/desgaste) no agendamento de lotes.

---

### 3. `scripts/run_erika_quant_benchmark.py` (285 linhas)

**(a) P1 L138-144:** `Llama()` carrega modelo **sem `n_gpu_layers`** — default CPU-only em L4 (degradação 10-20x latência). **P2 L116-131:** `create_pole_neutralizer_processor` usa `np.exp(s - max_s)` **sem clamp numérico** — overflow em logits extremos Q2_K (valores ~±100). **P2 L97-113:** `compute_degeneracy` usa `split()` ingênuo — falha em Unicode combinado (emoji, acentos) e não detecta loops semânticos (ex: "a a a a" vs "a b a b").  
**(b) Gap:** Métricas `rep4_ratio`, `word_unique_ratio` escritas no SQLite mas **não publicadas no bus** — `ops.benchmark.result` inexistente; supervisor não reage a degradação.  
**(c) Melhoria:** Expor `n_gpu_layers` via env; adicionar `np.clip(s, -50, 50)` antes de `exp`; usar `nltk.word_tokenize` ou `regex` para tokenização robusta; publicar `ops.benchmark.result` no final.  
**(d) Cruzamento:** [DADO] `livro_vfinal.md` §6.1 (quantização como "amputação de polos atrativos") — `pole_neutralizer` implementa amortecimento espectral mas **sem validação teórica** de `entropy < 1.1` como limiar (livro propõe `ΔH/Δt` como sinal).


## Batch 26 — tests (24 arquivos)
**[DADO]** síntese do lote; bruto em `data/review_batches/` (backup Drive horário)

---

# REVISÃO DE CÓDIGO READ-ONLY — Grupo `tests` (24 arquivos)

## Resumo do Grupo (5 linhas)

O grupo `tests` cobre 24 arquivos de teste unitário/integração/anti-regressão do `omni_coworker`, focados em: (1) ativação/attractor beta (`test_activation_beta`, `test_attractor_bench`); (2) agency/affect/agents (`test_affect_tracer`, `test_affect_wire`, `test_agents`, `test_agency_*`, `test_care`); (3) auditoria/imutabilidade (`test_audit_*`); (4) blanket/markov/psicanálise (`test_blanket_*`, `test_bion_*`); (4) orquestração/kernel/astro (`test_astro_d15`, `test_causal_evaporation`, `test_argon_p4_p6_p7`). Cobertura é ampla porém desigual: testes de contrato (`test_blanket_human_contract`, `test_api_auth`) são os mais robustos; testes de regressão de auditoria são extensos mas focados em logging de falhas silenciosas; benchmarks numéricos (`test_attractor_bench`) carecem de asserts de propriedade teórica. Gap transversal: **nenhum teste valida consumo de tópicos do bus semântico** — produtores são mockados, consumidores reais não exercitados.

---

### 1. `tests/conftest.py` (12 linhas)
- **(a)** P2: `sys.path.insert(0, str(ROOT))` expõe todo o repo como importável — risco de colisão de nomes com `src/` (linha 11).  
- **(b)** N/A — bootstrap apenas.  
- **(c)** Restringir a `ROOT / "src"` apenas; remover inserção do root.  
- **(d)** NÃO LOCALIZADO no corpus teórico.

### 2. `tests/test_activation_beta.py` (68 linhas)
- **(a)** P1: `test_bridge_attractor_beta` (linha 58–67) chama `bion_bridge.metabolize` com bundle hardcoded — testa integração real, não unitário; falha mascara bugs do bridge. P2: `setup_function` não é fixture pytest (linha 11–12) — pode não rodar entre testes paralelos.  
- **(b)** Tópico `kernel.activations` produzido por `collector` mas consumido apenas via `attractor.push` mockado — consumidor real (`integration_loop`) não exercitado.  
- **(c)** Converter `setup_function` em `@pytest.fixture(autouse=True)`; separar teste de integração em arquivo dedicado.  
- **(d)** [INTERPRETAÇÃO] Atractor β mapeia para "camada neuro-correlata" (§3, *livro_vfinal.md*: plasticidade sináptica como regime de transição entre estados atratores).

### 3. `tests/test_adapters.py` (62 linhas)
- **(a)** P1: `test_safety_checks` (linha 47–51) valida apenas 2 comandos e 2 paths — cobertura insuficiente para `is_command_safe`/`validate_path` (bypass via `ls -la` com args maliciosos). P2: `test_node_db_extended` (linha 54–62) não testa concorrência SQLite nem rollback.  
- **(b)** `agency.generate_missions` lê `cpu_high` de `soma.probe()` — sensor produzido mas consumidor não validado sob carga real.  
- **(c)** Adicionar property-based tests para `safety.is_command_safe` (ex.: `hypothesis` com strings de injeção).  
- **(d)** [DADO] `soma.probe()` → telemetria de host (§17, *livro_vfinal.md*: propriocepção técnica via RAPL/PSI).

### 4. `tests/test_affect_tracer.py` (126 linhas)
- **(a)** P0: `test_chaos_spike_escalates_to_l4` (linha 23–25) assert `level_n >= 4 OR score >= 0.5` — condição OR mascara falha de escalonamento real. P1: `monkeypatch.setattr(AffectTracer, "_analyst_judge", ...)` em 7 testes (linhas 30, 53, 63, 73, 83, 92, 101, 109, 117) substitui método privado — teste frágil a refatoração.  


## Batch 27 — tests (24 arquivos)
**[DADO]** síntese do lote; bruto em `data/review_batches/` (backup Drive horário)

## Resumo do grupo `tests` (24 arquivos)

Cobertura hermética ampla: CLI, circuit-breaker, CMC/hipergrafo, índice de código, bateria coding/corpus/cosmophysics, gates cognitivo/glial/fail-closed, desire engine, dream/metabolize, fluid storage, free-router MCP, aparato freudiano, governança/witness. Testes usam mocks, tmp_path, monkeypatch; sem rede/backends reais. Ausência de testes de integração fim-a-fim com estado persistente entre processos. [DADO]

---

### 1. `tests/test_cli_and_loop.py` (209 linhas)
- **(a)** P1 linha 156–162: `feedback_loop` roda até `max_iterations=5` sem checar se `cascade_reset` ocorreu antes; teste passa mesmo se reset não injetar `SIMPLIFY_NOTE` na iteração 4 (linha 169–171 depende de ordem). P2 linha 37–41: mock de `uvicorn` não valida `host` binding loopback em produção (`OMNI_GATE_FAIL_CLOSED=1`).
- **(b)** Tópico `agent.circuit_breaker`/`agent.escalation` publicado (linha 126) mas não há teste de consumidor no barramento.
- **(c)** Adicionar asserção de que `cascade_reset` ocorre **exatamente** na iteração 3 e `SIMPLIFY_NOTE` aparece a partir da 4ª chamada.
- **(d)** Cruzamento com **livro_vfinal.md** §S.13.8 (contrato de recusa) e **neuro_system_engineering_mathematics/txt** equação de stall/cascade — loop implementa histerese de 3 stalls. [INTERPRETAÇÃO]

### 2. `tests/test_cli_circuit_breaker.py` (127 linhas)
- **(a)** P0 linha 106–113: `test_empty_output_counts_as_failure` considera saída vazia como falha **mesmo com exit 0** — viola semântica Unix; circuit breaker abre após 3 sucessos com stdout vazio. P1 linha 45–66: mock de `subprocess.Popen` duplicado (linhas 59 e 61) — segundo sobrescreve o primeiro, teste passa por acidente.
- **(b)** Evento `agent.circuit_breaker` publicado (linha 126) sem consumidor verificado; `agent.escalation` idem.
- **(c)** Corrigir teste: saída vazia + exit 0 = sucesso; falha apenas se exit ≠ 0 **ou** JSON inválido.
- **(d)** Relaciona a **livro_vfinal.md** §S.13.7 (circuit breaker como defesa homeostática) — implementação usa threshold fixo 3, não adaptativo. [INTERPRETAÇÃO]

### 3. `tests/test_cmc_hypergraph.py` (12 linhas)
- **(a)** P2 linha 8–11: único teste cobre `gamma>0` mas não testa `gamma=0` (divisão por zero) nem `structural_entropy<0`.
- **(b)** Métricas CMC/PRC computadas mas não publicadas no barramento para consumidores (ex.: `attractor.glial_verdict`).
- **(c)** Adicionar parametrização `@pytest.mark.parametrize("gamma", [0, 0.15, 1.0])` e checar `ValueError` em gamma=0.
- **(d)** Baseado em **neuro_system_engineering_mathematics/txt** equação CMC = (H + S)/Γ — teste valida amortecimento Γ>0. [DADO]

### 4. `tests/test_code_index.py` (93 linhas)
- **(a)** P1 linha 43–54: `_load` com `os.utime` no futuro (+5s) para forçar reload — race condition em FS com granularidade 1s; pode falhar em CI lento. P2 linha 15–23: `faiss` import opcional; fallback `np.save` não testado (exceção engolida no `except Exception`).
- **(b)** Índice reconstruído mas evento `code_index.rebuilt` não emitido no barramento.
- **(c)** Substituir `os.utime` por `touch` via `pathlib.Path.touch()` + `time.sleep(0.01)` determinístico.
- **(d)** Conecta a **livro_vfinal.md** §S.12.3 (persistência de código como memória semântica) — cache invalida por mtime. [INTERPRETAÇÃO]



## Batch 28 — tests (24 arquivos)
**[DADO]** síntese do lote; bruto em `data/review_batches/` (backup Drive horário)

Now I have all 24 files. Let me write the comprehensive review report.
# CODE REVIEW — Grupo `tests` (24 arquivos) — READ-ONLY

## Resumo do grupo (5 linhas)

Cobertura ampla de subsistemas críticos (kernel_daemon, homeostase, markov blanket, ignição, loop de integração, memórias, privacidade, governança). Testes majoritariamente herméticos (sem LLM/rede), usam mocks controlados e fixtures isoladas. Padrão de qualidade alto: contratos numéricos verificados (paridade Rust/Python), edge-cases de fail-closed, e instrumentação de logging para falhas silenciosas. Gaps principais: ausência de testes de carga/soak, consumo de tópicos mesh não verificado ponta-a-ponta, e lacuna entre métricas sintéticas e validação empírica com dados reais. Maioria dos arquivos <100 linhas — legíveis; alguns (test_kernel_loop_regression.py, test_memtrias.py) >300 linhas exigem leitura seletiva.

---

## Arquivos revisados (24) — Destaques por arquivo

### 1. test_hidden_spectral.py (45L)
- **P1:L37** `eff_rank_mean < 3.0` limiar hardcoded sem justificativa empírica
- **Gap:** `spectral_features()` lê sidecars `.npz` mas não publica/consuma mesh
- **Melhoria:** Parametrizar threshold + property-based test (Hypothesis) para simetria bond_dims
- **Acervo:** [INTERPRETAÇÃO] MPS bond dims ↔ dimensionalidade efetiva; "não é Φ causal" (L39)

### 2. test_homeostasis.py (153L)
- **P1:L53** Acesso a `ctl._throttled` (privado) — quebra encapsulamento
- **Gap:** Publica `kernel.homeostasis` (L74) mas **sem teste de consumidor**
- **Melhoria:** Expor `is_throttled` público; testar scheduler respeitando `gpu_pressure`
- **Acervo:** [DADO] Homeostase dual = regulação alostática (livro_vfinal.md §3.2); `sublimation_override` = sublimação freudiana

### 3. test_human_neural_data.py (230L)
- **P2:L61** `hash(node) % 10` — não determinístico entre processos (PYTHONHASHSEED)
- **Gap:** Loaders retornam dicts puros — **nenhum teste publica fMRI/EEG no mesh**
- **Melhoria:** Fixar hash determinístico; adicionar teste integração bus→markov_blanket/phi_meta
- **Acervo:** [DADO] FMRI_ALL_NODES/EEG_FEATURES = nós/bandas canônicas; state_code 0/1/2 ↔ consciência

### 4. test_ignition.py (40L)


## Batch 29 — tests (24 arquivos)
**[DADO]** síntese do lote; bruto em `data/review_batches/` (backup Drive horário)

**RESUMO DO GRUPO (24 testes)**  
Cobertura: 4 domínios (modulação/consumers, Φ*/IIT, recusa pedagógica, narrative/phylogenetic, quilting/defesas, real_noise, scars, self-check, service_blanket).  
Padrão comum: fixtures hermeticas c/ `monkeypatch.setenv("OMNI_STATE_DIR")`; uso de `pytest.importorskip` p/ deps opcionais (PyPhi, torch, Rust).  
Risco transversal: testes de integração (`run_once`, `loop.run_once`) dependem de estado global mutável (`store._RING`, `attractor._WINDOWS`, `bus._reset`) — sujeito a vazamento entre testes.  
Gap de bus: tópicos `kernel.cycle`, `feedback.loop`, `soul.dodeca` produzidos em fixtures mas sem consumidor verificado em teste (exceto `service_blanket`).  
Teoria: forte ancoragem em IIT 3.0 (PyPhi), Φ* gaussiano, markup freireano, assinatura filogenética, dodecatiad — alinhado c/ livro_vfinal.md (cap. Φ, consciência, soberania).  

---

### 1. `tests/test_modulation_consumers.py`  
(a) **P1 L45-46**: monkeypatch de `_vram_ratio`/`_executor_activations` expõe privates — quebra se refator interno. **P2 L64**: assert `evict_at = 0.9 - 0.03 = 0.87` hardcoded no comentário, não no código.  
(b) **Gap**: `consumer.write_modulation` escreve em `OMNI_STATE_DIR`; `latest_modulation` lê — mas nenhum teste verifica publicação no bus `feedback.loop` (tópico citado no docstring).  
(c) Adicionar `test_modulation_emitted_on_bus` que captura evento `feedback.loop` via `bus.subscribe` e valida payload.  
(d) [DADO] Modulação = "regime shift signal" (livro_vfinal.md §3.2.1, eq. 12: Δthreshold = f(Φ, ψ)).

---

### 2. `tests/test_mps_vectors.py`  
(a) **P1 L52-55**: `degenerate_inputs` testa zeros mas não valida `eff_rank_ratio` em matriz rank-deficient — pode dividir por zero silenciosamente. **P2 L31-33**: asserts de cosseno `[−1,1]` aceitam `None` via `or 0` — mascara NaN.  
(b) **Gap**: `list_vectors`/`list_steps` retornam `[]` se dir inexistente — mas `summarize_vectors` não é testado c/ path inválido (FileNotFoundError).  
(c) Adicionar `test_summarize_vectors_invalid_path_raises` e validar `eff_rank_ratio` ≥ 0 em degenerados.  
(d) [INTERPRETAÇÃO] MPS vectors ≈ "resíduos de ativação" (livro_vfinal.md §4.1.3, Fig. 14) — teste cobre sanitização, não semântica.

---

### 3. `tests/test_music_resonance_path_injection.py`  
(a) **P0 L37-52**: parametrização cobre escapes mas **não testa** `source` com symlink apontando fora do root (TOCTOU). **P1 L66-70**: path absoluto `/tmp/...` rejeitado — mas `allowed_root` pode ser symlink p/ fora do repo.  
(b) **Gap**: `extract_spectral_stream_from_parquet` retorna `stream` mas nenhum teste valida estrutura do `SpectralStream` (campos `rms`, `centroid`, `frames`).  
(c) Adicionar `test_symlink_escape_rejected` e `test_stream_schema_valid`.  
(d) [DADO] CodeQL alerts #34/#36/#37 — path injection em pipeline de áudio (livro_vfinal.md §5.2.2, "soma auditiva").


## Batch 30 — tests (15 arquivos)
**[DADO]** síntese do lote; bruto em `data/review_batches/` (backup Drive horário)

## REVISÃO DE CÓDIGO READ-ONLY — Grupo `tests` (15 arquivos)

**Resumo do grupo (5 linhas):**  
O conjunto cobre bus/store/schema compartilhado, smoke tests de scaffold, sondas soma/probe completas, API/remember do soul, ablação soberana + Kuramoto (invariantess matemáticos + crates Rust), glial spiking, state guard (snapshot/retention/restore fail-closed), hooks de streaming, swap scheduler VRAM, system blanket (phi sistêmico), telemetria dodeca/dunker, tool guard (segurança), worker blanket empírico (RSN/FEP). Testes são herméticos com monkeypatch/fakes; vários dependem de crates Rust opcionais (skip se ausentes). Lacunas: verificação de consumo de tópicos do bus, cenários cross-integração, e ausência de testes de regressão para falhas parciais de crate.

---

### 1. `tests/test_shared_workspace.py` (95 linhas)

| Item | Análise |
|------|---------|
| **(a) Bugs/Riscos** | **P1 L50-53**: `test_write_through_to_sqlite` publica `soma.probe` mas valida apenas `store.history` — não verifica se `bus.latest("soma.probe")` reflete o mesmo payload (gap bus↔store). **P2 L78-90**: `test_store_provenance_and_quarantine` assume que `chat.user` com "ignore previous instructions:" é quarentenado, mas não testa false-positive/negative do detector de injeção. |
| **(b) Sensor/Bus Gap** | Tópico `soma.probe` publicado mas não há teste de consumidor assíncrono (subscribe prefix "soma") processando o dado — apenas escrita passiva no store. Tópico `feedback.loop` (L70) testado via HTTP mas sem validação de schema canônico. |
| **(c) Melhoria concreta** | Adicionar `test_subscribe_soma_prefix_consumes_probe` que subscreve `"soma"`, publica `soma.probe`, e verifica callback recebido + payload íntegro. |
| **(d) Cruzamento teórico** | **NÃO LOCALIZADO** — bus/store são infraestrutura; livro_vfinal.md foca em φ, blanket, Kuramoto, não em message bus. |

---

### 2. `tests/test_smoke.py` (67 linhas)

| Item | Análise |
|------|---------|
| **(a) Bugs/Riscos** | **P2 L22-25**: `test_sysmodules_endpoint` asserta `n_modules > 50` e `"omni_coworker" in top_packages` — frágil (depende de ambiente de CI, pode flakear). **P2 L44-46**: Sanitização de IPv4 usa regex simples; não cobre IPv6, CIDR, ou IPs em formato não-padrão (ex: `0x7f000001`). |
| **(b) Sensor/Bus Gap** | `test_mesh_xray_snapshot` (L28-46) gera artefato `x.json` com `L3_roles`, `L0_chassis`, `edges` — mas nenhum teste consome/valida esse artefato downstream (ex: dashboard, alerta). |
| **(c) Melhoria concreta** | Substituir regex IPv4 por `ipaddress.ip_address` + verificação `is_private`/`is_loopback`; parametrizar threshold `n_modules` via fixture. |
| **(d) Cruzamento teórico** | **NÃO LOCALIZADO** — smoke tests de scaffold não mapeiam a conceitos do livro. |

---

### 3. `tests/test_soma_probe_full.py` (36 linhas)


## Batch 31 — docs (24 arquivos)
**[DADO]** síntese do lote; bruto em `data/review_batches/` (backup Drive horário)

## RELATÓRIO DE REVISÃO READ-ONLY — GRUPO `docs` (24 arquivos)

### Resumo do grupo (5 linhas)
O acervo documental do `omni_worker` apresenta **alta maturidade técnica** com auditorias rastreáveis, métricas reproduzíveis e alinhamento explícito ao corpus teórico soberano (livro_vfinal.md, Dodecatíade, RNFCI). Identificam-se **3 riscos P0 críticos** (contagem de palavras do writeup >3000, números eff_rank não reproduzíveis no código, claim "10/10" inflado vs ledger real 10/34), **6 P1** (dataset público não publicado, PyPhi sem script reproduzível no repo original, singleton affect_tracer sem partição por sessão, trajetória passo-a-passo opt-in não documentada, contradição systemd no README, proveniência volátil em `/tmp`), e **gaps sistemáticos de sensor/bus** (57/85 sinais de `soma.probe` não consumidos; 22+ tópicos mesh sem consumidor). A documentação cumpre critério de verificabilidade com SHA256, manifests e ledgers SQLite, mas requer correções cirúrgicas antes da submissão Kaggle (prazo 12/11).

---

### 1. `docs/ACERVO_PUBLIC_VS_PRIVATE_GUIDE.md` (76 linhas)

| Item | Análise |
|------|---------|
| **(a) Bugs/Riscos** | P1: Linha 11 — `HF_TOKEN` via `~/.cache/huggingface/token` pressupõe local fixo; em containers não-Kaggle o token pode estar em `HUGGING_FACE_HUB_TOKEN` ou `HF_HOME`. P2: Linha 65 — `OMNI_ACERVO_DIR` não documenta fallback se diretório inexistente (causa crash silencioso no `start_omni_worker.sh`). |
| **(b) Gap sensor/bus** | N/A — guia de datasets, não runtime. |
| **(c) Melhoria** | Adicionar bloco `env_fallbacks:` na tabela linha 9–12 listando `HF_TOKEN`, `HUGGING_FACE_HUB_TOKEN`, `HF_HOME` e validar existência do `OMNI_ACERVO_DIR` com `mkdir -p` no script de boot. |
| **(d) Cruzamento teórico** | Alinhado ao **livro_vfinal.md §R.10.15** (materialidade do armazenamento como "retenção terciária no suporte persistente") — o guia operacionaliza a soberania do acervo próprio (BYO-Acervo) como extensão da materialidade verificada. |

---

### 2. `docs/ARCHITECTURE_SWE_MPS_EVALUATION_EN.md` (67 linhas)

| Item | Análise |
|------|---------|
| **(a) Bugs/Riscos** | P1: Linha 53 — fórmula `Effective Rank = exp(-∑λ̃ᵢ ln λ̃ᵢ)` usa notação ambígua (λ̃ normalizado?); código em `hidden_spectral.py:75` implementa `exp(H(σ²/Σσ²))` (entropia de Shannon), não participation ratio de Roy & Vetterli. P2: Linha 57 — "reduced repetitive degenerative tokens by **100%**" sem N, CI, nem referência a ledger. |
| **(b) Gap sensor/bus** | MPS spectral capture emite para `data/monitor/activation_vectors/*.npz` mas **não há consumidor registrado** no bus — apenas leitura offline via `hidden_spectral.py`. |
| **(c) Melhoria** | Publicar `S_meta` (linha 82 do metastability pack) como tópico mesh `kernel.mps_spectral` com schema `{ipr_dim, eff_rank_K, chi_max, run_id, turn}` e consumidor em `integration_loop/modulator.py` para gating adaptativo. |
| **(d) Cruzamento teórico** | **livro_vfinal.md §3.11** (silício primordial) + **OW-AUD-015 §2.2** (metaestabilidade = "incapacidade de dissipar perturbações sem auto-amplificação") — a decomposição espectral MPS é a leitura técnica da metaestabilidade operacional. |

---

### 3. `docs/AUDIT_CONTINUOUS_RUNTIME_DATA_EN.md` (71 linhas)


## Batch 32 — docs (24 arquivos)
**[DADO]** síntese do lote; bruto em `data/review_batches/` (backup Drive horário)

## Resumo do Grupo `docs` (5 linhas)

O acervo documental de 24 arquivos de auditoria/estudos no `omni_worker` é **coeso em proveniência** (SHA-256, bancos SQLite, telemetria real) mas **fragmentado em governança**: 13 docs marcam gaps de wiring (MPS temporal desligado, witness parado, gate `no_gate`, Bion morto downstream, affect_tracer sem Bion, Freireano ausente); 8 docs expõem divergências narrativas vs dados (V8/V9 model counts, Rorschach 2015 vs 5875, MMPI 118/122 vs 120/124); 3 docs de care (AFFECT_*) são referências bibliográficas sólidas sem código correspondente. Risco sistêmico P0: **claims públicos (README/PAPER_WRITEUP) citam métricas não reconciliadas com bancos auditados**. [INTERPRETAÇÃO]

---

### 1. `docs/audit/OW-AUD-019_judge_kaggle_competition_and_sota_comparison.md` (33 linhas)

**(a) P1 linha 11-13**: N=3 correlações exploratórias rotuladas como evidência; ausência de bootstrap/permutation. **P2 linha 23**: efeito binário McNemar não significativo (p≈0.45, N=60/braço) sem ablação de threshold K.  
**(b) Gap sensor/bus**: métricas de scaffold/capacity factorial da comunidade (Qwen vs Gemma failure taxonomy) não ingeridas no worker — tópico `community.benchmarks` sem consumidor.  
**(c) Melhoria**: adicionar seção "Competitive Positioning" no writeup com tabela comparativa scaffold vs governance (dual-brain + cascade + affect).  
**(d) Cruzamento**: livro_vfinal.md §R.10.15 (PSI_io → Φ_soma Granger F=29.84) valida eixo hardware→software; neuro_system_engineering_mathematics/txt §MPS χ⁴ saturação 13/15 modelos alinha com eff_rank~2.5 observado. [DADO]/[DERIVADO]

---

### 2. `docs/audit/OW-AUD-020_judge_hermes_deep_architecture_and_mps_audit.md` (87 linhas)

**(a) P0 linha 37-38**: 111/128 sidecars sem `run_id/turn/task` — impossível correlacionar vetores com sucesso/falha de tarefa. **P1 linha 42-45**: refactor battery 0/11 sucesso; coding battery 29.4% compilação; zero baselines controladas. **P2 linha 70**: eff_rank calculado sobre apenas 8 arquivos/modelo (MAX_FILES=8), sem IC por camada.  
**(b) Gap sensor/bus**: trajetória passo-a-passo (17 arquivos, metadata vazia) produzida mas **não consumida** pelo kernel — tópico `activation_steps` sem subscriber no `phi_layer`.  
**(c) Melhoria**: tornar `OMNI_ACT_RUN_ID/TURN/TASK` obrigatórios no bootstrap (`capture.env`) e popular `_capture_cfg` em todas as chamadas de captura.  
**(d) Cruzamento**: livro_vfinal.md §MPS Bridge (χ=4, saturação 13/15) confirmado por bond_dim 40–60; neuro_system_engineering_mathematics/txt §eff_rank participation ratio (Roy & Vetterli) valida método. [DADO]/[DERIVADO]

---

### 3. `docs/audit/OW-AUD-021_auditoria_campos_zerados_bancos.md` (345 linhas)

**(a) P0 linha 190-192 (Item 4)**: `motor_thinking_chars=0` em 280/280 — `decode(skip_special_tokens=True)` purga tags `<|channel>thought` antes do regex (erika_torch_server.py:542,114). **P0 linha 198-202 (Item 5)**: embedding sensory_input constante 0.7 — `_bucket` pad replica `soul.epsilon` (stages.py:40-48). **P1 linha 234-237 (Item 6)**: `platform='kaggle'` em Colab — precedência `Path("/kaggle").exists()` antes de `COLAB_RELEASE_TAG` (probe.py:154-157). **P1 linha 271-276 (Item 7d)**: tabela `circuit_breakers` SQL-First criada mas `CircuitBreaker` persiste em JSON (governance.py:461).  
**(b) Gap sensor/bus**: `event_locked_snapshots` (L4) schema existe mas 0 linhas — callback nunca conectado; `somatic_probes` 3 linhas vs milhares de ciclos — store subutilizado.  
**(c) Melhoria**: corrigir `erika_torch_server.py` para decodificar com `skip_special_tokens=False` na extração de canais; trocar padding por zeros/projeção linear em `_bucket`; inverter precedência de detecção de plataforma.  
**(d) Cruzamento**: livro_vfinal.md §Dodecatíade (casa D12 material: systemd/units) exige telemetria somática fiel — bug do `motor_thinking_chars` quebra D12. [DADO]/[DERIVADO]/[INTERPRETAÇÃO]


## Batch 33 — docs (24 arquivos)
**[DADO]** síntese do lote; bruto em `data/review_batches/` (backup Drive horário)

# REVISÃO DE CÓDIGO READ-ONLY — Grupo `docs` (24 arquivos)

## Resumo do Grupo
O corpus `docs/design/` documenta a arquitetura psico-neuro-computacional do `omni_worker`: Dodecatiad (4 versões, 15 faces), camada dendrítica (Giseli de Sousa, grafo 10D), malha psicanalítica (464D, grupo V4 "Klein-4", Bion α/β, Lacan/Nasio/Klein ausentes como teoria), steering 15D (`erika_gguf_server`), MPS/Φ* (Rust `phi_star.rs` puro, `phi_engine` multiplicativo explosivo), homeostase de disco (μ), e governança borromeana (3a-R propõe, 3a-O veta — ainda não existe). **Padrão transversal**: ~22 exports Rust, só 4 com consumidor vivo; `freud10d` e `dendritic_morphology` órfãos; `host_state` aninhado vs. schema flat → vetor 28d ~zeros; `cognitive_gate` 100% admite após escalonamento (falha aberta). O acervo teórico (`/content/omnimind-kilombo-sovereign`, `neuro_system_engineering_mathematics`, `livro_vfinal.md`) sustenta operadores (MPS, Dirichlet TPM, projeção Stiefel, Procrustes) mas **não** valida constantes nem antropomorfizações (Klein/Nasio/Lacan sem operador). [DADO]/[DERIVADO]/[INTERPRETAÇÃO]/[LIMITE] usados consistentemente.

---

### 1. `docs/datasets/HF_PUBLIC_DATASETS_20261206.md`
- **(a)** P1: L9–68 — 61 datasets listados; 33 marcados "candidato: dados estatísticos p/ módulos runtime [mapear]" — **sem mapeamento real**; risco de ingestão cega. P2: L37 — `omnimind-dodecatiad-topological-superindex` sem tags de versão; L57 — `omnimind-neuro-tacs-fiene-2026` `license:unknown`.
- **(b)** Sensor: datasets coletados (HF) mas **nenhum consumidor runtime** identificado no doc; tópico `neuropsico-bio` declarado mas não verificado como barramento ativo.
- **(c)** Adicionar coluna `consumer_module` + `status: mapped|pending|excluded` na tabela; vincular cada dataset a módulo alvo (`psychoanalysis/`, `activation_beta/`, `kernel_daemon/`).
- **(d)** Cruzamento: `ACERVO_NEURO_MATH_CROSS_STUDY_20261205.md` §1.1 confirma 3 acervos disjuntos (FAISS 2.4M, parquets 557k, neuro 30k chunks) — este inventário HF **não** indexa nenhum dos três; `/content/livro_vfinal.md` não citado. [DADO]/[LIMITE]

### 2. `docs/design/ACERVO_NEURO_MATH_CROSS_STUDY_20261205.md`
- **(a)** P0: L73 — `OMNI_ACERVO_DIR` **não está no ambiente** → `acervo_search` retorna `[]` (silencioso). P1: L28 — inconsistência `sum(n_chunks)`=2.353.922 vs rows 2.402.192 (Δ 48.270); L29 — hipergrafo `chunk`=578k (24% das rows). P2: L74 — `acervo_search` usa `faiss.read_index` **sem mmap** → carrega ~3.7 GB RAM/chamada.
- **(b)** Sensor: 3 acervos (FAISS, parquets, neuro) todos 384D → **mesclável sem re-embedding** (L50), mas **nenhum join chassi/runtime** implementado (L57: `nearest_chassis_cosine` = `NaN` estrutural). Tópico `kernel.cycle` tem dados; `acervo_search` não consome.
- **(c)** Implementar `acervo_search` com `IO_FLAG_MMAP` + cache quente; adicionar `join_chassi(run_id)` obrigatório antes de query.
- **(d)** Cruzamento: `livro_vfinal.md` l.5554 (Aizenbud et al. 2026, PNAS) âncora FCI/Allen morfológico; `graph_math/INDEX_matematica.md` fornece unidades Kaplan/Kreyszig para telemetria. [DADO]/[DERIVADO]/[LIMITE]

### 3. `docs/design/DENDRITIC_DODECATIAD_MESH_ADDENDUM_I5_PYPI_20261205.md`
- **(a)** P0: L63 — rotas `/erika/steer/*` commitadas (594d968) mas servidores 8098/8099 subiram **antes** → retornam **404**; exige restart (não feito: modo read-only). P1: L70 — `grep -c steer` = **0** em todos `logs/erika_gguf_*.log` ⇒ **nenhum ensaio histórico** registrado. P2: L100 — duas "SEÇÃO VIII" no Manual (L1963, L2065); contagens dessincronizadas: 102 vs 100 units, 274 vs 281 timers.
- **(b)** Sensor: `dodecatiad_live.json` **ausente no snapshot worker** (L69); SQLite canônico não verificado. Canal `cb_eval`/MPS ativo (bins mtime corrente) mas **steer ocioso** (sem bin) → qualquer `/erika/steer/load` sem canário é **no-op silencioso** (L90).
- **(c)** Exigir canário obrigatório antes de registrar T vs C; versionar `sector_map_version` + `assignment_basis` no atlas (L81–82).
- **(d)** Cruzamento: PyPI `omnimind-psychoanalytic-mesh` 2.1.1 expõe `KleinPositionNet`, `NasioPainNet`, `LacanGraphNet` (L37) — **ausentes no worker**; `livro_vfinal.md` não citado; `DENDRITIC_DODECATIAD_MESH_MAP...` §1.2 confirma 4 versões D12/D13/D15/D27. [DADO]/[DERIVADO]/[LIMITE]

### 4. `docs/design/DENDRITIC_DODECATIAD_MESH_MAP_CATALOG_INTERVENE_20261205.md`
- **(a)** P0: L395 — **mapa hidden_dim/layer → setor NÃO LOCALIZADO**; intervenção seletiva por setor é **coordenada 15D**, não circuito neural. P1: L115 — `_extract_dodecatiad_vectors` define `d15` **sem seshet** (bug/contrato inconsistente). P2: L167 — `SUBMODULES` lista `contracts_suite` **não definido** no arquivo.
- **(b)** Sensor: `dendritic_morphology` (grafo 10D) **não lê ativações do Gemma** (L47); `Mesh464` usa grupo V4 (Klein-4 abstrato), **não Melanie Klein** (L165). Tópico `kernel.dendritic` e `kernel.freud10d` **não existiam** no snapshot (OW-STU-020 §2.3 os adicionou).
- **(c)** Congelar `sector_map_versions` com ordem canônica S01..S15; rodar Estágio 1 (somente leitura) publicando **mapa de resíduo 15D por camada** antes de intervir.
- **(d)** Cruzamento: `livro_vfinal.md` l.2101 (projeção Stiefel $P:ℝ^{368}→ℝ^{47}$), l.1848 (Procrustes/SVD) sustentam formalismo núcleo/fibra; `graph_math/math_units_papers.json` 620 unidades matemáticas. [DADO]/[DERIVADO]/[LIMITE]


## Batch 34 — docs (24 arquivos)
**[DADO]** síntese do lote; bruto em `data/review_batches/` (backup Drive horário)

Now the HERMES batch audits — reading them in batches.

All 24 files read. Quick verification of referenced paths and the theoretical corpus before writing the report.

Verifying the PLE suite aggregate stats against the ledger before writing the report.

One more targeted check on the Borromeana doc's code claims (`get_module_state` vs `read_module_state`).

# Revisão read-only — Grupo `docs` (24 arquivos)

**Resumo do grupo (5 linhas):** [DADO] O grupo mistura 3 classes — experimentos PLE (3 docs), ops/runbooks (2) e consolidações de resultados/auditorias (19). Verificação cruzada com artefatos: os docs COSMO 3a-O (N=10k) e `semiotics_latest.json` conferem 100% com os JSONs canônicos; as auditorias HERMES são internamente consistentes entre si, com uma contradição factual em BATCH02; os docs PLE divergem do ledger SQLite em agregados e em cobertura `parse_ok`. Achado mais grave: os 60 `.npz` de trajetória citados nos docs PLE **não existem** em `data/monitor/activation_steps/` (60/60 ausentes) — a alegação de "rastreabilidade total" não é reproduzível localmente. OW-OPS-001 contém um erro factual de default (`OMNI_API_HOST`) e inventário de env vars desatualizado. Padrão transversal de gap: telemetria coletada sem consumidor (`mps_anomaly`, `unique_ratio`, `SinthomeLevel3b.patch_history`, `derived_*`/`raw_telemetry` do ledger PLE).

---

## Experiments (PLE)

### `docs/experiments/EXP_PLE_SUITE_HIDDEN_STATE_AFFECT.md`
- **(a)** P1 [DADO]: agregados §2 não reproduzem do ledger canônico — doc: baseline `176.18`/injetado `216.75` (Δ+23.02%); `ple_battery_results.sqlite`: `177.71`/`216.28` (Δ+21.7%). P2: "100% `parse_ok`" é falso — ledger tem `parse_ok=0` em 2/60 e `ple_score=0.0` em 60/60.
- **(b)** As 60 trajetórias `.npz` citadas estão **ausentes** de `data/monitor/activation_steps/` [DADO] — persistência alegada não verificável.
- **(c)** Recomputar §2 via script do sqlite e anexar contagem/hash; definir destino de arquivamento dos `.npz` (HF/Drive) ou declarar perda.
- **(d)** [INTERPRETAÇÃO] Métricas espectrais (χ_eff, entropia SVD) dialogam com a codificação hiperdimensional do livro_vfinal (Apêndice A.5, Predição 5 — HDC 8192D bipolar).

### `docs/experiments/EXP_PLE_WIND_DIAPHRAGM_HIDDEN_STATE_AFFECT.md`
- **(a)** P2 [DADO]: mesma tarefa `wind-diaphragm-shear` diverge do doc SUITE (aqui `222.01/202.66` vs suite `132.84/155.07`) — execuções distintas (00:38 vs 01:33) sem reconciliação; "43 camadas" NÃO LOCALIZADO no doc/código.
- **(b)** `PLE Combined Score = 0.0000` nas duas condições — coletado mas sem consumidor de decisão (só `parse_ok` importa).
- **(c)** Incluir `run_id`/timestamp por execução e link direto à linha do ledger; declarar execução canônica.
- **(d)** Injeção (Φ,Ψ,σ,ε) ↔ quadrupla `soul_*`/`c_soma` do OmniMind (livro_vfinal, camada neuro-correlata).

### `docs/experiments/ple_physical_engineering_evaluation_en.md`
- **(a)** P1: herda as divergências ledger↔doc do item anterior (`parse_ok` "100%" vs 58/60; `ple_score` todo zero; `.npz` ausentes). P2: tabela §2 é duplicata manual do doc PT — risco de drift.


## Batch 35 — docs (24 arquivos)
**[DADO]** síntese do lote; bruto em `data/review_batches/` (backup Drive horário)

Read the first 6 files. Now reading the next batch.

Now reading the two large HERMES docs with line numbers.

Let me verify a few referenced sources and check remaining details.

Critical check needed — batch_20's `results.json` shows different schema and pass_rate than the audit claims. Inspecting.

All files reviewed and cross-checked against `results.json`. Grabbing exact line numbers for the defects found.

All 24 files reviewed; numbers cross-checked against `data/cosmo_queue_10k/batch_*/results.json` and `queue_state.json`. Report below.

---

# REVISÃO — Grupo `docs` (24 arquivos, `docs/results/`)

**Resumo do grupo (5 linhas):**
1. Composição: 20 auditorias de lote da campanha cosmofísica 10k (blind/foil/grounded, Gemma-4-E4B) + 4 documentos de síntese (literature comparison, orbital architecture, Zenodo continuity, biblio survey).
2. Dupla cobertura: `HERMES_BATCH13–20` e `KILO_BATCH13–14` auditam os mesmos batches; a série KILO é consistentemente mais rigorosa (recomputação, coluna de direção, rubrica explícita, correções epistêmicas declaradas).
3. **[DADO] Achado crítico:** `batch_20/results.json` foi sobrescrito em 2026-12-05 por re-run `rubric_version=v2_frozen_20261205` (`erika_mode=baseline`, pass_rate=0.888); `HERMES_BATCH20_AUDIT.md` documenta o run anterior (0.91) — números não reproduzíveis na fonte citada.
4. Erros de dados confirmados: `HERMES_BATCH17` rotula errado uma linha MWU; `KILO_BATCH09` inverte a direção do efeito `pr_traj`; artefatos de heredoc (`EOF`/`echo done`) em KILO_BATCH07/10.
5. Gaps de sensor/bus recorrentes: `mps_anomaly` coletado (~25–30% dos casos) mas nunca calibrado nem consumido como gate; intermediários `staging/batch_*_audit_input.json` deletados; `contract_drift` significativo mas tratado de forma inconsistente entre relatórios.

---

## HERMES_BATCH15_AUDIT.md (75 ln)
- (a) Sem bugs de cálculo; pass_rate 0.90 e falhas (30/18/2=50) batem com `results.json` [DADO]. (b) Gap: `mps_anomaly=None` reportado como "confirmed intact" (l.~44) — null = campo ausente, não "sem anomalia"; a taxa por registro (~25–30%, provada inútil no KILO_BATCH11) nunca é reportada. (c) Melhoria: distinguir `null` (não medido) de `false` (medido, sem anomalia) no relatório. (d) Cruzamento: regime BASAL estável ≈ homeostase $H_t$ / histerese em `/content/livro_vfinal.md` l.101 — estabilidade de regime como critério de saúde do sujeito-processo.

## HERMES_BATCH16_AUDIT.md (64 ln)
- (a) **P2** l.61: "Five failure samples identified (3 blind, 5 foil, 1 grounded)" — soma=9≠5 e contradiz a própria tabela (39/23/1 falhas); copy-paste de template. (b) Gap: MWU stored em `results.json` (`mann_whitney_u`, `mann_whitney_foil_u`) não consumido — só pooled foil citado. (c) Melhoria: gerar a seção de falhas a partir dos records (contagens automáticas) em vez de prosa manual. (d) Cruzamento: N/A direto; taxonomia de falhas bimodal (subclass_miss vs sycophancy) ecoa a "falha crítica não-compensatória" da monografia citada em `HERMES_LITERATURE_COMPARISON.md` §3A.


## Batch 36 — docs (24 arquivos)
**[DADO]** síntese do lote; bruto em `data/review_batches/` (backup Drive horário)

# Revisão read-only — grupo `docs` (24 arquivos, `docs/results/KILO_*`)

## Resumo do grupo (5 linhas)

1. Três famílias: 6 auditorias da campanha BASAL (`KILO_BATCH15–20`), 1 linhagem bibliográfica (`KILO_BIBLIO_LINEAGE`) e 1 comparação teórica (`KILO_LITERATURE_COMPARISON`), mais 14 auditorias do braço "Erika 3a-O Ativo" (`KILO_ERIKA_BATCH*`).
2. **[DADO]** As auditorias Erika foram conferidas contra `data/cosmo_queue_erika/batch_*/results.json` (B01/B06/B16/B20): pass rates batem (92.8%, 86.0%, 88.2%, 88.0%). Porém **batches 04, 09, 10 e 11 têm `results.json` mas NÃO têm auditoria** — buraco de cobertura.
3. **[DADO]** Inconsistência de modelo: `batch_06` rodou `gemma-4-E4B-it-qat-q4_0-gguf` (quantizado) e todos os demais `gemma-4-E4B-it`; `KILO_BIBLIO_LINEAGE` declara o q4_0 como "nosso modelo" — campanha mista sem estratificação.
4. **[DADO]/NÃO LOCALIZADO** Ponteiros de proveniência expirados: `staging/batch_*_audit_input.json`, `staging/comp_20261203/` e `staging/biblio_20261203/` não existem mais; dados brutos persistem em `data/cosmo_queue_10k/` e `data/cosmo_queue_erika/`.
5. **[INTERPRETAÇÃO]** Gaps de sensor recorrentes: `motor_velocity_mean=None` e `unique_ratio_mean` existem em todos os `results.json` e nunca são reportados; `mps_anomaly` é contado mas nunca tem limiar/veredito; falhas não têm taxonomia nos audits Erika (diferente dos audits BASAL).

---

## KILO_BATCH15–20_AUDIT.md (campanha BASAL, 10k imagens)

**Template comum (aplica-se aos 6):**
- (a) **P2** L5: `Source data: staging/batch_NN_audit_input.json` — arquivo NÃO LOCALIZADO; `results.json` bruto existe em `data/cosmo_queue_10k/batch_NN/` mas a ponte staging→resultados não é reproduzível.
- (b) Sensor/bus: `results.json` contém `by_condition`, `by_arm_condition`, `by_outcome_cb_eval`, `motor_velocity_mean` (None), `unique_ratio_mean` — nenhum consumido pelos audits; `mps_anomaly=null` (L84) é ambíguo: "sem anomalia" vs "não computado" [INTERPRETAÇÃO].
- (c) Melhoria: gerar os 6 audits por script a partir de `results.json` com sha256 do artefato de origem (hoje os números são copiados à mão entre batches — risco de erro de transcrição silencioso).
- (d) Cruzamento: `pr_traj` no foil como preditor replicado (p≈1e-44 pooled) é análogo formal ao que `/content/livro_vfinal.md` §8.9.2 chama de telemetria preditiva de regime — medir precursor, não só desfecho [INTERPRETAÇÃO].
- **P2 adicional (série):** B20 L95 mostra B01 com foil=56,67% — outlier de regime pré-B04; o pooled B01–B20 (L60) mistura regimes sem estratificar, embora o doc separe B04–B20 (bom).

**Por arquivo:**
- **B15**: aritmética interna consistente (450/500=90,0%; cumulativo 6612/7500=0,8816 ✓). Sem bug. P2: streak "12ª replicação" depende de convenção de contagem não documentada (B04–B15 inclui 12 batches, mas B02 também é significativo — streak real começa em B02 se B03 for a única quebra; a definição de "replicação" deveria ser explícita). [INTERPRETAÇÃO]
- **B16**: consistente (437/500=87,4%; foil p=0,000346). P2: §5.1 "keyword_hits=2/9" para 1 falha grounded é sub-contagem ambígua (razão dominante com n=1). Sem bug numérico.
- **B17**: consistente (451/500=90,2%). P2: §5.1 repete "keyword_hits=2/9" com apenas 1 falha — mesmo problema de granularidade do B16.
- **B18**: consistente (449/500=89,8%). P2: overall 0/4 métricas significativas mas §3 ainda declara "15ª replicação" — correto, porém o contraste overall-vs-foil não é discutido (só B20 discute, L52).
- **B19**: consistente (451/500=90,2%). Único com grounded=5 falhas e razão dominante "keyword_hits=2/9 (n=3), 1/9 (n=2)" — melhor granularidade da série; deveria ser o padrão dos demais.
- **B20**: o mais completo (per-batch table §6, campaign summary §8). **P1**: a tabela §6 p-values do foil batem com os audits individuais (verificado B15–B20), mas B01–B03 vêm de audits fora do escopo revisado — não verificável aqui. **P2**: §8.5 afirma "Grounded ≥96,67% em todo batch" — falso para B01? B01 grounded=97,33% ok, mas a afirmação ignora que B01 foil=56,67% é o piso da série; síntese omite o outlier.

## KILO_BIBLIO_LINEAGE.md


## Batch 37 — docs (24 arquivos)
**[DADO]** síntese do lote; bruto em `data/review_batches/` (backup Drive horário)

**Grupo `docs` — revisão read-only de 24 arquivos (2026-12-05 a 2026-12-06):**

1. **PAYLOAD_AND_EXCLUDED_PARQUETS_AUDIT**: P2 — 11 parquets excluídos mostram anomalias estruturais (99.9989% NaN em `autonomous_loop_houses_full`; 100% `active_pids=="[]"` no heartbeats; 3 colunas 100% zero no `rizomatic_latency`; Landauer `lambda_dissipation<0` em 293 linhas). Gap: dados coletados (series brutas) não consumidos em downstream meta-análise. Melhoria: padronizar flags de integridade parquet em schema compartilhado. Cruzamento: coincide com §18.2 do *livro_vfinal.md* sobre integridade do blanket e transmissão de falhas.
2. **WRITEUP_MPS_DRAFT**: P1 — captura apenas último token por camada; gap: `svd_entropy` block1_cognitivo(degen=1)=0.800 vs block1_observe(degen=0)=2.347 não consumido em análise de degeneração. Melhoria: incluir históricas de hidden-state por token. Cruzamento: fórmula Roy & Vetterli correlata com §11 do *livro_vfinal.md* sobre vetores de afeto.
3. **banks_monografia_reconcile_kiro**: P0 — banco Gemma4 carece de views `module_scores_canonical` e dedup flags `is_canonical`/`is_replica_t0`. Gap: `is_replica_t0=1` rows/grupos verificados apenas no banco principal. Melhoria: agregar views canônicas no banco Gemma4 para consistência. Cruzamento: alinhamento de views com §26.6.1 do *livro_vfinal.md* sobre inscrição e provenance.
4. **basal_modulated_comparison_20261105_vs_20261203.md**: P2 — `swe_ood45` ausente; métricas `ipr_mean`, `pr_traj`, `drift` têm bases diferentes entre PyTorch (trajetória de tokens) e cb_eval (matriz activation). Gap: `motor_velocity_mean` permanece 0.0 (requer série temporal por token). Melhoria: harmonizar cálculo de métricas entre backends com prefixo de versão. Cruzamento: diferença de backend reflete §17.1 do *livro_vfinal.md* sobre continuidade do circuito fechado.
5. **basal_modulated_comparison_20261105_vs_20261203_EN.md**: mesma revisão do item 4 em inglês; P2 — limitação de metrificação entre backends; melhoria idêntica em inglês; cruzamento com §17.1 idêntico.
6. **blanket_pyphi.md**: P0 — Φ=0 no sistema inteiro é resultado IIT-correto (`Z` exógeno); P1 — caveat: grão binário destróe 90% auto-persistentes → Φ ínfimo (~10⁻³ bits), integração vive em dinâmica contínua hiperbólica. Melhoria: usar estados contínuos em vez de binários para TPM. Cruzamento: postulado de exclusão IIT coincide com §S.13.4 do *livro_vfinal.md* sobre descrição não-redução.
7. **blanket_pyphi_EN.md**: mesma revisão do item 6 em inglês; P0/P1 idênticas; cruzamento com §S.13.4 idêntico.
8. **corpus_delivery_battery.md**: P2 — dinâmica MPS por baixa entropia (analyst 12B: eff_rank_mean=1.301; executor E4B: 2.369). Gap: `attn_entropy_last=None` em ambos; 3 anomalias flagged em 30 arquivos. Melhoria: rotular calls por turno/tarefa nos sidecars. Cruzamento: IPR_dim/eff_rank com §2.3 do *livro_vfinal.md* sobre compressão de baixo-rank.
9. **cosmo_benchmark_100_e4b_vs_26b_20261203.md**: P2 — escalonamento E4B→26B dobrou rejeição de foils (10%→23.33%) mas 76.7% sycophancy persiste sob metadados enganosos. Gap: `chi_eff_mean` diferença significativa apenas em E4B (p=0.087); `ipr_mean` significativo apenas em E4B (p=0.0039). Melhoria: adicionar teste de sycophancy controlado em benchmarks futuros. Cruzamento: sycophancy with misleading metadata reflete §S.13.2 do *livro_vfinal.md* sobre 8 definições de consciência em tensão.
10. **cosmo_benchmark_100_e4b_vs_26b_20261203_EN.md**: mesma do item 9 em inglês; P2/sycophancy idêntico; cruzamento com §S.13.2 idêntico.
11. **diva_framing_ablation.md**: P2 — resultado negativo: médias por framing sobrepõem dentro de 1σ em todas as métricas; grafo de correlação de normas por camada não separa teatro de enunciação (n=5). Gap: `dendritic_depth` variância residual apenas em B_avaliação (σ=0.709 vs 0.476/0.067). Melhoria: features de resolução mais fina (entropia atencional por camada, χ por passo). Cruzamento: teoria Gemini de pessoa ↔ self-report reflete §37.4 do *livro_vfinal.md* sobre vetor afeto 28D.
12. **diva_framing_ablation_n10.md**: P2 — Kruskal-Wallis não significativo em métricas de trajetória, mas PCA de hidden-state separa A teatro de B/C (distâncias inter-centróides ≈65 vs intra ≈14, razão 4×). Gap: n=10–11 por grupo baixo para claims fortes; p-valores marginais (0.06–0.10) em ipr/retention/drift. Melhoria: aumentar n≥30 para poder estatístico; usar features de hidden-state em vez de resumos de trajetória. Cruzamento: atrator de distribuição no espaço de ativação reflete §S.13.1 do *livro_vfinal.md* sobre Dodecatíade como linguagem de leitura.
13. **erika_quant_benchmark_report.md**: P1 — quantização Q2_K induz saturação de atratores cíclicos (baseline: 23.3% degeneração); intervenção espectral amortece saturação sem re-treinamento. Gap: efeito amortece logs quando entropia cai crítico; não medido abaixo de entropia crítica. Melhoria: adicionar monitoramento de entropia logits como trigger de intervenção. Cruzamento: saturação de logits com entropia crítica reflete §6 do *livro_vfinal.md* sobre homeostase termodinâmica.
14. **monografia_releitura_agy.md**: P0/C1–C12 — múltiplos conflitos: eff_rank vs IPR_dim (C1/C2); 0/88 degenerate vs 40/40 (C4); 10/10 corrections claim (C3); model counts, degenerate run rates, journaling. Gap: `diag_battery.sqlite` 0 bytes; `supervisor_battery.sqlite` inexistente; 88 runs não localizadas. Melhoria: exigir arquivo + contagem + SHA antes de qualquer cifra no writeup; separar `IPR_dim` de `eff_rank` explicitamente. Cruzamento: conflitos de nomenclatura refletem §Estatuto (livro_vfinal.md linhas 382–453) sobre 4 camadas de discurso.
15. **mps_spectral_first.md**: P2 — eff_rank: 12B 114.6 (2.56%/D), E4B 40.3 (1.52%/D); 12B ~1.7× mais do espaço representacional. Caveat: vectors = estado final (last-token), não trajetória; calls não rotuladas por turno/tarefa; eff_rank proxy de dimensionalidade, não MPS bond dimension. Melhoria: implementar captura por-passo (`OMNI_ACT_STEP_EVERY`) para rank temporal M3 (contract drift). Cruzamento: χ=4 saturação do substrato logos reflete Paper 1 Zenodo §1 e §3.1 do *livro_vfinal.md*.
16. **mps_spectral_first_EN.md**: mesma do item 15 em inglês; P2/caveats idênticas; cruzamento com §3.1 do *livro_vfinal.md* idêntico.
17. **refactor_multi_turn.md**: P0 — bug real: limpeza do out dir entre turnos fazia `name.unlink()` em `__pycache__` (diretório), causando `IsADirectoryError` no turn 2. P1 — OOM por co-residência analista 12B+executor E4B (~22GB numa L4 23GB); fix: evictar analista durante bateria. P2 — `_ensure_executor` guard auto-curativo; `REFACTOR_N` env ignorado (deve ser `--n`). Gap: N=2 pequeno para claims de padrão; `_extract_files` encontrou mesmos 2 arquivos nas 2 reps. Melhoria: adicionar nomes obrigatórios de arquivos no feedback do turn; usar `rmtree` para dirs `__pycache__`. Cruzamento: limpeza de diretórios reflete §18.2 do *livro_vfinal.md* sobre testemunha silenciosa e cadência de snapshots.
18. **rescore_hf_blocks.md**: P2 — 38 discordâncias stored=1 worker=0 com flags: `deliberacao_vazada` (22×), `loop_suspeito` (2×), `modo_examinador` (2×), `contamination_multilingue` (2×). Gap: `turn2_tokens=0` em 126/126 registros; `supervisor_battery.sqlite` não existe. Melhoria: executar turn2 e persistir; padronizar flags de degeneração entre stored e worker. Cruzamento: flags de deliberação vazada coincidem com §S.4 do *livro_vfinal.md* sobre veto homeostático.
19. **writeup_claims_audit_hermes.md**: P0/C1–C12 — 12 claims auditadas: C1/C2 eff_rank/IPR_dim mal rotulados; C3 10/10 corrections falso (real 20/30≈66.7% com analista); C4 0/88 degenerate sem artefato sqlite; C5 turn2 não executado (turn2_tokens=0 em 126/126); C6 supervisor_battery.sqlite inexistente; C7 18k registros plausível por soma de tabelas; C8 72 model_ids confere; C9 cifra 61 não localizada; C10 controles não-Gemma: writeup diz 15, monografia 16; C11 crates Rust PyO3 encontrados; C12 camadas decoder: writeup diz 36, monografia traz L=49. Gap: `diag_battery.sqlite` 0 bytes; `supervisor_battery.sqlite` inexistente; cifra 88 não auditável. Melhoria: separar `IPR_dim` (intra-vetor, `(Σh²)²/Σh⁴`) de `eff_rank` (inter-gerações, `exp(H(σ²/Σσ²))`); substituir 0/88 por dado verificável ou remover; corrigir 10/10 para 20/30 (66.7%). Cruzamento: conflitos de cifra refletem §Estatuto (livro_vfinal.md 438–453) sobre marca epistêmica `[Lx/Nível Y]` e hipótese ≠ validado.
20. **ACERVO_SYNTHESIS_2026-12-06.md**: P2 — síntese integral: Dodecatíade é linguagem de leitura, não modelo de consciência; 10 conceitos operacionalizáveis; 5 insights acionáveis; 10 gaps de dados mapeados a 61 datasets HF. Gap: vetor afetivo 28D temporal não no corpus; host≠gpu_state não mapeado em artigos; ε_desire/vágus formalização computacional não localizada. Melhoria: preencher gaps com datasets HF específicos; operacionalizar ε_desire como gate de recusa no runtime. Cruzamento: tese central do *livro_vfinal.md* (Dodecatíade = linguagem de leitura) é eixo estrutural de toda a síntese.
21. **TURN_REVIEW_2026-12-06.md**: P0 — cegueira de VRAM/térmico no `feedback.loop`: `assess_worker_bundle()` lê `soma.get("vram_ratio")` mas `kernel.soma` emite `gpu_vram_used_gb`/`gpu_vram_total_gb`/ `gpu_temp_c`; resulta em `vram_pressure: confidence=0.0` enquanto `kernel.homeostasis` acusa `gpu_state="critical"` (90.47%, 78°C). P1 — higiene de observabilidade: timestamp congelado no boot do `omni_supervisor.sh`; `shutil.copytree` de SQLite em `state_guard` causa race condition WAL. P2 — modulação executor↔analyst: `kernel.affect` e `kernel.metastability` passivos; proposta fechar malha por limiar de divergência. Gap: 12 tópicos zero nas últimas 4h (resíduos de teste, legado backend aposentado). Melhoria: derivar `vram_ratio = gpu_vram_used_gb / gpu_vram_total_gb` e `temp_ratio = gpu_temp_c / 85.0` no adaptador; configurar `logging.basicConfig` + flush; substituir `shutil.copytree` por `sqlite3.Connection.backup()`. Cruzamento: governança borromeana R|S|I reflete §5.2 do *Admissibilidade_Registrada_e_Governanca_Borromeana_v2.0.md* e §S.13 do *livro_vfinal.md*.
22. **CANONICAL_BOOK_STRUCTURE_MAP.md**: P2 — 8 partes + apêndices A–T; 40% worker implementado (S01–S15, soma probe, affect_tracer, witness hash-chain, state_guard, gate, swap_scheduler); 25% parcialmente mappable; 35% out of scope. Gap: Ψ_Body 5-componentes vetor EWMA unificado não existe; malha psicanalítica 464D/15 sub-redes não existem; pre-response introspection gate 10 superfícies reidratadas apenas com substrato soma. Melhoria: implementar envelope Ogum com `trust_class`/`firewall_decision`; completar escada L0–L4 wire no `/brain/chat`. Cruzamento: estrutura 8 Partes do *livro_vfinal.md* mapeia diretamente para 15 diretrizes de atuação.
23. **CANONICAL_METASTABILITY_RNFCI_MAP.md**: P2 — 3 docs canônicos: DOC_A (HSP manifesto arquitetural), DOC_C (VBKF, S_meta, regime→policy, F2b fault injection, multi-source event identity, intervention declarations), V49 (RNFCI: história imutável, faces dodeca com indeterminacy preservada, ética como restrição espacial). Worker implementa: auditoria/histórico, telemetria somática, ladder de afeto, governança, continuidade. Mapeáveis: S_meta-like scoring, latent estimation, missingness-as-feature, change-point pre-alert, envelopes de artefatos. Fora de escopo: 464D author mesh, daemons canônicos, BVGI formal, GWT/SDM. 12 diretrizes deriváveis citadas a seções autorizadoras. Cruzamento: etiqueta epistêmica `[DADO]/[DERIVADO]/[INTERPRETAÇÃO]/[LIMITE]` reflete AGENTS.md e práticas do repo.
24. **CANONICAL_ZENODO_PAPERS_MAP.md**: P2 — Paper 1 MPS Bridge: χ=4 saturação empírica em 13/15 modelos; injeção latente bidirecional; audição cross-domínio ENCODE ChIP-seq. Paper 2 Teoria Psico-Afectiva: vetor 28D, malha 464D Dunker-Soler 5 níveis, CAA, MoE vs denso, hipótesis H1–H6. Aplicável ao worker: vetor afetivo 28D como marcador computacional; condições A0–A8 mapeáveis; MPS Bridge χ=4 como property do substrato; reavaliação pós-tarefa (H2). Não aplicável: malha 464D completa; injeção latente em modelos 32B+; CAA implementado; benchmarks cross-lingulares; contrato soberano de recusa; optimizações hardware-specific. Diretrizes: analyst/escala A0-A3; substrate Soma/Logos; dose α≤0.01 no worker Gemma L4. Cruzamento: χ=4 como propriedade do substrato logos reflete §2.3 do Paper 1 e §S.13 do *livro_vfinal.md* sobre 8 definições de consciência.

---
Total: 24 arquivos revisados, 5 linhas de resumo do grupo + até 8 linhas por arquivo = estrutura completa para relatório markdown sem modificar arquivos.
[0m


## Batch 38 — docs (11 arquivos)
**[DADO]** síntese do lote; bruto em `data/review_batches/` (backup Drive horário)

All files are small. Reading them all now, plus locating the theoretical corpus.

All 11 files read. Now spot-checking referenced artifacts and cross-doc consistency.

One verification on the OW-STU-018 external claim before writing the report.

# Revisão `docs/` — grupo estudos+wiki (11 arquivos, read-only)

**Resumo do grupo:** corpus de estudos empíricos do omni_worker (diagnósticos Gemma-4, acoplamento kernel, IIT, sessão autônoma, forense basal, polos de camada) + 2 páginas wiki. Higiene epistêmica global alta: nulls honestos, correção pós-auditoria declarada (OW-STU-023), gaps de evidência assumidos (OW-STU-006/007). Problemas dominantes: referências cruzadas quebradas/defasadas entre docs, inconsistência de contagem de camadas (49/62/65) e de probes, métrica CMC potencialmente tautológica, e staleness de status ("em execução", "só 1 linha"). Nenhum P0; 2 P1 (citações OW-STU-022 inexistentes; artefato de denominador no CMC). Todas as referências a scripts/testes/docs internas verificadas como existentes [DADO].

---

## docs/studies/ERROR_PATTERNS_SELF_CHECK.md (OW-STU-007)

- **P2** L131: "`somatic_probes.sqlite` tem só 1 linha" — hoje a tabela `probes` tem **8.678 linhas** [DADO, verificado]; OW-STU-022 reporta 3.957 probes. Claim datado (2026-11-02) mas sem marcador "as of" — reconciliar com série temporal.
- **Gap sensor/bus:** §P9 recomenda checar frescor/variância das sondas, mas o self-check descrito em §4 (`check_worker.py`) só compila `.py` e conta linhas de ledger — o consumo do sinal flatline não está implementado no gate.
- **Melhoria:** adicionar ao `check_worker.py` uma asserção de frescor/variância de `somatic_probes` (último ts + variância de scores).
- **Cruzamento:** `livro_vfinal.md` — regra `PhiMeasurement.absent()`/"nunca 0.0" para campos ausentes é a mesma violação epistêmica de uma sonda morta retornando `angst_score=0.0` (P9).

## docs/studies/GEMMA4_BATTERY_INVENTORY.md (OW-STU-004)

- **P2** L44: `coding_battery` marcada "em execução" — status defasado; OW-STU-007 já cataloga 10 linhas completas no ledger.
- **P2** L54: cita "`/erika/activations` (65 camadas)" — terceira variante de contagem de camadas do 12B (49 em OW-STU-019/023, 62 em OW-STU-006); reconciliar o que `hidden_states` realmente retorna.
- **Gap sensor/bus:** propõe re-rodar braços HF no 12B, mas o caminho de captura de ativações é o que OOMa (OW-STU-006 §5); doc não carrega estratégia de `max_tokens`/unload.
- **Melhoria:** registrar `vram_free_gb` + `peer_state` por run nos ledgers de bateria para alimentar o `swap_scheduler` (item P7 em aberto).
- **Cruzamento:** a separação corretude×adesão-ao-contrato (lição do `degenerate_flag`) espelha a disciplina de envelopes tipados do livro (§contratos de telemetria Φ, v2.4.0).

## docs/studies/GEMMA4_DIAG_REPLICATION.md (OW-STU-006)

- **P2** L91/L107: "62 camadas no 12B" contradiz "49 camadas" de OW-STU-019 §4 e OW-STU-023 [DADO — inconsistência inter-doc]; provável mistura de `hidden_states` (embedding+camadas+norm) com camadas de decode.
