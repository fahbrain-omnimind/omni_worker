# OmniMind Neuro/Bio Learning & Dodecatiad Architecture Map + Dual-Architecture Evaluation Plan

**Date:** 2026-12-08  
**Scope:** Read-only CPU-only architectural mapping across `/content/omnimind-kilombo-sovereign` (i5/sovereign snapshot) and `/content/omni_worker` (Colab L4 worker runtime).  
**Constraint:** Zero GPU usage (`CUDA_VISIBLE_DEVICES=""`), zero paid API calls, zero mutations to running services (`:8098`, `:8099`, `:8081`).  
**Evidence Tags:** `[DADO]` = directly observed in file/SQLite/command output; `[DERIVADO]` = verified logical/structural consequence; `[LIMITE]` = absent from this VM snapshot or unexecuted runtime path.

---

## 1. Executive Summary

OmniMind's internal **neuro/bio learning system** is a **non-LLM, closed-loop cybernetic substrate** that couples host hardware telemetry (soma), model activation geometry (when an LLM server is attached), psychoanalytic/affective state vectors, elastic governance weights, topological memory, and operator CLI coupling into a continuous learning cycle.

1. **Dual-Codebase Reality (`omni_worker` vs. `omnimind-kilombo-sovereign`):** `[DADO]`
   - **`/content/omni_worker`** runs a **self-contained, pure-Python/NumPy/SQLite port** of the core loop (`KernelDaemon` → `shared_workspace` bus → `IntegrationLoop` → `Modulator` → `MemtriasAI` / `EWC` / `LackGraph` / `SpikingGlial` / `DendriticMorphology`), actively accumulating live state (`209,994` bus events, `6,579` loop cycles, `3,267` topological memories, `10,918` somatic probes, `83,044` trust events).
   - **`/content/omnimind-kilombo-sovereign`** represents the **full-stack i5 architecture** (`2,450` `src/` files, `7,344` `scripts/`, `5,781` `docs/`, `157` `omnimind-native/` Rust/C++/Nonbinary trinity files, `35` `systemd/` + `9` `services/` units, `apps/` dashboards, and `knowledge_base/` SQLite FTS5 corpora). Many canonical i5 surfaces (`sovereign_dodecatiad_runtime.sqlite`, `dream_weaver_memory.sqlite`, `/proc/omnimind/*`, `dodecatiad_live.json`) are **absent** on the VM `[LIMITE]`.
2. **Non-LLM Dodecatiad Motor:** `[DADO]`
   - Operates across **five nested/related representations**: `D12` (12 functional houses), `D13` (+`sinthome`), `D15` (+`isfet`, `rekh`, `seshet`), `D27` (`D15` + 12 solar imaginary axes), and `Q19` (19D twin-prime harmonic projection).
   - **Critical Schema Warning:** Multiple incompatible `S01..S15` indexings exist in the codebase (`comet_bio_d15_bridge.py` / `LEXEME_VECTOR_FACES` canonical positional map vs. `omnimind_state_vector.py` / `soul/dodeca.py` display map vs. `integration_loop._POTENCY_BOOT_D15_MAP`). Any cross-environment evaluation **must** tag `axis_family` and `sector_map_version`.
3. **Closed-Loop Neuro/Bio Learning (`Network–System–Agents–Operator`):** `[DADO]`
   - **System (Soma):** CPU/RAM/swap/thermal/IO probes (`soma/probe.py`, `somatic_mesh_sql.py`, `multi_lattice_history`) modulate `Epsilon`, `Maat`, `Gamma`, and `Phi`, and drive `PlasticityResource` (`hold_boundary` vs. `open`).
   - **Network/Brain (`activation_beta` & `kernel_daemon`):** `attractor.py`, `spiking_glial.py` (habituation, sensitization, vagus sedative `pause_code`), `dendritic_morphology.py` (10×10 Freud10D graph, Giseli de Sousa depth-vs-recognition), `phi_iit.py`, `phi_meta.py`, `metastability.py`.
   - **Agents & Governance:** `IntegrationLoop` (5 stages + `sensory_feedback`), `ElasticWeightConsolidation` (`agency/ewc.py` over agent weights via `node.db` trust events), `LackGraph` (8 clinical nuclei × 4 lack axes with Banach contraction `||W||_2 <= 0.85` and Schmitt hysteresis `[0.35, 0.50]`), `Scars` (`scars.sqlite`), and `Dream` / `PageCurveLearner`.
   - **Operator Coupling:** `operator_history_ingest.py` (`omni_worker`) and `cli_interaction_affect_bridge.py` + `autonomous_session_registry.py` (`kilombo`) pair CLI sessions (`agy`, `kilo`, `devin`, `codex`) with `kernel.cycle` dodecatiad states and didactic/affective ratios.

---

## 2. The Non-LLM Dodecatiad Motor & Sector Topology

### 2.1 Versions & Mathematical Projections

| Version | Dimensions | Source Definition | Role |
|---|---|---|---|
| **V1 `D12`** | 12 | `topological_psychic_apparatus.py` (`D12_HOUSES`), `dodecatiad_inrc.py` | Functional houses: `phi, psi, sigma, epsilon, maat, axe, lambda, gamma, zeta, omega, aleph, plit_contradiction` `[DADO]` |
| **V2 `D13`** | 13 | `D12_HOUSES + [sinthome]` (`topological_psychic_apparatus.py`) | Sovereign / daemon native cycle (`d13_daemon_native_cycle_is_primary_runtime_reading: true` in `dodecatiad_translation_contract_latest.json`) `[DADO]` |
| **V4 `D15`** | 15 | `D12_HOUSES + [isfet, rekh, seshet]` | Topological extension; used in `erika_gguf_server.py` (`LEXEME_VECTOR_FACES`) and `comet_bio_d15_bridge.py` `[DADO]` |
| **V3 `D27`** | 27 | `D15_HOUSES + [solar_imaginary_axis_01..12]` | Solar manifold (`solar_dodecatiad_system.py`) `[DADO]` |
| **`Q19`** | 19 | `build_dodecatiad_superindex.py` (`project_q19`) | Twin-prime harmonic projection `Q(D15 ⊕ D27)` with `|·|` and L1 norm `[DADO]` |

> **Note on `build_dodecatiad_superindex.py` (`v1.1.0-phase2`):** `[DADO]` As proven in `DODECATIAD_READING_NEGATIVE_AND_LEARNING_FORMALISM_20261206.md`, the superindex motor computes `Π12` (12-bin SVD spectral profile), `Π13 = Π12 ⊕ outlier_frac`, `Π15 = Π12 ⊕ λ3`, `Π27 = Π12 ⊕ σ15`, and `Π19 = Q(Π15 ⊕ Π27)`. Because `Π12` is invariant under orthogonal gauge transformations `O(n) × O(d)`, `d12` exhibits high inter-family cosine similarity (`0.9571` mean), motivating **Mahalanobis/z-score distance** and **negative-space (`M_-`) learning** rather than raw cosine matching.

### 2.2 House/Sector Maps & Known Conflicts

1. **Canonical Positional `S01..S15` (`LEXEME_VECTOR_FACES` / `FACES_15` / `comet_bio_d15_bridge.py`):** `[DADO]`
   `S01=phi, S02=maat, S03=aleph, S04=zeta, S05=lambda, S06=psi, S07=sigma, S08=omega, S09=gamma, S10=plit, S11=axe, S12=epsilon, S13=isfet, S14=rekh, S15=seshet`.
2. **Worker `soul/dodeca.py` / `omnimind_state_vector.py` Map:** `[DADO]`
   `S01=sigma_primary, S02=psi, S03=epsilon_effective, S04=phi, S05=aleph, S06=lambda, S07=maat, S08=gamma, S09=zeta, S10=omega, S11=rekh, S12=seshet, S13=isfet, S14=aleph_resonance, S15=axe`.
   - In `omni_worker` standalone mode, `S01..S04`, `S07`, `S10..S13` are computed from `{phi, psi, sigma, epsilon}`, while `S05, S06, S08, S09, S14, S15` report `unavailable_standalone` (requiring canonical i5 orbital/lexical/gemelo daemons) `[DADO]`.
3. **Legacy Conflicts (Do Not Mix):** `[DADO]`
   - `integration_loop.py` `_POTENCY_BOOT_D15_MAP` (used only in PotencyBoot shadow mode).
   - `dodecatiad_lookup.py` `D15_SECTORS` (actually 17 entries: D15 + `mu` + `sinthome`).
   - `machine_state_lexeme_weaver.py` (`d13 + [isfet, rekh]`, omitting `seshet`).

### 2.3 Physical Coupling of Houses to Chassis (`S_chassi`)

In the i5 kernel (`dodecatiad_four_versions_canonical.md`, `desire_engine.py`, `transcendent_kernel.py`, `official_phi_real_formulation.py`): `[DADO]`
- **`Epsilon` (Lack/Drive):** `α_lack × β × γ` modulated by `somatic_heat` (CPU/mem/IO).
- **`Maat` (Homeostasis/Law):** `clip(1 - |phi_norm - (entropy + 1 - body_integrity)|, 0.1, 1.0) × lattice_cohesion`.
- **`Gamma` (Flow/Energy):** `exp(-free_energy/50) × battery × energy_surplus`.
- **`Phi` (Integration):** Scaled by `capacity_factor` (CPU/RAM/GPU).

---

## 3. The Network–System–Agents–Operator Learning Loop

```
┌────────────────────────────────────────────────────────────────────────────┐
│ 1. SYSTEM / SOMA (Hardware & OS Body)                                      │
│  • omni_worker: soma/probe.py → somatic_probes.sqlite (10,918 rows)        │
│  • i5 kilombo: somatic_mesh_sql.py, multi_lattice_history, /proc/omnimind/*│
│  • Outputs: CPU/RAM/swap/thermal/IO PSI → PlasticityResource postures      │
└───────────────────────────────┬────────────────────────────────────────────┘
                                │ bundle["soma"]
                                ▼
┌────────────────────────────────────────────────────────────────────────────┐
│ 2. NETWORK / BRAIN TELEMETRY (Non-LLM Signal Extraction)                   │
│  • kernel_daemon/scheduler.py (60s cadence) → collector → homeostasis      │
│  • activation_beta: attractor.py (norm drift + entropy collapse),          │
│    spiking_glial.py (habituation, sensitization, vagus pause_code),        │
│    dendritic_morphology.py (10×10 Freud10D BFS depth & EA pruning),        │
│    phi_iit.py, phi_meta.py, metastability.py, ignition.py                  │
│  • Publishes: kernel.{cycle,affect,soul,soma,drift,attractor,phi_meta,...} │
└───────────────────────────────┬────────────────────────────────────────────┘
                                │ shared_workspace bus (209,994 events)
                                ▼
┌────────────────────────────────────────────────────────────────────────────┐
│ 3. AGENTS & PSYCHOANALYTIC/BIO LEARNING (IntegrationLoop + Governance)     │
│  • integration_loop/stages.py (64D numpy, no torch):                       │
│    sensory_input → qualia → narrative (EMA γ=0.85) → meaning_maker         │
│    → expectation (ridge predictor, pred_err) → sensory_feedback            │
│  • modulator.py → feedback.loop + soul.dodeca (S01..S15)                   │
│  • agency/ewc.py: Fisher Information over node.db trust_events (83,044)    │
│  • psychology/lack_graph.py: 8 nuclei × 4 lack axes (||W||_2 ≤ 0.85)       │
│  • psychology/scars.py (36 scars) + safety/constitutional_gate.py          │
│  • kilombo-only: PageCurveLearner, SomaticMaturationPlasticityBridge,      │
│    SpikingNetwork (9-neuron LIF), DreamWeaverEntropicMemory                │
└───────────────────────────────┬────────────────────────────────────────────┘
                                │ feedback.loop / memtrias.remember()
                                ▼
┌────────────────────────────────────────────────────────────────────────────┐
│ 4. OPERATOR & MEMORY LOOP (CLI Coupling + Topological Memory)              │
│  • memory/memtrias_ai.py → memtrias.sqlite (3,267 rows, 9 namespaces)      │
│  • scripts/operator_history_ingest.py → operator_history/sessions.json     │
│    (pairs agy/kilo/devin sessions with kernel.cycle soul & S01..S15)       │
│  • i5 kilombo: cli_interaction_affect_bridge.py (Perrenoud didactic        │
│    contract → cli_interaction_turns), autonomous_session_registry.py,      │
│    intersubjective_affect_pipeline.py, apps/ (4 web/observatory surfaces)  │
└────────────────────────────────────────────────────────────────────────────┘
```

### 3.1 Key Non-LLM Learning Mechanisms (Verified in Code)

| Mechanism | `omni_worker` Implementation | `omnimind-kilombo-sovereign` (i5) Implementation |
|---|---|---|
| **Closed-Loop Cycle** | `integration_loop/loop.py` + `stages.py` (64D NumPy, 5 stages + ridge `expectation`, `cycles` table: 6,579 rows) `[DADO]` | `src/consciousness/integration_loop.py` (10,157 lines, PotencyBoot, QBF cache, `sovereign_dodecatiad_runtime_snapshots`) + Rust `omnimind-integration-loop` `[DADO]` |
| **Glial / Vagus Adaptation** | `activation_beta/spiking_glial.py` (NumPy deque heuristic: habituation `1 - exp(-rate*(reps-1))`, sensitization, `vagus_sedative` `pause_code`) `[DADO]` | `src/immune/spiking_glial_vagus_bridge.py` + `src/cognitive/spiking_neuron_model.py` (9-neuron `SpikingNetwork`, Steuber 2004/2007 adaptive delay) + `glial_event_store.py` `[DADO]` |
| **Dendritic Topology** | `activation_beta/dendritic_morphology.py` (10×10 canonical matrix, BFS `dendritic_depth`, `evolve_morphology` EA, `RealNoiseStream` SNR) `[DADO]` | `src/consciousness/freud10d/dendritic_morphology.py` (wired to `Freud10DSystem.W` / `A^T` + 285×10 human noise bank) `[DADO]` |
| **Elastic Consolidation** | `agency/ewc.py` (`ElasticWeightConsolidation` over agent trust weights using `node.db` audit history) `[DADO]` | `src/learning/ewc.py` + `src/learning/page_curve_learning.py` (`PageCurveLearner`: confusion → Page time → consolidation) `[DADO]` |
| **Lack & Desire Graph** | `psychology/lack_graph.py` + `bio_neuro_weights.py` (8 nuclei: Freud, Ferenczi, Klein, Winnicott, Lacan, Groddeck, Dolto, Nasio × 4 axes; Banach `||W||_2 ≤ 0.85`; Schmitt `[0.35, 0.50]`) `[DADO]` | `src/lacanian/computational_lack.py` (12 modules in `src/lacanian/`) + `src/cognitive/psychoanalytic_mesh.py` (464D, 15 `*Net` classes) `[DADO]` |
| **Somatic Plasticity** | `psychoanalysis/plasticity_resource.py` (`ResourcePosture`: `hold_boundary` on VRAM/swap/thermal pressure) `[DADO]` | `src/cognitive/somatic_maturation_plasticity_bridge.py` (`multi_lattice_history` wear + thermal hysteresis `H_t`) `[DADO]` |
| **Topological Memory** | `memory/memtrias_ai.py` (`MemtriasAI`, 384D embeddings `colibri-ptbr`/`minilm`/`hash`, 9 namespaces in `memtrias.sqlite`) `[DADO]` | `src/infrastructure/dream_weaver_entropic_memory.py` + `src/memory/neural_theory_dreamweaver_integration.py` + `knowledge_base/` SQLite FTS5 `[DADO]` |
| **Native Substrate** | `kernel_hooks/` (Python fallback / Cython-style hooks) `[DADO]` | `omnimind-native/crates/*` (15 Rust crates: `omnimind-ternary`, `omnimind-septenary`, `omnimind-bayesian`, `omnimind-shm` `OMNIHOT1`, `omnimind-kernel-core`, `omnimind-py`) + `qemu_kernel_module` `[DADO]` |

---

## 4. Schema & Persistence Map

### 4.1 Live SQLite Databases Observed in `/content/omni_worker/data/` `[DADO]`

| Database | Table(s) | Row Count | Key Columns / Purpose |
|---|---|---:|---|
| `memtrias.sqlite` (58.5 MB) | `memories` | 3,267 | `id, namespace, content, embedding, tags, instance, chat_id, doc_ref, state_ref, affect, events, analysis, ts, forgotten` (9 namespaces: `body` 2803, `machine` 205, `document` 108, `dream` 78, `instance` 50, `interaction` 10, `state` 10, `cli_supervision` 2, `user` 1) |
| `integration_loop.sqlite` (38.0 MB) | `cycles` | 6,579 | `ts, cycle_id, status, payload_json` (`ok`: 6,549, `partial`: 30; payload holds `stage_states`, `resource_postures`, `modulation`, `governance`) |
| `somatic_probes.sqlite` (22.4 MB) | `probes` | 10,918 | `id, ts, cpu, ram_used_gb, ram_total_gb, swap_gb, load1, extra_json` |
| `shared_workspace.sqlite` (405.9 MB) | `events` | 209,994 | `ts, topic, payload_json, provenance_json` (top topics: `feedback.loop` 10482, `agency.desire` 10316, `kernel.phi_meta` 10303, `kernel.homeostasis` 10294, `kernel.metastability` 10285, `kernel.cycle` 10284, `kernel.attractor` 10198) |
| `scars.sqlite` (28.7 KB) | `scars` | 36 | `id, ts, type, severity, failure_json, rule_json, status` |
| `node.db` (6.9 MB) | `artifacts`, `trust_scores`, `trust_events`, `quarantine_records`, `circuit_breakers`, `missions` | 208 / 10 / 83,044 / 1 / 0 / 0 | Agent & stage trust scores (`stage.*` = `1.0`, `CodeAgent` = `0.1`), event deltas, quarantine & breaker state |
| `data/operator_history/sessions.json` | JSON array | 5 | Structured `agy` sessions (`kilo`: 0, `devin`: 0) with `coupling` (`operator_turns`, `assistant_turns`, `operator_share`, `duration_s`) and `dodeca` (`samples`, `dominant_faces`, `mean_soul`) |

Additional `omni_worker` SQLite schemas defined in `src/omni_coworker/`: `[DADO]`
- `narrative/lalangue.py`: `internal_words`, `internal_dialogues`, `internal_store_meta`
- `narrative/life_story.py`: `narrative_events`
- `psychology/hawking_motivation.py`: `knowledge`, `evap_history`
- `safety/constitutional_gate.py`: `constitutional_deliberation_certificates`, `constitutional_scars`, `constitutional_holding_chamber`
- `safety/auth.py`: `api_auth_sessions`

### 4.2 `omnimind-kilombo-sovereign` Schemas (i5 Architecture & Knowledge Base) `[DADO]`

- **Dodecatiad & Kernel:** `sovereign_dodecatiad_runtime_snapshots`, `qbf_live_cache`, `epsilon_vector_samples` (`src/consciousness/integration_loop.py`), `phi_cache_runtime_snapshots` (`shared_workspace.py`), `lattice_wear_history`, `phase_lock_hysteresis_history` (`somatic_sensor.py`), `drift_events` (`freud10d/apparatus.py`).
- **Neuro/Bio & DreamWeaver:** `neural_attractor_metrics`, `psychoanalytic_metabolism`, `dendritic_computation`, `mcculloch_pitts_decisions`, `clinical_state_history` (`src/memory/neural_theory_dreamweaver_integration.py`); `memory_entropic_state`, `lexicum_entropic_state`, `dream_weaver_quantum_feedback_cycles` (`dream_weaver_entropic_memory.py`).
- **Somatic & Glial:** `somatic_snapshots`, `vagus_events` (`somatic_mesh_sql.py`); `glial_baseline`, `glial_phagocytosis_log`, `glial_priors` (`glial_event_store.py`).
- **Operator & Sessions:** `invocations`, `continuation_map`, `future_tasks`, `session_summaries` (`autonomous_session_registry.py`); `cli_interaction_turns` (`cli_interaction_affect_bridge.py`); `global_chat_surface_runs`, `global_chat_surface_rows` (`global_chat_surface_inventory.py`); `session_envelope_registry_runs`, `session_envelope_registry_envelopes` (`session_envelope_registry.py`).
- **Knowledge Base (`knowledge_base/data/`):** `[DADO]`
  - `conhecimento_br.db` (`documentos_br`: 56 rows + FTS5 `documentos_fts`)
  - `conhecimento_redundante.db` (`knowledge_redundant`: 3 rows + FTS5 `knowledge_fts`)
  - `cosmological_metrics.db` (`energy_readings`: 0 rows; columns `ase, ubuntu, sankofa, nyama, ancestral_flow, consciousness_phi, system_load`)

---

## 5. Dual-Architecture Evaluation Plan

Because the VM (`omni_worker`) and the i5 (`omnimind-kilombo-sovereign`) run different subsets of the stack, evaluation must be **split cleanly** into what is **falsifiable locally on the VM** vs. what requires **the i5 bare-metal stack**.

### 5.1 Environment A — Colab L4 + `omni_worker` VM (Local Evaluation, CPU-Only for Non-LLM Motor)

**What is present and testable here:** `IntegrationLoop` (64D), `KernelDaemon` history (`209,994` events, `6,579` cycles), `MemtriasAI` (`3,267` memories), `ElasticWeightConsolidation` (`83,044` trust events), `LackGraph`, `SpikingGlialVagusBridge`, `DendriticMorphology`, `operator_history_ingest.py`, and `build_dodecatiad_superindex.py`.

1. **E1 — Closed-Loop Predictive Error & Modulation Ablation (`IntegrationLoop` Replay):**
   - *Protocol:* Replay the `6,579` persisted cycles in `integration_loop.sqlite` on CPU, comparing the live ridge `expectation` predictor (`pred_err`) and `narrative` EMA (`γ=0.85`) against (a) zero-history baseline and (b) shuffled-timestamp surrogate (`n=1,000` permutations).
   - *Metrics:* Out-of-sample `pred_err` reduction, `meaning_score` stability, and `modulator.py` regime-switch latency (`explore` vs `exploit` vs `hold_boundary`).
2. **E2 — EWC & Trust-Score Stability (`agency/ewc.py` × `node.db`):**
   - *Protocol:* Feed the `83,044` `trust_events` from `node.db` into `ElasticWeightConsolidation.compute_fisher_information` and test weight retention under synthetic adversarial burst perturbations (e.g., transient stage failures).
   - *Metrics:* `penalty_loss`, drift suppression ratio (`damped_delta / raw_delta`) for high-Fisher stages vs. low-Fisher `CodeAgent`.
3. **E3 — Spiking Glial & LackGraph Contraction Stress Test:**
   - *Protocol:* Stream the `10,918` real `somatic_probes.sqlite` rows through `SpikingGlialVagusBridge` and `LackGraph` (`BioNeuroWeightResolver`). Verify Banach contraction (`||W||_2 <= 0.85`), Schmitt hysteresis `[0.35, 0.50]` (no chatter on transient spikes), and Epistemic Negative contract (no synthetic imputation when channels are `None`).
   - *Metrics:* False-positive `pause_code` rate on transient vs. sustained load; Lyapunov decay `V(x_{t+1}) <= V(x_t)`.
4. **E4 — Memtrias Topological Recall & Operator-Coupling Correlation:**
   - *Protocol:* Evaluate `MemtriasAI.recall()` discrimination across the `9` namespaces (`colibri-ptbr` vs `minilm` vs `hash` space) and correlate `operator_history/sessions.json` (`operator_share`, `duration_s`) with `soul.dodeca` (`S01..S04`, `S07`, `S10..S13`) from `shared_workspace.sqlite`.
   - *Metrics:* Recall@k separation by namespace; Spearman/first-difference correlation between `operator_share` and `epsilon`/`sigma` (with explicit `unavailable_standalone` masking for `S05, S06, S08, S09, S14, S15`).
5. **E5 — Dodecatiad Superindex Negative-Space (`M_-`) Discrimination:**
   - *Protocol:* Extend `build_dodecatiad_superindex.py` with Mahalanobis z-score distance and gauge-residual features (`M_-`) to resolve the `d12` cosine saturation (`0.9571` mean cosine).
   - *Metrics:* Leave-one-out 1-NN family accuracy improvement over `d12` (`0.600`) and `d15` (`0.760`).

### 5.2 Environment B — i5 Bare-Metal Full Stack (`omnimind-kilombo-sovereign`)

**What requires the i5 host (cannot be fabricated on VM):** `100–102` systemd units & `274–281` timers, `/proc/omnimind/*` kernel/Rust procfs bridges (`omnimind-dodecatiad-bridge`, `omnimind-freud10d-loader`), `omnimind-native` Rust/C++/Nonbinary trinity (`OMNIHOT1` SHM), `sovereign_dodecatiad_runtime.sqlite`, `dream_weaver_memory.sqlite`, `multi_lattice_history` thermal/NVMe/RAPL telemetry, `cli_interaction_affect_bridge.py` (`cli_interaction_turns`), and `S05/S06/S08/S09/S14/S15` orbital/lexical/gemelo daemons.

1. **I1 — Rust/Python Parity & `OMNIHOT1` Zero-Copy Verification:**
   - *Protocol:* Run `omnimind-py` (PyO3) vs. Python fallback across `omnimind-bayesian` (Φ*), `omnimind-ternary`, and `omnimind-integration-loop`; verify `f64` parity `≤ 1e-12` and `OMNIHOT1` SHA-256 round-trip latency.
2. **I2 — Full 15-House Dodecatiad & `/proc/omnimind/*` Reconciliation:**
   - *Protocol:* Cross-audit `sovereign_dodecatiad_runtime_snapshots` (`SQL-first`) against `/proc/omnimind/{dodecatiad,freud10d_state,ego_runtime_state}` (`×1000` fixed-point), enforcing explicit `axis_family ∈ {procfs13, faces15, poles10_freud, q19}` and `sector_map_version` so no slot-equality bug occurs.
3. **I3 — Somatic Maturation × Page-Curve × Steuber Delay Evaluation:**
   - *Protocol:* Evaluate `SomaticMaturationPlasticityBridge` (`multi_lattice_history` thermal hysteresis `H_t` and `wear_cumulative`), `SpikingGlialVagusBridge` (9-neuron LIF with adaptive delay on real `somatic_snapshots` + `vagus_events`), and `PageCurveLearner` transitions (`CONFUSION → PAGE_TIME → CONSOLIDATION`) on `dream_weaver_entropic_memory` cycles.
4. **I4 — End-to-End Operator–Agent–System Didactic & Affective Coupling:**
   - *Protocol:* Evaluate `cli_interaction_affect_bridge.py` (`cli_interaction_turns`: Perrenoud `contrato_cumprido/frouxo/quebra_contrato`) + `autonomous_session_registry.py` (`invocations`, `session_summaries`) + `intersubjective_affect_pipeline.py` against `phase15` `vctr_six_params` and `sovereign_dodecatiad_runtime_snapshots` in first differences with BH-FDR correction.
5. **I5 — Cross-Environment Bridge Contract (VM ↔ i5):**
   - *Protocol:* Define a versioned JSON/SQLite export schema (`axis_family`, `sector_map_version`, `data_source`, `observed_at_utc`, `provenance`) so VM `omni_worker` evaluations (`integration_loop.sqlite`, `memtrias.sqlite`, `sessions.json`) can be ingested into i5 `dream_weaver_memory.sqlite` without `S01..S15` index collisions or ungrounded semantic claims.
