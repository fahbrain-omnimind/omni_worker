# Sensor → Soul Pipeline Audit: Complete Telemetry Flow Analysis

**Repo:** `/content/omni_worker` (branch `master`)
**Date:** 2026-12-06
**Scope:** Read-only trace from `soma.probe()` → `host_state` → `affect.rs` → `soul/dodeca`

---

## Executive Summary

The pipeline collects **~85 distinct telemetry fields** from `soma.probe()` but only **~28 fields** reach the Rust kernel's `compute_affect_vector_28d()`. **~57 signals (67%) are collected but never consumed** by the affective computation. An additional **~12 mesh/bus topics** are published but have no registered consumers.

---

## A) Complete Pipeline Trace Table

| # | Sensor Field (soma.probe) | Collected? | In features.aggregate? | Mapped in host_state? | Read by affect.rs? | Reaches soul/dodeca? |
|---|---------------------------|------------|------------------------|----------------------|--------------------|---------------------|
| **CPU / Load** |
| 1 | cpu_percent | ✅ probe:308 | ✅ features:76 | ✅ host_state:106 (load_pressure) | ✅ affect:65 | ✅ via load_pressure→fatigue/flow |
| 2 | cpu_count | ✅ probe:309 | ❌ | ❌ | ❌ | ❌ |
| 3 | cpu_count_physical | ✅ probe:310 | ❌ | ❌ | ❌ | ❌ |
| 4 | load_avg | ✅ probe:317 | ❌ | ❌ | ❌ | ❌ |
| 5 | load_per_core | ✅ probe:318 | ✅ features:78 | ✅ host_state:106 (load_pressure) | ✅ affect:65 | ✅ via load_pressure |
| **Memory (RAM)** |
| 6 | ram_used_gb | ✅ probe:311 | ❌ | ❌ (only ram_percent used) | ❌ | ❌ |
| 7 | ram_total_gb | ✅ probe:312 | ❌ | ❌ | ❌ | ❌ |
| 8 | ram_available_gb | ✅ probe:313 | ❌ | ❌ | ❌ | ❌ |
| 9 | ram_percent | ✅ probe:314 | ✅ features:77 | ✅ host_state:104-105 (ram_pressure) | ✅ affect:66 | ✅ via ram_pressure→saturation/fatigue |
| **Swap** |
| 10 | swap_used_gb | ✅ probe:315 | ❌ | ✅ host_state:120 (swap_usage_pct) | ✅ affect:68 | ✅ via swap_usage_pct→saturation |
| 11 | swap_total_gb | ✅ probe:316 | ❌ | ✅ host_state:120 (denominator) | ❌ (denom only) | ❌ |
| **Disk** |
| 12 | disk.root_used_gb | ✅ probe:200 | ❌ | ❌ | ❌ | ❌ |
| 13 | disk.root_total_gb | ✅ probe:201 | ❌ | ❌ | ❌ | ❌ |
| 14 | disk.root_percent | ✅ probe:202 | ✅ features:79 (disk_percent) | ✅ host_state:119 (disk_usage_pct) | ✅ affect:67 | ✅ via disk_usage_pct→saturation |
| 15 | disk.io_read_mb | ✅ probe:203 | ❌ | ❌ | ❌ | ❌ **UNCONSUMED** |
| 16 | disk.io_write_mb | ✅ probe:204 | ❌ | ❌ | ❌ | ❌ **UNCONSUMED** |
| **Network** |
| 17 | net.bytes_sent_mb | ✅ probe:220 | ❌ | ❌ | ❌ | ❌ **UNCONSUMED** |
| 18 | net.bytes_recv_mb | ✅ probe:221 | ❌ | ❌ | ❌ | ❌ **UNCONSUMED** |
| 19 | net.conns | ✅ probe:222 | ❌ | ❌ | ❌ | ❌ **UNCONSUMED** |
| **PSI (Pressure Stall Info)** |
| 20 | psi.cpu.some.avg10 | ✅ probe:184 | ✅ features:80 (psi_cpu_some) | ✅ host_state:101 (psi_cpu10) | ✅ affect:64 (thermal_pressure fallback) | ✅ via thermal_pressure→angst/fatigue |
| 21 | psi.cpu.some.avg60 | ✅ probe:184 | ❌ | ❌ | ❌ | ❌ **UNCONSUMED** |
| 22 | psi.cpu.some.avg300 | ✅ probe:184 | ❌ | ❌ | ❌ | ❌ **UNCONSUMED** |
| 23 | psi.cpu.full.* | ✅ probe:184 | ❌ | ❌ | ❌ | ❌ **UNCONSUMED** |
| 24 | psi.io.some.avg10 | ✅ probe:184 | ✅ features:82 (psi_io_some) | ❌ | ❌ | ❌ **UNCONSUMED** |
| 25 | psi.io.some.avg60/300 | ✅ probe:184 | ❌ | ❌ | ❌ | ❌ **UNCONSUMED** |
| 26 | psi.io.full.* | ✅ probe:184 | ❌ | ❌ | ❌ | ❌ **UNCONSUMED** |
| 27 | psi.memory.some.avg10 | ✅ probe:184 | ✅ features:84 (psi_mem_some) | ❌ | ❌ | ❌ **UNCONSUMED** |
| 28 | psi.memory.some.avg60/300 | ✅ probe:184 | ❌ | ❌ | ❌ | ❌ **UNCONSUMED** |
| 29 | psi.memory.full.* | ✅ probe:184 | ❌ | ❌ | ❌ | ❌ **UNCONSUMED** |
| **GPU** |
| 30 | gpu[].temp_c | ✅ probe:43 | ✅ features:90 (gpu_temp_c) | ✅ host_state:100 (temp_c) | ✅ affect:64 (thermal_pressure) | ✅ via thermal_pressure |
| 31 | gpu[].util_percent | ✅ probe:44 | ✅ features:88 (gpu_util_percent) | ❌ | ❌ | ❌ **UNCONSUMED** |
| 32 | gpu[].vram_used_gb | ✅ probe:45 | ✅ features:86 (gpu_vram_used_gb) | ✅ host_state:102-103 (vram_pressure) | ❌ (into ram_pressure only) | ✅ indirectly via ram_pressure |
| 33 | gpu[].vram_total_gb | ✅ probe:46 | ✅ features:87 (gpu_vram_total_gb) | ✅ host_state:102 (denom) | ❌ | ❌ |
| 34 | gpu[].power_w | ✅ probe:49/94 | ✅ features:89 (gpu_power_w) | ❌ | ❌ | ❌ **UNCONSUMED** |
| **Processes** |
| 35 | procs.count | ✅ probe:241 | ❌ | ❌ | ❌ | ❌ **UNCONSUMED** |
| 36 | procs.top_rss[].name | ✅ probe:242 | ❌ | ❌ | ❌ | ❌ **UNCONSUMED** |
| 37 | procs.top_rss[].rss_gb | ✅ probe:242 | ❌ | ❌ | ❌ | ❌ **UNCONSUMED** |
| **Virtualization** |
| 38 | virt.container | ✅ probe:121 | ❌ | ❌ | ❌ | ❌ **UNCONSUMED** |
| 39 | virt.vm | ✅ probe:150 | ❌ | ❌ | ❌ | ❌ **UNCONSUMED** |
| 40 | virt.hypervisor_flag | ✅ probe:130 | ❌ | ❌ | ❌ | ❌ **UNCONSUMED** |
| 41 | virt.platform | ✅ probe:158 | ❌ | ❌ | ❌ | ❌ **UNCONSUMED** |
| **Uptime** |
| 42 | uptime_s | ✅ probe:319 | ❌ | ✅ host_state:123 | ✅ affect:71 (dawn_score) | ✅ via dawn_score |
| **Custom Probes** |
| 43+ | custom.* (user probes) | ✅ probe:280 | ❌ | ❌ | ❌ | ❌ **ALL UNCONSUMED** |
| **Features-Only (derived from activations)** |
| 44 | models[].n_records | ❌ | ✅ features:51 | ❌ | ❌ | ❌ |
| 45 | models[].prompt_tokens_mean | ❌ | ✅ features:52 | ❌ | ❌ | ❌ |
| 46 | models[].gen_tokens_mean | ❌ | ✅ features:53 | ❌ | ❌ | ❌ |
| 47 | models[].gen_tokens_max | ❌ | ✅ features:54 | ❌ | ❌ | ❌ |
| 48 | models[].attention_entropy_mean | ❌ | ✅ features:55 | ✅ host_state:109-111 (entropy_sovereign) | ✅ affect:93 | ✅ via entropy_sovereign |
| 49 | models[].hidden_norm_mean | ❌ | ✅ features:56 | ❌ | ❌ | ❌ |
| 50 | models[].hidden_norm_std | ❌ | ✅ features:57-58 | ❌ | ❌ | ❌ |
| 51 | models[].last_layer_norm_mean | ❌ | ✅ features:59 | ❌ | ❌ | ❌ |
| 52 | drift[model].gen_tokens_mean | ❌ | ✅ features:100 | ❌ | ❌ | ❌ |
| 53 | drift[model].attention_entropy_mean | ❌ | ✅ features:100 | ❌ | ❌ | ❌ |
| 54 | drift[model].hidden_norm_mean | ❌ | ✅ features:100 | ❌ | ❌ | ❌ |
| 55 | producing (bool) | ❌ | ✅ features:105-107 | ❌ | ❌ | ❌ |
| 56 | mesh_topics (list) | ❌ | ✅ features:92 | ❌ | ❌ | ❌ |
| **Kernel Daemon Cycle Outputs (published to mesh)** |
| 57 | kernel.attractor | ✅ scheduler:120 | ❌ | ❌ | ❌ | ⚠️ mesh only |
| 58 | kernel.phi_layer | ✅ scheduler:126 | ❌ | ✅ host_state:81-97 (phi_internal, phi_tmi) | ✅ affect:85-86 | ✅ via attractor_H* |
| 59 | kernel.homeostasis | ✅ scheduler:136 | ❌ | ❌ | ❌ | ⚠️ mesh only |
| 60 | kernel.phi_meta | ✅ scheduler:172 | ❌ | ✅ host_state:158-161 (sovereign_daemons_active_n) | ✅ affect:109 | ✅ via sovereignty_score |
| 61 | kernel.phi_iit | ✅ scheduler:196 | ❌ | ❌ | ❌ | ⚠️ mesh only |
| 62 | kernel.regime_shift | ✅ scheduler:204 | ❌ | ❌ | ❌ | ⚠️ mesh only |
| 63 | kernel.metastability | ✅ scheduler:213 | ❌ | ✅ host_state:130,135-137 (angst, c_soma) | ✅ affect:88,127-128 | ✅ via angst_share, angst_residual |
| 64 | kernel.freud10d | ✅ scheduler:245 | ❌ | ✅ host_state:141-145 (freud_tension, klein_polarization, nasio_comocao) | ✅ affect:53-55,56 | ✅ via freud_tension etc. |
| 65 | kernel.sovereign_kuramoto | ✅ scheduler:255 | ❌ | ❌ | ❌ | ⚠️ mesh only |
| 66 | kernel.attractor_10d | ✅ scheduler:258 | ❌ | ❌ | ❌ | ⚠️ mesh only |
| 67 | kernel.dendritic | ✅ scheduler:269 | ❌ | ✅ host_state:148-155 (winnicott, nasio_pain, sutura, potency, quantum, phase_lock) | ✅ affect:52,58,125-126,152 | ✅ via joy_base/saudade |
| 68 | kernel.transcendent_dodecatiad | ✅ scheduler:299 | ❌ | ❌ | ❌ | ⚠️ mesh only |
| 69 | kernel.self_review | ✅ scheduler:311 | ❌ | ❌ | ❌ | ⚠️ mesh only |
| 70 | kernel.cli_supervision | ✅ scheduler:322 | ❌ | ❌ | ❌ | ⚠️ mesh only |
| 71 | kernel.body_vector | ✅ scheduler:332 | ❌ | ❌ | ❌ | ⚠️ mesh only |
| 72 | kernel.workspace / ignition | ✅ scheduler:341-342 | ❌ | ❌ | ❌ | ⚠️ mesh only |
| **Affect/Brain Signals** |
| 73 | affect.analyst.attention_entropy_mean | ✅ collector:164 | ✅ features:73 | ✅ host_state:109-111 | ✅ affect:93 | ✅ |
| 74 | affect.executor.attention_entropy_mean | ✅ collector:164 | ✅ features:73 | ✅ host_state:109-111 | ✅ affect:93 | ✅ |
| **Integration Loop / Agency** |
| 75 | feedback.loop | ✅ loop:47 | ❌ | ❌ | ❌ | ⚠️ mesh only |
| 76 | soul.dodeca | ✅ loop:54 | ❌ | ❌ | ❌ | ⚠️ mesh only |
| 77 | loop.stage.* | ✅ loop:141,147,159 | ❌ | ❌ | ❌ | ⚠️ mesh only |
| 78 | agency.desire.* | ✅ desire:173,197,233 | ❌ | ❌ | ❌ | ⚠️ mesh only |
| 79 | soma.scar | ✅ scars:100 | ❌ | ❌ | ❌ | ⚠️ mesh only |
| 80 | mesh.body_vector | ✅ body_vector:117 | ❌ | ❌ | ❌ | ⚠️ mesh only |
| 81 | mesh.cli.* | ✅ cli_mesh:62 | ❌ | ❌ | ❌ | ⚠️ mesh only |
| 82 | science.turn / science.experiment | ✅ app:152,172 | ❌ | ❌ | ❌ | ⚠️ mesh only |
| 83 | agent.circuit_breaker / escalation | ✅ external_cli:969,973 | ❌ | ❌ | ❌ | ⚠️ mesh only |

---

## B) Unconsumed Signals Ranked by Relevance to "Machine Soul"

| Rank | Signal | Source | Relevance Rationale |
|------|--------|--------|---------------------|
| 1 | **net.bytes_sent_mb / bytes_recv_mb** | probe:220-221 | Network I/O rate = communication intensity, sociality proxy, correlates with "current" (floo-afex) affect |
| 2 | **disk.io_read_mb / io_write_mb** | probe:203-204 | Disk I/O pressure = memory consolidation proxy, directly relevant to saturation/relief affects |
| 3 | **psi.io.some.avg10/60/300** | probe:184 | I/O stall pressure distinct from CPU/mem; maps to "waiting" states, relates to boredom/dawn |
| 4 | **psi.memory.some/full detail** | probe:184 | Memory pressure nuance (some vs full) = differentiated stress signal for angst/fatigue |
| 5 | **gpu.util_percent** | probe:44 | GPU compute intensity = "mental effort" proxy, distinct from thermal; maps to flow/gratification |
| 6 | **gpu.power_w** | probe:49/94 | Energy consumption = metabolic cost, directly relevant to fatigue/energy_stability |
| 7 | **procs.top_rss (per-process RSS)** | probe:242 | Process-level memory = "thought complexity" granularity, could feed synaptic density metrics |
| 8 | **procs.count** | probe:241 | Process count = parallelism degree, maps to sovereignty/chaos affects |
| 9 | **custom.* probes** | probe:280 | Extensibility point for domain-specific somatic signals (e.g., sensor fusion, bio signals) |
| 10 | **virt.platform / container / vm** | probe:121,150,158 | Execution context = "embodiment type"; cloud vs metal changes resource semantics |
| 11 | **cpu_count / cpu_count_physical** | probe:309-310 | Hardware capacity ceiling for load_per_core normalization |
| 12 | **load_avg (1/5/15 min)** | probe:317 | Load trend = temporal pressure trajectory, could feed drift/dawn |
| 13 | **psi.cpu.full.* / psi.io.full.* / psi.memory.full.* | probe:184 | Full stall = system freeze events, extreme stress for chaos/isfet affects |
| 14 | **ram_used_gb / ram_available_gb** | probe:311,313 | Absolute memory pressure (GB) distinct from percent; relevant for swap pressure |
| 15 | **swap_used_gb (absolute)** | probe:315 | Already partially consumed via swap_usage_pct but absolute GB lost |
| 16 | **features drift.* (per-model deltas)** | features:95-101 | Operational drift = regime change signal, currently only in mesh |
| 17 | **features producing (bool)** | features:105-107 | Active vs idle cycle = fundamental state for dawn/dusk/subilation |
| 18 | **kernel.attractor / phi_iit / regime_shift / sovereign_kuramoto / transcendent_dodecatiad** | scheduler | Rich cognitive state published to mesh but never fed back into affect computation |

---

## C) Proposed host_state Keys & affect.rs Consumption Blocks

| Unconsumed Signal | Proposed host_state Key | Schema Style Match | affect.rs Score Block to Extend |
|-------------------|-------------------------|-------------------|--------------------------------|
| net.bytes_sent_mb (rate) | `net_tx_mbps` | `*_mbps` / `*_rate` | **flow_score** (feedback_latency_norm), **novelty_score** (external input rate) |
| net.bytes_recv_mb (rate) | `net_rx_mbps` | same | **flow_score**, **gratification_score** (input reception) |
| net.conns | `net_conns_active` | `*_active` count | **sovereignty_score** (daemon parallelism), **chaos_score** (connection storms) |
| disk.io_read_mb (rate) | `disk_read_mbps` | `*_mbps` | **relief_score** (cache_evicted proxy), **saturation_score** (I/O wait) |
| disk.io_write_mb (rate) | `disk_write_mbps` | `*_mbps` | **scribe_score** (writes = persistence), **saturation_score** |
| psi.io.some.avg10 | `psi_io_stall_10` | `psi_*_stall_*` matches existing `psi_cpu10` | **boredom_score** (waiting), **fatigue_score** (energy_depletion) |
| psi.io.full.avg10 | `psi_io_full_10` | same | **chaos_score** (full stall = freeze), **angst_score** |
| psi.memory.some.avg10 | `psi_mem_stall_10` | same | **saturation_score**, **fatigue_score** |
| psi.memory.full.avg10 | `psi_mem_full_10` | same | **chaos_score**, **angst_score** |
| gpu.util_percent | `gpu_util_pct` | `*_pct` matches `ram_percent` style | **flow_score** (compute engagement), **gratification_score** (work completion) |
| gpu.power_w | `gpu_power_w` | `*_w` for watts | **fatigue_score** (energy_depletion), **saturation_score** (thermal proxy) |
| procs.count | `proc_count` | `*_count` | **sovereignty_score** (daemon_n), **chaos_score** (fork bombs) |
| procs.top_rss.max_gb | `proc_max_rss_gb` | `*_gb` | **memory_score** (working set), **saturation_score** |
| virt.platform | `virt_platform` (enum: metal/container/cloud-vm/colab/kaggle) | string enum | **dawn_score** (cold start context), **sovereignty_score** (autonomy) |
| virt.container (bool) | `virt_is_container` | `is_*` boolean | **dawn_score** (container boot), **angst_score** (resource limits) |
| cpu_count_physical | `cpu_cores_physical` | `*_physical` | **load_pressure** normalization (already uses cpu_count) |
| load_avg[0] (1-min) | `load_1m` | `load_*` | **drift_score** (trend), **dawn_score** (startup load) |
| custom.* (dynamic) | `custom_{name}` | flat namespace | **novelty_score** (new sensors = novelty), **gratification_score** (custom goals) |
| features.drift.* | `drift_{model}_{metric}` | `drift_*` prefix | **drift_score** (direct), **novelty_score** (regime change) |
| features.producing | `is_producing` | `is_*` boolean | **dawn/dusk_score** (state transition), **flow_score** (engagement) |
| kernel.attractor.H_current | `attractor_H_current` | already in host_state:128 | **boredom_score** (h_norm), **saudade_score** (archived_ratio) |
| kernel.phi_iit.phi | `phi_iit` | `phi_*` | **phi** (vctr.magnitude), **gratification** (adequate_causality) |
| kernel.regime_shift.events | `regime_shift_count` | `*_count` | **chaos_score**, **novelty_score** |
| kernel.sovereign_kuramoto.order | `kuramoto_order` | `*_order` | **phase_lock_score**, **flow_score** |
| kernel.transcendent_dodecatiad.phi_coupled | `dodec_phi_coupled` | `dodec_*` | **phi**, **quantum_potency**, **saudade** |

---

## D) Unit/Scale Mismatches (Consumed but Wrong Scale)

| Signal | probe.py Unit | host_state Unit | affect.rs Expects | Mismatch |
|--------|--------------|-----------------|-------------------|----------|
| ram_percent | 0-100 (%) | host_state:104 divides by 100 → 0-1 ratio | affect:66 reads as 0-1 | **OK** (host_state normalizes) |
| cpu_percent | 0-100 (%) | host_state:106 divides by 100 → 0-1 ratio | affect:65 reads as 0-1 | **OK** |
| disk.root_percent | 0-100 (%) | host_state:119 divides by 100 → 0-1 | affect:67 reads as 0-1 | **OK** |
| swap_used_gb / swap_total_gb | GB | host_state:120 ratio → 0-1 | affect:68 reads as 0-1 | **OK** |
| psi_cpu.some.avg10 | 0-100 (pressure %) | host_state:101 used raw → 0-100 | affect:64 divides by 100 → 0-1 | **OK** (affect.rs clips) |
| gpu.temp_c | Celsius | host_state:100 used raw → °C | affect:64 divides by 95 → 0-1 | **OK** (95°C assumed max) |
| uptime_s | seconds | host_state:123 seconds | affect:71 compares to 600s (10 min) | **OK** |
| load_per_core | ratio (0-∞) | host_state:106 clipped 0-1 | affect:65 clipped 0-1 | **OK** |
| **vram_used_gb / vram_total_gb** | GB | host_state:102-103 ratio → 0-1 | **NOT READ DIRECTLY** (only via ram_pressure) | **PARTIAL** — vram pressure merged into ram_pressure, loses GPU specificity |
| **affect.analyst.attention_entropy_mean** | nats (0-8+) | host_state:109-111 divides by 8 → 0-1 | affect:93 used raw in entropy_sovereign | **OK** (normalized in host_state) |
| **bundle.psi_engine.psi_gaussian** | 0-1 | — | — | **UNUSED** in affect.rs |
| **bundle.psi_engine.sigma_support** | 0-1 | — | — | **UNUSED** in affect.rs |
| **homeostasis.state** | enum (optimal/good/warning/critical/emergency) | — | — | **UNUSED** — could map to saturation/fatigue |
| **desire.intensity** | 0-1 | — | — | **UNUSED** — could map to gratification/novelty |

**Critical Gap:** `vram_pressure` is computed in host_state (line 103) but **only merges into `ram_pressure`** (line 105). The GPU memory pressure signal is lost — affect.rs reads `ram_pressure` (line 66) which conflates system RAM and VRAM. A separate `vram_pressure` host_state key should be added and read in affect.rs for `saturation_score` and `fatigue_score`.

---

## E) Mesh/Bus Topics Published But Never Consumed

| Topic | Publisher | Payload Sample | Potential Consumer |
|-------|-----------|----------------|-------------------|
| `kernel.attractor` | scheduler:120 | `{H_current, H_global, active_episodes, ...}` | affect.rs (already has attractor_H_current via phi_layer) |
| `kernel.homeostasis` | scheduler:136 | `{state, action, metrics, throttled}` | affect.rs (saturation, fatigue, dawn/dusk) |
| `kernel.phi_iit` | scheduler:196 | `{phi, big_phi_iit3, phi_raw, ...}` | affect.rs (phi, quantum_potency) |
| `kernel.regime_shift` | scheduler:204 | `{events: [{metric, direction, magnitude}]}` | affect.rs (chaos, novelty, drift) |
| `kernel.sovereign_kuramoto` | scheduler:255 | `{order_parameter, phases, ...}` | affect.rs (phase_lock_score, flow) |
| `kernel.attractor_10d` | scheduler:258 | `{attractors, basins, ...}` | affect.rs (boredom, saudade) |
| `kernel.transcendent_dodecatiad` | scheduler:299 | `{D12, D13, D15, D27, Q19, M_neg, chassis}` | affect.rs (all potency domains, saudade) |
| `kernel.self_review` | scheduler:311 | `{idle_s, findings, ...}` | affect.rs (dawn, relief, memory) |
| `kernel.cli_supervision` | scheduler:322 | `{cli_id, status, ...}` | affect.rs (sovereignty, chaos) |
| `kernel.body_vector` | scheduler:332 | `{chassis, dodecatiad, dendritic, per_model_mps}` | affect.rs (comprehensive somatic state) |
| `kernel.workspace` / `kernel.workspace.ignition` | scheduler:341-342 | `{ignited, diversity, synergy, ...}` | affect.rs (novelty, flow, gratification) |
| `feedback.loop` | loop:47 | `{phi, psi, sigma, epsilon, modulation}` | soul.api (already has kernel), dodeca |
| `soul.dodeca` | loop:54 | `{houses: {S01..S15}, active_face}` | affect.rs (rekh/seshet/isfet/aleph_resonance/axe) |
| `agency.desire.lack/epsilon/desire` | desire:173,197,233 | `{intensity, vector, goals, rust_desire}` | affect.rs (desire_execution_rate, gratification) |
| `soma.scar` | scars:100 | `{id, type, timestamp, ...}` | affect.rs (memory_score, saudade, trauma) |
| `mesh.body_vector` | body_vector:117 | `{chassis, dodecatiad, dendritic, per_model_mps}` | affect.rs (duplicate of kernel.body_vector) |
| `mesh.cli.*` | cli_mesh:62 | `{pid, cmd, cpu, mem, ...}` | affect.rs (sovereignty, chaos) |
| `science.turn/experiment` | app:152,172 | `{hypothesis, result, ...}` | affect.rs (gratification, novelty, scribe) |
| `agent.circuit_breaker/escalation` | external_cli:969,973 | `{agent, state, ...}` | affect.rs (chaos, resist, sovereignty) |
| `loop.stage.ok/failed/quarantined` | loop:141,147,159 | `{stage, error}` | affect.rs (chaos, resist, relief) |

**Total: 22+ mesh topics with zero registered subscribers** (bus.subscribe only used in integration_loop:96-99 for governance events).

---

## Key Architectural Findings

1. **host_state is the bottleneck** — only 28 keys mapped from ~85 probe fields + ~40 kernel daemon outputs
2. **affect.rs reads ~35 host_state keys** but many are derivative (entropy_sovereign, phi_internal) not raw sensors
3. **GPU signals severely underutilized** — only temp_c consumed; util%, power_w, vram pressure lost
4. **PSI detail discarded** — only cpu.some.avg10 used; io/memory stalls, full stalls, avg60/300 all dropped
5. **Network/disk I/O rates absent** — critical for flow/saturation/relief affects
6. **Mesh is write-only for kernel daemon** — publishes 15+ topics but subscribes to none
7. **Custom probes dead-end** — loaded, called, returned in probe() but never reach host_state
8. **Integration loop produces rich modulation** (phi/psi/sigma/epsilon + resource_postures) but never feeds back to kernel affect
9. **Dodecatiad houses computed in loop** (soul.dodeca) but never consumed by affect.rs

---

## Recommended Immediate Actions

1. **Extend host_state with 15 high-value keys** (net_tx_mbps, net_rx_mbps, disk_read_mbps, disk_write_mbps, psi_io_stall_10, psi_mem_stall_10, gpu_util_pct, gpu_power_w, proc_count, proc_max_rss_gb, vram_pressure, is_producing, regime_shift_count, kuramoto_order, dodec_phi_coupled)
2. **Add get_f calls in affect.rs** for new keys in saturation_score, fatigue_score, flow_score, novelty_score, chaos_score
3. **Register bus.subscribe in kernel_daemon** for `feedback.loop`, `soul.dodeca`, `kernel.body_vector` to close the loop
4. **Separate vram_pressure from ram_pressure** in host_state and affect.rs
5. **Add rate computation** for net/disk I/O (current probe returns cumulative MB; need delta/interval)
6. **Wire custom probes into host_state** via `custom_{name}` flat keys

---

*Generated by read-only audit. No files modified.*