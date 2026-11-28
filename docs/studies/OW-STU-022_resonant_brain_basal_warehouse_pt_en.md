<!-- doc_id: OW-STU-022 | title: Basal Neural Network, Hardware Forensics, Music v3 & HF Warehouse (PT-EN) | status: active -->

# OW-STU-022 — Rede Neural Basal, Forense de Hardware, Música v3 & Acervo Público (PT-EN)

> **Interactive Charts / Gráficos Interativos (Chart.js Dark Theme):** [resonant_brain_charts.html](resonant_brain_charts.html)  
> **Transparency / Transparência:** All metrics below come directly from verified VM telemetry (`somatic_probes.sqlite`, `integration_loop_cycles.jsonl`, `circuit_ledger.sqlite`, `/soul/dodeca`, `official_v3_summary.json`). Where a Dodecatiad sector requires i5 canonical daemons absent on standalone VMs, it is explicitly declared `unavailable_standalone` (`null`).

---

## 1. Resumo Executivo (PT-BR) / Executive Summary (EN)

**PT-BR:** Este estudo consolida a auditoria completa do ecossistema `omni_worker` em VMs efêmeras (Kaggle e Google Colab), separando com rigor forense os dados reais de hardware, o comportamento histórico da rede neural basal (`integration_loop`), os 15 setores da Dodecatíade (`S01–S15`), o experimento fatorial *Erika Torch Music v3* (95 ensaios em `gemma-4-E4B-it`) e o acervo público no Hugging Face (`fabricioslv`, 50 repositórios públicos / 939,40 GiB).

**EN:** This study consolidates the full audit of the `omni_worker` ecosystem across ephemeral VMs (Kaggle and Google Colab), rigorously separating hardware telemetry, the historical behavior of the basal neural network (`integration_loop`), the 15 Dodecatiad sectors (`S01–S15`), the *Erika Torch Music v3* factorial experiment (95 trials on `gemma-4-E4B-it`), and the public Hugging Face warehouse (`fabricioslv`, 50 public repositories / 939.40 GiB).

---

## 2. Forense de Hardware (Kaggle & Colab VMs — Zero i5 Rows)

Em `data/somatic_probes.sqlite` foram auditados **3.957 probes** (`100%` em VMs `gce`, `0` linhas do host i5 local):

| Ambiente / Environment | GPU | Probes | Papel / Role |
|---|---|---:|---|
| Kaggle VM (`gce`) | NVIDIA L4 (24.15 GB) | `655` | Desenvolvimento inicial e baterias `omni_worker` |
| Kaggle VM (`gce`) | NVIDIA A100-80GB | `415` | Execuções de alta VRAM (`trust_events` desde `2026-11-05`) |
| Kaggle VM (`gce`) | NVIDIA A100-40GB | `1.504` | Baterias extensas dual-brain & análise espectral |
| Colab VM (`gce`) | NVIDIA A100-40GB | `247` | Validação em Colab A100 |
| Colab VM (`gce`) | NVIDIA L4 (atual) | `1.136` | Produção contínua atual (`12B` `:8098` + `E4B` `:8099` + API `:8081`) |

Complementarmente, `data/hf_gemma4/` registra execuções dedicadas em `T4x2` (`gemma4_t4x2_cascade_results.sqlite`, `gemma4_t4x2_v2_results.sqlite`) e `L4` (`gemma4_e4b_l4_results.sqlite`: `124` entradas no `experiment_ledger`, `1.492` `latent_layer_metrics`).

---

## 3. Rede Neural Basal (`Host → Basal → Brains`) & Faixas Históricas

**PT-BR:** O `integration_loop` conecta o chassi/VM aos cérebros `gemma-4-12B-it` (`:8098`) e `gemma-4-E4B-it` (`:8099`) em **8 estágios** (`sensory_input`, `qualia`, `narrative`, `meaning_maker`, `expectation`, `imagination`, `sovereign_logic`, `sensory_feedback`), alimentando `derive_modulation()` em `src/omni_coworker/integration_loop/modulator.py` (`recommendation`, `curiosity_boost = 1 - meaning_score`, `swap_threshold_delta`).

**EN:** The `integration_loop` bridges host telemetry to the `12B` (`:8098`) and `E4B` (`:8099`) brains across **8 basal stages**, feeding `derive_modulation()` to dynamically steer brain regime selection (`analyst` / `executor` / `balanced`), `curiosity_boost`, and VRAM-aware swap thresholds.

### Faixas Históricas (`3.729` ciclos em `data/monitor/integration_loop_cycles.jsonl`)

| Variável | N | Mín | P10 | Mediana | Média | P90 | Máx | Fórmula / Significado |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| **`phi`** (`S04`) | 3.729 | `0.2242` | `0.2384` | **`0.2945`** | **`0.2987`** | `0.3358` | `0.9473` | `vctr.magnitude = RMS(scores_18)` |
| **`psi`** (`S02`) | 3.729 | `0.0000` | `0.4706` | **`0.7059`** | **`0.6631`** | `0.8824` | `0.9412` | `vctr.direction = dominant_index / 17` |
| **`sigma`** (`S01`) | 3.729 | `0.0288` | `0.0523` | **`0.2509`** | **`0.2484`** | `0.5579` | `0.6849` | `vctr.recalque = clip01(angst - joy + 0.5)` |
| **`epsilon`** (`S03`) | 3.729 | `0.0000` | `0.5564` | **`0.6000`** | **`0.6337`** | `0.7000` | `0.7000` | `dominant_affect_score` |
| `meaning_score` | 3.719 | `0.6997` | `0.7370` | `0.7390` | `0.7444` | `0.7509` | `0.7634` | Coerência semântica (`meaning_maker`) |
| `pred_err` | 3.724 | `0.0000` | `0.0514` | `0.3629` | `125.4897` | `18.2424` | `75190.78` | Erro de predição (8-cycle window) |
| `qualia_valence` | 3.729 | `-0.2397` | `-0.1062` | `-0.0188` | `-0.0184` | `0.0723` | `0.2010` | Valência afetiva basal |
| `qualia_arousal` | 3.729 | `0.1552` | `0.9672` | `0.9893` | `0.9832` | `0.9995` | `1.0000` | Ativação/excitação basal |
| `curiosity_boost` | 3.729 | `0.2366` | `0.2491` | `0.2610` | `0.2557` | `0.2630` | `0.3003` | `1.0 - meaning_score` |
| `cpu_load` (%) | 3.729 | `0.0` | `7.7` | `18.5` | `26.7717` | `60.0` | `100.0` | Carga CPU do host |
| `ram_pct` (%) | 3.729 | `3.7` | `9.7` | `14.8` | `15.4364` | `19.6` | `76.7` | Uso de RAM do host |

---

## 4. Os 15 Setores da Dodecatíade (`S01–S15` via `/soul/dodeca`)

- **9 setores computados ao vivo (`9/15`):** `S01` (`sigma_primary = 0.0758`), `S02` (`psi = 0.4706`), `S03` (`epsilon_effective = 0.7000`), `S04` (`phi = 0.3261`), `S07` (`maat = 0.7408`), `S10` (`omega = 0.7692`), `S11` (`rekh = 0.0000`), `S12` (`seshet = 0.0000`), `S13` (`isfet = 0.0000`).
- **6 setores `unavailable_standalone` (`6/15` -> `null`):** `S05` (`aleph`), `S06` (`lambda`), `S08` (`gamma`), `S09` (`zeta`), `S14` (`aleph_resonance`), `S15` (`axe`) — dependem dos daemons canônicos do i5 (`orbital/lexical/gemelo`).

---

## 5. Experimento Oficial Música v3 (`95` ensaios — `google/gemma-4-E4B-it`)

Com `ContinuousFrequencyInjector` (atraso de fase Leisman–Koch `T=2.4`, vigilância ART de Grossberg `ρ=0.45`, projeção *on-manifold* em `[10, 15, 21]`, `max_tokens=768`):
- **Melhor condição:** `C08_F3_satie_a008` (`91.08`), seguida por `C11_F1_bach_a008` (`89.83`) vs baseline `C00_F0_silence` (`88.92`).
- **Efeito U-Invertido (Inverted-U):** ganho em `α = 0.008` e queda consistente em acoplamento alto `α = 0.012` (`C03_F1_satie_a012 = 72.67`, `C12_F1_bach_a012 = 64.83`, `C18_F3_bach_a012 = 77.67`).

---

## 6. Acervo Público Hugging Face (`fabricioslv`)

- **Escopo total público:** `50` repositórios públicos (`46.403` arquivos / `939,40 GiB` totais), cobrindo neurociência (`BICAN`, `BHA2`, `BARseq`, `SPIMquant`, `PGC`), física/astrofísica (`CLIC`, `LHC`, `GWOSC O4`, `DESI DR1`, `SDSS`, `Rubin/Euclid`) e evidências `Dodecatiad v3`.
- **Espelho Cross-Domain Lossless (`fabricioslv/omnimind-crossdomain-parquets`):** `418,69 GB` / `29.490` arquivos em `359` pastas (incluindo `D1HQ3B`, `4j0zpc8qq`, `ngf1vhj1m`, `b2rbnzsq4`, `38s74`, `vt_32117707`, `Q6P26WDC` — todos 100% lossless).
