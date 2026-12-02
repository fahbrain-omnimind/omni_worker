# BRIEF AGY — Binding PyO3 + maturin + análise Φ* fim-a-fim

## Contexto

Dois outros agentes trabalham em paralelo (NÃO dependa do código deles ainda —
contrato abaixo é fixo):

- **KILO**: núcleo Rust puro em
  `/content/Doxihewu-OmniMind-Kernel/src/kernel/kernel_compute/src/phi_star.rs`
  expondo `pub fn gaussian_phi_star(cov: &ArrayView2<f64>, side_a: &[usize]) -> f64`
  e `pub fn gaussian_phi_star_mip(cov: &ArrayView2<f64>) -> Result<(f64, Vec<usize>), String>`
  e declarando `pub mod phi_star;` em `lib.rs`.
- **HERMES**: `src/omni_coworker/psychoanalysis/phi_star_empirical.py` —
  implementação numpy de referência (`phi_star_gaussian`, `phi_star_mip`,
  `surrogate_null_phi_star`, `compute_phi_star_report`).

Sua fatia: **binding PyO3 + empacotamento maturin + script de análise +
testes de paridade**. Se o código do KILO ainda não existir quando você buildar,
escreva tudo e deixe o build para a integração do Devin — NÃO crie phi_star.rs.

## Contrato matemático (idêntico nos 3 lados)

```
Σ' = Σ + 1e-6·I ;  phi_star(Σ,A) = 0.5·(logdet Σ'_AA + logdet Σ'_BB − logdet Σ')
MIP = min sobre bipartições com nó 0 em A; n ≤ 10.
```

## Entregáveis

### 1. Binding Rust — `/content/Doxihewu-OmniMind-Kernel/src/kernel/kernel_compute/src/phi_star_py.rs`

```rust
#[pyfunction]
fn phi_star_gaussian_py(cov: Vec<f64>, n: usize, side_a: Vec<usize>) -> PyResult<f64>
// cov: matriz n×n row-major flattenada; valida n² == cov.len()

#[pyfunction]
fn phi_star_mip_py(cov: Vec<f64>, n: usize) -> PyResult<(f64, Vec<usize>)>
// retorna (melhor_phi, side_a) — converta Err(String) → PyValueError
```

- Chame `crate::phi_star::{gaussian_phi_star, gaussian_phi_star_mip}`.
- Exponha via `pub fn register(m: &PyModule) -> PyResult<()>` que faz
  `m.add_function(wrap_pyfunction!(phi_star_gaussian_py, m)?)?;` etc.
  — o Devin ligará `phi_star_py::register(m)?;` no `#[pymodule]` do lib.rs
  na integração (NÃO edite lib.rs).
- Docstrings PyO3 em inglês.

### 2. Empacotamento maturin — `/content/Doxihewu-OmniMind-Kernel/src/kernel/kernel_compute/pyproject.toml`

KILO_IIT_RS.md §5.4 já especifica o esqueleto maturin. Adicione:

```toml
[build-system]
requires = ["maturin>=1.4,<2.0"]
build-backend = "maturin"

[project]
name = "omnimind-kernel-compute"
requires-python = ">=3.12"
classifiers = ["Programming Language :: Rust", "Programming Language :: Python :: 3.12"]

[tool.maturin]
features = ["pyo3/extension-module"]
compatibility = "abi3"   # se funcionar; senão omita e documente
```

CUIDADO ABI: o `.so` atual já importa no Python **3.13** do
`/content/omni_worker/.venv`. PyO3 0.20 oficialmente suporta ≤3.12.
Estratégias a testar nesta ordem:
1. `PYO3_USE_ABI3_FORWARD_COMPATIBILITY=1 maturin build` + `pip install` no .venv
   → verificar `import omnimind_kernel_compute` em `.venv/bin/python` (3.13).
2. Se falhar: instalar maturin (`/content/omni_worker/.venv/bin/pip install maturin`)
   e buildar com `PYO3_PYTHON=/usr/bin/python3.12` num venv 3.12 descartável,
   depois copiar o `.so` para site-packages do .venv 3.13 — SÓ se importar.
3. Se nada funcionar: documente e deixe o binding pronto para build futuro;
   o módulo Python (HERMES) funciona standalone — NÃO quebre o que existe.

NÃO reinstale por cima do `.so` funcional até ter certeza que o novo importa.
Faça backup de `omnimind_kernel_compute.so` antes de qualquer overwrite.

### 3. Script de análise — `/content/omni_worker/scripts/phi_star_analysis.py`

Fim-a-fim sobre telemetria REAL:

- Reuse `system_blanket.extract_node_series()` e
  `service_blanket.extract_service_series()` (ambos retornam
  `(cycles, {node: [float]}, valid_mask)` com escalares CONTÍNUOS por ciclo).
- Para cada camada (system, service): monte `series` dict →
  `compute_phi_star_report(series, layer=..., windows=(480, 240), null_k=16)`.
- Junte num relatório:
  `{"generated_at", "label":"[EXP]", "measure":"phi_star_gaussiano",
    "layers": {"system": <report>, "service": <report>},
    "tpm_source":"continuous_covariance_empirical"}`
- Escreva `data/dashboard/blanket_phi_star_analysis.json` (NOME contém
  "blanket" — o `blanket_snapshot.scan_dashboard` varre `*blanket*.json`
  e alimenta os parquets; o schema dos sub-relatórios já é compatível).
- Após escrever, chame `blanket_snapshot.record_report()` para cada layer
  se a API permitir (ver `src/omni_coworker/psychoanalysis/blanket_snapshot.py`)
  — senão deixe o scan do pulse loop capturar.
- `--db` arg (default `data/shared_workspace.sqlite`), `--window/--step` args.
- Log progresso; imprima resumo phi/phi_null por layer no final.

### 4. Testes — `/content/omni_worker/tests/test_phi_star_parity.py`

- `pytest.importorskip("omnimind_kernel_compute")` no topo do módulo de teste
  (CI não tem o .so — mesmo padrão de `test_sovereign_ablation_and_kuramoto.py`).
- Se `phi_star_gaussian_py` não existir no módulo instalado → `pytest.skip`
  com mensagem (binding ainda não buildado).
- Casos: identidade 4×4 → 0; bloco-diagonal → ≈0; cov plantada 6×6 → comparar
  Rust vs `phi_star_empirical.phi_star_gaussian` (import do módulo HERMES —
  se ainda não existir, skip) em ≤1e-9; `phi_star_mip_py` vs `phi_star_mip`
  numpy no mesmo cov.
- Se `phi_star_empirical` não existir ainda → cubra só Rust vs valor analítico.

## Verificação

```bash
cd /content/Doxihewu-OmniMind-Kernel/src/kernel/kernel_compute
cargo check    # se phi_star.rs do KILO já existir
cd /content/omni_worker
PYTHONPATH=src .venv/bin/python -m pytest tests/test_phi_star_parity.py -x -q
.venv/bin/ruff check scripts/phi_star_analysis.py tests/test_phi_star_parity.py
```

## Restrições

- NÃO edite `lib.rs`, `Cargo.toml` (deps), `phi_star.rs`, ou qualquer arquivo
  Python existente. Seus arquivos Rust: APENAS `phi_star_py.rs` (novo) +
  `pyproject.toml` (novo). Python: APENAS os 2 arquivos listados.
- NÃO commite. NÃO delete/sobrescreva o `.so` instalado sem backup.
- Escreva `staging/audit_markov_blanket_20261202/AGY_PHISTAR_RESULT.md`
  com: arquivos, status do build Rust (funcionou/faltou phi_star.rs/não buildou),
  saída do script de análise se rodou, desvios.
