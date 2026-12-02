# AGY_FIX_RESULT — Blanket Empírico: Binarização, TPM de Dados Reais, Φ + Controle Nulo

**Data:** 2026-12-02  
**Spec:** [`BRIEF_AGY_FIX.md`](file:///content/omni_worker/staging/audit_markov_blanket_20261202/BRIEF_AGY_FIX.md) & [`AGY_REPORT.md`](file:///content/omni_worker/staging/audit_markov_blanket_20261202/AGY_REPORT.md) §6  
**Convenção epistêmica (`AGENTS.md` / OW-MATH-001):** `[DADO]` (verificado em arquivo/execução), `[DERIVADO]`, `[INTERPRETAÇÃO]`, `[LIMITE]`. Todo output do pipeline carrega `"label": "[EXP]"` e `"tpm_source": "empirical_<fonte>"`, nunca sendo rotulado como medida de consciência do worker.

---

## 1. Arquivos criados / atualizados

1. [`src/omni_coworker/psychoanalysis/worker_blanket_empirical.py`](file:///content/omni_worker/src/omni_coworker/psychoanalysis/worker_blanket_empirical.py) — único arquivo criado em `src/` (puro NumPy, sem `pyarrow`/`pandas`/`torch`; PyPhi opcional com shims `collections.abc` para Python 3.13 e fallback gracioso `"reason": "pyphi_unavailable"`).
   - Constantes de contrato: `RSN_NODES` (7 RSNs), `POLE_NODES` (10 polos), `NODE_SETS` (`"rsn7"`, `"rsn4_fep"`, `"poles10"`), `RSN_CONNECTIVITY_JUSTIFICATIONS`.
   - Funções de contrato: `quantile_thresholds`, `binarize` (banda morta / histerese de Schmitt), `segments_to_bitseqs` (descarta segmentos com `T < 8` em `logger.debug`, alinha e empilha em `(T, n_nodes)`), `estimate_joint_tpm` (contagem intra-segmento em indexação *little-endian* compatível com PyPhi + suavização `Dirichlet(dirichlet_eps)` + `meta{coverage, n_transitions, unreachable, per_state_counts}`), `state_by_node`, `connectivity_empirical`, `phi_null`, `compute_phi_empirical`.
   - Zero alterações em `src/omni_coworker/psychoanalysis/markov_blanket.py` ou qualquer outro arquivo de `src/`.
2. [`scripts/blanket_human_analysis.py`](file:///content/omni_worker/scripts/blanket_human_analysis.py) — script standalone executável que consome `omni_coworker.psychoanalysis.human_neural_data` (falha explicitamente via `SystemExit` com mensagem clara se ausente; sem stub) e `worker_blanket_empirical`, gerando [`data/dashboard/blanket_human_analysis.json`](file:///content/omni_worker/data/dashboard/blanket_human_analysis.json).
3. [`tests/test_worker_blanket_empirical.py`](file:///content/omni_worker/tests/test_worker_blanket_empirical.py) — suíte sintética pura (`np.random.default_rng`), cobrindo `NODE_SETS`, `quantile_thresholds` + `binarize` dead-band, descarte `T < 8` em `segments_to_bitseqs`, recuperação da transição dominante + `coverage` + `state_by_node` em `estimate_joint_tpm`, matriz `cm` FEP documentada, caminho `use_pyphi=False`, e caminho real `pytest.importorskip("pyphi")` validando `phi_null < phi` em sistema acoplado de 3 nós.
4. [`data/dashboard/blanket_human_analysis.json`](file:///content/omni_worker/data/dashboard/blanket_human_analysis.json) — artefato gerado pela execução real sobre os parquets fMRI e REM-EEG.

---

## 2. Decisões de conectividade (`connectivity_empirical`) documentadas

### 2.1 Partição FEP para RSNs (`rsn7` e `rsn4_fep`)

- **Hierarquia adotada (`[INTERPRETAÇÃO]`):**
  - **Sensoriais (External/Input):** `rsn_VIS`, `rsn_SMN`
  - **Atenção / Saliência (Blanket — Sensory):** `rsn_DAN`, `rsn_VAN`, `rsn_LIM`
  - **Controle Executivo (Blanket — Active):** `rsn_FPN`
  - **Modelo Interno / Generativo (Internal):** `rsn_DMN`
- **`NODE_SETS["rsn4_fep"]`:** `["rsn_VIS", "rsn_VAN", "rsn_FPN", "rsn_DMN"]` (1 representante de cada nível: sensorial → atenção/saliência → controle → DMN, permitindo `major_complex` exato em PyPhi no orçamento de segundos).
- **Auto-loops (`cm[i, i] = 1.0`):** persistência temporal intrínseca / autocorrelação hemodinâmica de cada macro-nó RSN.
- **Justificativa neurocientífica por seta direcionada (`src -> dst` em `RSN_CONNECTIVITY_JUSTIFICATIONS`):**
  - `rsn_VIS -> rsn_DAN`: Visual cortex feeds dorsal attention for visuospatial orienting (Corbetta & Shulman 2002).
  - `rsn_VIS -> rsn_VAN`: Visual transients trigger ventral salience reorienting (Corbetta & Shulman 2002).
  - `rsn_SMN -> rsn_VAN`: Somatomotor/interoceptive signals engage ventral salience detection (Menon & Uddin 2010).
  - `rsn_SMN -> rsn_LIM`: Somatomotor and autonomic afferents inform limbic affective valuation (Craig 2009).
  - `rsn_DAN -> rsn_FPN`: Dorsal attention relays prioritized sensory states to frontoparietal control (Vincent et al. 2008).
  - `rsn_VAN -> rsn_FPN`: Ventral salience network switches engagement toward frontoparietal control (Sridharan et al. 2008).
  - `rsn_LIM -> rsn_FPN`: Limbic motivational value biases frontoparietal policy selection (Pessoa 2008).
  - `rsn_VAN -> rsn_DMN`: Ventral salience gating mediates switching between external task and DMN (Menon 2011).
  - `rsn_LIM -> rsn_DMN`: Limbic affective signals modulate internal self-referential processing in DMN (Andrews-Hanna et al. 2014).
  - `rsn_FPN -> rsn_DAN`: Frontoparietal control exerts top-down modulation over dorsal attention gain (Cole et al. 2013).
  - `rsn_FPN -> rsn_VAN`: Executive control regulates ventral salience filtering (Corbetta & Shulman 2002).
  - `rsn_FPN -> rsn_SMN`: Frontoparietal executive policy drives somatomotor active inference (Friston 2010).
  - `rsn_FPN -> rsn_DMN`: Frontoparietal control regulates DMN engagement during internal mentation (Spreng et al. 2010).
  - `rsn_DMN -> rsn_FPN`: Internal generative priors in DMN inform frontoparietal executive planning (Smallwood et al. 2021).
  - `rsn_DMN -> rsn_LIM`: Autobiographical contextual priors in DMN update limbic predictions (Barrett 2017).
  - `rsn_DMN -> rsn_VIS`: Top-down generative feedback from DMN modulates visual cortex during imagery (Dijkstra et al. 2017).
- **Demais conjuntos (`poles10` / features EEG / custom):** sem prior anatômico esparso a priori, `connectivity_empirical` retorna `np.ones((n, n), dtype=float)`.

---

## 3. Saídas de testes e lint (`[DADO]`)

### 3.1 Pytest (`test_worker_blanket_empirical.py`)

```text
$ PYTHONPATH=src .venv/bin/python -m pytest tests/test_worker_blanket_empirical.py -x -q
.......                                                                  [100%]
7 passed in 19.89s
```
*(Execução anterior isolada sem carga paralela: `7 passed in 9.53s`.)*

### 3.2 Ruff check

```text
$ .venv/bin/ruff check src/omni_coworker/psychoanalysis/worker_blanket_empirical.py scripts/blanket_human_analysis.py tests/test_worker_blanket_empirical.py
All checks passed!
```

---

## 4. Execução real de `scripts/blanket_human_analysis.py` e dependência KILO (`[DADO]` + `[LIMITE]`)

- **Dependência do módulo KILO (`human_neural_data.py`):** **NÃO falta mais** — `src/omni_coworker/psychoanalysis/human_neural_data.py` foi entregue pelo agente KILO em paralelo, e o script rodou de ponta a ponta sobre os dois parquets reais sem stubs.
- **Resultados medidos no output [`data/dashboard/blanket_human_analysis.json`](file:///content/omni_worker/data/dashboard/blanket_human_analysis.json) (`[EXP]`):**
  - **fMRI `rsn4_fep`** (140 segmentos, 19.060 transições, `coverage = 1.0`, `0/16` unreachable, 15 estados iniciais únicos de 1º TR):
    - `control` (`n=70`): `phi_mean = 0.059127`, `phi_null = 0.0`, `phi_above_null = 0.059127`
    - `iNM` (`n=70`): `phi_mean = 0.061825`, `phi_null = 0.0`, `phi_above_null = 0.061825`
  - **fMRI `rsn7`** (140 segmentos, 19.060 transições, `coverage = 0.9375`, `8/128` unreachable, 40 estados iniciais únicos):
    - `[LIMITE]`: Em benchmark direto neste host, `pyphi.compute.major_complex` para 1 único estado de `rsn7` (`n=7`) excedeu `35s` (`timeout 35`). Por padrão, `blanket_human_analysis.py` estima TPM, `cm` e `phi_null = 0.0` para `rsn7` e pula `major_complex` em `n=7` (documentado no JSON em `pyphi_note`; passe `--rsn7-pyphi` para rodar offline).
  - **EEG `band_powers_tertiles`** (`p_delta`, `p_theta`, `p_alpha` binarizados em terços `1/3` e `2/3`, 6 sujeitos, 275.911 transições, `coverage = 1.0`, `0/8` unreachable):
    - `phi_mean = 0.063437`, `phi_null = 0.0`, `phi_above_null = 0.063437`, `major_complex = ["p_delta", "p_theta", "p_alpha"]`.
  - **EEG `sleep_state_transitions`:**
    - Labels verificados no parquet `rem_eeg_1hz_states.parquet`: `{0: "UNKNOWN", 1: "WAKE", 2: "UNKNOWN", 3: "NREM", 5: "REM"}` (275.911 transições).
    - Calculadas a TPM categórica `5×5` por `state_code`, a TPM `4×4` por categoria (`WAKE`, `NREM`, `REM`, `UNKNOWN`) e a projeção *one-hot* de 4 nós binários (`onehot_coverage = 0.2500`, apenas os 4 estados *one-hot* visitados; `phi` `[EXP]` por estágio entre `0.773167` e `0.799263` vs `phi_null = 0.0`).
