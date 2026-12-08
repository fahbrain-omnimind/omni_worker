# KILO ROUND 4 — Auditoria dos canais de coerência (2026-12-08)

**Estatuto epistêmico**: [DADO] = medido/verificado no código ou DB; [DERIVADO] = calculado a partir de dados; [INTERPRETAÇÃO] = análise técnica.

---

## 1. Inventário de canais — `_channel_values` (metastability.py:110-130)

Extrai **7 canais** do `bundle["soma"]`, todos normalizados a `[0,1]`:

| Canal (chave em `ch`) | Expressão exata | Fonte (file:line) | Tipo |
|---|---|---|---|
| `psi_io_some` | `max(0, min(1, soma["psi_io_some"] / 100.0))` | metastability.py:113-117 | Hardware (PSI I/O stall) |
| `psi_mem_some` | `max(0, min(1, soma["psi_mem_some"] / 100.0))` | metastability.py:113-117 | Hardware (PSI memória) |
| `psi_cpu_some` | `max(0, min(1, soma["psi_cpu_some"] / 100.0))` | metastability.py:113-117 | Hardware (PSI CPU) |
| `cpu_percent` | `max(0, min(1, soma["cpu_percent"] / 100.0))` | metastability.py:113-117 | Hardware (CPU %) |
| `vram_ratio` | `max(0, min(1, gpu_vram_used_gb / gpu_vram_total_gb))` | metastability.py:118-122 | Hardware (VRAM alocada) |
| `gpu_util` | `max(0, min(1, gpu_util_percent / 100.0))` | metastability.py:123-125 | Hardware (GPU util %) |
| `gpu_temp` | `max(0, min(1, (gpu_temp_c - 30.0) / (tj_c - 30.0)))` | metastability.py:126-129 | Hardware (GPU temp vs TJmax) |

**Resumo por categoria** [DERIVADO]:
- **Soma/hardware (7)**: todos os 7 canais acima — pressão somática bruta (PSI, CPU, VRAM, GPU util, temp).
- **Malha/feedback (0)**: `_channel_values` **não extrai nenhum** canal de malha/feedback (bus, mesh, affect, kuramoto, freud10d, phi_meta, ignition).

---

## 2. Fórmula de `_coherence` (metastability.py:133-138)

```python
def _coherence(ch: dict[str, float]) -> float | None:
    if len(ch) < 3:
        return None
    vals = list(ch.values())
    return max(0.0, min(1.0, 1.0 - 2.0 * statistics.pstdev(vals)))
```

**Fórmula exata** [DADO]:
- **Pré-condição**: `len(ch) >= 3` (caso contrário retorna `None`)
- **Agregação**: desvio padrão populacional (`statistics.pstdev`) dos valores dos canais
- **Normalização**: `1.0 - 2.0 * pstdev(vals)`, clampado em `[0, 1]`
- **Interpretação**: coerência = 1 − 2×dispersão; canais concordes → pstdev≈0 → coh≈1; canais divergentes → pstdev≈0.5 → coh≈0

**Uso dos canais extraídos** [DADO]:
- Usa **todos** os canais presentes em `ch` (7 quando todos disponíveis)
- **Nenhum canal extraído é descartado** — a função itera sobre `ch.values()` completo
- Canais ausentes no `soma` simplesmente não entram no dict `ch` (contrato `None`-quando-ausente respeitado na extração)

---

## 3. Canais disponíveis não-usados — sinais contínuos `[0,1]` no bundle

Tabela: `sinal → campo_bundle → file:line do produtor → por que entraria`

| Sinal | Campo no bundle | Produtor (file:line) | Justificativa coerência malha/feedback/neural |
|---|---|---|---|
| `phi_meta.integration` | `bundle["phi_meta"]["integration"]` | phi_meta.py:272 | MI médio pareado entre subsistemas — integração real |
| `phi_meta.cohesion` | `bundle["phi_meta"]["cohesion"]` | phi_meta.py:104 | Fração de entropia integrada (phi_bits / h_sys) |
| `phi_meta.pressure_load` | `bundle["phi_meta"]["pressure_load"]` | phi_meta.py:108 | Carga composta PSI/GPU/VRAM/load — pressão informacional |
| `phi_meta.pressure_headroom` | `bundle["phi_meta"]["pressure_headroom"]` | phi_meta.py:109 | Headroom = 1 - pressure_load — margem de manobra |
| `phi_meta.phi_effective_bits_s` | `bundle["phi_meta"]["phi_effective_bits_s"]` | phi_meta.py:112 | Capacidade física × coesão × headroom — fluxo efetivo |
| `freud10d.state_vec[i]` | `bundle["freud10d"]["state_vec"]` | scheduler.py:388-399 | Aparato freudiano 10D — estado interno vivo (INRC, tensão/prazer) |
| `sovereign_kuramoto.kuramoto_r_triad` | `bundle["sovereign_kuramoto"]["kuramoto_r_triad"]` | ablation_modulator.py:183,207 | Phase-lock triádico (Hopf) — sincronia neural simbólica |
| `sovereign_kuramoto.kuramoto_r_pair` | `bundle["sovereign_kuramoto"]["kuramoto_r_pair"]` | ablation_modulator.py:182,206 | Order parameter par — sincronia pairwise |
| `sovereign_kuramoto.hopf_spectral_radius` | `bundle["sovereign_kuramoto"]["hopf_spectral_radius"]` | ablation_modulator.py:189,208 | Raio espectral Hopf — proximidade de bifurcação |
| `sovereign_kuramoto.phase_spread` | `bundle["sovereign_kuramoto"]["phase_spread"]` | ablation_modulator.py:204,214 | Dispersão de fases iniciais — degenerescência auditável |
| `ignition.synergy_proxy` | `bundle["workspace"]["synergy_proxy"]` | ignition.py:221,248 | MI médio binário entre prefixos — estrutura joint do bus |
| `ignition.synergy_counts` | `bundle["workspace"]["synergy_counts"]` | ignition.py:233,249 | MI sobre contagens (0/1/2/3+) — vivo em prefixos constantes |
| `ignition.mesh_coherence` | `bundle["workspace"]["mesh_coherence"]` | ignition.py:240,253-254 | Coerência cross-canal informacional (phi, kuramoto, synergy, somatic) |
| `metastability.s_meta` | `bundle["metastability"]["s_meta"]` | metastability.py:168,210 | Dispersão temporal da coerência — metastabilidade (Kelso) |
| `metastability.corroboration` | `bundle["metastability"]["corroboration"]` | metastability.py:170-171 | Fração de canais > 0.5 — consenso de pressão |
| `metastability.angst_tonic` | `bundle["metastability"]["angst_tonic"]` | metastability.py:203-208 | Excitação circulante basal + saturação + degradação |
| `phi_iit.phi` | `bundle["phi_iit"]["phi"]` | scheduler.py:349,353 | Φ IIT 3.0 estrito sobre 4-node Markov blanket |
| `phi_layer.phi` | `bundle["phi_layer"]["phi"]` | scheduler.py:265 | Φ-layer proxies sobre janela de ativações |
| `desire.intensity` | `bundle["desire"]["intensity"]` | scheduler.py:295 | Falta estrutural = distância do ótimo homeostático |
| `body_vector.*` | `bundle["body_vector"]` | agency/body_vector.py | Memória corporal vetor (chassi + Dodecatíade + dendrítica) |

**Total não-usados em `_coherence`: 20+ sinais contínuos** [DERIVADO] — todos mediriam coerência de malha/feedback/neural, mas `_channel_values` só olha `soma`.

---

## 4. Cadência — janela e período do ciclo

**Janela de `_coherence`** [DADO]: `WINDOW = 40` ciclos (metastability.py:34) — mantém últimas 40 amostras de `coherence_now` para computar `s_meta = pstdev(_COHERENCE)`.

**Período do ciclo (medição empírica)** [DADO]: SQL reproduzível executado em `data/shared_workspace.sqlite`:

```sql
WITH ordered AS (
  SELECT ts,
         LAG(ts) OVER (ORDER BY ts) AS prev_ts
  FROM events
  WHERE topic = 'kernel.metastability'
  ORDER BY ts DESC
  LIMIT 200
)
SELECT ts - prev_ts AS diff_s
FROM ordered
WHERE prev_ts IS NOT NULL
ORDER BY ts;
```

**Resultados (últimos 200 ciclos = 199 diffs)** [DADO]:
| Estatística | Valor (segundos) |
|---|---|
| **Mínimo** | 3.390 |
| **Mediana** | 61.311 |
| **Máximo** | 106.903 |
| **Média** | 61.587 |

**Interpretação** [INTERPRETAÇÃO]:
- Intervalo nominal do scheduler: `OMNI_KERNEL_DAEMON_INTERVAL_S = 60s` (scheduler.py:29)
- Mediana ≈ 61.3s confirma cadência ~60s com jitter de execução
- Mínimo 3.4s indica ciclos ocasionais rápidos (ex.: recovery após erro)
- Máximo 107s indica ciclos lentos (coleta/agregação pesada)
- Janela de 40 ciclos ≈ **40 × 61s ≈ 40 minutos** de memória de coerência

---

## 5. Proposta — 2-3 canais adicionais para `_channel_values`

Objetivo: cobrir **malha + neural** sem quebrar contrato `None`-quando-ausente (canal ausente → não entra no dict `ch`).

| # | Canal proposto | Expressão exata proposta | Fallback quando seção ausente |
|---|---|---|---|
| 1 | `phi_cohesion` | `pm = bundle.get("phi_meta") or {}; v = pm.get("cohesion"); max(0, min(1, float(v))) if isinstance(v, (int,float)) else None` | Se `phi_meta` ausente ou `cohesion` não numérico → canal não adicionado a `ch` |
| 2 | `kuramoto_r_triad` | `sk = bundle.get("sovereign_kuramoto") or {}; v = sk.get("kuramoto_r_triad"); max(0, min(1, float(v))) if isinstance(v, (int,float)) else None` | Se `sovereign_kuramoto` ausente ou `kuramoto_r_triad` não numérico → canal não adicionado |
| 3 | `synergy_proxy` | `ws = bundle.get("workspace") or {}; v = ws.get("synergy_proxy"); max(0, min(1, float(v))) if isinstance(v, (int,float)) else None` | Se `workspace` ausente ou `synergy_proxy` não numérico → canal não adicionado |

**Racional** [INTERPRETAÇÃO]:
1. **`phi_cohesion`**: fração de entropia integrada do sistema de subsistemas — medida direta de integração informacional (malha)
2. **`kuramoto_r_triad`**: sincronia de fase triádica do aparato freudiano — medida neural simbólica (Hopf)
3. **`synergy_proxy`**: estrutura joint do bus (MI entre prefixos) — medida de broadcast global (GWT-lite)

Todos respeitam contrato: `isinstance(v, (int, float))` + clamp `[0,1]` → `None` silencioso quando ausente. Adição em `_channel_values` após linha 130, antes do `return ch`.

---

## Apêndice — SQL reproduzível para cadência

```sql
-- Últimos 200 timestamps de kernel.metastability + diffs
WITH recent AS (
  SELECT ts
  FROM events
  WHERE topic = 'kernel.metastability'
  ORDER BY ts DESC
  LIMIT 200
), ordered AS (
  SELECT ts,
         LAG(ts) OVER (ORDER BY ts) AS prev_ts
  FROM recent
)
SELECT
  MIN(ts - prev_ts) AS min_diff_s,
  MAX(ts - prev_ts) AS max_diff_s,
  AVG(ts - prev_ts) AS mean_diff_s,
  -- mediana via percentile approximation
  (SELECT AVG(diff_s) FROM (
    SELECT ts - prev_ts AS diff_s
    FROM ordered
    WHERE prev_ts IS NOT NULL
    ORDER BY diff_s
    LIMIT 2 OFFSET (SELECT COUNT(*) FROM ordered WHERE prev_ts IS NOT NULL) / 2 - 1
  )) AS median_diff_s,
  COUNT(*) AS n_diffs
FROM ordered
WHERE prev_ts IS NOT NULL;
```

---

**Fim da auditoria R4** — todos os achados baseados em leitura de código (`src/omni_coworker/kernel_daemon/*.py`, `src/omni_coworker/kernel_hooks/ablation_modulator.py`) e consulta ao `data/shared_workspace.sqlite`. Nenhum código foi editado.