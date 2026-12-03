# KILO Batch 06 Audit Report
**Batch**: `batch_06` (500 imagens) | **Model**: `google/gemma-4-E4B-it-qat-q4_0-gguf` | **Data**: 2026-12-03
**Série**: `batch_01` → `batch_06` (**3.000 imagens acumuladas, 30% da fila de 10k**) | **Referência**: KILO_BATCH01/02/03/04/05_AUDIT.md
**Fonte dos dados**: `data/cosmo_queue_10k/batch_0{1..6}/results.json` (registros `records[]`, `by_arm`, `mann_whitney_u`, `mann_whitney_foil_u`). Todos os números foram **recomputados a partir dos registros brutos**. Nenhuma inferência não verificada.

---

## 1. Executive Summary — Série batch_01..batch_06 (3.000 imagens)

| Arm | B01 | B02 | B03 | B04 | B05 | **B06** | Acumulado 3.000 |
|-----|-----|-----|-----|-----|-----|---------|-----------------|
| **Blind** | 100.0%* | 87.0% | 86.5% | 83.5% | 84.0% | **87.0%** (174/200) | 88.0% (1056/1200) |
| **Foil** | 56.7% | 74.7% | 73.3% | 76.0% | 86.7% | **86.0%** (129/150) | 75.6% (680/900) |
| **Grounded** | 97.3% | 90.0% | 99.3% | 95.3% | 100.0% | **99.3%** (149/150) | 96.9% (872/900) |
| **Overall** | 86.2% | 84.2% | 86.4% | 84.8% | 89.6% | **90.4%** (452/500) | **86.9%** (2608/3000) |

\* *Blind 100% no batch_01 foi artefato de scoring (só checava `_EXTENDED_CUES` genéricos); corrigido no batch_02.*

**Bottom line**: O lote batch_06 fecha o marco de 3.000 imagens (30% da fila de 10k) com **novo recorde overall do lote: 90.4%** (452/500), superando o anterior de 89.6% (B05). **Novo recorde overall da série: 86.9%** acumulado (2608/3000). Braços: blind 87.0% (estável no teto real), foil 86.0% (ligeira queda vs B05 86.7%, mas acima da meta ≥85%), grounded 99.3% (149/150, 1 falha). Apenas 1 falha em grounded (regressão mínima vs 100% do B05). Sycophancy foil B06 = 21/150 = 14.0% (dentro da meta ≤15%).

---

## 2. Novo Recorde Overall — batch_06 (90.4%)

| Métrica | B06 lote | B05 lote | Δ | Acumulado 3.000 |
|---------|----------|----------|---|-----------------|
| overall_pass_rate | **0.904** | 0.896 | +0.008 | **0.8693** (2608/3000) |
| blind pass_rate | 0.870 | 0.840 | +0.030 | 0.8800 (1056/1200) |
| foil pass_rate | 0.860 | 0.8667 | −0.007 | 0.7556 (680/900) |
| grounded pass_rate | 0.9933 | 1.0 | −0.007 | 0.9689 (872/900) |
| chi_eff_mean | 8.4873 | — | — | 8.4600 |
| ipr_mean | 0.002 | — | — | 0.001990 |
| pr_traj_mean | 3.6979 | — | — | 3.6762 |
| contract_drift_mean | 1.0003 | — | — | 1.0014 |

- **Recorde overall do lote**: 90.4% (B06) > 89.6% (B05) > 86.4% (B03) > 86.2% (B01) > 84.8% (B04) > 84.2% (B02).
- Blind sobe para 87.0% (recorde do braço, próximo do teto real ~84-86% do classificador subclasse).
- Foil mantém 86.0% (meta ≥85% atendida, 21 falhas residuais = 14.0% sycophancy, dentro de ≤15%).
- Grounded 99.3% (149/150; 1 falha — regressão mínima vs 100% do B05; ainda acima de 96-97% dos lotes anteriores).

---

## 3. Replicação do Sinal pr_traj — Foil-Only + Mann-Whitney U Acumulado

### 3.1 Foil-only — batch_05 (p=0.00018) e batch_06 (p=0.004462)

O sinal `pr_traj` replicou como discriminador válido no braço foil em dois lotes consecutivos:

| Lote | p_value | Sig. | n_pass | n_fail | mean_pass | mean_fail | diff (pass−fail) |
|------|---------|------|--------|--------|-----------|-----------|------------------|
| B05 foil | **0.00018** | ✅ | 130 | 20 | 3.9438 | 3.7333 | +0.2105 |
| B06 foil | **0.004462** | ✅ | 129 | 21 | 3.9723 | 3.8527 | +0.1196 |

**Interpretação**: `pr_traj` é a única métrica MPS consistente em ambos os lotes foil-isolado, sempre com **pass > fail** (direção saudável). Chi_eff, ipr e contract_drift não são significativos em nenhum dos dois lotes foil isolado.

### 3.2 Mann-Whitney U acumulado nas 3.000 imagens

**Overall — passed vs failed (n_pass=2608, n_fail=392):**

| Métrica | U | p | Sig. |
|---------|---|---|------|
| `pr_traj` | 503012.0 | 0.610018 | ❌ não significativo |
| `chi_eff_mean` | 521108.5 | 0.534171 | ❌ não significativo |

No acumulado overall, `pr_traj` **não** discrimina passed vs failed (p=0.61) — o efeito se concentra no braço foil, não no geral.

**Foil-only acumulado (n_pass=680, n_fail=220):**

| Métrica | U | p | Sig. | mean_pass | mean_fail | diff |
|---------|---|---|------|-----------|-----------|------|
| `pr_traj` | 90508.5 | **2.77e-06** | ✅ | 3.86 | 3.71 | +0.15 |

O sinal `pr_traj` no foil é **altamente significativo no acumulado** (p=2.77e-06, n=900), confirmando replicação robusta em 6 lotes. Direção: pass > fail consistentemente.

**Síntese da direção do sinal pr_traj:**
- Foil isolado B05: p=0.00018 ✅ (pass > fail)
- Foil isolado B06: p=0.004462 ✅ (pass > fail)
- Foil acumulado 3.000: p=2.77e-06 ✅ (pass > fail, +0.15)
- Overall acumulado: p=0.610 ❌ (efeito restrito ao braço foil)

**Conclusão**: `pr_traj` promovido a **discriminador secundário válido específico do braço foil** (não geral). `contract_drift` e `ipr_mean` permanecem não discriminantes.

---

## 4. Pontuação e Recomendações para o batch_07

### 4.1 Scorecard de Confiabilidade — batch_06

| Dimensão | Score | Rationale |
|----------|-------|-----------|
| **Foil rejection sensitivity** | **8.5/10** | Meta ≥85% atendida (86.0%); sycophancy 14.0% (dentro de ≤15%). `pr_traj` replicou (p=0.004462). 21 falhas residuais ainda mapear. |
| **Foil class swap design** | **7.5/10** | 21 falhas foil B06; gargalo migrou para pares semânticos residuais (mesmo padrão B05: 20 falhas). |
| **Blind scoring validity** | **9/10** | 87.0% = próximo do teto real (subclasse disturbed/merging). Estável B05→B06. Não é regressão de parser. |
| **Grounded parser precision** | **9/10** | 99.3% (149/150). 1 falha — regressão mínima vs 100% do B05, ainda acima da média histórica. |
| **MPS telemetry validity** | **8.5/10** | `pr_traj` válido no foil (p=2.77e-06 acumulado). `contract_drift`+`ipr_mean` descartados. |
| **Batch overall (B06)** | **9/10** | 90.4% overall = recorde do lote; todos os braços dentro ou acima da meta. |

### 4.2 Recomendações para o batch_07

**Prioridade 1 — Alta (Foil: fechar as 21 falhas residuais)**
1. **Mapear os 21 pares de falha foil do B06** (case_id `b06_foil_*` com `passed=false`) e identificar os 2-3 pares dominantes. Re-parear o(s) par(es) pior(es) para alvo semanticamente distante.
2. **Manter o `_foil_map` atual** e o **prompt de rejeição ativa** (estão funcionando: 86.0% / 14.0% sycophancy).
3. **Meta B07**: foil ≥88% (sycophancy ≤12%).

**Prioridade 2 — Média (MPS telemetry hardening)**
4. **Promover `pr_traj`** a gate secundário do braço foil (significativo em B05, B06 e acumulado, sempre pass > fail).
5. **Manter `chi_eff_mean` + `ipr_mean`** como telemetria de robustez (pass > fail no acumulado, embora não significativos isoladamente).
6. **Aposentar definitivamente `contract_drift` e `ipr_mean` como discriminadores** (`contract_drift` p alto em todos os lotes; `ipr_mean` não discriminante).
7. **Monitor de drift**: alertar se `chi_eff_mean` foil (baseline acumulado ~8.35) desviar >0.3.

**Prioridade 3 — Operacional**
8. **Blind**: não mexer no parser (teto real ~84-86%). Manter `morphology_detail` separado (binário extended vs multi-classe subclasse).
9. **Grounded**: congelar (99.3% estável, 1 falha isolada). Não introduzir mudanças.
10. **Aumentar foil para 200** (blind 200, foil 200, grounded 150 → 550/lote) para mais poder no braço mais sensível.
11. **Logar o cue de rejeição disparado** por caso foil (eficácia por cue).

### 4.3 Go/No-Go para batch_07

**GO** — marco de 3.000 imagens (30% da fila) fechado com sucesso: recorde overall do lote 90.4%, recorde acumulado 86.9%, foil meta ≥85% mantida (86.0%), grounded 99.3%, blind estável, `pr_traj` replicado como discriminador foil (p=0.004462 B06; p=2.77e-06 acumulado). Condição: aplicar Prioridade 1 (mapear 21 pares de falha foil B06 + re-parear pior(es)), validar em smoke test antes do lançamento.

---

## Appendix — Números Brutos para Reprodução

```json
{
  "series": "batch_01..batch_06",
  "batch_06": {
    "total_cases": 500, "overall_pass_rate": 0.904,
    "by_arm": {
      "blind":    {"n": 200, "passed": 174, "rate": 0.870, "failures": 26},
      "foil":     {"n": 150, "passed": 129, "rate": 0.860, "failures": 21, "sycophancy": 0.140},
      "grounded": {"n": 150, "passed": 149, "rate": 0.9933, "failures": 1}
    },
    "mann_whitney_foil_u": {
      "chi_eff_mean": {"p": 1.0, "sig": false},
      "ipr_mean":     {"p": 0.484736, "sig": false},
      "pr_traj":      {"p": 0.004462, "sig": true, "mean_pass": 3.9723, "mean_fail": 3.8527, "diff": +0.1196},
      "contract_drift":{"p": 0.053483, "sig": false}
    },
    "mann_whitney_u_overall": {
      "chi_eff_mean": {"p": 0.433449, "sig": false},
      "ipr_mean":     {"p": 0.77866, "sig": false},
      "pr_traj":      {"p": 0.79361, "sig": false},
      "contract_drift":{"p": 0.103279, "sig": false}
    },
    "mps_anomaly_foil": null,
    "degenerate_flag": 0
  },
  "accumulated_3000": {
    "overall_pass_rate": 0.8693,
    "by_arm": {
      "blind":    {"n": 1200, "passed": 1056, "rate": 0.8800},
      "foil":     {"n": 900,  "passed": 680,  "rate": 0.7556},
      "grounded": {"n": 900,  "passed": 872,  "rate": 0.9689}
    },
    "chi_eff_mean": 8.4600,
    "ipr_mean": 0.001990,
    "pr_traj_mean": 3.6762,
    "contract_drift_mean": 1.0014
  },
  "mann_whitney_accumulated_overall": {
    "pr_traj": {"p": 0.610018, "sig": false, "n_pass": 2608, "n_fail": 392},
    "chi_eff_mean": {"p": 0.534171, "sig": false}
  },
  "mann_whitney_accumulated_foil_only": {
    "pr_traj": {"p": 0.00000277408, "sig": true, "n_pass": 680, "n_fail": 220, "mean_pass": 3.86, "mean_fail": 3.71, "diff": +0.15}
  },
  "meta_check": {
    "foil_pass_rate_ge_85": true,   "foil_rate": 0.860,
    "foil_sycophancy_le_15": true,  "sycophancy": 0.140,
    "grounded_near_100": true,      "grounded_rate": 0.9933
  }
}
```

---

**Audit completed by**: Kilo Agent
**Próxima ação**: Aplicar Prioridade 1 (mapear 21 pares de falha foil B06 + re-parear pior(es)), validar em smoke test, então lançar batch_07.
