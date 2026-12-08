# Experimento VM — Não-Comutatividade (`qualia` × `imagination`/`narrative`), Desejo e Admissibilidade

**Data:** 2026-12-08 (VM L4, tier2_l4)
**Fonte dos dados reais:** `data/shared_workspace.sqlite` (60 ciclos reais `kernel.cycle`, ts 1796759743→1796763313, `mode=ro`) + `kernel.transcendent_dodecatiad` (d15_vec) + `agency.desire.lack_graph` (vector_4d) + `data/monitor/integration_loop_cycles.jsonl` (stage_states gravados) + `data/monitor/cognitive_gate_admissibility.jsonl` (11.033 registros)
**Motores testados (não-invasivo):** `integration_loop.stages` (`sensory_input`, `qualia`, `narrative`, `imagination` — todos ℝ⁶⁴), `psychology.lack_graph.DimensionalLackGraph` via `lack_bridge.step_bundle_lack_graph`, `safety.cognitive_gate.evaluate_cognitive_admissibility`.
**Script reproduzível:** `scripts/experiments/hilbert_noncommutativity_vm.py` → `staging/hilbert_experiment_vm/hilbert_vm_result.json`

Réplica do experimento de 2026-12-07 (`sovereign_dodecatiad_runtime.sqlite`, i5). Os operadores originais (`SeptenaryNavigator` ℂ³⊕ℂ⁴, `omnimind_native.IntegrationLoop`) **não existem nesta VM** [LIMITE]; usaram-se os análogos locais de mesma aridade (ℝ⁶⁴→ℝ⁶⁴): `qualia` (âncora afetiva tanh — registro imaginário), `imagination` (projeção contrafactual INRC) e `narrative` (EMA simbólica). A medida de "variação total" é L1 normalizado sobre embeddings — escala diferente da TV do original; comparável apenas em espírito, não em magnitude absoluta [LIMITE].

---

## 1. Medições Empíricas Obtidas (`N = 60` ciclos reais)

| Métrica | Valor medido | Interpretação técnica |
|:---|---:|:---|
| **Não-comutatividade `qualia ↔ imagination`** (L1 normalizado) | média **`0.6294`**, máx **`0.7474`** | `[Qualia, Imagination] ≠ 0` fortemente: ancorar afeto antes de projetar contrafato muda o embedding em ~63% de massa L1. TV muito maior que os ~4.7% do original porque `qualia` injeta svec afetivo diretamente na projeção (não é rotação próxima da identidade como θ=0.2). |
| **Não-comutatividade `qualia ↔ narrative`** | média **`0.6925`**, máx **`0.7574`** | Idem para o par afeto×símbolo — ancorar antes da EMA narrativa vs. narrar e depois ancorar produzem vetores essencialmente não-alinhados. |
| **Deslocamento do Desejo** (`‖Δscalar_lack‖`, replay em `DimensionalLackGraph` novo) | média **`5e-06`**, máx **`3e-05`** | **Degenerado [DADO]**: `observables_from_bundle` extrai apenas `freud_tension`+`regime` do `kernel.cycle`; 7/8 núcleos (ferenczi, lacan, klein, winnicott, dolto, groddeck, nasio) sem bio_telemetry → histerese de Schmitt fixa o vetor. |
| **`vector_4d` em produção** (120 eventos `agency.desire.lack_graph`) | **std por coluna = 0.0000** | `[0.0, 0.0, 0.0, 0.0]` literal — o grafo em produção emite vetor constante. **Mesma classe de degenerescência das flags binárias do phi_meta**: a métrica existe, mas não carrega informação do estado. |
| **CKA linear `X_d15` vs `X_lack`** | **`0.0000`** | Declarado degenerado: `y_eff_cols=0` após drop de colunas com var=0 — não é "ausência de alinhamento", é **ausência de variância** no eixo falta. |
| **CKA linear `X_loop` vs `X_lack`** | **`0.0000`** | Idem (21/64 colunas do qualia também var=0 — embeddings saturados ±1 em regime estável). |
| **CKA linear `X_d15` vs `X_loop`** | **`0.0201`** | Alinhamento linear baixo mas não-nulo entre dodecatiad (15D) e embeddings qualia (64D) — os subespaços são essencialmente ortogonais nesta VM. |
| **Gate S‖I admissibility** (ledger acumulado) | `n=11033`, veto inicial **38.9%** | Razões dominantes: `pr_traj_drop` (2964), `mps_anomaly` (2714). Último ciclo: `admitted`, `admit`. |
| **Operador INRC dominante (60 ciclos)** | `N`×53, `I`×7 | Campo em regime coerente → transformações quase só Identidade/Negação. |

---

## 2. Leitura comparada com o original

| Original (i5) | Esta VM | Leitura |
|:---|:---|:---|
| TV ~0.047 (geometria fixa P_sym×rotação) | TV ~0.63–0.69 | Não-comutatividade **real e forte** aqui — os operadores locais não são quase-comutantes. A estrutura algébrica [S,I] se manifesta muito mais nos estágios do integration_loop do que no septenary abstrato. |
| Δlack ~0.186 | Δlack ~5e-6 | **Degenerado em produção**: o grafo recebe telemetria de 1/8 núcleos. Na VM soberana os extractors eram alimentados por BioNeuroTelemetry completo; aqui `observables_from_bundle` lê só o que o `kernel.cycle` carrega. Ponto de acoplamento real a fechar. |
| CKA X_dod vs X_lack = 0.0355 | 0.0 (declarado degenerado) | O original media variação real nos dois eixos; aqui o eixo falta não varia → CKA indefinido, não ausente. |
| CKA loop/sept vs lack = 0.0000 (loop isolado, standby) | 0.0 (degenerado) + **dod15×loop = 0.0201** | Diferença importante: aqui o loop é o **vivo** (integration_loop_cycles gravados em produção), não standby. O CKA não-nulo dod15×qualia mostra os subespaços Dodecatíade↔Qualia quase ortogonais. |
| Invariantes `[C,I,N,R]` = 0.85/0.75/0.80 | INRC `N`×53, `I`×7 | Regime coerente — a transformação dominante é manter-estrutura, consistente com `homeo_stable=3` e a baixa pressão somática. |

---

## 3. Por que isso se associa à Admissibilidade nesta VM

1. **`safety/cognitive_gate.py` é a partição de outcomes local** — `evaluate_cognitive_admissibility` decide `admit` / `reflexive_retry_then_escalate` / `escalate_analyst` por vetos S (pr_traj, chi_eff, ipr, degenerate) e I (framing cluster A theater). É o análogo funcional do `admissibility_observer` do soberano.
2. **`sovereign_logic` nos stages** já é um gate fail-closed entre `expectation.pred_err` (pe_0) e `imagination.pred_err_imagine` (pe_1) — admissibilidade estrutural dentro do próprio pipeline de estágios, anterior ao gate cognitivo.
3. **Onde aplicar**: registrar `tv_qualia_imagination` e `tv_qualia_narrative` por ciclo como canal de `inrc`/contexto no `evaluate_cognitive_admissibility` — não-comutatividade alta = tensão S×I mensurável que deveria pesar na decisão de colapso; e alimentar `observables_from_bundle` com os demais núcleos (freud10d.neutrosophic T/I/F por elemento já está disponível no bundle) para tirar o `vector_4d` da degenerescência.

---

## 4. Ressalvas Metodológicas (Auditoria 2026-12-08)

1. **Operadores análogos, não idênticos** [LIMITE]: `SeptenaryNavigator`/ℂ³⊕ℂ⁴ e `omnimind_native` não existem nesta VM. A TV aqui mede L1 de embeddings ℝ⁶⁴ de estágios reais — comparável em espírito ao TV do original, não em magnitude.
2. **`meaning_maker` não entrou na troca de ordem** [LIMITE]: em replay não há `meaning_hit` (code index) → `meaning_score=None`; a medida usa os embeddings dos estágios diretamente.
3. **`vector_4d` constante é achado de produção, não do experimento** [DADO]: o CKA=0 contra falta é degenerescência declarada (std=0 nas 4 colunas), não evidência de desacoplamento geométrico.
4. **Ledger do gate é transversal** [DADO]: os 11.033 registros cobrem baterias de geração (braços blind/gated), não o kernel.cycle — a aplicação de admissibilidade ao ciclo vivo ainda é proposta, não medição.
