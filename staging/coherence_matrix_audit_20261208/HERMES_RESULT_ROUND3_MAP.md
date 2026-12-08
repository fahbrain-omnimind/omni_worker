# HERMES ROUND 3 — Mapeamento para de-degeneração

**Data**: 2026-12-08  
**Status**: read-only, mapeamento estrutural completo  
**Escopo**: kernel.phi_meta, kernel.workspace (ignition), sinais contínuos, window, neutrosophic

---

## Q1 — Consumidores de `kernel.phi_meta`

### Tabela: campo → consumidores (file:line)

| Campo | Consumidor | File:line | Como lê |
|-------|-----------|-----------|---------|
| `phi_meta` (o valor MIP) | scheduler (publish) | scheduler.py:335-336 | `bundle["phi_meta"] = pm; _publish("kernel.phi_meta", pm)` |
| `phi_meta` | scheduler → phi_iit gate | scheduler.py:349 | `bool(bundle.get("phi_meta", {}).get("phi_meta", 0.0) > 0.0)` — **BINÁRIO** |
| `phi_meta` | metastability.m_t | metastability.py:144-145 | `pm.get("pressure_load")`, `pm.get("cohesion")` |
| `phi_meta` | host_state | host_state.py:164-168 | `phi_meta.get("active_subsystems")` ou `len(phi_meta.get("elements") or [])` → `sovereign_daemons_active_n` |
| `phi_meta` | ignition._mesh_channels | ignition.py:144-148 | `pm.get("integration")`, `pm.get("cohesion")` → canais `phi_integration`, `phi_cohesion` |
| `phi_meta` | ignition._degenerate_channels | ignition.py:180-184 | `pm.get("diversity") < 0.3` → flag `phi_integration`, `phi_cohesion` degenerados |
| `phi_meta` | system_blanket | system_blanket.py:48-49 | `sys_synergy` = `workspace.synergy_proxy` (fallback `n_active_prefixes`) — **não lê phi_meta diretamente** |
| `phi_meta` | dashboard index.html | soul/static/index.html:1734,1889,1912,2318 | exibe `k.phi_meta`, `k.cohesion`, `sm.pressure_headroom` |
| `phi_meta` | dashboard superapp.html | soul/static/superapp.html:1592,1674,1697,2103 | idem |
| `phi_meta` | dashboard docs/index.html | docs/index.html:2075,3001 | idem |
| `phi_meta` | docs/data/dashboard/latest.json | latest.json:273,288,290,1098-1115,1740-1768 | armazena `phi_meta`, `cohesion`, `diversity`, `n_distinct_states`, etc. |
| `phi_meta` | docs/dashboard.html | dashboard.html:579,626-647 | exibe `phi_meta`, `pressure_load`, `pressure_headroom`, `bit_flow_real`, `phi_effective_bits_s` |
| `phi_meta` | docs/design/OW-MATH-001 | OW-MATH-001_phi_definitions.md:35-38 | documentação: `mip_side_a/b/top3`, `n_distinct_states`, `diversity` |
| `phi_meta` | docs/audit | OW-AUD-013, OW-AUD-015, OW-AUD-016, OW-SYN-001 | referências cruzadas |
| `phi_meta` | tests | test_homeostasis.py:89,99,111,122,135,146,150; test_p0_factual_fixes.py:50,66,71; test_kernel_loop_regression.py:156 | `_reset()`, `update(bundle)` |
| `phi_meta` | docs/studies | OW-STU-020_pyphi_iit3_gemma_circuit_audit.md:28 | `corr(phi_meta, synergy_proxy) = 0.06994` |

### Campos específicos e seus consumidores

| Campo | Consumidor | File:line | Nota |
|-------|-----------|-----------|------|
| `integration` | ignition._mesh_channels | ignition.py:145-146 | `ch[f"phi_{field}"]` |
| `integration` | docs/dashboard.html | dashboard.html:1449 | label 'pressure_load [TXT]' — não, isso é pressure. `integration` não aparece diretamente no dashboard JS |
| `cohesion` | metastability.m_t | metastability.py:145 | `m_t["cohesion"] = pm.get("cohesion")` |
| `cohesion` | ignition._mesh_channels | ignition.py:147-148 | `ch["phi_cohesion"]` |
| `cohesion` | dashboards (index.html, superapp.html) | index.html:1889; superapp.html:1674; docs/index.html:1743 | exibem `k.cohesion` |
| `complexity` (entropia H) | **nenhum consumidor fora de phi_meta.py** | — | Calculado mas não lido externamente [DADO] |
| `diversity` | ignition._degenerate_channels | ignition.py:181-184 | `diversity < 0.3` → flag degenerados |
| `diversity` | dashboards | index.html:1735; superapp.html:1593; docs/index.html:2075 | exibem `k.distinct_states/40 (k.diversity)` |
| `diversity` | docs/data/dashboard/latest.json | latest.json:288 | armazena |
| `n_distinct_states` | dashboards | index.html:1735,2325; superapp.html:1593,2110; docs/index.html:2075,3001; docs/data/dashboard:latest.json:288,1115,2704 | exibem e armazenam |
| `n_distinct_states` | scripts/dashboard_export.py | dashboard_export.py:614-616 | exporta para JSON |
| `elements` | host_state | host_state.py:167 | `len(phi_meta.get("elements") or [])` |
| `elements` | ignition._degenerate_channels | ignition.py:188-195 | usado indiretamente via `_HISTORY` |
| `mip_side_a`, `mip_side_b` | **nenhum consumidor** | — | Calculados, persistidos no JSON dashboard, mas **não lidos por código** [DADO] |
| `mip_top3` | **nenhum consumidor** | — | idem [DADO] |
| `element_states` (novo) | **nenhum consumidor** | — | Adicionado em phi_meta.py:254, **não lido por ninguém** [DADO] |
| `saturation_warning` (novo) | **nenhum consumidor** | — | Adicionado em phi_meta.py:255-256, **não lido por ninguém** [DADO] |
| `pressure_load` | metastability.m_t | metastability.py:144 | `m_t["pressure_load"] = pm.get("pressure_load")` |
| `pressure_load` | system_blanket | system_blanket.py:144 | `sys_pressure = pick(m_t, "pressure_load")` |
| `pressure_load` | dashboards | index.html:647,1152,1449-1450,1714,1889,1913,2311; superapp.html:647,1152,1714,1889; docs/index.html:769,1152,1714,1889,2011 | exibe e armazena |
| `pressure_headroom` | dashboards | index.html:647,1153,1759,1889,1914,2312; superapp.html:647,1153,1759,1889; docs/index.html:769,1153,1889,2011 | exibe e armazena |
| `phi_effective_bits_s` | dashboards | index.html:628,1713,1768; superapp.html:628,1592,1677 | exibe `phi_effective_bits_s` |
| `bit_flow_real_bits_s` | dashboards | index.html:626,1709,1764; superapp.html:626,1592,1673 | exibe `bit_flow_real` |
| `phi_integrated_bits` | **nenhum consumidor** | — | Calculado em _bit_layer, nunca consumido fora [DADO] |

### Consumidores que assumem flags BINÁRIAS

**[DADO]** `scheduler.py:349` — o gate do phi_iit lê `phi_meta > 0.0` como booleano:
```python
1 if bool(bundle.get("phi_meta", {}).get("phi_meta", 0.0) > 0.0) else 0
```
Isso colapsa toda a informação do MIP em um bit. É o único consumidor binarizante.

---

## Q2 — Fontes contínuas por elemento

### Tabela: elemento → campo_bundle → tipo → range_observado → fonte

**[DADO]** baseado em últimos 100 ciclos de `data/shared_workspace.sqlite`, query reproduzida abaixo.

| Elemento (phi_meta flag) | Campo bundle | Tipo | Range observado (100 ciclos) | Fonte (arquivo:linha) |
|-------------------------|--------------|------|------------------------------|----------------------|
| `activations` | `models[n].n_records` (somado) | int ≥ 0 | min=0, max=2, mean=0.6, median=0; 48/100 com records>0 | scheduler.py:coletado de models; phi_meta.py:124 |
| `affect_analyst` | `affect.analyst` (presença) | bool | presente 100/100 ciclos | phi_meta.py:125 |
| → contínuo: `affect.analyst.attention_entropy_mean` | `affect.analyst.attention_entropy_mean` | float | min=3.9752, max=3.9778, mean=3.9768 (praticamente constante) | phi_meta.py:125 usa apenas `bool(affect.get("analyst"))` |
| → contínuo: `affect.analyst.attention_entropy_max` | `affect.analyst.attention_entropy_max` | float | presente mas não reportado acima (não available em todos ciclos) | — |
| → contínuo: `affect.analyst.novelty` | `affect.analyst.novelty` | float | não disponível (None em todos ciclos) | — |
| → contínuo: `affect.analyst.flow` | `affect.analyst.flow` | float | não disponível (None em todos ciclos) | — |
| `affect_executor` | `affect.executor` (presença) | bool | presente 100/100 ciclos | phi_meta.py:126 |
| → contínuo: `affect.executor.attention_entropy_mean` | `affect.executor.attention_entropy_mean` | float | min=3.9615, max=3.9615, mean=3.9615 (constante) | — |
| → contínuo: `affect.executor.novelty`, `.flow` | idem | float | None em todos ciclos | — |
| `homeo_stable` | `homeostasis.state` | string | optimal: 92, good: 7, warning: 1 (99/100 ótimo+boa) | phi_meta.py:129 binariza `in ("optimal", "good")` |
| → contínuo: `homeostasis.angst` | `homeostasis.angst` | int | contador de timesteps degradados (varia) | — |
| `mesh_active` | `mesh_topics` (lista) | list | len: min=0, max=28, mean=27.2, median=28; 97/100 com len>0 | phi_meta.py:130 binariza `bool(bundle.get("mesh_topics"))` |
| → contínuo: `len(mesh_topics)/max_esperado` | `len(mesh_topics)` | int | ver acima; normalizar por /28 ou por max histórico | — |
| `soma_ok` | `soma.cpu_percent` | float | min=8.2, max=81.8, mean=27.6; 100/100 < 95% | phi_meta.py:127 binariza `< 95` |
| → contínuo: `1 - cpu/100` ou `1 - cpu/threshold` | `soma.cpu_percent` | float | ver acima; normalizar | — |
| `soul_phi` | `soul.phi` | float | min=0.3791, max=0.4381, mean=0.4056; 100/100 > 0.2 | phi_meta.py:128 binariza `> 0.2` |
| → contínuo: `soul.phi` direto | `soul.phi` | float | ver acima; já contínuo [0,1] | — |
| → contínuo: `soul.psi` | `soul.psi` | float | disponível no bundle | — |
| → contínuo: `soul.sigma` | `soul.sigma` | float | disponível no bundle | — |

### SQL reproduzível

```sql
-- Q2: extrair sinais contínuos dos últimos 100 ciclos
SELECT
    ts,
    (SELECT COUNT(*) FROM json_each(payload_json, '$.models')) as n_models,
    json_extract(payload_json, '$.models') as models,
    json_extract(payload_json, '$.affect.analyst') as affect_analyst,
    json_extract(payload_json, '$.affect.executor') as affect_executor,
    json_extract(payload_json, '$.homeostasis.state') as homeo_state,
    json_extract(payload_json, '$.homeostasis.angst') as homeo_angst,
    json_array_length(json_extract(payload_json, '$.mesh_topics')) as mesh_topics_len,
    json_extract(payload_json, '$.soma.cpu_percent') as soma_cpu,
    json_extract(payload_json, '$.soul.phi') as soul_phi,
    json_extract(payload_json, '$.soul.psi') as soul_psi,
    json_extract(payload_json, '$.soul.sigma') as soul_sigma,
    json_extract(payload_json, '$.metastability.coherence_now') as meta_coherence,
    json_extract(payload_json, '$.metastability.angst') as meta_angst,
    json_extract(payload_json, '$.metastability.c_soma') as meta_c_soma,
    json_extract(payload_json, '$.freud10d.tension') as freud_tension,
    json_extract(payload_json, '$.freud10d.structural.hopf_regime') as freud_hopf,
    json_extract(payload_json, '$.phi_meta.phi_meta') as phi_meta_val,
    json_extract(payload_json, '$.phi_meta.diversity') as phi_diversity,
    json_extract(payload_json, '$.phi_meta.n_distinct_states') as phi_n_distinct,
    json_extract(payload_json, '$.phi_meta.element_states') as phi_element_states,
    json_extract(payload_json, '$.phi_meta.pressure_load') as pressure_load,
    json_extract(payload_json, '$.phi_meta.pressure_headroom') as pressure_headroom,
    json_extract(payload_json, '$.workspace.ignited') as ws_ignited,
    json_extract(payload_json, '$.workspace.distinct_prefixes') as ws_distinct,
    json_extract(payload_json, '$.workspace.synergy_proxy') as ws_synergy,
    json_extract(payload_json, '$.workspace.mesh_coherence') as ws_mesh_coherence,
    json_extract(payload_json, '$.workspace.degenerate_channels') as ws_degenerate
FROM events
WHERE topic = 'kernel.cycle'
ORDER BY ts DESC
LIMIT 100;
```

### Observação crítica

**[DERIVADO]** Os candidatos contínuos `attention_entropy_mean` (analyst e executor) são **praticamente constantes** (variação < 0.003) nos últimos 100 ciclos. Isto é consistente com o round-2: o bundle está saturado em regime estável. Para de-degeneração real, é necessário ou (a) usar sinais de **outros** tópicos do bundle (ex.: `drift.attention_entropy_mean` que pode variar mais) ou (b) aceitar que a janela de 40 ciclos está mostrando regime estacionário.

---

## Q3 — Consumidores de `kernel.workspace` (ignition)

### Tabela: campo → consumidores (file:line)

| Campo | Consumidor | File:line | Como usa |
|-------|-----------|-----------|---------|
| `ignited` | scheduler (publish condicional) | scheduler.py:504-506 | `if ig.get("ignited"): _publish("kernel.workspace.ignition", ig)`; sempre publica `kernel.workspace` |
| `ignited` | dashboard index.html | soul/static/index.html:1690,1736,2327 | exibe `GWT IGNITED (N prefixes)` ou `GWT SUB-THRESHOLD`, `TRUE/FALSE` |
| `ignited` | dashboard superapp.html | soul/static/superapp.html:1548,1594,2112 | idem |
| `ignited` | dashboard docs/index.html | docs/index.html:2025,2075,3001,3140 | idem |
| `ignited` | docs/data/dashboard/latest.json | latest.json:290,1751,1776 | armazena `false` |
| `distinct_prefixes` | dashboard index.html | soul/static/index.html:1690,1736,2328 | exibe contagem |
| `distinct_prefixes` | dashboard superapp.html | soul/static/superapp.html:1548,1594,2113 | idem |
| `distinct_prefixes` | dashboard docs/index.html | docs/index.html:2025,2075,3002,3141 | idem |
| `distinct_prefixes` | docs/data/dashboard/latest.json | latest.json:291,1740,1762 | armazena |
| `synergy_proxy` | system_blanket | system_blanket.py:49,134 | `sys_synergy = pick(w, "synergy_proxy")` com fallback `n_active_prefixes` |
| `synergy_proxy` | dashboard index.html | soul/static/index.html:1737,2329,1889 | exibe `k.synergy_proxy.toFixed(4) nats` |
| `synergy_proxy` | dashboard superapp.html | soul/static/superapp.html:1595,2114,1677 | idem |
| `synergy_proxy` | dashboard docs/index.html | docs/index.html:2076,3002,2076 | idem |
| `synergy_proxy` | docs/data/dashboard/latest.json | latest.json:292,1740,1765 | armazena `0.0` |
| `mesh_coherence` | docs/data/dashboard/latest.json | latest.json:1743,1768 | armazena `0.2453` |
| `mesh_coherence` | **nenhum consumidor de código** | — | Calculado e persistido, **não lido por código** [DADO] |
| `degenerate_channels` | **nenhum consumidor de código** | — | Calculado em _degenerate_channels, **não lido externamente** [DADO] |
| `synergy_counts` | **nenhum consumidor de código** | — | Calculado, **não lido** [DADO] |
| `prefix_event_counts` | **nenhum consumidor de código** | — | Calculado, **não lido** [DADO] |
| `prefixes` (lista) | **nenhum consumidor de código** | — | Exibido apenas no dashboard JSON como telemetria [DADO] |

### Nota

**[DADO]** `system_blanket.py:134` é o **único consumidor de código** que lê `synergy_proxy` do workspace (e apenas como `sys_synergy` para o sistema de nodes do PyPhi). Todos os outros consumidores são dashboards (exibem, não tomam decisão).

**[INTERPRETAÇÃO]** O gate de ignição `ignited` é publicado condicionalmente — mas o payload completo `kernel.workspace` é publicado todo ciclo. O sistema opera com `ignited=false` nos últimos 100 ciclos medidos (Q4 mostra regime sub-threshold: `coherence_now ≈ 0.2453 < THETA_COHERENCE=0.5`).

---

## Q4 — Window por ciclos vs tempo

### Distribuição de períodos de ciclo (últimas 200 diffs)

| Métrica | `kernel.cycle` | `kernel.metastability` | `kernel.workspace` |
|---------|---------------|------------------------|---------------------|
| N diffs | 199 | 199 | 199 |
| **min** | 11.5344s | 3.3282s | 11.5355s |
| **mediana** | **61.2581s** | **61.2861s** | **61.2584s** |
| **max** | 71.3057s | 71.3092s | 71.3052s |
| mean | 60.0513s | — | — |
| stdev | 7.8713s | — | — |
| Q1 | 61.2021s | — | — |
| Q3 | 61.5651s | — | — |

### SQL reproduzível

```sql
-- Q4a: período de ciclo (diffs de ts em kernel.cycle, últimas 200)
WITH ordered AS (
    SELECT ts, LEAD(ts) OVER (ORDER BY ts DESC) as next_ts
    FROM events WHERE topic='kernel.cycle'
    ORDER BY ts DESC LIMIT 200
)
SELECT
    COUNT(*) as n,
    MIN(next_ts - ts) as min_s,
    MAX(next_ts - ts) as max_s,
    AVG(next_ts - ts) as mean_s,
    -- median via percentil
    SUM(CASE WHEN next_ts - ts >= 0 THEN 1 ELSE 0 END) as valid_count
FROM ordered
WHERE next_ts IS NOT NULL;

-- Q4b: mesma análise para metastability e workspace
-- (substituir 'kernel.cycle' por 'kernel.metastability' ou 'kernel.workspace')
```

### Quem assume cadência fixa?

**[DADO]** Ninguém assume cadência fixa explicitamente. O scheduler define `INTERVAL_S` como **mínimo** (não como período fixo):
- scheduler.py: `INTERVAL_S` — usado como `interval_s` no `KernelDaemon`, mas `run_cycle` é chamada e o ciclo real dura `duration_s` (variável, 1.17s–1.55s nos últimos 100 ciclos, medida no próprio bundle).

**[INTERPRETAÇÃO]** O período de ciclo é **variável** (CV ≈ 13%). Isto é esperado pois o ciclo inclui I/O de GPU, chiamadas de brain, etc. Se a janela de 40 ciclos fosse convertida para **temporal** (ex.: "últimos 40 minutos"), o comportamento mudaria significativamente — com período mediano de ~61s, 40 ciclos ≈ 40 minutos de dados, mas a distribuição tem cauda longa (até 71s).

**[LIMITE]** Nenhum consumidor documentado assume janela temporal. Todos usam `WINDOW=40` ciclos. Se a de-degeneração introduzir métricas temporais, o contrato de "40 ciclos" precisa ser reexaminado explicitamente.

---

## Q5 — Neutrosophic por canal (viabilidade)

### Campos existentes para derivar F (evidência CONTRA coerência) por canal

A função `ignition._mesh_channels` já computa 5 canais por ciclo:

| Canal | Fonte no bundle | Valor normalizado | Observação |
|-------|-----------------|-------------------|------------|
| `phi_integration` | `phi_meta.integration` | [0,1] clamp | MI entre pares de elementos |
| `phi_cohesion` | `phi_meta.cohesion` | [0,1] clamp | fração de entropia integrada |
| `kuramoto_r` | `sovereign_kuramoto.kuramoto_r_triad` | [0,1] clamp | ordem de fase freud10d |
| `synergy` | `synergy_proxy` ou `synergy_counts` (max) | [0,1] clamp | MI entre prefixos |
| `somatic` | `metastability.coherence_t` ou `coherence_now` | [0,1] clamp | dispersão de pressão (1-2*pstdev) |

### Derivações de F por elemento (sugestões)

**[INTERPRETAÇÃO]** As seguintes derivações são **propostas**, não implementadas. Cada uma usa um sinal contínuo diferente do bundle para derivar evidência CONTRA coerência (F alto = baixa confiança no canal).

| Canal neutrosophic | F derivado de | Campo no bundle | Lógica |
|--------------------|---------------|-----------------|--------|
| `phi_integration` | F_alt ← `1 - integration` se diversity<0.3 | `phi_meta.diversity` + `phi_meta.integration` | quando diversity baixa, integration é degenerado → F alto [DADO: round-2 confirmou] |
| `phi_integration` | F_alt ← `1 - integration` | `phi_meta.integration` direto | fallback simples |
| `phi_cohesion` | F_alt ← `1 - cohesion` | `phi_meta.cohesion` | idem |
| `kuramoto_r` | F_alt ← `1 - r` se `hopf_regime == 'chaotic'` | `freud10d.structural.hopf_regime` + `kuramoto_r_triad` | regime caótico invalidates medida de fase |
| `kuramoto_r` | F_alt ← `1 - r` se `state_vec` pstdev < 0.05 | `freud10d.state_vec` | já detectado em _degenerate_channels como condição |
| `synergy` | F_alt ← `1 - synergy` se `distinct_prefixes < 2` | `workspace.distinct_prefixes` | sem variedade de prefixos, MI é 0 por construção |
| `synergy` | F_alt ← `1 - synergy_counts` se `series_active < 2` | `_HISTORY` interno (não no bundle) | condição de degeneracy já detectada |
| `somatic` | F_alt ← `1 - coherence_now` se `pressure_load > 0.5` | `phi_meta.pressure_load` | pressão alta invalida coerência somática |
| `somatic` | F_alt ← `1 - coherence_now` se `cohesion` baixo | `phi_meta.cohesion` | coesão baixa = sistema fragmentado |
| **novo: predic_err-》F** | F ← `pred_err_normalizado` | `attractor.pred_err` ou `attractor.H_current` | erro de predição alto = modelo incapaz de prever → F alto para todos os canais |
| **novo: freud_tension-》F** | F ← `tension/10` | `freud10d.tension` | tensão freudiana alta = conflito interno → F alto (já em host_state como `freud_tension`) |
| **novo: psi_intensity-》F** | F ← `intensity` | `desire.intensity` | desejo intenso sem satificação → F alto (já em `desire_execution_rate` no host_state) |
| **novo: homeo_state-》F** | F ← `1` se state not in optimal/good | `homeostasis.state` | estado degradado → F alto |

### Viabilidade

**[DERIVADO]** As derivações factíveis hoje (sem código novo) são:
1. `F_phi_integration = 1 - phi_meta.diversity` (se diversity<0.3, F≈0.91-0.95 com dados reais)
2. `F_kuramoto = 1 - kuramoto_r` (se hopf_regime='chaotic' ou state_vec pstdev<0.05)
3. `F_synergy = 1 - synergy_proxy` (se distinct_prefixes<2)
4. `F_somatic = 1 - coherence_now` (se pressure_load>0.5)

**[LIMITE]** Os canais `phi_integration` e `phi_cohesion` ** já são flagados como degenerados** pelo próprio `ignition._degenerate_channels` quando `diversity < 0.3` (97/100 ciclos nos dados reais). Implementar neutrosophic com F derivado desses mesmos campos seria circular — a de-degeneração deve vir de **fontes externas** aos canais do mesh (ex.: `attractor.pred_err`, `desire.intensity`, `homeostasis.state`).

---

## Resumo executivo

| Pergunta | Resposta curta |
|----------|---------------|
| Q1 — consumidores phi_meta | scheduler (publica + gate binarizante), metastability (pressure_load, cohesion), ignition (integration, cohesion, diversity), host_state (elements, active_subsystems), system_blanket (indireto via synergy), dashboards (exibem tudo). `element_states`, `saturation_warning`, `mip_top3`, `mip_side_a/b`, `phi_integrated_bits` **não têm consumidores**. |
| Q1 — binarização | Apenas `scheduler.py:349` binariza `phi_meta > 0.0` para o gate do phi_iit |
| Q2 — sinais contínuos | `soul.phi` (já contínuo), `soma.cpu_percent` (contínuo, 8.2-81.8), `len(mesh_topics)` (27.2 médio), `homeostasis.angst` (contador). `attention_entropy_mean` é **constante** (~3.97) — não serve como sinal contínuo distinto |
| Q3 — consumidores workspace | system_blanket (synergy_proxy), dashboards (ignited, distinct_prefixes, synergy_proxy). `mesh_coherence`, `degenerate_channels`, `synergy_counts`, `prefix_event_counts` **não têm consumidores de código** |
| Q4 — período de ciclo | Variável: mediana 61.26s, CV≈13%, range 11.5-71.3s. Ninguém assume cadência fixa |
| Q5 — F por canal | Derivações viáveis: `F=1-diversity` (para phi_integration/cohesion), `F=1-synergy` (se <2 prefixos), `F=1-coherence_now` (se pressão alta). Para **novos** sinais de F: `attractor.pred_err`, `freud.tension`, `desire.intensity`, `homeostasis.state` |

---

Arquivo: `staging/coherence_matrix_audit_20261208/HERMES_RESULT_ROUND3_MAP.md`  
**(este documento)**
