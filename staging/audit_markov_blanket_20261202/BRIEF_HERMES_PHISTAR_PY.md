# BRIEF HERMES — Módulo Python `phi_star_empirical` (Φ* gaussiano, numpy puro)

## Contexto

Φ* gaussiano (Oizumi et al. 2016) mede informação integrada em sinais
CONTÍNUOS via covariância — sem binarização, sem TPM, sem teto exponencial.
É a camada barata que acompanha os blankets binários IIT existentes.
Sua fatia é o **módulo Python de referência** (numpy puro — funciona sem Rust;
o binding Rust de outro agente depois oferecerá o fast path com paridade).

## Entregáveis

1. **`/content/omni_worker/src/omni_coworker/psychoanalysis/phi_star_empirical.py`**
2. **`/content/omni_worker/tests/test_phi_star_empirical.py`**

NÃO edite nenhum outro arquivo.

## Contrato matemático EXATO (idêntico ao núcleo Rust de outro agente — paridade é testada)

Dada matriz de covariância Σ (n×n numpy) de sinais contínuos z-scored, e
`side_a` (índices do lado A; lado B = complemento):

```
Σ'   = Σ + 1e-6 · I_n
phi_star(Σ, A) = 0.5 * ( logdet(Σ'_AA) + logdet(Σ'_BB) − logdet(Σ') )
```

- logdet via `np.linalg.slogdet` (ou cholesky `np.linalg.cholesky` + 2·Σlog(diag)).
  Se det ≤ 0 ou não-PD → retorne `float("nan")` (nunca raise por degenerescência).
-cov entrada pode ser array ou lista; valide formato, retorne NaN em shape errado.

## API pública obrigatória

```python
def zscore(series: Mapping[str, Sequence[float]]) -> dict[str, np.ndarray]
    # cada coluna → média 0, std 1; std==0 ou NaN → coluna vira NaN (marcar p/ drop)

def covariance_matrix(series, min_samples: int = 30) -> tuple[list[str], np.ndarray]
    # alinha colunas válidas (drop NaN rows? NÃO — exige comprimento igual;
    #   callers devem passar séries já limpas), drop colunas zero-variance,
    #   retorna (nomes, cov n×n). Raise ValueError se < min_samples ou <2 nós.

def phi_star_gaussian(cov: np.ndarray, side_a: Sequence[int]) -> float
def phi_star_mip(cov: np.ndarray) -> tuple[float, list[int]]
    # min sobre bipartições com nó 0 em A; n>10 → ValueError

def surrogate_null_phi_star(
    series: Mapping[str, Sequence[float]], k: int = 16
) -> tuple[float, float]
    # deslocamento circular determinístico por nó e réplica:
    #   step = max(1, T // (n * k)); offset(node_i, rep_r) = ((i+1)*(r+1)*step) % T
    # para cada réplica r in 0..k-1: roll circular de cada coluna por offset
    #   (roll TODOS os nós — preserva autocorrelação marginal, destrói alinhamento
    #   temporal cruzado), recomputa cov → phi_star_mip.
    # retorna (media, std) dos k valores. Determinístico: sem RNG.

def compute_phi_star_report(
    series: Mapping[str, Sequence[float]],
    *,
    layer: str,
    windows: tuple[int, int] | None = None,   # (size, step); default (480, 240)
    null_k: int = 16,
) -> dict
    # relatório JSON-ready completo (schema abaixo)
```

## Schema do relatório (compatível com `blanket_snapshot._walk_phi_nodes`)

O scanner de snapshots detecta dicts com `"phi"` numérico ou `"phi_mean"`.
Emita:

```json
{
  "generated_at": "ISO-8601 UTC",
  "label": "[EXP]",
  "measure": "phi_star_gaussiano",
  "tpm_source": "continuous_covariance_empirical",
  "layer": "system|service|...",
  "nodes": ["...nomes..."],
  "n_samples": 4367,
  "dropped_zero_variance": ["..."],
  "windows": [
    {"window": [i0, i1], "phi": float, "phi_null": float,
     "phi_above_null": float, "mip_cut": "A=nó1+nó2|B=nó3+...",
     "major_complex": ["todos os nós"], "n_nodes": int}
  ],
  "overall": {"phi_mean": float, "phi_null_mean": float,
              "phi_above_null_mean": float, "mip_cut": "...",
              "major_complex": [...], "n_windows": int,
              "phi_star_mip_full": float, "cut_full": "..."}
}
```

- `phi_above_null`: float 1.0/0.0 (NÃO bool — o schema parquet espera número).
- `mip_cut`: string legível `"A=hw_cpu+hw_ram|B=resto"` usando NOMES dos nós.
- `major_complex`: lista com TODOS os nomes de nós (o complexo avaliado é o sistema inteiro;
  o MIP é o corte — documente isso no docstring).
- Se <2 janelas válidas → `windows: []` e `overall.phi_mean: null` com `"reason"`.
- Toda cov de janela usa somente amostras completas; janelas com <min_samples → skip.

## Convenções do repo (obrigatório)

- Docstrings/comentários em inglês; tags epistêmicas `[EXP]`/`[DADO]`/`[LIMITE]`
  onde couber (ver `worker_blanket_empirical.py` como referência de estilo).
- `from __future__ import annotations`, type hints, logging module-level.
- Sem dependências novas: numpy + stdlib apenas.
- `[LIMITE]` documentar: Φ* gaussiano assume linearidade/Gaussianidade — é proxy,
  não IIT-3.0 exato; janela finita → viés de estimativa de cov.

## Testes obrigatórios (`test_phi_star_empirical.py`)

1. Identidade → phi_star 0 em qualquer corte; bloco-diagonal → ≈0.
2. Correlação conhecida → valor analítico (derive no comentário).
3. `phi_star_mip` acha o corte certo em matriz 4×4 plantada; n>10 → ValueError.
4. `surrogate_null_phi_star` determinístico (2 chamadas = mesmo resultado),
   e null < phi em série correlacionada plantada.
5. `compute_phi_star_report` com série sintética → schema completo, janelas
   contadas, phi_above_null numérico.
6. Cov degenerada → NaN, nunca exceção.

## Verificação

```bash
cd /content/omni_worker
PYTHONPATH=src .venv/bin/python -m pytest tests/test_phi_star_empirical.py -x -q
.venv/bin/ruff check src/omni_coworker/psychoanalysis/phi_star_empirical.py tests/test_phi_star_empirical.py
```

## Restrições

- NÃO commite. NÃO edite `markov_blanket.py` nem outros módulos.
- Escreva `staging/audit_markov_blanket_20261202/HERMES_PHISTAR_RESULT.md`
  com: arquivos, saída dos testes, desvios do contrato.
