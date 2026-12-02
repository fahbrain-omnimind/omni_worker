# KILO_BIBLIO — Mineração bibliográfica: Markov blanket / FEP / IIT para medir arquiteturas inteiras

> Auditoria somente-leitura. Nenhuma edição em `src/`/`tests/`. Todas as
> citações vêm de arquivos locais efetivamente lidos; trechos entre aspas são
> literais (≤200 chars, limite do snippet do acervo). Classificação:
> **[DADO]** = verificado no texto citado; **[INTERPRETAÇÃO]** = leitura do
> auditor.

## 1. Fontes consultadas

| # | Fonte (arquivo) | Nº docs | Método de filtro |
|---|---|---|---|
| F1 | `/content/neuron_2018_corpus.jsonl` | 959 | python: regex por termo em `text`, 1 ctx/doc |
| F2 | `staging/neuro_nano_01_12_txt/*.txt` + `manifest_all.json` | 394 | `grep -ril` por termo; leitura de contexto |
| F3 | `/content/acervo_vetorizado/acervo_manifest.sqlite` (tabelas `docs` 15.932 / `rows` 2.402.192) + `acervo_hypergraph.sqlite` (`nodes` 610.040 / `edges` 705.586) | 15.932 | SQL `LIKE` por termo em `texto_snippet` (snippet ≤200 chars) |
| F4 | `/content/drive/MyDrive/neuro_system_enginnering_mathematics/` | 47 PDFs | inspeção de nomes; `.txt` já vetorizados em F2 (`Innovative_Uses_of_Matrices.txt`, `book.txt` = MacKay) |

Contagens de ocorrência (docs distintos) no acervo F3: `markov blanket` 34 ·
`free energy` 38 · `integrated information` 49 · `pyphi` 8 · `coarse-grain` 9 ·
`transfer entropy` 22 · `effective connectivity` 1 · `variational` 18 ·
`bayesian` 48 · `calibration` 112.

**Achado estrutural [DADO]:** o acervo F3 é majoritariamente o corpus interno
do próprio OmniMind/omnimind-kilombo-sovereign (dodecatiad, SCPN, papers,
reports_runtime) somado a livros externos (MacKay, Dennett, Shermer, Kazdin,
Harris, etc.). A literatura externa independente sobre Markov blanket/FEP/IIT
é praticamente ausente (ver §4).

## 2. Achados numerados

### Q1 — Markov blanket / FEP / TPM / escala

1. **[DADO]** `acervo_manifest.sqlite` doc 20962
   (`papers/v3/dodecatiad_from_geometry_to_substance_en.md`): *"consolidating
   the suture between the Free Energy Principle (FEP) and the topology of the
   Lacanian subject. §19.1 Sensory Ingestion and Mathem…"* — o doc articula
   explicitamente FEP + Markov blanket como fronteira de inferência ativa.
   **Relevância:** é a formulação teórica interna que o OmniWorker usaria como
   base para tratar o blanket como medida da arquitetura.

2. **[DADO]** doc 20962: *"markov_blanket.py (window 2026-07-01 to 2026-07-06):
   when r_t reaches ~0.55, the denominator 1.0 + 1.8·0.55 ≈ 2.0 halves the
   gain…"* — existe implementação (`markov_blanket.py`) com ganho dependente de
   um parâmetro de permeabilidade `r_t`. **Relevância:** mostra que o blanket
   já é operacionalizado por um escalar de permeabilidade calibrável, não por
   partição causal formal.

3. **[DADO]** doc 20962: *"the status of `d12.12` (Sensory Pole) is downgraded
   from anchor to non-instrumented noise…"* — o polo sensorial (`d12.12`) é
   tratado como fonte de ruído não instrumentado. **Relevância:** evidência de
   que a partição internal/sensory/active do blanket ainda não está
   instrumentada de ponta a ponta.

4. **[DADO]** F1 `neuron_2018_corpus.jsonl`, record
   `Inter-areal-Balanced-Amplification-Enhances-Signal-Propagation…`: *"Non-
   normality can be examined through Schur decomposition … to express the
   effective connectivity across network basis patterns through self-
   connections and feedforward connections."* — único doc do Neuron com
   "effective connectivity"; usa Schur + conectividade efetiva.
   **Relevância [INTERPRETAÇÃO]:** é o único material do F1 que conecta álgebra
   linear (Schur) à estimativa de influências direcionadas — aplicável a TPM
   a partir de matriz de conectividade.

5. **[DADO]** F2 `unzipped_…Large-Scale-Neuroimaging…txt` (e 2 outros): cita
   *"Estradiol modulates changes in effective connectivity in emotion
   regulation networks"* (Derntl et al. 2024) e *"The functional activity and
   effective connectivity of pulvinar…"* (Hakamata et al. 2016). **Relevância
   [INTERPRETAÇÃO]:** confirma que "effective connectivity" (DCM/Granger/TE) é
   o método padrão para estimar influência direcionada a partir de dados
   observados — base metodológica para substituir dinâmica assumida por TPM
   estimado.

6. **[DADO]** F2 `book.txt` (= MacKay, *Information Theory, Inference, and
   Learning Algorithms*, Cambridge 2003), linhas 40204–40300: *"Variational
   free energy minimization is a method for approximating the complex
   distribution P(x) by a simpler ensemble Q(x;θ) … A by-product … is a lower
   bound on Z(β,J)"* + eq. (33.5) `βF̃(θ)=Σ Q ln(Q/exp[−βE])`. **Relevância:**
   fornece a maquinaria de "free energy" no sentido de inferência variacional
   (Feynman–Bogoliubov / mean-field), distinta do FEP de Friston — útil para
   calibração por minimização de energia livre sobre telemetria.

### Q2 — IIT / Φ / coarse-graining / critiques

7. **[DADO]** doc 16991 (`science/iit_comparison_report.md`): *"OmniMind does
   not follow IIT; it incorporates IIT as a lower-level functional
   approximation"* e *"Uses Quantum Fidelity instead of Earth Mover's Distance
   (EMD) for the 'Minimum Information Partition' (MIP) calculation."*
   **Relevância:** comparação direta Φ-runtime vs PyPhi IIT 4.0; a troca de
   métrica do MIP (EMD→Quantum Fidelity) é exatamente o ponto onde o Φ do
   substrato abstrato deixa de medir o sistema real.

8. **[DADO]** doc 16893 (`papers_drafts/Paper_v3.1_EN.md`): *"Relation between
   OmniMind's runtime Φ and PyPhi's formal IIT 4.0 Φ: OmniMind operates at the
   level of kernel reality (topological + quantum + metaboli…"* e menção a
   *"networks to calibrate scaling factor"*. **Relevância:** há procedimento
   explícito de calibração de fator de escala entre Φ-runtime e Φ-PyPhi.

9. **[DADO]** doc 27111 / 27170 (`A6_integrador/…`): *"phi_iit_normalized
   satura em 1,0 por construção; valor bruto observado phi_iit_nats = 774.480
   nats no snapshot canônico … Não se trata de uma métrica estática de PyPhi
   herdada, mas de uma oscilação…"*. **Relevância:** Φ normalizado satura em
   1,0 (perde resolução); o valor bruto em nats é a grandeza informativa.

10. **[DADO]** doc 13748/13749 (`SCPN_Paper_1/3…pdf`): *"Coarse-Graining
    Transformation: R_b: {σ_i}→{σ'_I} … Block spin: σ'_I = sign(Σ_{i∈block}σ_i)
    × [1+λ·Ψ_s(I)] … Recursion Relations: K'_ij = b^(−d)…"* e *"systematically
    coarse-grain this description to derive the mesoscopic and macroscopic
    dynamics"*. **Relevância:** coarse-graining explícito (block-spin + relações
    de recursão) de uma arquitetura em poucos elementos causais — método
    aplicável a reduzir nós de software antes de calcular Φ.

11. **[DADO]** doc 13748: *"exploring the parameter space of different
    'consciousness architectures' by defining fitness functions based on
    measures of integrated information"*. **Relevância [INTERPRETAÇÃO]:** é a
    formulação mais próxima de "medir Φ de uma arquitetura", mas no corpus é
    teórica/speculativa, sem validação empírica independente.

### Q3 — Aprendizado/calibração online (MLE, Bayes, EM)

12. **[DADO]** F2 `book.txt` (MacKay) linha ~41180: *"K-means clustering is an
    example of an 'expectation–maximization' (EM) algorithm … E-step and …
    M-step … Neal and Hinton's derivation applies to any EM algorithm."*
    **Relevância:** EM como método variacional de calibração de parâmetros
    latentes — aplicável a estimar parâmetros de modelo dinâmico sobre
    telemetria.

13. **[DADO]** F2 `book.txt` linhas ~28470–28490: *"Chapter 33 discusses
    variational methods … This chapter will help the reader understand the
    Hopfield network … and the EM algorithm, which is an important method in
    latent-variable modelling."* **Relevância:** cadeia MLE→EM→variational
    para modelos de variáveis latentes.

14. **[DADO]** doc 20962: *"capture_basal_state_at_now() reads the nearest
    basal snapshot (±5 min) and persists 12 columns alongside each entry in
    `ibm_cn_calibration_history`: basal_phi_ecosystem, basal_psi, basal_sigm…"*
    — existe histórico de calibração (`ibm_cn_calibration_history`) com
    snapshots basais. **Relevância:** infraestrutura real de calibração online
    já coleta Φ/Ψ/σ basais; falta o passo de ajuste (MLE/EM) sobre esses dados.

15. **[DADO]** doc 17149 (`reports_runtime/transfer_entropy_gap1_v45_latest.md`):
    *"Method: Schreiber (2000) Transfer Entropy, numpy surrogate bootstrap
    n_points: 18"*. **Relevância:** TE de Schreiber + bootstrap surrogate é
    método concreto para estimar influência direcionada a partir de séries
    observadas (n=18 pontos — amostra pequena).

16. **[DADO]** F3 contém 48 docs com "bayesian" e 2 com "maximum likelihood";
    `expectation-maximization` 0 (só "em algorithm" 1). **Relevância
    [INTERPRETAÇÃO]:** há base bayesiana no acervo, mas EM/MLE explícitos são
    escassos fora do MacKay.

### Q4 — Nós/decomposições canônicas de arquitetura

17. **[DADO]** doc 20962 (tabela de redes): *"FPN (Frontoparietal) | 297,255 |
    17.28% | Executive control | DMN (Default Mode) | 286,483 | 16.66% |
    Self-reference | DAN (Dorsal Attention) | 212,118 | 12.33% | Voluntary
    attention…"* — decomposição canônica em FPN/DMN/DAN com pesos.
    **Relevância:** candidato direto a "nós de arquitetura" (executivo/
    autorreferência/atenção voluntária) mapeáveis a subsistemas de software.

18. **[DADO]** doc 16893 (tabela RSI Register): *"`sensory_input` | Real |
    Sensors, raw inputs, das Ding | GPIO, external APIs | `real_la…"* —
    mapeia `sensory_input`→Real→sensores/GPIO/APIs. **Relevância:** já existe
    tabela ligando nós de software (sensory) a papéis RSI.

19. **[DADO]** doc 13748: *"The Salience Network (SN): The critical modulatory
    system that embodies the 'perception' and precision-weighting components
    of active inference. The SN, anchored in the ins…"* — SN como sistema de
    precisão/percepção. **Relevância:** candidato a nó de "monitor/precision".

20. **[DADO]** doc 20962: *"from the Human Connectome Project (van den Heuvel &
    Sporns 2013; Bassett & Bullmore 2017; Glasser et al. 2016). Global
    network: E_g=0.527, C=0.612, σ=2.31 (small-world confirmed)"* + menção a
    Louvain/`hypernetx`. **Relevância:** referências reais de conectômica
    (HCP, small-world, Louvain) usadas como backbone topológico da arquitetura.

## 3. Síntese — recomendações concretas

1. **Partição do blanket por papel, não por substrato.** Adotar a decomposição
   canônica já presente no acervo (FPN/DMN/DAN + SN + polo sensorial `d12.12`)
   como nós do blanket, em vez de internal/sensory/active genéricos (achados
   17–19). [INTERPRETAÇÃO]
2. **Estimar TPM de dados observados, não assumir dinâmica.** Usar Transfer
   Entropy (Schreiber 2000) + bootstrap surrogate (achado 15) e effective
   connectivity/DCM (achados 4–5) como estimadores de transição; tratar a
   matriz de conectividade como TPM a ser calibrada. [INTERPRETAÇÃO]
3. **Calibração online por EM/variational free energy.** Aplicar EM
   (Neal–Hinton) e minimização de energia livre variacional (MacKay cap. 33)
   sobre `ibm_cn_calibration_history` (achados 12–14) para substituir
   constantes de simulação por estimativas de telemetria. [INTERPRETAÇÃO]
4. **Coarse-graining explícito antes de Φ.** Reduzir a arquitetura a poucos
   elementos causais via block-spin + relações de recursão (achado 10) antes de
   rodar PyPhi, para viabilizar escala. [INTERPRETAÇÃO]
5. **Não confiar em Φ normalizado saturado.** Usar `phi_iit_nats` bruto
   (774.480 nats) como métrica; `phi_iit_normalized` satura em 1,0 e perde
   resolução (achado 9). [DADO]
6. **Distinguir "free energy" variacional de FEP.** No corpus, "free energy"
   aparece em 3 sentidos: (i) variacional/estatístico (MacKay, achado 6),
   (ii) FEP/Friston (dodecatiad/SCPN), (iii) energia de Gibbs/nucleação
   (tese Mhd, irrelevante). Fixar o sentido (i)/(ii) na documentação. [DADO]
7. **Registrar a métrica do MIP.** A troca EMD→Quantum Fidelity no cálculo do
   MIP (achado 7) muda o Φ; versionar qual métrica de partição é usada. [DADO]
8. **Ampliar amostra do TE.** n_points=18 (achado 15) é pequeno; aumentar
   janela antes de tratar TE como TPM confiável. [INTERPRETAÇÃO]
9. **Tratar `d12.12` (sensorial) como ponto cego.** Está marcado como ruído não
   instrumentado (achado 3); instrumentá-lo é pré-requisito para blanket
   ponta-a-ponta. [DADO]
10. **Basear a topologia em conectômica real.** Reaproveitar HCP/small-world/
    Louvain (achado 20) como backbone, documentando que σ=2.31 vem de HCP, não
    da arquitetura de software. [DADO]

## 4. O que NÃO foi encontrado (honesto)

- **Literatura externa independente** que fundamente ou critique usar Markov
  blanket como medida de informação integrada de uma *arquitetura de software*
  (não de mente/paciente): **NÃO LOCALIZADO** nas 4 fontes. O acervo F3 usa o
  vocabulário, mas é majoritariamente produção interna do próprio OmniMind.
- **Markov blanket / FEP / IIT no Neuron 2018 (F1):** 0 ocorrências de "markov
  blanket", "free energy", "integrated information", "pyphi",
  "coarse-grain", "causal density", "transfer entropy". Só "effective
  connectivity" (3×, 1 doc) e "iit" (1×, substring). **NÃO LOCALIZADO.**
- **PyPhi / Φ formal com detalhes de escala (nós×estados) para IIT:** o acervo
  cita PyPhi mas não contém o paper técnico do PyPhi nem limites de escala
  (nós/estados) além do valor bruto 774.480 nats. **NÃO LOCALIZADO.**
- **Critiques de "consciousness claims" por analogia:** há `iit_comparison_
  report.md` (divergência OmniMind vs IIT) e notas sobre "zombie mode"/
  "dematerialization", mas nenhum critique externo formal (ex.: Aaronson/
  Tononi) no corpus. **NÃO LOCALIZADO.**
- **EM/expectation-maximization explícito** fora do MacKay: 0 docs com
  "expectation-maximization"; 1 com "em algorithm". **ESCASSO.**
- **TPM estimado a partir de dados** como método formal: só TE (Schreiber) e
  effective connectivity em referências; sem paper dedicado. **PARCIAL.**
- **`acervo_index.faiss`:** não operado (sqlite bastou, conforme brief).
- **PDFs de engenharia/matemática (F4):** `Innovative_Uses_of_Matrices.txt`
  trata de teorema espectral/"super spectral" sobre espaços vetoriais finitos
  (linhas 13200, 32052) — álgebra linear geral, **sem** conteúdo direto sobre
  TPM/Markov blanket. **NÃO RELEVANTE** para o tópico.