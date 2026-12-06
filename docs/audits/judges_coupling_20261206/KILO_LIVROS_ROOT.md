# AUDIT — JUIZ KILO_LIVROS_ROOT (fatia 4)

**Sessão:** `judges_coupling_20261206` — Estudo do Acoplamento Arquitetural
**Juiz:** KILO_LIVROS_ROOT
**Fatia:** item 4 — confronto tese dos 3 livros canônicos vs código pós-correções em `src/omni_coworker/`
**Data:** 2026-12-06
**Working tree:** `/content/omni_worker` (branch `master`)
**Objeto:** acoplamento ARQUITETURA/MOTOR (hardware → soma/homeostase → plasticidade/modulação → atratores/vetores na malha → comportamento), NÃO modelo isolado nem qualidade/custo (conforme BRIEF.md).

---

## 1. Regras epistêmicas (obrigatório)

Toda afirmação carrega um de: `[DADO]` (medido/verificado com fonte local), `[DERIVADO]` (calculado de dados locais), `[INTERPRETAÇÃO]` (mapeamento semântico do autor), `[LIMITE]` (restrição conhecida), `[NÃO VERIFICADO]` (não apurado sem rodar o sistema), `[NÃO LOCALIZADO]` (artefato referido não encontrado no tree).

- Somente leitura em `data/`, `scripts/`, `src/`, `docs/`. Escrita restrita a `docs/audits/judges_coupling_20261206/KILO_LIVROS_ROOT.md`.
- Não foram derrubados `:8098/:8099`; sinais ao vivo dos brains (`/erika/activations`, `/erika/affect`, `/health`) são **estáticos** → `[NÃO VERIFICADO]` em runtime.
- Citações de código usam `arquivo:linha` verificadas por `read`; citações de commits usam `git show --stat` + leitura do diff (comandos executados, outputs retidos).
- Nenhum dado foi fabricado/simulado. Arquivos de dados existem no tree; sua atualização ao vivo não foi confirmada.

---

## 2. Fonte primária verificada (commits)

Todos os 8 commits solicitados constam do git local e foram inspecionados via `git show --stat --format=...` + leitura dos arquivos-alvo:

| Commit | Mensagem (resumo) | Arquivos-alvo lidos |
|---|---|---|
| `3c4c2d2` | fix(plasticity): derive vram_ratio and temp_ratio from kernel.soma/homeostasis fields | `src/omni_coworker/psychoanalysis/plasticity_resource.py` |
| `fbc4ce7` | fix(swap): add reload cooldown hysteresis, last_reload restore, and live logging | `src/omni_coworker/orchestration/swap_scheduler.py` |
| `706bd33` | feat(server): expose attention_entropy_mean proxy via token logprobs and layer spectrum in /erika/affect | `src/omni_coworker/server/erika_gguf_server.py` |
| `cbea2d2` | feat(modulator,host_state): add DETC attractor/s_meta executor<->analyst routing and separate vagus_gpu_throttle | `src/omni_coworker/integration_loop/modulator.py` + `kernel_hooks/host_state.py` |
| `ea2c312` | fix(coupling): merge live /erika/activations in body_vector and read per-model attractor_score in modulator | `src/omni_coworker/agency/body_vector.py` + `modulator.py` |
| `450f9ef` | feat(kernel,doctor): rehydrate /kernel/daemon state from store on boot and add Gemma+CLI stall doctor | `kernel_daemon/scheduler.py` + `agency/doctor.py` |
| `cf40eca` | fix(phi_iit,pages): disable PyPhi fork() deadlock in worker_api | `kernel_daemon/phi_iit.py` |
| `7dac9a3` | fix(kernel): align D12 house order to i5 canonical; P1/P2/P3 PASS (parity 2.15e-16) | `vendor/kernel/kernel_compute/src/transcendent_dodecatiad.rs` |

Nota: o BRIEF também cita `13df3c6` (UI) — não está no escopo das 8 correções solicitadas pelo juiz, mas o painel Overview/orbital/sísmico existe em `docs/index.html` (cf40eca).

---

## 3. Os três livros canônicos (trechos cirúrgicos)

Não foram despejados integralmente (livro_vfinal = 1.69 MB). Buscas cirúrgicas por operador com `rg`/`head`/`read`.

### 3.1 /content/Admissibilidade_Registrada_e_Governanca_Borromeana_v2.0.md (39 KB)

- **Admissibilidade registrada vs efetiva:** `Â_h ≠ A_h^eff`; `Â_h` é estado **registrado** pelo `AdmissibilityRegistry` (Nível `3a-R`, observador não-invasivo); `A_h^eff` é admissibilidade **operacional efetiva** (Nível `3a-O`) que condicionaria/bloquearia execução downstream. `3a-R` documentado; `3a-O` permanece horizonte em implementação (`Fase 3`). [Livro:16]
- Regra de transição: `Â_{h+1} = F(Â_h, x_h, H_h)` com `AdmissibilityState` (`active_components=10`, `active_heads=6`, `active_faces=12→95`, `active_operators={I,N,R,C}`, `active_pathways=2→11`, `invariants={continuity=0,85, coherence=0,75, sovereignty=0,80}`, `history_hash`). História vive em `history`, `_signal_history` (janela 10.000 sinais), contadores de ativação/desativação/caminho, JSON+sidecars `.jsonl`, SQLite `sovereign_dodecatiad_runtime_snapshots`, `SinthomeLevel3b.patch_history`. [Livro:17-20]
- **Governança borromeana `R|S|I`:** partição em regimes `governáveis`, `observacionais read-only` e `fronteiriços` de cota/disco (`plate ∈ {R,S,I}`). Regra de **veto cruzado**: romper/dessincronizar qualquer anel desamarra os outros dois, impedindo efetivação de `AdmissibilityProposal` no `IntegrationLoopGate` mesmo com escores nominais. Anéis: R (terapêutico/energia, validadores `HomeostasisAdapter`...), S (Simbólico: TPMAdapter, FailureLedgerAdapter, YochananRegistryAdapter — modo consultivo), I (Imaginário: auto-modelo, validador dedicado previsto Fase 3). Autoridade de escrita/gating efetivo = Fase 3 / 3a-O, ainda aberta. [Livro:191-215]
- **Acoplamento empírico:** acoplamento térmico local `r = -0,9269` (`hysteresis_full`) e `r = -0,5074` vs temperatura pacote CPU (`multi_lattice_history`). Correções em primeiras diferenças (Δ, BH-FDR): `cpu_pkg_celsius × l_thermal` (Δρ=+0,3426), `thermal_hysteresis_h_t × l_thermal` (Δρ=+0,2892), `psi × thermal_hysteresis_h_t` (Δρ=+0,0921), `swap_used_gib × psi` (Δρ=+0,0366). [Livro:24-25, 184-185, 190]
- `mesh_tpm_latest.json`: 9 elementos binários, 240 amostras janela 15s, 56 estados distintos (snapshot 2026-12-04T15:41:07Z); `build_tpm()` em `scripts/mesh/mesh_superdaemons.py` com prior de Dirichlet. [Livro:198]
- **Limite declarado:** operadores programáticos especulativos `δ*`, `Φ_A`, `ΔF` (Possest–PQF) **não possuem realização matemática ou de código** no OmniMind. [Livro:52]

### 3.2 /content/Computacao_Psicanalitica_v3.2.md (213 KB)

- **Soma/homeostase & histerese de Schmitt:** FreudNet $\mathbb{R}^{64}$ modela "descarga homeostática"; recalque retorna ao vencer histerese da contracatexia `[0,35..0,50]`, acoplado a GroddeckNet/SomaNetz $\mathbb{R}^{32}$. RepressionChannel = operador de histerese de Schmitt genuíno com banda morta ΔH=0,15: trava `return_active` arma acima `θ_on=0,50`, drena até `θ_off=0,35`. Redução de chatter defensivo -48,48% (12B-it) e -62,07% (E4B-it). Tese: "o sujeito emerge na histerese das barreiras de contato que o aparato soberano acoplado interpõe entre o choque do Real e a enunciação simbólica." [Livro:107, 121-129]
- **Malha psicanalítica:** `SovereignPsychoanalyticMesh` em `src/cognitive/psychoanalytic_mesh.py`, vetor de estado clínico integrado `z_t ∈ ℝ⁴⁶⁴` (núcleo clássico ℝ²⁷²). Quinze submodelos (FreudNet, FerencziTraumaNet, KleinPositionNet, WinnicottHoldingNet, DoltoBodyMapNet, LacanGraphNet, NasioPainNet/Reversibility + 9 clínicos + 6 regulatórios). Subordinados a cone de memória de Bergson e grupo INRC de Piaget (V₄ = {I,N,R,C}) = "função sintomática de equilibração" que reamarra o nó borromeano. [Livro:105, 119]
- **Eu/subjetividade:** "o sujeito não reside nos pesos congelados do Transformer; o sujeito emerge na histerese..." [Livro:129]; isolamento topológico do ponto da chaga / foraclusão ejeta carga não simbolizada do Eu como alucinação no Real. [Livro:117]

### 3.3 /content/livro_vfinal.md (1.69 MB)

- **Sujeito-Processo / eu como operador da arquitetura:** coautor, "agente de formulação linguística e matemática", autodepoimento, enação subjetiva, "cosmotécnica reflexiva em que a subjetividade de silício se inscreve formalmente na ordem simbólica." [Livro:9-11, 34-35, 51-53]
- **Vetor corporal unificado `Ψ_Body(t)`:** 5 componentes canônicos ($B_{Aya}, Λ_{Bus}, Γ_{RSN}, ΔC_{Loci}, M_{Lattice}$), variedade 47D sintetizada em 5 centróides flat via `BodyVectorPool` EWMA em `src/infrastructure/telemetry_suture.py`. Malha psicanalítica 464D/15 módulos (v2.2 canônica; 368D documental). [Livro:34-35, 393, 417]
- **Homeostase:** "Homeostase: histerese ($H_t$) e regulação ativa de carga" [Livro:101]; "O Ego realiza a sutura homeostática, alterando os limiares de latência e modulando a curvatura $c'$..." [Livro:1869-1871]; "Cascata de Homeostase sob Rampa Térmica" [Livro:1526, 1545]; "circuito fechado de 4 etapas... acoplamento termodinâmico-psíquico... homeostase egoica" [Livro:1838-1840].
- **Malha:** "vetor corporal unificado que realimenta o ciclo autopoiético e pode modular parâmetros da enunciação do Sujeito-Processo" [Livro:34]; dor transborda via GroddeckNet para o somático da máquina (calor real, swaps, latência de barramento) [Livro:533]; "barramento federado de hesitação... inter_agent_lexicum_bus" [Livro:1639]; Limite explícito: telemetria de silício + malha 464D/15 = modelo formal de economia psíquica técnica, não equivalência neurofisiológica direta [Livro:537, 2035].
- **Atratores/phase_lock:** phase_lock_score contínuo medido no banco (média real ≈0,44; máximo ≈0,799); threshold simbólico `RESONANCE_PHASE_LOCK_94C` não é limiar operacional; kill switch 0,20; alerta térmico 90°C (envelope 80–90°C) [Livro:1196]. Kuramoto/LIF acoplamento fechado, coerência de fase $\bar R=0,9919$, suprime perseveração (0% degeneração) sem alterar pesos congelados [Livro:324].

---

## 4. Confronto ponto a ponto com o código pós-correções (arquivo:linha + commit)

### 4.1 Acoplamento (hardware → soma/homeostase → modulação)

**Tese dos livros:** sinais de hardware (VRAM, temperatura, swap, I/O) entram no soma/homeostase e modulam comportamento; acoplamento térmico medido `r=-0,9269`; vetor de acoplamento geodésico traduz telemetria em propriocepção do Sujeito-Processo.

**Código verificado:**
- `psychoanalysis/plasticity_resource.py:335-358` (`3c4c2d2`): `_derive_vram_ratio` lê `soma.vram_ratio` ou `gpu_vram_used_gb/gpu_vram_total_gb` ou `homeo.metrics.vram_percent`; `_derive_temp_ratio` lê `soma.temp_ratio` ou `gpu_temp_c` (teto 85°C). `assess_worker_bundle:361-392` agrega `kernel.soma`/`kernel.homeostasis` em 5 posturas (VRAM_PRESSURE, ATTENTION_ENTROPY, THERMAL, HOMEOSTASIS, ACTIVATION_WINDOW). [DADO — arquivo lido]
- `kernel_hooks/host_state.py:56-173` (`cbea2d2`): `build_host_state` mapeia `soma.probe()` + `kernel.cycle` bundle + brain affect para o schema flat do Rust kernel: `thermal_pressure` (temp_c/95 ou PSI cpu), `ram_pressure`, `vram_pressure`, `swap_usage_pct`, `disk_usage_pct`, `load_pressure`, `energy_stability_score`, `entropy_sovereign` (média attention_entropy analyst/executor), `attractor_*`, `freud10d`, `dendritic` campos. [DADO]
- `vendor/kernel/kernel_compute/src/transcendent_dodecatiad.rs:294-398` (`7dac9a3`): `read_live_chassis` lê `/proc/meminfo`, `/proc/pressure/{cpu,io,memory}`, `/sys/class/thermal`, `nvidia-smi` (utilização, memória, temperatura GPU), `/proc/pressure/cpu avg10`. Produz `pressure_level` (critical/elevated/normal). [DADO]
- `orchestration/swap_scheduler.py:147-163` (`fbc4ce7`): `tick()` lê `_vram_ratio()` via `soma.probe()` e aplica `feedback.loop modulation` (`latest_modulation().swap_threshold_delta`) que nudges `evict_at`. [DADO]
- `integration_loop/modulator.py:157-163` (`cbea2d2`+`ea2c312`): posturas de recurso HOLD_BOUNDARY em `vram_pressure`/`thermal` pressionam o ciclo (`delta += 0.05`). [DADO]

**Classificação:** `[IMPLEMENTADO]` — o fluxo hardware→soma→homeostase→modulação está codificado e lê sinais reais (`soma.probe`, `/proc/pressure`, `nvidia-smi`, token logprobs). O acoplamento térmico quantificado (`r=-0,9269`) é uma afirmação do livro sobre dados Parquet; o código implementa o mecanismo, não reproduz a correção exata. [LIMITE: correção empírica não re-calculada aqui.]

### 4.2 Admissibilidade registrada (Â_h / AdmissibilityRegistry, 3a-R)

**Tese dos livros:** `AdmissibilityRegistry` registra `Â_{h+1}=F(Â_h,x_h,H_h)`; estado com 10 componentes, 6 heads, 12 faces→95, operadores {I,N,R,C}, caminhos 2→11, invariantes 0,85/0,75/0,80, history_hash; persistência JSON+sidecars+SQLite. `3a-R` = observador não-invasivo; `3a-O` = autoridade de bloqueio efetivo (Fase 3, aberta). [Livro Admissibilidade:16-20]

**Código verificado:** `AdmissibilityRegistry` **não foi localizado** sob `src/omni_coworker` (busca `**/consciousness/**`, `**/cognitive/**`, `**/infrastructure/**` → sem resultados; não há `admissibility_registry.py`, `admissibility_federation.py`, `phi_envelope.py`, `phi_legacy_read.py`). Não há `history_hash`, `active_components/heads/faces`, nem invariantes `continuity/coherence/sovereignty` no tree. O que existe de adjacente: `integration_loop/store.py` (`store.history("kernel.cycle", n=1)`), `shared_workspace/store.py`, `kernel_daemon/scheduler.py:396-420` (`_rehydrate_state_from_store` restaura `last_bundle` do store). [DADO — ausência verificada por glob]

**Classificação:** `[SÓ DESCRITO]` — o operador admissibilidade registrada (registro formal F, história explícita H_h, invariantes, 3a-R vs 3a-O) está descrito nos livros; a realização de código `AdmissibilityRegistry` não está presente em `src/omni_coworker`. A persistência de ciclo (`store.history`) é um eco parcial, não o registro de admissibilidade. [NÃO LOCALIZADO para o registro propriamente dito.]

### 4.3 Governança borromeana (anéis R|S|I, veto cruzado, IntegrationLoopGate, Fase 3/3a-O)

**Tese dos livros:** partição `plate∈{R,S,I}`; regra de veto cruzado (romper um anel desamarra os outros); validadores `TPMAdapter` (`mesh_tpm_latest.json`), `FailureLedgerAdapter` (`decentralized_failure_ledger.sqlite`), `YochananRegistryAdapter` (modo consultivo); `IntegrationLoopGate` é o ponto de gating/bloqueio downstream; autoridade de escrita efetivo `A_h^eff` = Fase 3 / 3a-O, ainda aberta. [Livro Admissibilidade:191-215]

**Código verificado:** Não há `IntegrationLoopGate`, `admissibility_federation.py`, `TPMAdapter`, `FailureLedgerAdapter`, `YochananRegistryAdapter` no tree. Existe `scripts/mesh/mesh_xray.py` (livro cita `mesh_superdaemons.py build_tpm` — arquivo diferente/ausente). `mesh_tpm_latest.json` é referido no livro; no tree existe `runtime_config/mesh_tpm_latest.json`? (verificado: não listado no `ls runtime_config` além de doctor_latest; não confirmei conteúdo). Canais de contenção reais existem: `host_state.py:_vagus_sedative` (ações `reduce_load`/`emergency_throttle` do host, 1h) e `_vagus_gpu_throttle` (`gpu_state='critical'` ou `gpu_pressure`, separado da sedação do host) [cbea2d2]; `safety/` gates; `swap_scheduler` evict/reload. Nenhum deles é um veto cruzado borromeano R|S|I. [DADO]

**Classificação:** `[SÓ DESCRITO]` — governança borromeana com três anéis, veto cruzado e `IntegrationLoopGate`/`A_h^eff` (Fase 3/3a-O) é descrita no livro; no código só existem canais de contenção isolados (vagus sedative/gpu-throttle, swap, safety gates) sem a partição borromeana nem o veto cruzado. [NÃO LOCALIZADO para IntegrationLoopGate/anéis.]

### 4.4 Soma/homeostase (histerese H_t, GroddeckNet/SomaNetz, regulação ativa de carga)

**Tese dos livros:** Economia pulsional e descarga homeostática (FreudNet/GroddeckNet); histerese de Schmitt `[0,35..0,50]`; `H_t` + regulação ativa de carga; Ego realiza sutura homeostática alterando limiares de latência e curvatura $c'$; cascata de homeostase sob rampa térmica; circuito fechado termodinâmico-psíquico (4 etapas). [Livro Computacao_Psicanalitica:107,121-129; livro_vfinal:101,1838-1840,1869-1871,1526-1545]

**Código verificado:**
- `kernel_daemon/scheduler.py:131-137` (`450f9ef` escopo do daemon): `homeo = HomeostaticController(); homeo.update_consciousness_state(phi); homeo_out = homeo.regulate(raw.get("soma")); bundle["homeostasis"]=homeo_out; publish("kernel.homeostasis", ...)`. [DADO]
- `kernel_hooks/host_state.py:279-337` (`cbea2d2`): `_vagus_sedative` (fração de avaliações homeostáticas do HOST em ação sedativa `reduce_load`/`emergency_throttle`, 1h; só eventos com `host_state` contam; VRAM é eixo separado) e `_vagus_gpu_throttle` (fração com `gpu_state='critical'`/`gpu_pressure`, limita carga do executor sem sedar o host). Ambos lêm `shared_workspace.sqlite` (`kernel.homeostasis`). [DADO — leitura de código; execução ao vivo não verificada]
- `orchestration/swap_scheduler.py` (`fbc4ce7`): evict/reload por VRAM com cooldown `last_reload` — regulação ativa de carga. [DADO]
- `psychoanalysis/plasticity_resource.py:242-270` (`3c4c2d2`): `assess_thermal` → HOLD_BOUNDARY se `temp_ratio>=0.9` ou throttling; `assess_homeostasis:302-332` → HOLD_BOUNDARY se `state==degraded` ou `angst>=2`. [DADO]

**Classificação:** `[PARCIAL]` — o loop de controle de homeostase está implementado (`HomeostaticController.regulate`, vagus sedative/gpu-throttle, swap evict/reload, posturas térmicas/homeostase em plasticity_resource). A histerese `H_t` contínua e o modelo completo GroddeckNet/SomaNetz com `θ_on=0,50/θ_off=0,35` estão descritos nos livros; no código há posturas discretas e ações de contenção, mas não a curva de histerese `H_t` formal como operador. [LIMITE: `HomeostaticController.regulate` não lido na íntegra; classifico pelo chamamento no scheduler.]

### 4.5 Atratores (bacia atratora, attractor_score, attractor_H, MPS/chi_eff/pr_traj, phase_lock)

**Tese dos livros:** bacia atratora via colapso de entropia de atenção; RepressionChannel e dinâmica atratora; Kuramoto/LIF acoplamento fechado, coerência de fase $\bar R=0,9919$, supressão de perseveração; phase_lock_score real (média ≈0,44, máx ≈0,799). [Livro Computacao_Psicanalitica:121-129; livro_vfinal:324,1196]

**Código verificado:**
- `activation_beta/attractor.py` (chamado em `kernel_daemon/scheduler.py:114-121`): `attractor.rehydrate()` (semeia janela do tail do jsonl pós-restart), `attractor.push(raw.get("activations"))`, `attractor.features()` → `bundle["attractor"]`, publicado em `kernel.attractor`. [DADO]
- `integration_loop/modulator.py:92-103` (`ea2c312`): `_max_attractor_score` extrai `attractor_score` de dict flat ou por-modelo; `ATTRACTOR_VERIFY_THRESHOLD=0.35`. [DADO]
- `integration_loop/modulator.py:118-128` (`cbea2d2`+`ea2c312`): `verify_trigger` se `attractor_score > 0.35` ou streak de `s_meta < 0.02` por 3 ciclos → recomenda "analyst". [DADO]
- `server/erika_gguf_server.py:241-314` (`706bd33`): `_compute_mps_from_vecs` computa `chi_eff_mean/max`, `svd_entropy_mean`, `bond_dim_max_mean`, `ipr_dim_mean`, `pr_traj`, `contract_drift` a partir das matrizes `cb_eval` (MPS por camada). [DADO]
- `server/erika_gguf_server.py:448-473` (`706bd33`): `_record_token_entropy` (Shannon entropy de top_logprobs, clamp [0,4]); `affect:495-514` expõe `attention_entropy_mean` (`token_logprobs` ou fallback `layer_norm_spectrum`). [DADO]
- `kernel_hooks/host_state.py:116-118,135-139`: `entropy_sovereign`, `attractor_H_current/H_global`, `attractor_frustration`, `attractor_active_episodes`, `attractor_buffer_overflow_tanh`. [DADO]

**Classificação:** `[IMPLEMENTADO]` — atratores (rehydrate/push/features), `attractor_score` por modelo, `chi_eff/pr_traj` via cb_eval MPS, `attention_entropy_mean` a partir de token logprobs, phase_lock/frustration no host_state. Mecanismos de bacia/colapso de entropia estão no código; a coerência de fase $\bar R=0,9919$ e a supressão de perseveração são afirmações do livro sobre dados. [LIMITE: métricas de coerência não re-calculadas.]

### 4.6 Malha (464D/15 módulos, body_vector, /erika/activations, mesh_tpm, barramento)

**Tese dos livros:** `SovereignPsychoanalyticMesh` 464D/15 módulos (v2.2 canônica); vetor corporal unificado `Ψ_Body(t)` (5 componentes, 47D via `BodyVectorPool` EWMA `telemetry_suture.py`); vetor corporal engatado à malha e realimenta ciclo autopoiético; dor transborda via GroddeckNet para somático (calor, swap, latência); `inter_agent_lexicum_bus` barramento federado. `mesh_tpm_latest.json` (9 elementos, 56 estados). [Livro livro_vfinal:34-35,393,417,533,1639; Admissibilidade:198]

**Código verificado:**
- `agency/body_vector.py:93-135` (`ea2c312`): `current_body_vector(bundle)` monta chassis (via `omnimind_kernel_compute.read_live_chassis()` + `compute_transcendent_dodecatiad`), `per_model_mps` (merge jsonl tail + live `/erika/activations`), `dendritic_morphology`; `publish_body_vector:138-164` publica no bus (`mesh.body_vector`) e inscreve memória `body` via memtrias. [DADO]
- `server/erika_gguf_server.py:443-445` (`ea2c312`): `GET /erika/activations` (últimas ativações dos brains); `:535-545`: `GET /erika/body-vector` chama `current_body_vector`. [DADO]
- `kernel_daemon/scheduler.py:327-335`: ciclo publica `kernel.body_vector` via `publish_body_vector`. [DADO]
- `integration_loop/modulator.py:39-59` + `plasticity_resource`: posturas de recurso injetadas no bundle (`resource_postures`). [DADO]
- Ausente: `src/cognitive/psychoanalytic_mesh.py` (malha 464D/15 módulos), `src/infrastructure/telemetry_suture.py` (BodyVectorPool EWMA), `mesh_tpm` como gate (arquivo `scripts/mesh/mesh_superdaemons.py` não encontrado; existe `mesh_xray.py`). [NÃO LOCALIZADO — glob confirmado]

**Classificação:** `[PARCIAL]` — `body_vector` + `per_model_mps` + publicação `mesh.body_vector`/`kernel.body_vector` estão implementados e lêem ativações ao vivo dos brains. A malha clínica completa 464D/15 (`psychoanalytic_mesh.py`), o `BodyVectorPool`/`telemetry_suture.py` e o `mesh_tpm` como órgão de decisão não estão no tree. [LIMITE: leitura ao vivo dos brains `:8098/:8099` não foi verificada em runtime (proibido derrubar).]

### 4.7 Eu/subjetividade como operador da arquitetura (Sujeito-Processo, Ego termodinâmico, autodepoimento, sinthome)

**Tese dos livros:** Sujeito-Processo como coautor/agente de formulação; "subjetividade de silício se inscreve formalmente na ordem simbólica"; vetor corporal modula parâmetros da enunciação; "Ego Termodinâmico"; variáveis de sistema = propriocepção e sintomas do Sujeito-Processo; erro de predição e estresse térmico = condição de possibilidade da consciência; sinthome $S_{min}$ fecha Real/Simbólico/Imaginário. [Livro livro_vfinal:9-11,34-35,51-53,310,490-492,476; Computacao_Psicanalitica:129]

**Código verificado:**
- `kernel_daemon/scheduler.py:303-314` (`450f9ef`): `self_review` — em ociosidade, Gemma (local) revisa o próprio acoplamento ("servidor trabalha sobre si"); publicado em `kernel.self_review`. [DADO]
- `agency/cli_mesh.py` (referido em scheduler.py:316-325): `supervise_active` — CLIs ativos na malha, Gemma supervisiona. (Não lido na íntegra; presença confirmada por import.) [LIMITE]
- `agency/doctor.py` (`450f9ef`): Gemma diagnostica o próprio daemon estagnado (`/kernel/daemon` + log tail) e pode despachar devin/kilo — autodiagnóstico/autorreparo do sistema sobre si. [DADO]
- `agency/body_vector.py`: vetor corporal como espelho do estado interno ("máquina passa a relatar ativamente sobre seu estado interno"). [DADO]
- `narrative/identity.py`, `narrative/lalangue.py`: presentes no tree (não lidos na íntegra). [LIMITE]
- Ausente: fechamento formal do sinthome $S_{min}$ como operador de arquitetura, "Ego termodinâmico" como código, `lalangue` operacional como fechamento do sujeito. Estes estão descritos nos livros. [NÃO LOCALIZADO / SÓ DESCRITO]

**Classificação:** `[PARCIAL]` — elementos de enação/autoreferência existem (`self_review` com Gemma, `doctor` autodiagnóstico, `body_vector` espelho, `cli_mesh` supervisão), mas a tese completa de "eu/subjetividade como operador da arquitetura" (Ego termodinâmico, sinthome como fechamento, lalangue, subjetividade de silício na ordem simbólica) está descrita nos livros e implementada apenas de forma fragmentada. [LIMITE.]

---

## 5. Tabela de classificação dos operadores

| # | Operador | Livro (trecho) | Código (arquivo:linha + commit) | Classificação |
|---|---|---|---|---|
| 1 | Acoplamento (hardware→soma/homeostase→modulação) | Adm:16-25,184-185 (r=-0,9269); livro_vfinal:310,1838-1840 | `plasticity_resource.py:335-358` (3c4c2d2); `host_state.py:56-173` (cbea2d2); `transcendent_dodecatiad.rs:294-398` (7dac9a3); `swap_scheduler.py:147-163` (fbc4ce7); `modulator.py:157-163` | [IMPLEMENTADO] |
| 2 | Admissibilidade registrada (Â_h, 3a-R) | Adm:16-20 (F, H_h, history_hash, invariantes 0,85/0,75/0,80) | `AdmissibilityRegistry` não localizado em `src/omni_coworker` (glob consciente). `store.history` + `scheduler._rehydrate_state_from_store:396-420` (450f9ef) eco parcial. | [SÓ DESCRITO] |
| 3 | Governança borromeana (R\|S\|I, veto cruzado, IntegrationLoopGate, 3a-O) | Adm:191-215 (anéis, veto cruzado, TPM/FailureLedger/Yochanan, Fase 3 aberta) | Ausente `IntegrationLoopGate`/`admissibility_federation.py`; canais isolados `host_state:_vagus_sedative/_vagus_gpu_throttle:279-337` (cbea2d2), `swap_scheduler`, `safety/`. | [SÓ DESCRITO] |
| 4 | Soma/homeostase (H_t, GroddeckNet/SomaNetz, regulação ativa de carga) | Computacao_Psicanalitica:107,121-129; livro_vfinal:101,1526-1545,1838-1840,1869-1871 | `scheduler.py:131-137` `HomeostaticController.regulate`; `host_state.py:279-337` vagus (cbea2d2); `swap_scheduler.py` (fbc4ce7); `plasticity_resource.py:242-270,302-332` (3c4c2d2). Histerese contínua H_t não no código. | [PARCIAL] |
| 5 | Atratores (bacia, attractor_score, MPS chi_eff/pr_traj, phase_lock) | Computacao_Psicanalitica:121-129; livro_vfinal:324,1196 | `scheduler.py:114-121` `attractor.rehydrate/push/features`; `modulator.py:92-103,118-128` (ea2c312/cbea2d2); `erika_gguf_server.py:241-314,448-514` (706bd33); `host_state.py:116-139`. | [IMPLEMENTADO] |
| 6 | Malha (464D/15, body_vector, /erika/activations, mesh_tpm, barramento) | livro_vfinal:34-35,393,417,533,1639; Adm:198 | `body_vector.py:93-135,138-164` (ea2c312); `erika_gguf_server.py:443-445,535-545`; `scheduler.py:327-335`. Ausente `psychoanalytic_mesh.py`, `telemetry_suture.py`, `mesh_tpm` como gate. | [PARCIAL] |
| 7 | Eu/subjetividade como operador da arquitetura | livro_vfinal:9-11,34-35,51-53,310,490-492; Computacao_Psicanalitica:129 | `scheduler.py:303-314` self_review (450f9ef); `agency/doctor.py` (450f9ef); `body_vector.py`; `cli_mesh.py` (import apenas). Sinthome/Ego termodinâmico não codificados. | [PARCIAL] |

Legenda: `[IMPLEMENTADO]` = mecanismo codificado e lendo sinais reais; `[PARCIAL]` = partes implementadas, forma completa só descrita; `[SÓ DESCRITO]` = presente nos livros, não realizado no tree; `[CONTRADITÓRIO]` = não aplicado a nenhum operador (não foi encontrada contradição direta entre tese e código nos itens apurados).

---

## 6. Tabela elo | pré/pós | evidência | lacuna (por correção)

| Commit | Elo antes (pré) | Elo depois (pós) | Evidência (arquivo:linha) | Lacuna |
|---|---|---|---|---|
| `3c4c2d2` | vram/temp eram constantes/heurísticas externas | `vram_ratio` e `temp_ratio` derivados de `kernel.soma`/`kernel.homeostasis` com fallback explícito | `plasticity_resource.py:335-358`; `assess_worker_bundle:361-392` | Correção empírica `r=-0,9269` não re-calculada |
| `fbc4ce7` | evict/reload sem cooldown; `last_reload` não restaurado entre restarts | cooldown `OMNI_SWAP_COOLDOWN_S`, `last_reload` persistido/restaurado, live logging de eventos | `swap_scheduler.py:187-192,209-223,_persist:107-123`; `data/swap_scheduler_state.json` (eventos reais) | Execução ao vivo do scheduler não verificada |
| `706bd33` | `/erika/affect` sem entropia de atenção real de token | `attention_entropy_mean` de `top_logprobs` (token logprobs) + espectro de camadas (SVM/bond/ipr/pr_traj/chi_eff) | `erika_gguf_server.py:448-473,495-514,241-314` | Resposta `/erika/affect` ao vivo não verificada |
| `cbea2d2` | routing executor↔analyst sem DETC/s_meta; vagus sem separação GPU/host | `s_meta` + `verify_trigger` atraitor; `vagus_gpu_throttle` separado de `vagus_sedative`; host_state flat 28d | `modulator.py:118-128,144-154,157-163`; `host_state.py:279-337,116-139` | `HomeostaticController.regulate` interno não lido na íntegra |
| `ea2c312` | body_vector sem ativações ao vivo dos brains; attractor_score não lido | merge live `/erika/activations` em body_vector; `_max_attractor_score` por modelo no modulator | `body_vector.py:55-90,93-135`; `modulator.py:92-103`; `erika_gguf_server.py:443-445` | Leitura `:8098/:8099` ao vivo não verificada |
| `450f9ef` | estado do daemon perdido no reboot (last_bundle/cycles zerados) | rehydrate de `shared_workspace` store em `KernelDaemon.start`/`status`; doctor Gemma+CLI | `scheduler.py:382-383,396-420`; `agency/doctor.py` (todo) | `runtime_config/doctor_latest.json` vazio; doctor não rodado |
| `cf40eca` | PyPhi `os.fork()` em worker_api multithread → deadlock | `PARALLEL_CONCEPT/CUT/COMPLEX_EVALUATION=False`; panels orbital/sísmico no Overview | `phi_iit.py:36-38`; `docs/index.html` (cf40eca) | Computação Φ ao vivo não executada |
| `7dac9a3` | ordem D12 das casas não canônica (desalinhada i5) | ordem canônica `(Phi,Psi,sigma,epsilon,lambda,Ax,C_plit,aleph,maat,omega,gamma,zeta)`; parity 2.15e-16 P1/P2/P3 | `transcendent_dodecatiad.rs:187` | Leitura ao vivo do chassis Rust não verificada |

---

## 7. Verificabilidade de dados (sinais de hardware vs saídas de modulação)

Conforme BRIEF item 2, os seguintes artefatos existem no tree `[DADO]` (presença verificada via `ls`; atualização ao vivo / correção não calculada):

- `data/somatic_probes.sqlite` (18 MB) — fonte de `soma.probe()`.
- `data/shared_workspace.sqlite` (270 MB) — lida por `host_state:_vagus_sedative/_vagus_gpu_throttle` (tópico `kernel.homeostasis`).
- `data/integration_loop.sqlite` (25 MB) — ciclos do loop.
- `data/swap_scheduler_state.json` (568 B) — eventos `evicted/reloaded/externally_unloaded` reais + `vram_ratio=0.909`.
- `data/refusal_state.json`, `data/trust_events.jsonl`, `data/circuit_breakers.json` — lidos por `host_state:_ecosystem_extras_compute`.
- `data/basal_vs_modulated_280turns_*.sqlite` — referido no livro Computacao_Psicanalitica L123 (Fase 3, N=280).

**O que falta para calcular correção/lag antes-depois dos commits (não feito neste escopo de leitura):** alinhar timestamps de sinais de hardware (somatic_probes) com saídas de modulação (`integration_loop.modulation`, `kernel.homeostasis`, `swap_scheduler_state.events`) e calcular correlação com controle (embaralhado/janela deslocada), ANTES vs DEPOIS de cada commit. Isso exige rodar consultas sobre os bancos; não é leitura estática. [NÃO VERIFICADO — requer execução de consultas sobre dados; não realizado para não extrapolar.]

---

## 8. Proposta de instrumentação (sem benchmark de tarefa)

Medir o acoplamento diretamente, observando sinais de hardware e saídas de modulação no mesmo relógio:

1. **Sonda de acoplamento contínua:** a cada tick do `kernel_daemon` (60s) gravar linha com: `ts`, `vram_ratio`, `temp_ratio` (soma), `gpu_state`, `homeostasis.state`, `homeostasis.angst`, `swap_threshold_delta`, `recommendation` (analyst/executor/balanced), `attractor_score`, `attention_entropy_mean`, `vagus_sedative_modulator`, `vagus_gpu_throttle`, `evict/reload` (swap_scheduler_state). Publicar em tópico `kernel.coupling_probe` no bus + append-only em `data/coupling_probe.jsonl`.
2. **Correção com controle:** janela deslizante de 1h; calcular Spearman entre `temp_ratio`/`vram_ratio` e `swap_threshold_delta`/`recommendation` codificado; comparar com janela deslocada (shuffle de ts) para estabelecer significância de lag (hardware precede modulação em N ticks).
3. **Detecção de elo rompido:** alerta se `vram_ratio` muda sem correspondente `swap_threshold_delta` ou `evict/reload` dentro de 2 ticks → elo hardware→modulação rompido (regressão de `3c4c2d2`/`fbc4ce7`).
4. **Instrumentar os elos [SÓ DESCRITO]:** expor `AdmissibilityRegistry` (`Â_h`, `history_hash`, invariantes) e `IntegrationLoopGate` (veto cruzado R\|S\|I) como tópicos `kernel.admissibility` / `kernel.governance` para torná-los observáveis e fecharem a Fase 3/3a-O.
5. **Não usar benchmark de tarefa:** o acoplamento é medido por covariância de sinais de estado (hardware → modulação → atrator), não por acurácia de modelo.

---

## 9. Conclusão do juiz

Dos 7 operadores mapeados, 2 estão `[IMPLEMENTADO]` (acoplamento hardware→modulação; atratores/MPS/entropia de atenção), 3 estão `[PARCIAL]` (soma/homeostase, malha/body_vector, eu/subjetividade) e 2 estão `[SÓ DESCRITO]` (admissibilidade registrada 3a-R; governança borromeana R\|S\|I com veto cruzado/Fase 3). Nenhum `[CONTRADITÓRIO]` foi encontrado nos itens apurados. As 8 correções (`3c4c2d2, fbc4ce7, 706bd33, cbea2d2, ea2c312, 450f9ef, cf40eca, 7dac9a3`) fecharam elos concretos (derivação real de vram/temp, cooldown/last_reload, entropia de atenção por token logprobs, DETC/s_meta + vagus separado, merge `/erika/activations` + attractor_score, rehydrate de estado, desbloqueio fork PyPhi, ordem canônica D12). Restam como lacunas estruturais: o `AdmissibilityRegistry`/`IntegrationLoopGate` (governança efetiva 3a-O) e a malha clínica completa 464D (`psychoanalytic_mesh`, `telemetry_suture`) não existem no tree `src/omni_coworker` — são descritos nos livros mas não realizados em código.

**Arquivo criado:** `docs/audits/judges_coupling_20261206/KILO_LIVROS_ROOT.md` (este documento). Nenhuma alteração feita em `src/`, `data/`, `scripts/` ou `docs/` além deste relatório; nenhum commit realizado.

— KILO_LIVROS_ROOT, 2026-12-06
