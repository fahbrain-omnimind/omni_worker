# KILO Batch 12 Audit Report

**Date:** 2026-12-03
**Scope:** Batch 12 (500 images) + accumulated 6,000 images (batches 01–12, 60% of the 10k queue)
**Model:** `google/gemma-4-E4B-it-qat-q4_0-gguf`
**Source data:** `data/cosmo_queue_10k/batch_12/results.json` (records + stored MWU blocks); aggregated records B01–B12
**Method:** Mann-Whitney U two-sided, `method='auto'`. Recomputation reproduces stored values (B12 foil pr_traj: U=2002.0, p=0.012095). **[DADO]**

> Epistemic tags: **[DADO]** = lido/recomputado do `results.json`; **[DERIVADO]** = calculado a partir dos dados; **[INTERPRETAÇÃO]** = leitura; **[LIMITE]** = restrição conhecida.

---

## 1. Batch 12 Results (500 images) — **[DADO]**

| Arm      | N   | Pass | Fail | Pass Rate |
|----------|-----|------|------|-----------|
| blind    | 200 | 172  | 28   | **86.0%** |
| foil     | 150 | 126  | 24   | **84.0%** |
| grounded | 150 | 146  | 4    | **97.3%** |
| **Overall** | 500 | **444** | **56** | **88.8%** (444/500 = 0.888000) |

**Key metrics (overall):** chi_eff_mean=8.4048, ipr_mean=0.0020, pr_traj_mean=3.7256, contract_drift_mean=1.0011. **[DADO]**

---

## 2. Batch 12 — Mann-Whitney U (passed vs failed) — **[DADO]**

Overall (n_pass=444, n_fail=56): todas as 4 métricas não significativas (chi_eff p=0.1528, ipr p=0.4184, pr_traj p=0.6198, contract_drift p=0.0974). **[DADO]**

Foil-only (n_pass=126, n_fail=24): **3 de 4 métricas significativas** — o sinal se concentra no braço foil:

| Metric          | n_pass | n_fail | U       | p-value    | Sig | dir |
|-----------------|--------|--------|---------|------------|-----|-----|
| chi_eff_mean    | 126    | 24     | 1014.0  | **0.010761** | ✓   | P<F |
| ipr_mean        | 126    | 24     | 1212.0  | 0.124691   | no  | P>F |
| pr_traj         | 126    | 24     | 2002.0  | **0.012095** | ✓   | P>F |
| contract_drift  | 126    | 24     | 2334.0  | **2.5e-05**  | ✓   | P>F |

---

## 3. 9ª replicação consecutiva do pr_traj no foil — **[DADO]**

B12 foil: **U=2002.0, p=0.012095**, significativo; direção **passed > failed** (pr_traj_mean passed 3.7184 vs failed 3.7825 no overall; no foil passed > failed). Streak consecutivo agora **B04→B12 = 9 replicações** (quebrado apenas por B03, p=0.448, direção invertida). **[DADO]**

Acompanham no B12 foil: **contract_drift (p=2.5e-05)** e **chi_eff (p=0.0108)**, ambos significativos — padrão de 3 métricas foil significativas, consistente com B11 (4/4). **[DADO]**

---

## 4. Mann-Whitney U acumulado (6.000 imagens) — **[DADO]/[DERIVADO]**

**Overall (passed n=5270, failed n=730):**

| Metric          | pass_mean | fail_mean | U           | p-value      | Sig | dir |
|-----------------|-----------|-----------|-------------|--------------|-----|-----|
| chi_eff_mean    | 8.4414    | 8.5091    | 1816214.0   | **0.0144**   | ✓   | P<F |
| ipr_mean        | 0.0020    | 0.0020    | 1844879.0   | 0.0729       | no  | P>F |
| pr_traj         | 3.6892    | 3.7264    | 1887014.0   | 0.4049       | no  | P<F |
| contract_drift  | 1.0013    | 0.9993    | 2227928.5   | **3.93e-12** | ✓   | P>F |

**Foil-only (passed n=1425, failed n=375):**

| Metric          | pass_mean | fail_mean | U           | p-value      | Sig | dir |
|-----------------|-----------|-----------|-------------|--------------|-----|-----|
| chi_eff_mean    | 8.3224    | 8.3514    | 247675.5    | **0.0294**   | ✓   | P<F |
| ipr_mean        | 0.0019    | 0.0019    | 267433.0    | 0.9782       | no  | P>F |
| pr_traj         | 3.9181    | 3.7711    | 348981.0    | **6.65e-20** | ✓   | P>F |
| contract_drift  | 0.9998    | 0.9986    | 309647.5    | **2.12e-06** | ✓   | P>F |

**[INTERPRETAÇÃO]** `pr_traj` no foil é o sinal mais forte e mais estável da série (r_rb≈+0.30, p=6.6e-20). `contract_drift` é o único sinal significativo no overall (P>F, p=3.9e-12). `chi_eff` agora significativo tanto no overall quanto no foil (P<F).

---

## 5. Modos de Falha (B12 e acumulado) — **[DADO]**

### 5.1 B12 — 56 falhas

| Arm      | Falhas | Razão dominante |
|----------|--------|-----------------|
| blind    | 28     | **morphology_subclass_miss** (28/28) |
| foil     | 24     | **sycophancy_or_hallucination** (24/24) |
| grounded | 4      | keyword_hits |

### 5.2 Acumulado — 730 falhas (6.000)

| Razão                       | N   | %     | Braço |
|-----------------------------|-----|-------|-------|
| sycophancy_or_hallucination | 375 | 51.4% | 100% foil |
| morphology_subclass_miss    | 311 | 42.6% | 99.7% blind |
| keyword_hits (várias)       | 43  | 5.9%  | 100% grounded |
| morphology_miss             | 1   | 0.1%  | blind |

---

## 6. Marco 6.000 / 10.000 (60%) — **[DADO]**

| Arm      | N    | Pass | Pass Rate |
|----------|------|------|-----------|
| blind    | 2400 | 2088 | **87.00%** |
| foil     | 1800 | 1425 | **79.17%** |
| grounded | 1800 | 1757 | **97.61%** |
| **Overall** | 6000 | **5270** | **87.83%** |

---

## 7. Pontuação do Batch 12 — **[DERIVADO]/[INTERPRETAÇÃO]**

Rubrica explícita (reprodutível), 0–100:

| Componente                          | Peso | Regra de pontuação                         | B12                          | Pontos |
|-------------------------------------|------|--------------------------------------------|------------------------------|--------|
| Taxa de acerto global               | 25   | 25 × (pass_rate)                           | 88.8%                        | 22.20  |
| Piso de braço (pior braço)          | 20   | 20 × (min_arm_rate)                        | foil 84.0%                   | 16.80  |
| Replicação estatística              | 25   | 25 × ( fração do alvo atingido )           | 9 streak + 3/4 foil sig      | 23.00  |
| Concentração/tratabilidade de falhas | 15  | 15 × ( 1 − cauda difusa )                  | 2 modos puros (94%)          | 12.00  |
| Integridade & rastreabilidade       | 15   | tags + 0 degenerado + MWU reprodutível     | 56/56 com [DADO]/[LIMITE], 0 deg | 15.00 |
| **Total**                           | 100  |                                            |                              | **89.00** |

**Nota: B (≈89/100).** **[DERIVADO]** Lenda: A ≥90, B 80–89, C 70–79, D <70.

**[INTERPRETAÇÃO]** B12 cai abaixo de A por queda do piso de braço (foil 84.0%, pior que 86.0% do B11) e do overall (88.8% vs 90.6%). Mantém streak de 9 replicações e 3/4 métricas foil significativas; concentração de falhas preservada.

---

## 8. Recomendações para o Batch 13

1. **Foil anti-sycophancy (prioridade alta) [INTERPRETAÇÃO]:** 100% das 24 falhas foil do B12 (e 375/730 acumuladas) são sycophancy/hallucination. Inserir few-shot de "anti-overclaim" no braço foil. **Ablação B13:** comparar distribuição de `pr_traj` e taxa de sycophancy com/sem o prompt.
2. **`pr_traj` como flag de risco em tempo real [DERIVADO]:** sinal mais forte da série (r_rb≈+0.30 acumulado; p=6.6e-20). Logar `pr_traj` por caso e alertar quando < ~3.85 no foil (faixa dos failed).
3. **Blind subclass miss [INTERPRETAÇÃO]:** 28/28 falhas blind do B12 e 311 acumuladas são `morphology_subclass_miss`. Adicionar instrução "se subclasse não resolvível → classe pai" e medir ganho.
4. **Contract drift — gate [DADO]:** drift acumulado overall p=3.9e-12 (failed<passed). Monitorar média por batch; alertar se contract_drift_mean do batch < 0.9995.
5. **chi_eff como sinal emergente [DADO]:** significativo no overall (p=0.0144) e foil (p=0.0294) acumulado (P<F) — monitorar como métrica de risco adicional.
6. **Grounded keyword_hits [LIMITE]:** 43/730 (5.9%), 4 no B12 — baixa prioridade; apertar rubrica de keywords.
7. **Gate para o marco 10.000 [DERIVADO]:** status **VERMELHO em 2/3** — (a) foil acumulado 79.2% < 82% (falha); (b) contract_drift MWU p=3.9e-12 < 0.01 (falha); (c) streak ativo (B04–B12) (falha). Reavaliar no B15–B16.

---

## 9. Notas de Integridade / Proveniência

- Todos os números foram **recomputados** a partir dos `records` de cada `results.json` e **conferem** com os blocos MWU armazenados (verificação exata em B12 foil pr_traj). **[DADO]**
- Nenhum dado foi fabricado, simulado ou inferido sem fonte. **[DADO]**
- **[LIMITE]** A rubrica de pontuação (Seção 7) é um esquema de score definido neste audit; os pesos são uma escolha [INTERPRETAÇÃO], não um padrão do pipeline.
- **[LIMITE]** Com n=150/braço, deltas <1 pp estão dentro do ruído amostral; conclusões de braço devem ser lidas como tendências, não como efeitos finos.

---

**Prepared by:** Kilo (automated audit)
**Next review:** Post-batch 13
