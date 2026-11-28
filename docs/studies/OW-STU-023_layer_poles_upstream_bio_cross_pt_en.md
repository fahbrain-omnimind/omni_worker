<!-- doc_id: OW-STU-023 | title: Layer Poles (12B 49L & E4B 43L) × Upstream Bio/fMRI/Dodecatiad (PT-EN) | status: active -->

# OW-STU-023 — Mapeamento por Camada (`12B` 49L & `E4B` 43L) × Consórcios Públicos Upstream (PT-EN)

> **Transparência & Correção Pós-Auditoria (Kilo + Hermes):** Todos os números abaixo provêm de sondas ao vivo (`:8098` `12B`, `:8099` `E4B`), dos tensores `.npz` em `data/monitor/activation_vectors/` (`130` arquivos), de streaming upstream `HfFileSystem` + `pyarrow.parquet` em `fabricioslv/*`, e do script reprodutível [`scripts/run_layer_pole_study.py`](../../scripts/run_layer_pole_study.py). Após auditoria independente dos juízes, substituímos a correlação degenerada em `n=3` terços por **decis de profundidade (`n=9` bins válidos) com teste de permutação (`10.000×`) e IC 95% bootstrap**.

---

## 1. Resumo (PT-BR) / Summary (EN)

**PT-BR:** Executamos 12 sondas por modelo em 4 regimes (`executive`, `associative`, `somatic`, `error_stress`) sobre todas as **49 camadas** do `gemma-4-12B-it` (`:8098`) e todas as **43 camadas** do `gemma-4-E4B-it` (`:8099`), além da auditoria canal-a-canal dos **130 arquivos `.npz`** (`64` `12B` `49×3840`, `64` `E4B` `43×2560`, `2` `31B` `61×5376`) e teste de permutação (`10.000×`) contra **Allen Human Cell Types**.

**EN:** We ran 12 probes per model across 4 regimes (`executive`, `associative`, `somatic`, `error_stress`) over all **49 layers** of `gemma-4-12B-it` (`:8098`) and all **43 layers** of `gemma-4-E4B-it` (`:8099`), alongside a per-channel sparsity ("vacuum") audit of all **130 `.npz` tensors** and a **10,000-permutation test** against **Allen Human Cell Types**.

---

## 2. Especialização por Camada (`12B` 49L vs `E4B` 43L)

| Modelo | Camadas | Early `sep` | Mid `sep` | Late `sep` | Quedas (`Δnorm < -2`) | Polos Principais |
|---|---:|---:|---:|---:|---:|---|
| `gemma-4-12B-it` | 49 | `0.4169` | **`0.5838`** | `0.2214` | `21` | `somatic` `[15–17, 20–23]` (`L17 sep=0.9014`), `error_stress` `[1, 13, 14]` |
| `gemma-4-E4B-it` | 43 | **`0.2695`** | `0.1815` | `0.1419` | `16` | `associative` precoce (`L7 sep=0.4623`, `L5`, `L6`, `L8`, `L21`), `error_stress` `L3` |

---

## 3. Esparsidade por Canal ("Vácuo") nos Tensores `.npz` (`130` arquivos) & Teste de Permutação (`10.000×`)

### 3.1 Canais Próximos de Zero / Neurônios Mortos (`|x| < 1e-2` e `|x| < 1e-4`)
- **`gemma-4-12B-it` (`64` arquivos, `49 × 3840`, proveniência completa em `19/64`):** média global `14.58%` (`|x| < 1e-2`), `0.302%` (`|x| < 1e-4`). **Gargalo de esparsidade ("vácuo") localizado exatamente em `L12–L16`** (logo antes do bloco somático `L15–L23`):
  - `L12`: **`77.00%`** (`1.77%` `< 1e-4`) · `L13`: **`68.67%`** · `L14`: **`63.03%`** · `L15`: `53.35%` · `L16`: `50.87%`.
- **`gemma-4-E4B-it` (`64` arquivos, `43 × 2560`, proveniência pendente em `64/64`):** muito mais denso (`4.70%` global `< 1e-2`, `0.077%` `< 1e-4`), com esparsidade concentrada nas camadas iniciais (`L2 = 19.50%`, `L5 = 17.20%`, `L6 = 16.66%`, `L3 = 16.22%`, `L7 = 15.18%`).
- **`gemma-4-31B-it` (`2` arquivos históricos, `61 × 5376`):** `L2 = 72.05%`, `L3 = 61.59%`, `L4 = 57.08%`.

### 3.2 Correlação por Decis (`n=9` bins válidos) × Allen `f_i_curve_slope` (`10.000` permutações)
- **`gemma-4-12B-it`:** `r(sep, f_i_slope) = 0.3122` (`p_perm_10k = 0.3988`, `IC95 = [-0.1841, 0.8119]`); `r(norm, f_i_slope) = -0.0854` (`p_perm_10k = 0.8219`).
- **`gemma-4-E4B-it`:** `r(sep, f_i_slope) = -0.2675` (`p_perm_10k = 0.5035`, `IC95 = [-0.7993, 0.8675]`); `r(norm, f_i_slope) = -0.3681` (`p_perm_10k = 0.3299`).
- **Conclusão honesta pós-auditoria:** o `r = +0.9614` anterior em `n=3` terços era um artefato de baixa dimensionalidade (`1` grau de liberdade). Em `9` decis com teste de permutação, **não há significância estatística** contra o gradiente linear do Allen — o achado robusto e reproduzível está na **divergência estrutural interna** (`12B` gargalo `L12–L16` + polo somático `L15–L23` vs `E4B` polo associativo precoce `L5–L8`).

---

## 4. Espectro Funcional `BHA2` & Série Canônica `Dodecatiad v3`

- **BHA2 fMRI (`parquet/iPA_1242/fc_mean.parquet`, `[1242, 1242]`):** `PR_spectral = 27.6055`, `top3_eigvals = [268.239, 99.7845, 63.1941]`, baixíssima esparsidade (`zero=0.0008`).
- **Dodecatiad v3 (`122.485` linhas × `50` colunas):** `cn_composite_score` (`P10=0.5414`, `Mediana=0.6844`, `Média=0.6731`, `P90=0.7681`), `epsilon` (`Mediana=0.4949`), `psi` (`Mediana=1.8232`), `sigma` (`Mediana=1.0000`).
