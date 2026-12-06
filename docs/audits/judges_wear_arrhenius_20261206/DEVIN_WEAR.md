# DEVIN_WEAR — Acoplamento de Desgaste Físico (Arrhenius / Rainflow / Histerese) na GPU do omni_worker

**Juiz**: DEVIN_WEAR · **Data**: 2026-12-06 · **Fatias**: (1) simular a física de
Arrhenius + rainflow/ciclo térmico do `omnimind-kilombo-sovereign` sobre a série
real de GPU em `data/somatic_probes.sqlite`, comparando o sinal macro/temporal de
desgaste vs o `vagus_gpu_throttle` estático saturado; (2) desenhar o acoplamento
exato no omni_worker (arquivos, schema em `kernel.coupling_snapshot`, limiares de
gate sem saturação falsa).

Estatuto epistêmico: **[DADO]** medido/verificado com fonte · **[DERIVADO]**
calculado de dados · **[INTERPRETAÇÃO]** leitura/design · **[LIMITE]** restrição
conhecida. Toda a leitura foi read-only; nenhum serviço foi tocado; nenhum arquivo
fora deste documento foi escrito.

---

## 1. Sumário executivo

- O gate atual de pressão de GPU é **puramente estático**: `vram_percent ≥ 80%`
  já liga `gpu_pressure` (WARNING) e `≥ 90%` liga `gpu_state='critical'`
  (`homeostasis.py:70-84`). `_vagus_gpu_throttle` (`host_state.py:311-337`) é a
  fração de eventos `kernel.homeostasis` da última hora sob pressão — **satura em
  1.0 sempre que a VRAM fica ≥80% por 1h**. Verificado ao vivo: `vagus_gpu_throttle=1.0`
  e `vagus_gpu_saturated=true` em todos os `kernel.coupling_snapshot` recentes,
  com `vram_ratio=0.9399` e `gpu_temp_c` oscilando 62→74→68→66 °C **sem que o
  gate mude** — ele não enxerga temperatura, potência, duty cycle nem ciclos.
- A física de desgaste do kilombo (`arrhenius_empirical_v1`) portada **exatamente**
  sobre os 8.893 probes reais produz um sinal **real, lento e temporalmente
  discriminativo**: `cumulative_wear` 0.050→0.0666 na janela, com dias inteiros de
  wear zero (GPU fria) e picos de ~3.8e-3/dia quando T>65 °C sustentado.
- **52 horas** da série acumulam wear térmico com `frac_vram≥0.90 < 0.5` (GPU
  compute-bound quente com VRAM baixa — o gate estático cego) e **2 horas** têm
  VRAM ≥90% com wear≈0 (VRAM cheia mas GPU fria/ociosa — falso positivo).
- O canal rainflow (ASTM E1049-85 + Norris-Landzberg/Coffin-Manson) funciona e
  detecta 1.228 ciclos fechados, mas o `damage_miner=2.49e-11` é **~9 ordens de
  grandeza abaixo** do acúmulo Arrhenius — é um canal de contagem/amplitude
  informativo, não de dano absoluto [DERIVADO].
- Desenho proposto: novo `src/omni_coworker/soma/gpu_wear.py` (tracker + gate
  `GpuWearGate` com histerese), publicação `kernel.gpu_wear`, seção `wear` no
  `kernel.coupling_snapshot`, lane `gpu_wear` em `plasticity_resource`, e limiares
  calibrados nos percentis observados — **sem tocar** nos eixos de capacidade
  (vram_ratio para o swap_scheduler, temp_ratio instantâneo).

---

## 2. O gate estático atual — cadeia exata

| Estágio | Arquivo:linha | O que faz |
|---|---|---|
| Probe | `src/omni_coworker/soma/probe.py:22-100` | pynvml→nvidia-smi: `temp_c`, `util_percent`, `vram_used_gb`, `vram_total_gb`, `power_w` por GPU |
| Persistência | `src/omni_coworker/soma/probe.py:364-380` + `soma/somatic_store.py` | `probe_recorded()` grava em `data/somatic_probes.sqlite` (`probes.extra_json.gpu.gpus[0]`) |
| Flatten | `src/omni_coworker/kernel_daemon/features.py:69,86-90` | `gpu_vram_used_gb`, `gpu_vram_total_gb`, `gpu_util_percent`, `gpu_power_w`, `gpu_temp_c` no `bundle.soma` |
| Homeostase | `src/omni_coworker/kernel_daemon/homeostasis.py:122-137` | `metrics_from_soma()` lê `soma.gpu.gpus[0]` (payload **cru**, aninhado) → `vram_percent` |
| Thresholds | `homeostasis.py:70-75,82-84` | `_state_from_percent`: WARNING≥80, CRITICAL≥90, EMERGENCY≥95; `get_gpu_state()` = eixo VRAM |
| Publicação | `kernel_daemon/scheduler.py:252-255` | `homeo.regulate(raw["soma"])` → `_publish("kernel.homeostasis", homeo_out)` a cada 60 s |
| Vagus GPU | `kernel_hooks/host_state.py:311-337` | `_vagus_gpu_throttle(cutoff)`: fração de eventos 1h com `gpu_state=='critical'` **ou** `gpu_pressure` (este cobre WARNING≥80%) |
| Host state | `host_state.py:712-714` | injeta `vagus_gpu_throttle`/`vagus_sedative_modulator` no dict flat do kernel |
| Snapshot | `kernel_daemon/scheduler.py:59-158` | `_build_coupling_snapshot()` → `vagus.*`, `saturation.vagus_gpu_saturated = vagus_gpu>0.99` (l.155), publicado em `kernel.coupling_snapshot` (l.466-468) |
| Consumidores | `integration_loop/modulator.py:153-154` | `homeo.gpu_state=='critical'` + `rec=='executor'` → `prompt_suffix="[regime:execute:gpu_throttle]"` |
| | `psychoanalysis/plasticity_resource.py:144-176` | `assess_vram_pressure`: `vram_ratio≥0.9` → `HOLD_BOUNDARY` → `_has_hold` em `modulator.py:162-164` → `swap_threshold_delta+0.05` |
| | `orchestration/swap_scheduler.py:147-158,182-207` | evict do executor quando `ratio≥evict_at` (0.9 − delta), reload ≤0.75 |
| | `kernel_daemon/regime.py:105-112`, `metastability.py:50-55,78-80`, `phi_meta.py:52-53,66-68` | `vram_ratio`/`gpu_temp_c` como canais de pressão/PH/coerência |

**Fatos verificados [DADO]:**

- `gpu_state`/`gpu_pressure` só existem nos eventos desde **2026-12-06 10:56 UTC**
  (commit `ee6cd8d` "GPU não rebaixa mais o estado global"). Antes disso os eventos
  têm `gpu_state=NULL` e **entram no denominador** de `_vagus_gpu_throttle` sem
  poder contar como pressão — diluição do sinal na janela de 1h.
- Últimas 6 h: **212/212 eventos** `kernel.homeostasis` com `gpu_state∈{critical,
  warning}`; `vram_percent` min 85.6 / média 90.9 / máx 94.7 →
  `vagus_gpu_throttle=1.0` contínuo, `vagus_gpu_saturated=true` em todos os 5
  `kernel.coupling_snapshot` inspecionados (18:57→19:52 UTC).
- `vagus_gpu_throttle` **não é lido pelo kernel Rust**: `affect.rs` consome apenas
  `vagus_sedative_modulator` (`vendor/kernel/kernel_compute/src/affect.rs:78,490,513`).
  O canal GPU hoje é telemetria + suffix de prompt + HOLD_BOUNDARY de postura —
  não modula o vetor afetivo 28d.

**Diagnóstico [INTERPRETAÇÃO]:** o gate mede *quantos modelos estão carregados*
(capacidade), não *quanto a GPU está sendo desgastada* (degradação). Saturação aqui
não é o problema em si — é a **dessincronia**: VRAM ≥80% permanece pinned por
horas/dias (dois llama-server residentes) enquanto a temperatura real oscila
31–81 °C. O sinal estático não tem: taxa, derivada, duty cycle, amplitude de ciclo,
memória/histerese. Exatamente o que a física do kilombo fornece.

---

## 3. A física de desgaste do kilombo — fórmulas e constantes

### 3.1 Wear Arrhenius empírico (`arrhenius_empirical_v1`)

Fonte canônica: `omnimind-kilombo-sovereign/omnimind-native/crates/omnimind-kernel-core/src/thermal.rs:1601-1666`
(port exato de `src/consciousness/somatic_sensor.py:54-77,330-400`).

```
k_eff   = α · k_ref / cycle_s                                [1/s]
f(T)    = exp( −Ea/kB · (1/T_K − 1/T_ref_K) )
dW      = k_eff · f(T) · dt_wear        se T > t_base (65 °C), senão 0
recovery= {0.10 | 0.025} · k_eff · f(T) · dt_anneal   em zonas de conforto
dt_wear = clamp(dt, 0, 120 s);  dt_anneal = clamp(dt, 0, 60 s)
thermal_memory: mem ← max(mem·exp(−0.005·dt_anneal), stress);  stress=clip((T−45)/55,0,1)
cohesion = clip01( instant_cohesion(T) · (1 − 0.15·wear − 0.25·mem) )
           instant_cohesion: 1.0 se T≤30; 0.0 se T≥100; senão 1−(T−30)/70
cumulative_wear = clamp(wear + dW − recovery, 0.05, 1.0)   # piso = "cicatriz"
homeostatic_alert = cohesion < 0.55 AND cumulative_wear > 0.45
cohesion_regime   = green ≥0.70 / yellow ≥0.50 / red <0.50
```

Constantes [DADO — `thermal.rs:1628-1640` fallback; `somatic_sensor.py:68-77`; `revisao/lattice_wear_rescale_20261014.md`]:

| Parâmetro | Fallback hard-coded | Calibração viva documentada | Fonte |
|---|---|---|---|---|
| `k_ref_per_cycle` | 4.190393e-5 SoH/ciclo @65 °C | idem | fade medido MetSuperCap INRIM 10F_3: −4.190%/1000 ciclos, R²=0.9938, n=13 (`datasets/metsupercap/.../fade_analysis_data.json`, DOI 10.5281/zenodo.23364244) |
| `cycle_s` | 155.0 s | idem | 8800 ciclos / 15.79 d do teste real |
| `t_ref_k` / `t_base_c` | 338.15 K / 65.0 °C | idem | temperatura do teste / baseline de excursão |
| `ea_ev` (writer) | 0.30 | **0.0201** | 0.0201 eV = média ponderada R² das 4 EDLC Brand1 multi-temp (`revisao/esr_T_thermal_dependence_20261014.md`, citado em `rescale_wear_empirical.py:56-60`) |
| `alpha` | 0.216944 | **0.269760** | de-rating ciclo-máquina vs ciclo-cap, calibrado p/ vida observada ~115 d → wear 0.50 (meia-vida) |
| `recovery_deep/moderate` | 0.10 / 0.025 | idem | fração da taxa de acúmulo (reescala de 2026-10-14) |
| `kB` | 8.617333262145e-5 eV/K | idem | `thermal.rs:1574` |

**Ressalva de deriva [LIMITE]:** `runtime_config/lattice_wear_empirical_calibration.json`
**não existe neste checkout** — o writer cairia no fallback (Ea=0.30, α=0.216944).
A documentação (`revisao/lattice_wear_rescale_20261014.md`) declara o JSON como
"fonte da verdade" com Ea=0.0201/α=0.269760. Simulei **as duas** calibrações; a
diferença na trajetória é <3% (ver §4.2) porque f(T)≈1,0–1,55 na faixa observada.

### 3.2 Fadiga térmica rainflow (ASTM E1049-85 + Norris-Landzberg/Coffin-Manson)

Fonte: `somatic_sensor.py:149-212` (`ThermalRainflowFatigue`), testado em
`tests/consciousness/test_thermal_rainflow_fatigue.py`.

```
reversals: filtro de micro-ruído |ΔT| < 1.0 °C; mantém só extremos locais
           (slope_prev·slope_curr < 0 → append; senão substitui o último)
laço fechado de 3 pontos (s0,s1,s2) quando |s1−s0| ≤ |s2−s1|:
    ΔT      = |s1−s0|
    damage  += ΔT^q · exp(−Ea_rf/(kB·T_max_K)) / a_scale
constantes: Ea_rf=0.65 eV, q=2.1, a_scale=1e6  (__init__ defaults)
saída por amostra: delta_fatigue → somado a wear_increment (somatic_sensor.py:372-373)
```

O dano é aditivo ao `cumulative_wear` a cada `push_sample` e aparece nos retornos
`rainflow_cycle_damage`/`rainflow_total_miner` (`somatic_sensor.py:466-467`).

### 3.3 Histerese residual H_t (contexto do estudo)

`src/continuity/hysteresis_operator.py:105-156` — fórmula canônica
`H_t = ((A−A₀)/(1−A₀))·(1−σ_res/σ_init)`, benchmark UPenn H_t≈0.0634; usada no
kilombo para histerese alostática de longo prazo (janelas de 48 h, decaimento
Δ=11.2%). Não entra na simulação do wear (escala temporal incompatível com o
ciclo de 60 s), mas é a âncora conceitual do `thermal_memory` exponencial
(λ=0.005/s ≈ meia-vida ~139 s de estresse residual por amostra — na prática a
memória satura no `thermal_stress` corrente a cada passo quente).

### 3.4 Resultados da calibração (contexto E-04)

`revisao/E04_beta_wear_exponente_20261014.md` [DADO]: sobre 1.280.001 pares do
próprio modelo, **β efetivo=0.0133** (sublinear) e **Ea efetivo=0.0214 eV** ≈
0.0201 adotado — o modelo é internamente consistente, mas a circularidade é
declarada: "dW/dt é derivado de T pelo próprio modelo; o teste valida a forma
funcional, não física nova". Consequência prática: **o Arrhenius do writer é quase
um integrador de duty-cycle** — f(70 °C)=1.010, f(80 °C)=1.030 com Ea=0.0201.

---

## 4. Simulação sobre a série real de GPU

### 4.1 Dados [DADO]

`data/somatic_probes.sqlite::probes` — **8.893 linhas** (o BRIEF diz 8800+),
`2026-11-04T10:07Z → 2026-12-06T19:51Z` (span 32,4 d), cadência mediana 60,7 s.
Campos usados: `extra_json.gpu.gpus[0]` = `{name:"NVIDIA L4", temp_c, util_percent,
vram_used_gb, vram_total_gb=24.153, power_w}`.

- `temp_c`: min 31 / média 57,33 / máx 81 °C; **47,6% das amostras >65 °C**
- `vram_ratio`: média 0,725 / máx ~1,0; **41,0% ≥0,80** (gpu_pressure), **23,1% ≥0,90** (critical)
- `power_w`: min 16,6 / média 51,5 / máx 434,9 W
- **Cobertura [LIMITE]**: 40 gaps >300 s — inclui **360,9 h** (12-nov→27-nov),
  **138,9 h** (06-nov→11-nov), 68,4 h (28-nov→01-dez), 23,5 h (04→05-dez).
  Apenas **13 dias com dados**, 8 com ≥500 amostras; ~141,7 h efetivas (18% do span).
  Os caps do modelo (`dt_wear≤120 s`, `dt_anneal≤60 s`) impedem que downtime acumule
  wear — portado fielmente.

### 4.2 Trajetória de wear (port exato do writer)

Simulação determinística, `dt` derivado dos timestamps ISO, rainflow incluído:

| Métrica | live (Ea=0.0201, α=0.269760) | fallback (Ea=0.30, α=0.216944) |
|---|---|---|
| `cumulative_wear` final | **0,0666** (piso 0,05) | 0,0683 |
| soma de incrementos brutos | 0,0179 | 0,0187 |
| `dW/dt` líquido médio | +1,18e-4/h | +1,30e-4/h |
| piores horas (`ΔW`) | 2,7e-4/h (05-dez, T≈74-77 °C) | 3,4e-4/h |
| pior dia (`ΔW` bruto) | 05-dez: +3,8e-3 (T̄=72,6 °C, 84%>65 °C) | 05-dez: +4,1e-3 |
| dia zero-wear | 01-dez: T̄=33,5 °C → inc=0 | idem |
| `cohesion` (semântica chassi) | média 0,576; green 3.424 / yellow 1.101 / red 4.368 amostras | — |
| `thermal_memory` | média 0,287 / máx 0,655 | — |

[DERIVADO] A projeção é coerente com a convenção de meia-vida do soberano:
~142 h ativas → wear 0,067; a ~1,3e-4/dia médio → ~0,5 em ~120 dias de duty
semelhante (o rescale mirou exatamente 114,8 d → 0,50 para o chassi).

### 4.3 Rainflow sobre a série real

[DERIVADO] **1.228 ciclos fechados**, `damage_miner=2,49e-11`:

- Amplitudes: p50=**1,0 °C** (micro-ciclos no piso do filtro), p90=6 °C,
  p99=31 °C, máx=**50,0 °C**
- Ciclos ≥20 °C: **33** no total (máx 8/dia em 05-nov; 7/dia em 02 e 03-dez)
- O ciclo de 50 °C (01-dez 18:22) e o de 44 °C (05-dez 04:27) **nascem em
  fronteiras de gap** — artefato: o rainflow trata a série como contínua e um gap
  de 68 h cria um par de reversões espúrio de amplitude total [LIMITE → ver §6].
- `damage_miner` é ~9 ordens abaixo do acúmulo Arrhenius (0,0179 bruto): com
  `a_scale=1e6` o canal é **informativo** (contagem/amplitude de ciclos), não
  quantitativo [DERIVADO]. O gate não deve ler `damage_miner` como dano real.

### 4.4 Comparação: desgaste macro/temporal vs gate estático

Proxy fiel de `_vagus_gpu_throttle` sobre a série de probes (fração de amostras
na janela de 1 h com `vram_ratio≥0,80` — união de `gpu_pressure`∨`critical`):

- média=0,396; **22,6% das janelas 1 h saturadas ≥0,99** (critério ≥0,80);
  10,6% no critério ≥0,90.
- Ao vivo no barramento (72 h): mean=0,157, **11/77 janelas ≥0,99**; últimas 6 h
  100% dos eventos em critical/warning → throttle=1,0 contínuo [DADO].

Cruzamento horário (161 horas com dados):

- **52 horas** com `gross_wear>5e-5` **e** `frac_vram≥0,90<0,5` — desgaste térmico
  sem saturação de VRAM (GPU quente compute-bound, ex.: 04-dez 01:00 wear=2,68e-4
  com f90=0,00; 28-nov 21:00 idem). **Falso negativo do gate estático.**
- **2 horas** (05-nov 08-09 h) com `f90=1,00` **e** wear≈0 — VRAM cheia, GPU fria.
  **Falso positivo.**
- Correlações diárias [DERIVADO]: `pearson(ΔW_dia, T̄_dia)=0,80` >
  `pearson(ΔW_dia, frac_vram≥0,90)=0,66` — o desgaste segue a **temperatura**,
  não a ocupação de memória.
- `pearson(power_w, temp_c)=−0,025` [DERIVADO] — potência instantânea **não**
  prediz temperatura nesta série (massa térmica + amostragem instantânea do
  `power.draw`). `power_w` fica como contexto (`c_soma`, Landauer em `phi_meta.py:79-82`),
  **não** como driver de Arrhenius [INTERPRETAÇÃO].

**Leitura macro [INTERPRETAÇÃO]:** o sinal de desgaste é um integrador lento
(dias), bimodal (hora quente ≈ duty≈1,0 ou fria ≈0), e só satura quando a
*excursão térmica* é sustentada — não quando a VRAM está cheia. Nos dias frios
(01-dez) o wear é zero mesmo que modelos estejam alocados; nas horas quentes com
VRAM baixa (compute-bound) o wear corre máximo com o gate estático "verde".

---

## 5. Desenho do acoplamento no omni_worker

Princípio [INTERPRETAÇÃO]: **manter os eixos de capacidade intactos** (VRAM =
"cabe o modelo?" → swap_scheduler; temp_ratio instantâneo = "está quente agora?"
→ HOLD_BOUNDARY térmico) e adicionar um **terceiro eixo: degradação acumulada**
("quanto já foi desgastado / qual a taxa atual?"). O gate de desgaste nunca lê
`vram_ratio`; o gate de capacidade nunca lê wear.

### 5.1 Novo módulo `src/omni_coworker/soma/gpu_wear.py`

```
GpuWearTracker
  .step(gpu: dict, ts: float) -> dict      # 1× por ciclo do kernel (60 s)
  estado interno: cumulative_wear, thermal_memory, rainflow(ThermalRainflowFatigue
                  portado), janelas rate/duty (ring ~1440 amostras = 24 h),
                  gate_state + contadores de histerese, last_ts
  persistência: data/gpu_wear_state.json — escrita atômica tmp+os.replace
                (mesmo padrão de swap_scheduler._persist, swap_scheduler.py:107-123);
                reidrata no boot (scheduler já reidrata _STATE, scheduler.py:33-41)
```

- **Calibração viva**: `runtime_config/gpu_wear_calibration.json` com invalidação
  por mtime — réplica do padrão `_load_wear_calibration` do soberano
  (`somatic_sensor.py:82-95`); env `OMNI_GPU_WEAR_CALIB_JSON`; fallback = constantes
  da tabela §3.1 com `model="gpu_wear_v1_arrhenius_empirical"`.
- **Gap handling [INTERPRETAÇÃO — desvio justificado do port soberano]**: se
  `dt > GAP_RESET_S = 300 s`, esvaziar `rainflow.reversals` antes do push (mata o
  artefato do ciclo de 50 °C na fronteira de gap, §4.3). Wear/anneal já são
  protegidos pelos caps 120/60 s. Registrar `gap_s` no payload.
- **Saída por ciclo** (publicada em `kernel.gpu_wear` e embutida no bundle):

```python
{
  "model": "gpu_wear_v1_arrhenius_empirical",
  "calibration": {"ea_ev":…, "alpha":…, "k_ref_per_cycle":…, "cycle_s":155.0,
                  "t_base_c":65.0, "t_ref_k":338.15, "kb_ev":8.617333262145e-5},
  "ts": …, "gpu_temp_c": …, "vram_ratio": …, "power_w": …, "util_percent": …,
  "cumulative_wear": …, "thermal_memory": …, "cohesion": …,
  "cohesion_regime": "green|yellow|red", "homeostatic_alert": bool,
  "wear_increment": …, "wear_recovery": …,
  "acc_rate_1h": …,          # Σ incrementos brutos na última hora [wear/h]
  "acc_rate_norm_1h": …,     # acc_rate_1h / (k_eff·3600) — ciclos-ref/h
  "thermal_duty_1h": …,      # fração de amostras com T>65 °C na última hora
  "shock_cycles_1h": …,      # ciclos rainflow fechados com ΔT≥20 °C na última hora
  "rainflow": {"cycles_total":…, "damage_miner":…, "reversals_open":…, "max_amp_c":…},
  "excursion": bool,         # acc_rate_norm_1h > max(0.5, 2.5·mediana_24h)
  "gate": {"state": "green|yellow|red", "pressure": 0.0|0.5|1.0,
           "reason": "…", "hyst_streak": …},
  "gap_s": …,
}
```

### 5.2 Máquina de estados `GpuWearGate` — limiares calibrados nos dados

Percentis observados (§4/§5.3): `acc_rate_norm_1h` p50=0,22 / p90=1,02 /
máx=1,03; `thermal_duty_1h` bimodal (p50=0,44, p75=1,00); amplitude horária
p50=9 °C, p90=26 °C; rainflow ≥20 °C: 33 ciclos/13 dias (~2,5/dia ativo).

| Estado | Entrada (qualquer uma, com persistência) | Saída (histerese) |
|---|---|---|
| **red** | `cohesion<0.50` (limiar do próprio modelo, `thermal.rs:1785-1791`) **ou** `homeostatic_alert` **ou** (`acc_rate_norm_1h≥1.0` ∧ `thermal_duty_1h≥0.8` por ≥3 ciclos) **ou** `shock_cycles_1h≥3` | exige 10 ciclos consecutivos fora do critério red **e** `cohesion≥0.55` |
| **yellow** | `cohesion∈[0.50,0.70)` **ou** `acc_rate_norm_1h∈[0.6,1.0)` **ou** `shock_cycles_1h∈[1,2]` **ou** `excursion` | 5 ciclos consecutivos green-eligible → green |
| **green** | default | — |

- `gpu_wear_pressure = {green:0.0, yellow:0.5, red:1.0}` — discreto e auditável
  (mesmo estilo de `ResourceState`, `homeostasis.py:40-45`).
- Por que não satura falsamente [INTERPRETAÇÃO]: (a) `acc_rate_norm` satura em
  ~1,03 por construção (f_T≈1 com Ea=0,0201) → o critério red exige **conjunção**
  com `thermal_duty_1h≥0,8` sustentada — dispara só quando a excursão é real e
  persistente, e **des-satura** quando T<65 °C por ~1 h; (b) `excursion` compara
  com a mediana das últimas 24 h — detecta *mudança de regime* (ex.: benchmark
  `cosmo_postfix_500` ligando), que é o pedido do BRIEF ("macro/temporal");
  (c) `cohesion` traz a histerese intrínseca do modelo (wear+memória) — o gate
  herda memória sem estado extra.
- Fail-open: sem histórico suficiente para a mediana (<6 h), `excursion=False` e
  valem só os limiares absolutos; probe sem `temp_c` → `step()` retorna
  `gate.state` anterior com `gap_s` marcado (nunca inventa desgaste).

### 5.3 Pontos de integração (arquivo:linha → mudança)

1. **`kernel_daemon/scheduler.py` `_run_cycle`**, após o bloco homeostasis
   (após l.255, antes de `publish_feedback` l.464):
   ```python
   try:
       from ..soma.gpu_wear import get_tracker
       _gpu = (((raw.get("soma") or {}).get("gpu") or {}).get("gpus") or [{}])[0]
       gw = get_tracker().step(_gpu if isinstance(_gpu, dict) else {}, t0)
       bundle["gpu_wear"] = gw
       _publish("kernel.gpu_wear", gw)
   except Exception:
       logger.exception("gpu_wear failed")
   ```
   O `bundle["gpu_wear"]` flui de graça para `_build_coupling_snapshot` (l.466),
   `derive_modulation` e `assess_worker_bundle`.
2. **`kernel_daemon/scheduler.py::_build_coupling_snapshot`** (l.119-158): nova
   seção `"wear"` (schema §5.4) + `saturation.wear_gate_active =
   gate.state != "green"`. Manter `vagus.*` e `vagus_gpu_saturated` **intocados**
   (dashboards legados); a migração semântica é: `vagus_gpu_saturated` = "VRAM
   pinned" (capacidade) vs `wear_gate_active` = "degradação térmica ativa".
3. **`kernel_hooks/host_state.py::_ecosystem_extras_compute`** (l.670-731):
   adicionar `"gpu_wear_pressure"`, `"gpu_wear_state"`,
   `"gpu_wear_rate_norm_1h"`, `"gpu_thermal_duty_1h"` lidos de
   `bus.latest("kernel.gpu_wear")` (padrão `collect_kernel_bundle`, l.45-53) —
   TTL 60 s do `_ecosystem_cache` já cobre o custo.
4. **`psychoanalysis/plasticity_resource.py`**: novo
   `ResourceLane.GPU_WEAR="gpu_wear"` + dataclass `GpuWearInputs` +
   `assess_gpu_wear()` → `HOLD_BOUNDARY` somente quando `gate.state=="red"` (ou
   yellow+excursion); `READY_TO_PROTOTYPE` em green. Wire em
   `assess_worker_bundle` (l.361-393) lendo `bundle["gpu_wear"]`. **Não remover**
   `assess_vram_pressure` — capacity e degradation são eixos distintos.
5. **`integration_loop/modulator.py`** (l.150-157): estender a lógica de suffix —
   `rec=="executor"` e `gpu_wear.gate.state=="red"` →
   `"[regime:execute:wear_throttle]"`; e `_has_hold(postures, {"gpu_wear"})` no
   bloco l.159-166 para `swap_threshold_delta+0.05` **ganho por física**, não por
   VRAM pinned. O suffix `gpu_throttle` atual (l.153, via `homeo.gpu_state`)
   permanece para saturação instantânea de capacidade.
6. **`kernel_daemon/regime.py`**: adicionar `feeds["wear_rate_norm"]` (l.105-112)
   a partir de `bundle["gpu_wear"]["acc_rate_norm_1h"]` — o Page-Hickley já
   existente vira o detector de mudança de regime da taxa de desgaste
   (`kernel.regime_shift`), fechando o eixo "macro/temporal" sem código novo de
   detecção.
7. **`orchestration/swap_scheduler.py`** (opcional, flag `OMNI_SWAP_WEAR_GATE=1`):
   bloquear apenas o **reload temporizado** (l.211-212) quando wear gate red —
   recarregar ~9 GB numa GPU termicamente exausta é o op de risco; o **evict**
   por VRAM permanece intacto (capacidade).
8. **`vendor/kernel/kernel_compute/src/affect.rs`** (fase 2, opcional): ler
   `gpu_wear_pressure` flat e modular `stress`/`capacity` como
   `vagus_sedative_modulator` (l.78,486-490) — hoje `vagus_gpu_throttle` é
   publicado mas **não consumido** pelo kernel (§2).

### 5.4 Schema `kernel.coupling_snapshot` — adição proposta

```jsonc
{
  "ts": …, "code_version": …, "boot_ts": …,
  "soma": { /* inalterado */ },
  "homeostasis": { /* inalterado */ },
  "vagus": { "vagus_gpu_throttle": …, "vagus_sedative_modulator": … },   // legado intacto
  "wear": {                     // NOVO — gpu_wear_v1
    "model": "gpu_wear_v1_arrhenius_empirical",
    "cumulative_wear": 0.0666, "thermal_memory": 0.287, "cohesion": 0.576,
    "cohesion_regime": "yellow", "homeostatic_alert": false,
    "acc_rate_norm_1h": 0.48, "thermal_duty_1h": 0.48,
    "shock_cycles_1h": 0, "excursion": false,
    "rainflow": {"cycles_total": 1228, "damage_miner": 2.49e-11,
                 "reversals_open": 5, "max_amp_c": 50.0},
    "gate": {"state": "yellow", "pressure": 0.5, "reason": "acc_rate_norm_1h in [0.6,1.0)"},
    "calibration": {"ea_ev": 0.0201, "alpha": 0.269760, "t_base_c": 65.0},
    "gap_s": 0.0
  },
  "saturation": {
    "attractor_ceiling": …, "s_meta_low": …,
    "vagus_gpu_saturated": …,          // legado: VRAM pinned
    "wear_gate_active": true,          // NOVO: gate.state != green
    "entropy_missing": …
  }
}
```

### 5.5 Limiares — justificativa numérica [DERIVADO]

| Sinal | p10 | p50 | p90 | p99 | máx | Limiar proposto |
|---|---|---|---|---|---|---|
| `acc_rate_norm_1h` | 0,00 | 0,22 | 1,02 | 1,03 | 1,03 | yellow ≥0,6 · red ≥1,0 ∧ duty≥0,8 ∧ 3 ciclos |
| `thermal_duty_1h` | 0,00 | 0,44 | 1,00 | 1,00 | 1,00 | conjunção com rate (bimodal — nunca sozinho) |
| `shock_cycles_1h` (ΔT≥20 °C) | — | ~0 | — | — | 8/dia | yellow ≥1 · red ≥3 |
| `cohesion` | — | 0,576 | — | — | — | yellow <0,70 · red <0,50 (limiares do modelo soberano) |
| `acc_rate_1h` bruto | 0 | 5,85e-5 | 2,68e-4 | 2,69e-4 | 2,70e-4 wear/h | informativo; projetar teto 1,0 em ~1 ano de taxa máx |

### 5.6 Testes propostos (herméticos, `tests/test_gpu_wear.py`)

- `tmp_path` state file + série sintética: T≤65 °C → `cumulative_wear` não sobe;
  T>65 °C sustentado → sobe; T<50,5 °C → recovery em direção ao piso 0,05.
- Gap >300 s → `rainflow.reversals` resetado (sem ciclo espúrio de 50 °C).
- Gate: sequência sintética fria→quente→fria verifica histerese (entradas exigem
  persistência; red→yellow exige 10 ciclos).
- `kernel.coupling_snapshot`: bundle com `gpu_wear` → `snap["wear"]["gate"]` e
  `saturation.wear_gate_active` presentes; ausente → `None` fail-open (mesmo
  padrão de `vagus_gpu` em `scheduler.py:84-92`).

---

## 6. Limites e honestidade epistêmica

- **[LIMITE] Ea=0,0201 eV é de EDLC** (mesma classe química do fade-âncora), não
  de silício/BGA da GPU — extrapolação declarada; f_T≈1,01–1,03 na faixa
  observada → o acúmulo é ~integrador de duty-cycle. O gate compensa usando
  `acc_rate_norm`+`duty`+`shock`+`cohesion` (multi-sinal) em vez de confiar no
  fator Arrhenius. O próprio soberano mantém uma camada de discriminação separada
  (Ea=0,1096 eV, `arrhenius_wear_calibration.py:51`).
- **[LIMITE] `damage_miner` rainflow é decorativo em magnitude** (2,5e-11 vs
  1,8e-2 de acúmulo): não usar como dano quantitativo; usar contagem/amplitude.
- **[LIMITE] power_w não correlaciona com temp_c** (r=−0,025) nesta série — não
  dirigir Arrhenius por potência; `temp_c` (temperature.gpu) é o driver correto.
- **[LIMITE] Cobertura esparsa**: 13 dias com dados em 32,4 d de span; percentis
  de limiar são provisórios — re-derivar após ~30 d contínuos de probes.
- **[LIMITE] Semântica de coesão é do chassi soberano** (CPU/NVMe/PCH a ~75-95 °C);
  portada para GPU L4 (31-81 °C) os regimes green/yellow/red ficam "mais frios"
  que o regime de referência — os limiares 0,70/0,50 são os do modelo e devem ser
  re-justificados quando houver telemetria de junction/hotspot (hoje só
  `temperature.gpu` é lido, `probe.py:43,87`).
- **[LIMITE] `vagus_gpu_throttle` atual tem denominador contaminado** por eventos
  sem `gpu_state` (pré-06/dez 10:56) e cobre WARNING≥80% sob o nome "critical" —
  a redesignação semântica proposta (§5.4) resolve sem quebrar consumidores.
- **[INTERPRETAÇÃO] O objetivo não é "nunca saturar"**: o gate de desgaste
  satura (red) quando a física manda — ex.: 05-06/dez com T̄≈73 °C e duty≈0,9.
  A diferença é que ele **des-satura** em ~1 h de T<65 °C e dispara também sem
  VRAM alta (52 h de falso negativo eliminadas).

---

## 7. Comandos verificados (reproduzir)

```bash
# série GPU (read-only)
python3 - <<'EOF'
import sqlite3, json
con = sqlite3.connect('file:/content/omni_worker/data/somatic_probes.sqlite?mode=ro', uri=True)
rows = con.execute("SELECT ts, extra_json FROM probes ORDER BY id ASC").fetchall()
# extra_json.gpu.gpus[0] = {temp_c, util_percent, vram_used_gb, vram_total_gb, power_w}
EOF

# saturação empírica do vagus_gpu_throttle
sqlite3 'file:/content/omni_worker/data/shared_workspace.sqlite?mode=ro' \
  "SELECT json_extract(payload_json,'$.gpu_state'), COUNT(*) FROM events \
   WHERE topic='kernel.homeostasis' AND ts > strftime('%s','now')-21600 \
   GROUP BY 1"   # → critical 195, warning 17 (212/212 com pressão, 6h)

# simulação Arrhenius+rainflow (port exato, /tmp/wear_sim.py — não persistida no repo)
python3 /tmp/wear_sim.py   # trajetórias wear, rainflow, proxies do gate estático
python3 /tmp/wear_sim2.py  # gaps, cobertura, hourly wear vs f90, falsos +/-
python3 /tmp/wear_sim3.py  # percentis horários e ciclos rainflow por dia

# testes existentes do snapshot (padrão a estender)
cd /content/omni_worker && PYTHONPATH=src python -m pytest tests/test_coupling_instrumentation.py -x -q
```

---

## 8. Conclusão da fatia

O `vagus_gpu_throttle` é um **odômetro de VRAM**: mede ocupação estática de
memória e satura por construção (VRAM pinned ≥80% ⇒ fração→1,0). A física do
kilombo fornece o que falta — **integrador temporal de excursão térmica**
(`arrhenius_empirical_v1`, âncora MetSuperCap real) + **contador de ciclos
mecânicos** (rainflow E1049-85) + **memória/histerese** (thermal_memory,
cohesion). Sobre 8.893 probes reais o modelo produz sinal discriminativo onde o
estático é cego (52 h de desgaste sem saturação VRAM; dias frios com VRAM cheia
e wear zero). O acoplamento proposto adiciona o eixo `wear` sem remover os eixos
de capacidade, com limiares ancorados nos percentis observados e histerese
herdada do próprio modelo — o gate satura apenas quando a degradação térmica é
real e sustentada, e libera quando a excursão termina.
