# OW-AUD-022 — Autonomia runtime, servidor e OOM (últimas horas)

**Repo:** `/content/omni_worker` (branch `master`)
**Data da coleta:** 2026-12-06 10:45–10:47 UTC
**Janela de autonomia sem intervenção:** 07:22 → 10:45 UTC (~3h23min)
**Escopo:** serviços, recursos, ciclos reais, OOM/kernel faults, pulso,
backups e sync. Somente leitura — nenhuma mudança foi feita durante a coleta.

---

## Sumário executivo

**[DADO]** O sistema permaneceu autônomo e estável na janela: 1 ciclo de
kernel por minuto (~60/h), 242 ciclos em 4h, último ciclo com 8 s de idade,
serviços de pé, banco de memória crescendo e backups horários no Drive.

**[DADO]** Nenhum OOM no buffer do kernel (`oom=0`, `oom_kills_n=0`,
`kernel_panic_flag` ausente). Swap = 0 B e PSI de memória = 0.00. Há dois
faults históricos **anteriores** à janela (02:03 GPF e 03:24 segfault,
ambos em python), sem repetição nas últimas horas.

**[DADO]** A homeostase está em `critical` com `action=reduce_load` em
todos os ciclos da janela, por VRAM em 91,07% (threshold CRITICAL ≥90%).
`throttled=false` — é sedação, não bloqueio. Efeito no afeto:
`vagus_sedative_modulator = 1.0`.

**[GAP]** O pulso só empurra para o GitHub; `GITLAB_TOKEN` e o
arquivo de credenciais do GitLab (via `GITLAB_TOKEN_FILE`) estão ausentes,
então o mirror GitLab ficou atrás até um push manual. O mirror foi
ressincronizado para `139c08b` durante esta auditoria, mas o gap volta no
próximo beat sem token.

---

## A) Serviços e continuidade

**[DADO]** Processos vivos e idade no momento da coleta:

| Serviço | PID | Uptime | Estado |
|---|---:|---:|---|
| worker_api :8081 | 197576 | 3h24m | 200 em `/soul/state` |
| analyst :8098 (26B) | 18227 | 10h18m | 200 |
| executor :8099 (E4B) | 196222 | 3h28m | 200 |
| supervisor | 113615 | 6h25m | status `ok`, `down=[]` |
| archive_loop | 18591 | 10h17m | rodando |
| state_guard | 18587 | 10h17m | rodando |
| pulse_sync | 180377 | 4h10m | beat 10:43 |
| swap_scheduler | 171804 | 4h31m | executando |

**[DADO]** `runtime_config/supervisor_status.json`:
`{"state":"ok","down":[],"vram_mib":"20507,23034"}`.

**[DADO]** Eventos `ops.supervisor` no barramento: última sequência em
07:18–07:21 (restart manual de executor/worker durante a mudança de
offload). Nenhum `component_down` depois de 07:21.

---

## B) Recursos e pressão

| Métrica | Valor | Leitura |
|---|---:|---|
| Load average (1/5/15m) | 0.85 / 0.84 / 0.66 | [DADO] ocioso |
| RAM usada / total | 8,6 / 52 GiB | [DADO] 16% |
| RAM disponível | 44 GiB | [DADO] folga |
| Swap | 0 B | [DADO] sem swap |
| PSI memória (some/full) | 0.00 / 0.00 | [DADO] sem contenção |
| PSI cpu/io avg10 | 0.00 / 0.02 | [DADO] baixa |
| Disco `/` | 60G / 236G (26%) | [DADO] folga |
| VRAM usada / total | 20.507 / 23.034 MiB | [DADO] 2.057 MiB livres |
| GPU temp/power | 75 °C / 35 W | [DADO] dashboard 10:43 |

**[DADO]** VRAM por processo: analyst 16.052 MiB, E4B 3.554 MiB
(`EXECUTOR_NGL=31/42`, ~26% das layers em RAM), worker_api 882 MiB.

---

## C) Homeostase / sedação

**[DADO]** Último `kernel.homeostasis` (10:45:35):

```json
{"state":"critical","action":"reduce_load","state_changed":false,
 "throttled":false,"metrics":{"cpu_percent":12.5,"memory_percent":16.2,
 "disk_percent":25.2,"vram_percent":91.07}}
```

**[DADO]** Thresholds em `kernel_daemon/homeostasis.py:64-68`:
CRITICAL ≥90%, EMERGENCY ≥95%. A VRAM é o eixo máximo (CPU/RAM/disco baixos).

**[INTERPRETAÇÃO]** O sistema está em sedação contínua (“vagus” 1.0) para
proteger a GPU, mas não está em emergency-throttle (`throttled=false`) e os
ciclos continuam normalmente. Para sair do CRITICAL, a VRAM precisa cair
abaixo de 90% (~250 MiB). Estimativa por camada do E4B ≈114 MiB: `ngl 28`
(14 layers em RAM) ou reduzir ctx/analyst pode bastar — decisão não tomada
nesta auditoria.

---

## D) OOM e kernel faults

**[DADO]** `dmesg` (boot atual):

| Evento | Contagem | Janela |
|---|---:|---|
| OOM / killed process / out of memory | 0 | boot inteiro |
| Segfault | 1 | 03:24:49 (python, libc) |
| General protection fault | 1 | 02:03:02 (python3.13) |
| Panic / BUG | 0 | boot inteiro |

**[DADO]** `host_state._kernel_log_scan()`: `{"oom":0,"segv":0,"panic":0}`
na janela de 1h. `_ecosystem_extras_compute`: `oom_kills_n=0`,
`segfaults_n=0`, `watchdog_reboots_n=0`.

**[LIMITE]** `journalctl` continua vazio nesta VM; a fonte é o ring buffer
`dmesg`, que cobre o boot atual (10h51 de uptime). Eventos anteriores ao
boot não são visíveis.

**[INTERPRETAÇÃO]** Não há evidência de OOM ou pressão de memória. Os dois
faults históricos ocorreram antes da janela de autonomia e não se
repetiram.

---

## E) Ciclos, eventos e dados

**[DADO]** `shared_workspace.sqlite`: 148.896 eventos totais; tópico mais
recente `soul.dodeca` em 10:45:36.

**[DADO]** `kernel.cycle` por hora UTC: 08:00=61, 09:00=61, 10:00=47
(parcial). Na janela de 4h: 242 ciclos; `/kernel/daemon` reporta
`interval_s=60`, `cycles=200`, último ciclo há 8,2 s, `errors` sem alerta.

**[DADO]** Na janela de 4h, os 12 tópicos kernel publicaram 242 eventos
cada (affect, attractor, body_vector, dendritic, drift, freud10d,
homeostasis, metastability, phi_iit, etc.) — sem lacunas visíveis.

**[DADO]** Bancos: memtrias **782** memórias (574 no restart de 07:19),
integration_loop **4.098** ciclos, somatic_probes **8.433** probes.

**[DADO]** Sinais de atividade por hora: `resolved_count=472`,
`consciousness_captures_n=61`, `cross_predictions_persisted_n=59`,
`snapshots_written_n=61`, `intelligent_significant_episodes=782`.

---

## F) Pulso, dashboard, backups e sync

**[DADO]** Beats do pulso (intervalo 1800 s): 08:39, 09:10, 09:41, 10:12,
10:43 UTC — 5 beats em ~4h, sem falha. Dashboard em
`docs/data/dashboard/latest.json` às 10:43 (`exported_at` 10:43:43);
histórico com 5 ciclos no snapshot.

**[DADO]** Backups horários no Drive:
`07:46`, `08:48`, `09:51` (2,2 GB cada) + manifest + sha256. Próximo
esperado ~10:51.

**[DADO]** Ingest de históricos operador-máquina rodou no pulso: arquivo
`data/operator_history/sessions.json` às 10:43.

**[DADO]** Sync: GitHub e local em `139c08b`; GitLab estava em `009cbe5`
e foi ressincronizado manualmente para `139c08b` nesta auditoria. O pulso
seguirá pulando GitLab enquanto `GITLAB_TOKEN`/`GITLAB_TOKEN_FILE`
estiverem ausentes (fail-open).

---

## G) Logs de erro

**[DADO]** worker_api: **0** `Traceback`/`ERROR`/`CRITICAL` desde 07:22.
Os bind errors (`address already in use`) e tracebacks antigos são da
janela de restart (07:19–07:22), não da autonomia.

**[DADO]** executor (:8099): nenhum `Traceback`/`ERROR`/`CRITICAL` no log.
Pulse: apenas o WARN de GitLab ausente (acima). Supervisor: sem down
desde 07:21.

**[DADO]** `rate_limit_pressure=0.0909` (1 breaker aberto de 11),
`retry_pressure=0.0`; `desire_refusal_rate=0.0`; `solar_cv=0.0723`;
`gemelo_rekh_integrity=1.0` (analyst+executor vivos).

---

## Adendo (10:59Z) — correção de política: GPU não seda o host

**[DADO]** A auditoria acima encontrou `CRITICAL`/`reduce_load` causado
apenas pela VRAM (91,07%), com CPU 21,5%, RAM 16,2% e disco 25,2%
saudáveis. Isso foi corrigido em 2026-12-06:

- `ResourceMetrics.get_host_state()` = max(cpu, ram, disk);
  `get_gpu_state()` = eixo VRAM separado; `get_overall_state()` mantém
  compatibilidade retornando o estado do host.
- `regulate()` usa o estado do host para `action`/`throttle`; publica
  `host_state`, `gpu_state` e `gpu_pressure` sem escalar o host inteiro.
- `_vagus_sedative()` conta somente eventos com `host_state`; eventos
  legados sem esse campo são ignorados.
- E4B passou a `EXECUTOR_NGL=28/42` (~33% das layers em RAM): 3.386 MiB
  de VRAM no E4B, 20.351 MiB usados / 23.034 MiB (90,39%), latência
  medida ~19 tok/s (54 tokens em ~2,9 s).

**[DADO]** Após restart (10:58:34 UTC): `state=optimal`,
`host_state=optimal`, `gpu_state=critical`, `gpu_pressure=true`,
`action=monitor`, `throttled=false`; `vagus_sedative_modulator=0.0`;
supervisor `ok`. A VRAM continua reportada e administrada pelo
`swap_scheduler` (evict/reload), não pela sedação global.

**[DADO]** Testes: 52 passed (`test_homeostasis`, `test_metastability`,
`test_bion_bridge`, `test_ports_owstu012`, `test_kernel_daemon`,
`test_astro_d15_host_state_extras`).

---

## Veredito

**[INTERPRETAÇÃO]** Sim: o sistema ficou autônomo e estável nas últimas
horas. Não há OOM, panic ou contenção de memória; os ciclos, bancos,
pulso e backups continuaram sozinhos. Duas ressalvas operacionais:

1. **VRAM em CRITICAL (91,07%)** mantém a sedação homeostática em 1.0;
   não há throttle rígido. Se o objetivo for sair do `reduce_load`,
   offload de +2–3 layers do E4B (`EXECUTOR_NGL=28–29`) é o caminho de
   menor impacto — requer uma nova janela de medição de latência.
2. **GitLab auto-push parado** por token ausente; mirrors sincronizados
   manualmente agora, mas o próximo commit do pulso ficará só no GitHub.

**Evidências:** `runtime_config/supervisor_status.json`,
`data/shared_workspace.sqlite`, `logs/worker_api_8081.log`,
`logs/erika_gguf_executor_8099.log`, `logs/pulse_sync.log`, `logs/archive_loop.log`,
`dmesg -T`, `/proc/pressure/*`, `nvidia-smi`, e
`data/operator_history/sessions.json`.