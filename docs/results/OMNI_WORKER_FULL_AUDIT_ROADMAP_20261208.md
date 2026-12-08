# `omni_worker` — Auditoria Completa de Sistemas, Bancos SQLite, Cosmo 10K, Pesquisa & Roadmap (2026-12-08)

- **Escopo**: Auditoria read-only estritamente em CPU (`CUDA_VISIBLE_DEVICES=""`), sem tocar nos servidores L4 (`:8098`, `:8099`, `:8081`) e sem consumo de API paga.
- **Repositório**: `/content/omni_worker` (`HEAD`: `f2cf68d`, paridade confirmada entre `origin` GitHub e `gitlab` em `f2cf68dc52fc8bea85e28265ae4d6d4a9cf7daa3`).
- **Convenção epistêmica**: **`[DADO]`** (verificado diretamente em SQLite/arquivos/CLI), **`[INTERPRETAÇÃO]`** (diagnóstico causal/arquitetural), **`[PENDÊNCIA]`** (lacuna, drift ou débito aberto), **`[PRÓXIMO PASSO]`** (ação executável).

---

## 1. Auditoria Cross-Table dos Bancos SQLite (`/content/omni_worker/data/`)

### 1.1 Bancos Vivos de Runtime, Governança & Memória `[DADO]`

| Banco (`data/...`) | Tamanho | Tabelas & Contagens | Último Timestamp (`MAX`) | Estado / Consistência |
|---|---:|---|---|---|
| [`integration_loop.sqlite`](file:///content/omni_worker/data/integration_loop.sqlite) | 36,584 KB | `cycles`: **6,499** (`ok`: 6,470; `partial`: 30 — nota: soma 6,500 se 1 ciclo em escrita/concorrência; snapshot read-only reportou 6,499) | `1796728088.55` (`2026-12-08T11:08:08Z`) | Ativo (~1 ciclo/min desde `2026-12-01T18:28:23Z`); `error` vazio nos ciclos `ok`. |
| [`shared_workspace.sqlite`](file:///content/omni_worker/data/shared_workspace.sqlite) | 390,868 KB | `events`: **207,791** | `1796728089.82` (`2026-12-08T11:08:09Z` em `feedback.loop`) | **Tipo misto em `events.ts`** (ISO-8601 string + float Unix epoch). `kernel.workspace.ignition` (`9,765` rows) parou em `1796722345.90` (~09:32Z). |
| [`memtrias.sqlite`](file:///content/omni_worker/data/memtrias.sqlite) | 55,596 KB | `memories`: **3,180** (`body`: 2,720; `machine`: 205; `document`: 108; `dream`: 75; `instance`: 50; `interaction`: 10; `state`: 10; `cli_supervision`: 2; `user`: 1) | `1796728076.40` (`2026-12-08T11:07:56Z`) | `0` embeddings nulos/vazios; namespace `body` ativo em tempo real; `document`/`machine`/`state`/`user` estáveis pós-reidratação. |
| [`somatic_probes.sqlite`](file:///content/omni_worker/data/somatic_probes.sqlite) | 21,728 KB | `probes`: **10,835** | `2026-12-08T11:07:55Z` | Ativo desde `2026-11-04T10:07:01Z`; último probe: CPU `43.9%`, RAM `11.196 / 56.863 GB`, swap `0.0 GB`, `load1=6.68`. |
| [`node.db`](file:///content/omni_worker/data/node.db) | 6,636 KB | `trust_events`: **82,324**; `trust_scores`: **10**; `artifacts`: **208**; `quarantine_records`: **1**; `circuit_breakers`: **0**; `missions`: **0** | `2026-12-08T11:08:09Z` (`trust_scores`) | `CodeAgent` com trust **`0.1`** (9 demais estágios em `1.0`); `208` artifacts `kind='witness'` com `verdict=''`; `1` quarentena (`stage.s`, `2026-12-01`). |
| [`scars.sqlite`](file:///content/omni_worker/data/scars.sqlite) | 28 KB | `scars`: **36** (todas `orchestration_stall`, `high`, `integrated_as_identity_structure`) | `1796638988.92` (`2026-12-07T10:23:08Z`) | Estável, sem novas cicatrizes nas últimas ~24h. |
| [`api_auth_audit.sqlite`](file:///content/omni_worker/data/api_auth_audit.sqlite) | 24 KB | `api_auth_sessions`: **41** | `2026-12-08T10:51:46Z` | Sessões `autonomous_ephemeral`, `rotated_count=0`. |
| [`hawking.sqlite`](file:///content/omni_worker/data/hawking.sqlite) | 16 KB | `evap_history`: **0**; `knowledge`: **0** | `None` | Schema criado, **não populado** em disco. |
| [`node.sqlite`](file:///content/omni_worker/data/node.sqlite) | 0 KB | (sem tabelas) | `None` | Arquivo vazio (0 B) coexistindo com `node.db`. |

### 1.2 Bancos Experimentais, Psicodiagnóstico-V, Gemma-4 & Acervo `[DADO]`

| Grupo / Banco | Tamanho | Tabelas & Contagens Principais | Última Data |
|---|---:|---|---|
| [`psicodiagnostico_v/embodied_psychodiagnostic_bank.sqlite`](file:///content/omni_worker/data/psicodiagnostico_v/embodied_psychodiagnostic_bank.sqlite) | 40,704 KB | `benchmark_runs`: 389; `models`: 54; `module_scores`: 1,805; `mps_bateria_records`: 909; `rorschach_b_runs`: 5,875; `v10_runs`: 124; `v10_scene_scores`: 1,504; `mmpi_profiles`: 124; `quati_profiles`: 228; `quota_schedule_queue`: 26 | `2026-10-30T10:27:18Z` |
| [`psicodiagnostico_v/v10_colab_benchmark.sqlite`](file:///content/omni_worker/data/psicodiagnostico_v/v10_colab_benchmark.sqlite) | 39,328 KB | `cognitive_runs`: 640; `rorschach_b_runs`: 6,059; `v10_runs`: 1,360 | `2026-10-30T10:27:18Z` |
| [`psicodiagnostico_v/gemma4_runs_20261030/v10_colab_benchmark.sqlite`](file:///content/omni_worker/data/psicodiagnostico_v/gemma4_runs_20261030/v10_colab_benchmark.sqlite) | 34,816 KB | `cognitive_runs`: 800; `rorschach_b_runs`: 5,099; `v10_runs`: 1,760 | `2026-10-30 16:11:18` |
| [`psicodiagnostico_v/judges/hf_protocol/v10_colab_benchmark.sqlite`](file:///content/omni_worker/data/psicodiagnostico_v/judges/hf_protocol/v10_colab_benchmark.sqlite) | 6,672 KB | `cognitive_runs`: 640; `rorschach_b_runs`: 204; `v10_runs`: 1,360 | `2026-09-17 21:15:47` |
| [`psicodiagnostico_v/comparative_architectures_battery.sqlite`](file:///content/omni_worker/data/psicodiagnostico_v/comparative_architectures_battery.sqlite) | 140 KB | `comparative_turns`: 224; `model_basal_envelopes`: 2 | `2026-11-06T02:59:46Z` |
| [`psicodiagnostico_v/lumi_psychodiagnostic_bank.sqlite`](file:///content/omni_worker/data/psicodiagnostico_v/lumi_psychodiagnostic_bank.sqlite) | 16 KB | `lumi_benchmark_runs`: 4; `mps_bateria_records`: 4 | `2026-11-06T00:54:33Z` |
| `psicodiagnostico_v/data_sanitized/*.sqlite` (2 arquivos) | 0 KB | (sem tabelas) | `None` |
| [`hf_gemma4/gemma4_t4x2_v2_results.sqlite`](file:///content/omni_worker/data/hf_gemma4/gemma4_t4x2_v2_results.sqlite) | 35,948 KB | `generation_records`: 205; `experiment_ledger`: 205; `cascade_events`: 2,440; `latent_layer_metrics`: 1,620; `loto_episode_accumulators`: 540; `steering_calibration`: 62; `memory_snapshots`: 15; `budget_events`: 11; `run_metadata`: 3 | `2026-11-02T16:09:04Z` |
| [`hf_gemma4/gemma4_e4b_l4_results.sqlite`](file:///content/omni_worker/data/hf_gemma4/gemma4_e4b_l4_results.sqlite) | 1,000 KB | `generation_records`: 126; `experiment_ledger`: 124; `latent_layer_metrics`: 1,492; `run_metadata`: 10; `event_locked_snapshots`: 0 | `2026-11-02T05:06:52Z` |
| [`hf_gemma4/gemma4_t4x2_cascade_results.sqlite`](file:///content/omni_worker/data/hf_gemma4/gemma4_t4x2_cascade_results.sqlite) | 832 KB | `generation_records`: 200; `experiment_ledger`: 200; `cascade_events`: 1,668; `run_metadata`: 4 | `2026-11-01T17:13:30Z` |
| `hf_gemma4/canary_test.sqlite` & `canary_v2_test.sqlite` | 60 / 88 KB | `generation_records`: 4 / 2; `latent_layer_metrics`: 0 / 36 | `2026-11-01` |
| `basal_vs_modulated_280turns_*.sqlite` (4 bancos: Nov05, Dec03, Dec03_inst, Dec06_postfix) | 240–300 KB | `battery_turns`: 280 / 272 / 272 / **272**; `basal_envelope`: 2 cada | `2026-12-06T18:22:13Z` |
| `circuit_study_*_20261127..28/circuit_ledger.sqlite` (8 bancos) | 32–156 KB | `circuit_runs`: 36 (×5), 21 (`cmc`), 15 (`iit3`), 5 (`calibrated`) | `2026-11-27..28` |
| [`swe_mps_ablation_20261105.sqlite`](file:///content/omni_worker/data/swe_mps_ablation_20261105.sqlite) | 36 KB | `ablation_summary`: 4; `ablation_turns`: 19 | `2026-11-05T12:59:39Z` |
| [`erika_quant_benchmark.sqlite`](file:///content/omni_worker/data/erika_quant_benchmark.sqlite) | 48 KB | `erika_benchmark_results`: 60 | `2026-11-12 16:25:25` |
| [`autonomous_study_20261127/study_telemetry.sqlite`](file:///content/omni_worker/data/autonomous_study_20261127/study_telemetry.sqlite) | 304 KB | `turns`: 39 | `2026-11-27` |
| [`study_datasets/omnimind_acervo_livros/acervo_livros_manifest.sqlite`](file:///content/omni_worker/data/study_datasets/omnimind_acervo_livros/acervo_livros_manifest.sqlite) | 84,060 KB | `documentos`: **1,177** (`14.66 GB`); `chunks_metadados`: **556,858** | — |
| [`gemelo_retired_20261206/extracted/sovereign_gemelo_runtime_retired_20261206.sqlite`](file:///content/omni_worker/data/gemelo_retired_20261206/extracted/sovereign_gemelo_runtime_retired_20261206.sqlite) | **7,547,724 KB (~7.2 GiB)** | `sovereign_gemelo_runtime_snapshots`: 36,444; `tensor_network_metrics`: 0 | `1796578228.49` (`2026-12-06`) |

### 1.3 Inconsistências Cross-Table & Gaps `[INTERPRETAÇÃO]` / `[PENDÊNCIA]`

1. **`[PENDÊNCIA]` Tipagem mista em `shared_workspace.sqlite` (`events.ts`)**: mistura strings ISO-8601 (`'2026-12-08T09:38:53...'`) com floats Unix epoch (`1796728089.82`). Em SQLite, `MAX(ts)` sobre coluna mista retorna a string ISO antiga (`09:38:53`) em vez do epoch mais recente (`11:08:09`), mascarando eventos vivos.
2. **`[PENDÊNCIA]` Gap em `kernel.workspace.ignition`**: último evento registrado em `1796722345.90` (~`09:32:25Z`), enquanto `kernel.cycle`/`feedback.loop` continuam ativos até `11:08:09Z` (~1h35min sem ignições registradas).
3. **`[PENDÊNCIA]` `node.db` — `CodeAgent` e `artifacts`**: `CodeAgent` está com `trust_score = 0.1` (piso de baixa confiança), `208` registros de `artifacts` (`kind='witness'`) têm `verdict=''` vazio, e `circuit_breakers`/`missions` estão com `0` linhas.
4. **`[PENDÊNCIA]` Arquivos 0 KB / legados**: `data/node.sqlite` (0 B), `psicodiagnostico_v/data_sanitized/*.sqlite` (0 B) e `hawking.sqlite` (0 rows) ocupam espaço de catálogo sem dados. Além disso, `git status` acusa **64 `.npz` deletados** em `data/monitor/activation_vectors/` e **3 PNGs modificados** em `docs/figures/`.
5. **`[PENDÊNCIA]` Disco**: `gemelo_retired_20261206/...sqlite` consome **7.2 GiB** locais descompactados além de `acervo_index.faiss` (**4.04 GiB**).

---

## 2. Auditoria da Campanha Cosmo Post-Fix 10K (`batch_01..batch_20`)

### 2.1 Estado dos Lotes vs. `cosmo_postfix_10k_progress.md` & Watcher `[DADO]`

- **Arquivos verificados**: [`data/cosmo_postfix_10k_20261206/`](file:///content/omni_worker/data/cosmo_postfix_10k_20261206/), [`post_batch_watcher_state.json`](file:///content/omni_worker/data/cosmo_postfix_10k_20261206/post_batch_watcher_state.json), [`progress.jsonl`](file:///content/omni_worker/data/cosmo_postfix_10k_20261206/progress.jsonl), [`docs/results/cosmo_postfix_10k_progress.md`](file:///content/omni_worker/docs/results/cosmo_postfix_10k_progress.md), [`docs/results/COSMO_10K_COMPARATIVE_AUDIT_20261208.md`](file:///content/omni_worker/docs/results/COSMO_10K_COMPARATIVE_AUDIT_20261208.md) e [`logs/post_batch_500_watcher.log`](file:///content/omni_worker/logs/post_batch_500_watcher.log).
- **Cobertura de execução**: **20/20 lotes concluídos** (`batch_01`..`batch_20`), com **0 lotes pendentes** de calibração `v3`, juiz `upstage/solar-mini-4-5` ou `hf_sync` (`20/20` = `"ok"` em `post_batch_watcher_state.json` e na tabela de progresso atualizada em `2026-12-08T07:11:41Z`).
- **Totais verificados**:
  - **Bruto (`N = 10,173`)**: `v2_frozen = 9,118 / 10,173` (**89.63%**); `v3_calib = 9,305 / 10,173` (**91.47%**, `+187` recuperados). `baseline` (`n=5,086`): `v2=87.24%`, `v3=89.60%` → `cognitive_gate` (`n=5,087`): `v2=92.02%`, `v3=93.34%` (**Δ = +3.74 pp**).
  - **Dedup-Last (`N = 10,000` `case_id`s únicos, conforme `COSMO_10K_COMPARATIVE_AUDIT_20261208.md`)**: `v2_frozen = 8,978 / 10,000` (**89.78%**; `baseline 87.40%` → `gate 92.16%`, `+4.76 pp`); `v3_calib = 9,162 / 10,000` (**91.62%**; `baseline 89.78%` → `gate 93.46%`, **`+3.68 pp`**, `Fisher p = 3.40e-11`).
- **Nota de localização de scripts**: `scripts/post_batch_500_watcher.py` e `scripts/rescore_cosmo_calibrated.py` não residem na raiz de `scripts/` no snapshot atual (apenas `logs/post_batch_500_watcher.log` e `scripts/gemma4_diag_battery/rescore_hf_blocks.py` / `scripts/run_cosmo_postfix_10k.sh` estão presentes).

### 2.2 Pendências no Pós-Fix 10K `[PENDÊNCIA]`

1. **Duplicatas em `batch_02/results.json`**: contém **673** registros (`500` únicos + `173` extras em 87 `case_id`s de `blind`). `cosmo_postfix_10k_progress.md` soma o bruto (`10,173`), enquanto a auditoria comparativa usa o deduplicado (`10,000`).
2. **Duplicatas em `checkpoint_records.jsonl` (`batch_01`) e `progress.jsonl`**: `batch_01/checkpoint_records.jsonl` tem **1,500** linhas (vs. `500` em `results.json`) e `progress.jsonl` tem **31** linhas (`batch_01` ×3; `batch_05..13` ×2).
3. **Ausência de JSON pooled oficial Post-Fix**: existe `docs/results/cosmo_erika_3aO_N10000_pooled_20261206.json` (pré-fix), mas ainda não há um `cosmo_postfix_10k_pooled_20261208.json` consolidado em `docs/results/` (embora exista o `.md` comparativo).

---

## 3. Revisão de Docs, Estudos, Acervo, HF & Upstream

### 3.1 Documentação & Governança `[DADO]` / `[PENDÊNCIA]`

- **Volume de docs**: **445 arquivos `.md`** em [`docs/`](file:///content/omni_worker/docs/) (incluindo [`DOCS_INDEX.md`](file:///content/omni_worker/docs/DOCS_INDEX.md), [`PENDING_ROADMAP.md`](file:///content/omni_worker/docs/PENDING_ROADMAP.md), `audit/`, `audits/`, `results/`, `studies/`).
- **`[PENDÊNCIA]` Divergência com `OW-AUD-023_docs_data_backup_governance.md`**: a meta de governança pública estabelece **≤ 100 documentos de referência** no git (movendo detalhe fase-a-fase para `data/review_batches/`), mas o repositório está em **445 `.md`** (4.45× acima do alvo).
- **Resultados recentes P7 verificados (`2026-12-07..08`)**:
  - [`cellgemma_vs_e4b_bio_neuro_20261207.json`](file:///content/omni_worker/docs/results/cellgemma_vs_e4b_bio_neuro_20261207.json): `gemma-4-E4B` (`87.5%`, `pr_traj=4.4394`) vs. `cellgemma-e4b` (`0.0%`, `pr_traj=1.0616`, `n=32`).
  - [`DELEGATION_ATTRACTOR_MPS_20261208.md`](file:///content/omni_worker/docs/results/DELEGATION_ATTRACTOR_MPS_20261208.md): bateria 2×2 (`n=24`), separação espectral por modelo (`E4B` vs `26B-A4B`: `chi_eff` `p=3.66e-5`, `svd_entropy` `p=3.66e-5`), sem efeito de restrição de cota (`p>0.88`).
  - [`cosmo_1000_postfix_language_mps_audit_20261207.json`](file:///content/omni_worker/docs/results/cosmo_1000_postfix_language_mps_audit_20261207.json): correlação Spearman `svd_entropy_mean` × `lexical_ttr` (`rho=0.5319`, `n=1000`).

### 3.2 Acervos Locais, HuggingFace & Upstream `[DADO]`

- **`/content/acervo_livros`**: `1,177` documentos (`13.65 GiB`, `556,858` chunks) em 6 categorias + `saude_mental_manuais_20261207.parquet` (`3.64 MB`).
- **`/content/acervo_vetorizado`**: índice FAISS (`4.04 GiB`), `11,634` arquivos, `136,539` chunks (`all-MiniLM-L6-v2`), `acervo_manifest.sqlite` (`779.9 MB`), `acervo_hypergraph.sqlite` (`88.8 MB`).
- **`/content/neuro_system_engineering_mathematics`**: `773` linhas em `audit.csv`, `45` PDFs brutos + `45` `.txt` extraídos + `graph_math/`, `graphs_rich/`, `manuscripts/`, `vectors_chunks/`.
- **HuggingFace (`fabricioslv*`)**: **140 datasets** ativos (entre os mais recentes: `fabricioslv/erika-kaggle-task-bus` `2026-12-08T11:00Z`, `fabricioslv/omnimind-cosmo10k-artifacts` `2026-12-08T07:11Z`, `fabricioslv/omnimind-chat-sessions` `2026-12-08T05:16Z`).
- **Upstream `Doxihewu-OmniMind-Kernel`**: `HEAD` remoto em `fd691837295c0241f51257ca974c383c5d2e2a31` (`github.com/fahbrain-omnimind/Doxihewu-OmniMind-Kernel`). Em `omni_worker/vendor/kernel/` há **6 crates** compiladas localmente (`entropic_memory`, `expectation_rs`, `freud10d`, `kernel_compute`, `metrics`, `sovereign_kuramoto`), enquanto o kernel completo documentado em `kernel_security_audit_en.md` / `SOVEREIGN_DAEMON_TRANSCENDENT_KERNEL_RUST_PORT_20261206.md` tem **14 crates** (incluindo `sovereign_daemon`, ainda em fase de port).

---

## 4. Roadmap de Execução Priorizado `[PRÓXIMO PASSO]`

| Prioridade | Frente | Ação Concreta | Critério de Pronto | Status (2026-12-08) |
|---|---|---|---|---|
| **P0** | **Higiene Git & Artefatos** | Decidir sobre os 64 `.npz` deletados em `data/monitor/activation_vectors/` (git rm ou restore) e revisar os 3 PNGs modificados em `docs/figures/`. | `git status` limpo sem deleções pendentes não intencionais. | ✅ **FEITO** — 128 `.npz` deletados confirmados como movidos para `data/monitor/archive_npz/` (gitignored via `*.npz`); commit `eadadb4` + `9560e3b`, push GitHub+GitLab. |
| **P0** | **Cosmo Post-Fix 10K Closure** | Gerar `docs/results/cosmo_postfix_10k_pooled_20261208.json` deduplicado (`N=10,000`, `keep-last`) e anotar em `cosmo_postfix_10k_progress.md` a anomalia de `batch_02` (`673` vs `500`). | JSON pooled oficial + nota de deduplicação sincronizados no git/HF. | ✅ **FEITO** — `cosmo_postfix_10k_pooled_20261208.json` commitado em `0da71a2`. |
| **P1** | **Normalização SQLite (`shared_workspace` & `node.db`)** | Padronizar `events.ts` para epoch float (ou view ISO/epoch consistente), investigar parada de `kernel.workspace.ignition` (`09:32Z`), auditar `CodeAgent` (`trust=0.1`) e remover arquivos 0 KB (`node.sqlite`, `data_sanitized/*.sqlite`). | Queries temporais consistentes entre `integration_loop`, `shared_workspace` e `somatic_probes`. | ✅ **FEITO** — ver §5 abaixo. |
| **P1** | **Pendências P7 de `PENDING_ROADMAP.md`** | (1) Formalizar separação `P` vs `O` (Síntese Quântico-Termodinâmica); (2) Concluir fiação `OMNI_LACK_BRIDGE` + `StateEnvelope v1` (`P1–P8`: Schmitt, Oja/R² sob Banach `||W||_2 <= 0.85`). | Testes herméticos passando + validação runtime documentada. | ⬜ **ABERTO**. |
| **P2** | **Governança Docs (`OW-AUD-023`)** | Consolidar/arquivar relatórios fase-a-fase de `docs/results/` e `docs/audit/` para `data/review_batches/` visando reduzir `docs/` de `445` para `<= 100` `.md` canônicos. | `docs/` enxuto com `DOCS_INDEX.md` 100% íntegro. | ⬜ **ABERTO**. |
| **P2** | **Port Kernel & Limpeza de Disco** | Avaliar arquivamento/remoção da cópia local descompactada `gemelo_retired_20261206/...sqlite` (`7.2 GiB`, já no HF `omnimind-retired-bodies`) e avançar o port das crates faltantes de `Doxihewu-OmniMind-Kernel` (`sovereign_daemon`). | +7.2 GiB livres em disco e paridade documentada com `fd691837`. | ⬜ **ABERTO**. |

---

## 5. Execução P1 — Normalização SQLite & node.db (Devin, 2026-12-08T19:4xZ)

### 5.1 `events.ts` misto → **CORRIGIDO** `[DADO]`

- **Causa raiz identificada**: produtor externo `scripts/vm_activity_logger.py` (não rastreado no git; encerrou ~`09:45Z` após evento `grade=CONTENDED` de psi_mem/psi_io) inseria `ts` ISO-8601 direto no SQLite, bypassando `bus.publish` (que sempre emite `time.time()` float). Todas as **998** linhas `typeof(ts)='text'` eram `soma.vm_proprioception` (`2026-12-07T16:57Z` → `2026-12-08T09:38Z`).
- **Migração aplicada**: 998/998 linhas convertidas para epoch float via `datetime.fromisoformat` (backup consistente prévio em `data/backups/shared_workspace_pre_ts_norm_20261208.sqlite`, 437 MB, `Connection.backup`). Restam `0` linhas text.
- **Hardening de código**: `shared_workspace/store.py::coerce_ts()` normaliza ISO-8601/lixo → epoch (fallback `time.time()`); chamado em `store.put` e em `bus.publish` para `ts` não-numérico. Regressão: `tests/test_shared_workspace.py::test_ts_coercion_mixed_types` (9/9 PASS, ruff clean).

### 5.2 `kernel.workspace.ignition` gap → **NÃO-DEFECT (regime real)** `[DADO]`/`[INTERPRETAÇÃO]`

- Última ignição `09:32:25Z`; o fix `b0c18cc` (`09:43:53Z`) passou a alimentar o gate com `coherence_now` real — antes `coherence_t` (chave inexistente no payload de `metastability`) era `None` e o gate era vacuoso (`coherence is None → ignited`).
- Estado real [DADO]: `coherence_now = 1 − 2·pstdev(canais)` ≈ `0.22–0.40` desde ~`10:00Z` (< `THETA_COHERENCE=0.5`), porque os canais estão heterogêneos (`vram_ratio≈0.84`, `cpu≈0.2–0.6`, `psi_*≈0`). Ignição honesta: **o sistema está em regime sub-threshold**, não há bug de emissão (`kernel.workspace` segue publicando 1/ciclo).
- **Fechamento de semântica (2026-12-08, mesmo dia)** `[DADO]`: auditoria Hermes/OpenCode (`staging/coherence_matrix_audit_20261208/`) confirmou que `coherence_now` mede só dispersão de pressão de hardware — não coerência de malha. Implementado `mesh_coherence` em `kernel_daemon/ignition.py` como **observabilidade** (não gate): `1 − 2·pstdev` sobre `phi_meta.integration`, `phi_meta.cohesion`, `sovereign_kuramoto.kuramoto_r_triad`, `synergy_proxy`, `coherence_now`, + `degenerate_channels` flag por ciclo. **Round-2 audit achou degenerescência de medição** [DADO]: `phi_meta` tem `n_distinct_states=2/40` (entropia ~0 → MI=0 por construção); `synergy` mede séries binárias de prefixos constantes (MI=0 por construção, mesmo com bus a 57 evt/h); `kuramoto_r`≈0.97 é enviesado-alto (state_vec quase constante → fases em banda estreita). Gate permanece no canal somático até as métricas informacionais serem des-degeneradas (não gatear sobre artefato). **Correções aplicadas (mesmo dia)** `[DADO]`: `synergy_counts` (MI sobre séries de *contagem* de eventos/prefixo, binned 0/1/2/3+) — vivo sob prefixos constantes; `phi_meta` agora persiste `element_states` + `saturation_warning`; kuramoto payload expõe `state_10d`/`initial_phases`/`phase_spread`; metastability com **envelope de capacidade** (`OMNI_GPU_TDP_W`/`OMNI_GPU_TJMAX_C`/`OMNI_CYCLE_BUDGET_S` env > autodetect por `gpu_name` > default) + canal `gpu_util` (trabalho real ≠ memória alocada — VRAM alta em servidor é regime normal, não pressão).

### 5.3 `node.db` audit → **NÃO-DEFECT + 2 notas** `[DADO]`

- **`CodeAgent trust=0.1`**: score honesto — `60×review_dissent` (−0.2, judge/audit rejeitaram iterações) vs `10×tests_passed` (+0.1), clamp [0,1]. Último evento `2026-12-07T10:23Z`. Não é corrupção.
- **`artifacts` `verdict=''`**: semântica esperada — `verdict` não é usado para `kind='witness'` (conteúdo está em `content`). Nota: ~120 das 210 linhas são writes de teste/smoke (`type: alpha|beta|gamma|test|audit.test.event`) que vazaram para o `node.db` de produção — hermeticidade de scripts, não defeito de schema. Linhas preservadas (mirror de auditoria append-only).
- **`circuit_breakers`/`missions` = 0 linhas**: tabelas provisionadas mas não wireadas (breakers persistem em JSON próprio; orchestrator não usa `missions`). Débito de design, não corrupção.

### 5.4 Arquivos 0 KB → **REMOVIDOS** `[DADO]`

- `data/node.sqlite` (0 B, sem nenhuma referência no código), `data_sanitized/embodied_psychodiagnostic_bank.sqlite` (0 B) e `data_sanitized/v10_colab_benchmark.sqlite` (0 B) removidos. `hawking.sqlite` (16 KB, schema `evap_history`/`knowledge` criado mas 0 rows) **mantido** — engine wireada em `psychology/hawking_motivation.py` e mapeada em `store/hypergraph_query.py`, apenas nunca populada.
