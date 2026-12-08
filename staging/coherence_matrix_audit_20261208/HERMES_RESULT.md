# Auditoria de Coerência — Relatório Hermes (2026-12-08)

**Auditor:** Hermes Agent (read-only)  
**Data de consulta:** 2026-12-08  
**DB consultado:** `data/shared_workspace.sqlite` (read-only, 2.043 eventos analisados)  
** informações do repo:** `/content/omni_worker` (branch master)

---

## 1. Classificação Semântica das Métricas de "Coerência"

### 1.1 Produtos identificados no código

| Tópico | Campo | Arquivo produtor | Classificação | Base teórica citada |
|--------|-------|------------------|---------------|---------------------|
| `kernel.metastability` | `coherence_now` | `kernel_daemon/metastability.py:59-64` | **SOMÁTICA** | Pressão de hardware (psi_io, psi_mem, psi_cpu, cpu%, vram_ratio, gpu_temp) |
| `kernel.metastability` | `s_meta` | `kernel_daemon/metastability.py:93` | **SOMÁTICA** | pstdev da janela de coherence_now (dispersão temporal) |
| `kernel.phi_meta` | `integration` | `kernel_daemon/phi_meta.py:237` | **INFORMACIONAL** | MI pairwise de flags binárias de subsistemas (IIT-lite) |
| `kernel.phi_meta` | `cohesion` | `kernel_daemon/phi_meta.py:99` | **INFORMACIONAL** | phi_bits / h_sys (fração integrada) |
| `kernel.phi_meta` | `complexity` | `kernel_daemon/phi_meta.py:236` | **INFORMACIONAL** | Entropia do sistema de flags |
| `kernel.phi_meta` | `diversity` | `kernel_daemon/phi_meta.py:244` | **INFORMACIONAL** | n_distinct_states / window |
| `kernel.sovereign_kuramoto` | `kuramoto_r_pair` | `kernel_hooks/ablation_modulator.py:181` via Rust | **MALHA** | Parâmetro de ordem de fase R∈[0,1] (Kuramoto) |
| `kernel.sovereign_kuramoto` | `kuramoto_r_triad` | `kernel_hooks/ablation_modulator.py:182` via Rust | **MALHA** | Ordem de fase em triades (hipergrafo) |
| `kernel.sovereign_kuramoto` | `hopf_regime` | `kernel_hooks/ablation_modulator.py:204` via Rust | **MALHA** | Regime de bifurcação Hopf |
| `kernel.workspace` | `synergy_proxy` | `kernel_daemon/ignition.py:89-90` | **INFORMACIONAL** | MI pairwise de séries de prefixos ativos (ΦID-lite) |
| `kernel.workspace` | `distinct_prefixes` | `kernel_daemon/ignition.py:82` | **INFORMACIONAL** | Contagem de fontes canônicas broadcastadas |
| `kernel.freud10d` | `consciousness` | `kernel_hooks/compute.py:283` via Rust | **MISTA** | Escalar de consciência (Freud10D) |
| `kernel.freud10d` | `neutrosophic.{T,I,F}` | `kernel_hooks/compute.py:276,294` via Rust | **INFORMACIONAL** | Triplas neutrosóficas (SVNS) |

### 1.2 Veredito parcial

> **[INTERPRETAÇÃO]** A pergunta central ("a coerência mede o quê?") tem resposta dupla:
> - `coherence_now` mede **dispersão de pressão de hardware** (cpu, memória, IO, vram, temperatura) — é uma métrica somática, não informacional.
> - A métrica que mais se aproxima de "coerência de malha/informacional" é `kuramoto_r_triad` (R≈0.97, near-constant) ou `phi_meta.integration` (MI pairwise de flags de subsistema).
> - O gate de ignição (`ignition.py:96-97`) usa `coherence_now` (somático), não métricas informacionais.

---

## 2. Matriz de Correlação Spearman [DERIVADO]

### 2.1 Métodos
- DB: `data/shared_workspace.sqlite` (modo read-only)
- Janela: ~2000 eventos recentes (últimos ~500 ciclos)
- Alinhamento: binning por ciclo (floor 60s) + agregação média por ciclo
- N common cycles para os 6 métricas centrais: **72**

### 2.2 Matriz principal (n=72 ciclos)

```
                    coherence_now  phi_meta_integ  kuramoto_r_triad  synergy_proxy  distinct_pref  s_meta
coherence_now       +1.000         -0.080           +0.463             +0.000         -0.020         -0.005
phi_meta_integration -0.080        +1.000           +0.224             +0.000         +0.052         +0.353
kuramoto_r_triad    +0.463         +0.224           +1.000             +0.000         -0.031         -0.035
synergy_proxy       +0.000         +0.000           +0.000             +1.000         +0.000         +0.000
distinct_prefixes   -0.020         +0.052           -0.031             +0.000         +1.000         +0.000
s_meta              -0.005         +0.353           -0.035             +0.000         +0.000         +1.000
```

### 2.3 Correlações estendidas relevantes (n≈73)

| Pair | Spearman r | Interpretação |
|------|------------|---------------|
| coherence_now × kuramoto_r_pair | +0.427 | Moderada positiva — pressão e fase co-variam |
| coherence_now × kuramoto_r_triad | +0.463 | Moderada positiva — dissertação: hardware pressure e fase de malha correlacionam |
| coherence_now × freud10d_consciousness | -0.419 | Moderada negativa — maior coerência somática ↔ menor consciousness |
| coherence_now × desire_intensity | -0.476 | Moderada negativa — coerência somática alta ↔ desejo baixo |
| coherence_now × feedback_pred_err | +0.375 | Moderada positiva — coerência somática ↔ erro de predição |
| phi_meta_integration × s_meta | +0.353 | Moderada — integração informacional ↔ dispersão temporal de coerência |
| phi_meta_integration × synergy_proxy | +0.000 | Nenhuma — métricas informacionais não se correlacionam |
| synergy_proxy × distinct_prefixes | +0.000 | Nenhuma — sinergia zero independente de prefixos |
| kuramoto_r_pair × kuramoto_r_triad | +0.959 | Muito alta — os dois parâmetros de ordem medem o mesmo fenômeno |

### 2.4 Amostra de valores por ciclo (primeiros 5 ciclos comuns)

```
@1796755320: coherence_now=0.4024, phi_meta_integration=0.0000, kuramoto_r_triad=0.9687, synergy_proxy=0.0000, distinct_prefixes=5.0, s_meta=0.0549
@1796755380: coherence_now=0.3401, phi_meta_integration=0.0000, kuramoto_r_triad=0.9682, synergy_proxy=0.0000, distinct_prefixes=5.0, s_meta=0.0535
@1796755440: coherence_now=0.3988, phi_meta_integration=0.0000, kuramoto_r_triad=0.9686, synergy_proxy=0.0000, distinct_prefixes=5.0, s_meta=0.0514
@1796755500: coherence_now=0.3984, phi_meta_integration=0.0000, kuramoto_r_triad=0.9687, synergy_proxy=0.0000, distinct_prefixes=5.0, s_meta=0.0489
@1796755560: coherence_now=0.3907, phi_meta_integration=0.0000, kuramoto_r_triad=0.9689, synergy_proxy=0.0000, distinct_prefixes=5.0, s_meta=0.0458
```

---

## 3. Veredito: Gate de Ignição

### 3.1 Implementação atual

Do código `kernel_daemon/ignition.py:96-97`:
```python
ignited = (distinct >= K_MIN_DISTINCT          # >= 3 fontes
           and (coherence is None or           # ou sem medição
                coherence > THETA_COHERENCE))   # ou coerência > 0.5
```
Onde `coherence` vem de `bundle["metastability"]["coherence_now"]` — métrica **somática**.

### 3.2 Evidência empírica [DADO]

- `coherence_now` recente: **0.31–0.43** (abaixo do limiar 0.5) **[DADO]**
- `distinct_prefixes` recente: **5** (saturado, 97% dos ciclos) **[DADO]**
- Última ignição no DB: `kernel.workspace.ignition` ts≈1796722346 (2026-12-05) — com `coherence_t=None` e `ignited=True` **[DADO]**
- Desde então: nenhuma ignição com `coherence_t` populado; os eventos de workspace mostram `ignited` não presente ou incoerência entre tópicos **[DADO]**

### 3.3 Análise [INTERPRETAÇÃO]

> **[INTERPRETAÇÃO]** A queda de ignição é um **regime real** combinado com **artefato de família errada**:
> 
> 1. **Regime real:** `coherence_now` (somática) está abaixo de 0.5 porque `vram_ratio≈0.84` domina a dispersão dos canais somáticos. O sistema está sob pressão de VRAM — isso é um sinal físico real, não um bug.
> 
> 2. **Artefato de família:** O gate usa somático onde poderia usar informacional. Se o gate usasse `kuramoto_r_triad` (R≈0.97, perto de 1.0 = sincronia forte) ou `phi_meta.integration` (embora baixo, não é zero em todos os ciclos), a ignição poderia ser acionada por **coerência de malha** mesmo com pressão de hardware elevada.
> 
> 3. **Contra-argumento:** `phi_meta.integration` está também nexto-zero (média 0.004, max 0.013). As flags de subsistema (activations, affect, soma_ok, soul_phi, homeo_stable, mesh_active) não estão co-variando — o sistema está funcionalmente fragmentado em cada ciclo. Então talvez a ignição não deveria ocorrer mesmo com gate informacional.
> 
> 4. **Conclusão parcial:** A ignição não ocorre porque (a) a pressão somática é alta e (b) a coerência informacional também é baixa. Usar somático é **correto neste regime** porque reflete a realidade física. Mas se a intenção é medir "workspace ignition" no sentido GWT (burst de broadcast global), a métrica `synergy_proxy` (que deveria medir estrutura conjunta entre prefixes) está **quebrada** (sempre zero).

---

## 4. Rank de Custo Computacional × Densidade Informativa

### 4.1 Análise por produtor

| Produtor | Tópicos emitidos | Custo estimado/ciclo | Densidade informativa | Veredito |
|----------|-----------------|---------------------|----------------------|----------|
| `metastability.cycle()` | `kernel.metastability` | FFI Rust: 0, Python O(WINDOW=40): cálculos estadísticos simples | **ALTA** — channels, c_soma, corroboration, angst são densos e acionáveis | Barato-e-denso |
| `phi_meta.update()` | `kernel.phi_meta` (+ bit_layer) | O(n_elems × 2^n_elems) para MIP + O(WINDOW) para entropia | **BAIXA** — integration≈0, cohesion derivado de phi_bits/h_sys sem bit_layer real | Caro-e-vacuo (MIP sobre 7 flags = O(64) por ciclo, retorna ≈0) |
| `ignition.cycle()` | `kernel.workspace` (+ ignition) | O(n_prefixes² × WINDOW) para pairwise MI | **NULA** — synergy_proxy=0 sempre em ignition events; distinct_prefixes saturado em 5 | Caro-e-vacuo (MI entre prefixes que nunca co-variam) |
| `sovereign_kuramoto` (Rust) | `kernel.sovereign_kuramoto` | FFI Rust + solver numérico 10×10 + Hopf + LIF | **BAIXA** — R_pair≈0.994, R_triad≈0.969, ambos near-constant | Caro-e-vacuo (solver produz valores fixos) |
| `freud10d_cycle()` (Rust) | `kernel.freud10d` | FFI Rust + forward pass | **MÉDIA** — consciousness varia (0.17-0.31), INRC op varia, mas neutrosophic não persiste | Medianamente denso, neutrosophic quebrado |
| `phi_iit.compute_iit3_cached()` | `kernel.phi_iit` | Cached, Markov blanket 4-node, k=200 | **MÉDIA** — phi varia, cache efetivo | Barato (cache) e medianamente denso |
| `feedback.loop` (modulator) | `feedback.loop` | O(1) — regras determinísticas simples | **ALTA** — recommendation, swap_threshold_delta, prompt_suffix são acionáveis | Barato-e-denso |
| `kernel.coupling_snapshot` | `kernel.coupling_snapshot` | O(1) — agregação de campos existentes | **ALTA** — soma, homeo, vagus, wear, affect, modulation, saturation | Barato-e-denso |
| `desire_engine.compute()` | `agency.desire` (+ lack_graph) | O(1) + Rust DesireEngine | **MÉDIA** — intensity varia (0-1), vector tem campos, mas falta_graph não usado no gate | Medianamente denso |

### 4.2 Campos saturados, always-None, ou ambíguos [DADO]

| Campo | Valor observado | Status |
|-------|-----------------|--------|
| `synergy_proxy` (em ignition events) | **0.000 em 500/500 eventos** | **Saturado em zero** — MI entre prefixes nunca detecta estrutura conjunta |
| `synergy_proxy` (em workspace events) | 0.0 em 77% dos casos; max=0.038 | **Quase-zero** — os prefixes não têm informação conjunta |
| `phi_meta.integration` | mean=0.004, max=0.013 (em 200 amostras) | **Saturado em near-zero** — flags de subsistema não co-variam |
| `feedback_meaning_score` | **0.7887 em todos os registros** | **CONSTANTE** — significado não varia (ou não está sendo calculado) |
| `feedback_qualia_arousal` | mean=0.984, min=0.969 | **Saturado próximo de 1.0** |
| `kuramoto_r_pair` | 0.990–0.994 | **Near-constant** — solver está em regime de alta sincronia fixa |
| `kuramoto_r_triad` | 0.965–0.969 | **Near-constant** — idem |
| `vram_ratio` (coupling_snapshot) | **0.838 em 100/100** | **CONSTANTE** — VRAM alocada está sempre no mesmo nível |
| `neutrosophic.T` | **None em todos os records do DB** | **NÃO PERSISTIDO** — ver seção 5 |
| `neutrosophic.I` | **None em todos os records do DB** | **NÃO PERSISTIDO** |
| `neutrosophic.F` | **None em todos os records do DB** | **NÃO PERSISTIDO** |
| `coherence_t` (em ignition events) | **None** | Campo não populado quando ignição ocorre sem bundle metastability |
| `desire_intensity` | Varia 0–1, mean=0.08 | **Não saturado** — varia, mas baixo em média |
| `distinct_prefixes` | 5 em 97% dos ciclos | **Saturado** — os 5-6 prefixes canônicos sempre publicam |

---

## 5. Neutrosophic Triples — Análise [DERIVADO + INTERPRETAÇÃO]

### 5.1 Implementação

Do código `kernel_hooks/compute.py:276,294`:
```python
neutrosophic = dict(_FREUD_APPARATUS.neutrosophic_state())  # vem do Rust crate
...
return {
    ...
    "neutrosophic": neutrosophic,  # publicado em kernel.freud10d
}
```

Da classe `NeutrosophicTriplet` em `psychoanalysis/beta_element.py:36-113`:
- Implementação **SVNS** (Single-Valued Neutrosophic Set): T, I, F são independentes, **não** somam 1
- `normalize()` apenas clamps para [0,1] independentemente
- `conflict = min(T, F)` — operador de conflito neutrosófico
- `svns_sum = T + I + F ∈ [0, 3]` — soma independente

Isso está **correto** para neutrosophy: na literatura (Smarandache), T+I+F não precisa somar 1; valores >1 em T+F indicam conflito overdetermined.

### 5.2 Evidência no DB [DADO]

Relevante: em **todos** os registros recentes de `kernel.freud10d` no DB:
```
neutrosophic: {T: None, I: None, F: None}
consciousness: 0.167–0.194 (presente e variável)
```

A tripla neutrosophic **não está sendo persistida** no SQLite. O campo `consciousness` é persistido corretamente. `[DADO]`

### 5.3 Diagnóstico [INTERPRETAÇÃO]

Duas hipóteses não excludentes:

**Hipótese A — Defeito de serialização/persistência:**
O payload `kernel.freud10d` contém `"neutrosophic": {"T": ..., "I": ..., "F": ...}`. Se o estágio de persistência do DB (ou o esquema de schematização) rejeita campos com None, a tripla inteira é descartada. Verificar `shared_workspace/store.py` e o schema de validação.

**Hipótese B — Defeito do Freud10D Rust crate:**
Se `_FREUD_APPARATUS.neutrosophic_state()` retorna um dict com chaves T, I, F mas os valores são None ou o dict está vazio, o código Python não filtra — passa `{}` ou `{"T": None, ...}` para o payload. Isso é um defeito do crate ou da chamada.

**Hipótese C — Regime de operação:**
Se a tripla está correta no Rust (T≈0, I≈0.76-0.94, F≈0.1) mas a persistência não grava, o problema é no pipeline de publish→store, não na fórmula.

### 5.4 Sobre F=0 permanente (pergunta do brief)

> **[INTERPRETAÇÃO]** A pergunta era: "F=0 permanente é defeito de fórmula ou regime?"

**No código Python** (`beta_element.py`), a classe `NeutrosophicTriplet` permite F=0 legítimo — é um valor válido em SVNS. O factory `from_dict` aceita F=0.0.

**No Rust crate** (`omnimind_freud10d`), o método `neutrosophic_state()` retorna triplas para ~10+ elementos/entidades. Se F=0 é o valor produzido pelo crate para todos os elementos, isso pode ser:
- **(a) Defeito de fórmula:** Se o crate usa uma fórmula que sempre zera F (ex: F = 0 por construção sem depender do estado)
- **(b) Regime:** Se o sistema opera em um estado onde não há "falsehood" ou "opposition" detectável — plausível se o Freud10D está em regime de identidade (INRC-I) onde não há conflito

**Sem acessar o Rust crate fonte**, não é possível distinguir (a) de (b). `[LIMITE]`

> **[DERIVADO]** Se I≈0.76-0.94 (dominante) com T≈0 e F≈0, as triplas se comportam como **indeterminate majority** — o elemento é "incerto mas não falso". Isso é semanticamente válido em neutrosophy: I alto significa que o elemento não é nem verdadeiro nem falso, está em zona indeterminada. Não é um defeito necessário.

---

## 6. Ciclo Não Fechado — Feedback, Afeto, Desejo

### 6.1 O que existe

| Componente | Tópicos | Onde entra no ciclo |
|------------|---------|---------------------|
| `feedback.loop` | `feedback.loop` (via `integration_loop`) | Publicado pelo IntegrationLoop, consumido pelo `swap_scheduler`, `agent_orchestrator`, `curiosity` |
| `kernel.affect` | `kernel.affect` (via `feedback.py:59`) | Publicado no bundle como `kernel.affect`, com flag `mono_source` |
| `agency.desire` | `agency.desire`, `agency.desire.lack`, `agency.desire.lack_graph`, `agency.desire.epsilon` | Compute no `scheduler.py:295-325`, publicado no bus |
| `lack_graph` | `agency.desire.lack_graph`, `agency.lack_envelope` | Step no scheduler, publicado separadamente |

### 6.2 O que NÃO entra na coerência [INTERPRETAÇÃO]

> **[INTERPRETAÇÃO]** Os seguintes sinais poweriam entrar na coerência de malha mas **não entram** em nenhuma métrica de coerência/integração:
> 
> 1. **`feedback.loop.meaning_score`** (constante 0.7887) — se variasse, seria um sinal de coerência semântica. Não é usado em nenhuma métrica de coerência.
> 2. **`feedback.loop.pred_err`** (varia muito, mean=707, outliers grandes) — erro de predição é um sinal de surpresa/incoerência preditiva, mas não alimenta `coherence_now` ou `phi_meta`.
> 3. **`agency.desire.intensity`** (varia 0-1, correlação r=-0.476 com coherence_now) — desejo é um sinal de falta/impulsão. Não entra em coerência.
> 4. **`lack_graph` state** — grafo dimensional de faltas, não usado em métricas de coerência.
> 5. **`kernel.affect` mono_source flag** — afeto monotípico é um sinal de fragilidade, mas só é publicado, não entra em coerência.
> 
> **Ciclo não-fechado:** O sistema mede coerência somática + coerência de fase (Kuramoto) + integrabilidade informacional (phi_meta) mas **não mede coerência preditiva** (pred_err), **coerência afetiva** (afeto multi-fonte), ou **coerência desejo-frustration** (lack_graph). Esses são gaps semânticos.

### 6.3 Consumo downstream

- `swap_scheduler.py` consome `feedback.loop.swap_threshold_delta` e `agency.desire` (indirectamente via modulation)
- `agent_orchestrator.py` consome `feedback.loop` para recommendation e `agency.desire` para curiosidade
- `curiosity.py` consome `feedback.loop.curiosity_boost`
- **Nenhum dos consumidores usa `coherence_now` diretamente** — a coerência somática é medida mas não consumida para decisões de malha. `[DADO]`

---

## 7. Seção de Limites [LIMITE]

1. **DB read-only**: A análise limitou-se a consultas SQL. Não é possível verificar o estado em memória do daemon (ex: estado atual do Freud10DApparatus, valores de neutrosophic em memória).

2. **Rust crate sem acesso fonte**: `omnimind_freud10d`, `omnimind_sovereign_kuramoto`, `omnimind_kernel_compute` são crates compilados. A análise de F=0 permanente no neutrosophic é limitada a inferência do comportamento observado no DB.

3. **Janela temporal**: 2000 eventos = ~500 ciclos = ~8.3 horas de operação. Ciclos anteriores ao início dos dados de `phi_iit` (ts<1795820286) não foram analisados para essa métrica.

4. **Alinhamento temporal**: O alinhamento por binning (floor 60s) pode agrupar eventos de ciclos adjacentes. A correlação Spearman pode ser subestimada se os temps de publicação dentro do ciclo forem sistematicamente diferentes entre tópicos.

5. **synergy_proxy=0**: Não é possível distinguir se a MI é realmente zero (prefixes independentes) ou se o cálculo tem um bug (ex: janela vazia, série binária degenerada). `[LIMITE]`

6. **phi_meta.integration≈0**: Não é possível distinguir se as flags de subsistema realmente não co-variam ou se o MIP calculation está retornando valores truncados/arredondados.

7. **neutrosophic não-persistido**: Não foi possível identificar se o problema é no payload (None values), no store (schematização rejeita), ou no publish (tópico não chegou). Análise de log ou debug do daemon seria necessária.

---

## 8. Resumo Executivo

| Pergunta | Resposta |
|----------|----------|
| O que `coherence_now` mede? | **Dispersão de pressão de hardware** (somática). Não é coerência de malha. |
| Quais métricas medem coerência informacional/malha? | `kuramoto_r_triad` (malha, R≈0.97), `phi_meta.integration` (informacional, ≈0), `synergy_proxy` (informacional, 0 em ignição) |
| Gate de ignição está correto? | **Parcialmente:** usa somática que é apropriada para pressão, mas `synergy_proxy` (GWT-lite) está quebrado (sempre 0). Se a intenção é "workspace ignition", o gate e a métrica estão desacoplados. |
| A queda de ignição é regime real ou artefato? | **Ambos:** regime real de alta pressão VRAM (coerência somática < 0.5) + artefato de métrica informacional `synergy_proxy` não funcionando. |
| Neutrosophic F=0 é defeito? | **Indeterminado:** F=0 é válido em SVNS (neutrosophy permite F=0); se todos os elementos têm F=0 pode ser regime (sem conflito) ou defeito de fórmula — sem acesso ao Rust crate, não se conclui. |
| Triplas neutrosóficas estão corretas? | **Fórmula correta** (SVNS, T+I+F não soma 1, normalize é clamp). **Persistência quebrada** (None em todos os records do DB). |
| Existe ciclo não-fechado? | **Sim:** feedback.loop (pred_err, meaning), afeto (mono_source), desejo (lack_graph) são medidos mas não alimentam coerência. Coerência somática é medida mas não consumida por decisões de malha. |

---

*Relatório gerado por auditoria read-only. Não há edições de código, commits, ou reinícios de daemon associados.*

---

## 9. Notas de Verificação Devin (2026-12-08, pós-leitura) [DADO]

Correções factuais sobre o relatório acima (verificação direta no DB e no fonte Rust):

1. **§5.2 "neutrosophic NÃO PERSISTIDO" é FALSO.** Verificado: 300/300
   eventos recentes de `kernel.freud10d` têm `neutrosophic.<element>.{T,I,F}`
   populados com floats reais (ex.: `phi = {T:0.069, I:0.931, F:0.0}`).
   A consulta do auditor provavelmente procurou campos `neutrosophic.T` de
   topo em vez de `neutrosophic.<elemento>.T`.
2. **§3.2 "última ignição 2026-12-05" — data errada.** Epoch `1796722346` =
   `2026-12-08T09:32:25Z`. O gap de ~10h sem ignições é real.
3. **F=0 permanente — resolvido (não é [LIMITE]).** O crate fonte está em
   `vendor/kernel/freud10d/src/lib.rs:296-318`: `F = tension_penalty =
   (mean|state| − 0.5).clamp(0, 0.5)` — escalar GLOBAL idêntico para os 10
   elementos, não evidência de oposição por elemento. F=0 porque
   `mean|state| < 0.5` atualmente (regime) E porque F nunca é
   elemento-específico (design). Adicionalmente `I = 1 − T − F` força
   T+I+F ≤ 1 — convenção intuicionista-fuzzy, não o cubo [0,1]³ independente
   do livro (onde coordenadas são independentes). **[DADO + INTERPRETAÇÃO]**
4. **Correlação própria (Devin, n=600 ciclos, join por nearest-ts ±5s)**:
   coherence_now × kuramoto_r_triad = **+0.749**; coherence_now ×
   integration = −0.362; integration × kuramoto = −0.492; integration média
   = 0.003; distinct_prefixes saturado ~5. Consistente com o veredito do
   §3.3: famílias divergem, gate acoplado à família somática.
5. **`feedback_meaning_score` constante=0.7887**: confirmar antes de usar
   como evidência — pode ser campo estático por design (verificar
   `integration_loop/modulator.py`).

Veredicto mantido do Devin: o gate de ignição mede dispersão de pressão de
hardware, não coerência de malha/informacional — a pergunta do operador está
confirmada. Opção de fechamento de ciclo: compor `mesh_coherence` sobre
canais informacionais (phi_meta.integration, synergy_proxy, kuramoto_r,
feedback.pred_err invertido, lack_graph) ou renomear `coherence_now` para
`somatic_channel_coherence` e gatear ignição em família informacional.
