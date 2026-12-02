# AUDIT AGY — Markov blanket vs arquitetura do OmniWorker (fase auditoria, SEM edição de código)

## Missão

Auditar se o Markov blanket atual (`src/omni_coworker/psychoanalysis/markov_blanket.py`)
corresponde a e consegue medir a arquitetura inteira que o OmniWorker quer
representar. Produzir um relatório de cobertura: quais subsistemas do sistema
real estão representados como nós, quais ficam de fora, e se a partição
internal/external faz sentido para medir informação integrada do WORKER
(não de um paciente em terapia).

## Contexto técnico (leia antes de opinar)

- `markov_blanket.py`: dinâmica de crença em disco de Poincaré portada da
  simulação clínica soberana (`simulate_prior_conflict_hyperbolic.py`,
  "livro §19/B§9"). Nós: Z (mundo), M (crença μ), R (resistência),
  T (transferência); variante 6-nós adiciona E (erro sensorial) e
  P (permeabilidade). Constantes (TARGET, ETA, DECAY, RHO, ETA_TRANS,
  TAU0, Z_FLIP_P, NOISE_STD, *_THRESH) derivadas da simulação offline —
  item pendente da auditoria 2026-12-01 (calibração online).
- `kernel_daemon/phi_iit.py`: `build_tpm()` (Monte Carlo sobre
  microestados) → `connectivity_matrix()` → PyPhi `major_complex` →
  `big_phi_iit3`. Rótulo [EXP]: "never a consciousness measure of the
  worker".
- `kernel_daemon/scheduler.py` ~linhas 115-138: o estado binário de 4 bits
  que alimenta o blanket é COAGIDO de sinais do bundle:
  Z←`producing`, M←`psi>=0.45`, R←`desire.intensity>=0.5`,
  T←`phi_meta>0`; `alpha`←`0.35+0.40*psi` clamp [0.30,0.85].
- O scheduler já computa sinais REAIS por ciclo: desire engine,
  phi_meta (IIT simplificado sobre flags de subsistemas), regime
  (Page-Hinkley), metastability, freud10d, kuramoto soberano,
  dendritic_scan, ignition (GWT-lite), RCA. Telemetria persistida em
  `data/integration_loop.sqlite` (tabela `cycles`, ~60s, payload_json com
  stage_states/governance/modulation/resource_postures).
- Subsistemas reais do pacote `omni_coworker`: soma (probes), memory
  (memtrias/memória vetorial), psychology (desire_engine, hawking,
  scars), psychoanalysis (bion, markov_blanket, freud10d), safety
  (gate, matrix, jail), shared_workspace (bus MALHA), orchestration
  (governance, swap_scheduler), narrative (life_story), agency,
  kernel_daemon, kernel_hooks, server (brains erika_torch), cli.

## Perguntas a responder (com evidência de código)

1. MAPA DE COBERTURA: liste TODOS os subsistemas que emitem sinal por ciclo
   (leia scheduler.py inteiro + os módulos que ele chama). Para cada um:
   está representado no blanket (4 ou 6 nós)? se sim, com que semântica?
   se não, por quê?
2. MISMATCH SEMÂNTICO: avalie se os 4 bits coagidos (producing/psi/
   desire/phi_meta → Z/M/R/T) têm correspondência defensável com as
   semânticas clínicas dos nós (mundo/crença/resistência/transferência)
   ou são projeções arbitrárias. Argumente com o código.
3. ESCOPO DA MEDIÇÃO: o Φ calculado mede a integração do WORKER ou de um
   modelo clínico acoplado artificialmente? O que seria necessário para o
   blanket medir a arquitetura real (nós = subsistemas? TPM estimado de
   telemetria real? partição FEP internal/external sobre a malha)?
4. LIMITES: PyPhi ~10 nós; TPM 2^n estados; k amostras Monte Carlo.
   Qual o maior n viável no ciclo de ~60s do daemon? Há orçamento?
5. RECOMENDAÇÃO: proposta concreta de arquitetura de blanket que meça o
   sistema (nós candidatos, fonte de dados para TPM, granularidade,
   calibração online dos parâmetros) — marcando o que é [DADO]
   (verificado no código/dados), [DERIVADO] e [INTERPRETAÇÃO].

## Fontes adicionais (opcional, só se precisar de fundamentação)

- `data/integration_loop.sqlite`: `SELECT payload_json FROM cycles ORDER
  BY ts DESC LIMIT 20` — ver quais sinais existem de fato por ciclo.
- `relatorios/` e `docs/`: procure docs de design (OW-STU-022, OW-STU-024,
  OW-MATH-001) que definam a "arquitetura que queremos".

## Regras

- NÃO edite nenhum arquivo em `src/` ou `tests/`. Somente leitura + o
  relatório final.
- Estatuto epistêmico do AGENTS.md: marque [DADO]/[DERIVADO]/
  [INTERPRETAÇÃO]/[LIMITE] em cada afirmação forte.
- Escreva o relatório em `staging/audit_markov_blanket_20261202/AGY_REPORT.md`
  (crie o diretório se não existir): sumário executivo, matriz de
  cobertura (subsistema → nó blanket → status), análise de mismatch,
  proposta de arquitetura-alvo, riscos.
