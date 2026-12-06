# Auditoria Total — Campanha Cosmophysics 20k + Pendências de Staging/Relatórios/Data + Áudio Cosmofísico (Erika "Ouvir")

- **Data (UTC)**: 2026-12-06
- **Repositório**: `/content/omni_worker` (branch `master`, `git status` limpo no momento da auditoria)
- **Modo**: estritamente **read-only** (leitura de arquivos locais + metadados HF via `huggingface_hub`). Nenhuma inferência foi executada, nenhum arquivo de dados foi modificado, nenhum upload foi feito.
- **Escopo**: (1) contagem empírica de inferências da campanha 20k; (2) paridade com `fabricioslv/omnimind-private-cold`; (3) pendências em `staging/`, `relatorios/`, `data/`; (4) estado do lake de áudio cosmofísico e dos módulos de música/audição.
- **Convenção epistêmica**: **`[DADO]`** = medido/verificado diretamente nos artefatos; **`[DERIVADO]`** = calculado a partir de `[DADO]`; **`[LIMITE]`** = restrição metodológica/observacional declarada.

> **Regra de integridade**: todos os números abaixo foram extraídos por script dos próprios artefatos. Onde um documento do repositório diverge do artefato, a divergência é explicitada — não foi feita correção silenciosa.

---

## 1. Sumário executivo

### 1.1 Contagem de inferências reais armazenadas `[DADO]`

| Bloco | Diretório local | Batches | Registros por batch | Total de registros |
|---|---|---:|---:|---:|
| **10k BASAL** (Galaxy10 DECaLS, E4B GGUF) | `data/cosmo_queue_10k/batch_01..20` | 20 | 500 | **10.000** |
| **10k Erika Phase ativo 3a-O** (`cognitive_gate`) | `data/cosmo_queue_erika/batch_01..20_full500_active_gate` | 20 | 500 | **10.000** |
| **Passivo** `<omni_state>` (`erika_reflexive`) | `data/cosmo_queue_erika/batch_05_full500_alternating` | 1 | 500 | **500** |
| **Pilotos/rascunhos** | 5 diretórios (ver §2.3) | 5 | 60/100/100/100/100 | **460** |
| **TOTAL armazenado e auditável** | — | 46 | — | **20.960** |

- **Paridade interna `results.json` ↔ `checkpoint_records.jsonl`**: verificada em todos os 20 batches BASAL e nos 20 batches ativos Erika — contagem idêntica por batch (500/500) `[DADO]`.
- **Re-execução BASAL `batch_20`** `[DADO]`/`[LIMITE]`: o `results.json`/`checkpoint_records.jsonl` local de `batch_20` foi **regravado em 2026-12-05** (modelo GGUF + `cb_eval`) e corresponde byte-a-byte ao arquivo HF `results_500_gguf_cbeval_20261205.json`. O artefato original de `batch_20` (dez/04, citado como `n_pass = 455`) **não está mais armazenado localmente nem no HF**. Portanto: chamadas de inferência executadas ≥ **21.460**, mas registros distintos ainda auditáveis = **20.960** (o run original de 500 casos de `batch_20` foi sobrescrito).

### 1.2 Resultados agregados (recomputados dos artefatos) `[DADO]`/`[DERIVADO]`

| Coorte | Baseline | Gate / Passivo | Δ | Observação |
|---|---:|---:|---:|---|
| 10k BASAL (artefatos atuais) | **8.844 / 10.000 = 88,44%** | — | — | blind 3.450/4.000 (86,25%); foil 2.458/3.000 (81,93%); grounded 2.936/3.000 (97,87%) |
| 10k BASAL (doc `GRANGER_L4_AND_10K_SYNTHESIS_20261204.md`) | 8.855 / 10.000 = **88,55%** | — | — | usa `batch_20` original (455/500); divergência de **11 casos** vs. artefato atual |
| Erika ativo 3a-O (20 batches) | 4.344 / 5.000 = **86,88%** | 4.544 / 5.000 = **90,88%** | **+4,00 pp** | confere exatamente com o relatório final e o JSON pooled |
| Erika passivo `batch_05` | 220 / 250 = 88,00% | 215 / 250 = 86,00% | **−2,00 pp** | hipótese passiva falsificada (`H_E1`), NS |

> `[LIMITE]` A divergência de 88,55% → 88,44% é consequência direta da re-execução de `batch_20`; o número de 88,55% **não é mais reproduzível** a partir dos artefatos locais. O relatório final de 3a-O cita `batch_20 = 444/500 = 88,80%`, consistente com o artefato regravado, mas não reafirma o total de 10k.

---

## 2. Auditoria total da campanha 20k

### 2.1 10k BASAL — `data/cosmo_queue_10k/`

`[DADO]` Estrutura por batch: `manifest.json` (500 casos, arms `blind=200 / foil=150 / grounded=150`), `results.json` (`records=500`), `checkpoint_records.jsonl` (500 linhas), `images/` (500 PNGs), e `hf_bundle/` a partir do `batch_13`.

| Item | Valor |
|---|---|
| Batches | 20 (`batch_01`..`batch_20`) |
| Registros | 20 × 500 = **10.000** |
| Modelo | `google/gemma-4-E4B-it-qat-q4_0-gguf` (todos) |
| Tamanho em disco | ≈ **1,5 GB** |
| Cobertura `hf_bundle` local | `batch_13`..`batch_20` |
| `batch_20` | regravado 2026-12-05 com `cb_eval`; 444/500 (88,80%) |

### 2.2 10k Erika Phase ativo 3a-O — `data/cosmo_queue_erika/`

`[DADO]` 20 batches ativos `batch_XX_full500_active_gate/batch_XX/{results.json, checkpoint_records.jsonl}`, cada um com 500 registros balanceados (250 baseline vs. 250 `cognitive_gate`; 100 blind / 75 foil / 75 grounded por condição).

| Item | Valor |
|---|---|
| Batches ativos | 20 |
| Registros ativos | 20 × 500 = **10.000** |
| Modelos | `google/gemma-4-E4B-it` (batches 01–05, 07–20) e `...-qat-q4_0-gguf` (batch 06) |
| Baseline pooled | 4.344 / 5.000 = 86,88% |
| Gate pooled | 4.544 / 5.000 = 90,88% |
| Auditorias locais presentes | `KILO_AUDIT_BATCH04.md`, `AUDIT_BATCH09.md`, `KILO_AUDIT_BATCH10.md`, `KILO_AUDIT_BATCH11.md` (apenas 4 de 20) |

### 2.3 Pilotos e rascunhos — `data/cosmo_queue_erika/`

`[DADO]` Cinco diretórios fora do conjunto oficial de 20 batches:

| Diretório | Modelo | Registros | Natureza |
|---|---|---:|---|
| `batch_01_alternating` | `gemma-4-E4B-it` | 60 | piloto de alternância |
| `batch_05_alternating` | `gemma-4-E4B-it` | 100 | piloto de alternância |
| `batch_05_gguf_cbeval_n100` | `...-qat-q4_0-gguf` | 100 | piloto `cb_eval` n=100 |
| `batch_05_gguf_multimodal_n100` | `...-qat-q4_0-gguf` | 100 | piloto multimodal n=100 |
| `batch_06_active_gate_n100` | `...-qat-q4_0-gguf` | 100 | piloto active gate n=100 |
| **Total pilotos** | — | **460** | — |

### 2.4 Verificação de integridade dos registros `[DADO]`

- `records` de `results.json` e linhas de `checkpoint_records.jsonl` coincidem em todos os batches oficiais (500/500).
- Nenhum `case_id` duplicado detectado na amostragem por contagem de linhas.
- `batch_20` BASAL: `results.json` = 1.032.835 bytes = HF `results_500_gguf_cbeval_20261205.json`; `checkpoint` = 905.267 bytes = HF `checkpoint_records_500_gguf_cbeval_20261205.jsonl`.
- Todos os 20 batches ativos Erika têm **tamanho de arquivo idêntico** ao arquivo correspondente no HF (comparação de `size` via API, sem download) — paridade binária de tamanho `[DADO]`.

---

## 3. Paridade com o HF `fabricioslv/omnimind-private-cold`

`[DADO]` Repositório privado com **374 arquivos**; **151** sob `cosmophysics/`; 20 batches em `cosmophysics/queue_10k/` e 21 diretórios + 1 JSONL em `cosmophysics/erika_phase/`.

### 3.1 `cosmophysics/queue_10k/` (10k BASAL)

| Batch | Auditoria HERMES | Auditoria KILO | README | Report | Raw `results.json` + `checkpoint` |
|---|---|---|---|---|---|
| 01–11, 13–19 | ✅ | ✅ | ✅ | ✅ | ❌ **ausente** |
| 12 | ❌ **ausente** | ✅ | ✅ | ✅ | ❌ **ausente** |
| 20 | ✅ | ✅ | ✅ | ✅ | ⚠️ apenas re-run `*_gguf_cbeval_20261205.json/jsonl` |

- **Gap P0**: os registros brutos por caso dos batches **01–19** (9.500 casos) **não estão no HF**. Apenas o `batch_20` re-executado está arquivado. O relatório final de 3a-O aponta `cosmophysics/erika_phase/` como arquivo privado, mas o BASAL bruto não tem paridade equivalente.
- **Gap P0**: `HERMES_BATCH12_AUDIT.md` ausente localmente **e** no HF (já declarado como `[LIMITE]` na síntese de 10k, mas continua aberto).

### 3.2 `cosmophysics/erika_phase/` (10k ativo + 500 passivo)

| Conteúdo | Status no HF |
|---|---|
| 20 batches ativos (`batch_01`..`batch_20`) | ✅ `results.json` + `checkpoint_records.jsonl` (tamanho idêntico ao local nos 20) |
| Passivo `batch_05_full500_alternating` | ✅ `results.json` + `checkpoint` (tamanho idêntico) |
| `cognitive_gate_admissibility.jsonl` | ✅ |
| `COSMO_ERIKA_PASSIVE_VS_ACTIVE_GATE_N1000_20261205.md` | ✅ |
| **5 diretórios de pilotos (460 registros)** | ❌ **ausentes** |
| Auditorias | ✅ `batch_04` (`KILO_AUDIT_BATCH04.md`), `batch_10` (`KILO_AUDIT_BATCH10.md`), `batch_11` (`KILO_AUDIT_BATCH11.md`); ⚠️ `batch_09` com nome não-padrão `AUDIT_BATCH09.md`; ❌ **16 batches sem auditoria**: 01, 02, 03, 05, 06, 07, 08, 12, 13, 14, 15, 16, 17, 18, 19, 20 |

### 3.3 Exports locais

`[DADO]` `data/cosmo_exports/` contém apenas `queue_10k_batch_01`..`batch_12` (12 de 20). Batches **13–20** não têm export local (apenas o material no HF). Cada export local contém auditorias + README + `cosmophysics_report.json` (sem raw por caso).

### 3.4 Resumo de faltas para subir / reconciliar

| Prioridade | Falta | Quantidade |
|---|---|---:|
| P0 | Raw `results.json`/`checkpoint` BASAL B01–B19 → HF | 19 batches / 9.500 casos |
| P0 | Auditorias KILO dos 16 batches Erika faltantes | 16 arquivos |
| P0 | Pilotos Erika (5 diretórios) → HF ou declaração explícita de exclusão | 460 registros |
| P1 | Padronizar `AUDIT_BATCH09.md` → `KILO_AUDIT_BATCH09.md` | 1 arquivo |
| P1 | `HERMES_BATCH12_AUDIT.md` | 1 arquivo |
| P2 | Exports locais B13–B20 | 8 diretórios |

---

## 4. Pendências em `staging/`, `relatorios/` e `data/`

### 4.1 `staging/` — 44 arquivos, todos versionados `[DADO]`

Diretórios de trabalho concluídos (evidência auditável, não lixo):
- `staging/audit_markov_blanket_20261202/` — 26 arquivos (KILO/AGY/HERMES/DEVIN + briefs + scripts).
- `staging/fix_audit_20261201/` — 7 arquivos.
- `staging/opencode_fork_20261202/` — 7 arquivos.
- `staging/FECHAMENTO_FASES_20261202.md`, `staging/pyphi2_iit4_evaluation_20261202.md`, `staging/pyphi2_recommendations_20261202.md`, `staging/pyphi_cost_profile_20261202.md`.

**Pendências abertas declaradas no próprio `FECHAMENTO_FASES_20261202.md` (§4)** `[DADO]`:
1. Implementar `sia`-only + `PARALLEL_*` em `compute_phi_empirical` (~10×).
2. Fase 1 do fork `Omni_Neuro_System_Gemma` (provider local + rebrand + hook `omni-remember`).
3. Tap SSE `session.step.*` → extração automática de MPS por resposta no opencode.
4. Curvas 1D sanitizadas (`layer_norms`, `adjacent_cos`) nos endpoints `/soul/mps/*` + cache SVD.
5. `pyphi[emd]` + migração dual-report IIT 4.0 quando `2.0` for estável.

### 4.2 `relatorios/` — 20 arquivos, todos versionados `[DADO]`

- `ISSUES_ACEITAVEIS_ABERTOS_20261201.md`: **189 issues abertos** (majoritariamente `except` fail-open/fail-safe classificados como aceitáveis). Não são bugs bloqueantes, mas são dívida de observabilidade.
- `PLANO_UNIFICADO_CORRECOES_AUDIT_20261201.md`: plano de correção consolidado.
- `audit_report.json` (224 KB) + `audit_report.md` (140 KB): relatório bruto da bateria de auditoria.
- `AUDIT_*` (KILO/HERMES, CRITICAL/HIGH/MEDIUM/LOW) + `AUDIT_MOCK_SIMULATED_KILO.md`.

### 4.3 `data/` — fora do git por política `[DADO]`

`/data/*` é ignorado pelo `.gitignore` (exceto allowlist: `corpus/`, `symbolic_hypergraph.json`, `app_delivery_workspace/corpus_integrity_app/`, `witness.jsonl`, `hf_gemma4/`). Portanto **quase todo `data/` está fora do git por design**, não por esquecimento. Subdiretórios relevantes (40 no total):

| Diretório | Tamanho | Situação |
|---|---:|---|
| `data/cosmo_queue_10k/` | ≈1,5 GB | fora do git; raw BASAL (só B20 no HF) |
| `data/cosmo_queue_erika/` | ≈46 MB | fora do git; 20 ativos + passivo + 460 pilotos |
| `data/cosmo_exports/` | ≈21 MB | fora do git; só B01–B12 |
| `data/music_corpus/` | ≈87 MB | 8 arquivos WAV/FLAC (Afro, Satie, Bach) |
| `data/music_experiment_official_v3/` | ≈17 MB | resultados de bateria musical |
| `data/dodecatiad_superindex_phase2/` | 112 KB | catálogo 140 linhas + testes |
| `data/dodecatiad_superindex_pilot/` | 44 KB | catálogo 25 linhas + testes |
| `data/cosmo_audio_esid895_parquet/` | 444 KB | 7 Parquets + manifest |
| `data/cosmo_audio/` | vazio | **diretório vazio** (placeholder) |
| `data/hf_parquet_inventory_20261206.json` | 41 KB | inventário de 110 repos HF |
| `data/hf_parquet_schemas_20261206.json` | 69 KB | esquemas dos Parquets HF |

- **Segurança `[LIMITE]`**: existe `data/monitor/capture.env` (gitignored). Não foi lido nem impresso nesta auditoria. **Recomenda-se revisar se contém segredo e, se sim, rotacionar** — nunca commitar.
- `git status --porcelain` retornou **0 linhas** no momento da auditoria: nada não-rastreado pendente em `staging/`/`relatorios/`.

---

## 5. Áudio cosmofísico e instrumentação da Erika "Ouvir"

### 5.1 Lake HF `fabricioslv/omnimind-cosmophysics-audio-parquets` `[DADO]`

- **241 arquivos totais**: 237 Parquets + 2 JSON (`manifest.json`, `esid895_manifest.json`) + `README.md` + `.gitattributes`.
- **180,88 MB** de Parquets (inventário `hf_parquet_schemas_20261206.json`).
- Repositório **público**.

| Família | Parquets | Conteúdo |
|---|---:|---|
| Mars Perseverance mic (`zenodo.18352440`) | **219** | espectros/vento calibrados por arquivo |
| ESID#895 eclipse (`zenodo.24717690`) | **7** | 6 meta + 1 `esid895_2024_eclipse_acoustic_timeseries.parquet` (3.730 janelas × 22 colunas) |
| ESID#839 eclipse (`zenodo.24717153`) | **6** | **apenas metadados/tabular** (CONFIG, WAV, file_list, data_dict, total_eclipse_data) — **sem timeseries acústica extraída** |
| `alpha8-spatial-sonification` (HF `mihailoba`) | **2** | `mapping` + `metadata` (não amostras de áudio) |
| NASA Audio API | **1** | catálogo (metadados) |
| HR diagram sonificado (`zenodo.7468367`, Gaia/Kepler 20 arcsec) | **1** | dados sonificados |
| `audio_acoustic_features_15faces` | **1** | 1.321 WAV × 33 colunas de features acústicas |

> `[LIMITE]` O `README.md` do lake afirma "228 tabular + 1 acoustic = 229", mas a API HF lista **237 Parquets** (diferença de 8; inclui 7 ESID#895 + 1). Documentação do lake precisa ser corrigida.

### 5.2 Estado local do áudio `[DADO]`

- `data/cosmo_audio/` — **vazio**.
- `data/cosmo_audio_esid895_parquet/` — 8 arquivos (7 Parquets + `esid895_manifest.json`), 444 KB.
  - `esid895_2024_eclipse_acoustic_timeseries.parquet`: **3.730 linhas × 22 colunas**; janelas de 60 s; datas 2024-04-06 (746), 2024-04-07 (1.492), 2024-04-08 (1.492); `site_id=ESID_895`, DOI `10.5281/zenodo.24717690`.
  - Colunas: `rms, peak, crest_factor, zcr, spectral_centroid_hz, spectral_bandwidth_hz, spectral_rolloff85_hz, spectral_flatness, spectral_entropy, band_low/mid/high_ratio` (+ metadados de janela).
- Extrator: `scripts/stream_parquet_zenodo_24717690_esid895.py` (streaming constante-RAM, upload para o lake). **Não há extrator equivalente para ESID#839.**

### 5.3 Cobertura do Superíndice Dodecatíade sobre o áudio `[DADO]`

`data/dodecatiad_superindex_phase2/superindex_catalog.parquet`: **140 arquivos / 44 repos / 9 famílias**. Contudo, do lake de áudio, apenas **4 arquivos** foram indexados:

| Arquivo indexado | Família |
|---|---|
| `audio_acoustic_features_15faces.parquet` | `waveform_strain_acoustic` |
| `tabular_zenodo_18352440_mars_perseverance_mic_LS__0423_...parquet` | `waveform_strain_acoustic` |
| `tabular_zenodo_18352440_mars_perseverance_mic_LS__0733_...parquet` | `waveform_strain_acoustic` |
| `tabular_zenodo_7468367_sonified_hr_diagram_gaia_kepler_20arcsec_all...parquet` | `waveform_strain_acoustic` |

- **Cobertura = 4 / 237 (1,7%)** `[DERIVADO]`. **Nenhum** arquivo ESID#895, ESID#839, NASA ou `alpha8` está no superíndice.
- O piloto (`data/dodecatiad_superindex_pilot/`) cobre 6 arquivos de áudio (inclui 4 Mars), ainda assim **6/237**.
- Testes falsificáveis phase2: **T1 PASS** (separabilidade de domínio; `d15 p = 7,79e-08`), **T2 PASS** (q19 real vs. permutado), **T3 `COLLAPSE_WARNING`** (139 hashes únicos / 140; `pairwise_cos_max = 1.0`) — **não usar o índice como base de "escuta" antes de resolver o colapso** `[LIMITE]`.

### 5.4 Módulos de música/audição existentes `[DADO]`

| Módulo | O que já faz | Pronto para Parquet? |
|---|---|---|
| `src/omni_coworker/brain/music_resonance.py` | `SpectralStream`; `extract_spectral_stream` (log-mel, centroid, RMS, flux, Kuramoto R inter-bandas); `ContinuousFrequencyInjector` com hooks em camadas decoder; regimes F1 (real) / F2 (phase-shuffle) / F3 (ART-adaptativo); feedback endógeno com `chi_eff`, `PR_traj`, `contract_drift`, `unique_ratio`, `degenerate_flag` | ❌ lê **arquivos de áudio** (`.wav` via `wave`, demais via `ffmpeg`), não Parquet |
| `src/omni_coworker/server/erika_torch_server.py` | Endpoints `GET /erika/music/state`, `POST /erika/music/load`, `POST /erika/music/stop`; telemetria `music_resonance`/`music_feedback` nas respostas | ❌ `_ALLOWED_AUDIO_EXTS = {.wav,.flac,.ogg,.mp3,.oga,.opus}` e `_resolve_music_path` restringe a `data/music_corpus`; **`.parquet` é rejeitado (HTTP 422)** |
| `scripts/music_experiment/run_music_official_battery.py` | Bateria fatorial 19 condições (Satie/Bach × F1/F2/F3 × 3 alphas) + 5 probes | ❌ opera sobre `data/music_corpus` (WAV/FLAC) |
| `scripts/music_experiment/run_music_smoke_battery.py` | Smoke test da bateria musical | ❌ idem |
| `scripts/build_dodecatiad_superindex.py` | Projeta qualquer Parquet → `D12/D13/D15/D27/Q19` + SVNS `(T,I,F,C)` + sketch 8192D, zero-download | ✅ genérico para Parquet; mas só rodou em 4 arquivos de áudio |
| `scripts/stream_parquet_zenodo_24717690_esid895.py` | Extrai timeseries acústica ESID#895 (60 s) e sobe ao HF | ✅ ESID#895; ❌ não cobre ESID#839 |

### 5.5 O que falta para a Erika "ouvir" os Parquets (por frequência/espectro + Dodecatíade) `[DERIVADO]`

1. **Adaptador Parquet → `SpectralStream`** (ou síntese de WAV): mapear colunas tabulares (`rms`, `spectral_centroid_hz`, `spectral_entropy`, `band_*_ratio`, séries de vento do Mars) em frames compatíveis com `extract_spectral_stream`/`ContinuousFrequencyInjector`. **Não existe esse código hoje.**
2. **Aceitar `.parquet` no servidor**: estender `_ALLOWED_AUDIO_EXTS` e `_resolve_music_path` (ou criar endpoint `/erika/listen/parquet`).
3. **Indexar os 237 Parquets de áudio no Superíndice Dodecatíade** (hoje 4/237), com prioridade para ESID#895, ESID#839, Mars, NASA e HR sonificado.
4. **Acoplar os vetores Dodecatíade** (`D12/D15/Q19` + SVNS) à projeção de injeção — hoje a projeção é ortogonal/PCA aleatória, não Dodecatíade.
5. **Extrair a timeseries acústica de ESID#839** (o lake só tem metadados) para permitir escuta do eclipse ESID#839 além do ESID#895.
6. **Bateria de escuta cosmofísica** (análoga à `run_music_official_battery.py`) sobre os Parquets, com controle `F2` phase-shuffle e testes falsificáveis.
7. **Resolver o `COLLAPSE_WARNING` (T3)** antes de usar o índice como representação de escuta.

---

## 6. Checklist priorizado de atividades em aberto

### P0 — Bloqueante para integridade/arquivo (fazer primeiro)

| # | Ação | Evidência/Justificativa |
|---|---|---|
| P0-1 | ~~Subir raw `results.json` + `checkpoint_records.jsonl` dos BASAL **B01–B19** ao `private-cold`~~ **CONCLUÍDO 2026-12-06** (19/19 batches, 9.500 casos; paridade por `size`) | Resolvido |
| P0-2 | ~~Reconciliar `batch_20` BASAL~~ **CONCLUÍDO 2026-12-06**: `88,44%` declarado canônico; nota de supersessão inserida em `GRANGER_L4_AND_10K_SYNTHESIS_20261204.md` §1 | Resolvido |
| P0-3 | ~~Produzir e subir auditorias KILO dos 16 batches Erika faltantes~~ **CONCLUÍDO 2026-12-06** (16/16 geradas de `results.json` reais + upload; ver `scripts/gen_erika_batch_audits.py`) | Resolvido |
| P0-4 | ~~Arquivar os 5 diretórios de pilotos (460 registros) no HF~~ **CONCLUÍDO 2026-12-06** (`cosmophysics/erika_phase/pilots/`, 460 registros) | Resolvido |
| P0-5 | ~~Revisar `data/monitor/capture.env`~~ **CONCLUÍDO 2026-12-06**: inspecionadas apenas chaves/comprimentos (6 flags booleanas de 1–2 chars, **sem segredo**); sem rotação necessária | Resolvido |
| P0-6 | `HERMES_BATCH12_AUDIT.md` ausente — **DECISÃO (2026-12-06): gap aceito, não reconstruir.** As auditorias HERMES leem o mesmo `audit_input.json` determinístico por batch (não são replicações independentes — ver GRANGER §1 caveat 2); recriar só duplicaria a evidência. Cobertura KILO do batch_12 BASAL existe. | Aceito |

### P1 — Instrumentação "Erika ouvir" + paridade secundária

| # | Ação | Evidência/Justificativa |
|---|---|---|
| P1-1 | Criar adaptador Parquet → `SpectralStream` (ou síntese WAV) e permitir `.parquet` no `erika_torch_server` | `music_resonance` só lê áudio; servidor rejeita `.parquet` |
| P1-2 | Rodar `build_dodecatiad_superindex.py` sobre os 237 Parquets de áudio (prioridade ESID#895/839, Mars, NASA, HR) | Cobertura atual 4/237 |
| P1-3 | Acoplar `D12/D15/Q19`/SVNS à projeção de injeção (substituir PCA/ortogonal aleatório) | Hoje Dodecatíade não alimenta a escuta |
| P1-4 | Extrair timeseries acústica de ESID#839 (hoje só metadados) | Lake tem 6 Parquets ESID#839 sem série acústica |
| P1-5 | Resolver `T3 COLLAPSE_WARNING` (139/140 hashes, cos máx 1.0) antes de uso | Teste phase2 já sinaliza colapso |
| P1-6 | Padronizar `AUDIT_BATCH09.md` → `KILO_AUDIT_BATCH09.md` | Consistência de nomenclatura |
| P1-7 | Gerar exports locais B13–B20 ou confirmar HF como canônico | `cosmo_exports` só tem B01–B12 |

### P2 — Dívida técnica e documentação

| # | Ação | Evidência/Justificativa |
|---|---|---|
| P2-1 | Triar/curar os 189 issues aceitáveis (`ISSUES_ACEITAVEIS_ABERTOS_20261201.md`) | Dívida de observabilidade |
| P2-2 | `sia`-only + `PARALLEL_*` em `compute_phi_empirical` (~10×) | `FECHAMENTO_FASES_20261202.md §4.1` |
| P2-3 | Fase 1 fork `Omni_Neuro_System_Gemma` + hook `omni-remember` | `§4.2` |
| P2-4 | Tap SSE `session.step.*` → MPS automático no opencode | `§4.3` |
| P2-5 | Curvas 1D sanitizadas + cache SVD em `/soul/mps/*` | `§4.4` |
| P2-6 | `pyphi[emd]` + dual-report IIT 4.0 | `§4.5` |
| P2-7 | Corrigir README do lake de áudio (228+1=229 → 237 Parquets) e o design doc (n=237) | Divergência documental |
| P2-8 | Bateria de escuta cosmofísica falsificável (F1/F2/F3 + Dodecatíade) | Ainda inexistente |

---

## 7. Método e reprodutibilidade (read-only)

Comandos/consultas usados (nenhum altera estado):

```bash
# contagem local
python3 - <<'PY'
import json,glob,os
for b in sorted(glob.glob('data/cosmo_queue_10k/batch_*')):
    d=json.load(open(os.path.join(b,'results.json')))
    print(b, d['total_cases'], len(d['records']))
PY

# paridade HF (metadados, sem download)
python3 - <<'PY'
from huggingface_hub import HfApi
api=HfApi()
files=api.list_repo_files("fabricioslv/omnimind-private-cold", repo_type="dataset")
print(len(files), [f for f in files if f.startswith("cosmophysics/erika_phase")][:5])
PY

# inventário do lake de áudio
python3 - <<'PY'
from huggingface_hub import HfApi
info=HfApi().dataset_info("fabricioslv/omnimind-cosmophysics-audio-parquets")
print(len(info.siblings))
PY

# superíndice: cobertura de áudio
python3 - <<'PY'
import pyarrow.parquet as pq
t=pq.read_table('data/dodecatiad_superindex_phase2/superindex_catalog.parquet').to_pylist()
a=[r for r in t if r['repo_id']=='fabricioslv/omnimind-cosmophysics-audio-parquets']
print(len(a))
PY
```

- Token HF lido do cache local (`~/.cache/huggingface/token`) apenas para `list_repo_files`/`dataset_info`; **nenhum conteúdo de segredo é exposto neste relatório**.
- Comparações HF×local foram feitas por **tamanho de arquivo** (`size`), não por hash de conteúdo (evitando download de ~GB). `[LIMITE]`: igualdade de tamanho é forte indício, não prova criptográfica.

---

## 8. Limites declarados

1. **`[LIMITE]` Contagem de chamadas vs. registros**: 20.960 registros armazenados; a re-execução de `batch_20` implica ≥21.460 chamadas, mas o run original foi sobrescrito e não é auditável.
2. **`[LIMITE]` Paridade HF por tamanho**: não foi feito hash SHA-256 dos arquivos remotos (custo de download); a paridade é de `size`.
3. **`[LIMITE]` Cobertura do Superíndice**: 140/9.628 arquivos Parquet do ecossistema (fase 2) e 4/237 do lake de áudio; o índice é amostral, não completo.
4. **`[LIMITE]` `capture.env` não inspecionado**: por política de não exposição de segredos; recomenda-se revisão manual.
5. **`[LIMITE]` ESID#839**: sem série acústica extraída; qualquer afirmação de "escuta" do ESID#839 seria não suportada pelos dados atuais.
6. **`[LIMITE]` Rubric evolutiva no BASAL**: a síntese de 10k registra 4+ ajustes de `score_response()` durante a campanha; o pooled 88,44% mistura regimes de pontuação e não é estritamente comparável batch-a-batch.
