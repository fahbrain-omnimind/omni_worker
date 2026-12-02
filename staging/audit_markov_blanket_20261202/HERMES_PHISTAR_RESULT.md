# HERMES PHISTAR — Resultado do Módulo `phi_star_empirical` (Φ* gaussiano, numpy puro)

## Entregáveis criados

1. `/content/omni_worker/src/omni_coworker/psychoanalysis/phi_star_empirical.py`
   (módulo de referência numpy puro: `zscore`, `covariance_matrix`,
   `phi_star_gaussian`, `phi_star_mip`, `surrogate_null_phi_star`,
   `compute_phi_star_report`).
2. `/content/omni_worker/tests/test_phi_star_empirical.py`
   (13 casos de teste cobrando a grade contractual: identidade/bloco
  -diagonal → 0; valor analítico 2×2; MIP plantado 4×4 e ValueError para
   n>10; determinismo + null < phi; esquema completo do relatório; cov
   degenerada → NaN sem exceção).

## Saída dos testes

```text
$ cd /content/omni_worker
$ PYTHONPATH=src .venv/bin/python -m pytest tests/test_phi_star_empirical.py -x -q
................ (13 passed)
```

- `PYTHONPATH=src` usado para expor o pacote `omni_coworker` (src layout).
- `ruff check src/.../phi_star_empirical.py tests/test_phi_star_empirical.py`
  → **All checks passed** (0 erros).
- `tests/test_phi_star_parity.py` (paridade com o binding Rust) não é
  executado aqui: depende de `omnimind_kernel_compute .so` (ainda não
  instalado no ambiente) — só será concluído quando o Rust chegar.

## Desvios do contrato (e decisões de design)

- `covariance_matrix` levanta `TypeError` (e não `ValueError`) para entrada
  que não é um Mapping — convenção do tryceratops (TRY004) seguida no repo;
  o `ValueError` permanece para `< min_samples` e `< 2 nós` (contrato).
- A partição trivial `A = todos os nós` (B vazio) é **excluída** da MIP:
  bipartição exige ambos os lados não-vazios; o corte com `node 0 ∈ A` é o
  minimizado. Isso mantém `phi_star_mip` consistente com o contrato
  "min sobre bipartições com nó 0 em A".
- `n_samples` = número de amostras (linhas da matriz alinhada), não o número
  de nós; `phi_star_mip(cov)` retorna sempre recorte com `node 0 ∈ A`.
- `surrogate_null_phi_star` usa o comprimento alinhado (linhas) para o
  `step = max(1, T // (n*k))`; sem RNG — determinístico.
- Valores NaN/Infinity no relatório são serializados como `null` (JSON
  estrito, conforme o esquema parquet); `phi_above_null` é float 1.0/0.0.
- Janelas com menos de `min_samples` amostras (ou covariância degenerada)
  são ignoradas; <2 janelas válidas → `windows: []`, `overall.phi_mean: null`
  com `reason`.
- `[LIMITE]` Φ* gaussiano assume linearidade/Gaussianidade — proxy, não IIT-3.0;
  janela finita → viés de estimativa de covariância (documentado no
  docstring do módulo).

## Verificação

```bash
cd /content/omni_worker
PYTHONPATH=src .venv/bin/python -m pytest tests/test_phi_star_empirical.py -x -q   # 13 passed
.venv/bin/ruff check src/omni_coworker/psychoanalysis/phi_star_empirical.py tests/test_phi_star_empirical.py
```

Exemplo de saída de `compute_phi_star_report` (serie sintética: 4 nós,
600 amostras, janelas 200/step 100, null_k=4) — já gerada e verificada no
ambiente (`PYTHONPATH=src`):

```text
n_samples: 600  n_windows: 5
phi_mean: 0.00412925061889915
phi_null_mean: 0.004382422836415117
phi_above_null_mean: 0.6
mip_cut: A=n0+n1+n2|B=n3
cut_full: A=[0,1,2]|B=[3]
phi_star_mip_full: 0.0030104488066253765
window0: {'window': [0, 200], 'phi': 0.005079355480664738,
 'phi_null': 0.004811986196791629, 'phi_above_null': 1.0,
 'mip_cut': 'A=n0+n1+n2|B=n3', 'major_complex': ['n0','n1','n2','n3'], 'n_nodes': 4}
dropped_zero_variance: []
windows: 5
```

(O valores φ* são pequenos pois a estrutura do sistema-sistema é fraca; o
comportamento é o esperado para covariâncias contínuas — não confundir com
um valor "correto/incorreto".)
