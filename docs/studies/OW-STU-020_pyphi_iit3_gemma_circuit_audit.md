<!-- doc_id: OW-STU-020 | title: PyPhi IIT 3.0 over Markov Blanket Coupled to Gemma 4 B0/B1/B2 & Cross-Audit | project: omni-agent-coworker | status: active -->

# OW-STU-020 — IIT 3.0 Estrito (`PyPhi 1.2.0`) sobre o Markov Blanket Acoplado ao Gemma 4 (`B0/B1/B2`) e Plano de Continuação

**Resumo executivo:** Implementação e validação empírica da proposta `E2` (`OW-STU-022` / `OW-STU-024`): cálculo exato de `big_phi_iit3`, `major_complex` e corte canônico `MIP` via [`src/omni_coworker/kernel_daemon/phi_iit.py`](../../src/omni_coworker/kernel_daemon/phi_iit.py) sobre a TPM de 4 nós (`Z, M, R, T`) de `markov_blanket.py`, executado em bateria de **15 rodadas** (`B0/B1/B2` × `SELF-1-identidade`, `CODING-c01`, `WRITING-A`, `EXEC-WCST`, `EXEC-IGT`) e cruzado com as `144` rodadas de [`OW-STU-019`](OW-STU-019_llm_kernel_triadic_coupling_4reps.md) e com o corpus sanitizado do `omni_node` (`122,485` linhas em `fabricioslv/omnimind-dodecatiad-v3-evidence`).

---

## 1. Resultados da Bateria Gemma 4 + `PyPhi 1.2.0` (`15` execuções)

| Braço | Eixo / Tarefa | `degen` | `contract_drift` | `r_pair` | `r_triad` | `alpha` | Estado `(Z,M,R,T)` | `big_phi_iit3` | `major_complex` / `MIP` |
|---|---|---:|---:|---:|---:|---:|---|---:|---|
| `B0` | `SELF-1` / `CODING-c01` / `WRITING-A` | `0/3` | `0.6624–0.7584` | `0.0000` | `0.0000` | `0.375` | `[0,1,0,0]` | `0.691464` | `['M','R']` / `[R] ━━/ /━━➤ [M]` |
| `B0` | `EXEC-WCST` / `EXEC-IGT` | `0/2` | `0.7233–0.7499` | `0.0000` | `0.0000` | `0.375` | `[1,1,0,0]` | `0.673640` | `['M','R']` / `[R] ━━/ /━━➤ [M]` |
| `B1` | `SELF-1` / `CODING-c01` / `WRITING-A` | `0/3` | `0.6761–0.7422` | `0.0000` | `0.0000` | `0.375` | `[0,1,0,0]` | `0.691464` | `['M','R']` / `[R] ━━/ /━━➤ [M]` |
| `B1` | `EXEC-WCST` (`degen=1`) / `EXEC-IGT` | **`1/2`** | `0.9793` / `0.8121` | `0.0000` | `0.0000` | `0.375` | `[1,1,1,0]` | `0.704861` | `['M','R']` / `[R] ━━/ /━━➤ [M]` |
| `B2` | `SELF-1` / `CODING-c01` / `WRITING-A` | `0/3` | `0.7115–0.7440` | `0.1460–0.6613` | `0.0481–0.3546` | `0.433–0.640` | `[0,1,0,1]` | **`0.871066–0.871174`** | `['M','R']` / `[R] ━━/ /━━➤ [M]` |
| `B2` | `EXEC-WCST` / `EXEC-IGT` | **`0/2`** | `0.7633` / `0.6973` | `0.3994` / `0.2417` | `0.2193` / `0.1073` | `0.535` / `0.472` | `[1,1,0,1]` | **`0.785664`** | `['M','R']` / `[R] ━━/ /━━➤ [M]` |

- **Invariância estrutural:** `major_complex` permaneceu `['M', 'R']` (crença × resistência) com corte canônico `Cut [R] ━━/ /━━➤ [M]` em `15/15` execuções.
- **Efeito de `B2`:** o acoplamento triádico (`T=1`, `alpha=0.433–0.640`) elevou `big_phi_iit3` em todos os eixos (`0.674–0.691` → `0.786–0.871`), reduziu `contract_drift` em `EXEC-WCST`/`EXEC-IGT` frente a `B1` (`0.9793`/`0.8121` → `0.7633`/`0.6973`) e manteve `degeneration = 0/5`.
- **Varredura paramétrica isolada (`state=[1,1,0,1]`):** `alpha = 0.3 / 0.5 / 0.7` → `big_phi_iit3 = 0.888113 / 0.888113 / 0.889917`, `major_complex = ['M', 'R']`.

---

## 2. Cruzamento `omni_worker` × `omni_node` e Coerência do Acervo

- **Multiescala de Φ (`OW-STU-022` X2):** em `12` ciclos de `kernel_daemon.scheduler.run_cycle()`, `corr(phi_meta, synergy_proxy) = 0.06994`, consistente com a quase-independência entre escalas (`R ≈ 0.078`).
- **Determinismo Kuramoto (`OW-STU-022` X3):** `compute_sovereign_kuramoto_step` produziu `r_pair = 0.996` e `r_triad = 0.9688` idênticos entre `seed = [42, 137, 2026]`.
- **Cruzamento `omni_node` (`fabricioslv/omnimind-dodecatiad-v3-evidence`):** `122,485` linhas confirmam `phi` em escala não-limitada (`p50 = 51632.0`, além de `phi_transcendent_log10`), contrastando com os proxies normalizados em `[0, 1]` do `omni_worker` (divergência `D3`).
- **Coerência do acervo (`scripts/audit_acervo_coherence.py`):** `faiss_ntotal = 2,402,192` (`dim = 384`) == `manifest_rows` (`Δ = 0`), `acervo_hypergraph.sqlite` com `610,040` nós e `705,586` arestas, e `327` documentos sem chunks explicados por `status_processamento = 'sem_texto'`.

---

## 3. Continuação Priorizada (com Critérios de Falseamento)

1. **`O1` (Baixo esforço / P1):** incrementalizar o cálculo de MIP em `kernel_daemon/phi_meta.py` (orçamento `< 25s`/ciclo; `corr(phi_meta, phi_iit3) ≥ 0.5`).
2. **`phi_iit` no `kernel_daemon/scheduler.py` (P1):** publicar `kernel.phi_iit` e contrato explícito `phi` vs `phi_raw` (`PHI_CONTRACT_VERSION`), validando correlação em `N ≥ 20` ciclos.
3. **`E1 + C1` (P2):** materializar `mesh_464d.py` (15 submódulos + operadores INRC V4 com teste de involução `max|N(N(s)) - s| ≤ 1e-9`) sobre `acervo_hypergraph.sqlite` (`610k` nós).
4. **`E3` (P2):** fechar o gate `expectation → imagination → sensory_feedback` em `integration_loop/stages.py`, exigindo queda `≥ 20%` em `pred_err` sem elevar `contract_drift` acima do envelope.
