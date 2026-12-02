# BRIEF KILO — Núcleo Rust `phi_star` (Φ* gaussiano) em `kernel_compute`

## Contexto

Estudo aprovado em `staging/audit_markov_blanket_20261202/KILO_IIT_RS.md`:
Φ* gaussiano (Oizumi et al. 2016) é a métrica online barata recomendada —
O(n³) em álgebra linear, sem teto exponencial do PyPhi. Sua fatia é o
**núcleo matemático Rust puro**. Outros agentes fazem binding PyO3,
empacotamento e a camada Python — NÃO invada essas áreas.

## Entregável ÚNICO

Criar **`/content/Doxihewu-OmniMind-Kernel/src/kernel/kernel_compute/src/phi_star.rs`**
com testes unitários `#[cfg(test)]` no mesmo arquivo.

E adicionar **uma linha** em `src/kernel/kernel_compute/src/lib.rs`:
`pub mod phi_star;` junto às outras declarações de módulo (não altere mais nada no lib.rs).

## Contrato matemático EXATO (paridade obrigatória com implementação Python de outro agente)

Dada matriz de covariância Σ (n×n, `ndarray::ArrayView2<f64>` ou `Array2<f64>`)
de sinais contínuos z-scored, e uma bipartição `side_a: &[usize]` (índices dos
nós do lado A; lado B = complemento, não-vazio):

```
Σ'   = Σ + 1e-6 · I_n            (ridge na matriz CHEIA, antes de extrair submatrizes)
Σ'_AA = submatriz principal de Σ' nos índices de A
Σ'_BB = submatriz principal de Σ' nos índices de B

phi_star(Σ, A) = 0.5 * ( logdet(Σ'_AA) + logdet(Σ'_BB) − logdet(Σ') )
```

- Equivale à informação mútua gaussiana através do corte (≥ 0; =0 sse independente).
- `logdet`: tente decomposição de Cholesky (`ndarray-linalg` NÃO está nas deps —
  use `nalgebra` se já disponível no workspace, ou implemente Cholesky manual
  ~40 linhas; fallback: `slogdet`-equivalente via autovalores de Jacobi ou
  decomposição LU com pivoteamento — escolha o mais simples que funcione).
  Se det ≤ 0 ou não-PD → retorne `f64::NAN` (NÃO panic, NÃO erro — o caller decide).
- Checar deps: `Cargo.toml` do crate tem `ndarray 0.15`, `serde`, `serde_json`,
  `pyo3`. Prefira adicionar `ndarray-linalg` somente se o workspace já o usar;
  caso contrário implemente Cholesky manual (é trivial e determinístico).

## API pública obrigatória (assinaturas exatas — o binding PyO3 de outro agente depende delas)

```rust
/// Φ* para uma bipartição explícita. NaN se covariância degenerada.
pub fn gaussian_phi_star(cov: &ndarray::ArrayView2<f64>, side_a: &[usize]) -> f64;

/// Φ* da partição de informação mínima: mínimo sobre todas as bipartições
/// não-triviais com o nó 0 fixado no lado A (evita A|B ≡ B|A).
/// Retorna (melhor_valor, índices do lado A). Erro se n > 10 ou n < 2.
pub fn gaussian_phi_star_mip(
    cov: &ndarray::ArrayView2<f64>,
) -> Result<(f64, Vec<usize>), String>;
```

- Valide: cov quadrada, side_a ⊂ [0,n), 1 ≤ |A| ≤ n−1, sem duplicatas.
- `gaussian_phi_star_mip`: enumere as 2^(n−1)−1 bipartições (máscara de bits,
  nó 0 sempre em A). n > 10 → `Err` (custo proibitivo por contrato).
- Determinismo total: mesma entrada → mesma saída (sem RNG, sem HashMap
  com iteração não-determinística na escolha do argmin — em empate, menor máscara).

## Testes unitários obrigatórios (no próprio phi_star.rs, `#[cfg(test)]`)

1. `cov = I_n` → phi_star = 0.0 para qualquer corte (dentro de 1e-9).
2. Covariância bloco-diagonal conhecida → phi_star ≈ 0 (cortes alinhados ao bloco).
3. Covariância com correlação conhecida entre dois grupos → valor analítico
   conferido à mão (ex.: equicorrelação ρ → TC = −0.5·k·log(1−ρ²) etc.; derive
   o valor esperado no comentário do teste).
4. `gaussian_phi_star_mip` em matriz 4×4 pequena → retorna corte esperado.
5. n > 10 → `Err`; cov não quadrada → NaN ou panic documentado (escolha e teste).
6. NaN/entrada degenerada → NaN sem panic.

## Verificação

```bash
cd /content/Doxihewu-OmniMind-Kernel/src/kernel/kernel_compute
cargo test phi_star            # ou cargo test --lib phi_star
cargo check                    # deve compilar limpo
```

ATENÇÃO build: `pyo3 0.20` reclama de Python 3.13 no `cargo check`. Se falhar,
use `PYO3_USE_ABI3_FORWARD_COMPATIBILITY=1 cargo check` ou aponte
`PYO3_PYTHON=/usr/bin/python3.12`. Documente no resultado qual funcionou.
Se `cargo test` não linkar por causa do pyo3 extension-module, valide a lógica
via `cargo test --lib` ou um `examples/` bin; o importante é a matemática
correta e testada.

## Restrições

- NÃO edite nenhum outro arquivo além de `phi_star.rs` (novo) e a linha
  `pub mod phi_star;` em `lib.rs`.
- NÃO adicione dependências pesadas sem justificativa; Cholesky manual é
  preferível a trazer `ndarray-linalg`.
- Comentários/docstrings em inglês, estilo do crate (ver `phi_constants.rs`).
- NÃO commite — Devin integra.

## Resultado esperado

Escreva `staging/audit_markov_blanket_20261202/KILO_PHISTAR_RESULT.md` em
`/content/omni_worker/` com: arquivos criados, saída do cargo test/check,
decisões (Cholesky manual vs lib), e qualquer desvio do contrato.
