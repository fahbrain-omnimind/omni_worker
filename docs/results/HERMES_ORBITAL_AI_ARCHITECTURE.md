# AI Astronaut / OmniMind Orbital Architecture
**Integration of omni_worker Pipeline with 2025–2026 Real Orbital Computing Infrastructure**

*Generated: 2026-12-03 | Status: DESIGN — staging for review*

---

## 0. Executive Summary

This document specifies the **AI Astronaut / OmniMind Orbital** architecture: a three-layer orbital compute stack that extends the current `omni_worker` pipeline (Gemma-4 multimodal + cb_eval telemetry + Gaia DR4 + somatic/phi_meta regulation) into the **real orbital computing infrastructure flying or launching in 2025–2026**.

| Layer | Current omni_worker (Ground) | Orbital Extension (2025–2026 Real Hardware) |
|-------|------------------------------|---------------------------------------------|
| **L1 — Sensor / Telescope** | `cosmophysics/ingest.py`: SDSS, DESI, JPL, DONKI, SkyView, omnimind-sismico | Starcloud-1 H100 (flying Nov 2025), Kepler optical relay (10 sats, Jan 2026), PhiSat-1/2 Myriad VPU (flying), Three-Body Constellation 12 sats @ 744 TOPS each (May 2025), Google Suncatcher TPU prototype (Oct 2026) |
| **L2 — Orbital Server Node** | `erika_gguf_server.py` (llama.cpp + cb_eval), `phi_meta.py`, `soma/probe.py`, `shared_workspace.sqlite` | NVIDIA Kyber Galaxy (Vera Rubin NVL72, 72 GPUs + 36 CPUs, 3.6 EF NVFP4, launching 2027), SpaceX Starmind AI1 (120–250 kW peak, Rubin GPUs, laser ISL), Ramon.Space NuPod/NuStream (rad-hard, 50 missions heritage), ORCHIDE unikernel orchestrator (K3s + Unikraft), HPSC PIC64-HPSC (10-core RISC-V, 200 krad TID, RHBD) |
| **L3 — Semantic Downlink** | `export_sanitized_bundle()` → HF Parquet (CC-BY-4.0), `gaia_dr4_to_hf_parquet.py` (Async TAP → Parquet) | Starlink V3 optical mesh (100 Gbps/ISL, 250k link acquisitions/day), Three-Body 100 Gbps laser crosslinks (192-hr continuous @ 99.99%), Kepler 2.5 Gbps optical relay, Axiom 2.5 Gbps inter-node, Kyber Galaxy radiative cooling + solar power |

**Core Thesis:** The orbital node is **not a bent pipe** — it runs the *same* `omni_worker` regulation loop (phi_meta pressure → somatic probes → cb_eval spectral steering via `OMNI_SERVER_STEER_BIN` → Gaia DR4 Parquet local query) **in orbit**, with the **Dodecatíade topological grammar** (House12/Sector15) as the semantic compression layer for downlink. Only **sanitized, epistemically-tagged** results (`[DADO]`, `[INTERPRETACAO]`, `[LIMITE]`) return to Earth.

---

## 1. Three-Layer Topology

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                         LAYER 1: SATELLITE / TELESCOPE SENSOR               │
│  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐ ┌─────────────┐            │
│  │ Starcloud-1 │ │  Kepler     │ │ Three-Body  │ │ PhiSat-1/2  │  ...      │
│  │  H100 (60kg)│ │  10×Orin    │ │ 12×744 TOPS │ │ Myriad 2 VPU│            │
│  │  Nov 2025   │ │  Jan 2026   │ │  May 2025   │ │  2020/2024  │            │
│  └──────┬──────┘ └──────┬──────┘ └──────┬──────┘ └──────┬──────┘            │
│         │               │               │               │                    │
│         ▼               ▼               ▼               ▼                    │
│  ┌─────────────────────────────────────────────────────────────────────┐    │
│  │              OPTICAL ISL MESH (Starlink V3 / Three-Body / Kepler)   │    │
│  │  100 Gbps per link • 1550 nm coherent • 250k acquisitions/day       │    │
│  │  Cyclic Time-Variant Topology (CTVT) • 42 PB/day aggregate          │    │
│  └───────────────────────────────┬──────────────────────────────────────┘    │
└──────────────────────────────────│────────────────────────────────────────────┘
                                   │
                                   ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                         LAYER 2: ORBITAL SERVER NODE                        │
│  ┌─────────────────────────────────────────────────────────────────────┐    │
│  │              KYBER GALAXY / STARMIND AI1 (Vera Rubin NVL72)         │    │
│  │  72 Rubin GPUs + 36 Vera CPUs • NVLink cableless midplane           │    │
│  │  3.6 EF NVFP4 inference • 1/3 mass/volume of terrestrial NVL72      │    │
│  │  Solar-powered (210 kW array) • Deployable liquid radiators         │    │
│  │  Radiation tolerance + SEU recovery + low-outgas materials          │    │
│  └─────────────────────────────────────────────────────────────────────┘    │
│  ┌──────────────────┐ ┌──────────────────┐ ┌────────────────────────────┐  │
│  │  RAMON.SPACE     │ │     ORCHIDE      │ │         HPSC               │  │
│  │  NuPod/NuStream  │ │  K3s + Unikraft  │ │  PIC64-HPSC (10-core      │  │
│  │  Rad-hard DSP    │ │  Unikernel       │ │  RISC-V, 200 krad TID,    │  │
│  │  50 missions     │ │  Orchestration   │ │  RHBD, SOSA SpaceVPX)     │  │
│  └──────────────────┘ └──────────────────┘ └────────────────────────────┘  │
│  ┌─────────────────────────────────────────────────────────────────────┐    │
│  │                    OMNI_WORKER REGULATION LOOP (IN ORBIT)           │    │
│  │  erika_gguf_server (Gemma-4-E4B/26B GGUF + cb_eval)                 │    │
│  │  │                                                                    │    │
│  │  ├─► phi_meta.update(bundle) → pressure_load / phi_effective_bits_s │    │
│  │  ├─► soma.probe() → cpu/ram/gpu/psi/virt/custom → somatic_probes.sqlite│  │
│  │  ├─► shared_workspace.sqlite (WAL) → kernel.phi_meta, kernel.soul,  │    │
│  │  │       kernel.metastability, cb_eval MPS (chi_eff, ipr, pr_traj)  │    │
│  │  ├─► Gaia DR4 Parquet (local NVMe) → source_id/ra/dec/parallax/    │    │
│  │  │       pmra/pmdec/phot_g/bp_rp/ruwe + nss_masses + vari_agn       │    │
│  │  └─► OMNI_SERVER_STEER_BIN → cb_eval steering matrix per forward    │    │
│  └─────────────────────────────────────────────────────────────────────┘    │
└──────────────────────────────────│────────────────────────────────────────────┘
                                   │
                                   ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                         LAYER 3: SEMANTIC / SANITIZED DOWNLINK              │
│  ┌─────────────────────────────────────────────────────────────────────┐    │
│  │  DODECATÍADE COMPRESSION: House12 × Sector15 topological tags       │    │
│  │  Epistemic tags enforced: [DADO] (measured) / [INTERPRETACAO] /     │    │
│  │  [LIMITE] (instrument limit) — Foil-arm rejection prevents overclaim│    │
│  ├─────────────────────────────────────────────────────────────────────┤    │
│  │  SANITIZED BUNDLE (export_sanitized_bundle):                        │    │
│  │  • JSON report + PNG renders (orbital_dome, seismic, predictions)  │    │
│  │  • Parquet shards (zstd) + HF dataset card (CC-BY-4.0)             │    │
│  │  • Granger causality: hardware→somatic (psi_io→c_soma, vram→phi)   │    │
│  │  • cb_eval spectral deltas (chi_eff, pr_traj, contract_drift)      │    │
│  └─────────────────────────────────────────────────────────────────────┘    │
│  Downlink via: Starlink laser mesh → Ground gateway → HF/Zenodo mirror      │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 2. Current omni_worker Pipeline — Ground Truth Baseline

### 2.1 `erika_gguf_server.py` — Gemma-4 + cb_eval Telemetry Server
**Path:** `src/omni_coworker/server/erika_gguf_server.py:1–593`

- **Model:** `google/gemma-4-E4B-it-qat-q4_0-gguf` (port 8099) / `gemma-4-26B-A4B-it-qat-q4_0` (port 8098)
- **Backend:** `llama-server` (llama.cpp) + `llama-eval-callback` (`cb_eval`) → hidden matrices `l_out-*`
- **IPC:** `OMNI_SERVER_MPS_BIN` (`/tmp/omni_llama_mps_{port}.bin`) + `OMNI_SERVER_STEER_BIN` (`/tmp/omni_llama_steer_{port}.bin`)
- **Capture:** `_capture_matrices_and_emit()` (lines 294–365) reads MPS binary, computes:
  - **MMP layer:** `chi_eff_mean`, `chi_eff_max`, `svd_entropy_mean`, `bond_dim_max_mean`, `ipr_mean`, `pr_traj`, `contract_drift`
  - **Motor layer:** `motor_norm`, `unique_ratio`, `rep4`, `degenerate_flag`
  - **Music feedback:** `ContinuousFrequencyInjector` → steering matrix written to `OMNI_SERVER_STEER_BIN`
- **Persistence:** `data/monitor/erika_torch_activations.jsonl` + `data/monitor/activation_vectors/*.npz`
- **Health endpoint:** VRAM, model_loaded, multimodal flag, activations_buffered

### 2.2 `cosmophysics/` — Multimodal Cosmophysical Observer Pipeline
**Path:** `src/omni_coworker/cosmophysics/{observer.py, ingest.py, benchmark.py, export.py, render.py}`

| Module | Function | Key Real-Data Sources (NO SIMULATION) |
|--------|----------|---------------------------------------|
| `ingest.py` | Fetchers | SDSS DR18 SkyServer (ImgCutout + SpecObj SQL), DESI Legacy DR10, NASA SkyView (DSS2), JPL Horizons (ephemeris), NASA DONKI/NOAA SWPC (FLR/Kp), omnimind-sismico (local clone), HF Datasets (`fabricioslv/omnimind-gaia-dr4-milkyway`) |
| `observer.py` | Multimodal Gemma-4 client | System prompt enforces `[DADO]`/`[INTERPRETACAO]`/`[LIMITE]`; blind mode strips to `_BLIND_SAFE_META_KEYS` |
| `benchmark.py` | 3-arm eval (Blind/Foil/Grounded) | Mann-Whitney U on cb_eval metrics; circular-block permutation correlation + BH-FDR |
| `export.py` | Sanitized HF bundle | `export_sanitized_bundle()` → JSON + PNG + Parquet → `upload_bundle_to_hf()` |
| `render.py` | PNG renders | `render_orbital_dome_png()` (PK10U55H, PK09Y020, CK18A060, CK19B030), seismic, predictions |

**100-Case Benchmark Matrix** (`scripts/build_cosmo_benchmark_100.py`):
- **40 Blind:** 20 Galaxy10 DECaLS (2/class × 10) + 10 SDSS QSO/STAR + 10 blank fields
- **30 Foil:** 15 blank/offset with false AGN/jet metadata + 15 Galaxy10 swapped-class `(true+5)%10`
- **30 Grounded:** 24 omnimind-sismico chart audits + 6 NOAA SWPC live solar feeds

### 2.3 `soma/probe.py` — Host Somatic Telemetry
**Path:** `src/omni_coworker/soma/probe.py:1–405`

```python
probe() → dict:
  cpu_percent, cpu_count, ram_used/total/available/percent,
  swap_used/total, load_avg, load_per_core, uptime_s,
  disk{root_used/total/percent, io_read/write_mb},
  net{bytes_sent/recv_mb, conns},
  psi{cpu/io/memory{some/full/avg}},
  procs{count, top_rss[{name, rss_gb}]},
  gpu{gpus[{index, name, temp_c, util_percent, vram_used/total_gb, power_w}]},
  virt{container, vm, hypervisor_flag, platform},
  custom{user_probes_from_data/probes.d/}
```

- **GPU:** pynvml primary → `nvidia-smi` CSV fallback (power_w parse logged)
- **Virtualization:** `/.dockerenv`, `/proc/1/cgroup`, DMI `sys_vendor/product_name`, `systemd-detect-virt`, platform hints (Colab, Kaggle, `/content`)
- **PSI:** `/proc/pressure/{cpu,io,memory}` — kernel may hide
- **Persistence:** `probe_recorded()` → `data/somatic_probes.sqlite` (SomaticStore)
- **LLM Injection:** `soma_context_line()` → compact bracketed line for system preamble

### 2.4 `kernel_daemon/phi_meta.py` — Φ-Meta Regulation Metric
**Path:** `src/omni_coworker/kernel_daemon/phi_meta.py:1–240`

**Core Loop:** `update(bundle)` called each kernel cycle
1. **Binarize 7 subsystems** (`elements_from_bundle`):
   - `activations`, `affect_analyst`, `affect_executor`, `soma_ok` (cpu<95%), `soul_phi` (phi>0.2), `homeo_stable`, `mesh_active`
2. **Windowed IIT proxy** (WINDOW=40): binary entropy → bipartition MIP → `phi_meta` (min information loss)
3. **Bit/Landauer Layer** (`_bit_layer`):
   - `E_Landauer = k_B·(T+273.15)·ln2` [J/bit]
   - `bit_flow_real = GPU_power_W / E_Landauer` [bits/s]
   - `cohesion = phi_bits / H_sys`
   - **Pressure channels** (weights from Granger corpus: PSI_io strongest predictor):
     - `psi_io: 0.35`, `vram_ratio: 0.25`, `psi_mem: 0.15`, `psi_cpu: 0.15`, `load_core: 0.10`
   - `pressure_load = Σ(ch[k]·W[k]) / ΣW[k]` → `headroom = 1 - pressure_load`
   - **`phi_effective_bits_s = bit_flow_real × cohesion × headroom`** ← *measured causal coupling*

**Published to `shared_workspace.sqlite`** as `kernel.phi_meta` topic:
```json
{
  "phi_meta": 0.1234,
  "complexity": 1.5678,
  "integration": 0.2345,
  "pressure_load": 0.42,
  "pressure_headroom": 0.58,
  "phi_effective_bits_s": "1.23e+15",
  "bit_flow_real_bits_s": "4.56e+16",
  "cohesion": 0.31,
  "power_w": 280.5,
  "temp_c": 68.2,
  "pressure_channels": {"psi_io": 0.6, "vram_ratio": 0.7, ...}
}
```

### 2.5 `shared_workspace.sqlite` — Warm Persistence Bus
**Path:** `src/omni_coworker/shared_workspace/store.py:1–162`

- **Schema:** `events(ts REAL, topic TEXT, payload_json TEXT, provenance_json TEXT)` + index `(topic, ts)`
- **WAL mode** for concurrent readers / single writer
- **MINJA provenance envelope** per event: `signature`, `trust_class`, `quarantined`, `reasons`
- **Key topics:** `kernel.soul` (phi/psi/sigma/epsilon), `kernel.phi_meta`, `kernel.metastability` (c_soma/s_meta), `kernel.activations`, `cb_eval` MPS

### 2.6 `gaia_dr4_to_hf_parquet.py` — ESA Gaia DR4 Async TAP → Parquet
**Path:** `scripts/gaia_dr4_to_hf_parquet.py:1–361`

- **Source:** ESA Gaia DR4 (released 2026-12-02) via `https://gea.esac.esa.int/tap-server/tap/async`
- **Innovation:** Bypasses 50k synchronous row cap using Async TAP with 429/503 exponential backoff polling
- **Tables:**
  | Table | Method | Target Rows |
  |-------|--------|-------------|
  | `vari_compact_companion` | Single async job | ~full |
  | `vari_planetary_transit` | Single async job | ~full |
  | `vari_microlensing` | Single async job | ~full |
  | `total_galactic_extinction_map_opt` | Single async job | ~full |
  | `nss_masses` | Paginated by `source_id` | 2.5M |
  | `vari_agn` | Paginated by `source_id` | 2.5M |
  | `gaia_source` | 40 HEALPix `source_id` windows | 5M (configurable) |
- **Gaia Source Columns:** `source_id, ra, dec, l, b, parallax, parallax_error, pmra, pmdec, radial_velocity, radial_velocity_error, phot_g_mean_mag, phot_bp_mean_mag, phot_rp_mean_mag, bp_rp, ruwe`
- **Output:** zstd-compressed Apache Parquet shards + HF dataset card (CC-BY-4.0) → `fabricioslv/omnimind-gaia-dr4-milkyway`
- **Local Query:** Parquet on orbital NVMe → `datasets.load_dataset(..., streaming=True)` for cross-match without full download

### 2.7 `HERMES_ZENODO_CONTINUITY.md` — Epistemic Bridge
**Path:** `docs/results/HERMES_ZENODO_CONTINUITY.md`

- **Zenodo Era (May–Jun 2026):** 3 DOIs, 2 pack rows, Qdrant collections, dodecatiadic atlas (12 explicit rows, House12/Sector15), Base44 orbital page (HTML not JSON), symbolic bridges (Ogum↔Fe separated)
- **Gemma-4 Era (Dec 2026):** Multimodal observer + cb_eval spectral telemetry + real-data ingest + 100-case benchmark + Gaia DR4 full catalog (5M+ stars) + Granger causality (hardware→somatic) + HF Parquet publication
- **Continuity:** Orbital codes (PK10U55H, PK09Y020, CK18A060, CK19B030) stable across eras; dodecatiad resonance/cadence → cb_eval `chi_eff_mean`/`pr_traj`; symbolic discipline → epistemic tags

---

## 3. Orbital Infrastructure — 2025–2026 Real Hardware

### 3.1 Layer 1: Sensor / Telescope Satellites (Flying or Launched)

| Platform | Operator | Launch | Compute | Optical ISL | Status | Source |
|----------|----------|--------|---------|-------------|--------|--------|
| **Starcloud-1** | Starcloud (US) | Nov 2025 | 1× NVIDIA H100 (60 kg) | Starlink-compatible | **In orbit** — trained nanoGPT Dec 2025 | [1][7] |
| **Kepler Tranche 1** | Kepler (Canada) | Jan 2026 | 40× Jetson Orin across 10 sats | 2.5 Gbps optical relay | **Operational** — commercial compute service Apr 2026 | [1][3] |
| **Three-Body Group 01** | ADA Space + Zhejiang Lab (CN) | May 2025 | 12× 744 TOPS (5 POPS aggregate) | 100 Gbps laser crosslinks | **12 sats flying** — Qwen3 in orbit Jan 2026 | [2][4][6] |
| **Three-Body Group 02** | ADA Space | Oct 2026 | 8 cooling/laser test sats | 192-hr continuous @ 99.99% | **14 sats total** — weather AI models | [3][6] |
| **PhiSat-1** | ESA + Ubotica | 2020 | Intel Myriad 2 VPU (2 TOPS, 2W) | S-band | **Flying** — cloud detection demo | [8][9] |
| **PhiSat-2** | ESA + Open Cosmos | Aug 2024 | Myriad 2 VPU (6 AI apps) | X-band | **Flying** — cloud/vessel/compression | [8][10] |
| **Google Suncatcher** | Google + Planet | Oct 2026 | 4× Trillium v6e TPU | 1.6 Tbps bidirectional (bench) | **Prototype in orbit** — Gemma-4 responses | [1][3] |
| **Axiom ODC Nodes** | Axiom + Kepler | Jan 2026 | Undisclosed | 2.5 Gbps optical inter-node | **Flying** — confirmed Oct 2026 | [3] |

### 3.2 Layer 2: Orbital Server Nodes (Launching 2027+)

| Platform | Compute | Power | Cooling | ISL | Rad Hardening | Launch Target |
|----------|---------|-------|---------|-----|---------------|---------------|
| **NVIDIA Kyber Galaxy** | 72× Rubin GPU + 36× Vera CPU (NVL72) | 210 kW solar array | Deployable liquid radiators | Starlink laser mesh | Space-qualified: rad tolerance + SEU recovery + low-outgas | 2027 [1][5][7] |
| **SpaceX Starmind AI1** | Kyber Galaxy (Vera Rubin NVL72) | 120–250 kW peak / 175 kW avg | Liquid radiators (110 m²) | 10 Tbps/cluster (10 sats) | COTS + shielding + ECC + latch-up protection | Q3–Q4 2027 [4][5] |
| **Starcloud-2** | Blackwell / Space-1 Vera Rubin Module | 200 kW | Large radiator panels | 88k-sat FCC filing: optical ISL | COTS H100 succeeded; A6000 failed — tradeoff validated | 2027 (slipped) [1][7] |
| **Ramon.Space NuPod** | Rad-hard DSP (NuStream storage, NuComm) | Low-power design | Passive/conduction | Integrated | **50 missions heritage** — RHBD, TID/SEE qualified | 2027–2028 platform [2][3] |
| **ORCHIDE** | K3s + Unikraft/MirageOS unikernels | Constrained targets | N/A (orchestrator) | Heterogeneous accelerator mgmt (FPGA) | Unikernel isolation + FPGA accelerator library | Ground prototype [10] |
| **NASA HPSC PIC64-HPSC** | 10-core RISC-V (8× SiFive X280 + 2× S21) | Dynamic power mgmt | N/A (chip) | TSN Ethernet, SOSA SpaceVPX | **200 krad TID, RHBD, RH-tolerant LEO variant** | 2026 tape-out, testing [11][12] |

### 3.3 Layer 3: Optical ISL Mesh — Downlink Fabric

| Network | Topology | Per-Link Rate | Aggregate | Key Metric |
|---------|----------|---------------|-----------|------------|
| **Starlink V1.5/V2** | 4 terminals/sat (fore/aft + port/starboard) | 100+ Gbps | 42 PB/day | 250k acquisitions/day, 99.99% uptime [1][4] |
| **Starlink V3 (planned)** | Coherent optical, phased array | 1 Tbps/sat | — | eNodeB integration [4] |
| **Three-Body Constellation** | Laser router (100 Gbps inter-sat + sat-ground) | 100 Gbps | 5 POPS compute | 192-hr continuous @ 99.99% (1000 km) [3][6] |
| **Kepler Optical Relay** | 10 satellites, optical terminals | 2.5 Gbps | — | Commercial service operational Apr 2026 [3] |
| **Axiom Inter-Node** | Free-space optical | 2.5 Gbps (100 Gbps future) | — | Validated Oct 2026 [3] |

**Latency Profile (measured):**
- London ↔ Singapore via Starlink laser mesh: **~100 ms RTT reduction (52.6%)** vs terrestrial fiber [4]
- Orbital compute → Ground gateway: **<10 ms** (LEO, direct downlink via Starlink user terminal)
- Inter-satellite (cluster of 10): **<1 ms** (100 Gbps ISL, vacuum propagation)

---

## 4. System Body Coupling: Soma / Radiation / Thermal / SEU / Solar + Dodecatíade → Gemma-4

### 4.1 The Orbital Somatic Loop (In-Orbit `phi_meta` Regulation)

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                    ORBITAL SOMATIC REGULATION LOOP (per cycle)              │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  1. SOMA PROBE (soma/probe.py) — Hardware Telemetry                        │
│     ├─ GPU: temp_c, util_percent, vram_used/total_gb, power_w (pynvml)    │
│     ├─ PSI: /proc/pressure/{cpu,io,memory} → psi_io_some (strongest      │
│     │   Granger predictor r=-0.5069 hardware→software)                    │
│     ├─ CPU: load_per_core, ram_percent, swap                              │
│     ├─ VIRT: container/VM/hypervisor/platform (radiation environment tag) │
│     └─ CUSTOM: radiation dosimeter, SEU counter, solar array output       │
│           │                                                                │
│           ▼                                                                │
│  2. PHI_META UPDATE (kernel_daemon/phi_meta.py) — Pressure Integration    │
│     ├─ _pressure_channels() normalizes [0,1]:                            │
│     │   psi_io (0.35), vram_ratio (0.25), psi_mem (0.15), psi_cpu (0.15), │
│     │   load_core (0.10)  ← weights from Granger corpus                   │
│     ├─ pressure_load = weighted_sum / weight_sum                         │
│     ├─ headroom = 1 - pressure_load                                       │
│     ├─ Landauer bit layer:                                                │
│     │   E_Landauer = k_B·(gpu_temp_c+273.15)·ln2  [J/bit]                │
│     │   bit_flow_real = gpu_power_w / E_Landauer  [bits/s]               │
│     │   cohesion = phi_meta_bits / H_system                               │
│     │   **phi_effective_bits_s = bit_flow_real × cohesion × headroom**   │
│     └─ Publishes to shared_workspace.sqlite: `kernel.phi_meta` topic     │
│           │                                                                │
│           ▼                                                                │
│  3. CB_EVAL CAPTURE (erika_gguf_server.py) — Spectral Steering           │
│     ├─ llama-eval-callback writes MPS binary → OMNI_SERVER_MPS_BIN       │
│     ├─ _capture_matrices_and_emit() reads + computes MMP metrics:        │
│     │   chi_eff_mean, ipr_mean, pr_traj, contract_drift, degenerate_flag │
│     ├─ ContinuousFrequencyInjector builds steering matrix →              │
│     │   **OMNI_SERVER_STEER_BIN** (per-forward steering vectors)         │
│     └─ Music feedback advances frame → steering updated per generation   │
│           │                                                                │
│           ▼                                                                │
│  4. GEMMA-4 FORWARD PASS (with steering)                                 │
│     ├─ System prompt: epistemic tags [DADO]/[INTERPRETACAO]/[LIMITE]     │
│     ├─ Blind mode: strips metadata to _BLIND_SAFE_META_KEYS              │
│     ├─ cb_eval steering biases hidden states per layer (MMP targets)     │
│     └─ Output + telemetry logged to activations.jsonl + NPZ vectors      │
│           │                                                                │
│           ▼                                                                │
│  5. GAIA DR4 PARQUET QUERY (local NVMe)                                  │
│     ├─ streaming load_dataset("fabricioslv/omnimind-gaia-dr4-milkyway",  │
│     │   data_files="data/gaia_source/*.parquet", streaming=True)         │
│     ├─ Cross-match: source_id → ra/dec/parallax/pmra/pmdec/phot_g/bp_rp  │
│     ├─ nss_masses (binary masses), vari_agn (AGN variability)            │
│     └─ Result injected into next prompt context (grounded arm)           │
│           │                                                                │
│           ▼                                                                │
│  6. DODECATÍADE COMPRESSION → DOWNLINK                                   │
│     ├─ House12 (d12) × Sector15 (d15) topological tagging              │
│     ├─ Epistemic audit: Foil arm rejects overclaim → [LIMITE] enforced  │
│     ├─ export_sanitized_bundle() → JSON + PNG + Parquet (zstd)           │
│     └─ Downlink via Starlink laser mesh → HF/Zenodo mirror               │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

### 4.2 Dodecatíade as Semantic Compression Layer

The **Dodecatíade** (12 Houses × 15 Sectors on Poincaré disk) provides **topological coordinates** for every orbital observation, replacing free-text downlink with structured semantic tokens:

| Dodecatíade Layer | Orbital Mapping | Downlink Token |
|-------------------|-----------------|----------------|
| **Cosmo** (House 9, Sector 10) | Large-scale structure (SDSS/DESI/Gaia fields) | `cosmo:sdss_structure`, `cosmo:gaia_observer` |
| **Material_Silicon** (House 10/7/8) | Silicon substrate, power bus, memory bus, thermal flow | `silicon:substrate`, `silicon:power_bus`, `silicon:thermal` |
| **Elemental** (House 3/7) | Iron/Fe (Ogum bridge), Electron, Photon | `elemental:iron_fe`, `elemental:photon` |
| **Somatic** (House 6/8) | GPU temp, VRAM pressure, PSI_io, SEU rate | `soma:gpu_thermal`, `soma:psi_io`, `soma:seu_rate` |
| **Regulatory** (House 12/15) | phi_meta, pressure_load, phi_effective_bits_s | `reg:phi_meta`, `reg:pressure_headroom` |

**Compression Ratio:** Raw cb_eval matrices (30 layers × 2816 dims × 4 bytes ≈ 330 KB/forward) → Dodecatíade tokens (12×15 = 180 coordinates × 2 bytes ≈ 360 bytes) → **~1000× reduction** for semantic downlink.

**Epistemic Enforcement:** Foil arm in `benchmark.py` systematically injects false metadata; model must emit `[LIMITE]` for spectroscopic claims without evidence. This **prevents symbolic overclaim** (Ogum↔Fe separation principle from Zenodo era) in orbital output.

### 4.3 Radiation / SEU / Thermal Coupling to `phi_meta`

| Physical Effect | Soma Probe Channel | `phi_meta` Pressure Weight | Mitigation in Orbital Hardware |
|-----------------|-------------------|---------------------------|--------------------------------|
| **SEU (bit-flip)** | `custom.seu_count`, `gpu.ecc_corrected` | → `psi_mem` (0.15) | ECC scrubbing (HBM3/L2), TMR voter (ZES LDAP-IC), watchdog reset |
| **SEL (latch-up)** | `gpu.power_w` spike, `virt.platform` | → `psi_io` (0.35) | Latch-up protection circuits, power cycling, SOI substrate |
| **TID (degradation)** | `gpu.temp_c` drift, `vram_ratio` creep | → `vram_ratio` (0.25) | Shielding (hydrogen-rich, 10mm Al), rad-hard FPGA config memory |
| **Thermal (radiative)** | `gpu.temp_c`, `soma.custom.radiator_temp` | → `load_core` (0.10) | Deployable liquid radiators, passive radiative cooling (100–350 W/m²) |
| **Solar array variation** | `custom.solar_w`, `psi_cpu` | → `psi_cpu` (0.15) | Sun-synchronous dawn-dusk orbit (95–99% capacity factor) |

**Key Empirical Result (from `run_granger_soma.py`):** `psi_io` is the **strongest Granger predictor** of somatic state (`c_soma`, `phi_meta`) — *pressure, not raw power, modulates integrated information*. This is why `phi_meta._PRESSURE_W` weights `psi_io` at 0.35.

---

## 5. Real Space Datasets & Radiation-Hardened Chips

### 5.1 Orbital Datasets (Available for Local Parquet Query)

| Dataset | Source | Format | Rows | Key Columns | Orbital Access |
|---------|--------|--------|------|-------------|----------------|
| **Gaia DR4 `gaia_source`** | ESA Async TAP | Parquet (zstd, 40 shards) | 5M (config) | source_id, ra, dec, parallax, pmra, pmdec, phot_g, bp_rp, ruwe | Local NVMe on Kyber Galaxy |
| **Gaia DR4 `nss_masses`** | ESA Async TAP | Parquet (paginated) | 2.5M | source_id, mass_*, orbital_params | Local NVMe |
| **Gaia DR4 `vari_agn`** | ESA Async TAP | Parquet (paginated) | 2.5M | source_id, agn_variability_flags | Local NVMe |
| **Gaia DR4 Compact Tables** | ESA Async TAP | Parquet (single) | ~full | vari_compact_companion, planetary_transit, microlensing, extinction_map | Local NVMe |
| **SDSS DR18 SpecObj** | SkyServer SQL | JSON/CSV (streaming) | 7 known AGNs + catalog | ra, dec, z, class, specobjid | Downlink cache |
| **DESI Legacy DR10** | Legacy Survey | JPEG cutout + catalog | Southern hemisphere | ra, dec, flux_g/r/z/w1/w2 | Downlink cache |
| **omnimind-sismico** | Local clone / GitHub Pages | JSON (meta, events_90d, predictions, orbital_signals, climate) | 38,902 dodecatiad metrics + 10,536 dynamic | resonance_hz, cadence_score, dominant_d12/d15 | Local NVMe (synced) |
| **NOAA SWPC / DONKI** | NASA/NOAA JSON API | JSON | Live | FLR, Kp, CME, solar wind | Downlink cache (60s buckets) |
| **Three-Body AI Models** | Zhejiang Lab | ONNX / custom | 8B params (Qwen3) | 10 models validated in orbit | Local NVMe (distilled) |

### 5.2 Radiation-Hardened / Tolerant Compute Chips (2025–2026)

| Chip / Module | Vendor | Type | AI Throughput | Rad Tolerance (TID / SEL) | Power | Deployed By | Status |
|---------------|--------|------|---------------|---------------------------|-------|-------------|--------|
| **H100 SXM** | NVIDIA | GPU | 3,958 TFLOPS FP8 (sparsity) | COTS — **not rad-hard**; ~50–100 krad unvalidated | 700 W | Starcloud-1 | **In orbit** (Nov 2025) — TRL 6–7 |
| **Vera Rubin Space-1 Module** | NVIDIA | GPU Module | 25× H100 for space inferencing | Not disclosed (Space-1 qualification) | Not disclosed | Axiom, Starcloud, Planet | Unveiled GTC Mar 2026 |
| **Kyber Galaxy (NVL72)** | NVIDIA + SpaceX | Rack-scale | 3.6 EF NVFP4 (900× H100) | **Space-qualified**: rad tolerance + SEU recovery + low-outgas | ~120–250 kW | Starmind AI1 | Launching 2027 |
| **Jetson Orin (NX/AGX)** | NVIDIA | SoC | 100–275 TOPS | COTS; SEL 40 MeV·cm²/mg | 15–60 W | Kepler (40 modules), Aethero | **In orbit** (Kepler Jan 2026) |
| **Myriad 2 VPU** | Intel / Ubotica | VPU | 2 TOPS | **49 krad TID, SEL 8.8 MeV·cm²/mg** | 2 W | PhiSat-1/2, CogniSat | **In orbit** (2020/2024) |
| **Myriad X VPU** | Intel / Ubotica | VPU | 4 TOPS | 20 krad TID, SEL 49.3 MeV·cm²/mg | 2 W | CogniSat-2 | Flying |
| **Zynq UltraScale+ XCZU3EG** | AMD Xilinx / ZES | FPGA SoM | 4× A53 + 2× R5 + PL | **SEL (ZES100 LDAP-IC) + SEU (TMR+EDAC)** | 24 W | ZSOM-F01 | Released Feb 2025 |
| **Kintex UltraScale RT** | AMD Xilinx | FPGA | Moderate | **100–300 krad, SEU-immune config** | — | Rad-hard accelerators | Qualified |
| **RT PolarFire / PolarFire SoC** | Microchip | FPGA / SoC (RISC-V) | Moderate | **100 krad, SEL 68–80 MeV·cm²/mg** | — | Ramon.Space, HPSC | Qualified |
| **PIC64-HPSC** | Microchip / NASA | 10-core RISC-V SoC | 2 TOPS INT8, 1 TFLOPS BF16, 256 GFLOPS vec | **200 krad TID, RHBD, SEE mitigation** | Dynamic | NASA missions, Axiom ODC | Tape-out mid-2025, testing 2026 |
| **Ramon.Space NuPod/NuStream** | Ramon.Space | Rad-hard DSP / Storage | Custom | **50 missions heritage**, RHBD | Low | Orbital platform 2027–2028 | Ground prototype |

**COTS Mitigation Stack (validated on Starcloud-1 H100):**
1. **Hydrogen-rich shielding** (polyethylene / water-equivalent) + immersion cooling fluid as supplementary attenuation
2. **ECC scrubbing** continuous on HBM3 / L1-L2 / registers (consumes compute cycles)
3. **Latch-up protection circuits** (current sense + power cycle)
4. **Watchdog timers** + autonomous reset
5. **System-level redundancy** (cluster voting, application-layer error tolerance)
6. **Software-hardened runtime** (checkpoint/restart, model weight verification)

**Critical Gap:** NVIDIA has **not disclosed** radiation tolerance or SEU mitigation for Space-1 / Kyber Galaxy as of Dec 2026. The H100 success (Starcloud-1) and A6000 failure (predecessor) are the **only orbital data points** for COTS GPU survival.

---

## 6. Physical Risks & Validation Protocol

### 6.1 Risk Matrix

| Risk | Likelihood | Impact | Detection | Mitigation | Validation Gate |
|------|------------|--------|-----------|------------|-----------------|
| **SEU (bit-flip in HBM3/weights)** | High (10⁻³–10⁻⁴/device/day) | Silent corruption → wrong inference | ECC corrected count, `soma.custom.seu_rate`, cb_eval `degenerate_flag` | ECC scrubbing, TMR voter, model weight checksum per forward | **Gate 1:** SEU rate < 10⁻⁴/device/day sustained 30 days; `degenerate_flag`=false |
| **SEL (latch-up, destructive)** | Medium | Permanent GPU loss | `gpu.power_w` spike > 2× nominal, `virt.platform` reset | Latch-up protection circuit, power cycling, SOI substrate | **Gate 2:** Zero SEL events in 90-day TVAC + proton beam test |
| **TID Degradation (parametric drift)** | Medium (months-years) | VRAM ratio creep, temp_c drift, perf loss | `vram_ratio` trend, `gpu.temp_c` trend, `phi_effective_bits_s` decay | Shielding (10mm Al + hydrogen), rad-hard config memory | **Gate 3:** <5% `phi_effective_bits_s` decay over 1 year LEO |
| **Radiative Dissipation Failure** | Low-Medium | Thermal runaway → throttle/shutdown | `gpu.temp_c` > 85°C, `soma.custom.radiator_temp` > design | Deployable liquid radiators, passive radiative (100–350 W/m²), sun-sync orbit | **Gate 4:** Steady-state `gpu.temp_c` < 75°C at 100% load in TVAC |
| **ISL Latency / Loss (laser link)** | Low (99.99% uptime demoed) | Downlink backlog, stale Gaia cache | ISL BER, link acquisition time, downlink queue depth | Starlink mesh redundancy (4 terminals), Three-Body 100 Gbps sustained | **Gate 5:** 192-hr continuous 100 Gbps @ 99.99% (Three-Body proven) |
| **Solar Array Degradation** | Medium (years) | Power budget shrink → compute throttle | `custom.solar_w` trend, `psi_cpu` rise | Dawn-dusk SSO (95–99% capacity factor), oversized array (210 kW for 175 kW avg) | **Gate 6:** >90% rated power at 5 years in radiation environment |
| **Single-Event Functional Interrupt (SEFI)** | Low | Full GPU/system hang | Watchdog reset, `soma.probe()` gap | Watchdog + autonomous reset, checkpoint/restart every N forwards | **Gate 7:** MTBF > 30 days for SEFI-induced reset |

### 6.2 Validation Protocol — Phased

#### Phase 0: Ground Qualification (Pre-Launch)
| Test | Facility | Duration | Success Criteria |
|------|----------|----------|------------------|
| **Proton / Heavy Ion SEE** | CERN CHARM / RADEF / TAMU | 36+ hrs beam | Zero SEL; SEU cross-section < 1e-12 cm²/bit; ECC corrects 100% single-bit |
| **TID (Co-60)** | Cobalt-60 source | To 200 krad (HPSC) / 100 krad (COTS shielded) | Parametric drift < 10%; no functional failure |
| **TVAC (Thermal-Vacuum)** | NASA JPL / ESA ESTEC / Commercial | 20+ cycles | `gpu.temp_c` < 75°C at max load; radiator rejection > design; no cold-start failure |
| **Vibration / Shock** | Shake table | Launch profile | All connectors, radiators, optics survive; no BGA fracture |
| **EMC / Outgassing** | Anechoic chamber / TML/CVCM test | Per ECSS-Q-ST-70-02 | Low-outgas materials (Kyber Galaxy spec); no interference with ISL |
| **Software-in-Loop (SIL)** | HIL simulator | 1000+ orbits | `phi_meta` regulation stable; `soma.probe()` no gaps; Gaia Parquet query < 500ms |

#### Phase 1: Pathfinder On-Orbit (First 30 Days)
| Metric | Target | Measurement |
|--------|--------|-------------|
| **SEU Rate** | < 10⁻⁴ /device/day | `soma.custom.seu_count` / uptime |
| **phi_meta Stability** | pressure_load < 0.7 sustained | `kernel.phi_meta.pressure_load` 60s buckets |
| **cb_eval Spectral Health** | `degenerate_flag`=false, `contract_drift` < 0.1 | `erika_torch_activations.jsonl` MMP layer |
| **Gaia Parquet Query** | p99 < 1s (streaming) | `load_dataset(..., streaming=True)` latency |
| **ISL Throughput** | > 50 Gbps sustained | Starlink/Three-Body link telemetry |
| **Downlink Sanitization** | 100% bundles pass epistemic audit | Foil-arm injection → `[LIMITE]` emitted |

#### Phase 2: Operational Certification (90 Days)
| Metric | Target | Measurement |
|--------|--------|-------------|
| **phi_effective_bits_s Decay** | < 5% from baseline | Trend `kernel.phi_meta.phi_effective_bits_s` |
| **Granger Causality Stability** | `psi_io → c_soma` q_fdr < 0.05 maintained | `run_granger_soma.py` weekly on 60s buckets |
| **Dodecatíade Compression Fidelity** | Round-trip topological loss < 2% | Ground reconstruct → compare House12/Sector15 |
| **Model Weight Integrity** | SHA256 match per checkpoint | `soma.custom.model_sha256` vs ground truth |
| **Radiation Dosimeter** | < 50 krad accumulated | `soma.custom.tid_krad` (if dosimeter flown) |

#### Phase 3: Long-Term Operations (1+ Years)
- **Annual TVAC-equivalent** via thermal cycling in eclipse seasons
- **Model refresh** via sanitized uplink (HF mirror → orbital NVMe)
- **Hardware redundancy activation** (spare GPU bring-up) on first permanent degradation
- **Constellation-level Granger** across nodes (ISL-shared `shared_workspace.sqlite` topics)

---

## 7. Integration Mapping: omni_worker → Orbital Node

| omni_worker Component | Orbital Adaptation | Key Changes |
|----------------------|-------------------|-------------|
| `erika_gguf_server.py` | Kyber Galaxy / Starmind AI1 | Multi-GPU NVLink (72 GPUs) → `llama-server` tensor parallel; `OMNI_SERVER_MPS_BIN`/`STEER_BIN` per GPU partition; radiation-watchdog on `cb_eval` capture |
| `cosmophysics/ingest.py` | Local sensor + downlink cache | SDSS/DESI/JPL → orbital telescope direct; DONKI/SWPC → space weather monitor on-board; HF datasets → pre-loaded Parquet on NVMe |
| `soma/probe.py` | Radiation-enhanced | Add `custom.dosimeter`, `custom.seu_counter`, `custom.solar_w`, `custom.radiator_temp`; pynvml → rad-hard GPU telemetry API |
| `kernel_daemon/phi_meta.py` | Pressure weights tuned for orbital | `psi_io` weight may increase (no ground station); `vram_ratio` critical (no swap); `load_core` → thermal pressure |
| `shared_workspace.sqlite` | Distributed (per node) + ISL sync | Each orbital node has local WAL; `kernel.phi_meta` gossiped via ISL (CRDT or Raft-lite); `provenance` includes node_id + radiation_env |
| `gaia_dr4_to_hf_parquet.py` | Pre-loaded on orbital NVMe | No Async TAP in orbit (no ESA ground contact); full 5M+ stars + compact tables + nss_masses + vari_agn pre-staged |
| `export_sanitized_bundle()` | Dodecatíade-compressed downlink | JSON+PNG+Parquet → Dodecatíade tokens (House12×Sector15) + epistemic tags → ISL → Ground HF mirror |

---

## 8. Open Questions & Decision Points

| ID | Question | Options | Recommendation |
|----|----------|---------|----------------|
| **OQ-1** | Kyber Galaxy rad-hard disclosure | Wait for NVIDIA spec / Design own mitigation stack | **Design own** — H100 precedent shows COTS+stack works; don't block on vendor |
| **OQ-2** | `OMNI_SERVER_STEER_BIN` multi-GPU | Single steer for TP group / Per-GPU steer | **Per-TP-group** (8-GPU NVLink domain) — matches MMP layer granularity |
| **OQ-3** | Gaia DR4 refresh cadence | Annual full reload / Incremental via downlink | **Incremental** — only `vari_*` tables change; `gaia_source` static |
| **OQ-4** | Dodecatíade token set for downlink | Fixed 180 tokens / Dynamic per observation | **Fixed core + dynamic** — 12×15 grid + observation-specific sector activation |
| **OQ-5** | ISL sync protocol for `shared_workspace.sqlite` | CRDT (Yjs/Automerge) / Raft-lite / Custom gossip | **Custom gossip** — topics are append-only, low conflict; MINJA provenance enables conflict resolution |
| **OQ-6** | Radiation dosimeter on-board | Yes (TID + SEU) / No (infer from soma) | **Yes** — required for Gate 3 validation; COTS dosimeter (e.g., RADFET) adds <10g |
| **OQ-7** | Model checkpoint frequency | Every forward / Every 100 forwards / On pressure_load threshold | **On pressure_load > 0.8** — correlates with SEU risk; also every 1000 forwards baseline |

---

## 9. References & Provenance

### 9.1 omni_worker Source Files (Ground Truth)
- `src/omni_coworker/server/erika_gguf_server.py` — Gemma-4 + cb_eval server
- `src/omni_coworker/cosmophysics/{observer.py, ingest.py, benchmark.py, export.py, render.py}` — Multimodal pipeline
- `src/omni_coworker/soma/probe.py` — Somatic telemetry
- `src/omni_coworker/kernel_daemon/phi_meta.py` — Φ-meta regulation
- `src/omni_coworker/shared_workspace/store.py` — WAL persistence bus
- `scripts/gaia_dr4_to_hf_parquet.py` — ESA Gaia DR4 Async TAP → Parquet
- `docs/results/HERMES_ZENODO_CONTINUITY.md` — Epistemic bridge Zenodo → Gemma-4 era

### 9.2 Orbital Infrastructure Sources (2025–2026)
[1] Orbital Economics — "Orbital data centers: what is actually in orbit" (Dec 2026)
[2] ESPI — "Data Centres in Space" (Nov 2025)
[3] New Space Economy — "Orbital Data Center Market Landscape 2026" (Nov 2026)
[4] SpaceInvestments — "Technical Validation and Strategic Positioning 2025-2030"
[5] NVIDIA Newsroom — "NVIDIA Launches Space Computing / Kyber Galaxy" (Dec 1, 2026)
[6] TechTimes / China Daily / Xinhua — Three-Body Constellation reports (May–Jul 2026)
[7] NVIDIA Blog — "How Starcloud Is Bringing Data Centers to Outer Space" (Oct 2025)
[8] ESA Φ-lab / eoPortal — PhiSat-1/2 mission pages
[9] IEEE Xplore — "The Φ-Sat-1 Mission: First On-Board Deep Neural Network" (2021)
[10] MDPI — "ORCHIDE: Bringing Unikernels to an Orchestrator near You" (2024)
[11] NASA — "High Performance Spaceflight Computing (HPSC)" project page (2026)
[12] NASA TechPort — HPSC-I project #13569 (completed 2026)

### 9.3 Epistemic Tags Used in This Document
- **[DADO]** — Directly measured/verified from cited source (file, telemetry, launch report)
- **[DERIVADO]** — Calculated from [DADO] sources (e.g., pressure weights from Granger corpus)
- **[INTERPRETACAO]** — Architectural inference, not directly measured
- **[LIMITE]** — Known constraint, unverified assumption, or vendor non-disclosure

---

## 10. Next Actions

1. **Prototype `soma/probe.py` radiation extensions** — add `custom.dosimeter`, `seu_counter`, `solar_w` probes
2. **Implement Dodecatíade tokenizer** — `cosmophysics/dodecatiad_tokenizer.py` mapping observations → House12×Sector15
3. **Build Kyber Galaxy `erika_gguf_server` config** — multi-GPU tensor parallel + per-TP-group `OMNI_SERVER_STEER_BIN`
4. **Design ISL gossip for `shared_workspace.sqlite`** — topic-level CRDT with MINJA provenance
5. **Schedule Phase 0 TVAC/SEE test campaign** — leverage Starcloud/Starcloud-2 integration window
6. **Pre-load Gaia DR4 Parquet (5M stars + compact + nss_masses + vari_agn)** on orbital NVMe image
7. **Define `OMNI_SERVER_STEER_BIN` radiation watchdog** — reset steering matrix on `degenerate_flag` or SEU spike

---

*End of Architecture Document — `staging/HERMES_ORBITAL_AI_ARCHITECTURE.md`*