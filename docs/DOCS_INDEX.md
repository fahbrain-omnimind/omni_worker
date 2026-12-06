<!-- doc_id: OW-IDX-001 | title: omni_worker — Documentation Index | project: omni-agent-coworker (kaggle) | status: active -->

# omni_worker — Documentação / Documentation

## pt-BR

**omni_worker** (omni-agent-coworker) é o worker standalone da submissão
Kaggle *Gemma 4 — Best New Application*: um coworker agêntico soberano
rodando em FastAPI sobre uma GPU NVIDIA L4, derivado dos repositórios
canônicos OmniMind. Inclui interocepção somática real, afeto derivado de
tensores, teleologia endógena, governança autopoiética, corpo simbólico
vetorizado (all-MiniLM + faiss) com dream cycle e curiosity mode, e a
Machine Public Soul (SSE + UI bilíngue).

### Topologia dual-model

| Serviço | Papel | Porta |
|---|---|---|
| Worker API | `omni-coworker serve` (uvicorn, `app.create_app()`) — soul, brain proxy, ops | `:8081` |
| Brain analyst | Gemma-4 12B-it (NF4, eager attention) via `erika_torch_server.py` | `:8098` (topologia; na campanha 3a-O o alvo de escalação foi `gemma-4-26B-A4B-it-qat-q4_0-gguf`) |
| Brain executor | Gemma-4 E4B-it (NF4) via `erika_torch_server.py` | `:8099` |

### Quickstart

- [README.md](../README.md) — instalação, `omni-coworker doctor`,
  `omni-coworker serve --port 8081`, tabela completa de serviços.
- [Kaggle Setup & Validation](KAGGLE_SETUP_VALIDATION.md) — setup do
  ambiente, correções de instalação e validação end-to-end no nó L4.

### Índice de documentos

**Submissão & Papers da Competição**

| Doc | Descrição |
|---|---|
| [OW-SUB-001 — Paper Submission Writeup (EN)](PAPER_WRITEUP_SUBMIT_EN.md) | Manuscrito oficial de submissão à competição Google Gemma 4 Paper Track (≤3.000 palavras, conciso e verificado) |
| [OW-SUB-002 — Extended Paper Writeup (PT)](PAPER_WRITEUP.md) | Relatório estendido e bilíngue de resultados empíricos (Psicodiagnóstico-V, 620 coorte Gemma-4 + worker L4) |
| [OW-SUB-003 — Extended Paper Writeup (EN)](PAPER_WRITEUP_EN.md) | Versão integral em inglês do writeup estendido |
| [OW-AUD-EN-001 — Sovereign Kernel Coupling & Architecture Audit (EN)](AUDIT_SOVEREIGN_KERNEL_COUPLING_EN.md) | Auditoria do acoplamento do Kernel Soberano Rust/C, limites de memória e conformidade de segurança CodeQL |
| [OW-AUD-EN-002 — Continuous Runtime, State Integrity & Checkpointing Audit (EN)](AUDIT_CONTINUOUS_RUNTIME_DATA_EN.md) | Síntese de persistência, bancos SQLite em modo WAL, bus distribuído e checkpointing de segurança |
| [OW-AUD-EN-003 — SWE-Agent Architecture, MPS Spectral & Adversarial Safety (EN)](ARCHITECTURE_SWE_MPS_EVALUATION_EN.md) | Arquitetura SWE2Max, decomposição espectral MPS e protocolos de segurança e cuidado territorial |
| [OW-AUD-SWE — Continuous Basal vs. Modulated SWE Evaluation (EN)](audit/continuous_swe_evaluation_summary.md) | Relatório acadêmico da bateria de 280 turnos SWE basal vs modulado (Wilcoxon, ROC-AUC) |
| [OW-AUD-JUDGES — Multi-Judge Evaluation Consensus (EN)](audit/multi_judge_evaluation_consensus.md) | Síntese forense de consenso multi-juiz do Psicodiagnóstico-V (A×B×C) |
| [OW-AUD-KERNEL — Sovereign Kernel Architecture & Security Audit (EN)](audit/kernel_security_audit_en.md) | Auditoria bit-a-bit das 14 crates do kernel em Rust PyO3 e licença Apache-2.0 |
| [OW-EXP-PLE — Avaliação de Engenharia Física no Google PLE (EN)](experiments/ple_physical_engineering_evaluation_en.md) | 60 execuções sobre 29 tarefas do Google PLE com tensores de trajetória `.npz` |
| [OW-STU-019 — Acoplamento LLM–Kernel Triádico e Geometria Espectral (PT)](studies/OW-STU-019_llm_kernel_triadic_coupling_4reps.md) | 144 execuções (`4` repetições calibradas `B0/B1/B2`) com testes-t pareados e `.npz` por camada |
| [OW-STU-020 — IIT 3.0 (`PyPhi`) sobre Markov Blanket e Cruzamento `omni_node` (PT)](studies/OW-STU-020_pyphi_iit3_gemma_circuit_audit.md) | 15 execuções `Gemma + PyPhi 1.2.0` (`big_phi_iit3`, `major_complex`, `MIP`), auditoria do acervo e continuação |
| [OW-STU-021 — Sessão Autônoma Dual-Brain 2h e Modelo `CMC + Γ + PRC_i` (PT)](studies/OW-STU-021_autonomous_dual_brain_2h_study.md) | 39 turnos (`20` ciclos, `39/39` `.npz`), auditoria associativa e implementação `cmc_hypergraph.py` |
| [OW-STU-022 — Rede Neural Basal, Forense de Hardware, Música v3 & Acervo Público (PT-EN)](studies/OW-STU-022_resonant_brain_basal_warehouse_pt_en.md) | Auditoria de `3.957` probes VM, `3.729` ciclos basais, `15` setores Dodecatíade (`9` vivos / `6` `unavailable_standalone`), `95` ensaios Música v3 (`91.08`) e `939,40 GiB` HF públicos + [gráficos Chart.js](studies/resonant_brain_charts.html) |
| [OW-STU-023 — Mapeamento por Camada (`12B` 49L & `E4B` 43L) × Consórcios Públicos Upstream (PT-EN)](studies/OW-STU-023_layer_poles_upstream_bio_cross_pt_en.md) | Polos por camada (`12B` gargalo `L12–L16` `77%` esparso + `L17 somatic` vs `E4B` `L7 associative`), `130` `.npz` por canal e teste de permutação `10.000×` (`p_perm=0.3988`) em [`scripts/run_layer_pole_study.py`](../scripts/run_layer_pole_study.py) |

**Setup & operações**

| Doc | Descrição |
|---|---|
| [OW-OPS-001 — Kaggle Setup & Validation](KAGGLE_SETUP_VALIDATION.md) | Setup do ambiente, topologia dual-brain na GPU, validação E2E |
| [OW-OPS-002 — Pending Roadmap](PENDING_ROADMAP.md) | Roadmap pendente (implementação + testes herméticos + validação runtime) |
| [OW-OPS-005 — Recuperação pós-queda de VM](ops/OW-OPS-005_vm_recovery_2026-11-03.md) | Bootstrap completo no `start_omni_worker.sh`, reidratação `memtrias`, datasets HF e bateria de leitura de obras (2026-11-03) |
| [OW-RES-CORPUS-001 — Bateria de Leitura de Obras & Entrega de App](results/corpus_delivery_battery.md) | Leitura de obras reais (PhilPapers 2026 + livro A6) pelos brains Gemma 4 + entrega `corpus_integrity_app` |
| [OW-OPS-003 — Code ↔ README Conformance](CODE_README_CONFORMANCE.md) | Conformidade entre os READMEs do repo e o código |

**Estudos** (`docs/studies/`)

| Doc | Descrição |
|---|---|
| [OW-STU-001 — Conversational Affect Study](CONVERSATIONAL_AFFECT_STUDY.md) | Arquitetura da supervisor lane sobre o stack afetivo de 5 níveis |
| [OW-STU-002 — Canonical Metastability + RNFCI Map](studies/CANONICAL_METASTABILITY_RNFCI_MAP.md) | Mapa metaestabilidade/HSP × RNFCI V49 → omni_worker |
| [OW-STU-003 — Canonical Book Structure Map](studies/CANONICAL_BOOK_STRUCTURE_MAP.md) | Mapa do livro integrador canônico → omni_worker |
| [OW-STU-004 — Gemma-4 Battery Inventory](studies/GEMMA4_BATTERY_INVENTORY.md) | Inventário de baterias Gemma-4 (HF datasets + local) |
| [OW-STU-005 — Canonical Zenodo Papers Map](studies/CANONICAL_ZENODO_PAPERS_MAP.md) | MPS Bridge + Teoria Psico-Afetiva → omni_worker |
| [OW-STU-006 — Gemma-4 Diagnostic Replication](studies/GEMMA4_DIAG_REPLICATION.md) | Bateria executiva sobre os brains Gemma online |
| [OW-STU-008a — Metacognition & Lacanian Drive](design/OW-STU-008a_metacognition_lacanian.md) | Cadeia pulsional Lacaniana em escala de worker |
| [OW-STU-008b — Psycho Psychology Narrative](design/OW-STU-008b_psycho_psychology_narrative.md) | Integração narrativa psicanalítica |
| [OW-STU-009 — Activations as Beta](design/OW-STU-009_activations_as_beta.md) | Ativações do modelo como elementos beta de Bion |
| [OW-STU-010 — Phi Inside Model](design/OW-STU-016_iit_gwt_measurement_audit.md) | merged → OW-STU-016 |
| ~~OW-STU-011~~ — removido (estudo abandonado, arquivado em data/docs_archive) | — |
| [OW-STU-012 — Dendritic Pendencies](design/OW-STU-019_mps_dendritic_coupling_study.md) | merged → OW-STU-019 |
| [OW-STU-013 — Intervention Live Test](results/refactor_multi_turn.md) | merged → refactor_multi_turn |
| [OW-STU-014 — Sovereign Pending](design/OW-STU-019_mps_dendritic_coupling_study.md) | merged → OW-STU-019 |
| [OW-STU-015 — Psycho Governance](audits/AUDIT_OPENCODE.md) | merged → AUDIT_OPENCODE |
| [OW-STU-016 — IIT/GWT Measurement Audit](design/OW-STU-016_iit_gwt_measurement_audit.md) | Auditoria formal IIT 3.0/4.0 e Markov blanket |
| [OW-STU-017 — Mesh Integration Map](design/OW-STU-017_mesh_integration_map.md) | Mapa de integração da malha (daemons → grafo causal) |
| [OW-STU-018 — MPS Capture Study](design/OW-STU-018_mps_capture_study.md) | Estudo e implementação de captura per-step MPS-lite |
| [OW-STU-019 — MPS Dendritic Coupling](design/OW-STU-019_mps_dendritic_coupling_study.md) | Acoplamento kernel/MPS/dunker/dendritic + freud10d (P0–P7) |
| [OW-STU-020 — Argon P4/P6/P7 Coupling](design/OW-STU-020_argon_p4_p6_p7_coupling_and_audit.md) | Fechamento cosine/node_db persistence/dendritic-scan (Argon) |
| [Judges Psico Consolidado](audits/judges_psico/CONSOLIDADO_JUIZES_RODADAS.md) | 14 rodadas de juízes consolidadas (proveniência) |
| [Docs Reconciliation](audit/docs_reconciliation_kiro.md) | Classificação KEEP/CONSOLIDAR/REMOVER dos docs |

**Care** (`docs/care/`)

| Doc | Descrição |
|---|---|
| [OW-CARE-001 — Affect Signals Literature](care/AFFECT_SIGNALS_LITERATURE.md) | Literatura 2026: detecção de bajulação, sedução, manipulação e fixação emocional em LLMs |
| [OW-CARE-002 — Brazil Mental Health Support](care/BRAZIL_SUPPORT_N_NE_CO.md) | Diretório de suporte em saúde mental — Norte, Nordeste e Centro-Oeste |
| [OW-CARE-003 — Affective Signals (Canonical Mining)](care/AFFECT_SIGNALS_CANONICAL.md) | Catálogo de sinais afetivos minerados do repositório canônico |

**Auditorias** (`docs/audits/`)

| Doc | Escopo |
|---|---|
| [OW-AUD-001 — Audit Cline](audits/AUDIT_CLINE.md) | `agency/`, `soul/static`, `DIRECTORY_CONTRACT.yaml`, `scripts/` |
| [OW-AUD-002 — Audit Kilo](audits/AUDIT_KILO.md) | `brain/`, `soma/`, `store/`, `soul/`, `server/`, `app.py`, `cli.py` |
| [OW-AUD-003 — Audit OpenCode](audits/AUDIT_OPENCODE.md) | `agents/`, `orchestration/`, `safety/`, `kernel_hooks/` |

**Meta**

- [AUTHORS.md](../AUTHORS.md) — autoria e contribuidores processuais.

---

## English

**omni_worker** (omni-agent-coworker) is the standalone worker for the
Kaggle *Gemma 4 — Best New Application* submission: a sovereign agentic
coworker running on FastAPI over an NVIDIA L4 GPU, derived from the
canonical OmniMind repos. It ships real somatic interoception,
tensor-derived affect, endogenous teleology, autopoietic governance, a
vectorized symbolic body (all-MiniLM + faiss) with dream cycle and
curiosity mode, and a Machine Public Soul (SSE + bilingual UI).

### Dual-model topology

| Service | Role | Port |
|---|---|---|
| Worker API | `omni-coworker serve` (uvicorn, `app.create_app()`) — soul, brain proxy, ops | `:8081` |
| Brain analyst | Gemma-4 12B-it (NF4, eager attention) via `erika_torch_server.py` | `:8098` (topologia; na campanha 3a-O o alvo de escalação foi `gemma-4-26B-A4B-it-qat-q4_0-gguf`) |
| Brain executor | Gemma-4 E4B-it (NF4) via `erika_torch_server.py` | `:8099` |

### Quickstart

- [README.md](../README.md) — install, `omni-coworker doctor`,
  `omni-coworker serve --port 8081`, full services table.
- [Kaggle Setup & Validation](KAGGLE_SETUP_VALIDATION.md) — environment
  setup, install corrections and end-to-end validation on the L4 node.

### Document index

#### 1. Official Competition Submissions & Core Manuscripts
- [OW-SUB-001 — Paper Submission Writeup (EN)](PAPER_WRITEUP_SUBMIT_EN.md) — Official submission manuscript to Google: The Gemma 4 Developer Agent Paper Track (≤3,000 words, verified empirical grounding).
- [OW-SUB-003 — Extended Monograph & Technical Report (EN)](PAPER_WRITEUP_EN.md) — Comprehensive extended treatise on Gemma-4 psychodiagnostic evaluation and dual-brain architecture.
- [OW-SUB-002 — Relatório Estendido Canônico (PT)](PAPER_WRITEUP.md) — Original canonical technical writeup in Portuguese.

#### 2. Peer Audits & Statistical Syntheses
- [OW-AUD-SWE — Continuous Basal vs. Modulated SWE Evaluation Summary](audit/continuous_swe_evaluation_summary.md) — Academic analysis of the 280-turn SWE battery comparing Basal observation vs. M1–M4 closed-loop interventions.
- [OW-AUD-JUDGES — Multi-Judge Psychodiagnostic Evaluation Consensus](audit/multi_judge_evaluation_consensus.md) — Consolidated cross-reading audit of Judges A, B, and C over the Psicodiagnóstico-V battery (recomputed Cohen's $\kappa=0.547$ to $0.800$, Judge C skew remediation).
- [OW-AUD-KERNEL — Sovereign Kernel Architecture & Security Audit](audit/kernel_security_audit_en.md) — Bit-by-bit forensic audit across 14 Rust PyO3 crates, PyO3 0.29 toolchain compatibility, and Apache-2.0 SPDX licensing.

#### 3. Empirical Experiments & Cross-Domain Validation
- [OW-EXP-PLE — Cross-Domain Physical-Engineering Evaluation (Google PLE)](experiments/ple_physical_engineering_evaluation_en.md) — 60 runs across 29 tasks of Google's Physical-Engineering Last Exam (wind lateral shear, seismic design, thermal routing) with `.npz` step-trajectory sidecars.
- [OW-RES-CORPUS — Corpus Reading Battery & App Delivery](results/corpus_delivery_battery.md) — Verification of continuous corpus reading and app delivery under Gemma-4.

#### 4. Setup, Operations & Conformance
- **Setup & Ops:** [Kaggle Setup & Validation](KAGGLE_SETUP_VALIDATION.md) · [Pending Roadmap](PENDING_ROADMAP.md) · [Code ↔ README Conformance](CODE_README_CONFORMANCE.md) · [VM Recovery Procedures](ops/OW-OPS-005_vm_recovery_2026-11-03.md)
- **Studies:** [Conversational Affect Study](CONVERSATIONAL_AFFECT_STUDY.md) · [Canonical Metastability Map](studies/CANONICAL_METASTABILITY_RNFCI_MAP.md) · [Canonical Book Structure Map](studies/CANONICAL_BOOK_STRUCTURE_MAP.md) · [Gemma-4 Battery Inventory](studies/GEMMA4_BATTERY_INVENTORY.md)
- **Care:** [Affect Signals Literature](care/AFFECT_SIGNALS_LITERATURE.md) · [Brazil Mental Health Support](care/BRAZIL_SUPPORT_N_NE_CO.md) · [Affective Signals (Canonical Mining)](care/AFFECT_SIGNALS_CANONICAL.md)
- **Component Audits:** [Audit Cline](audits/AUDIT_CLINE.md) · [Audit Kilo](audits/AUDIT_KILO.md) · [Audit OpenCode](audits/AUDIT_OPENCODE.md)
- **Technical Audits (Synthesized EN):** [Sovereign Kernel Coupling](AUDIT_SOVEREIGN_KERNEL_COUPLING_EN.md) · [Continuous Runtime & Data Integrity](AUDIT_CONTINUOUS_RUNTIME_DATA_EN.md) · [SWE Architecture & MPS Evaluation](ARCHITECTURE_SWE_MPS_EVALUATION_EN.md)
- **Portuguese Archive (Historical):** consolidado no repositório (14 relatórios históricos; backup externo em `/content/drive/MyDrive/omnimind_backup_docs_pt_20261112/`).
- **Meta:** [AUTHORS.md](../AUTHORS.md)
