---
name: cellgemma-bio-benchmarks
description: Protocolo oficial para rodar e comparar Google CellGemma-E4B (Stage 1 ranked +GENE/-GENE + Stage 2 ExpressionDecoder), TxGemma e Gemma-4-E4B generalista com telemetria MPS (cb_eval) sobre benchmarks padrão (Tahoe-100M, Nadig/Replogle, Norman, L1000) e mirrors Bio/Neuro/Moleculares do OmniMind no HuggingFace.
---

# CellGemma & Bio/Neuro/Molecular Benchmarks Skill

## 1. Regra de Uso por Domínio (Validado Empiricamente `[DADO]`)
- **`Gemma-4-E4B` + `26B` (Dual-Brain generalista):** usar para QA factual, leitura de tabelas Parquet, auditoria de claims, foil detection e síntese científica (`100%` `32/32` nos mirrors HF vs. `3,12%` do `CellGemma-E4B` fora do domínio de *Cell Sentences*).
- **`CellGemma-E4B` (`google/cellgemma-e4b`):** usar **exclusivamente** no seu pipeline nativo de **2 estágios**:
  1. **Stage 1:** prompt de perturbação / *Cell Sentence* → saída ranqueada `+GENE` / `-GENE` (vocabulário de ~20k tokens de genes inteiros);
  2. **Stage 2 (`ExpressionDecoder`):** `decoders/<dataset>/model.safetensors` + `mean_delta_global.json` para reconstruir `(predicted_expr, predicted_lfc)` sobre o perfil controle.

## 2. Benchmarks Oficiais (Google DeepMind / Laboratórios)
| Família | Datasets / Splits | Métrica | Decoders HF (`google/cellgemma-e4b`) |
|---|---|---|---|
| **Pequenas Moléculas** | `Tahoe-100M`, `L1000`, `EmeraldBay`, `SciPlex` | Pearson `Δ` / LFC | `decoders/tahoe`, `decoders/emeraldbay`, ... |
| **CRISPR Perturb-seq** | `Nadig/Replogle` (`HepG2`, `Jurkat`, `K562`, `RPE1`), `Norman`, `VCC` | Pearson `Δ` (unseen pert/gene) | `decoders/hepg2`, `decoders/dong`, ... |
| **Terapêutica / ADMET (`TxGemma`)** | `TDC` (`tdc_prompts.json`), `TrialBench` | AUROC / MAE | `google/txgemma-2b-predict` / `9b-predict` |

## 3. Mirrors Bio/Neuro/Moleculares OmniMind (HF Streaming)
- **Single-cell / Neuro:** `fabricioslv/omnimind-allen-cell-types-human-baseline`, `omnimind-linnarsson-human-astrocyte-baseline`, `omnimind-brain-organoids-four-protocols-baseline`, `omnimind-10x-visium-dlpfc-spatial-baseline`, `omnimind-bican-developing-brain-npz`.
- **Dinâmica Molecular / Genômica:** `fabricioslv/omnimind-dengue-envelope-md-public`, `omnimind-pgc-psychiatric-gwas-public`, `omnimind-public-pbpk-pfna-envesome`, `encode-chip-seq-vetorizado`.
- **Priors Superíndice (`remember.py`):** `superindex.bio` (`bio_genomics_structural`, `n=21`) e `superindex.neuro` (`neuro_timeseries_fmri_eeg`, `n=51`).

## 4. Higiene de VRAM na L4 (`23 GB`)
- Nunca carregar `CellGemma` junto com `:8099` (`E4B`) e `:8098` (`26B`) ao mesmo tempo.
- Antes de subir `:8101`: `POST :8099/erika/unload` → rodar bateria `cb_eval` → `POST :8101/erika/unload` + `terminate()` + `sleep 3` → `POST :8099/erika/reload`.
