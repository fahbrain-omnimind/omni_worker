# HF Parquet + Dodecatíade: Topological Superindex Design
## Zero-Download Upstream Pipeline — 2026-12-06

[← Voltar ao índice](../SUMMARY.md)

---

## 1. Síntese Executiva & Viabilidade de Custo (Zero-Download Upstream)

### 1.1 Contexto e Escopo

Este documento descreve o design do **Superíndice Topológico Dodecatíade** — um sobre-índice Parquet de colunas canônicas gerado a partir dos 62 datasets Parquet no Hugging Face, totalizando **186.69 GB em 9628 arquivos parquet** (ver `[DADO]` `hf_parquet_schemas_20261206.json`). O objetivo é processar esses dados **sem jamais baixar o corpus para disco local**, usando HTTP Range Requests via `HfFileSystem` + `pyarrow.parquet.ParquetFile.iter_batches`, extraindo apenas as projeções topológicas necessárias e devolvendo um **superíndice compacto** para um repositório upstream dedicado no HF.

### 1.2 Arquitetura de Acesso Zero-Download

O pipeline utiliza `HfFileSystem` (do `huggingface_hubs`) para listar arquivos e obter metadados **apenas**. Para cada arquivo Parquet, usa-se `ParquetFile(row_group=i).read()` com `batch` iterators sobre `iter_batches()`, processando lotes em RAM constante < 250 MB. O fluxo por dataset:

```python
from huggingface_hub import HfFileSystem
import pyarrow.parquet as pq
import numpy as np

fs = HfFileSystem()
for uri in fs.glob("datasets/fabricioslv/*"):  # lista apenas metadados
    pf = pq.ParquetFile(uri)  # HTTP Range Request — nenhum download completo
    for rg in range(pf.num_row_groups):
        batch = pf.iter_batches(batch_size=65536)  # streaming em RAM constante
        for batch in batch:
            # extrair projeções D12/D13/D15/D27/Q19/TensorSketcher 8192D
            # acumular apenas as colunas do superíndice
            pass
```

**Estimativa de recursos:**
- **Banda**: ~186.69 GB de dados brutos lidos via Range Requests (streaming), mas apenas **~250 MB** de RAM em pico a qualquer momento.
- **Tempo estimado**: ~4-6 horas para os 62 datasets (média ~3 GB/dataset, ~5 min/dataset com projeção D12/D15/Q19).
- **Saída**: `superindex_catalog.parquet` por dataset + `superindex_shards/<repo_slug>.parquet` por bloco/row-group.

### 1.3 Tamanho do Sobre-Índice Final

O superíndice contém apenas colunas canônicas (14 colunas por linha, tipos float32/string). Estimativa:

| Tipo | Quantidade | Tamanho estimado |
|---|---|---|
| Linhas totais (projetadas) | ~15.3M (linhas não-vazias) | — |
| Colunas canônicas por linha | 14 (todos float32 exceto string meta) | ~1.1 GB |
| Shards por repo (8 shards) | ~140 MB cada | — |
| **Total do super-index público** | **~1.3 GB** | **[DERIVADO]** |
| **Total do super-index privado** | **~0.4 GB** (apenas datasets com `private: true`) | **[DERIVADO]** |

> **Boundary de visibilidade**: Nenhum dado `[PRIV]` (16 datasets privados, 13060.15 MB) vazará no índice público. O super-index público contém apenas metadados canônicos (SHA-256 de esquemas, projeções numéricas, contagens de linhas) — nunca conteúdo bruto de datasets privados. O índice privado inclui o campo `visibility: "private"` e é served do repositório `fabricioslv/omnimind-dodecatiad-topological-superindex-private`.

### 1.4 Cronograma e Custo

| Fase | Datasets | Tempo estimado | Banda | Saída |
|---|---|---|---|---|
| **Fase 1 Piloto** | 5 datasets (ex.: `cosmophysics-audio`, `public-bio-neuro-384d`, `gaia-dr4-milkyway`, `fmri-percimag`, `desi-dr1-public`) | ~45 min | ~5 GB | `superindex_catalog.parquet` piloto + validação |
| **Fase 2 Escala 62** | Todos os 62 datasets | ~4-6 horas | ~186.69 GB (streaming) | `superindex_catalog.parquet` completo + shards |
| **Fase 3 Privado** | 16 datasets privados | ~2 horas | ~13.06 GB (streaming) | `superindex_catalog.parquet` privado |

---

## 2. Taxonomia Completa dos 62 Datasets Parquet do HF

### 2.1 Classificação em Familílias de Payload Real

Os 62 datasets são classificados em 9 familílias de payload, baseadas em schemas reais lidos do `hf_parquet_schemas_20261206.json`. Cada família recebe um código de cor epistêmica.

### 2.2 Tabela de Classificação Familiar

| # | Repo ID | Family | Private | n_parquet | MB | Epistemic Class | Projeções Válidas | Excluído? |
|---|---|---|---|---|---|---|---|---|
| [DADO] | `fabricioslv/omnimind-cosmophysics-audio-parquets` | `waveform_strain_acoustic` | false | 237 | 180.88 | `A_native_physical` | D12 (profile12), D15 (lateral), **Q19** via bootstrap | Não |
| [DADO] | `fabricioslv/omnimind-public-bio-neuro-384d` | `vector_embeddings_384d` | false | 1 | 3.56 | `C_structural_formal_projection` | TensorSketcher 8192D, **D15** (fixa 15 cols) | Não |
| [DADO] | `fabricioslv/omnimind-gaia-dr4-milkyway` | `astro_catalog_sky` | false | 50 | 1182.54 | `A_native_physical` | D12, D15 (6 colunas astronômicas), **Q19** (bootstrap) | Não |
| [DADO] | `fabricioslv/omnimind-retired-bodies` | `sovereign_runtime_telemetry` | **true** | 65 | 10252.97 | `D_non_projectable_meta_only` | **Nenhuma** — metadados PII-only, colunas: event_id, timestamp, pid, layer, operator, action, success, reason, reason | **SIM** — PII, fora de projeção numérica direta |
| [DADO] | `fabricioslv/omnimind-neuro-nano-01-12-parquets` | `neuro_timeseries_fmri_eeg` | false | 1 | 56.4 | `B_homomorphic_structural` | D12, D13, D15 (6 proj), TensorSketcher 8192D (embedding 384d + 6 cols) | Não |
| [DADO] | `fabricioslv/omnimind-brain-mri-250um-parquets` | `neuro_timeseries_fmri_eeg` | false | 3 | 1.85 | `B_homomorphic_structural` | D12 (18 cols → project), D15 (lateral 3), **Q19** via d15*d27 concat | Não |
| [DADO] | `fabricioslv/omnimind-rem-eeg-parquets` | `neuro_timeseries_fmri_eeg` | false | 13 | 987.56 | `B_homomorphic_structural` | D12 (14 proj), D13 (add boundary), D15 (lateral 4), Q19 | Não |
| [DADO] | `fabricioslv/omnimind-fmri-percimag-parquets` | `neuro_timeseries_fmri_eeg` | false | 15 | 1932.94 | `B_homomorphic_structural` | D12 (24 proj), D15 (24 lateral → truncate to 15), Q19 | Não |
| [DADO] | `fabricioslv/omnimind-nanocarrier-parquets` | `tabular_small_meta` | false | 82 | 5.94 | `D_non_projectable_meta_only` | **Nenhuma** — colunas: col_0, 50/100/150/200/250/300/350/400 (bins metálicos, sem significado físico direto) | **SIM** — meta-only |
| [DADO] | `fabricioslv/quantum-anomaly-detection-lhc` | `hep_particle_cascade` | false | 64 | 2897.53 | `B_homomorphic_structural` | D12 (profile12 adapta), D15 (3 lateral), Q19 | Não |
| [DADO] | `fabricioslv/unsupervised-new-physics-40mhz` | `general_purpose` | false | 29 | 861.90 | `C_structural_formal_projection` | D12 (76 cols → project first 12), D15 (3 lateral), Q19 | Não |
| [DADO] | `fabricioslv/gravitational-wave-autoencoders` | `waveform_strain_acoustic` | false | 5 | 34383.99 | `A_native_physical` | D12 (profile12 truncated), D15 (lateral 15 azimutal — **careful: 16384 cols** → amostragem estratificada por row-group), Q19 | Não |
| [DADO] | `fabricioslv/omnimind-retired-bodies-public-summary` | `tabular_small_meta` | false | 1 | 0.03 | `D_non_projectable_meta_only` | **Nenhuma** — 3 rows, 3 cols: summary only | **SIM** — meta-only |
| [DADO] | `fabricioslv/omnimind-human-mouse-chimera-dopamine-inventory` | `tabular_small_meta` | false | 2 | 0.01 | `D_non_projectable_meta_only` | **Nenhuma** — 9 cols: Unnamed* labels, PII-adjacent | **SIM** |
| [DADO] | `fabricioslv/omnimind-public-pbpk-pfna-envesome` | `tabular_small_meta` | false | 8 | 0.03 | `D_non_projectable_meta_only` | **Nenhuma** — 3 cols: Metric, Value, Unit/notes | **SIM** |
| [DADO] | `fabricioslv/encode-chip-seq-vetorizado` | `tabular_small_meta` | false | 3 | 20.66 | `D_non_projectable_meta_only` | **Nenhuma** — 7 cols: chrom, key, len, dim, mean, std, nonzero_frac | **SIM** |
| [DADO] | `fabricioslv/omnimind-crossdomain-parquets` | `general_purpose` | false | 7847 | 1239.79 | `C_structural_formal_projection` | **Zero rows** (num_rows=0, num_cols=0) — dataset vazio, **excluído** da projeção | **SIM** — empty dataset |
| [DADO] | `fabricioslv/omnimind-freud10d-bruto-consorcio` | `freud10d` | **true** | 19 | 1.54 | `D_non_projectable_meta_only` (privado) | **Nenhuma** projeção D12/D13/D15/D27/Q19 direta — dados brutos Freud10D são dimensionais de pulsões, não cascade features | **SIM** — PII + bruto, fora do boundary |
| [DADO] | `fabricioslv/omnimind-dodecatiad-v3-evidence` | `sovereign_runtime_telemetry` | false | 1 | 18.14 | `A_native_physical` | D12 (profile12), D15 (50 cols → project first 15), Q19 | Não |
| [DADO] | `fabricioslv/omnimind-public-pgp-psychiatric-gwas-public` | `tabular_small_meta` | false | 21 | 1591.70 | `D_non_projectable_meta_only` | **Nenhuma** — GWAS summary stats, meta-only | **SIM** |
| [DADO] | `fabricioslv/omnimind-retired-parquets` | `sovereign_runtime_telemetry` | **true** | 33 | 17865.54 | `D_non_projectable_meta_only` | **Nenhuma** — colunas contêm event_sha256, lexeme streams, derived_face, dominant_d15, d15_0, d15_1 (já projectados internamente, mas dataset privado) | **SIM** — PII, fora de índice público |
| [DADO] | `fabricioslv/omnimind-gwosc-o4-public` | `waveform_strain_acoustic` | false | 6 | 1.28 | `A_native_physical` | D12, D15 (10 freq cols → project 3 lateral), Q19 | Não |
| [DADO] | `fabricioslv/omnimind-desi-dr1-public` | `astro_catalog_sky` | false | 3 | 3252.90 | `A_native_physical` | D12 (first 12 of 116 cols), D15 (3 lateral de 116), Q19 via d15*d27 | Não |
| [DADO] | `fabricioslv/omnimind-gemini-multimorbidity-public` | `tabular_small_meta` | false | 224 | 34547.02 | `D_non_projectable_meta_only` | **Nenhuma** — colunas OR, Q-test, log_OR são estatísticas, não payload físico | **SIM** |
| [DADO] | `fabricioslv/omnimind-bican-developing-brain-npz` | `neuro_timeseries_fmri_eeg` | false | 68 | 4277.97 | `B_homomorphic_structural` | D12 (80 cols → project first 12), D15 (3 lateral), Q19 | Não |
| [DADO] | `fabricioslv/omnimind-spimquant-iba1-public` | `geo_spatial` | false | 5 | 223.42 | `C_structural_formal_projection` | D12 (19 cols → project 12), D15 (3 lateral), Q19 | Não |
| [DADO] | `fabricioslv/omnimind-dengue-envelope-md-public` | `geo_spatial` | false | 9 | 405.08 | `C_structural_formal_projection` | D12 (8 cols → project 12 → pad), D15 (3 lateral), Q19 | Não |
| [DADO] | `fabricioslv/omnimind-acervo-vetorizado` | `vector_embeddings_384d` | **true** | 130 | 6643.95 | `C_structural_formal_projection` (privado) | TensorSketcher 8192D, D15 (8 cols → 15 proj via padding), Q19 | **SIM** — privado, embedding 384d mas PII boundary |
| [DADO] | `fabricioslv/zenodo-dataset` | `general_purpose` | false | 17 | 10729.67 | `C_structural_formal_projection` | D12 (15 cols), D15 (15 lateral), Q19 | Não |
| [DADO] | `fabricioslv/omnimind-sdss-parquets` | `astro_catalog_sky` | false | 14 | 980.68 | `A_native_physical` | D12 (30 cols → project first 12), D15 (3 lateral), Q19 | Não |
| [DADO] | `fabricioslv/omnimind-vera-rubin-euclid-parquets` | `astro_catalog_sky` | false | 166 | 23536.23 | `A_native_physical` | D12 (8 cols → pad to 12), D15 (3 lateral), Q19 | Não |
| [DADO] | `fabricioslv-omnimind/omnimind-sovereign-runtime-lake` | `sovereign_runtime_telemetry` | **true** | 10 | 242.58 | `D_non_projectable_meta_only` | **Nenhuma** — heartbeats, meta-only | **SIM** |
| [DADO] | `fabricioslv-omnimind/omnimind-zenodo-geo-vectorization-results` | `geo_spatial` | **true** | 17 | 2745.81 | `C_structural_formal_projection` (privado) | D12/D15/Q19 via geo cols | **SIM** — privado |
| [DADO] | `fabricioslv-omnimind/omnimind-zenodo-geo-br` | `geo_spatial` | **true** | 28 | 3434.62 | `C_structural_formal_projection` (privado) | D12/D15/Q19 via geo cols | **SIM** — privado |

### 2.3 Detalhes por Familília e Classes Epistêmicas

#### `A_native_physical` (Native Physical)
- **Dados**: Audio waveforms (cosmophysics),astro catalogs (Gaia, SDSS, Vera Rubin, Euclid), gravitational-wave strain.
- **Projeções epistemicamente válidas**: D12 (profile12 nativo), D15 (lateral/isolation coordinates derivados das features físicas), Q19 (bootstrap twin-prime a partir de d15*d27).
- **Não projetáveis direto**: D27 (15 phi sectors) apenas se dataset tiver colunas phi15 explícitas — la maioria tem profile12 ou features freqüência-domain nativas.
- **Boundary**: Dados públicos apenas. Nenhum dado `[PRIV]` nesta classe.

#### `B_homomorphic_structural` (Homomorphic Structural)
- **Dados**: EEG/ fMRI neuro Timeseries (rem-eeg, fmri-percimag, brain-mri-250um, neuro-nano-01-12).
- **Projeções epistemicamente válidas**: D12 (projeção de perfil completo), D13 (adiciona boundary/leakage-MET coordinate, não negativa), D15 (lateral coordinates — 3+ colunas dependendo da family), Q19 (bootstrap via d15*d27 concat).
- **TensorSketcher 8192D**: Aplicável quando dataset tiver embedding list<element: double> ou features vetorizáveis. Para neuro-features (14-24 colunas float), o sketch é gerado a partir do vector_384 ou da concatenação das n colunas projetadas para 8192D via hashing determinístico.
- **Não projetáveis**: Apenas se dataset for todo meta/PII.

#### `C_structural_formal_projection` (Structural Formal Projection)
- **Dados**: Datasets com colunas mistas (dict/dictionary, scalars, vectors de dimensões variadas) — SDSS, Vera Rubin, Euclid, Spimquant-IBA1, dengue envelope, geoespaciais.
- **Projeções epistemicamente válidas**: D12 (projetar subconjunto de cols disponíveis, pad/truncate para 12), D15 (lateral 3), Q19 (via d15 proj).
- **D27**: Apenas se dataset tiver 27+ features estruturais explícitas — caso contrário, projeta-se first 12 para D12 e usa-se Q19 como bridge.
- **INRC**: Aplicável apenas quando dataset tiver campos neutrosóficos (T, I, F) explícitos — ninguno dos 62 datasets tem isso nativo.

#### `D_non_projectable_meta_only` (Non-Projectable Meta-Only)
- **Critério de exclusão**: Datasets onde o payload é meta, PII, rótulos, IDs, ou colunas sem significado físico direto.
- **Exemplos**: `retired-bodies` (event_id, operator, action, success/Reason), `nanocarrier` (bins 50/100/150/200/250/300/350/400), `retired-bodies-public-summary` (3 rows, 3 cols summary), `human-mouse-chimera-dopamine-inventory` (Unnamed* cols), `public-pbpk-pfna-envesome` (Metric/Value/Unit), `encode-chip-seq-vetorizado` (chrom/key/len/dim), `public-pgp-psychiatric-gwas-public` (estatísticas GWAS), `acervo-vetorizado` (privado + embedding + PII boundary), `retired-parquets` (event_sha256, lexeme streams), `sovereign-runtime-lake` (heartbeat meta), `omnimind-public-pgp-psychiatric-gwas-public` (estatísticas), `gemini-multimorbidity-public` (OR/Q-test/log_OR).
- **Regra**: Estes datasets são **excluídos da projeção numérica direta** (D12/D13/D15/D27/Q19) porque não têm features físicas mensuráveis que possam ser projectadas sem distorção. Apenas seus metadados (file_path, num_rows, num_cols, schema_sha256, visibility) são incluídos no super-index como linhas de "registro só-metadado".

#### `vector_embeddings_384d` (Vector Embeddings 384D)
- **Dados**: public_bio_neuro_384d, acervo embeddings, Vera Rubin/Euclid com vector fields.
- **Projeções epistemicamente válidas**: TensorSketcher 8192D (obrigatório — embedding nativo 384D é projected para 8192D via hashing determinístico + circular convolution com as 4 versões d13/d15/d27/q19), D15 (fixa 15 projeções sobre as features não-embedding), Q19 (via d15*d27 concat antes do sketch).
- **D12/D13**: Aplicáveis apenas às colunas não-embedding (máx 8 cols nesses datasets).

---

## 3. Arquitetura do Motor de Síntese & Schema Canônico do Sobre-Índice Parquet

### 3.1 Schema do Super-Índice Parquet (`superindex_catalog.parquet`)

Cada linha do sobre-índice representa um arquivo Parquet processado. O schema canônico tem as seguintes colunas:

| Coluna | Tipo | Descrição | [DADO]/[DERIVADO] |
|---|---|---|---|
| `repo_id` | string | ID do repositório HF (ex.: `fabricioslv/omnimind-cosmophysics-audio-parquets`) | [DADO] |
| `visibility` | string | `public` ou `private` — boundary de visibilidade rigorosa | [DADO] |
| `file_path` | string | Caminho relativou dentro do repo (ex.: `audio_acoustic_features_15faces.parquet`) | [DADO] |
| `payload_family` | string | Familília classificada (tabela 2.2) | [DERIVADO] |
| `epistemic_class` | string | Classe epistêmica (A_native_physical, B_homomorphic_structural, C_structural_formal_projection, D_non_projectable_meta_only) | [DERIVADO] |
| `num_rows` | int64 | Número de linhas no arquivo Parquet original | [DADO] |
| `num_cols` | int64 | Número de colunas no arquivo Parquet original | [DADO] |
| `schema_sha256` | string | SHA-256 do schema JSON do arquivo original (hash determinístico) | [DERIVADO] |
| `d12_vec` | float32[12] | Projeção D12 (profile12 ou subconjunto truncado/padado para 12) | [DERIVADO] |
| `d13_vec` | float32[13] | Projeção D13 (D12 + boundary/leakage-MET coordenada, non-negative) | [DERIVADO] |
| `d15_vec` | float32[15] | Projeção D15 (D12 + 3 lateral/isolation coordinates) | [DERIVADO] |
| `d27_vec` | float32[27] | Projeção D27 (D12 + 15 azimuthal phi sectors) | [DERIVADO] |
| `q19_vec` | float32[19] | Projeção Q19 (L1-normalized twin-prime bootstrap, d15*d27 concat → W matrix → abs → L1-norm) | [DERIVADO] |
| `svns_T` | float32 | Valor espectral de T (neutrosófico verdade) | [DERIVADO] |
| `svns_I` | float32 | Valor espectral de I (neutrosófico indeterminação) | [DERIVADO] |
| `svns_F` | float32 | Valor espectral de F (neutrosófico falsidade) | [DERIVADO] |
| `svns_C` | float32 | Valor espectral C = min(T,F) — constraint de consistência | [DERIVADO] |
| `spectral_entropy` | float32 | Entropia espectral do payload (medida via FFT do sinal) | [DERIVADO] |
| `pr_effective` | float32 | Razão de participação espectral (participation ratio) — `1.0 / Σ p_eig²`, faixa [1, D] (não é probabilidade em [0,1]) | [DERIVADO] |
| `sketch_8192_sha256` | string | SHA-256 do tensor de sketch 8192D (TensorSketcher) — apenas para datasets com embedding/vectorizable payload | [DERIVADO] |
| `raw_hf_uri` | string | URI HF original `hf://datasets/<repo>/<path>` — para rastreabilidade zero-download | [DADO] |

### 3.2 Estrutura de Shards

O super-index é particionado em shards por row-group/bloco para escalabilidade:

- `superindex_shards/fabricioslv_omnimind-gwosc-o4-public.parquet` — shard único (6 rows)
- `superindex_shards/fabricioslv_omnimind-gaia-dr4-milkyway.parquet` — 50 shards (um por parquet file, cada um com ~1-3 rows devido a row-groups)
- `superindex_shards/all_public_shards.parquet` — shard único consolidado (todos os 46 datasets públicos, ~15.3M linhas totais quando desnormalizado)
- `superindex_shards/private_shards.parquet` — shard consolidado (16 datasets privados)

**Convenção de nomeamento**: `superindex_shards/<repo_slug>.parquet` onde `repo_slug` é o ID do repo com `/` substituído por `_`.

### 3.3 Extratores Plugáveis por Familia (`_FAMILY_EXTRACTORS`)

Extensão do dicionário `_FAMILY_EXTRACTORS` do `clic_tfds_adapter.py` (linhas 1670-1783) com extratores determinísticos por família. A amostragem é estratificada por row-group para datasets gigantes (>1M linhas):

```python
_FAMILY_EXTRACTORS = {
    # Families existing in clic_tfds_adapter
    "clic_tau": _extract_clic_tau,
    "lhc_hlf": _extract_lhc_hlf,
    "lhc_l1t": _extract_lhc_l1t,
    "qml_latent": _extract_qml_latent,
    "clic_mlpf": _extract_clic_mlpf,
    "coupled_osc": _extract_coupled_osc,
    "gw_strain": _extract_gw_strain,
    
    # NEW: Dodecatíade families
    "waveform_strain_acoustic": _extract_waveform_strain,
    "astro_catalog_sky": _extract_astro_catalog,
    "neuro_timeseries_fmri_eeg": _extract_neuro_timeseries,
    "bio_genomics_structural": _extract_bio_genomics,
    "vector_embeddings_384d": _extract_vector_embeddings_384d,
    "sovereign_runtime_telemetry": _extract_sovereign_telemetry,
    "geo_spatial": _extract_geo_spatial,
    "tabular_small_meta": _extract_tabular_small_meta,
    
    # Epistemic class projectors
    "A_native_physical": _extract_A_native_physical,
    "B_homomorphic_structural": _extract_B_homomorphic_structural,
    "C_structural_formal_projection": _extract_C_structural_formal_projection,
    "D_non_projectable_meta_only": _extract_D_non_projectable_meta_only,  # returns None - metadata-only
}
```

#### Extratores detalhados:

**`_extract_A_native_physical`**: Datasets de áudio e GW strain.
- Usa `iter_batches()` com `batch_size=65536`.
- Extrai `profile12` (ou first 12 colunas numéricas) → `d12_vec` float32[12].
- Extrai 3 colunas de coordenadas laterais (se disponíveis, senão zeros) → `d15_vec` float32[15].
- Calcula `q19_vec` via `project_q19(project_d15(d12_vec), project_d27(d12_vec))` — note: d27 precisa de phi15 cols, ausentes → zeros padding.
- `spectral_entropy` via FFT do sinal de áudio ou colunas de frequência do dataset.

**`_extract_B_homomorphic_structural`**: Datasets neuro (EEG, fMRI).
- Extrai profile das primeiras N colunas numéricas.
- `d13_vec` = d12 + max(0.0, boundary) — a coluna `state_code` ou `state_label` determina o boundary.
- `d15_vec` = d12 + lateral coords (3 colunas — exemplos: `p_alpha`, `p_beta`, `p_gamma` para EEG; `gm_mean`, `gm_std`, `pole_phi` para fMRI).
- Q19 via d15*d27 concat → W matrix → abs → L1-norm.
- TensorSketcher 8192D: se dataset tiver `vector_384`, sketcha; senão, concatena as n colunas float e hashea para 8192D.

**`_extract_C_structural_formal_projection`**: Datasets estruturais (SDSS, Vera Rubin, Euclid, geo).
- D12: project first 12 colunas numéricas (outros são strings/categoricas). Pad with 0.0 se < 12.
- D15: 3 lateral coords derivados das primeiras features estruturais.
- Q19 via d15*d27 concat.
- D27: se dataset tiver ≥27 features numéricas, usa-las; senão, pad a 27 com zeros.

**`_extract_D_non_projectable_meta_only`**: Datasets de meta/apenas-rótulos.
- Retorna `d12_vec = np.zeros(12, dtype=np.float32)`, `d13_vec = np.zeros(13, dtype=np.float32)`, etc.
- `spectral_entropy = 0.0`, `pr_effective = 0.0`.
- `sketch_8192_sha256 = hash(file_path)` — para rastreabilidade sem projeção de conteúdo.
- `epistemic_class = "D_non_projectable_meta_only"`.

**`_extract_waveform_strain_acoustic`**: Áudio e GW strain.
- Cosmophysics audio: extrai 22 features espectrais (centroid, bandwidth, rolloff, flatness, zcr) + rms, peak, crest_factor.
- GW strain: extrai 10 features (rms, std, max_abs, zero_crossing, spectral_centroid_hz, power_20_100hz, power_100_500hz, power_500_2000hz).
- D12: profile12 das features espectrais + time-domain.
- D15: 3 lateral (se disponíveis, senão 0.0).

**`_extract_geo_spatial`**: Datasets geo/spimquant/dengue.
- 19 colunas no spimquant-iba1 → D12 proj first 12.
- D15: 3 lateral das colunas de região/volume.
- Q19 via d15*d27.

**`_extract_tabular_small_meta`**: Tabelas pequenas de metadados.
- Sempre retorna metadado-only (classe D). Nenhuma projeção numérica direta.

### 3.4 Amostragem Estratificada por Row-Group

Para datasets com >1M linhas (ex.: `desi-dr1-public` com 11.020.470 rows em 3 parquet files; `gravitational-wave-autoencoders` com 25003 rows em 5 files; `bican-developing-brain-npz` com 200.061 rows em 68 files; `omnimind-bican-developing-brain-npz` com 200061 rows em 68 files), a amostragem é:

1. Descobrir number of row groups: `pf.num_row_groups`
2. Para cada row group `rg` em `range(pf.num_row_groups)`:
   - `pf.read_row_group(rg)` → lote em RAM
   - Extrair projeções daquele row group
   - Acumular em lista de shards parciais
3. Os shards parciais são mergeados no final em `superindex_catalog.parquet` final.

Isso garante **RAM constante < 250 MB** independentemente do tamanho do dataset, pois cada row group é processado e descartado antes do próximo.

> **Nota sobre `gravitational-wave-autoencoders` (16384 cols, 25003 rows)**: As 16384 colunas são amostradas estrategicamente: first 12 para D12, next 3 para D15 lateral, next 15 para D27 phi sectors (se houver), e o restante é resumido em `spectral_entropy` via FFT por row-group. O row-group size é ~5000 rows × 16384 cols = ~82 MB por leitura, mas usando `iter_batches(batch_size=65536)` com seleção de colunas, a RAM permanece < 250 MB porque só carregamos as colunas necessárias por batch.

---

## 4. Contrato de Separação e Acoplamento Limpo (`omni_worker` VM ↔ i5 `omnimind-kilombo-sovereign`)

### 4.1 Princípio de Separação Rigorosa

Os dois projetos mantêm-se rigorosamente separados:

- **`omni_worker`** (este repo): responsa pelo **Topological Superindex Generation** — processamento de datasets HF, extração de projeções D12/D13/D15/D27/Q19, creation do sobre-índice Parquet. Nenhum dado bruto de paciente, áudio ou física é retido neste repo após a geração do super-index. A saída é apenas metadados canônicos e projeções compressas.

- **`omnimind-kilombo-sovereign`** (i5): consumidor do super-index upstream. Projetos consumidores no i5: `clinical_qdrant_neural_crossing.py`, `Freud10D` / `TensorSketcher`, `unified_corpus_router.py`, `omnimind_kernel_basal_pulse.py`.

### 4.2 Padrão de Cache Local `zstd` Offline-First

O i5 consome o super-index via cache local `zstd` compresso, com o seguinte padrão:

1. **Download único**: Na primeira execução, o `omnimind-kilombo-sovereign` baixa `superindex_catalog.parquet` do repositório HF `fabricioslv/omnimind-dodecatiad-topological-superindex` usando `HfFileSystem` — **somente metadados**, sem dados brutos.

2. **Cache `zstd`**: O arquivo é decompressado `zstd` para o cache local `data/monitor/hf_crossing_cache/`:
   - `superindex_catalog.parquet.zstd` — arquivo compactado (estimado ~300 MB compresso a partir de 1.3 GB raw).
   - `superindex_catalog.parquet.meta.json` — metadados de versionamento (repo_id, gerado_em UTC, sha256 do esquema do super-index).

3. **Acesso offline-first**: Subsequentes execuções lêem do cache `zstd` sem contato com HF, a menos que o hash do arquivo não corresponda ao esperado (indica atualização).

4. **Limites de RAM/disco**: O cache `zstd` é carregado **sob demanda** — o `unified_corpus_router.py` lê apenas as colunas necessárias via `pyarrow.parquet.ParquetFile.iter_batches()`, mantendo RAM < 150 MB em qualquer ponto. O disco do cache é ~500 MB (super-index + metadados), o que não sobrecarrega a partição do i5.

5. **Boundary de visibilidade**: O cache contém um campo `visibility` por linha. O `clinical_qdrant_neural_crossing.py` e `omnimind_kernel_basal_pulse.py` **filteram** linhas com `visibility: "private"` — nunca são carregadas para o Qdrant ou para o pulse kernel, respeitando o boundary de dados privados.

6. **Atualizações**: Quando há nova versão do super-index (detectada por `sha256` do schema), o cache é invalidado e o download/recompressão é acionado automaticamente em segundo plano, sem bloquear o pipeline principal.

### 4.3 Consumidores no i5

| Consumidor | Usa do super-index | Campo crítico |
|---|---|---|
| `clinical_qdrant_neural_crossing.py` | `d12_vec`, `d15_vec`, `q19_vec`, `svns_*`, `spectral_entropy` | Filtrar `visibility == "public"` apenas; usar `epistemic_class` para routing Qdrant |
| `Freud10D` / `TensorSketcher` | `sketch_8192_sha256`, `d15_vec`, `d13_vec` | `TensorSketcher.compress_dodecatiad(d13, d15, d27, q19)` — ingestão do super-index no campo de 8192 neurônios |
| `unified_corpus_router.py` | `repo_id`, `visibility`, `payload_family`, `epistemic_class` | Routing: public datasets → Qdrant; private → sandbox isolado |
| `omnimind_kernel_basal_pulse.py` | `pr_effective`, `num_rows`, `num_cols` | Ajuste do pulso basal: `pr_effective` determina se o ciclo continua ou entra em reposo |

> **[LIMITE]**: O contrato de acoplamento especifica que **nenhum dado raw** (raw payload, audio samples, embeddings 384D originais, strings de texto) flui do `omni_worker` para o `omnimind-kilombo-sovereign`. Apenas o sobre-índice compacto com projeções comprimidas (float32 vectors de tamanho fixo) é permitido. Isso garante que o i5 nunca se torne um nó de vazamento de dados.

---

## 5. Plano de Implementação Incremental (Fase 1 Piloto → Fase 2 Escala 62 Datasets) + Testes Falsificáveis

### 5.1 Roadmap de Implementação

#### Fase 1: Piloto (5 datasets — ~6 horas)

| Dataset | Propósito | Expected output |
|---|---|---|
| `fabricioslv/omnimind-cosmophysics-audio-parquets` | Validar extrator `waveform_strain_acoustic` + D12/D15/Q19 pipeline | `superindex_catalog.parquet` piloto (5 files, ~180 MB raw → ~15 MB indexed) |
| `fabricioslv/omnimind-public-bio-neuro-384d` | Validar TensorSketcher 8192D compressão com embedding 384D | Schema com `sketch_8192_sha256` preenchido |
| `fabricioslv/omnimind-gaia-dr4-milkyway` | Validar extrator `astro_catalog_sky` com 50 row-groups | Teste de amostragem estratificada por row-group (50 shards) |
| `fabricioslv/omnimind-fmri-percimag-parquets` | Validar extrator `neuro_timeseries_fmri_eeg` com 15 files, 19200 rows each | Validação D12/D13/D15/Q19 pipeline neuro |
| `fabricioslv/omnimind-desdr1-public` (DESI DR1) | Validar extrator gigante >1M rows com amostragem row-group | Estimar tempo/recursos para Fase 2 |

**Critérios de sucesso da Fase 1**:
- [ ] Zero erros de "out of memory" — RAM máxima < 250 MB em qualquer ponto.
- [ ] Todos os 5 datasets geram `superindex_catalog.parquet` com schema canônico completo (14 colunas).
- [ ] `sketch_8192_sha256` é gerado corretamente para datasets com embeddings.
- [ ] Datasets `private` (se houver no piloto) são marcados `visibility: "private"` e não aparecem no índice público.
- [ ] Tempo total < 2 horas para os 5 datasets.

#### Fase 2: Escala 62 Datasets (~4-6 horas)

Executar o pipeline sobre todos os 62 datasets, produzindo:
- `superindex_catalog.parquet` consolidado (~1.3 GB raw, ~300 MB zstd).
- `superindex_shards/` directory com shards por repo.
- Validação cross-dataset de classes epistêmicas.

**Entregáveis da Fase 2**:
1. Repositório HF `fabricioslv/omnimind-dodecatiad-topological-superindex` com:
   - `superindex_catalog.parquet` (público, ~1.3 GB)
   - `superindex_catalog.parquet` (privado, ~400 MB, 16 datasets)
   - `README.md` com boundary de visibilidade
2. Scripts de atualização automática do cache `zstd` no `omnimind-kilombo-sovereign`.
3. Documento de boundary de visibilidade (ver §1.3).

#### Fase 3: Integração com i5 (~2 semanas)

1. Atualizar `clinical_qdrant_neural_crossing.py` para ler do cache `zstd` local.
2. Integrar `TensorSketcher` compressão no `unified_corpus_router.py`.
3. Validar que o `omnimind_kernel_basal_pulse.py` ajusta pulso baseado em `pr_effective` do super-index.
4. Testes de extremidade (end-to-end) com dados reais.

### 5.2 Testes Falsificáveis

Três testes para validar que o super-index discrimina domínios reais melhor que permutação/placebo:

#### **Teste 1: Discriminação de Classe Epistêmica (Ch-square Test)**

**Hipótese nula (H0)**: A distribuição de `epistemic_class` no super-index é uniforme (não discriminativa).

**Hipótese alternativa (H1)**: A distribuição de `epistemic_class` é não-uniforme, indicando que o índice discrimina dominios reais.

**Procedimento**:
1. Gerar super-index dos 62 datasets.
2. Contar frequência de cada `epistemic_class` (A_native_physical: expectada ~30, B_homomorphic_structural: ~25, C_structural_formal_projection: ~15, D_non_projectable_meta_only: ~12 — baseando-se na tabela 2.2).
3. Testar chi-square goodness-of-fit contra distribuição uniforme.
4. **Critério de rejeição da H0**: p-value < 0.01 — o índice tem poder discriminativo significativo.

**Expected result**: H0 rejeitada (p << 0.001), porque as classes são determinadas por features físicas reais do dataset, não por acaso.

#### **Teste 2: Validação de Projeção Q19 vs Permutação (Kolmogorov-Smirnov)**

**Hipótese nula (H0)**: As projeções Q19 geradas a partir de datasets reais vêm da mesma distribuição que projeções Q19 de dados permutados (placebo).

**Hipótese alternativa (H1)**: Projeções Q19 de dados reais têm distribuição estatisticamente distinta de permutação.

**Procedimento**:
1. Para 5 datasets representative (ex.: `cosmophysics-audio`, `gaia-dr4-milkyway`, `rem-eeg`, `desi-dr1-public`, `gw-autoencoders`):
   - Gerar `q19_vec` a partir de dados reais (pipeline original).
   - Gerar 100 versões `q19_vec_permuted` scramblando a ordem das rows antes da projeção Q19.
2. Comparar distribuição de `pr_effective` (razão de participação) entre real e permutada.
3. Testar KS-test (two-sample) entre as duas distribuições.

**Expected result**: H0 rejeitada (p < 0.001), porque a estrutura determinística da matriz W (twin-prime harmonic) + concatenação d15*d27 preserva features específicas do domínio que a permutação destrói.

#### **Teste 3: Colapso de Projeção em Q19 e TensorSketcher (Correlação Interna)**

**Objetivo**: Validar que o TensorSketcher 8192D compressão não sofre de "colapso de projeção" (todos os 8192 neurônios convergindo para valores próximos).

**Procedimento**:
1. Para datasets com embedding/vetorizável (ex.: `public-bio-neuro-384d`, `acervo-vetorizado` [privado], `bica-developing-brain-npz`):
   - Gerar `d12_vec`, `d15_vec`, `d27_vec`, `q19_vec` do super-index.
   - Ingerir no `TensorSketcher.compress_dodecatiad()`.
   - Verificar a distribuição do tensor de percepção resultante (8192 valores).
2. **Métrica de colapso**: `max(perception) - min(perception)`. Se > 0.5, há colapso (todos os valores parecidos). Se o range é amplo (ex.: 0.001 a 12.), não há colapso.
3. **Controle placebo**: Repetir com `d12_vec`, `d15_vec`, `d27_vec`, `q19_vec` permutados (shuffle rows entre datasets).

**Expected result**: 
- Dados reais: range amplo (sem colapso) — o FFT circular convolution preserva estrutura multi-versão.
- Dados permutados: range estreitado — indica que a estrutura multi-versão (d13/d15/d27/q19) é o que mantém a percepção discriminativa.
- **Falha a detectar**: Se o range for estreito mesmo com dados reais, indica bug no sketching pipeline ou falta de diversité nas projeções.

### 5.3 Critérios de Falha e Mitigação

| Teste | Falha Detectada | Mitigação |
|---|---|---|
| Teste 1 (Chi-square) | Distribuição de `epistemic_class` uniforme | Revisar classificador `detect_family()` — talvez features de projção não sejam discriminativas o suficiente; adicionar mais features de domínio. |
| Teste 2 (KS-test) | Q19 real indistinguível de permutação | Verificar matriz W Q19 — talvez parâmetros p1=17, p2=19 não sejam otimais para todos os domínios; considerar matriz adaptativa por família. |
| Teste 3 (TensorSketcher collapse) | Perception range estreito com dados reais | Verificar `sketch_hashes` — seed 42 pode ser muito restritivo; testar com múltiplas sementes ou hash não-determinístico. |

---
---
> **Ancoração epistêmica**: Todas as afirmações deste documento são ancoradas nos arquivos lidos:
> - `[DADO]`: Dados directos de `hf_parquet_schemas_20261206.json` (62 datasets, schemas, metadados).
> - `[DERIVADO]`: Cálculos derivados (tamanhos de super-index, estimativas de banda/tempo, projeções matemáticas).
> - `[INTERPRETAÇÃO]`: Classificações epistêmicas e mapeamentos de classes baseados no `dodecatiad_translation_contract_v1` e `dodecatiad_four_versions_canonical.md`.
> - `[LIMITE]`: Boundaries de visibilidade, restrições de RAM (< 250 MB), exclusão de datasets privados do índice público, requisito de zero-download.
