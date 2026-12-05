# Guia Público vs. Privado de Acervos e Datasets (`omni_worker`)

Este guia documenta a fronteira exata entre **datasets públicos abertos** (acessíveis a qualquer pesquisador sem login), **acervos privados do operador** (protegidos por direitos autorais ou backups operacionais), e **como montar o seu próprio acervo (`BYO-Acervo`)** compatível com o `omni_worker`.

---

## 1. Como o `start_omni_worker.sh` Opera nos Dois Modos

| Modo | O que acontece no boot (`bash scripts/start_omni_worker.sh`) |
|---|---|
| **Público (sem login HF ou sem acesso aos repos privados)** | O instalador **não falha**: omite os repositórios privados com aviso `[INFO]`, sobe a topologia completa (`erika_gguf_server` + `llama-server` CUDA + `cb_eval`, API `:8081`, loops e MemtriasAI local sob demanda) e pode consumir diretamente todos os datasets públicos listados na Seção 2 ou um acervo próprio via `OMNI_ACERVO_DIR`. |
| **Operador autenticado (`HF_TOKEN` / `~/.cache/huggingface/token`)** | Além da topologia padrão, restaura automaticamente: `/content/acervo_vetorizado` (`manifest + faiss + hypergraph`), `data/study_datasets/neuro_system_engineering_mathematics`, os Parquets 384D de `omnimind-acervo-livros` (com symlinks em `/content/acervo_livros` e `/content/neuro_system_engineering_mathematics`), e os bancos de benchmark/psicodiagnóstico. |

---

## 2. Datasets 100% Públicos no Hugging Face (Neuro, Bio, Brain, Cross-Domain & Admissibilidade)

Qualquer pesquisador pode reproduzir experimentos, calibrar blankets/TPMs e alimentar o `omni_worker` usando exclusivamente os repositórios públicos (zero login exigido):

### Neurociência, Cérebro & Bio (séries reais, Parquets e atlas)
- `fabricioslv/omnimind-crossdomain-parquets` — espelho cross-domain em Parquets
- `fabricioslv/omnimind-neuro-bio-parquets` — neurociência e biologia estruturadas
- `fabricioslv/omnimind-neuro-nano-01-12-parquets` — neuro/nano séries 01–12
- `fabricioslv/omnimind-brain-mri-250um-parquets` — MRI cerebral 250 µm
- `fabricioslv/omnimind-rem-eeg-parquets` — EEG REM
- `fabricioslv/omnimind-fmri-percimag-parquets` — fMRI Perceptual/Imagery
- `fabricioslv/omnimind-neuro-henry-obleser-meg-amfm` — MEG/EEG 67ch@500Hz
- `fabricioslv/omnimind-neuro-tacs-fiene-2026` — neuro tACS
- `fabricioslv/omnimind-barseq-enucleation-5xfzcb4kn8` — BARseq controle/enucleado
- `fabricioslv/omnimind-bha2-brain-hierarchical-atlas-2` — Brain Hierarchical Atlas 2
- `fabricioslv/omnimind-allen-cell-types-human-baseline` — tipos celulares humanos (Allen)
- `fabricioslv/omnimind-10x-visium-dlpfc-spatial-baseline` — espacial DLPFC 10x Visium
- `fabricioslv/omnimind-brain-organoids-four-protocols-baseline` — organoides cerebrais

### Cosmofísica, Astronomia & Física
- `fabricioslv/omnimind-gaia-dr4-milkyway` — Gaia DR4 Milky Way
- `fabricioslv/omnimind-sdss-parquets` — SDSS
- `fabricioslv/omnimind-vera-rubin-euclid-parquets` — Vera Rubin / Euclid
- `fabricioslv/omnimind-gwosc-o4-public` — ondas gravitacionais GWOSC O4
- `fabricioslv/omnimind-desi-dr1-public` — DESI DR1

### Admissibilidade, Telemetria do Kernel & Evidências
- `fabricioslv-omnimind/omnimind-admissibility-experiment-data` — banco canônico + 20 Parquets integrais (base de todos os scripts em `scripts/admissibility_audit/`)
- `fabricioslv/omnimind-retired-bodies-public-summary` — sumários públicos do ciclo de vida do kernel
- `fabricioslv/omni-worker-evidence` — evidências públicas do worker

---

## 3. O que Permanece Privado (e Por Quê)

Os repositórios abaixo são privados por conterem livros/PDFs de terceiros com direitos autorais ou backups operacionais completos de runtime:
- `fabricioslv/omnimind-acervo-vetorizado` (índice FAISS/SQLite derivado de acervo bibliográfico privado)
- `fabricioslv/omnimind-acervo-livros` (livros e papers privados + seus Parquets 384D)
- `fabricioslv/neuro-system-engineering-mathematics` (coleção privada de artigos/PDFs de neuroengenharia)
- `fabricioslv/omnimind-private-cold` (backups frios de campanhas brutas)

---

## 4. Como Montar o Seu Próprio Acervo (`BYO-Acervo`, 384D)

O `omni_worker` usa embeddings densos de **384 dimensões** (`sentence-transformers/all-MiniLM-L6-v2` para o índice FAISS de acervo e `tardellirs/colibri-embed-ptbr` para memórias PT-BR). Para montar seu próprio acervo local:

1. **Organize seus documentos** (`.txt`, `.md`, `.pdf` livres ou próprios) em um diretório local (ex.: `/caminho/meus_docs/`).
2. **Vetorize no formato canônico 384D** usando o pipeline do repositório:
   - Consulte [`scripts/acervo_vectorize/vectorize_acervo_canonical.py`](../scripts/acervo_vectorize/vectorize_acervo_canonical.py) para gerar os Parquets 384D + `acervo_manifest.sqlite` + `acervo_index.faiss`.
3. **Aponte `OMNI_ACERVO_DIR`** antes de subir o worker:
   ```bash
   export OMNI_ACERVO_DIR=/caminho/meu_acervo_vetorizado
   bash scripts/start_omni_worker.sh
   ```
4. **Combine com os dados públicos bio/neuro/cross-domain**:
   ```python
   from huggingface_hub import snapshot_download
   snapshot_download("fabricioslv/omnimind-neuro-bio-parquets", repo_type="dataset", local_dir="./data/public_neuro_bio")
   ```
   A partir daí, o `omni_worker` opera integralmente sobre o **seu acervo + os datasets públicos abertos**, com exatamente a mesma telemetria `cb_eval`, Gate Cognitivo 3a-O e steering vetorial 15D (`POST /erika/steer/load`).
