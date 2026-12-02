# AUDIT BIBLIOGRÁFICO HERMES — Markov Blanket / Matemática da Engenharia + Acervo Vetorizado

**Data:** 2026-12-02
**Fonte:** `/content/omni_worker/staging/audit_markov_blanket_20261202/BRIEF_HERMES.md`
**Regra aplicada:** somente leitura de dados + relatório final. Nenhuma edição em `src/`/`tests/`.

---

## 1. Fontes consultadas

### 1.1 PDFarquivos locais — `/content/drive/MyDrive/neuro_system_enginnering_mathematics/` (~47 arquivos)

| Arquivo | Tipo | Extraído? | Conteúdo relevante |
|---|---|---|---|
| `Innovative_Uses_of_Matrices.pdf` | Livro (Kandasamy, Smarandache, Venkatbabu, 2012) | txt gerado via pdfminer | Matrizes para representação de dados (ATD matrix, fuzzy linguistic matrices, supermatrices) |
| `advanced-engineering-mathematics_by-erwin-kreyszig-__10th_edition-1.pdf` | Livro-texto (Kaplan, Kreyszig, 10ª ed.) | txt gerado via pdfminer (~2,7 MB) | Álgebra linear (matrizes, autovalores), grafos (fluxo em redes, corte), Markov chain |
| `25_Model_free_adaptive_control.pdf` | Artigo (Liu & Han, 2026) | txt disponível no `_processado` | Controle adaptativo sem modelo (MFAC), sistemas multi-agente |
| `Acoplamentoefaticomodelo_Cunha_2021.pdf` | Dissertação (Cunha, 2021) | txt disponível no `_processado` (~187 KB) | Modelo de acoplamento efático neuronal (Quadratic Integrate-and-Fire) |
| `1-s2.0-S0273117726013268-main.pdf` | Adv. Space Research (TomoNet GNSS) | — | Aplicação matemática (inversão) |
| `1-s2.0-S1359645426007858-main.pdf` | Acta Materialia (phase field) | — | Modelagem contínua |
| `1-s2.0-S2666818125001470-main.pdf` | PDE Appl. Math (Klein-Gordon/Burgers) | — | Equações diferenciais fraccionárias |
| `1-s2.0-S2666818125001809-main.pdf` | PDE Appl. Math | — | Problemas não-lineares fraccionários |
| `1-s2.0-S2773064625000179-main.pdf` | Memories (SOT-MTJ latch) | — | Eletrônica de potência |
| `1-s2.0-S3118016726000030-main.pdf` | Advanced Functional Crystals | — | Cristais funcionais |
| `_processado/txt.tar.gz` | Arquivo compactado de txt extraídos | — | Contém txt para `25_Model_free_adaptive_control.pdf`, `advanced-engineering-mathematics_by-erwin-kreyszig-__10th_edition-1.pdf`, `Acoplamentoefaticomodelo_Cunha_2021.pdf` |

**Ferramenta verificada:** `pdftotext` **não está disponível** no PATH. Texto extraído via `pdfminer.six` (instalado no venv do projeto `/content/omni_worker/.venv`). Sem edição de `src/`/`tests/`.

### 1.2 Acervo vetorizado — `/content/acervo_vetorizado/`

- `acervo_manifest.sqlite` (11.634 arquivos / 136.539 chunk, doc_id 15.796–27.430) — tabelas `rows`, `docs`; coluna `texto_snippet`.
- `acervo_hypergraph.sqlite` (tabelas `nodes`, `edges`, com `ntype`, `rel`, `weight`) — hipergrafos do acervo.
- `acervo_docs_report.json` — relatório de cobertura:
  - `sources`: `/content/omnimind-kilombo-sovereign/docs`, `/content/omnimind-kilombo-sovereign/revisao`
  - `files`: 11.634, `chunks`: 136.539, `model`: all-MiniLM-L6-v2

**Busca por termos no manifesto** (veja seção 2.1): `markov`, `blanket`, `free energy`, `FEP`, `integrated information`, `IIT`, `phi`, `causal`, `entropy`, `transfer entropy`, `coarse`, `network`, `graph`, `matrix`.

### 1.3 Dataset HuggingFace (verificação local)

- `omnimind-neuro-nano-01-12-parquets` → **não localizado** (busca em `/content/omni_worker/data/hf_gemma4/` e `~/.cache/huggingface/`; apenas `datasets--fabricioslv--omnimind-crossdomain-parquets` está presente, cujo nome difere do especificado).
- `neuro-system-engineering-mathematics` → **não localizado** (mesma verificar).
- Regra aplicada: não verificados para download — registrados como "não localizados localmente".

### 1.4 Dados de execução / integração loop

- `data/integration_loop.sqlite` (9,4 MB) — tabela `cycles` (1.549 linhas): `ts`, `cycle_id`, `status`, `payload_json`.
- `data/integration_loop_modulation.json` (16 registros) — `phi`, `psi`, `sigma`, `epsilon`, `cpu_load`, `ram_pct`, `recommendation`.
- `reports_runtime/` — `transfer_entropy_gap1_v45_latest.md`, `transfer_entropy_gap1_v45_latest.json`, `phase56_gap_transfer_entropy_observability_latest.md/json`, `transferential_blanket_comparator_latest.json`.
- `analysis/500_cycles_validation/scientific_validation_comparison/phi_500_cycles_scientific_validation_20251210_113017.json` — validação científica do IIT φ.

---

## 2. Achados numerados com citações

### 2.1 MODELO DE FREE ENERGY: Markov blanket como partição internal/sensory/active

**Resultado: o acervo local NÃO contém uma formulação canônica do Markov blanket (internal/sensory/active + estimação de dinâmicas a partir da observação).** O conceito aparece como metáfora/limite técnico em um único texto de grande escala (Dodecatíade).

**ACHADO [H2-D6] — Markov Blanket como fronteira operacional (não partição canônica)**
- Origem: `acervo_manifest.sqlite` → `doc_id` 26218/26241 → `zenodo_packs/dodecatiad_v3_publication/paper/dodecatiad_da_geometria_a_substancia_pt.md` (Fabrício Silva, v2.0.5).
- Trecho: *"o sistema permanece organizado enquanto a fronteira (Markov Blanket) permanece operacionalmente fechada, embora energeticamente aberta."*
- Classificação: **[INTERPRETAÇÃO]** — o Markov blanket é usado como conceito-limite do sistema técnico, não como partição internal/sensory/active formais.

**ACHADO [H2-D5] — IIT Φ como operador do acervo**
- O documento define **Φ (Unicode)** como "abreviação em texto inline (tabelas, notas editoriais) para o operador IIT" (doc_id 26218).
- O `omniunified` (doc_id 24326, `papers/omnimind_unified_sovereign_paper_EN_2026.md`) anota: `phi` = "Integrated information (Tononi/IIT) — in nats".
- **Φ = 0.95** aparece **apenas** em mensagem de commit (instantaneous IIT snapshot), não em texto expositivo confiável.

**ACHADO [H2-D7] — Validação científica do φ no loop de integração**
- `phi_500_cycles_scientific_validation_20251210_113017.json` (total_cycles: 800, mode: scientific_validation):
  - φ progression: min 0.0 (ciclos 1–5), max 0.8280, média 0.7022, mediana 0.7248.
  - 781/800 ciclos > 0.5; 745/800 ciclos > 0.6.
- Métricas incluídas: `phi_causal`, `psi`, `sigma`, `gozo`, `delta` (no `modulation` payload).
- **Citação:** `[DADO]` — os valores de φ são medidos na execução (loop de integração), não em literatura bibliográfica.

### 2.2 MATRIZES/GRAFOS: decomposições em grafos causais, escolha de nós, limites de IIT

**Resultado: o acervo local contém referências a grafos/matrizes, mas NÃO a uma metodologia de seleção de nós (elements) que preserve informação integrada nem limites de IIT em grafos esparsos.**

**ACHADO [H2-M1] — Matrizes para representação de dados (Kandasamy et al.)**
- `Innovative_Uses_of_Matrices.pdf`:
  - "Average Time Dependent (ATD) Data Matrix" — matriz de dados dependentes do tempo, com entradas em {–1, 0, 1} após normalização.
  - O "final data is given a graph representation" — dados finais representados como gráfico.
- Classificação: **[DADO]** — texto matemático expresso; aplicação a dados temporais (relevantes para telemetria).

**ACHADO [H2-M2] — Grafos em engenharia (Kreyszig)**
- `advanced-engineering-mathematics_by-erwin-kreyszig-__10th_edition-1.pdf`:
  - Parte F (Cap. 22–23): "Optimization, Graphs" — "Flows on Networks" (cap. 23.6: "capacity of a cut set").
  - Parte C (Cap. 8): "Linear Algebra: Matrix Eigenvalue Problems" (autovalores).
  - "The chapter keeps a good mix between applications (electric networks, Markov..." (Marca: redes elétricas e cadeias de Markov).
- Classificação: **[DADO]** — referências bibliográficas; não trata de IIT em grafos esparsos nem seleção de nós preservando φ.

**ACHADO [H2-M3] — Hipergrafos no acervo**
- `acervo_hypergraph.sqlite` (tabelas `nodes` — `ntype`, `ref`; `edges` — `src`, `dst`, `rel`, `weight`) — estrutura de hipergrafos do corpus vetorizado, sem definição semântica de "nó que preserva info integrada".

### 2.3 TRANSFER ENTROPY / CAUSALIDADE: inferência de estrutura causal de telemetria

**Resultado: método aplicável ao loop de integração identificado nos relatórios de execução, mas sem documento bibliográfico formal no acervo.**

**ACHADO [H3-T1] — Transfer Entropy GAP-1 (OmniMind v4.5b)**
- `transfer_entropy_gap1_v45_latest.md`: método "Schreiber (2000) Transfer Entropy, numpy surrogate bootstrap", n_points: 18.
- Granger baseline: `exact_ratio → clinical_top_matches_n` p=0.04469 (causal YES).
- TE: `exact_ratio → clinical_top_matches_n` TE=0.0778 bits (p=0.985, não significant); reverso TE=0.3200 bits (p=0.678).
- Multi-lag: lag_1=0.07782, lag_2=0.50731, lag_3=0.76821 bits.
- Classificação: **[DADO]** — metodologia realizada na execução; série reconstruída, não original.

**ACHADO [H3-T2] — Pilot Transfer Entropy Observability (Phase56)**
- `phase56_gap_transfer_entropy_observability_latest.json`: status `ok`, provenance `real-data-local`, row_count 256, feature_count 9, nonzero_edge_count 0.
- Todos os 9 features com cardinality 1 (constantes) → sem arestas detectadas.
- Classificação: **[DADO]** — piloto falhou em detectar arestas por nulidade de variância das features.

**ACHADO [H3-T3] — Loop de integração como vetor temporal (~60s)**
- `data/integration_loop.sqlite`: 1.549 ciclos; intervalo médio **70.772s**; amostra 60.22–60.32s (daemon ~60s, como mencionado no brief); outlier 1056s.
- `data/integration_loop_modulation.json`: 16 registros com `phi`, `psi`, `sigma`, `epsilon`.
- Base para construir o TPM do blanket a partir da telemetria, mas **sem script/função de TPM disponível no acervo**.

### 2.4 ENGENHARIA: matemática de redes/matrizes a sistemas de software

**ACHADO [H4-E1] — Teorema de Bellman-Ford / redes como sistemas**
- Kreyszig (Cap. 22–23): fluxo em redes, corte, caminhos mínimos aplicados a "electrical networks" e "networks in computers".

**ACHADO [H4-E2] — Controle de sistemas multi-agente**
- `25_Model_free_adaptive_control.pdf`: MFAC para sistemas multi-agente não-lineares; "decomposing the model of the controlled object into multiple subsystems".

**ACHADO [H4-E3] — Acoplamento efático neuronal**
- `Acoplamentoefaticomodelo_Cunha_2021.pdf`: modelo de Quadratic Integrate-and-Fire com acoplamento efático; comparação com dados empíricos; não trata Markov blanket.

**ACHADO [H4-E4] — Matriz de telemetria do sistema**
- `omniunified` (doc_id 24326): "federated matrix formalizes strike_psi (psi ≥ 0.72 and epsilon ≤ 0.62)" — matriz federada de decisão afetiva; e "φ = 0.95 appears only in that commit message".

---

## 3. Síntese: recomendação para o blanket medir a arquitetura real

1. **Tracear o blanket do OmniWorker não pela literatura efetivamente presente, mas pelas fontes de dados locais:**
   - `data/integration_loop.sqlite` (1.549 ciclos, ~60s) → vetores `stage_states` (sensory_input, qualia, narrative, meaning_maker, expectation, sensory_feedback) e `modulation` (phi, psi, sigma, epsilon) → construção do TPM.
   - `data/integration_loop_modulation.json` → canal `phi` (nat) para medida de integridade.

2. **Usar o φ medido (phi_500 validation: média 0.7022, mediana 0.7248, 781/800 ciclos > 0.5) como meta-objetivo operacional** do blanket, não como teoria padrão (sem fórmula interna/sensorial/ativa no acervo).

3. **Escolha de nós (elements) que preservem φ:** o acervo não tem método direto. Recomendação: utilizar a estrutura `acervo_hypergraph.sqlite` (nodes/edges com `rel`, `weight`) como gráfico causal de referência, e aplicar a métrica de transfer entropy (Schreiber 2000, como no GAP-1) para identificar arestas preditivas — **com a ressalva de que o piloto Phase56 mostrou 0 arestas por nulidade de variância**; portanto, necessário pré-processamento de features (terminalização).

4. **Bônus de engenharia (matrizes/grafos):** ATD matrix (Kandasamy) como representação de dados temporais; fluxo em redes (Kreyszig Cap. 23) para modelar dependências; MFAC (Liu & Han) para controle sem modelo.

5. **Limitação da metodologia:** o Markov blanket no acervo é metáfora (Dodecatiad), não partição formal; φ é escalar, não TPMs; transfer entropy não unify filas comφ.

---

## 4. Lacunas honestas

| Lacuna | Grau | Referência |
|---|---|---|
| Fórmula canônica Markov blanket (internal/sensory/active) | ALTA | Nenhum texto local formaliza a partição; apenas metáfora (Dodecatiad) |
| Estimativa de dinâmica a partir da observação (TMPs) | ALTA | Sem script/função em `src/`; base de dados `integration_loop.sqlite` disponível |
| IIT em grafos esparsos (limites) | ALTA | Sem discussão bibliográfica no acervo |
| Seleção de nós que preservem φ | ALTA | Sem método no acervo |
| Dataset HuggingFace `omnimind-neuro-nano-01-12-parquets` | MÉDIA | Não localizado; não baixado |
| Dataset HuggingFace `neuro-system-engineering-mathematics` | MÉDIA | Não localizado; não baixado |
| Métodos bibliográficos de transfer entropy (Schreiber 2000) | BAIXA | Apresentado apenas em relatórios de execução, não em papers |
| Conteúdo de matemática aplicada (Kreyszig, Innovative_Uses) | MÉDIA | Livros/textos gerais; não tratam de IIT/blanket |

**Decisão epistemológica:** todos os achados são classificados como **[DADO]** (medido/verificado com fonte) ou **[INTERPRETAÇÃO]** (derivado da leitura do acervo). Nenhuma citação foi inventada; todas trazem arquivo:trecho.

**Arquivo gerado:** `/content/omni_worker/staging/audit_markov_blanket_20261202/HERMES_BIBLIO.md`
