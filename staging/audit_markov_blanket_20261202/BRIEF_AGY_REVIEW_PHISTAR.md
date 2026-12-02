# BRIEF AGY — Revisão de código Φ* (KILO Rust + HERMES Python)

## Papel

Você é o **revisor**. Outros dois agentes implementaram; você audita contra o
contrato e reporta achados — **NÃO corrija nada**, NÃO edite os arquivos
revistos. O Devin integra as correções.

## Arquivos sob revisão

**Rust (KILO):**
- `/content/Doxihewu-OmniMind-Kernel/src/kernel/kernel_compute/src/phi_star.rs`
- `/content/Doxihewu-OmniMind-Kernel/src/kernel/kernel_compute/src/phi_star_py.rs` (seu próprio binding — revise também)
- `/content/Doxihewu-OmniMind-Kernel/src/kernel/kernel_compute/src/lib.rs` (apenas a linha `pub mod phi_star;`)

**Python (HERMES):**
- `/content/omni_worker/src/omni_coworker/psychoanalysis/phi_star_empirical.py`
- `/content/omni_worker/tests/test_phi_star_empirical.py`

**Seus próprios (auto-revisão rápida):**
- `/content/omni_worker/scripts/phi_star_analysis.py`
- `/content/omni_worker/tests/test_phi_star_parity.py`

## Contrato de referência (o que DEVE ser verdade nos dois lados)

```
Σ' = Σ + 1e-6·I_n  (ridge na matriz cheia, antes de extrair submatrizes)
phi_star(Σ, A) = 0.5·(logdet Σ'_AA + logdet Σ'_BB − logdet Σ')
logdet: Cholesky/slogdet; det≤0 ou não-PD → NaN (nunca raise/panic)
MIP: min sobre bipartições A|B não-triviais com nó 0 ∈ A → 2^(n−1)−1 cortes; n>10 → erro
```

Surrogate null (só Python): `offset(i,r) = ((i+1)·(r+1)·step) % T`,
`step = max(1, T//(n·k))`, roll circular em TODOS os nós, k=16 default.

## O que auditar (checklist)

1. **Correção matemática**: a fórmula implementada bate exatamente com o
   contrato? Ridge no lugar certo? Fator 0.5? Sinal (AA+BB−full)?
2. **Enumeração MIP**: intervalo de máscaras cobre exatamente os
   2^(n−1)−1 cortes não-triviais? Node 0 sempre em A? B nunca vazio?
   (Suspeita já levantada: `phi_star.rs` usa `1..total_masks-1` — verifique
   se isso está correto ou se pula/corta errado; compare com o Python.)
3. **Edge cases**: cov não quadrada, side_a vazio/duplicado/fora de range,
   n<2, n>10, cov toda NaN, cov degenerada (det=0 mesmo com ridge).
4. **Paridade Rust↔Python**: mesmos inputs → mesmos outputs? Atenção a:
   - Retorno all-degenerate: Rust `Ok((inf,[0]))` vs Python `(nan,[])` —
     DIVERGÊNCIA confirmada? Qual a forma canônica recomendada?
   - n<2: Rust `Err` vs Python `(0.0,[0])` — divergência?
   - Empate no argmin: Rust tie-break por menor máscara; Python por `<`
     estrito (primeiro vence) — mesma semântica?
   - `phi_star_gaussian` com side_a que NÃO contém o nó 0 — ambos permitem?
     (A|B ≡ B|A deve dar o mesmo valor — verifique simetria.)
5. **Determinismo**: nenhuma iteração de HashMap/HashSet afeta resultado;
   surrogate null sem RNG.
6. **Schema do relatório Python**: `windows[]` com `phi` numérico,
   `overall.phi_mean`, `mip_cut` string, `major_complex` lista, tags [EXP],
   `phi_above_null` float não bool — compatível com
   `blanket_snapshot._walk_phi_nodes`/`_row_from` (leia o arquivo).
7. **Surrogate null**: o shift preserva autocorrelação marginal e destrói
   alinhamento cruzado? Offsets realmente distintos por (nó, réplica)?
   Circular wrap-around é aceitável? Documente se viés.
8. **Binding PyO3**: `phi_star_py.rs` — validação n²==len, row-major
   assumption, Err(String)→PyValueError, `register()` correto?
9. **Script analysis**: reuso correto dos extractors, janela/step,
   nome do arquivo contém "blanket", record_report chamado certo?
10. **Testes**: cobrem os edge cases? Falta algum caso crítico?

## Método

- Rode `cargo test phi_star` no crate se possível
  (`PYO3_USE_ABI3_FORWARD_COMPATIBILITY=1 cargo test --lib phi_star`).
- Escreva um script python rápido comparando `phi_star_empirical` vs valores
  analíticos conhecidos em casos patológicos (ex.: n=2, cov diagonal com
  um par correlacionado, cov singular).
- Para divergências Rust↔Python que exijam o .so rebuildado, razoe pelo
  código-fonte (o .so atual não tem os símbolos novos).

## Saída

Escreva `/content/omni_worker/staging/audit_markov_blanket_20261202/REVIEW_PHISTAR_AGY.md`:

- Tabela de achados: [SEVERIDADE alta/média/baixa] arquivo:linha — descrição — correção sugerida
- Veredito de paridade: as duas implementações são intercambiáveis? O que
  precisa alinhar antes do merge?
- Recomendação de forma canônica para os edge cases divergentes.

NÃO edite código. NÃO commite.
