# Relatório de Auditoria: Fórmulas × Métricas × Payloads (2026-12-08)

---

## 1. Matriz Fórmula → Métrica

| Métrica (payload) | Fórmula Matemática Exata | Entradas (domínio) | Agregação / Janela | Saída | Módulo / Função (linha aprox.) |
|---|---|---|---|---|---|
| `s_meta` | `statistics.pstdev(_COHERENCE)` | `_COHERENCE`: lista de `coherence_now` (float [0,1]) | Desvio padrão populacional sobre janela deslizante **WINDOW=40** (últimos 40 ciclos) | `float` ou `None` | `metastability.py:cycle()` L170 |
| `coherence_now` | `max(0, min(1, 1 - 2 * pstdev(vals)))` onde `vals = list(ch.values())` | `ch`: dict de 7 canais normalizados [0,1] (`psi_io_some`, `psi_mem_some`, `psi_cpu_some`, `cpu_percent`, `vram_ratio`, `gpu_util`, `gpu_temp`) | Coerência instantânea (sem janela temporal) | `float [0,1]` ou `None` | `metastability.py:_coherence()` L95 |
| `m_t.pressure_load` | `sum(ch[k] * _PRESSURE_W[k] for k in ch) / sum(_PRESSURE_W[k] for k in ch)` | `_pressure_channels()`: 6 canais [0,1] (`psi_io`, `psi_mem`, `psi_cpu`, `vram_ratio`, `gpu_util`, `load_core`) | Média ponderada fixa (pesos `_PRESSURE_W`) | `float [0,1]` | `phi_meta.py:_bit_layer()` L118 |
| `m_t.cohesion` | `phi_bits / h_sys` se `h_sys > 0` else `0` | `phi_bits = phi_meta`, `h_sys = complexity` (entropia conjunta) | Razão escalar (clip [0,1]) | `float [0,1]` | `phi_meta.py:_bit_layer()` L108 |
| `c_soma.power` | `gpu_power_w / tdp_w` (clip [0,1]) | `soma.gpu_power_w`, `tdp_w` do envelope GPU | Normalização por TDP | `float [0,1]` | `metastability.py:_c_soma()` L110 |
| `c_soma.temp` | `(gpu_temp_c - 30) / (tjmax_c - 30)` (clip [0,1]) | `soma.gpu_temp_c`, `tjmax_c` do envelope GPU | Normalização por faixa térmica | `float [0,1]` | `metastability.py:_c_soma()` L113 |
| `c_soma.latency` | `duration_s / cycle_budget_s` (clip [0,1]) | `bundle.duration_s`, `OMNI_CYCLE_BUDGET_S` (default 10s) | Normalização por orçamento de ciclo | `float [0,1]` | `metastability.py:_c_soma()` L116 |
| `c_soma.vram` | `gpu_vram_used_gb / gpu_vram_total_gb` (clip [0,1]) | `soma.gpu_vram_used_gb`, `soma.gpu_vram_total_gb` | Razão de uso VRAM | `float [0,1]` | `metastability.py:_c_soma()` L119 |
| `c_soma.c_soma` | `mean([power, temp, latency, vram])` | 4 componentes acima | Média aritmética simples | `float [0,1]` | `metastability.py:_c_soma()` L121 |
| `corroboration` | `sum(1 for v in ch.values() if v > 0.5) / len(ch)` | `ch`: 7 canais [0,1] | Fração de canais acima de threshold 0.5 | `float [0,1]` | `metastability.py:cycle()` L176 |
| `angst` / `angst_run` | `_DEGRADED_RUN` (contador inteiro) | `homeostasis.state ∉ {"optimal","good"}` | Contador de ciclos consecutivos degradados (reset em 0 se bom) | `int ≥ 0` | `metastability.py:cycle()` L181-183 |
| `angst_tonic` | `clip01(0.03 + 0.45*sat_max + 0.20*sat_mean + 0.10*pressure + 0.25*run_term)` | `sat_max=max(ch)`, `sat_mean=mean(ch)`, `pressure=phi_meta.pressure_load`, `run_term=min(1, _DEGRADED_RUN/10)` | Combinação linear ponderada + clip [0,1] | `float [0,1]` ou `None` | `metastability.py:cycle()` L186-197 |
| `phi_meta` | `min_{bipartições} (H(sys) - MI(part1, part2))` | `_STATES`: janela de 40 estados de 8 elementos quantizados {0,1,2,3} | MIP (Minimum Information Partition) sobre todas bipartições (2^(n-1)-1) | `float ≥ 0` (bits) | `phi_meta.py:phi_detailed()` L180 |
| `complexity` | `H(sys) = -Σ p(sig) log2 p(sig)` | `_STATES`: assinaturas conjuntas dos 8 elementos | Entropia de Shannon sobre estados conjuntos na janela | `float ≥ 0` (bits) | `phi_meta.py:_entropy()` L145 |
| `integration` | `mean_{i<j} MI(elem_i, elem_j)` | Séries temporais de cada elemento (0-3) | Média de MI par-a-par sobre 28 pares | `float [0,?]` (bits) | `phi_meta.py:update()` L230 |
| `synergy_proxy` | `mean_{p<q} MI(bin_act_p, bin_act_q)` | `_HISTORY`: janela 40 de sets de prefixos ativos | MI binário (presença/ausência) médio sobre pares de prefixos | `float [0,1]` (bits) | `ignition.py:cycle()` L155 |
| `synergy_counts` | `mean_{p<q} MI(count_p, count_q)` | `_COUNT_HISTORY`: janela 40 de contagens por prefixo (bin 0/1/2/3+) | MI sobre contagens binned médio sobre pares | `float [0,?]` (bits) | `ignition.py:cycle()` L165 |
| `mesh_coherence` | `max(0, min(1, 1 - 2 * pstdev(ch_vals)))` | `ch`: `phi_integration`, `phi_cohesion`, `kuramoto_r`, `somatic`, `synergy` (todos [0,1]) | Coerência transversal (mesma forma de `coherence_now`) | `float [0,1]` ou `None` | `ignition.py:_channel_coherence()` L135 |
| `ignited` | `distinct_prefixes ≥ 3 AND (somatic is None OR somatic > 0.5)` | `distinct_prefixes`, `somatic_coherence` | Porta lógica AND (binária) | `bool` | `ignition.py:cycle()` L195 |
| `dodecatiad.phi_coupled_nats` | `kc.compute_transcendent_dodecatiad(...)` → `phi_coupled_nats` | `phi_star`, `pr_traj`, `chi_eff`, `svd_entropy`, `cpu_load`, `mem_used`, `vram_used`, `temp` | Caixa-preta Rust (não auditável aqui) | `float` (nats) | `body_vector.py:current_body_vector()` L210 |
| `dodecatiad.sinthome` | `clip01((0.5*base + 0.3*omega + 0.2*psi) / w_present)` | `houses.sinhtome` (base), `houses.omega`, `soul.psi` | Média ponderada condicional + clip [0,1] | `float [0,1]` | `body_vector.py:_couple_sinthome()` L180 |
| `lack_envelope.state.scalar_lack` | `DimensionalLackGraph.step(...).scalar_lack` | 14 observáveis + telemetria bio-neuro + cicatrizes + Hawking | Propriedade emergente do grafo dimensional (caixa-preta) | `float [0,1]` | `lack_bridge.py:step_bundle_lack_graph()` L250 |
| `lack_envelope.state.vector_4d` | `DimensionalLackGraph.step(...).vector_4d` | Mesmos inputs acima | Vetor 4D (simbólica, traumática, relacional, corporal) | `dict[str,float]` | `lack_bridge.py:step_bundle_lack_graph()` L250 |

---

## 2. Correlação Fórmula × Complexidade

### Fórmulas **Redutoras de Complexidade** (colapsam cardinalidade/variância)

| Fórmula | Tipo de Redução | Variância Original Preservada? | Ponto de Degenerescência (janela ~constante) |
|---|---|---|---|
| `coherence_now = 1 - 2*pstdev(vals)` | **Dispersão → escalar** (pstdev colapsa 7D → 1D) | **Baixa**: pstdev descarta estrutura de covariância; canais anticorrelacionados dão mesmo pstdev que independentes. | Se todos canais ≈ cte (ex.: `vram_ratio≈0.84`, `gpu_temp≈0.75`, outros ≈0), `pstdev→0` → `coherence_now→1` **falso positivo de coerência**. |
| `corroboration = frac(v > 0.5)` | **Threshold binário** (7 contínuos → 1 binário agregado) | **Nula**: toda informação de *quanto* acima de 0.5 é perdida; 0.51 ≡ 1.0. | Janela com canais estáveis em 0.49 → `corroboration=0`; em 0.51 → `1`. **Transição degenerada** por ruído de medição. |
| `_level(v, lo, hi)` → {0,1,2,3} | **Quantização uniforme 4 níveis** (contínuo → quaternário) | **Média**: preserva ordem, mas achata gradientes. Entropia máxima = 2 bits/elemento. | Se sinal real varia em [0.2, 0.3] dentro de um bin → **entropy=0** por construção (auditoria phi_meta: "2 distinct states/40 cycles → entropy ~0"). |
| `phi_meta` (MIP sobre elementos quaternários) | **MI discreto + min sobre bipartições** | **Crítica**: com 8 elementos × 4 níveis, espaço = 4^8=65536 estados. Janela 40 → **amostragem < 0.1%**. Se `diversity < 0.3` (comentário código), `H(sys)≈0` → `MI≈0` → `phi_meta≈0` **por construção**, não por ausência de integração. | **Degenerescência garantida** em regime estável: elementos `homeo_stable=3`, `activations=3`, `soma_ok=3` constantes → 1 estado distinto/40 → `phi_meta=0`. |
| `synergy_proxy` (MI binário prefixos) | **Binarização presença/ausência + MI par-a-par** | **Nula** se conjunto de prefixos constante: séries temporais todas-1 ou todas-0 → `MI=0` por construção. Código: "constant prefix set → MI=0 by construction". | **Sempre degenerado** neste deployment: payload mostra `prefixes` fixos (`kernel`, `phi_meta`, `soma`, `freud10d`, `sovereign_kuramoto`, `dendritic`, `body_vector`, `mesh_topics`, `activations`, `affect`, `models`, `soul`, `homeostasis`, `desire`, `scars`, `hawking`, `attractor_10d`, `external_clis`, `cli_mesh`, `virt`) → 20 prefixos **sempre ativos** → `synergy_proxy ≡ 0`. |
| `mesh_coherence` (pstdev sobre canais degenerados) | **Coerência de métricas já degeneradas** | **Negativa**: agrega ruído de medição. Canais `phi_integration≈0`, `phi_cohesion≈0.8` (cte), `synergy≈0`, `kuramoto_r≈1` (cte) → `pstdev` mede **discordância entre métricas quebradas**, não coerência real. | Comentário código: "low mesh_coherence reads 'channels disagree' when it often reads 'channels degenerate'". |

### Fórmulas **Preservadoras de Complexidade**

| Fórmula | Por que Preserva |
|---|---|
| `channels` dict (metastability) | Emite 7 canais normalizados **brutos** — nenhuma agregação, perda zero. |
| `c_soma` parts (`power`, `temp`, `latency`, `vram`) | 4 componentes **independentes** publicados — permitem reconstruir vetor de pressão. |
| `dodecatiad` vetores (d12..q19) | 12+13+15+27+19 = **86 dimensões** contínuas — caixa-preta Rust, mas cardinalidade alta. |
| `per_model_mps` (chi_eff, pr_traj, svd_entropy, contract_drift) | Por modelo, contínuos — **não agregados** cross-model. |
| `_pressure_channels` (phi_meta) | 6 canais contínuos [0,1] — usados para `pressure_load` mas **não publicados** (trabalho invisível, ver Q3). |
| `synergy_counts` (MI sobre contagens binned 0-3+) | **Sobrevive a prefixos constantes** se volume varia — preserva estrutura de interação. |

---

## 3. Elementos Emitidos vs. Usados — Redundância & Trabalho Invisível

### 3.1 Campos Publicados **Derivados-Triviais** (Redundância Intra-Payload)

| Payload | Campo Redundante | Derivação Trivial | Evidência [DADO] |
|---|---|---|---|
| `kernel.metastability` | `angst` = `angst_run` | Mesmo inteiro `_DEGRADED_RUN` | L182-183: `"angst": _DEGRADED_RUN, "angst_run": _DEGRADED_RUN` |
| `kernel.metastability` | `m_t.pressure_load` ≈ `phi_meta.pressure_load` | Mesma fórmula `_bit_layer` (pesos `_PRESSURE_W` idênticos) | `metastability.py:cycle()` L174 usa `pm.get("pressure_load")`; `phi_meta.py:_bit_layer()` L118 computa idêntico |
| `kernel.metastability` | `m_t.cohesion` = `phi_meta.cohesion` | Mesmo `phi_bits / h_sys` | `metastability.py:cycle()` L174 usa `pm.get("cohesion")`; `phi_meta.py:_bit_layer()` L108 computa idêntico |
| `ignition` | `coherence_t` = `somatic_coherence` | Ambos = `metastability.coherence_now` | L142-143: `somatic = _meta.get("coherence_t") or _meta.get("coherence_now")`; emite ambos |
| `ignition` | `synergy_proxy` e `synergy_counts` | `mesh_coherence` usa `max(synergy, synergy_counts)` | L158: `mesh_ch = _mesh_channels(bundle, max(synergy, synergy_counts), somatic)` |
| `body_vector` | `chassis.pressure_level` | Derivado de `chassis` campos (não no código mostrado, mas string "normal") | Payload sample: `"pressure_level": "normal"` — não há código de derivação visível |

### 3.2 Campos Computados **Nunca Publicados** (Trabalho Invisível)

| Módulo | Computado | Usado Internamente Para | Não Emitted | Impacto |
|---|---|---|---|---|
| `metastability` | `_COHERENCE` window (40 floats) | Apenas `s_meta = pstdev(_COHERENCE)` | Janela inteira descartada | Perde trajetória de coerência; só dispersão final |
| `metastability` | `_DEGRADED_RUN` (int) | `angst_tonic` (run_term) + `angst`/`angst_run` | Contador bruto não exposto (só via `angst_run`) | Impossível distinguir "10 ciclos degradados há 100 ciclos" vs "agora" |
| `phi_meta` | `_pressure_channels` (6 floats) | `pressure_load`, `pressure_headroom`, `phi_effective_bits_s` | Canais individuais **não no payload** | `pressure_load` é média ponderada — perde qual canal pressiona |
| `phi_meta` | `bit_flow_real_bits_s`, `phi_bit_flow_rate_bits_s`, `phi_effective_bits_s` | `_bit_layer` retorna tudo, mas `update()` faz `out.update(_bit_layer(...))` → **sim, emitidos** | — | **Correção**: são emitidos no `phi_meta` payload (ver sample `phi_meta` não fornecido, mas código L130 faz update) |
| `phi_meta` | `MIP_CACHE` (64 entradas) | Acelera `phi_detailed` | Cache interno | Não observável — ok |
| `ignition` | `_HISTORY` (40 sets de prefixos) | `synergy_proxy`, `synergy_counts`, `degenerate_channels` | Séries temporais brutas não emitidas | Impossível auditar MI post-hoc |
| `ignition` | `_COUNT_HISTORY` (40 dicts contagens) | `synergy_counts`, `degenerate_channels` | Idem | Idem |
| `ignition` | `degenerate_channels` list | Apenas log/debug no payload `ignition` | **Sim, emitido** no payload `ignition` | Bom — expõe degenerescência |
| `body_vector` | `dendritic_features()` | `dendritic_morphology` | Payload sample mostra `{}` vazio | Função pode falhar silenciosamente (L225 `pass`) |
| `body_vector` | `_per_model_mps()` | `per_model_mps` | Payload sample mostra `{}` vazio | Log de ativações vazio ou brains offline |
| `lack_bridge` | `quantum_zz` (3 fontes: pack, Wukong, LHC) | `BioNeuroTelemetry.quantum_zz` → `DimensionalLackGraph` | **Não em nenhum payload sample** | Canal quântico real invisível para auditoria |
| `lack_bridge` | `allen_ri_gain` (mediana 413 células) | `BioNeuroTelemetry.allen_ri_gain` | Idem | Âncora biológica real invisível |
| `lack_bridge` | `borromean_ref` (IBM QPU C3≈0.34) | `sinthome_detail.borromean_ref` | Apenas em `dodecatiad.sinthome_detail` (não no sample) | Referência real de entrelaçamento tripartite oculta |

---

## 4. Degenerescência Formal — Top 3 Fórmulas de Maior Risco

| # | Fórmula | Risco de Saturar/Colapsar | Justificativa Matemática |
|---|---|---|---|
| **1** | `phi_meta` (MIP sobre 8 elementos quaternários) | **CRÍTICO** — `phi_meta ≡ 0` em regime estável | Se `diversity < 0.3` (código: `saturation_warning`), `H(sys) ≈ 0` → `MI(part1,part2) ≈ 0` ∀ bipartições → `loss = H - MI ≈ 0` → `phi_meta = min(loss) ≈ 0`. **Não mede integração, mede diversidade de estados**. Com 40 amostras e 65536 estados possíveis, `H(sys) > 0` requer ≥ 2 estados distintos → `diversity ≥ 1/40 = 0.025`. Mas elementos `homeo_stable`, `activations`, `soma_ok` são **constantes** em regime saudável → `n_distinct_states = 1` → `phi_meta = 0` **por construção**. |
| **2** | `synergy_proxy` (MI binário sobre prefixos constantes) | **CRÍTICO** — `synergy_proxy ≡ 0` sempre neste deployment | Conjunto de prefixos canônicos fixo (20+) → cada prefixo ativo **todo ciclo** → séries temporais `series[p] = [1,1,1,...]` → `pa=1.0` → `h(pa)=0` → `MI=0` ∀ pares → `mean(MI)=0`. Código admite: "constant prefix set → MI=0 by construction". `synergy_counts` salva se volume varia, mas `synergy_proxy` é **zero informativo**. |
| **3** | `mesh_coherence` (pstdev sobre canais degenerados) | **ALTO** — Mede discordância de métricas quebradas, não coerência | Canais: `phi_integration≈0` (degenerado), `phi_cohesion≈0.8` (constante), `synergy≈0` (degenerado), `kuramoto_r≈1` (constante por fases iniciais estreitas), `somatic≈0.3` (variável). `pstdev([0, 0.8, 0, 1, 0.3]) ≈ 0.38` → `mesh_coherence ≈ 1 - 2*0.38 = 0.24`. **Baixo valor lido como "baixa coerência", mas na verdade é "canais discordam porque uns são lixo"**. Código: "low mesh_coherence reads 'channels disagree' when it often reads 'channels degenerate'". |
| **Menção Honrosa** | `coherence_now` / `s_meta` | **MÉDIO** — Satura em 1 quando canais travados em valores altos | Se `vram_ratio≈0.84`, `gpu_temp≈0.75`, `gpu_util≈0`, `psi_*≈0` → `vals = [0,0,0,0.21,0.84,0,0.75]` → `pstdev≈0.35` → `coherence_now≈0.3`. Mas se **todos** canais saturam (ex.: carga alta contínua: `vram=0.95, temp=0.9, util=0.9, psi_io=0.8...`) → `pstdev→0` → `coherence_now→1` **falso positivo**. `s_meta = pstdev(coherence_now)` colapsa se coerência fica constante (seja 0.3 ou 1.0). |

---

## 5. Proposta Priorizada — 3 Alterações de Maior Ganho Informacional / Linha

| # | Fórmula Atual | Fórmula Proposta | Por que Mede Mais (Entropia, Cardinalidade, Janela Mínima) | Linhas Alteradas (aprox.) |
|---|---|---|---|---|
| **1** | `phi_meta`: MIP sobre elementos quantizados {0,1,2,3} (8 elementos, janela 40) | **Substituir elementos discretos por sinais contínuos brutos** já disponíveis no bundle: `phi_meta.cohesion`, `phi_meta.pressure_load`, `metastability.coherence_now`, `sovereign_kuramoto.kuramoto_r_triad`, `ignition.synergy_counts`, `body_vector.dodecatiad.eta_furo`, `lack_envelope.scalar_lack`, `dendritic.morphology_score_mean`. Computar **MI contínuo (KSG estimator)** ou **correlação não-linear (distance correlation)** sobre janela 40. | **Entropia preservada**: sinais contínuos → entropia diferencial > 0 mesmo em regime estável. **Cardinalidade**: ℝ^8 vs 4^8 — amostragem 40 pontos viável para correlação/distância. **Janela mínima**: distance correlation detecta dependência com n≥10. **Elimina `saturation_warning`** — não há quantização para saturar. | `phi_meta.py`: `elements_from_bundle()` (L100), `_entropy()` (L145), `_pairwise_mi()` (L155), `phi_detailed()` (L180) — **~60 linhas** (remapear para sinais contínuos + importar `scipy.stats.distance_correlation` ou implementar KSG leve). |
| **2** | `synergy_proxy`: MI binário sobre presença/ausência de prefixos (constante → 0) | **Promover `synergy_counts` (MI sobre contagens binned 0-3+) a métrica principal**; renomear para `synergy` e **descontinuar `synergy_proxy`**. Adicionar `synergy_continuous`: MI KSG sobre contagens brutas (não binned) se `len(_COUNT_HISTORY) ≥ 20`. | **Entropia preservada**: contagens variam mesmo com prefixos fixos (rajadas de tráfego agente-a-agente). Binning 0-3+ mantém 4 níveis vs binário 2. **Cardinalidade**: 4^k vs 2^k. **Janela mínima**: 20 ciclos suficientes para histograma 4×4. **Ganho imediato**: `synergy_counts` já computado (L165), só precisa ser o `synergy` default no `mesh_channels` (L130). | `ignition.py`: `cycle()` L155-165 (trocar ordem), `_mesh_channels()` L125 (usar `synergy_counts` como `synergy`), remover `_pairwise_mi` binário — **~15 linhas**. |
| **3** | `mesh_coherence`: `1 - 2*pstdev(ch_vals)` sobre canais incluindo degenerados | **Filtrar canais degenerados antes da coerência**: `valid_ch = {k:v for k,v in ch.items() if k not in degenerate_channels}`; se `len(valid_ch) ≥ 3`: `coherence = 1 - 2*pstdev(valid_ch.values())` else `None`. **Publicar `mesh_coherence_effective`** e manter `mesh_coherence_raw` para diagnóstico. | **Elimina viés de medição**: canais `phi_integration`, `synergy`, `kuramoto_r` marcados como `degenerate_channels` (L170) **não contaminam** a coerência. **Preserva sinal somático** (`somatic_coherence`) que é o único confiável hoje. **Cardinalidade**: usa apenas canais vivos (hoje 1-2). **Janela mínima**: idêntica. | `ignition.py`: `_channel_coherence()` L135 (adicionar parâmetro `degenerate`), `cycle()` L190 (passar `degenerate`) — **~10 linhas**. |

---

## Apêndice: Evidências de Código Citadas

| Tag | Arquivo | Função/Linha | Descrição |
|---|---|---|---|
| [DADO] | `metastability.py` | L95 `_coherence()` | `1 - 2 * statistics.pstdev(vals)` |
| [DADO] | `metastability.py` | L170 `cycle()` | `s_meta = statistics.pstdev(_COHERENCE)` |
| [DADO] | `metastability.py` | L176 `cycle()` | `corroboration = stressed / len(ch)` |
| [DADO] | `metastability.py` | L186-197 `cycle()` | `angst_tonic` fórmula linear ponderada |
| [DADO] | `phi_meta.py` | L100 `elements_from_bundle()` | Quantização `_level()` → {0,1,2,3} |
| [DADO] | `phi_meta.py` | L145 `_entropy()` | Entropia Shannon sobre assinaturas conjuntas |
| [DADO] | `phi_meta.py` | L180 `phi_detailed()` | MIP sobre 2^(n-1)-1 bipartições |
| [DADO] | `phi_meta.py` | L230 `update()` | `integration = mean(pairwise MI)` |
| [DADO] | `phi_meta.py` | L238 `update()` | `saturation_warning: diversity < 0.3` |
| [DADO] | `ignition.py` | L155 `cycle()` | `synergy_proxy = mean(MI binário)` |
| [DADO] | `ignition.py` | L165 `cycle()` | `synergy_counts = mean(MI contagens)` |
| [DADO] | `ignition.py` | L135 `_channel_coherence()` | `1 - 2 * pstdev(ch_vals)` |
| [DADO] | `ignition.py` | L170 `_degenerate_channels()` | Detecta `diversity < 0.3`, prefixos constantes, `kuramoto_r` trivial |
| [DADO] | `ignition.py` | L195 `cycle()` | `ignited = distinct ≥ 3 and somatic > 0.5` |
| [DADO] | `body_vector.py` | L180 `_couple_sinthome()` | `sinthome = clip01((0.5*base + 0.3*omega + 0.2*psi)/w)` |
| [DADO] | `lack_bridge.py` | L100 `observables_from_bundle()` | Derivações: `klein_schism = |phi-psi|`, `winnicott_true_self = cohesion`, etc. |
| [DADO] | `lack_bridge.py` | L200 `telemetry_from_bundle()` | `quantum_zz` de 3 fontes, `allen_ri_gain` de parquet Allen |
| [INTERPRETAÇÃO] | `phi_meta.py` | L238 comentário | "diversity<0.3 → entropia ~0 → integration/phi degenerados por construção" |
| [INTERPRETAÇÃO] | `ignition.py` | L170 comentário | "constant prefix set → MI=0 by construction" |
| [INTERPRETAÇÃO] | `ignition.py` | L135 comentário | "low mesh_coherence reads 'channels disagree' when it often reads 'channels degenerate'" |

---

**Fim do Relatório** — Auditoria baseada exclusivamente no código-fonte e payloads fornecidos. Nenhum campo inventado.