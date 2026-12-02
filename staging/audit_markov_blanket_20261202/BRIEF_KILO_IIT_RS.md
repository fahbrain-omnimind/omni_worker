# ESTUDO KILO — IIT/Φ em Rust nativo: viabilidade para os blankets empíricos

## Contexto

Repo clonados: `/content/Doxihewu-OmniMind-Kernel` (kernel Rust do
OmniMind, Apache-2.0, PyO3). Estamos computando IIT-3.0 (PyPhi
`major_complex`) sobre TPMs empíricas reais em
`/content/omni_worker` e batemos no custo:

- 4 nós: ~11s por `major_complex` (aceitável)
- 6 nós (`system_blanket`/`service_blanket`): >10 min e contando
- 8 nós: inviável
- `phi_null` (controle obrigatório) dobra o custo

## Sua missão (ESTUDO + RECOMENDAÇÃO, não implementação)

### 1. Mapear o repo Rust

- Workspace `src/kernel/`: crates `kernel_compute` (scoring, neutrosophic,
  desire, maat, temporal, phi_constants, **phi_engine.rs**), `sovereign_kuramoto`
  (hopf/kuramoto/lif + tier `omnimind_native`), `layered_transition/engine`,
  `expectation_rs`, `freud10d`, `entropic_memory`, `metrics`, `langue`,
  `ebpf_monitor`, `memory_tier_guardian`, `somatic_daemon`, `sovereign_module`.
- Verificar: `phi_engine.rs` é IIT de verdade ou heurística? (suspeita:
  fórmula ponderada "shadow phi", NÃO major_complex — confirmar)
- Identificar o padrão PyO3: como `omnimind_native` é buildado/empacotado
  (pyproject em `kernel_compute/cxx_workspace/`?), versão pyo3, ABI3,
  como o omni_worker consumiria (pip install? path? maturin?).
- Últimos commits relevantes: `72d6b8b` (kuramoto prefere omnimind_native),
  `3acd185` (pin Python 3.12 + ABI3), `75cceb3` (7 crates evoluídas).

### 2. Estudar nosso lado (omni_worker)

- `src/omni_coworker/psychoanalysis/worker_blanket_empirical.py` —
  compute_phi_empirical (pyphi opcional, phi_null)
- `src/omni_coworker/psychoanalysis/system_blanket.py`, `service_blanket.py`,
  `blanket_calibration.py` — TPMs empíricas 5-8 nós
- `src/omni_coworker/kernel_daemon/phi_iit.py` — PyPhi 4 nós em produção
- O que o PyPhi `major_complex` faz de caro: cut evaluation sobre
  partições + cause-effect repertoires (sbn×cm).

### 3. Responder com evidência

A) É viável portar IIT-3.0 `major_complex` para Rust nativo aqui?
   Estime o esforço: o que seria necessário (repertoires, partitions,
   cut evaluation, MIP search) vs o que dá para APROXIMAR bem
   (ex.: geo/EMD bounds, subset evaluation, cut pruning).

B) Alternativas mais baratas que preservam o controle nulo:
   Φ por cut específico (não MIP completo), Φ geométrico, TE/Φ* contínuo
   (já temos no AGY_REPORT §6), ou manter 4-6 nós e aceitar o custo
   offline.

C) Desenho modulado para a arquitetura local da VM: qual camada se
   beneficia de Rust nativo (kernel daemon 60s? scripts offline?
   daemon novo?), reaproveitando crates do repo (kernel_compute?
   layered_transition?) e o padrão PyO3 existente.

## Entregável

`staging/audit_markov_blanket_20261202/KILO_IIT_RS.md` — mapa do repo,
veredito IIT-em-Rust (viável/parcial/inviável + porquê), desenho
recomendado para omni_worker, estimativa de esforço por opção.
NÃO edite código de nenhum repo — só o relatório.
