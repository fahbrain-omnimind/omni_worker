# FIX AGY — Blanket empírico: binarização, TPM de dados reais, Φ + controle nulo

## Contexto

Fase de implementação (auditoria em `staging/audit_markov_blanket_20261202/`;
leia AGY_REPORT.md §6 — sua própria proposta é a spec). O módulo clínico
`markov_blanket.py` NÃO muda. Você implementa o cálculo de Φ sobre
transições EMPÍRICAS de dados neurais humanos (fMRI RSNs/polos, REM-EEG).

## Arquivo a criar (único em src/)

`src/omni_coworker/psychoanalysis/worker_blanket_empirical.py`

Módulo PURO numpy (sem pyarrow/pandas/torch — os dados chegam como arrays).
Dependência OPCIONAL de pyphi com fallback gracioso.

### API (contrato — outro agente e testes consomem isto)

```python
RSN_NODES = ["rsn_VIS","rsn_SMN","rsn_DAN","rsn_VAN","rsn_LIM","rsn_FPN","rsn_DMN"]
POLE_NODES = ["pole_phi","pole_psi","pole_omega","pole_theta",
              "pole_upsilon","pole_xi","pole_zeta","pole_eta",
              "pole_kappa","pole_lambda"]
NODE_SETS = {"rsn7": RSN_NODES, "rsn4_fep": [...4 nós...], "poles10": POLE_NODES}

def quantile_thresholds(x: np.ndarray, lo_q: float = 0.35, hi_q: float = 0.65) -> tuple[float, float]
def binarize(x: np.ndarray, lo: float, hi: float) -> np.ndarray  # 0/1, dead-band
def segments_to_bitseqs(segments: dict[str, list[np.ndarray]],
                        thresholds: dict[str, tuple[float,float]],
                        node_order: list[str]) -> list[np.ndarray]:
    """Cada segmento → matriz (T, n_nodes) de bits. Segmentos com T<8
    são descartados (log debug). Retorna só os alinhados."""

def estimate_joint_tpm(bitseqs: list[np.ndarray], node_order: list[str],
                       dirichlet_eps: float = 0.5) -> tuple[np.ndarray, dict]:
    """Conta transições S_t→S_{t+1} dentro de cada sequência; suavização
    Dirichlet(dirichlet_eps) sobre contagens; retorna (joint 2^n×2^n,
    meta{coverage, n_transitions, unreachable, per_state_counts}).
    Meta DEVE incluir coverage = fração de estados com contagem>0."""

def state_by_node(joint: np.ndarray) -> np.ndarray
def connectivity_empirical(node_order: list[str]) -> np.ndarray:
    """cm[i][j]=1 se há acoplamento real plausível i→j. Para rsn7 use a
    partição FEP documentada: sensoriais→atenção→controle→DMN; documente
    cada seta com 1 linha de justificativa neurocientífica."""

def phi_null(joint: np.ndarray) -> float:
    """Φ sobre TPM marginal independente (tile das marginais de 1-passo)."""

def compute_phi_empirical(joint, sbn, cm, state, node_order,
                          use_pyphi: bool = True) -> dict:
    """Se use_pyphi e pyphi importável: major_complex → big_phi_iit3,
    major_complex nodes, mip_cut. Senão: retorna {"phi": None,
    "reason": "pyphi_unavailable"} — NUNCA quebra. Inclua sempre
    phi_null e phi_above_null = phi - phi_null."""
```

Regras epistêmicas: todo output carrega `"tpm_source": "empirical_<fonte>"`
e `"label": "[EXP]"`. NUNCA rotule como medida de consciência do worker.

## Script de análise (criar também)

`scripts/blanket_human_analysis.py` — standalone:
1. `from omni_coworker.psychoanalysis.human_neural_data import fmri_node_series, fmri_segment_meta, eeg_state_series` (esse módulo está sendo escrito em paralelo por outro agente — se ainda não existir, o script deve falhar com mensagem clara, NÃO criar stub).
2. Para rsn7 e rsn4_fep: thresholds por quantis globais (pooled), bitseqs,
   joint TPM, cm, phi_empirical para state = primeiro TR de cada segmento
   (agregado: média de phi por condição control vs iNM via meta).
3. EEG: binarize band powers (delta/theta/alpha) em terços; TPM de
   transições de estado_code (state_label já existe — use os 4-5 estados
   de sono como nós categóricos: rem/light/deep etc. — verifique labels).
4. Saída: `data/dashboard/blanket_human_analysis.json` + print resumo.

## Testes (obrigatório)

`tests/test_worker_blanket_empirical.py` — dados SINTÉTICOS apenas
(gerados com np.random.default_rng(seed)): sequences com correlação
conhecida → assert que estimate_joint_tpm recupera transição dominante;
binarize dead-band; phi_null < phi de sistema acoplado (construa TPM
acoplada simples); use_pyphi=False path; importorskip pyphi se testar o
path real.

Rodar: `PYTHONPATH=src .venv/bin/python -m pytest tests/test_worker_blanket_empirical.py -x -q`
E: `ruff check` nos seus arquivos.

## Entregável

`staging/audit_markov_blanket_20261202/AGY_FIX_RESULT.md`: arquivos,
decisões de cm documentadas, saídas de teste, o que falta para rodar o
script (dependência do módulo KILO).
