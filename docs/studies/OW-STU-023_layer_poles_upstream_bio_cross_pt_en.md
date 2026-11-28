<!-- doc_id: OW-STU-023 | title: Layer Poles (12B 49L & E4B 43L) × Upstream Bio/fMRI/Dodecatiad (PT-EN) | status: active -->

# OW-STU-023 — Mapeamento por Camada (`12B` 49L & `E4B` 43L) × Consórcios Públicos Upstream (PT-EN)

> **Transparência & Escopo:** Todos os números abaixo provêm de sondas ao vivo nos servidores `:8098` (`gemma-4-12B-it`) e `:8099` (`gemma-4-E4B-it`) e de streaming upstream via `HfFileSystem` + `pyarrow.parquet` em `fabricioslv/*` (sem baixar os 900 GB localmente). Correlações por terços (`Early / Mid / Late`) usam `n=3` macro-faixas e são apresentadas como indicadores descritivos de forma, não causalidade isolada.

---

## 1. Resumo (PT-BR) / Summary (EN)

**PT-BR:** Executamos 12 sondas por modelo em 4 regimes (`executive`, `associative`, `somatic`, `error_stress`) sobre todas as **49 camadas** do `gemma-4-12B-it` (`:8098`) e todas as **43 camadas** do `gemma-4-E4B-it` (`:8099`), cruzando os perfis internos com dados humanos de eletrofisiologia (**Allen Human Cell Types**), conectividade funcional fMRI (**BHA2** `1.242 × 1.242`), **MEG/AM-FM** (`Henry–Obleser`), morfometria 3D (**BioHub**) e a série histórica canônica **Dodecatiad v3** (`122.485` linhas).

**EN:** We ran 12 probes per model across 4 regimes (`executive`, `associative`, `somatic`, `error_stress`) over all **49 layers** of `gemma-4-12B-it` (`:8098`) and all **43 layers** of `gemma-4-E4B-it` (`:8099`), cross-referencing internal layer profiles against human electrophysiology (**Allen Human Cell Types**), fMRI functional connectivity (**BHA2** `1,242 × 1,242`), **MEG/AM-FM** (`Henry–Obleser`), 3D morphometry (**BioHub**), and the canonical **Dodecatiad v3** series (`122,485` rows).

---

## 2. Especialização por Camada (`12B` 49L vs `E4B` 43L)

| Modelo | Camadas | Early `sep` | Mid `sep` | Late `sep` | Quedas (`Δnorm < -2`) | Polos Principais |
|---|---:|---:|---:|---:|---:|---|
| `gemma-4-12B-it` | 49 | `0.4169` | **`0.5838`** | `0.2214` | `21` | `somatic` `[15–17, 20–23]` (`L17 sep=0.9014`), `error_stress` `[1, 13, 14]` |
| `gemma-4-E4B-it` | 43 | **`0.2695`** | `0.1815` | `0.1419` | `16` | `associative` precoce (`L7 sep=0.4623`, `L5`, `L6`, `L8`, `L21`), `error_stress` `L3` |

---

## 3. Análogos Positivos & Negativos: Gemma 4 × Allen Human Cell Types (`csl__normalized_depth`)

| Terço Cortical | N Células | `f_i_curve_slope` (μ) | `adaptation` (μ) | `avg_isi` (μ) |
|---|---:|---:|---:|---:|
| `early_0_33` | 88 | `0.1772` | `0.1240` | `112.4167` |
| `mid_33_66` | 58 | **`0.1990`** | `0.1254` | **`95.5632`** |
| `late_66_100` | 16 | `0.1681` | `0.1381` | `160.0167` |

- **Análogo Positivo (`12B`):** o perfil de `sep_ratio` do `12B` (`[0.4169, 0.5838, 0.2214]`) acompanha o pico de ganho `f_i_curve_slope` no terço cortical médio (`r = +0.9614` em `sep_ratio`, `r = +0.6406` em `norm`, `n=3` terços).
- **Análogo Negativo / Divergente (`E4B`):** o `E4B` concentra separação no terço inicial (`[0.2695, 0.1815, 0.1419]`) e apresenta inversão na norma (`r(norm, f_i_slope) = -0.6725`).

---

## 4. Espectro Funcional `BHA2` & Série Canônica `Dodecatiad v3`

- **BHA2 fMRI (`parquet/iPA_1242/fc_mean.parquet`, `[1242, 1242]`):** `PR_spectral = 27.6055`, `top3_eigvals = [268.239, 99.7845, 63.1941]`, baixíssima esparsidade (`zero=0.0008`).
- **Dodecatiad v3 (`122.485` linhas × `50` colunas):** `cn_composite_score` (`P10=0.5414`, `Mediana=0.6844`, `Média=0.6731`, `P90=0.7681`), `epsilon` (`Mediana=0.4949`), `psi` (`Mediana=1.8232`), `sigma` (`Mediana=1.0000`).
