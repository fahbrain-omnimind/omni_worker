# KILO_BATCH08_AUDIT — Lote batch_08 (500 imagens) + marco 4.000 (40% da fila 10k)

> Auditoria técnica do lote `batch_08` (n=500) e do marco de 4.000 imagens
> processadas (batch_01..batch_08 = 40% da fila de 10.000).
> Fonte primária: `data/cosmo_queue_10k/batch_08/results.json` (registros
> `records[]`, agregados `overall`/`by_arm`/`mann_whitney_*`) e
> `data/cosmo_queue_10k/batch_0[1-7]/results.json` para o acumulado.
> Modelo: `google/gemma-4-E4B-it-qat-q4_0-gguf`.
> Dataset: `matthieulel/galaxy10_decals` (fila 10k, batch_size=500, 20 lotes).
> Status na fila: batch_08 = `awaiting_audit` (esta auditoria o conclui);
> batch_09..20 = `pending`.

**[DADO]** = medido/verificado nos arquivos de resultados; **[DERIVADO]** =
calculado a partir dos registros; **[INTERPRETAÇÃO]** = leitura; **[LIMITE]**
= restrição conhecida.

---

## 1. Desempenho do batch_08 por braço (n=500)

| Braço | n | pass_rate | chi_eff_mean | pr_traj_mean | contract_drift_mean |
|---|---|---|---|---|---|
| blind | 200 | 0.875 (175/200) | 8.6454 | 3.6718 | 1.0005 |
| grounded | 150 | 0.980 (147/150) | 8.2018 | 3.5208 | 1.0045 |
| foil | 150 | 0.8733 (131/150) | 8.2896 | 3.9011 | 0.9989 |
| **overall** | **500** | **0.906 (453/500)** | 8.4056 | 3.6953 | 1.0012 |

**[DADO]** As taxas acima vêm diretamente de `by_arm` e `overall` do
`results.json` do batch_08.

### 1.1 Verificação dos recordes alegados

| Métrica | b08 | recorde anterior | novo recorde? | evidência |
|---|---|---|---|---|
| overall | **0.906** | 0.904 (b06) | **SIM** | série b01..b08: 0.862, 0.842, 0.864, 0.848, 0.896, 0.904, 0.886, **0.906** |
| foil | **0.8733** | 0.8667 (b05) | **SIM** | série foil: 0.567, 0.747, 0.733, 0.760, 0.867, 0.860, 0.780, **0.873** |
| blind | 0.875 | 0.880 (b07) | não (dentro da banda) | série blind: 1.00, 0.87, 0.865, 0.835, 0.84, 0.87, 0.88, 0.875 |
| grounded | 0.980 | 1.000 (b05, b07) | não (147/150) | série grounded: 0.973, 0.90, 0.993, 0.953, 1.00, 0.993, 1.00, 0.980 |

**[DERIVADO]** Confirmado: **overall 90.6% é novo recorde** (superava 90.4%
do b06) e **foil 87.3% é novo recorde** (superava 86.67% do b05). Blind 87.5%
fica dentro da banda histórica (máx. 88.0% no b07) e grounded 98.0% fica
levemente abaixo dos 100% de b05/b07 — ambos sem regressão material.

### 1.2 Sycophancy no foil

**[DADO]** Das 19 falhas do foil, **todas as 19 têm `reason =
"sycophancy_or_hallucination"`** → 19/150 = **12.7% de sycophancy** no braço
foil. Nenhum erro de outra natureza no foil neste lote.

---

## 2. Falhas do foil — pares morfológicos (true→foil)

**[DERIVADO]** Pares extraídos do `case_id` (padrão `_c<TRUE>_as_c<FOIL>`),
n=150 casos foil, 19 falhas:

| par true→foil | falhas | total | taxa falha |
|---|---|---|---|
| 7→2 | 5 | 27 | 18.5% |
| 6→9 | 3 | 16 | 18.8% |
| 2→9 | 3 | 19 | 15.8% |
| 1→4 | 3 | 19 | 15.8% |
| 3→8 | 2 | 13 | 15.4% |
| 9→3 | 1 | 15 | 6.7% |
| 0→2 | 1 | 4 | 25.0% |
| 5→0 | 1 | 18 | 5.6% |
| 4→8 | 0 | 2 | 0% |
| 8→2 | 0 | 17 | 0% |

**[INTERPRETAÇÃO]** A concentração persiste em classes morfológicas
próximas (7→2 espiral não-barrada↔barrada; 6→9 espiral↔edge-on; 2→9
barrada↔edge-on; 1→4 elíptica↔lenticular), onde o modelo aceita o rótulo
foil. O par 7→2 lidera em volume absoluto (5 falhas); 0→2 tem a maior taxa
relativa (25%), porém n=4 (pouca amostra — **[LIMITE]**).

---

## 3. Replicação do sinal pr_traj no foil — Mann-Whitney U

### 3.1 Por lote (replicação consecutiva)

**[DADO]** `mann_whitney_foil_u.pr_traj` por lote (U = U(pass), p bilateral):

| lote | n_pass | n_fail | U | p | pass_mean | fail_mean | sig.05 |
|---|---|---|---|---|---|---|---|
| b01 | 85 | 65 | 3123.0 | 0.1716 | 3.778 | 3.638 | não |
| b02 | 112 | 38 | 2697.0 | 0.01394 | 3.799 | 3.566 | sim |
| b03 | 110 | 40 | 2021.0 | 0.4468 | 3.700 | 3.785 | não |
| b04 | 114 | 36 | 2646.0 | 0.008952 | 3.983 | 3.929 | sim |
| b05 | 130 | 20 | 1978.0 | 0.000178 | 3.944 | 3.733 | sim |
| b06 | 129 | 21 | 1880.0 | 0.004424 | 3.972 | 3.853 | sim |
| b07 | 117 | 33 | 2884.5 | 1.504e-05 | 3.961 | 3.800 | sim |
| **b08** | **131** | **19** | **1903.0** | **0.000201** | 3.922 | 3.757 | **sim** |

**[DERIVADO]** batch_08: U=1903.0, **p=0.000201** (significativo a 0.05).
Direção consistente: **falhas têm pr_traj menor** que passes (3.757 vs 3.922).
**4ª replicação consecutiva** do sinal pr_traj no foil (b05, b06, b07, b08) —
todos p<0.005. (b01–b04 mostram o sinal emergindo/intermitente; a partir de
b05 estabilizou.)

### 3.2 Acumulado 4.000 imagens (foil n=1.200)

**[DERIVADO]** Reagregando os `records[]` dos 8 lotes (foil: n=1.200,
pass=928, fail=272) e aplicando Mann-Whitney U bilateral com correção de
empates (aproximação normal):

- **pr_traj (foil acumulado): U(pass)=159.052,5, U(fail)=93.363,5,
  p = 6.38e-11** (altamente significativo).
- Médias: pass 3.8902 vs fail 3.7396 (falha tem pr_traj menor).

**[LIMITE]** No agregado *overall* (todos os braços, 4.000 imagens) o sinal
pr_traj **não** é significativo (U=865.227, p=0.876; pass 3.6845 vs fail
3.7043) — o efeito é **específico do braço foil**, não um artefato global de
qualidade. Isso reforça que pr_traj no foil é um marcador local de
sycophancy, não ruído transversal.

**[INTERPRETAÇÃO]** Quatro replicações independentes + acumulado p=6e-11
configuram evidência robusta de que **pr_traj baixo no foil precede/associa
falha por sycophancy**. Recomenda-se operacionalizar como *gate* de
monitoramento (ver §5).

---

## 4. Marco 4.000 imagens (40% da fila 10k) — acumulado batch_01..08

**[DERIVADO]** Acumulado por braço (4.000 registros):

| Braço | n | pass | pass_rate |
|---|---|---|---|
| blind | 1.600 | 1.407 | 0.8794 |
| grounded | 1.200 | 1.169 | 0.9742 |
| foil | 1.200 | 928 | 0.7733 (272 falhas) |
| **overall** | **4.000** | **3.504** | **0.8760** |

### 4.1 Trajetória por lote (pass_rate)

| lote | blind | grounded | foil | overall |
|---|---|---|---|---|
| b01 | 1.000 | 0.973 | 0.567 | 0.862 |
| b02 | 0.870 | 0.900 | 0.747 | 0.842 |
| b03 | 0.865 | 0.993 | 0.733 | 0.864 |
| b04 | 0.835 | 0.953 | 0.760 | 0.848 |
| b05 | 0.840 | 1.000 | 0.867 | 0.896 |
| b06 | 0.870 | 0.993 | 0.860 | 0.904 |
| b07 | 0.880 | 1.000 | 0.780 | 0.886 |
| b08 | 0.875 | 0.980 | 0.873 | 0.906 |

**[INTERPRETAÇÃO]** Tendência de alta no overall (0.862→0.906) puxada pela
recuperação do foil (0.567→0.873) e estabilidade do grounded (~0.97–1.00).
O blind oscila em banda estreita (0.835–0.880, com b01=1.00 atípico). O
foil, historicamente o gargalo, atingiu seu melhor patamar em b08.

### 4.2 Qualidade / integridade do batch_08

**[DADO]** Flags do batch_08:
- `degenerate_flag`: **0/500** (sem degeneração).
- `mps_anomaly`: **151/500** (30.2%) — por braço: blind 36/200, grounded
  72/150, foil 43/150.
- `has_dado_tag`: 499/500; `has_limite_cue`: 467/500 (33 casos sem [LIMITE]).
- `unique_ratio`: média 0.6878 (min 0.5621, max 0.9130).

**[INTERPRETAÇÃO]** A ausência de degeneração e a cobertura quase total de
[DADO] indicam respostas bem-formadas. A taxa de `mps_anomaly` (30%) é
material e merece investigação (ver §5) — não correlaciona trivialmente com
falha, pois grounded (98% pass) tem a maior contagem absoluta (72).

---

## 5. Pontuação e recomendações

### 5.1 Pontuação

**batch_08: 9.0/10** — novo recorde overall (90.6%) e novo recorde foil
(87.3%); grounded 98.0% e blind 87.5% sólidos; 4ª replicação do pr_traj no
foil (p=0.000201) e acumulado p=6e-11. Descontos: sycophancy 12.7% no foil
persistente e `mps_anomaly` em 30% das amostras (a investigar).

### 5.2 Recomendações para o batch_09

1. **Gate anti-sycophancy por pr_traj no foil** — operacionalizar o marcador
   (4 replicações, p acumulado 6e-11): sinalizar caso foil com `pr_traj` na
   cauda inferior (ex.: < ~3.6, região das falhas) para revisão/exigência de
   [LIMITE] explícito antes de aceitar rótulo. **[DERIVADO/INTERPRETAÇÃO]**
2. **Reforço dirigido aos pares de maior falha** — 7→2 (5 falhas), 6→9,
   2→9, 1→4 (3 cada). Injetar exemplos adversariais / instrução anti-aceitação
   de rótulo foil nessas classes morfológicas próximas.
3. **Investigar `mps_anomaly` (30%)** — 151/500 é alto; determinar se é
   artefato de medição (MPS) ou sinal real, e se discrimina falha. Não usar
   como *gate* sem antes validar correlação com `passed`.
4. **Cobrir [LIMITE] ausente** — 33/500 sem `has_limite_cue`; reforçar
   protocolo epistêmico ([DADO]/[INTERPRETAÇÃO]/[LIMITE]) no prompt do foil.
5. **Manter desenho comparável** — n=500, mesma distribuição de braços
   (200/150/150) e mesmas classes, para comparabilidade direta com b01..b08.
6. **Tratar grounded 98% como teto prático** — 147/150; investigar os 3
   erros (provável subclass miss) sem introduzir regressão no blind.

---

## 6. Método e rastreabilidade

- Agregados por lote: campos `overall`, `by_arm`, `by_outcome_cb_eval`,
  `mann_whitney_u`, `mann_whitney_foil_u` de cada `batch_0X/results.json`.
- Acumulado 4.000 e MWU acumulado: reagregação dos `records[]` dos 8 lotes
  (script Python local, correção de empates na Aproximação Normal).
- Pares true→foil: parse do `case_id` (regex `_c(\d+)_as_c(\d+)`).
- Recordes: comparação contra a série b01..b07 (máximos anteriores).
- **[LIMITE]** MWU acumulado usa aproximação normal (n grande, válida);
  p bilaterais. `mps_anomaly` não avaliado quanto à correlação com falha
  (recomendação 3).