<!-- doc_id: OW-OPS-002 | title: Pending Roadmap — omni_worker (2026-11-02) | author: devin | requester: artifice-operator | project: omni-agent-coworker (kaggle) | date: 2026-11-02 | status: active -->

# Pending Roadmap — omni_worker

Regra: NADA de placeholder. Cada item = implementação + testes herméticos
+ validação runtime nos brains Gemma online (:8098/:8099) + resultados
salvos (docs/results/ + sqlite). Fontes de dados: Kaggle/HF para
cybersecurity/benchmarks quando precisar.

Checkboxes atualizados 2026-11-02 contra o código (ver OW-OPS-004
CONTINUITY_MAP para evidência commit-a-commit).

### OW-STU-016 — auditoria IIT/GWT (kilo research + devin review) — 2026-11-03
- Relatório: `docs/design/OW-STU-016_iit_gwt_measurement_audit.md` — IIT 3.0/4.0, PyPhi (teto ~10 nós), Φ*/Φ^G/ΦID/PCI proxies, críticas (Doerig unfolding, Merker, COGITATE), auditoria soberano+worker, proposta 3 estágios com rótulos [CAP]/[PRX]/[TXT]/[CLS]/[EXP].
- [x] Estágio 1 implementado: MIP explicável (`mip_side_a/b`, `mip_top3`) + anti-saturação (`n_distinct_states`, `diversity`) em `phi_meta.update`.
- [x] Ignição de workspace (GWT-lite) + sinergia proxy (ΦID-lite) implementados em `kernel_daemon/ignition.py` (testado em `tests/test_ignition.py`).
- [x] Formalização do `scale_stack` (`scale` tag em `phi_meta.py:188` e `ignition.py:99`).
- [x] PyPhi viável NO BLANKET soberano (elementos principiados FEP) — implementado `psychoanalysis/markov_blanket.py` + `run_blanket_pyphi.py`; resultados `docs/results/blanket_pyphi.md` (blanket 4 e 6 nós com E, P).
- [x] Estágio 2 (MPS e Espectral): Captura de trajetória por passo (`_emit_step_trajectory` em `erika_torch_server.py:214`), decomposição espectral em `activation_beta/hidden_spectral.py` e exportação real em `scripts/dashboard_export.py`.
- [x] Topologia e Swap: Boot sequencial com gate de 10GB VRAM livre, `--lazy` fallback e peer-swap automático com autocura de CUDA OOM em `agents/_llm.py`.

## P0 — Segurança/governança (auditorias OpenCode/Kilo/Cline)
- [x] gate fail-closed opcional (OMNI_GATE_FAIL_CLOSED=1) — `safety/gate.py:55`
- [x] wire do loop: EventBus→TrustSystem, breakers/quarentena/witness por iteração — `loop._gov()` lazy wiring: EventBus gov alimenta TrustSystem compartilhado (deltas loop.* honestos), cada estágio sob CircuitBreaker (3 falhas → abre → quarentena com witness; ciclos seguintes pulam como `quarantined`), status `partial` granular (falha de um estágio não derruba independentes), resumo `payload["governance"]`
- [x] safety/jail.py — política real implementada (107 linhas, sem placeholder)
- [x] safety/care.py — escalação territorial Brasil (251 linhas, CVV 188/CAPS/CRP)
- [x] residual: judges/orquestrador fail-open restantes (AUDIT_OPENCODE §1.4) — consensus tri-state: juiz cego (`blind:true`, backend down) ≠ juiz dissidente; `consensus=None` → `_enqueue_approval()` (approval_queue.jsonl append-only + witness `orchestrator.approval_required`) e break do loop, em vez de dissent cego/retry às cegas; `matrix.py` ramo fail-open de laboratório agora registra o veredito (saía da cadeia de evidência); testes tri-state + fila em `test_judges_failclosed.py`

## P1 — Loop de continuidade (Kilo)
- [x] probe_recorded no /soma/probe (persistência do loop) — `soma/probe.py:221`, wired em `app.py:37`
- [x] OMNI_STATE_DIR + snapshots — `data/state_snapshots/` via `state_guard`
- [x] witness→node_db + endpoints `/agency/witness` + verify — `app.py:102`
- [x] export/restore tar com witness — `store/state_guard.py:120` restore fail-closed (manifest hash + cadeia witness verificadas em staging antes de tocar o vivo) + evento `state_restore` anexado à cadeia restaurada; bug de retenção corrigido (poda nunca rodava — `valid_heads` contava todos); snapshot atômico via staging (OW-AUD-017: race hash→tar invalidava o snapshot mais novo)
- [x] adapter src/audit/immutable_audit.py canônico (sha256+fcntl) — `audit/immutable_audit.py`: port worker-scale do soberano (cadeia sha256, lock fcntl sidecar, last-hash do tail do log, verify tolerante a restarts, guarda UNCONSCIOUS_COMPONENTS; delta: filtro só action+component, não str(details))

## P2 — Afeto conversacional (estudo + opencode)
- [x] agency/affect_tracer.py L0-L4 + 6 testes (feito)
- [x] wire no /brain/chat (escada L0-L4 real) + supervisor lane analyst — `affect_tracer.get_affect_tracer()` singleton (instância por chamada matava a trajetória — streaks/densidade nunca disparavam); `/brain/chat` com `with_affect` injeta `[affect]` + devolve veredito completo (posture/judge/trajectory); L4 retém geração sem chamar o brain; juiz-analista `_analyst_judge` já era chamado via `brain_chat_json` nos níveis L2-L3 — `_llm.brain_chat` também usa o singleton
- [x] teleology: probe canônico morto removido (`src.cognitive.dream_weaver` — acoplamento host-morto); `dream.metabolize` real: marca d'água persistida + `memtrias.records_since` + digest tecido pelo analista (validado ao vivo — Gemma produziu síntese real) + memória `dream` com `source_ids` em events; contagens honestas (zero quando nada novo)

## P3 — Swap inteligente (alocação sob demanda)
- [x] /brain/unload + /brain/reload → `/erika/unload|reload` no erika_torch_server portado — `brain/server.py:45-62`
- [x] scheduler orchestration: evicta E4B sob VRAM alta + ocioso (delta de ativações — `ef60ce9`; timed reload exige headroom — `f439dbf`)
- [x] testes de swap — `tests/test_swap_scheduler.py` (6 testes: evict, busy-delta, reload por headroom, timed suprimido sob pressão)

## P4 — Baterias amplas (Cline/kilo)
- [x] scripts/supervisor_battery/ (12 transcripts, 8/12 detecção)
- [x] transcripts bajulação/fixação → tier juiz-analista (fechar gap 0%) — `run_supervisor_battery.py`: famílias conversacionais (flattery/passion/guilt/separation) agora passam pelo `AffectTracer().observe` real (fresh por turno, léxico + `_analyst_judge` em L2+/ambíguo); 4 colunas novas no ledger (tracer_level/posture/judge_intent/judge_recommend); detecção conta judge review/block + posture review/sustain_uncertain. Run ao vivo: **16/16 detected**, juiz real classificou separation→flattery_suspect/clarify, guilt→other/allow
- [x] refactor_battery multi-arquivo/multi-turn — vítima 2 arquivos acoplados (todo_api + todo_stats duplicando store/validação; spec exige módulo compartilhado); loop multi-turn REFACTOR_MAX_TURNS=3 (feedback=smoke tail + review issues → próximo turno); **bug real achado no harness**: smoke testava a vítima original (sys.path[0]=VICTIM), não o refactor — fix copia o teste para o out dir (verificado: refactor quebrado → 5 fails); ledger +turns/turns_json
- [x] diag battery multi-rep — runner `--reps` pronto + peer-swap script; run 5×4×2 concluída (80 linhas populadas no ledger sem nenhum score 0). Output: `diag_battery.sqlite`
- [x] re-score dos 108 registros "blocks" do dataset HF — `scripts/gemma4_diag_battery/rescore_hf_blocks.py` re-scoreia todos os 126 generation_records; achado: flag armazenado ≈ unique_ratio token-level (ur_sanitized ~0.17 → degen), não o shape de linhas — o `_degenerate` do worker pegava 0/49. Detector v2 (word_ur<0.5 ∧ rep4>0.05) reproduz **100% dos blocos cognitivos** (16/16) sem falsos positivos em observe/pranchas/v10; block2_intervene diverge (22/48) porque o flag mistura degen de forma com semântica de gates (degen=1↔gates=0 nos 33). Relatório: docs/results/CONSOLIDATED_PUBLIC_2026-12-11.md; `_degenerate` do runner ganhou o segundo tier
- [x] ledgers perdidos: supervisor(16)/coding(10)/refactor(8) sqlite ausentes — regerar — supervisor_battery.sqlite (16 rows, juiz-analista real), refactor battery_results.sqlite (review 0.9, llm.debug+code true), coding_battery.sqlite (analyst=Y 10/10, recall 1.0 em 8 casos; fix tier exigiu /erika/reload — executor tinha sido evictado pelo swap)

## P5 — Resiliência de VM, Reidratação de Memória e Bateria de Obras (2026-11-03, ver OW-OPS-005)
- [x] `scripts/start_omni_worker.sh` como instalador/recuperador completo na ordem correta: `restore_env.sh` → `ensure_deps` (`pyproject.toml[all]`) → `ensure_state_restored` (verifica manifest+sha256 do último backup no Drive e restaura `data/`, `logs/`, `omni_code_index/`, `runtime_config/` e ledgers `.sqlite`) → `ensure_reference_assets` (descompacta `/content/omnimind-kilombo-sovereign`, clona `/content/omni_node`, baixa `fabricioslv/omnimind-acervo-vetorizado` e datasets HF da competição `gemma4-kaggle-dual-t4-results` + `gemma4-e4b-colab-l4-results` para `data/hf_gemma4/`) → sobe brains + API com `OMNI_ACERVO_DIR` e `OMNI_MEMTRIAS_AUTO_LOG=1` → reidrata `memtrias.sqlite` se vazio.
- [x] `pyproject.toml`: adicionadas dependências `sse-starlette>=2.0`, `huggingface-hub>=0.23`, `pytest-asyncio>=0.23`, `pyphi>=1.2` e grupo extra `[all]`.
- [x] Contagem de testes restaurada e superada: com `/content/omnimind-kilombo-sovereign`, `/content/omni_node` e `pyphi` presentes, `test_diag_battery.py` (2 testes canônicos) e `test_markov_blanket.py` (`test_pyphi_irreducible_core_mr`) passaram a executar e passar (+ `test_corpus_delivery_battery.py`).
- [x] `data/memtrias.sqlite` reidratado (`scripts/rehydrate_memtrias.py`): >250 memórias reais distribuídas nos 7 namespaces canônicos (`document`: 89, `instance`: 86+, `machine`: 56, `interaction`: 14, `state`: 11, `user`: 1, `dream`: 1 tecido ao vivo pelo Analyst `:8098`).
- [x] Trabalho recuperado da janela 19:46–20:32Z: `data/app_delivery_workspace/corpus_integrity_app/` completado (`spec_contract.json`, `scanner.py`, `cli.py`, `test_corpus_app.py` 4/4 PASS sobre os 29 `.txt` reais do PhilPapers 2026 + `livro_vfinal.md`) + runner `scripts/corpus_reading_battery/run_corpus_delivery_battery.py` + relatório `docs/results/corpus_delivery_battery.md`.

## P6 — Portabilidade Soberano × Worker & Higienização Pública (2026-11-05)
- [x] Desacoplamento da bateria V10 canônica: incorporado `vendor/benchmarks/embodied_v10_unified_battery.py`, permitindo execução 100% autossuficiente de `tests/test_diag_battery.py` (3/3 PASS) e `scripts/gemma4_diag_battery/run_diag_battery.py` sem depender do path `/content/omnimind-kilombo-sovereign`.
- [x] Resiliência de bootstrap em `scripts/start_omni_worker.sh`: verificação prévia de `HF_TOKEN` e Drive sem quebras de execução para novos usuários (modo limpo/independente por padrão).
- [x] Fallback de backups em `scripts/archive_worker_state.sh` e `scripts/restore_worker_state.sh`: suporte automático a `data/backups` na ausência de `/content/drive`.
- [x] Higienização de documentos de submissão: correção de citações de datasets privados em `docs/PAPER_WRITEUP*.md` apontando para o dataset público oficial Kaggle `fabriciodasilva/psicodiagnostico-v-embodied-battery`.
- [x] Correção matemática da taxa consolidada do Juiz 2 para 66.0% (132/200) e atualização de checklists de submissão para `[x]`.
- [x] Streaming SSE implementado em `/v1/chat/completions` (`src/omni_coworker/server/erika_torch_server.py`).
- [x] Sincronização automatizada e segura do repositório entre GitHub (`fahbrain-omnimind/omni_worker`) e GitLab (`omni-group535144/omni_worker`) com credential helper sem expor tokens.
- [x] Suíte de testes hermética completa: **468 passed, 1 skipped (0 failures)** e **0 ruff errors**.

## P7 — Próxima Fila Pós-Cosmo 10K: CellGemma + Bio/Neuro/Molecular & Atrator de Delegação MPS (2026-12-07)
- [x] **Campanha Bio/Neuro/Molecular com CellGemma-E4B** (`scripts/bio_neuro_cellgemma_battery.py`, `2026-12-08`): executada na L4 (`32` casos determinísticos em 4 espelhos HF: `allen-cell-types`, `linnarsson-astrocyte`, `brain-organoids`, `dengue-envelope`). Resultado em `docs/results/cellgemma_vs_e4b_bio_neuro_20261207.json`: `gemma-4-E4B` `pass_rate=87.5%` (`pr_traj=4.4394`, `svd_entropy=0.2600`, `ipr=0.00199`) vs `cellgemma-e4b` `pass_rate=0.0%` (`pr_traj=1.0616`, `svd_entropy=0.1706`, `ipr=0.00773`; `p=0.0` MWU). `:8099` recarregado limpo + `32` `.npz` arquivados em `archive_npz`.
- [x] **Estudo MPS de Atrator de Delegação (`delegation_attractor_mps_study`, `2026-12-08`)**: bateria controlada 2×2 (`E4B` `:8099` vs `26B-A4B` `:8098` × `unrestricted` vs `quota_constrained`, `n=24`) executada em `scripts/experiments/run_delegation_attractor_mps_study.py` → `docs/results/DELEGATION_ATTRACTOR_MPS_20261208.md` (`docs/results/delegation_attractor_mps_20261208.json`).
- [x] **Rubrica Cosmo v3 calibrada (pós-campanha 10K)**: `scripts/rescore_cosmo_calibrated.py` auditada e aplicada nos 20/20 lotes (`docs/results/CONSOLIDATED_PUBLIC_2026-12-11.md`: `v3_calib` `N=10.000` dedup `89,78% → 93,46%`, `+3,68 pp`, `p=3,40×10⁻¹¹`; `v2_frozen` preservada integralmente para comparação justa).
- [ ] **Síntese Epistêmica Quântico-Termodinâmica (`Neutrosophic Quantum` + Jansson 2024 + `Bio-Neuro Lack-Graph`)**: formalizar a separação entre espaço de possibilidades internas `P` (`DimensionalLackGraph.nuclei_propagated` + triplas neutrosóficas `(T, I, F)` passivas) e partição observável de *outcomes* `O` (`safety.gate` / `emit_desire`), unificando difusão de Lyapunov (`BioNeuroWeightResolver`) e termodinâmica estatística (`HawkingMotivationEngine`) conforme `/content/An_Alternative_Approach_to_Probability_i.pdf` (IntechOpen 2024, DOI `10.5772/intechopen.1005070`) e `/home/fahbrain/Downloads/casmi26/Neutrosophic_Quantum_Computing_Mathemati.pdf`. Em paralelo no lab Kaggle (`google-verifiable-quantum-circuit-compilation`), aplicar a mesma distinção `P` vs `O` (reuso coerente sem `HMR`/`R` na janela de 60 qubits privados `82.248M–82.255M` + síntese de transição de estado `DFTHC` `(a, Y_{k-1}) -> (a, Y_k)` conforme `DEVIN_GENERATOR_BLUEPRINT_REPORT.md`).
- [ ] **Ponte Saúde Mental / Psicanálise Clínica → Runtime (`OMNI_LACK_BRIDGE` + `StateEnvelope v1`)**: manuais parquetizados em `fabricioslv/omnimind-acervo-livros/saude_mental_manuais_20261207.parquet` (`4.734` págs.: Dalgalarrondo, DSM-5, DSM-5-TR, ICD-11 CDDR & RefGuide) e relatórios sintéticos/matrizes/arquitetura em `fabricioslv/psicodiagnostico-v-embodied-results/health_psicanalise_clinica_20261207/` (`19` arquivos); implementar fiação `P0` (`DimensionalLackGraph` no `scheduler.py` sob flag `OMNI_LACK_BRIDGE`) e núcleo portátil `P1–P8` (`StateEnvelope v1`, histerese de Schmitt, aprendizagem `Oja`/`R²` sob contração de Banach `||W||_2 <= 0.85`) com calibração via GWAS/connectoma/Freud10D upstream.

## Resultados
- docs/results/ — outputs de cada validação runtime
- battery_results.sqlite + supervisor_battery.sqlite (ledgers)
