# Omni-Gemma Lab-Agent Coworker (omni_worker)

[![License: Apache-2.0](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE)
[![Competition: Gemma 4 Paper Track](https://img.shields.io/badge/Google_Competition-Gemma_4_Paper_Track-4285F4)](docs/PAPER_WRITEUP.md)
[![Competition: Gemma 4 Agent](https://img.shields.io/badge/Google_Competition-Gemma_4_Developer_Agent-34A853)](docs/DOCS_INDEX.md)
[![Live Dashboard](https://img.shields.io/badge/GitHub_Pages-Live_L4_Dashboard-FBBC05)](https://fahbrain-omnimind.github.io/omni_worker/)
[![Sponsor](https://img.shields.io/badge/Sponsor-fahbrain--omnimind-ea4aaa?logo=githubsponsors)](https://github.com/sponsors/fahbrain-omnimind)

> - **Portal Científico & Live Telemetry Dashboard (GitHub Pages):** https://fahbrain-omnimind.github.io/omni_worker/
> - **Wiki do Projeto:** https://github.com/fahbrain-omnimind/omni_worker/wiki
> - **Kernel Base (`Doxihewu-OmniMind-Kernel`):** https://github.com/fahbrain-omnimind/Doxihewu-OmniMind-Kernel · [GitHub Pages](https://fahbrain-omnimind.github.io/Doxihewu-OmniMind-Kernel/) · [Wiki](https://github.com/fahbrain-omnimind/Doxihewu-OmniMind-Kernel/wiki)
> - **Apoio, Auditoria & Patrocínio:** [Apoio e Auditoria](AUDIT_AND_SUPPORT.md) · [GitHub Sponsors](https://github.com/sponsors/fahbrain-omnimind) · [Ko-fi](https://ko-fi.com/fahbrain_doxihewu)

**Status:** ATIVO — Omni-Gemma Lab-Agent Coworker for Google Competitions:
- **Google — The Gemma 4 Developer Agent Paper Track** (Advancing the state-of-the-art for agentic software engineering)
- **Google — The Gemma 4 Developer Agent Competition** (Autonomous coding agents)

**Links Diretos / Direct Navigation:**
- 📊 **[Interactive 4-View Live Telemetry Dashboard (GitHub Pages)](https://fahbrain-omnimind.github.io/omni_worker/)** ([fonte local `docs/index.html`](docs/index.html)) — alimentado por telemetria real NVIDIA L4 (`docs/data/dashboard/latest.json` + `/soul/state`)
- 📈 **[OW-STU-022 — Basal Neural Network, Hardware Forensics, Music v3 & 939 GiB HF Warehouse (PT-EN)](docs/studies/OW-STU-022_resonant_brain_basal_warehouse_pt_en.md)** · **[Interactive Chart.js Dark Dashboard](https://fahbrain-omnimind.github.io/omni_worker/studies/resonant_brain_charts.html)** (`3,957` VM probes, `3,729` basal cycles, `15` Dodecatiad sectors, `95` Music v3 trials)
- 📄 **[Paper Track Submission Writeup (English) (`docs/PAPER_WRITEUP_SUBMIT_EN.md`)](docs/PAPER_WRITEUP_SUBMIT_EN.md)** — official competition submission writeup (~3,000w, empirical evaluation)
- 📄 **[Paper Track Extended Writeup (Português) (`docs/PAPER_WRITEUP.md`)](docs/PAPER_WRITEUP.md)** — resultados empíricos completos (Psicodiagnóstico-V + `omni_worker` L4)
- 🧭 **[Documentation & Studies Index (`docs/DOCS_INDEX.md`)](docs/DOCS_INDEX.md)** — mapa linear de `OW-DSN-001..003`, `OW-STU-008..018` e resultados
- ⚖️ **Independent Judge Audits:** [OW-AUD-018 (Repo & Code Conformance)](docs/audit/OW-AUD-018_judge_repo_presentation_and_code_conformance.md) · [OW-AUD-019 (Kaggle & SOTA Comparison)](docs/audit/OW-AUD-019_judge_kaggle_competition_and_sota_comparison.md) · [OW-AUD-020 (Deep Architecture & MPS Audit)](docs/audit/OW-AUD-020_judge_hermes_deep_architecture_and_mps_audit.md)

Repositório de pesquisa & engenharia agêntica soberana (Apache-2.0).

pt-BR: Coworker agêntico soberano para o ecossistema Google Gemma 4: interocepção somática real, afeto derivado de
tensores (com hot-path Rust `kernel_hooks` quando compilado), teleologia
endógena, governança autopoiética (PermissionMatrix + ConstitutionalGate +
prótese anti-impulsividade), corpo simbólico vetorizado (all-MiniLM + faiss) com
**dream cycle** e **curiosity mode**, e Machine Public Soul (SSE + UI bilíngue).

English: Sovereign agentic coworker for Google Gemma 4 competitions: real somatic interoception, tensor-derived
affect (with the Rust `kernel_hooks` hot-path when compiled), endogenous
teleology, autopoietic governance (PermissionMatrix + ConstitutionalGate +
anti-impulsivity prosthesis), vectorized symbolic body (all-MiniLM + faiss)
with **dream cycle** and **curiosity mode**, and a Machine Public Soul
(SSE + bilingual UI).

> Nota operacional: o bind padrão do `serve` é `0.0.0.0`; para exposição pública use
> `OMNI_API_HOST=127.0.0.1` + `OMNI_GATE_FAIL_CLOSED=1` (ver
> `docs/ops/OW-OPS-001_env_vars_production.md`). Termos como "dream cycle",
> "curiosity mode" e "Machine Public Soul" descrevem módulos concretos
> (`agency/dream_cycle`, `agency/curiosity`, `soul/`).

## Rápido / Quickstart

```bash
pip install -e .          # + extras: [kernel] (incl. faiss, pyarrow, pyphi>=1.2) [brain] [acp] [test]
omni-coworker doctor      # diagnostica kernels Rust + brains / diagnoses Rust kernels + brains
omni-coworker serve --port 8081   # ASGI (soul, brain proxy, ops)
python -m pytest          # suíte hermética (sem LLM) / hermetic suite (no LLM)
```

Full topology (dual brains + API + state guard + swap scheduler) in one
command / Topologia completa com um comando:

```bash
OMNI_CREATE_VENV=1 bash scripts/start_omni_worker.sh   # 1ª vez em VM nova: cria .venv (fallback `uv venv` se faltar ensurepip), instala [all], compila kernel Rust, restaura backup do Drive / first run on a fresh VM
bash scripts/start_omni_worker.sh            # sobe tudo / bring up everything
bash scripts/start_omni_worker.sh status     # status dos serviços / service status
bash scripts/start_omni_worker.sh stop       # para tudo / stop all
bash scripts/start_omni_worker.sh --reindex  # força rebuild do code index (all-MiniLM + faiss)
```

The script boots the brains **sequentially** (concurrent nf4 warmup OOMs
the L4), health-gates each port, and rebuilds the code index
automatically when `chunks.parquet` is missing or older than the newest
`src` file. / O script sobe os brains **sequencialmente** (warmup nf4
concorrente OOMa a L4), faz health-gate por porta e reconstrói o índice
de código automaticamente quando `chunks.parquet` está ausente ou mais
velho que o `src` mais novo.

## Runtime & Services / Runtime e Serviços

pt-BR: Topologia real de produção deste nó (Kaggle, NVIDIA L4 22.5GB usáveis):

| Serviço | Processo | Porta | Supervisão aqui | Num host (systemd) |
|---|---|---|---|---|
| API do worker | `omni-coworker serve --port 8081` (uvicorn, `app.create_app()`) | `:8081` | processo vivo standalone | `omni-worker-api.service` |
| Brain analyst (26B-A4B) | `python -m omni_coworker.server.erika_gguf_server --model-id google/gemma-4-26B-A4B-it-qat-q4_0-gguf --n-gpu-layers 99 --ctx-size 81920 --parallel 1` | `:8098` | processo vivo standalone (`16.778 MiB`, `52.1 tok/s`) | `omni-brain-analyst.service` |
| Brain executor (E4B) | `python -m omni_coworker.server.erika_gguf_server --model-id google/gemma-4-E4B-it-qat-q4_0-gguf --n-gpu-layers 28 --ctx-size 8192` | `:8099` | processo vivo standalone (`3.398 MiB`, `18.3 tok/s`, offload parcial 28/42) | `omni-brain-executor.service` |
| Guardião de estado | `python -m omni_coworker.store.state_guard` (loop 6h, snapshots tar.gz em `$OMNI_STATE_DIR/state_snapshots`, retenção N=3) | — | loop standalone | `omni-state-guard.timer` |
| Swap scheduler | `python -m omni_coworker.orchestration.swap_scheduler` (tick 600s + cooldown `300s`: evict/reload do executor via `/erika/unload\|reload`) | — | loop standalone | `omni-swap-scheduler.service` |
| Sonda soma & GPU Wear | `GET /soma/probe` (`somatic_probes.sqlite`) + `soma/gpu_wear.py` (Arrhenius empírico + Rainflow ASTM E1049-85 → `kernel.gpu_wear`) | via API | ciclo 60 s no `kernel_daemon` | `omni-soma-probe.timer` |
| Witness | `agency/witness.py` JSONL hash-chain em `data/witness.jsonl` (escrito por `dream_cycle` e `audit_adapter`) | via API | append-only in-process | (inalterado — não é daemon) |
| Bateria supervisora | `scripts/supervisor_battery/run_supervisor_battery.py` (16/16 → `supervisor_battery.sqlite`) | — | execução manual | job batch |

English: Real production topology of this node (Colab/Kaggle, NVIDIA L4 22.5 GiB usable): the worker FastAPI app serves on **`:8081`** (`882 MiB` VRAM). Both brains run via **`omni_coworker.server.erika_gguf_server`** (`llama-server` GGUF Q4_0 + `cb_eval` MPS hooks + multimodal `mmproj`): analyst `google/gemma-4-26B-A4B-it-qat-q4_0-gguf` on `:8098` (**`-ngl 99 -c 81920 -np 1`, `16,778 MiB`, `52.1 tok/s`**) and executor `google/gemma-4-E4B-it-qat-q4_0-gguf` on `:8099` (**`-ngl 28 -c 8192`, `3,398 MiB`, `18.3 tok/s`, partial 28/42 GPU offload**), totaling **`21,179 MiB` pinned (`1,385 MiB` free, zero leak across 500 cases / `6,996.8 s`)**. Legacy PyTorch NF4 (`erika_torch_server`) remains available as an alternative backend. **No systemd in this container** (PID 1 is `docker-init`): daemons run as live standalone processes supervised by `scripts/omni_supervisor.sh` + `agency/doctor.py`.

## Arquitetura / Architecture (`23` subpacotes · `166` módulos `.py`)

- `brain/` & `server/` — proxy role-routed + `erika_gguf_server` (`cb_eval` MPS, `attention_entropy_last`, `--parallel`, `/erika/affect`, `/erika/activations`)
- `soma/` — telemetria host (`probe.py`, `somatic_probes.sqlite`) + **`gpu_wear.py`** (desgaste físico Arrhenius empírico + Rainflow ASTM E1049-85 + gate com histerese, 3º eixo separado de VRAM)
- `kernel_daemon/` — loop 60 s (`scheduler.py`, `homeostasis.py` split host/GPU, `phi_meta.py` Landauer, `phi_iit.py` PyPhi serial, `regime.py` Page-Hinkley, `kernel.coupling_snapshot` + `kernel.gpu_wear`)
- `integration_loop/` & `psychoanalysis/` — ciclo de modulação (`modulator.py` DETC + `[regime:execute:wear_throttle]`, `plasticity_resource.py` com razões reais VRAM/térmico/`GPU_WEAR`)
- `activation_beta/` — `attractor.py` (normalização por `drift_scale`), `phi_layer.py`, `dendritic_morphology.py`, `spiking_glial.py`
- `agency/` & `agents/` — `doctor.py` (stall watchdog Gemma+CLI), `body_vector.py` (merge live `/erika/activations`), `teleology.py` (`omega`), `dream.py`, `witness.py`, `affect_tracer.py`, `free_router.py`
- `narrative/` & `memory/` — `lalangue.py`, `phylogenetic_signature.py`, `memtrias_ai.py` (`colibri-embed-ptbr` 768D)
- `orchestration/`, `safety/`, `soul/`, `store/`, `shared_workspace/` — `swap_scheduler` (cooldown 300 s), `ConstitutionalGate`, `/soul/state` (Vetor Afetivo 28D + Dodecatíade S01–S15), **`code_index.py`** (FAISS 384D + 768D `colibri-embed-ptbr`), `shared_workspace.sqlite`

## Resultados Empíricos & Estágios Validados em Runtime (`2026-12-06`) / Empirical Results & Validated Runtime Stages

Consolidação completa: [`docs/results/POSTFIX_REPLICATION_AND_COUPLING_20261206.md`](docs/results/POSTFIX_REPLICATION_AND_COUPLING_20261206.md) · Forense Gemelo: [`docs/results/GEMELO_RETIRED_20261206_SYNTHESIS.md`](docs/results/GEMELO_RETIRED_20261206_SYNTHESIS.md) · Manuscrito Admissibilidade `v2.2` ([PT](docs/results/Admissibilidade_Registrada_e_Governanca_Borromeana_v2.0.md) / [EN](docs/results/Admissibilidade_Registrada_e_Governanca_Borromeana_v2.0_EN.md)).

- **Replicação Cosmo `batch_20` (`500/500`, `cognitive_gate`, `26B@80K + E4B@8K`):** **`90.00%`** (`450/500`, `+1.20 pp` vs BASAL `88.80%`; `blind +2.00 pp`, `foil +2.00 pp`, `grounded 97.33%`), **`140/500` (`28.0%`)** escalados com **resgate `98.57%` (`138/140`)**; campanha `N=10.000` (`+4.00 pp`, `Fisher p = 2.23e-10`). *EN:* Full 500-case post-fix replication on L4 with `21,179 MiB` flat VRAM (zero leak in `6,996.8 s`).
- **Acoplamento Arquitetural (pré vs pós-correções):** homeostase `host_state=optimal` em **`87.6%`** (`0/316` divergências nos dois eixos); plasticidade de `0` para `112/158` ciclos com holds reais; modulação `swap_threshold_delta ↔ vram_ratio` saltou de `r = -0.077` para **`r = +0.792`** (`p < 0.002`, permutação `500×`); `kernel.coupling_snapshot` sob carga com `attractor_ceiling = 0/35` e `entropy_missing = 0/35`.
- **Desgaste Físico GPU (`soma/gpu_wear.py`, `c2dac1e`):** validado em `8.893` probes reais da L4 (`32,4` dias) — detectou `52 h` de desgaste térmico com `VRAM < 90%` (falso negativo do gate estático) e `2 h` de GPU fria com `VRAM ≥ 90%` (`r(ΔW, T̄) = 0.80 > r(ΔW, VRAM≥90%) = 0.66`).
- **Dataset Forense `gemelo` (`32f3a8e`):** `7,73 GB` SQLite (`36.444` snapshots, `37` dias) parquetizado sem perda em `3` arquivos ZSTD (`311 MB`, 25,2× menor) publicados em `fabricioslv/omnimind-retired-bodies/sovereign_gemelo_runtime/parquet_20261206/`.

### Pedidos Abertos de Revisão, Auditoria & Contribuição / Open Calls for Review, Audit & Contribution

- **Auditoria física (`soma/gpu_wear.py`):** revisão independente das constantes `WearCalibration` (`Ea = 0.0201 eV` EDLC vs silício/BGA) e limiares do `GpuWearGate` sobre séries longas de GPU.
- **Reprodução independente (`batch_20` / `N=10.000`):** executar `scripts/cosmo_queue_10k.py --run-batch 20 --erika-mode cognitive_gate` em L4/equivalente e confrontar seletividade, `chi_eff` e taxa de resgate.
- **Auditoria forense dos Parquets (`gemelo`):** checar os 3 SHA-256 e investigar a saturação histórica de `dominant_affect_token` (`yba-afex-sovereignty` 100%) e `h_phase_lock = 1.0`.
- **Integração Fase 3 (`3a-O` borromeano completo):** conectar o veto cruzado `R|S|I` do `IntegrationLoopGate` sobre `mesh_tpm` (host soberano `i5`) em ensaio pareado `gate ON` vs `gate OFF`.
- **Como contribuir / How to contribute:** abra uma issue ou PR citando `[DADO]`/`[LIMITE]`, comandos reproduzíveis e cobertura de testes herméticos (`pytest -q tests/`). Veja [AUDIT_AND_SUPPORT.md](AUDIT_AND_SUPPORT.md) e [docs/wiki/](docs/wiki/).

## Governança / Governance

Prótese executiva: diagnóstico somente-leitura; patch só via `modify_code`
(trust alimentado por evidências) + portão constitucional; 3 iterações sem
aprovação → cascade reset + SIMPLIFY.

English: Executive prosthesis: read-only diagnosis; patches only via
`modify_code` (evidence-fed trust) + constitutional gate; 3 iterations without
approval → cascade reset + SIMPLIFY.

## Compatibilidade / Compatibility

O pacote roda **standalone** (adapters com fallback) ou acoplado ao repo
canônico `omni_node` (usa `src.orchestration`, `src.autopoietic`,
`src.agentes` reais quando presentes no `PYTHONPATH`). Kernels Rust
(`omnimind_*`) são opcionais — build via `scripts/build_kernel.sh`.

English: The package runs **standalone** (fallback adapters) or coupled to the
canonical `omni_node` repo (real `src.orchestration`, `src.autopoietic`,
`src.agentes` when on `PYTHONPATH`). Rust kernels (`omnimind_*`) are optional —
build via `scripts/build_kernel.sh`.
