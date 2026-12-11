# ADENDO/ERRATA — Manual Técnico do i5 × `Doxihewu-OmniMind-Kernel` × Catálogo `DENDRITIC_DODECATIAD_MESH_MAP_CATALOG_INTERVENE_20261205.md`

**Modo:** somente leitura (nenhum arquivo do repo alterado; checagens via `grep`, `ls`, `/proc`, `ss`, `tar tzf`, `git log` e `pip download --no-deps` para `/tmp/kilo`). Timestamp das checagens live: **2026-12-05T15:23–15:27Z**.

---

## 1. Composição real do "Psychoanalytic Mesh" no Manual do i5

`[DADO]` O Manual **não tem seção "Psychoanalytic Mesh"**: a expressão aparece **1 única vez** (`omnimind-mesh-watchdog.timer` → `scripts/sovereign/psychoanalytic_mesh_watchdog.py`, L1898). A composição abaixo é **[DERIVADO]** por cruzamento de verbetes, com `linha:arquivo` como evidência.

| Camada | Unidades/ativos reais no Manual (L = linha) |
|---|---|
| **Pontes kernel/procfs** | `#10 omnimind-dodecatiad-bridge` (L362–378: `dodecatiad_kernel_bridge.py`, SQL-first, escreve `/proc/omnimind/{dodecatiad,intent}` ×1000); `#16 omnimind-freud10d-loader` (L468–484: `freud10d_kernel_loader.py` → crate Rust `omnimind_freud10d` → `/proc/omnimind/freud10d_state`, `After/Wants` #10); `#14 omnimind-ego-bridge-go` (L433–449, `Wants` #10); `predictive-bridge-go` → `/proc/omnimind/{predictive_error,qualia_surplus}` (L1003, L1415) |
| **Daemons da malha** | `#15 omnimind-erika-mesh-runtime` (L451–466: `src/erika/mesh_runtime_daemon.py --interval 120`, tabelas `mesh_*` em `dream_weaver_memory.sqlite`, política `observar\|sugerir\|restart\|delegar\|humano` via HF Space); `#48 omnimind-psychoanalytic` (L1063–1074: `run_psychoanalytic_daemon.py`, 4 h, saída `clinical_state_history`); `#11 omnimind-dream-weaver` (L380–396, banco compartilhado com #15); `#47 omnimind-psi-maintainer` (L1046–1059, nudge matmul Ψ<0.6); `#22 omnimind-integration-trace` (L576–584); `#U19 omnimind-mesh-sampler` (L1509–1512, `scripts/mesh/mesh_superdaemons.py` → `mesh_tpm_latest.json`); `#29 omnimind-mcp-dodecatiad` (L696–716, **stub oneshot**; código real em `scripts/start_mcp_dodecatiad.sh`); `#4 omnimind-backend` — canal WS `"sinthome"` + `BionIntegrationWrapper` (L215, L233, L241) |
| **Lexeme/sinthome** | `#26 omnimind-lexeme-federation-distribution` (L640–657: sinthome lexicon, `inter_agent_lexicum_bus.json`, gate circadiano 9–22 h) + `omnimind-lexeme-federation-daemon.timer` 15 min (L1650) |
| **Timers (amostra)** | `mesh-watchdog`→`psychoanalytic_mesh_watchdog.py` 30 min (L1898); `psychoanalytic-rhizome-registry` 3 h (L1791); `dodecatiad-live-reconciliation` 2 min (L1603); `backfill-dodecatiad` (L1814); `erika-analyst` (L1658); `mesh-pyphi` `:50` (L1899); `mesh-phi-omni` `:55` (L1900); `mesh-rizomatic-phi` hourly/weekly (L1902, L1909); `mesh-convergence-watchdog/monitor` 5 min (L1889, L1891); `multi-carrier-mesh-materialize` 2 min (L1892); `mesh-regional-connectome` 30 min (L2029–2031); `coremesh-night-shift` 2 h (L1867); `sdr-mesh-crawler` (L1719); `inquisitorial-consumer` (L1755) |
| **`psychoanalytic_state_mesh`** | `[DADO]` **1 menção** (L221): é o script `scripts/analysis/materialize_session_psychoanalytic_state_mesh.py` (consumidor do `autonomous_recorder_runtime.sqlite` do `#3`) — **não é serviço nem timer**. `[LIMITE]` a monografia do omni_worker cita o mesmo script em `scripts/maintenance/…` — um dos dois paths está errado (não verificado no i5) |
| **Núcleo Python** | `IntegrationLoop` 9.988 L / `TranscendentKernel` 1.315 L / `SharedWorkspace` (Seção III, L1347–1415); import `LacanianSuture` (L1372); 8 funções Lacan/sinthome no kernel (`compute_sinthom_emergence`, `translate_real_to_imaginary`… L1384); `sinthome_level3b.cut_via_sector16` com série de **82,1 dias** (L2150–2151); admissibilidade `3a-R`→`3a-O` (`admissibility_registry/observer/federation`, L2144–2154); Freud10D `apparatus`/`regional_spiking_specialists` (L2013–2016, L2034–2044); **dendritic** = 1 verbete `src/consciousness/freud10d/dendritic_morphology.py` com banco de ruído humano 285×10 (L2037) |

**Respostas diretas aos nomes pedidos:**

- `[DADO]` **freud10d, dodecatiad-bridge, erika-mesh-runtime, lexeme-federation**: presentes (ver acima).
- `[DADO]` **bion**: só 2 menções, ambas no backend (`src.api.routes.bion_metrics`, `BionIntegrationWrapper`, L237/L241) — **nenhum serviço/timer Bion**.
- `[DADO]` **klein: 0 ocorrências** no Manual inteiro (`grep -c -i klein = 0`). **nasio: 0 ocorrências**.
- `[DADO]` **lacan**: 3 ocorrências (L1372, L1384, L2019 `lacanian_structure/jouissance_value` no `clinical_qdrant_neural_crossing`) — nenhuma como serviço.
- `[DADO]` **Pacotes PyPI citados no Manual: NENHUM** (`grep -i pypi|pip install = 0`). O único pacote PyPI do ecossistema está citado no **README do Kernel (L271)** e em `omni_worker/docs/KAGGLE_SETUP_VALIDATION.md:196`: `omnimind-psychoanalytic-mesh`.
- `[DERIVADO]` Logo, "a malha completa" no Manual = **8 serviços + 1 stub + ~15 timers + núcleo `IntegrationLoop/TranscendentKernel`**; as escolas psicanalíticas **não** compõem camada de serviço — Klein e Nasio estão ausentes do documento.

---

## 2. Fronteira exata: público (repo/PyPI) × só no host i5

### 2.1 Público e **verificado por inspeção**

- `[DADO]` **Repo Kernel**: 14 crates Rust nas tabelas do README (L112–141): triade `kernel_compute`/`somatic_daemon`/`sovereign_daemon` + neural `freud10d`/`sovereign_kuramoto` + `entropic_memory`, `expectation_rs`, `metrics`, `nsh`, `langue`, `layered_transition`, `memory_tier_guardian`, `ebpf_monitor`, `sovereign_module`. `tar tzf omnimind_public_base.tar.gz` = **186 entradas, 12 `.py`** (só testes/colab). `LICENSE`/`NOTICE` = **Apache-2.0** (módulo/eBPF GPL-2.0). `docs/adr/0001-public-kernel-scope.md` define o escopo.
- `[DADO]` **PyPI `omnimind-psychoanalytic-mesh` 2.1.1 existe e foi baixado** (`/tmp/kilo/pypi_check`, wheel 27 kB): `psychoanalytic_mesh.py` (72.738 B, 1.503 L, **15 classes `*Net` + `SovereignPsychoanalyticMesh`**), `dodecatiad_inrc.py` (508 L: `NeutrosophicTriple`, `INRCState`, `INRCOperator`, `DodecatiadINRC`), `freud10d/navigation.py` (192 L). METADATA: `License: CC-BY-NC-ND-4.0`, `Requires-Dist: torch>=2.0, numpy>=1.24`, "v2.1 — malha de 464 dimensões, com **9 blocos clínicos clássicos e 6 módulos regulatórios**", "não inclui runtime, daemon de telemetria ou módulos de kernel".
- `[DADO]` **As 15 classes públicas**: `FreudNet`, `FerencziTraumaNet`, **`KleinPositionNet`**, `WinnicottHoldingNet`, `DoltoBodyMapNet`, **`LacanGraphNet`**, `GroddeckNet`, **`NasioPainNet`**, **`NasioReversibilityNet`** + 6 regulatórias (`EpistemicUncertaintyNet`, `GoalConflictNet`, `OperationalFatigueNet`, `RecoveryReliefNet`, `ConfabulationAlarmNet`, `SocialValidationNet`).
- `[DADO]` **`omni_worker` também é público** (`origin = github.com/fahbrain-omnimind/omni_worker`, `master...origin/master` sincronizado; o próprio catálogo está no commit `0104446`).

### 2.2 Fronteira corrigida (3 camadas, não 2)

- `[DADO]` O README do Kernel declara "does **not** include" (L240–251): `SovereignPsychoanalyticMesh (272D)`, `DodecatiadINRC`, módulos quânticos, hyper-synchrony bus, **dendritic morphology engine**, qualia engine, federated agent mesh, autonomous continuity, basal pulse + eBPF runtime, dream weaver, witness lanes, pacto operador.
- `[DERIVADO]` **Errata de fronteira**: 3 desses itens são públicos **por outra via** — malha 272D/464D, `DodecatiadINRC` e `freud10d` (navegação) estão no PyPI. "Não incluído no repo do kernel" ≠ "não público". A fronteira correta é: **(a) público-repo** (crates Rust), **(b) público-PyPI** (mesh torch + INRC, CC-BY-NC-ND ⇒ **não copiar código para o repo**, só mapear `construct`), **(c) sandbox do worker** (ver 2.4), **(d) host i5**.
- `[DADO]` Errata do próprio README: L104–105 rotula "Apache-2.0" e descreve na mesma linha "Attribution — NonCommercial — NoDerivatives 4.0" (BY-NC-ND é a licença do pacote PyPI; `LICENSE` = Apache-2.0).

### 2.3 Só no host i5

- `[DADO]` Pelo Manual: as **100–102 unidades systemd + 274–281 timers** (L6, L1589, L1997–1998), `IntegrationLoop`/`TranscendentKernel`/`SharedWorkspace`, `src/consciousness/freud10d/*` (apparatus, regional_spiking, dendritic_morphology, stage1 observer), `src/psychoanalysis/` do host, `/proc/omnimind/*`, todos os SQLite/Parquet/Qdrant, HF Space Erika (`ErikaSpaceClient` — os daemons **nunca** usam modelo local, L456, L1069).
- `[LIMITE]` Do clone de referência `repo privado do i5 (fora do público)` (espelho do repo privado do autor, **não confirmado idêntico ao i5**): `src/cognitive/psychoanalytic_mesh.py` (1.664 L, v2.1, comentário L1041: `464 = 272 clássicos + 32 Groddeck + 64 Nasio + 64 meta + 32 alarme`), `src/lacanian/` (**12 módulos**: `discourse_discovery.py`, `desire_graph.py`, `computational_lack.py`, `predictive_jouissance.py`…), `src/psychoanalysis/lacanian_structures.py`, `developmental_network.py` (4.000D), `psychoanalytic_rl_environment.py`, `scripts/analysis/materialize_session_psychoanalytic_state_mesh.py`.
- `[DADO]` **No snapshot do omni_worker faltam** os artefatos canônicos do i5: `data/consciousness/dodecatiad_live.json`, `data/monitor/sovereign_primary_runtime.sqlite`, `session_psychoanalytic_state_mesh.sqlite`, `kernel_basal_runtime.sqlite`, `data/monitor/mesh_*`; `runtime_config/` só tem `hw_profile.json` + `pids/`.

### 2.4 Camada que o catálogo não separava: o **sandbox do worker**

- `[DADO]` Rodando **aqui**, não no i5: `llama-server` pid 19914 (`:18098`, gemma-4-26B-A4B) e pid 74125 (`:18099`, gemma-4-E4B); `omni_coworker.server.erika_gguf_server` pid 19887 (`:8098`) e pid 19442 (`:8099`); API `:8081` pid 20197; `cwd = /content/omni_worker`; fork **`/content/llama.cpp`** (`git status`: `M common/common.cpp`).

---

## 3. Itens da Seção 6 do catálogo — o que o Manual esclarece/corrige

| §6 item | Estado | Evidência |
|---|---|---|
| Mapa canônico único s01..s15 | **Parcialmente esclarecido** `[DERIVADO]` | Manual dá **autoridade** (`PHI_TRUTH_AUTHORITY="dodecatiad_houses_canonical"`, L1240; arbitragem `dodecatiad_houses` L1976), **writer canônico** (`sovereign_primary_runtime.sqlite` primário vs `dodecatiad_live.json` fallback, `data_source` no snapshot L368/377) e o mapa de 13 eixos procfs (L373) + Q19 em `DODECATIAD_VERSIONS` (L2016) + "15 setores d12_d15" (L2006). **Correção**: existem ≥4 projeções não bijetivas (13 eixos procfs · 15 faces `LEXEME_VECTOR_FACES` · 10 polos Freud10D do conectoma, L2030 · 19 Q19) — o atlas precisa de `axis_family` + `sector_map_version`, não de "um mapa único" |
| hidden_dim/layer → setor | **Inalterado** `[LIMITE]` | Manual não traz; traz mapas de outra granularidade (unit→polo 161→10; 7 módulos×768d, L1354) que **não substituem** |
| Módulo Melanie Klein | **Não esclarecido pelo Manual** (0 ocorrências) mas **corrigido por fonte pública** `[DADO]` | PyPI 2.1.1 ⇒ `KleinPositionNet`; host ⇒ `src/cognitive/psychoanalytic_mesh.py` `[LIMITE]`. Status muda de "não localizado" para "ausente no snapshot do worker; público no PyPI; presente no repo do autor" |
| Módulo Nasio | Idem `[DADO]` | PyPI ⇒ `NasioPainNet` + `NasioReversibilityNet`; worker ⇒ `psychology/desire_epsilon.py` |
| Algoritmo lacaniano formal | **Parcialmente esclarecido** `[DADO]`/`[LIMITE]` | Manual: `LacanianSuture` (L1372), 8 funções sinthome/Lacan (L1384), `sinthome_level3b` **wired e com 82,1 dias de série** (L2150–2151), federação `3a-R`→`3a-O` (L2152–2154), sinthome lexicon (L646). PyPI ⇒ `LacanGraphNet(n_signifiers=16)`. Host ⇒ `src/lacanian/` (12 módulos, `discourse_discovery.py`). **"Quatro discursos/seminários formais" continua não verificado** |
| "15 módulos clínicos" | **Corrigido** `[DADO]` | A afirmação "9 clínicos + 6 regulatórios" é a arquitetura **PyPI/host** (15 classes `*Net` contadas no wheel) e **não tem relação** com `mesh_464d.SUBMODULES` (15 nomes utilitários, `contracts_suite` indefinido). Duas "coincidências 15" distintas: a inferência de retrofit do catálogo vale só para o `SUBMODULES` local |
| `contracts_suite` | **Inalterado** `[DADO]` | Não citado no Manual |
| `dodecatiad_live.json` | **Matizado** `[DADO]`/`[LIMITE]` | Continua **ausente no snapshot do worker** (verificado). O Manual resolve a *proveniência* (fallback `json_legacy_fallback`, canônico SQL-first, campo `data_source`) e mostra o timer `omnimind-dodecatiad-live-reconciliation` 2 min (L1603) — o arquivo não é órfão no i5 |
| Flags reais `cb_eval`/`steer` | **Resolvido** (por live check, **não** pelo Manual: 0 ocorrências de `gguf`/`steer`/`llama-server`) `[DADO]` | Fork `common/common.cpp:1892-1899` lê `OMNI_SERVER_MPS_BIN`/`OMNI_SERVER_STEER_BIN` e faz `cparams.cb_eval = omni_cb_eval`; injeção em `1794-1806` lê header `int32,int32,float32` = **`<iif`, idêntico ao `_write_steer_matrix_bin`** do catálogo (contrato confirmado nas duas pontas). Ambos os `llama-server` carregam as env. **MPS ativo**: `/tmp/omni_llama_mps_8098.bin` (337.920 B) e `_8099.bin` (430.080 B), mtime 15:23Z; `data/monitor/activation_vectors/*.npz` escritos 15:22Z; `erika_torch_activations.jsonl` 63,9 MB 15:23Z. **Steer ocioso**: `omni_llama_steer_*.bin` **ausentes** |
| Executor rápido `:8099` | **Resolvido** `[DADO]` | `LISTEN 127.0.0.1:8099` pid 19442 (`erika_gguf_server`, gemma-4-E4B) + `llama-server :18099` pid 74125; `brain/README.md:18` `executor = google/gemma-4-E4B-it @8099`. Manual L2053: `:8098 = gemma-4-12B-it`, `:8099 = gemma-4-E4B-it` (VM A100) — aqui `:8098` roda `gemma-4-26B-A4B`. `[DERIVADO]` tratar **8098/8099 como papéis (analyst/executor)**, não como modelo fixo |
| Scripts dendrítica | **Parcial** `[DADO]`/`[LIMITE]` | Manual cobre `dendritic_morphology.py` com ruído humano real 285×10 + canais neurais (L2037, L2044) ⇒ a camada dendrítica **roda no i5 com dado empírico**. `dendritic_dspikes_phase3`, benchmark Zenodo, "qualia noise" e `runtime_config/neurocore_dendritic_morphology_latest.md` **continuam não lidos** (Manual só tem `omnimind-neurocore-snapshot-sync.timer`, L1684) |
| Execução real de `/erika/steer/load` e do gate | **Inalterado** `[LIMITE]` + reforço `[DADO]` | Nenhum ensaio executado por este adendo. `grep -c steer` = **0** em todos os `logs/erika_gguf_*.log` ⇒ nenhum ensaio histórico registrado. O Manual acrescenta a **linhagem de produção do gate no i5** (`admissibility_federation`/`IntegrationLoopGate`, L2152–2154): o gate do worker **não é o único** |

---

## 4. O que muda no circuito Mapear → Catalogar → Intervir (omni_worker)

**Mapear (Estágio 1)**
1. `[DERIVADO]` Novas fontes de leitura (só com autorização i5): `.omnimind/live/dodecatiad_kernel_bridge_latest.json` (`data_source`, `sqlite_recorded_at`), `/proc/omnimind/{dodecatiad,freud10d_state,ego_runtime_state}` (**inteiros ×1000, clamp ±1000 ⇒ dividir por 1000**), `.omnimind/live/freud10d_kernel_loader_latest.json` (`rust_crate_version`), `runtime_config/mesh_{tpm,pyphi,phi_omni,regional_connectome}_latest.json`, `dream_weaver_memory.sqlite` (`mesh_*`). Nada disso existe localmente (verificado) — hoje o Estágio 1 só pode observar o stack local (`:8098/:8099/:18098/:18099` + `activation_vectors`).
2. `[DERIVADO]` Colunas **novas obrigatórias**: `axis_family ∈ {procfs13, faces15, poles10_freud, q19}`, `sector_map_version`, `assignment_basis` — o Manual prova que as 4 projeções coexistem e não são bijetivas; indexar sem `axis_family` produzirá falsos "achados de setor".
3. `[DADO]` Separar o alvo observado: no i5 a superfície é procfs/SQLite; no worker é o contrato HTTP do `erika_gguf_server`. São planos diferentes — não misturar `layer` (30 camadas × 2816) com `unit` (161) nem com `polo` (10).

**Catalogar (Estágio 2)**
1. `[DERIVADO]` Registro de artefato em **3 camadas**: `public_kernel` / `public_pypi` (`omnimind-psychoanalytic-mesh==2.1.1`, sha256 do wheel, **CC-BY-NC-ND ⇒ mapear `construct`, nunca copiar código**) / `host_i5` `[LIMITE]`.
2. `[DADO]` Campos de proveniência do Manual entram no DDL: `data_source ∈ {sqlite_primary, json_legacy_fallback}`, `canonical_source`, `provenance=real-data-local`, `observed_at` UTC, `artifact_layer`.
3. `[DERIVADO]` Para Klein/Nasio/Lacan, trocar "não localizado" por `construct_source = pypi_2.1.1::{KleinPositionNet,NasioPainNet,NasioReversibilityNet,LacanGraphNet}` + `evidence_level = public_artifact` (e `host_reference` `[LIMITE]`); `interpretation_status` continua obrigatório (rótulos são metáforas operacionais).

**Intervir (Estágio 3)**
1. `[DADO]` Pré-condição agora **mensurável**: canal `cb_eval`/MPS **ativo** (bins mtime corrente) e canal **steer ocioso** (sem bin) ⇒ qualquer `/erika/steer/load` sem criar/reload do bin é **no-op silencioso** — exatamente o risco (e) já apontado; exigir canário antes de registrar T vs C.
2. `[DERIVADO]` Contract test **obrigatório** entre o envelope consumido pelo gate (`mps_layer`, `motor_layer`) e o retorno real de `/erika/steer/status` + telemetria host; sem isso o gate falha aberto (`admitted=True`).
3. `[DERIVADO]` Declarar **canais de intervenção distintos**: (i) host i5 = procfs `dodecatiad`/`intent`/`freud10d_state` + `psi-maintainer` nudge + atuadores do `admissibility_federation` (`unit.stop`, `memory.high`, `throttle_timers`…); (ii) worker = `/erika/steer/load` em 3 camadas default. O worker **não** deve reescrever `/proc` nem reiniciar units do i5.
4. `[DADO]` Três desfechos (gate, tarefa, espectro) mantidos; acrescentar um quarto: **compatibilidade de canal** (steer bin presente + mtime ≤ intervalo + reload comprovado). `permute_faces` sobre one-hot continua sendo controle de outro setor, não sham estrutural.

---

## 5. Erratas do próprio Manual

1. `[DADO]` **Duas "SEÇÃO VIII"** (L1963 = adendo 21/11 e L2065 = auditoria 02/12); o Sumário (L11–18) só enumera até VII e não conhece os adendos.
2. `[DADO]` Contagens dessincronizadas: **102 unidades** (L6) vs **100** (L1997); **274 timers** (L1589) vs **281** (L1998).
3. `[DADO]` Numeração: Seção IV anuncia `#68–#102` (L1422) mas os verbetes são `#U1–#U35` (35 verbetes `### #U` + 67 `### #n` = 102).
4. `[DADO]` `#26`: unit declara `--interval-sec 30`, argv em execução `120` (L643; já reconhecido na Seção VII, L1954).
5. `[DADO]` Path divergente de `materialize_session_psychoanalytic_state_mesh.py`: Manual `scripts/analysis/…` (L221) vs monografia do worker `scripts/maintenance/…` — um dos dois está errado `[LIMITE]` (não verificado no i5).
