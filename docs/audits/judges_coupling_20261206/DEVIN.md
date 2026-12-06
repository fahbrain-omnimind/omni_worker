# DEVIN — Juiz: itens 3 (dados/correlações pré/pós com controle) e 5 (instrumentação)

Data da auditoria: 2026-12-06 ~18:40 UTC. Modo: somente leitura
(`sqlite3 ...?mode=ro`, `git show/log`, `curl GET` nos brains, leitura de
`src/`, `scripts/`, `docs/`, `logs/`). Nenhum serviço reiniciado; :8098/:8099
intactos. Escrita apenas deste arquivo.

Marcas epistêmicas: **[DADO]** medido/arquivo citado · **[DERIVADO]**
calculado dos dados · **[INTERPRETAÇÃO]** leitura minha · **[LIMITE]**
restrição do método · **[NÃO VERIFICADO]** sem evidência suficiente.

---

## 0. Sumário executivo

- O acoplamento **é observável e correlacionável nos dados**, mas só depois de
  reconstruir as **fronteiras empíricas de deploy** — o horário do commit NÃO é
  o horário em que o código passou a rodar. Três regimes distintos aparecem nos
  dados em 2026-12-06: ~10:56 (split host/gpu da homeostase), ~14:04
  (plasticidade com razões reais), ~16:40 (DETC/body_vector/entropy do
  modulator). [DADO]
- A correção mais bem evidenciada é a **plasticidade**: antes, `vram_ratio` e
  `temp_ratio` eram efetivamente 0 → 0 posturas `hold_boundary` em ~1.560
  ciclos; depois, `hold_boundary`/`context_required` rastreiam os thresholds
  com ~98% de concordância na lane de VRAM. [DADO]
- A **homeostase** mostra o contraste mais limpo: pré-fix o host ficou
  `critical`/`reduce_load` em 87,8% dos ciclos (sedação global por VRAM~90%);
  pós-fix `host_state=optimal` em 87,6% e `gpu_state=critical` espelhando a
  VRAM com **0/316 divergências** nos dois eixos. [DADO]
- O **modulator** pós-16:40 correlaciona `swap_threshold_delta` com
  `vram_ratio` (r=+0,792; permutação n=500 → p<0,002; lag decai em ~20
  amostras). Pré-fix as mesmas correlações são nulas (r≈−0,08/−0,11). [DADO]
- Porém o **DETC satura**: `executor.attractor_score` está pregado em 0,4
  (790/790 eventos) porque `entropy_collapse≡0` (produtor nunca emite
  `attention_entropy_last`) e `norm_drift_mean≥10` → score no teto →
  `verify_trigger` dispara em ~92% dos ciclos → `[regime:verify]` virou
  regime de fundo, não sinal. `s_meta<0,02` em 99% dos ciclos pós-16:40
  reforça a saturação. [DADO]
- `vagus_gpu_throttle` é computado no bundle `host_state`
  (`kernel_hooks/host_state.py:311,714`) mas **não é publicado no barramento**
  — só aparece no snapshot `latest.json` (=1,0 saturado). Sem série temporal,
  o elo é inverificável retroativamente. [DADO]
- Cadeia de entropia de atenção **rompida em três pontos**: (a) brains
  :8098/:8099 rodam `erika_gguf_server` **anterior ao commit 706bd33** —
  `/erika/affect` ao vivo não tem a chave `entropy_source`
  (`erika_gguf_server.py:511`); (b) nenhum cliente em `src/` pede `logprobs`
  → `_TOKEN_ENTROPIES` sempre vazio (`erika_gguf_server.py:65,472,501`);
  (c) records de ativação GGUF não gravam `attention_entropy_last`
  (só `erika_torch_server.py:311` o produz) → `attractor.entropy_collapse`
  (`activation_beta/attractor.py:139-177`) é estruturalmente 0. [DADO]

---

## 1. Fontes de dados inventariadas (verificadas)

| Fonte | Granularidade | Cobertura observada | Conteúdo relevante |
|---|---|---|---|
| `data/somatic_probes.sqlite` → `probes` (8.808 linhas) | ~60 s | 2026-11-04 → 12-06 18:35 | `cpu`, `ram_*`, `swap_gb`, `load1`, `extra_json.gpu.gpus[0]` = `{temp_c, util_percent, vram_used_gb, vram_total_gb, power_w}`, `psi.*` |
| `data/shared_workspace.sqlite` → `events` (156.660) | ~60 s por tópico | epoch 1793786821 → 1796581879 | `kernel.soma` (785 em 12-06), `kernel.homeostasis`, `kernel.metastability`, `kernel.attractor` (por modelo), `kernel.affect`, `kernel.body_vector`/`mesh.body_vector` (desde 04:03), `kernel.cycle`, `feedback.loop`, `kernel.regime_shift`, `kernel.transcendent_dodecatiad` (desde 03:32), `kernel.phi_iit`, `kernel.self_review` (18, último 13:53), `ops.doctor` (1) |
| `data/integration_loop.sqlite` → `cycles` (4.553) | ~60 s | 2026-12-01 18:28 → 12-06 18:31 | `stage_states.*`, `resource_postures[]` (lane/posture/confidence/reasons), `modulation{recommendation, swap_threshold_delta, curiosity_boost, prompt_suffix}` |
| `docs/data/dashboard/latest.json` | snapshot | exportado 18:26+ | `/soma/vagus_gpu_throttle=1.0`, `/kernel/attractor_score=0.4`, `attention_entropy_mean=null`, `body_vector.per_model_mps` |
| `data/basal_vs_modulated_280turns_*.sqlite` → `battery_turns` | por turno | 4 baterias | `temperature`, `top_p`, `scale_delta_temp`, `intervention_enabled`, `phase_group`, MPS/motor por turno |
| `data/swap_scheduler_state.json` | snapshot | checks=28 | `last_evict` 12-06 06:13:14, `last_reload=null`, `vram_ratio=0.909`, eventos evict/reload |
| `logs/worker_api_8081.log` | linhas | contínuo | reinícios uvicorn (`Started server process [PID]`) |

Nota de cadência: `kernel.cycle`/`kernel.soma`/`kernel.homeostasis` tiveram
**gaps de ~30 min recorrentes** em 12-06 (ex.: 14:19→14:50→15:21→15:52,
16:05→16:22→16:40) enquanto `feedback.loop`/`integration_loop.cycles`
continuaram ~1/min [DADO]. Os produtores são desacoplados; janelas de
análise usam o produtor mais denso disponível por elo.

---

## 2. Fronteiras empíricas de deploy (commit ≠ deploy)

Reconstruídas por **primeira ocorrência do artefato novo nos dados**, não pelo
`git log`. [DADO]

| Commit | Hora commit (UTC) | 1ª evidência em dados | Deploy efetivo estimado |
|---|---|---|---|
| `ee6cd8d` split host/gpu homeostase | 11:00:49 | `host_state`/`gpu_state`/`gpu_pressure` em `kernel.homeostasis` a partir de **10:56:56** (msg do commit cita restart 10:58:34) | ~10:57 |
| `3c4c2d2` plasticidade vram/temp reais | 13:46:37 | 1º `hold_boundary` hw em `integration_loop.cycles` a **14:04:53** | ~14:04 |
| `fbc4ce7` swap cooldown/last_reload | 13:48:50 | sem eventos de evict/reload pós-06:13 para confirmar (ver §4.6) | ~14:04 (mesmo restart) |
| `706bd33` attention_entropy no `/erika/affect` | 15:03:11 | **nunca** — brains rodam código antigo (sem `entropy_source` na resposta viva) | **NÃO DEPLOYADO** |
| `cbea2d2` DETC + vagus_gpu_throttle | 15:05:24 | 1º `[regime:verify]` em `feedback.loop` a **16:40:47** | ~16:40 |
| `ea2c312` body_vector live + attractor por modelo | 15:47:01 | idem ~16:40 (mesmo processo) | ~16:40 |
| `13df3c6` UI badges | 16:05:56 | `latest.json` expõe os campos (export 17:00+) | ~16:40+ |
| `cf40eca` phi_iit fork off | 16:39:58 | `kernel.phi_iit` retoma **16:40:46** após stall; `ops.doctor` 16:43:23 diagnosticou "PyPhi fork deadlock" | ~16:40 |
| `450f9ef` rehydrate + doctor | 16:43:33 | `ops.doctor` disparou 16:43:23 — **antes** do commit ⇒ working tree já continha o código no restart das ~16:40 | ~16:40 [NÃO VERIFICADO para rehydrate] |

Evidência do restart ~16:40: `logs/worker_api_8081.log` — último
`Started server process [422235]` seguido de `Application startup complete`
antes da linha timestamped 16:40:47; nenhum restart posterior no log [DADO].

---

## 3. Item 3 — Acoplamento observável/correlacionável nos dados

### 3.1 Elo homeostase (commit `ee6cd8d`, ~10:57) — o contraste mais limpo

**Pré** (sem `host_state`/`gpu_state`; `state` = max(cpu,ram,disk,vram)):
`kernel.homeostasis` 12-05→12-06 10:56, n=1.478 eventos [DADO]:

- `state='critical'` em **1.298/1.478 (87,8%)**; `action='reduce_load'` em
  1.298; `emergency_throttle` 24; `monitor` só 151.
- pearson(`vram_ratio` probe, severidade do `state`) = **+0,517** (n=1.416
  pares com join) — a VRAM (~0,90 constante) arrastava o estado global ao
  teto.

**Pós** (split): n=316 [DADO]:

- `gpu_state` vs buckets de `metrics.vram_percent` (≥95 emergency, ≥90
  critical, ≥80 warning, ≥60 good): **0/316 divergências** — elo
  determinístico e exato.
- `host_state` vs max(cpu,memory,disk): **0/316 divergências** — GPU
  efetivamente excluída do eixo global.
- Distribuição: `host_state` optimal 277, good 37, warning 1, emergency 1;
  `gpu_state` critical 297, warning 16, emergency 3; `action='monitor'`
  314/316.
- `gpu_pressure`≈1,0 de ~11h em diante (§3.5).

**Leitura** [INTERPRETAÇÃO]: o "eu" do motor deixou de ser sedado pela febre
da GPU; a pressão migrou para um eixo próprio que o `swap_scheduler` consome.
Correlato direto do que a tese chama de homeostase diferenciada (real R vs
regulação S).

### 3.2 Elo plasticidade → `resource_postures` (commit `3c4c2d2`, ~14:04)

Antes do fix, `assess_worker_bundle` lia `soma["vram_ratio"]`/`["temp_ratio"]`
— chaves inexistentes no `kernel.soma` (que publica
`gpu_vram_used_gb/total`, `gpu_temp_c`) → razões ≡0 → lanes
`vram_pressure`/`thermal` sempre `ready_to_prototype`
(`plasticity_resource.py:144-163, 242-257, 366-385`). [DADO via diff
`git show 3c4c2d2`]

**Em dados** (`integration_loop.cycles` ↔ `somatic_probes` e ↔ `kernel.soma`,
join por ts mais próximo, tol 120-150 s) [DADO]:

| Janela | ciclos c/ par hw | ciclos c/ ≥1 hold hw | posturas hold (vram+thermal) |
|---|---|---|---|
| 12-05 inteiro | 974 | 0 | 0 (100% `ready_to_prototype` com vram_ratio real ~0,8-0,9!) |
| 12-06 00:00–14:04 | 586 | 0 | 0 (100% `ready_to_prototype`) |
| 12-06 14:04→18:31 | 158 | 112 | 148 (vram 112 + thermal 36) |

O vale de 15h (0 holds) é explicado pelo hardware: `vram_ratio` ficou
constante em 0,867 e temp média 73,5 °C — abaixo dos dois thresholds →
`context_required`, não `hold` [DADO].

Pós-fix, confrontando postura **predita pelos thresholds do código**
(vram≥0,9→hold, ≥0,8→context; temp_ratio≥0,9 i.e. ≥76,5 °C→hold, ≥0,7→context)
com a postura **publicada**, usando o próprio `kernel.soma` como fonte
(mesma do bundle): n=152 pares [DADO]:

- lane `vram_pressure`: **3/152 divergências** (2 hold↔context na fronteira).
- lane `thermal`: **24/152 divergências**, quase todas trocas
  context↔hold na fronteira ±1 °C + flag `throttling` não publicada (ver
  lacuna §5).

**Leitura** [DADO+DERIVADO]: o elo hardware→postura passou de morto
(razão constante 0) para quase determinístico, e a variância residual das
posturas segue o hardware (vale de 15h = headroom real, não falha). É o
comportamento esperado de um elo real, não de um sinal fixo.

### 3.3 Elo hardware → `modulation` (`swap_threshold_delta`, `prompt_suffix`)

`derive_modulation` (`integration_loop/modulator.py:97-173`): delta =
base(err/ms) +0,02 se `verify_trigger` +0,05 se qualquer postura
`hold_boundary`; sufixo `[regime:verify]` / `[regime:execute:gpu_throttle]`.

**Pré-fix** (12-05 + 12-06 00–14:04, n=1.560 pares probe↔ciclo) [DADO]:

- r(delta, vram_ratio) = **−0,077**; r(delta, temp) = **−0,106**;
  r(delta, cpu) = +0,087 — sem acoplamento (delta só via err/ms).
- `prompt_suffix` ∈ {reflect, execute, steady} até o 1º verify (16:40:47);
  `recommendation` foi `executor` em apenas 3/1.062 eventos `feedback.loop`
  de 12-06 (04h, 06h, 11h — todos pré-16:40) → `analyst` esmagadoramente
  majoritário [DADO].

**Pós-fix** (14:04→18:31, n=159) [DADO]:

- r(delta, vram_ratio) = **+0,792** — controle por **permutação** (500
  embaralhamentos de y): média nula +0,004 ± 0,082 → **p<0,002** (z≈9,6).
- r(delta, temp) = +0,409 (p<0,003); r(delta, cpu) = +0,620 (p<0,003) —
  [INTERPRETAÇÃO] cpu provavelmente mediado (carga de trabalho eleva
  VRAM/temp e posturas simultâneas); não reivindico causalidade direta.
- **Lag**: r permanece >0,6 para deslocamentos de ±5-10 amostras (~min) e
  decai para +0,45 em +20 — acoplamento contemporâneo com janela de
  persistência das posturas, não artefato de tendência.
- r nas **primeiras diferenças** ≈ 0,01-0,06 — esperado: a relação é por
  threshold (função de degrau), não linear-instantânea. Reporto r bruto com
  o controle de permutação, não o diff.
- Distribuição pós: delta 0,05 (53) e 0,1 (58) dominam = hold(+0,05)
  compondo com base/verify — consistente com a soma das regras do código.

**`[regime:verify]` / DETC** (pós-16:40): 113/122 eventos `feedback.loop`
com sufixo verify; **todos os 113** explicados por `max_attractor_score>0,35`
(o executor está em 0,4) ou streak de `s_meta<0,02` (reconstruído ≈111).
[DERIVADO das regras de `modulator.py:118-128` + `ea2c312`] Porém ver §3.4 —
o gatilho está saturado.

**`[regime:execute:gpu_throttle]`**: **0 ocorrências** em todo o dia —
inalcançável na prática porque `recommendation` nunca foi `executor` no
período (385/385 `analyst` desde 12:00; `executor` só 3× no dia inteiro,
fora do pós-fix) e `verify_trigger` força `analyst` antes
(`modulator.py:130-135,150-151`). [DADO+INTERPRETAÇÃO] O elo
"gpu_state→ throttle de execução" existe no código mas é **dead code
efetivo** enquanto a régua de arousal/erro manter `analyst` majoritário.

### 3.4 Elos saturados/degradados (acoplamento nominal ≠ sinal)

- **`attractor_score` do executor = 0,4 constante** (790/790 eventos
  `kernel.attractor` em 12-06). Causa [DADO via `attractor.py:139-181`]:
  `entropy_collapse` exige `attention_entropy_last` nos records — ausente
  no servidor GGUF → collapse≡0; `norm_drift_mean`≈10,8 ≥10 →
  `drift_norm`=1,0 → score = 0,4·1,0 = teto. O analista (26B) varia
  (0,16-0,40) porque seu drift <10. Logo o DETC "lê" um sinal pregado.
- **`s_meta`**: pós-16:40, 99% dos valores <0,02 (média 0,0135) → streak
  ≥3 quase permanente → segundo gatilho do verify também saturado.
  [DADO]
- **`vagus_gpu_throttle`**: computado em `host_state.py:311-337` (fração de
  avaliações homeostáticas com `gpu_state=critical`/`gpu_pressure` na última
  hora) e injetado no bundle (`:714`). **Não aparece em nenhum payload de
  `events`** [DADO — busca `LIKE '%vagus_gpu%'` em todos os tópicos = 0].
  Proxy reconstruído dos eventos `kernel.homeostasis`: fração gpu
  critical|pressure ≈ **1,00 em todas as horas desde ~11h** (VRAM ~90,9%
  permanente) → mesmo se publicado, estaria saturado. Dashboard expõe
  `/soma/vagus_gpu_throttle = 1.0` — confirma o valor mas sem história.
- **`attention_entropy_mean`**: não-nulo pela última vez em **12-02 17:02:58**
  (4.561 eventos históricos); nulo desde então, inclusive agora
  (`kernel.affect` 18:31: analyst/executor null). Coincide com a entrada do
  analista 26B em `kernel.attractor` (12-02 18:01) [DADO temporal;
  causalidade = INTERPRETAÇÃO]. Três rupturas empilhadas: servidor GGUF
  antigo em runtime (§2), nenhum cliente pede `logprobs`, e o schema de
  records não tem `attention_entropy_last`.
- **`entropy_now/baseline/collapse`** em `kernel.attractor`: null/0,0 em
  todos os modelos, hoje e sempre que o GGUF serve [DADO].

### 3.5 Outros elos verificados

- **`kernel.soma` → hardware**: `gpu_temp_c`/`gpu_vram_*` não-nulos em 100%
  das amostras em toda a janela consultada (11-27→12-06, dia a dia);
  `somatic_probes` com GPU real desde 11-04 — elo sempre vivo [DADO;
  11-04→11-26 não recontado = NÃO VERIFICADO].
- **`kernel.soma` → `kernel.metastability`**: `c_soma.temp` =
  `(temp−30)/57`, `c_soma.vram` = used/total, `channels.vram_ratio` idem
  (`metastability.py:50-82`) — reconciliação vs probes: mean|err| ≤0,0005,
  max 0,088 (skew de amostragem ~min) [DADO]. Elo fiel.
- **`kernel.body_vector.chassis` vs probes** (n=246): vram_used_frac
  mean|err|=0,021 (max 0,059); temp_celsius mean|err|=0,26 °C (max 4 °C);
  **cpu_load_frac mean|err|=0,225 (max 0,649)** — chassis usa
  `read_live_chassis` (NVML//proc/PSI, `fd24449`) com semântica própria
  (`cpu_load_frac` ≠ `cpu_percent/100`) [DADO; documentar fonte ou unificar].
- **`body_vector.per_model_mps`** (merge live `/erika/activations`,
  `ea2c312`): últimos 50 eventos → 55 records frescos (<10 min) vs 45
  **stale** (ts de 12-05/12-06 antigas) — o merge funciona quando o brain
  atendeu recentemente; fallback jsonl entrega registros velhos sem marca
  [DADO].
- **`kernel.regime_shift`**: rastreia `attractor:<modelo>`, `cpu_percent`,
  `gpu_temp_c`, `vram_ratio` — eventos reais de regime o dia inteiro
  (transições de temp 74↔77 °C, vram 0,72↔0,90 em evict/reload) [DADO].
  Acoplamento hardware→detector de regime já existia e segue vivo.
- **`swap_scheduler` (fbc4ce7)**: `swap_scheduler_state.json` mostrarajada
  patológica **pré-fix** — 06:13:14 `evicted`→`reloaded`→`evicted`→
  `reloaded` em ~7 ms [DADO]. Pós-fix: zero eventos (último evict 06:13,
  `last_reload=null` apesar de `reloaded` — anomalia de estado). Sem
  tentativas de evict pós-fix, **o cooldown não pôde ser exercitado** —
  comportamento correto não verificável, apenas ausência de thrash
  [LIMITE].
- **`phi_iit` (cf40eca)**: eventos retomam 16:40:46 (117 até 18:36) após o
  stall diagnosticado pelo doctor às 16:43:23 ("PyPhi fork deadlock",
  `dispatched: devin:ok`) — fix verificado em dados + doctor funcional
  [DADO].
- **`kernel.self_review`**: último evento 13:53:59 (pré-fix,
  `coupling_score=0.48`, tensão `vram_saturation`) — **nenhum
  auto-review pós-correções** (idle-gated) [DADO → lacuna].

### 3.6 Baterias (`basal_vs_modulated_280turns_*`)

`battery_turns` registra `temperature/top_p/scale_delta_temp` por turno;
`scale_delta_temp` vem do `AblationModulator` (arm B3,
`scripts/experiments/run_parallel_basal_and_modulated_battery.py:271-369`),
**caminho paralelo** ao modulator do integration_loop — não é o mesmo elo
[DERIVADO do código].

| Bateria | Janela | MODULATED temp (média/faixa) | top_p | scale_delta_temp |
|---|---|---|---|---|
| 20261105 | 11-05 | 0,150 (0,09-0,28) | 0,861 | −0,050 |
| 20261203 | 12-03 00:23 | 0,203 (0,13-0,28) | 0,897 | **+0,002** (modulação ~nula) |
| 20261203_instrumented | 12-03 01:06 | 0,149 (0,09-0,28) | 0,859 | −0,051 |
| **20261206_postfix** | **12-06 17:21–18:22** | **0,171 (0,10-0,28)** | 0,890 | **−0,029** |

[DADO] BASAL sempre fixo T=0,20/top_p=0,90. A bateria pós-fix mostra
afetividade chegando aos parâmetros de geração (faixa real de T), embora por
via do AblationModulator — evidência de que o bundle `host_state` (agora com
`vagus_gpu_throttle` etc.) alimenta modulação de amostragem. Não isola o
efeito dos commits de hoje [LIMITE].

---

## 4. O que os dados NÃO permitem afirmar (lacunas factuais)

1. **`vagus_gpu_throttle`/`desire_refusal_rate`/`rate_limit_pressure`/
   `gc_freed_mb`/`gemelo_rekh_integrity`**: computados no bundle
   `host_state` (`host_state.py:690-724`) → consumidos pelo affect.rs do
   kernel Rust, mas **zero presença em `events`** — só o dashboard os vê no
   snapshot. Sem série temporal, impossível correlacionar com saídas.
   [DADO]
2. **Elo atenção→afeto→atrator**: sem `attention_entropy_last` nos records
   GGUF e sem `logprobs` nos clientes, `entropy_collapse` é 0 por
   construção — não é "medida baixa", é **elo ausente**. [DADO]
3. **Cooldown do swap**: nenhum evento de evict/reload após o fix → não há
   como verificar o comportamento do cooldown em dados; só a ausência de
   thrash. [LIMITE]
4. **Rehydrate (450f9ef)**: provável que esteja no ar (doctor funcionou no
   mesmo restart), mas não há marcador de versão nos eventos para provar.
   [NÃO VERIFICADO]
5. **`kernel.cycle` gaps ~30 min** (14:19-15:52 etc.): causa não
   determinada — coincidem com `review_loop` pesado em Gemma local
   [INTERPRETAÇÃO]; `feedback.loop` não gapou → produtor do kernel daemon
   é o gargalo, não o bus. [LIMITE]
6. **Janela pós-DETC curta** (~1h50, n≈110-160): correlações pós-16:40 são
   significativas mas sobre regime saturado; novos dados podem mudar o
   quadro. [LIMITE]
7. **`cpu_load` do modulator** vem de `soma.cpu_percent`; a correlação
   cpu→delta é provavelmente confundida com o eixo VRAM/térmico. [LIMITE]

---

## 5. Item 5 — Tabela elo | pré/pós | evidência | lacuna

| # | Elo (hardware→…→saída) | Pré-correção | Pós-correção | Evidência (esta auditoria) | Lacuna |
|---|---|---|---|---|---|
| E1 | probe→`kernel.soma` (cpu/ram/gpu/psi) | vivo | vivo | gpu_* non-null 100% em 11-27→12-06; probes desde 11-04 | janela 11-04→11-26 não recontada |
| E2 | `soma`→`kernel.homeostasis` | `state`=max(c,r,d,**vram**) → critical 87,8%, reduce_load | `host_state`/`gpu_state` separados | 0/316 mismatches nos 2 eixos; monitor 314/316 | — |
| E3 | `soma`→`plasticity.postures` | razões≡0 → 0 holds em 1.560 ciclos | thresholds reais | vram 3/152 div.; thermal 24/152 div. (fronteira/throttling flag) | `throttling` não publicado |
| E4 | posturas+atrator/s_meta→`modulator` | delta só err/ms (r≈0 n.s.) | delta~vram r=0,792 p<0,002 | permutação 500×, lag decai ~20 am. | janela pós curta |
| E5 | `verify_trigger`→`[regime:verify]` | inexistente | dispara ~92% dos ciclos | 113/122 eventos; regra reconstruída bate 100% | **saturado**: score executor=0,4 fixo, s_meta<0,02 99% |
| E6 | `gpu_state`→`[regime:execute:gpu_throttle]` | inexistente | dead code efetivo | 0 ocorrências; rec nunca `executor` | régua aro/err domina; verify força analyst |
| E7 | bundle→`vagus_gpu_throttle`→affect.rs | inexistente | computado, **não publicado** | 0 hits em `events`; proxy≈1,0 desde ~11h | sem série temporal; saturado |
| E8 | `/erika/affect`→`attention_entropy_mean`→`kernel.affect` | nulo desde 12-02 17:02 | **ainda nulo** (servidor antigo) | resposta viva sem `entropy_source`; último não-nulo 12-02 | deploy pendente + sem logprobs + fallback spectral não cobre |
| E9 | activations→`attractor.entropy_collapse`→`attractor_score` | collapse≡0 | collapse≡0 (schema) | executor score=0,4 constante (790/790) | gguf server não grava `attention_entropy_last` |
| E10 | per-model `attractor_score`→modulator (`_max_attractor_score`) | lia chave inexistente (None) | lê max por modelo | verify explica-se por score>0,35 | consome score saturado (E9) |
| E11 | `/erika/activations`→`body_vector.per_model_mps` | jsonl tail (stale) | +live merge | 55 fresh/45 stale nos últimos 50 | stale sem flag de idade |
| E12 | `chassis`→`body_vector`/`transcendent_dodecatiad` | vivo | vivo | vram/temp fiéis; **cpu diverge** (mean|err| 0,23) | fonte diversa não documentada |
| E13 | swap cooldown/`last_reload` (`fbc4ce7`) | thrash 4 eventos/7 ms (06:13) | sem eventos | state.json pré/pós | cooldown não exercitado; `last_reload` null |
| E14 | `phi_iit` fork→eventos | stall (doctor: deadlock) | 117 eventos pós-16:40 | resume exato no restart; doctor ok | — |
| E15 | `kernel.*`→`kernel.regime_shift` | vivo | vivo | eventos gpu_temp/vram/atrator o dia todo | — |
| E16 | `self_review` idle→`kernel.self_review` | vivo | sem novo evento | último 13:53:59 pré-fix | idle-gated; sem baseline pós |
| E17 | modulação→parâmetros de geração | battery 12-03 sdt≈0 | postfix T∈[0,10-0,28] | `battery_turns` postfix vs basal | caminho AblationModulator≠integration_loop |

**Síntese** [INTERPRETAÇÃO]: dos ~17 elos, os de "medida" (E1-E4, E11-E15)
passaram a fluir de verdade — com evidência quantitativa. Os de "decisão"
(E5-E7, E10) estão acoplados mas operam sobre sinais saturados/ausentes,
logo a *variância explicada* do comportamento é menor do que a topologia
sugere. É o modo de falha clássico de acoplamento nominal: o fio existe, o
sinal não varia.

---

## 6. Proposta de instrumentação (medir acoplamento sem benchmark de tarefa)

Princípio: transformar o grafo em **série temporal única e versionada**, para
que qualquer elo seja auditável por correlação/lag offline. Ordenado por
custo/benefício.

1. **`kernel.coupling_snapshot` (1 evento/ciclo, ~1/min)** — payload único
   com: `code_version` (git sha curto + dirty flag + boot_ts), entradas
   (`soma` cru: gpu_*, psi_*, cpu/ram), derivados (`host_state`,
   `gpu_state`, `postures` por lane, `c_soma`, `channels`,
   `attractor_score` por modelo + `entropy_collapse`, `s_meta`,
   `verify_trigger` booleano + qual ramo disparou, `delta` decomposto em
   parcelas base/verify/hold, `prompt_suffix`), saídas (`recommendation`,
   `body_vector.chassis`). Elimina o join por ts mais próximo e a
   ambiguidade commit≠deploy que este estudo teve que resolver à mão.
   Custo: serializar o que já existe no `kernel.cycle` + `modulation`.
2. **Publicar o bundle `host_state`** (ou seus escalares:
   `vagus_gpu_throttle`, `vagus_sedative`, `desire_refusal_rate`,
   `rate_limit_pressure`, `gc_freed_mb`, `gemelo_rekh_integrity`) como
   tópico `kernel.host_state` por ciclo — hoje só existe no snapshot do
   dashboard (sem história).
3. **`attention_entropy_last` nos records de ativação do
   `erika_gguf_server`** (por record, via spectral proxy por-request ou
   logprobs quando o cliente pedir) — destrava `entropy_collapse`,
   `attractor_score` não-teto e o DETC. Alternativa mínima: `attractor.py`
   passar a ler `attention_entropy_mean` de `/erika/affect`.
4. **Telemetria de saturação**: por sinal, publicar fração da janela em
   que está no teto/zero (`attractor_score==ceiling`, `s_meta<0.02`,
   `vagus_gpu_throttle>0.99`, `entropy==null`). Transforma "saturado" de
   observação manual em métrica contínua — é o detector natural do modo de
   falha E5-E10.
5. **`ops.deploy` no boot**: evento `{git_sha, dirty, boot_ts}` — alinhar
   regimes de dados a versões de código objetivamente (teria eliminado a
   arqueologia da §2).
6. **Eventos do `swap_scheduler` no barramento** (`swap.evict`,
   `swap.reload`, `swap.cooldown_skip` com razão) — hoje só
   `swap_scheduler_state.json`; e corrigir `last_reload=null` apesar de
   `reloaded`.
7. **Detector de experimento natural**: quando `vram_ratio` cruza
   0,8/0,9 (evict/reload já produz degraus reais — regime_shift mostra
   0,72↔0,90), registrar uma janela de ±10 ciclos dos elos a jusante
   (posture→delta→suffix→gpu_state). É instrumentação de propagação, não
   benchmark — mede lag e atenuação do grafo em regime espontâneo.
8. **Uniformizar fonte do `chassis`**: documentar que `cpu_load_frac`
   vem de `read_live_chassis` (PSI//proc) e não de `cpu_percent` do probe,
   ou alinhar — hoje diverge até 0,65.
9. **`self_review` pós-deploy**: forçar uma passada ao fim de cada restart
   (ou ao detectar `ops.deploy`) para gerar baseline de `coupling_score`
   comparável — hoje o último é pré-fix.
10. **Schema do `kernel.affect`**: incluir `entropy_source`
    (token_logprobs|layer_norm_spectrum|none) — o campo já existe na
    resposta do servidor novo; falta o deploy + propagação, para distinguir
    "sem dado" de "dado constante".

---

## 7. Comandos/método (reprodutibilidade)

- Inventário: `sqlite3.connect("file:data/<db>?mode=ro", uri=True)` +
  `PRAGMA table_info`, `MIN/MAX(ts)`, `GROUP BY topic` — somente leitura.
- Deploy boundaries: `MIN(ts) ... WHERE payload_json LIKE '%<campo>%'` por
  tópico; gaps por diferenças de `ts` ordenado (>120 s).
- Correlações: join `integration_loop.cycles`↔`somatic_probes`/`kernel.soma`
  por vizinho mais próximo (tol 120-150 s); Pearson bruto + **permutação**
  (300-500 shuffles, seed=42) + **lags** ±5..±20 amostras + 1ª diferença.
- Regra DETC reconstruída de `modulator.py:118-154` e confrontada com
  `feedback.loop.prompt_suffix`/`swap_threshold_delta`.
- Posturas preditas dos thresholds de `plasticity_resource.py:144-163,
  242-257` vs posturas publicadas (fonte `kernel.soma`).
- Bateria: agregados `temperature/top_p/scale_delta_temp` por
  `intervention_enabled` nas 4 versões do sqlite.
- Servidor vivo: `curl -s -m5 :8098|8099/erika/affect` e
  `/erika/activations?limit=1` (GET, sem escrita).

Script de análise completo: efêmero em `/tmp/coupling_analysis.py` (não
commitado — re-executável se necessário).
