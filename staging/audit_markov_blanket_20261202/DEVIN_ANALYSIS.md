# DEVIN_ANALYSIS — markov_blanket vs arquitetura OmniWorker (pré-auditoria dos CLIs)

Data: 2026-12-02. Autor: Devin. Base: leitura direta do código (não é
relatório de CLI — é a análise de referência para consolidar os audits).

## O que o blanket é hoje [DADO]

`src/omni_coworker/psychoanalysis/markov_blanket.py`:
- Dinâmica de crença em disco de Poincaré (adição de Möbius), portada da
  simulação clínica soberana (`simulate_prior_conflict_hyperbolic.py`,
  "livro §19/B§9"). Nós conceituais: Z=mundo, M=crença μ, R=resistência,
  T=transferência; 6-nós adiciona E=erro sensorial, P=permeabilidade.
- Constantes (TARGET, ETA, DECAY, RHO, ETA_TRANS, TAU0, Z_FLIP_P,
  NOISE_STD, Z/M/R/E_THRESH) derivadas da simulação offline — item
  pendente da auditoria 2026-12-01 (calibração online).
- Docstring declara: "the blanket boundary, not the whole runtime" e
  rótulo [EXP] "never a consciousness measure of the worker".

`kernel_daemon/phi_iit.py`: `build_tpm()` (Monte Carlo, k≈200-600) →
`connectivity_matrix()` → PyPhi `major_complex` → `big_phi_iit3`.
Cache por (alpha, state, k, seed).

`kernel_daemon/scheduler.py:115-138`: estado de 4 bits COAGIDO do bundle:
Z←`producing`, M←`psi>=0.45`, R←`desire.intensity>=0.5`,
T←`phi_meta>0`; alpha←`0.35+0.40*psi` clamp [0.30,0.85].

## O que o ciclo real produz por iteração (~60s) [DADO]

Bundle keys emitidos pelo scheduler (run_cycle):
1. `soul` — phi, psi, sigma, epsilon (soul.api)
2. `soma` — cpu/ram/load/swap/gpu/psi (probes)
3. `affect` — attention_entropy por role (brains)
4. `producing` — flag de produção
5. `attractor` — activation_beta attractor features
6. `phi_layer` — proxies informacionais da janela de ativações
7. `homeostasis` — máquina de estados homeostática
8. `desire` — intensity + vector + rust_desire
9. `psi_engine` — psi_gaussian + sigma_operational_support
10. `phi_meta` — IIT simplificado sobre flags de subsistemas
11. `phi_iit` — IIT-3.0 sobre o blanket (AUTO-REFERENTE: Φ mede o
    substrato que ele mesmo alimenta)
12. `regime` — Page-Hinkley shift events
13. `metastability` — s_meta, m_t, c_soma, angst
14. `freud10d` — aparelho freudiano (tensão/prazer/INRC, state_vec 10D)
15. `sovereign_kuramoto` — passo Kuramoto soberano
16. `attractor_10d` — navegação de atratores 10D
17. `dendritic` — morfologia do grafo MPS
18. `workspace`/`ignition` — GWT-lite broadcast diversity + synergy
19. `published_topics` — feedback para a malha

Telemetria persistida: `data/integration_loop.sqlite` tabela `cycles`
(payload_json por ciclo, ~60s) — fonte de dados para TPM empírico/calibração.

## Avaliação de cobertura [INTERPRETAÇÃO]

1. **Mismatch semântico**: os 4 bits coagidos não correspondem às
   semânticas clínicas dos nós. "Resistance"←intensidade de desejo e
   "Transference"←phi_meta>0 são projeções arbitrárias — não há
   justificativa no código ligando desire→resistência ou phi_meta→
   transferência. O modelo dinâmico (blanket_step) simula dinâmica
   TERAPÊUTICA (erro de predição sob ambiguidade), não a dinâmica do
   worker.
2. **Cobertura ~4/19 famílias de sinal**: phi_iit é o único consumidor do
   blanket; os outros ~18 blocos do bundle não entram na medida de Φ.
3. **Auto-referência**: o TPM é gerado pela própria dinâmica clínica
   simulada — Φ mede a integração de um processo clínico simulado
   acoplado a 4 flags do sistema, não a integração do worker.
4. **Escala**: PyPhi ~10 nós → um blanket de arquitetura real teria que
   escolher ≤10 subsistemas como elementos (candidatos naturais: soul,
   soma, memory, desire, safety, narrative, mesh/bus, governance,
   brains, kernel_hooks — ~10 cabe justo).
5. **Caminho para medir o real**: TPM estimado de `cycles` (transições
   observadas entre estados binários dos subsistemas) em vez de Monte
   Carlo da dinâmica clínica; nós = subsistemas; partição FEP
   internal/external sobre a malha shared_workspace.

## Resposta curta à pergunta do usuário

O blanket atual NÃO mede a arquitetura que queremos — é um substrato
clínico mínimo para IIT factível, honestamente rotulado. Se o objetivo
é medir informação integrada do worker, é preciso (a) redefinir nós como
subsistemas reais, (b) estimar TPM de telemetria persistida, (c)
calibrar parâmetros com dados reais (o item pendente da auditoria).
