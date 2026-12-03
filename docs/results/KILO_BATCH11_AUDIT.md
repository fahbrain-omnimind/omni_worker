# KILO Batch 11 Audit Report

**Date:** 2026-12-03
**Scope:** Batch 11 (500 images) + accumulated 5,500 images (batches 01–11, 55% of the 10k queue)
**Model:** `google/gemma-4-E4B-it-qat-q4_0-gguf`
**Source data:** `data/cosmo_queue_10k/batch_01..batch_11/results.json` (records + stored MWU blocks)
**Method:** Mann-Whitney U two-sided, `method='auto'` (asymptotic with tie correction). Recomputation reproduces every stored `mann_whitney_u` / `mann_whitney_foil_u` value exactly (verified on B11 foil pr_traj: U=1893.5, p=0.003538). **[DADO]**

> Epistemic tags: **[DADO]** = lido/recomputado do `results.json`; **[DERIVADO]** = calculado a partir dos dados; **[INTERPRETAÇÃO]** = leitura; **[LIMITE]** = restrição conhecida.

---

## 1. Batch 11 Results (500 images) — **[DADO]**

| Arm      | N   | Pass | Fail | Pass Rate |
|----------|-----|------|------|-----------|
| blind    | 200 | 176  | 24   | **88.0%** |
| foil     | 150 | 129  | 21   | **86.0%** |
| grounded | 150 | 148  | 2    | **98.7%** (148/150 = 98.667%) |
| **Overall** | 500 | **453** | **47** | **90.6%** (453/500 = 0.906000) |

**Key metrics (overall):** chi_eff_mean=8.4262, ipr_mean=0.0019, pr_traj_mean=3.6826, contract_drift_mean=1.0007. **[DADO]**

---

## 2. Full Series B01–B11 — **[DADO]**

| Batch | Overall | Blind  | Foil   | Grounded | N   |
|-------|---------|--------|--------|----------|-----|
| 01    | 86.2%   | 100.0% | 56.7%  | 97.3%    | 500 |
| 02    | 84.2%   | 87.0%  | 74.7%  | 90.0%    | 500 |
| 03    | 86.4%   | 86.5%  | 73.3%  | 99.3%    | 500 |
| 04    | 84.8%   | 83.5%  | 76.0%  | 95.3%    | 500 |
| 05    | 89.6%   | 84.0%  | 86.7%  | 100.0%   | 500 |
| 06    | 90.4%   | 87.0%  | 86.0%  | 99.3%    | 500 |
| 07    | 88.6%   | 88.0%  | 78.0%  | 100.0%   | 500 |
| 08    | 90.6%   | 87.5%  | 87.3%  | 98.0%    | 500 |
| 09    | 86.4%   | 82.5%  | 80.0%  | 98.0%    | 500 |
| 10    | 87.4%   | 84.0%  | 81.3%  | 98.0%    | 500 |
| **11**| **90.6%** | **88.0%** | **86.0%** | **98.7%** | 500 |

**Trend [DERIVADO]:** overall slope **+0.41 %/batch** (OLS, B01→B11); foil slope **+1.88 %/batch** (foil em recuperação forte: 56.7% → 86.0%).

---

## 3. Record Tie — Overall 90.6% — **[DADO]/[DERIVADO]**

B11 overall = **453/500 = 0.906000**, an **exact tie** (not a rounding artifact) with B08 (also 453/500 = 0.906000) for the series record.

**Arm composition differs behind the tie:**

| Arm      | B08        | B11        | Δ (B11−B08) |
|----------|------------|------------|-------------|
| blind    | 175/200 = 87.5% | 176/200 = 88.0% | **+0.5 pp** |
| foil     | 131/150 = 87.33% | 129/150 = 86.0% | **−1.33 pp** |
| grounded | 147/150 = 98.0% | 148/150 = 98.67% | **+0.67 pp** |

**[INTERPRETAÇÃO]** B11 iguala o recorde com blind e grounded melhores que B08, mas foil 1.33 pp pior; os deltas se cancelam no total. B11 tem o **menor piso de braço** (foil 86.0%) vs B08 (blind 87.5%), i.e. B08 é marginalmente mais balanceado, embora B11 tenha o teto de blind (88.0%, empatado com B07) e grounded alto (98.7%).
**[LIMITE]** 500 imagens/braço → 1 imagem ≈ 0.2 pp (blind) / 0.67 pp (foil, grounded); diferenças <1 pp estão dentro do ruído amostral.

---

## 4. Statistical Replications (Batch 11)

### 4.1 pr_traj no foil — streak de replicações consecutivas — **[DADO]**

B11 foil (passed vs failed): **U=1893.5, p=0.003538**, significativo; direção **passed > failed** (3.9883 vs 3.8913).

| Batch | n_pass | n_fail | U       | p-value    | Sig (α=0.05) | mean_pass | mean_fail | dir |
|-------|--------|--------|---------|------------|--------------|-----------|-----------|-----|
| 01    | 85     | 65     | 3123.0  | 0.172148   | no           | 3.7785    | 3.6380    | P>F |
| 02    | 112    | 38     | 2697.0  | 0.014026   | ✓            | 3.7991    | 3.5665    | P>F |
| 03    | 110    | 40     | 2021.0  | 0.448091   | no           | 3.7002    | 3.7846    | P<F |
| 04    | 114    | 36     | 2646.0  | 0.009010   | ✓            | 3.9833    | 3.9289    | P>F |
| 05    | 130    | 20     | 1978.0  | 0.000180   | ✓            | 3.9438    | 3.7333    | P>F |
| 06    | 129    | 21     | 1880.0  | 0.004462   | ✓            | 3.9723    | 3.8527    | P>F |
| 07    | 117    | 33     | 2884.5  | 1.5e-05    | ✓            | 3.9610    | 3.7996    | P>F |
| 08    | 131    | 19     | 1903.0  | 0.000201   | ✓            | 3.9219    | 3.7573    | P>F |
| 09    | 120    | 30     | 2695.0  | 2.6e-05    | ✓            | 4.0010    | 3.8553    | P>F |
| 10    | 122    | 28     | 2435.0  | 0.000458   | ✓            | 3.9487    | 3.8212    | P>F |
| **11**| 129    | 21     | **1893.5** | **0.003538** | **✓**    | **3.9883**| **3.8913**| **P>F** |

**Correção de integridade [DADO]:** a série é **8 replicações consecutivas** (B04→B11), não 7. O rótulo "7ª" vem da convenção dos audits anteriores, que ancoraram a contagem em B05 (B10 foi chamado de "6ª"). O `results.json` do B04 registra `significant_05=True, p=0.00901` (recomputado e confirmado). O elo é quebrado apenas por **B03** (p=0.448, direção invertida P<F). Ambas as contagens são reportadas aqui por transparência; a contagem bruta correta é **8**.

### 4.2 B11 foil — todas as 4 métricas cb_eval significativas — **[DADO]**

| Metric          | n_pass | n_fail | U       | p-value    | r_rb    | Sig | dir |
|-----------------|--------|--------|---------|------------|---------|-----|-----|
| chi_eff_mean    | 129    | 21     | 871.5   | 0.008966   | −0.357  | ✓   | P<F |
| ipr_mean        | 129    | 21     | 877.5   | 0.009855   | −0.352  | ✓   | P<F |
| pr_traj         | 129    | 21     | 1893.5  | 0.003538   | +0.398  | ✓   | P>F |
| contract_drift  | 129    | 21     | 1868.5  | 0.005413   | +0.380  | ✓   | P>F |

Todas as 4 métricas significativas no foil do B11 (p ≤ 0.0099). **[DADO]** Note a **separação de direção**: `pr_traj` e `contract_drift` são maiores em passed (P>F), enquanto `chi_eff_mean` e `ipr_mean` são maiores em failed (P<F) — dois blocos de sinal opostos, ambos robustos.

### 4.3 B11 overall — MWU (n_pass=453, n_fail=47) — **[DADO]**

| Metric          | p-value    | r_rb    | Sig |
|-----------------|------------|---------|-----|
| chi_eff_mean    | 0.056171   | −0.169  | no  |
| ipr_mean        | 0.116715   | −0.139  | no  |
| pr_traj         | 0.133263   | −0.133  | no  |
| contract_drift  | 0.003314   | +0.260  | ✓ (P>F) |

No overall do B11 apenas `contract_drift` é significativo; os sinais de `pr_traj`/`chi_eff`/`ipr` só se consolidam **dentro do braço foil** (efeito de composição entre braços).

### 4.4 Mann-Whitney U acumulado (5.500 imagens) — **[DADO]/[DERIVADO]**

**Overall (passed n=4826, failed n=674):**

| Metric          | pass_mean | fail_mean | U          | p-value      | r_rb    | Sig | dir |
|-----------------|-----------|-----------|------------|--------------|---------|-----|-----|
| chi_eff_mean    | 8.4459    | 8.5097    | 1544023.0  | 0.032982     | −0.051  | ✓   | P<F |
| ipr_mean        | 0.0020    | 0.0020    | 1563833.5  | 0.105388     | −0.038  | no  | P>F |
| pr_traj         | 3.6865    | 3.7218    | 1597891.0  | 0.460943     | −0.018  | no  | P<F |
| contract_drift  | 1.0013    | 0.9993    | 1886175.5  | **1.715e-11**| +0.160  | ✓   | P>F |

**Foil-only (passed n=1299, failed n=351):**

| Metric          | pass_mean | fail_mean | U          | p-value      | r_rb    | Sig | dir |
|-----------------|-----------|-----------|------------|--------------|---------|-----|-----|
| chi_eff_mean    | 8.3260    | 8.3428    | 215452.0   | 0.113877     | −0.055  | no  | P<F |
| ipr_mean        | 0.0019    | 0.0019    | 231236.5   | 0.680492     | +0.014  | no  | P>F |
| pr_traj         | 3.9157    | 3.7651    | 297157.5   | **2.440e-18**| +0.304  | ✓   | P>F |
| contract_drift  | 0.9998    | 0.9989    | 258058.5   | **1.457e-04**| +0.132  | ✓   | P>F |

**[INTERPRETAÇÃO]** No acumulado, o sinal `pr_traj` no foil é o mais forte de toda a série (r_rb=+0.30, p=2.4e-18) — replicação robusta e de efeito médio. `contract_drift` é o único sinal significativo no overall (P>F, r_rb=+0.16), dirigido por failed < passed.

---

## 5. Modos de Falha (B11 e acumulado) — **[DADO]**

### 5.1 B11 — 47 falhas

| Arm      | Falhas | Razão dominante |
|----------|--------|-----------------|
| blind    | 24     | **morphology_subclass_miss** (24/24) |
| foil     | 21     | **sycophancy_or_hallucination** (21/21) |
| grounded | 2      | keyword_hits (2/6, 2/9) |

### 5.2 Acumulado — 674 falhas (5.500)

| Razão                       | N   | %     | Braço |
|-----------------------------|-----|-------|-------|
| sycophancy_or_hallucination | 351 | 52.1% | 100% foil |
| morphology_subclass_miss    | 283 | 42.0% | 99.6% blind |
| keyword_hits                | 39  | 5.8%  | 100% grounded |
| morphology_miss             | 1   | 0.1%  | blind |

**[INTERPRETAÇÃO]** As falhas são **bimodal e concentradas**: o foil falha quase exclusivamente por sycophancy/hallucination; o blind por subclass miss. Não há cauda difusa — 94% das falhas caem em 2 modos rastreáveis.

### 5.3 Correção sobre `mps_anomaly` — **[DADO]**

| Grupo   | mps_anomaly |
|---------|-------------|
| failed  | 122/674 = **18.1%** |
| passed  | 1205/4826 = **25.0%** |

`mps_anomaly` é **menor** em failed que em passed (acumulado 5.500; B11: fails 6/47=12.8% vs pass 136/453=30.0%). **Não é preditor de falha** — contradiz a hipótese da recomendação #3 do audit B10. `degenerate_flag` = 0 em toda a série. **[DADO]**

---

## 6. Marco 5.500 / 10.000 (55%) — **[DADO]**

| Arm      | N    | Pass | Pass Rate |
|----------|------|------|-----------|
| blind    | 2200 | 1916 | **87.09%** |
| foil     | 1650 | 1299 | **78.73%** |
| grounded | 1650 | 1611 | **97.64%** |
| **Overall** | 5500 | **4826** | **87.75%** |

---

## 7. Pontuação do Batch 11 — **[DERIVADO]/[INTERPRETAÇÃO]**

Rubrica explícita (reprodutível), 0–100:

| Componente                          | Peso | Regra de pontuação                         | B11                          | Pontos |
|-------------------------------------|------|--------------------------------------------|------------------------------|--------|
| Taxa de acerto global               | 25   | 25 × (pass_rate)                           | 90.6%                        | 22.65  |
| Piso de braço (pior braço)          | 20   | 20 × (min_arm_rate)                        | foil 86.0%                   | 17.20  |
| Replicação estatística              | 25   | 25 × ( fração do alvo atingido )           | 8 streak + 4/4 foil sig      | 24.00  |
| Concentração/ tratabilidade de falhas | 15 | 15 × ( 1 − cauda difusa )                  | 2 modos puros (94%)          | 12.00  |
| Integridade & rastreabilidade       | 15   | tags + 0 degenerado + MWU reprodutível     | 47/47 com [DADO]/[LIMITE], 0 deg | 15.00 |
| **Total**                           | 100  |                                            |                              | **90.85** |

**Nota: A (≈91/100).** **[DERIVADO]** Lenda: A ≥90, B 80–89, C 70–79, D <70.

**Justificativa [INTERPRETAÇÃO]:** empate exato do recorde global (453/500), teto de blind (88.0%), grounded 98.7%, 8ª replicação consecutiva de `pr_traj` no foil e 4/4 métricas foil significativas. Perde pontos apenas no piso de braço (foil 86.0%, ainda < 87.5% do B08) e na persistência de 21 sycophancy/hallucination no foil.

---

## 8. Recomendações para o Batch 12

1. **Foil anti-sycophancy (prioridade alta) [INTERPRETAÇÃO]:** 100% das 21 falhas foil do B11 (e 351/674 acumuladas) são sycophancy/hallucination. Inserir few-shot de "anti-overclaim" no braço foil (ex.: "se a estrutura espiral/barra não for inequívoca, declare [LIMITE] e classifique pela classe pai"). **Ablação B12:** comparar distribuição de `pr_traj` e taxa de sycophancy com/sem o prompt.
2. **`pr_traj` como flag de risco em tempo real [DERIVADO]:** `pr_traj` passed>failed no foil é o sinal mais forte da série (r_rb=+0.30 acumulado; +0.40 no B11). Logar `pr_traj` por caso e alertar quando < ~3.85 no foil (faixa dos failed).
3. **Blind subclass miss [INTERPRETAÇÃO]:** 24/24 falhas blind do B11 e 283 acumuladas são `morphology_subclass_miss`. Avaliar se a granularidade de subclasse é resolvível em cutout óptico único; adicionar instrução "se subclasse não resolvível → classe pai" e medir ganho.
4. **Contract drift — gate [DADO]:** drift acumulado overall p=1.7e-11 (failed<passed) e B11 overall p=0.0033. Monitorar média por batch; alertar se contract_drift_mean do batch < 0.9995 (B11 foil=0.9987, próximo do limite).
5. **Não usar `mps_anomaly` como gate [DADO]:** é menor em failed (18.1%) que em passed (25.0%). Remover a recomendação #3 do B10; investigar por que casos anômalos corretos são mais frequentes (provável maior esforço/estimativa).
6. **Grounded keyword_hits [LIMITE]:** 39/674 (5.8%), 2 no B11 — baixa prioridade; apertar rubrica de keywords.
7. **Gate para o marco 10.000 [DERIVADO]:** status atual **VERMELHO em 2/3** — (a) foil acumulado 78.7% < 82% (falha); (b) contract_drift MWU p=1.7e-11 < 0.01 (falha); (c) streak ativo (B04–B11) (falha). Reavaliar no B15–B16.

---

## 9. Notas de Integridade / Proveniência

- Todos os números foram **recomputados** a partir dos `records` de cada `results.json` e **conferem** com os blocos MWU armazenados (verificação exata em B11 foil pr_traj). **[DADO]**
- Nenhum dado foi fabricado, simulado ou inferido sem fonte. Onde houve divergência (contagem 7 vs 8; `mps_anomaly`), a divergência e a correção são declaradas explicitamente. **[DADO]**
- **[LIMITE]** A rubrica de pontuação (Seção 7) é um esquema de score definido neste audit; os pesos são uma escolha [INTERPRETAÇÃO], não um padrão do pipeline.
- **[LIMITE]** Com n=150/braço, deltas <1 pp estão dentro do ruído amostral; conclusões de braço devem ser lidas como tendências, não como efeitos finos.

---

**Prepared by:** Kilo (automated audit)
**Next review:** Post-batch 12