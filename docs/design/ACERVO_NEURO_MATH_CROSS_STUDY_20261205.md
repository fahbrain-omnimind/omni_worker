# Relatório síntese — acervos locais × integração omni_worker
*Somente leitura: nenhum arquivo foi criado ou alterado (`git status` só mostra `scripts/fetch_and_parquet_cosmo_audio.py` já não rastreado antes desta sessão).*

---

## 1. Inventário real

### 1.1 `data/study_datasets/neuro_system_engineering_mathematics`
- **[DADO]** 4.812 arquivos no total; **1.603 fora de `.cache/`** (3.209 são cache de download HF `fabricioslv/neuro-system-engineering-mathematics`) — bate exatamente com o número citado: 772 PDF + 772 `.txt` + 21 experimentos + 14 `graphs_rich` + 7 `processed` + 7 `vectors_chunks` + 6 `graph_math` + 1 manuscript + `audit.csv` + `txt.tar.gz` + `.gitattributes`.
- **[DADO]** 772 PDFs = 2,09 GB / 40.309.523 chars / 10.185 páginas (audit.csv); **771 obras indexadas** (`processed/index.json`; 1 PDF sem entrada); **30.775 chunks / 7.584.370 palavras** (`processed/chunks.jsonl`).
- **[DADO]** Vetores 384D: `embeddings_384.npy` (30.775×384 f16), `doc_embeddings` 771×384, `concept_embeddings` 4.067×384.
- **[DADO]** Temas: **20 áreas** (`graphs_rich/AREAS_expansao.md`) — IA/ML 265 obras, Visão/Robótica 60, Psiquiatria-Estresse 52, Cibersegurança 52, Neurociência 40, Dor-Neuroimunologia 31, Neuroimagem/Bioengenharia 24, Grafos-Hipergrafos 24, Controle 8, Matemática (2), Física, Astronomia etc. **14 clusters doc** (C0–C13) e **6 clusters** (253/176/131/108/89/11 = 768 obras). **155 periódicos** distintos (dominantes: Procedia Computer Science ≈400, Cyber Security and Applications, Neurobiology of Stress, Current Opinion in Behavioral Sciences, Neuroscience Informatics, Computational and Theoretical Chemistry).
- **[DADO]** `graph_math/`: **35 capítulos** (Kaplan 10 + Kreyszig 25), **620 unidades** matemáticas, **72 papers** vinculados; `math_graph` 958 nós/6.091 arestas; `math_hypergraph` 228 nós/512 hiperarestas; conceitos com pré-requisitos e localização página-a-página (PageRank por área).
- **[DADO]** `experiments_20261117/` = 6 suítes / 21 arquivos: `henry_obleser` (EEG 67 canais ≈710k amostras @500 Hz, sujeitos 101/17/18b/19/20/21b/22/23b, condição AM), `bha2` (15.633 genes × 183/391/568 ROIs, 136 sujeitos), `bican_aligned` (19 volumes alinhados + trajetórias LPC), `codex_p2d` (painel de canais), `barseq_p2b` (114 genes control vs. enucleated, ≈1,3M neurônios/cérebro, QC 82%), `p2_results` (tortuosidade geodésica em Allen/cellxgene; **sensibilidade de peso no disco de Poincaré**; crosswalk 15.633 genes).

### 1.2 `data/study_datasets/omnimind_acervo_livros`
- **[DADO]** 6 parquets 384D (1,57 GB) + `acervo_livros_manifest.sqlite` (86 MB) + 6 manifests JSON + 2 status JSON.
- **[DADO]** **557.088 chunks** (parquet) vs **556.858** (`chunks_metadados`) → Δ **+230** [DERIVADO]; **1.177 documentos** (850 `ok`, 327 `sem_texto`), **852 títulos distintos**, **442.728.492 chars**, mediana 796 chars/chunk (min 81, máx 800); `vector` = `list<double>` 384 **L2-normalizado** (‖v‖=1,0).
- **[DADO]** Por lote (docs/chunks): `129_livros_fundamentais` 129/152.193 · `180_obras_cientificas` 178/149.335 (176 títulos) · `lote2_papers_zenodo` 326/121.704 · `lote3_livros_datasets` 74/73.312 · `lote4_bioelectronics` 99/58.670 · `hodowanec_cosmology` 371/1.874.
- **[DADO]** Manifests: 129 livros = 8,33 GB (HF `fabricioslv/omnimind-acervo-livros`); 180 obras com **9 catálogos** (01 Matemática/Combinatória, 02 Física-Spinors, 03 Química Mellor, 04 Biofísica Eletrostática, 05 Processos de Não-Equilíbrio, **06 Neurofisiologia-Psicanálise-Somática**, 07 História da Ciência, 08 Literatura, 09 Outros); lote4 = Szent-Györgyi bioeletrônica + Inyushin bioplasma + Rex Research + terras raras (30 itens); Hodowanec = rhysmónica, r₀=1,2e28 cm, ruído 1/f.
- **[DADO]** Frequência em `conteudo_chunk` (557.088 linhas, scan 38 s): freud **5.429** (lote2 2.766 + 180 obras 2.522), psychoanal 2.601, lacan 1.563, manifold 3.612, topology 2.555, free energy 1.127, poincaré 480, dendrit 429, bayesian 437, hypergraph 422, dirichlet **143**, markov blanket **50**, active inference 48, predictive coding 25, kuramoto **14**, participation ratio 9. Também: bion 837, winnicott 186, nasio 139, klein 1.524 (ambíguo: Felix/Klein), transference 142, free energy principle 34, metastab 437.

### 1.3 `/content/acervo_vetorizado`
- **[DADO]** `acervo_manifest.sqlite`: **15.932 files / 15.973 docs / 2.402.192 rows** (snippet 200 chars, 0 vazio); `acervo_index.faiss` = **IndexHNSWFlat dim 384, ntotal 2.402.192** (4,34 GB; carrega via `IO_FLAG_MMAP` em 18 s); `acervo_hypergraph.sqlite`: **610.040 nós** (578.000 chunk, 15.973 doc, 15.932 file, 135 area) / **705.586 arestas** (657.749 `similar_to` com peso 0,9–1,0; `is_file`/`in_area`/`has_file`).
- **[DADO]** Domínios (CNPq): **Psicanálise 1.684 docs / 1.325.654 chunks**, Psicologia 348/432.650, Multidisciplinar 90/159.331, reports_runtime 6.882/58.591, astro_sources 38/56.154, Matemática 16/29.216, Medicina 15/44.983, Química 11/30.861, Filosofia 1/3.025, Fisiologia 2/2.366 + ~110 áreas-árvore de diretórios.
- **[DADO]** Nos snippets: freud **80.443**, lacan 21.900, psychoan 12.132, poincaré 414, dendrit 319, manifold 293, markov blanket 69, free energy 61, integrated information 54, global workspace 17, kuramoto 30, dirichlet **5**.
- **[DADO]** `memtrias_ai` já consome este acervo (MiniLM-L6-v2 → faiss → `rows`), com docstring de licença: *uso interno, nunca escrever, snippets não publicáveis*.
- **[LIMITE]** Inconsistências: `sum(n_chunks)`=2.353.922 vs rows 2.402.192 (Δ 48.270); nós `chunk` do hipergrafo = 578.000 (24% das rows); `acervo_docs_report.json` (11.634 files / 136.539 chunks, doc_id 15796–27429) vs soma atual nesse intervalo = 148.467 (Δ 11.928) → relatório parcial/desatualizado.
- **[DADO]** Interseção de `nome_arquivo` com `omnimind_acervo_livros` = **100 arquivos** → os dois corpora são essencialmente disjuntos (o FAISS de 2,4M **não** indexa os 850 livros/papers dos parquets).

---

## 2. Fundamentos presentes nos acervos ↔ integração Sistema+Kernel+Chassi+Malha+LLM

**Matemática (`graph_math`) → telemetria e steering**
- **[DADO]** Álgebra linear/autovalores (Kaplan cap.1 46u; Kreyszig 7/8/20) e "orthogonal matrix/unitary/hermitian" no grafo ↔ **projeção 15→`d_model` semi-ortonormal (QR, seed 42)** de `/erika/steer/load` (`erika_gguf_server.py:528-615`) e SVD por camada de `_compute_mps_from_vecs` (`:240`: `chi_eff=exp(H)`, `ipr`, `pr_traj`, `bond_dim`=44).
- **[DADO]** Fourier/séries ortogonais (Kaplan cap.7; Kreyszig cap.11) + PDE/estabilidade (Kaplan 10; Kreyszig 4/21 "phase plane, stability") ↔ métricas **MPS/espectral do cb_eval** e ao gate dendrítico `contract_drift > 0.35` (`kernel_hooks/ablation_modulator.py:523`).
- **[DADO]** Probabilidade/estatística (Kreyszig cap.24–25: distribution, variance, sampling, confidence interval) ↔ **TPM com suavização de Dirichlet** (`worker_blanket_empirical.estimate_joint_tpm(dirichlet_eps=0.5)`, com avaliação temporal held-out 70/30 `[F-13]`), usada por `system_blanket`, `service_blanket`, `blanket_calibration`.
- **[LIMITE]** A palavra "Dirichlet" quase não tem lastro textual: 5 ocorrências em 2,4M snippets do acervo_vetorizado (143 nos parquets, 83 no neuro) → o acervo **não** sustenta explicitamente a escolha do smoothing, só o arcabouço probabilístico geral.

**Engenharia de sistemas neurais → Kernel/Chassi/loops**
- **[DADO]** 8 obras de *Teoria de Controle e Sistemas Dinâmicos* (MPC, controle adaptativo, consenso multi-agente, event-triggered, Kalman — títulos presentes em `txt/`) + 24 obras de *Neuroimagem e Bioengenharia Neural* (memristores, neuromorphic) ↔ modulação de fechamento de loop (cognitive_gate, ablation_modulator INRC/Kuramoto, scheduler com "percepção = sinais MPS", `kernel_daemon/scheduler.py:158,203`).
- **[DADO]** Séries reais em `experiments_20261117` (EEG 67ch@500Hz; transcriptômica 15.633 genes; bar-seq control/enucleated) e `p2c_poincare_weight_sensitivity.parquet` ↔ lado **empírico** do `markov_blanket.py` (crença μ em disco de Poincaré via Möbius) e do `system_blanket` (TPM de transições reais por ciclo).
- **[DADO]** Neurociência de conteúdo ligada ao chassi/qualia: theta-gamma coupling, cerebellar timing, sensorimotor foundations of self-consciousness, DMN, estresse/FKBP5 (clusters 1/13, C12/C13); "dendrit" em 132 chunks (plasticidade sob estresse).
- **[LIMITE]** "Kuramoto" = 0 no corpus neuro e 14 nos parquets; "giseli"/"hertfordshire"/"de sousa" = 0 → **a tese da camada dendrítica (Giseli de Sousa 2012/2015) não tem fonte neste acervo**; "global workspace" = 3 e "integrated information" = 2 no corpus neuro.

**Malha psicanalítica + LLM**
- **[DADO]** Base textual para FreudNet/LacanGraphNet/`mesh_464d.py` e para o vetor afetivo 28D: **1.325.654 chunks de Psicanálise** + 432.650 de Psicologia (acervo_vetorizado) e ≈8,0k chunks freud/lacan/bion nos parquets (catálogo `06_Neurofisiologia_Psicanalise_e_Somatica`).
- **[LIMITE]** As 15 faces do steering (`phi, maat, aleph, zeta, lambda, psi, sigma, omega, gamma, plit, axe, epsilon, isfet, rekh, seshet`) são lexemas soberanos sem correspondência semântica verificada no corpus; o próprio `DENDRITIC_DODECATIAD_MESH_MAP_CATALOG_INTERVENE_20261205.md` declara a lacuna: **não há mapa hidden/camada → setor s01..s15** (após W as faces se misturam).
- **[DADO]** Espaço comum de embedagem: **os três acervos usam 384D** (`all-MiniLM-L6-v2` no cache) → mesclagem sem re-embedding é viável.

---

## 3. Três cruzamentos concretos e testáveis (acervos × `erika_gguf_server`)

**C-1 — Índice conjunto 384D dos 3 acervos → retrieval com telemetria cb_eval**
- [DADO] alvos: 2.402.192 rows + 557.088 chunks + 30.775 chunks (≈2,99M vetores, todos 384 L2); hoje `acervo_search` só enxerga `acervo_vetorizado` e **`OMNI_ACERVO_DIR` não está no ambiente → retorna `[]`**.
- Teste: 30 queries pré-registradas (10 clínicas/psicanálise, 10 eng. neural/EEG, 10 espectral/matemática); NDCG@10 por acervo; injetar top-3 como system-`[acervo]` no `POST /v1/chat/completions` de 8098 (26B) e 8099 (E4B), lendo `telemetry.mps_layer/motor_layer` (`chi_eff_mean`, `ipr`, `pr_traj`, `contract_drift`, `unique_ratio`).
- Falsificação: Δ entre "contexto acervo" e "contexto placebo (snippets embaralhados) " dentro de ±0,05 (χ_eff) e ±0,02 (cosine) — bounds do Protocol A de `docs/design/LEXEME_VECTOR_STEERING_DESIGN_20261205.md` ⇒ efeito nulo.

**C-2 — Steering 15D alimentado por kNN no acervo, com shams**
- [DADO] derivar cada face 15D como resumo kNN (MiniLM 384) sobre chunks de Freud/Lacan/Bion e matemática espectral; carregar via `POST /erika/steer/load` com `sham_mode ∈ {none, permute_faces, random_norm_matched}`, 4 braços × 10 réplicas, `norm_clip` fixo.
- **[LIMITE]** as rotas `/erika/steer/*` foram commitadas em `594d968` (14:11Z), mas os servidores 8098/8099 subiram 11:27Z/11:26Z → hoje retornam **404** (`GET /erika/steer/status`); exige restart do processo (não feito: modo somente leitura).
- Medidas: deslocamento semântico na resposta, deltas cb_eval, gate 3a-O (`pr_traj≥3.5`, `chi_eff≥4.0`, `ipr≥0.0017`) e `contract_drift`; falsificação por equivalência real-vs-`permute_faces` (efeito de norma, não de face).

**C-3 — TPM de Dirichlet/Φ calibrada por séries reais do acervo neuro-experimental**
- [DADO] fontes: `henry_obleser` (67ch×~710k×500Hz), `bha2` (15.633 genes × ROIs), `barseq_p2b` (114 genes control/enucleado) como séries binarizáveis; aplicar `estimate_joint_tpm(dirichlet_eps=0.5)` + avaliação held-out (`worker_blanket_empirical`, `[F-13]`) e comparar Φ/estrutura com o blanket real do worker (`system_blanket`), usando surrogates embaralhados como controle negativo; ponte hiperbólica via `p2c_poincare_weight_sensitivity` × `markov_blanket.py`.
- Falsificação: se Φ e sobreposição de estados do blanket do worker não diferirem dos surrogates, a TPM não capta estrutura causal (o resultado `[EXP]` cai para nulo).

---

## 4. Correções de caminho/estado encontradas [DADO]
- `scripts/audit_acervo_coherence.py` aponta `LIVROS_DIR=/content/acervo_livros` e `scripts/autonomous_dual_brain_study.py` aponta `/content/neuro_system_engineering_mathematics` — **ambos não existem** (dados migraram para `data/study_datasets/…`) → auditorias nesses scripts leem vazio.
- Não há ferramenta de busca sobre os 6 parquets (só o gerador `scripts/acervo_vectorize/vectorize_acervo_canonical.py`) [LIMITE].
- `acervo_search` chama `faiss.read_index` **sem mmap** → carrega ≈3,7 GB em RAM por chamada [DERIVADO].
