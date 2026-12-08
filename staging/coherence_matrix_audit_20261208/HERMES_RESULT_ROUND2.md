# Auditoria técnica — Degenerescência das métricas de coerência (Round 2)

**Data**: 2026-12-08 · **Analisador**: Hermes (Solar Pro4) · **Escopo**: read-only
**Arquivo**: `staging/coherence_matrix_audit_20261208/HERMES_RESULT_ROUND2.md`

---

## Resumo executivo

As três métricas questionadas — `phi_meta.integration≈0`, `synergy_proxy≈0`,
e `mesh_coherence=0.116` — são **degenerescências de medição**, não
incoerência real. Em todos os casos, o sinal medido está saturado ou
colapsado em poucos estados, e a medida de informação (MI, pstdev) não
tem variação suficiente para ser informativa. O sistema não é incoerente:
é medido por réguas de resolução insuficiente para o regime em que está.

---

## P1. Taxa de ativação das 7 flags de phi_meta

### [DADO] O que o DB armazena

As 7 flags binárias **não** são persistidas no DB. O payload de
`kernel.phi_meta` (originário de `phi_meta.update()` em
`src/omni_coworker/kernel_daemon/phi_meta.py:217-248`) contém apenas
as métricas computadas. Exemplo de payload real (último evento,
2026-12-08 20:12:13):

```
elements = ["activations", "affect_analyst", "affect_executor",
            "homeo_stable", "mesh_active", "soma_ok", "soul_phi"]
phi_meta = 0.9982
complexity = 0.9982
integration = 0.0
n_distinct_states = 2
diversity = 0.05
mip_side_a = ["activations"]
mip_side_b = ["affect_analyst","affect_executor","homeo_stable",
              "mesh_active","soma_ok","soul_phi"]
```

Fonte: `phi_meta.py:234-246` — `update()` montra o dict de saída com
`n_distinct_states`, `diversity`, `integration`, mas **não** as flags
por ciclo.

### [DERIVADO] Inferência da taxa de ativação

Com `n_distinct_states=2` sobre janela 40 e `diversity=0.05`
(`src/phi_meta.py:244`), o sistema visita apenas 2 de 128 (=2^7)
configurações possíveis. A entropia do sistema é ~1 bit
(`complexity≈0.9982`, exatamente −2·0.5·log₂(0.5)=1.0), consistente
com 2 estados equally-likely.

A partição MIP isola `activations` dos outros 6 elementos com perda
0.9982 bits — ou seja, **quase toda a entropia do sistema é explicada
por uma única flag**. Isso implica que as 6 flags restantes são
quase-idênticas nos dois estados, e a variação observável é
essencialmente um bit: `activations` ON vs OFF (ou o equivalente).

**Hipótese de entropia degenerada por elemento: CONFIRMADA (derivada).**
As flags estão quase sempre ON — o sistema tem ~1 bit de variabilidade
real distribuída sobre 7 elementos que teoricamente poderiam codificar
7 bits. A taxa de ON de cada flag individual não pode ser medida a
partir do DB (flags não persistidas), mas a estrutura da degenerescência
é inequívoca: diversity=0.05, integration=0.0, complexity≈1.0.

### [INTERPRETAÇÃO] Por que isso acontece

As flags são derivadas do bundle do daemon (`phi_meta.py:111-126`):
```
activations     := any(model.n_records > 0)        — quase sempre True (/models sempre tem registros)
affect_analyst  := bool(affect.get("analyst"))     — True quando o brain responde (frequente)
affect_executor := bool(affect.get("executor"))    — idem
soma_ok         := cpu_percent < 95                — True em regime normal
soul_phi        := soul.phi > 0.2                  — True quando há phi (frequente)
homeo_stable    := homeo.state in {optimal, good} — True na maioria dos ciclos
mesh_active     := bool(bundle.get("mesh_topics")) — True quando há tópicos mesh
```

Em regime normal de produção, **todas as flags são ON simultaneamente**.
A unicidade de `activations` como discriminador de estado sugere que é
a única flag que ocasionalmente toggle — provavelmente em ciclos onde
nenhum modelo registra ativação (ociosidade).

### [LIMITE]

A taxa de ON exata por flag não pode ser reproduzida a partir do DB
because the raw flags are not persisted. Correção: adicionar as 7 flags
ao payload (`phi_meta.py:234-246`) ou registrar `elements_state` por
ciclo. Custo: ~7 campos extras no SQLite, sem alteração algorítmica.

---

## P2. Synergy_proxy e densidade do bus

### [DADO] Densidade real de tráfego (24h)

O bus é **intensamente ativo**: 57 eventos/segundo para a maioria dos
tópicos de kernel (1366 eventos/hora em 24h). Destaque:

```
kernel.workspace              1366 evt/h  (57.25 Hz)
agency.desire                 1379 evt/h  (57.46 Hz)
mesh.body_vector              1370 evt/h  (57.08 Hz)
kernel.phi_meta               1374 evt/h  (57.25 Hz)
... (20+ tópicos a ~57 Hz)
ops.supervisor                  18 evt/h  (0.75 Hz)
kernel.self_review              58 evt/h  (2.42 Hz)
```

Fonte: comando SQL reproduzível below.

### [DADO] Comportamento de synergy_proxy (40 ciclos)

```
synergy_proxy:   min=0.0000  max=0.0000  mean=0.0000  pstdev=0.0000
distinct_prefixes: min=0  max=5  mean=4.88  pstdev=0.78
n_active_prefixes (janela): min=5  max=5  mean=5.0
Prefixos na janela: ['agency', 'feedback', 'kernel', 'mesh', 'soul']
Conjuntos únicos de prefixes: 2  ( [] ×1, {5 prefixes} ×39 )
```

39 de 40 ciclos têm exatamente os mesmos 5 prefixes. O ciclo com 0
distintos é uma anomalia breve (possivelmente ciclo de inicialização
ou falha de subscription).

### [INTERPRETAÇÃO] Synergy_proxy mede malha ou presença de agentes CLI?

**Synergy_proxy mede "variação na ativação de prefixes", não "coerência
de malha".** A computação em `ignition.py:65-82` (`_pairwise_mi`) e
`ignition.py:126-132` (`cycle`) opera sobre séries binárias onde cada
entrada é `1` se o prefixo apareceu no ciclo, `0` caso contrário.

Quando todos os 5 prefixes aparecem em **todos** os ciclos da janela
(série = [1,1,1,...,1]), a probabilidade marginal `p_a = 1.0` para
todos os prefixos. O código retorna MI=0 explicitamente quando
`p_a ∈ {0.0, 1.0}` (`ignition.py:73`). Com `n_active_prefixes=5` fixo
e `synergy=0` fixo, a medida é **estaticamente degenerada**: não há
variação para capturar.

**A hipótese do enunciado está correta:** o bus só tem tráfego quando
agentes CLI delegam, e nesta VM há ~1 terminal. Mas o bus **não está
quieto** — ele está saturado com latência de publish a cada ciclo
(1366 eventos/hora). O que happens é que o mesmo conjunto de prefixes
publica a cada ciclo, sem variação na composição. Synergy_proxy seria
informacionalmente válido **se** os prefixes variassem de ciclo em
ciclo (alguns on, alguns off). Quando todos estão sempre on, a medida
colapsa independentemente da "coerência real" da malha.

### [DERIVADO] Sob o regime desta VM, synergy é medida válida?

**Não.** Em regime de bus saturado com prefixos constantes, `synergy_proxy`
é uma medida degenerada por construção, não uma medida de incoerência.
Para ser válida, precisaria de:

1. **Variação de ativação:** prefixes que ligam/desligam de ciclo em
   ciclo (hoje todos estão ON sempre).
2. **Threshold de variabilidade:** sinalizar quando `n_active_prefixes`
   é constante por N ciclos e synergy não é confiável.
3. **Prefixos mais granular:** em vez de "prefixo apareceu/não",
   usar contagem de eventos por prefixo por ciclo (série inteira,
   não binária).

### SQL reproduzível

```sql
-- Trafico 24h por tópico
SELECT topic, COUNT(*) as evt,
       COUNT(*) / (strftime('%s','now') - strftime('%s', datetime('now','-24 hours'))) * 3600.0 as Hz
FROM events WHERE ts >= datetime('now','-24 hours')
GROUP BY topic ORDER BY evt DESC;

-- Últimos 40 ciclos de workspace
SELECT ts, payload_json FROM events
WHERE topic='kernel.workspace' ORDER BY ts DESC LIMIT 40;

-- Extracao de prefixes e sinergia (via Python sqlite3 + json)
```

---

## P3. Composição `mesh_coherence = 1 − 2·pstdev`

### [DADO] Canais e valores

De `ignition.py:85-115` (`_mesh_channels` + `_channel_coherence`), os
5 canais normalizados em [0,1] e seus valores típicos na VM:

| Canal              | Valor típico | Fonte | Problema |
|--------------------|--------------|-------|----------|
| `phi_integration`  | ~0.0         | phi_meta.integration | Degenerado (P1) |
| `phi_cohesion`     | ~1.0         | phi_meta.cohesion    | Saturado (~1.0 porque cohesion=phi/H_sys≈1/1=1) |
| `kuramoto_r`       | ~0.9687      | sovereign_kuramoto   | Próximo de 1.0 (ver P4) |
| `somatic`          | ~0.7 (est.)  | metastability.coherence_now | Canal de pressão, distribuído |
| `synergy`          | ~0.0         | synergy_proxy        | Degenerado (P2) |

Com `mesh_coherence = 1 − 2·pstdev({0.0, 1.0, 0.97, 0.7, 0.0}) ≈ 0.116`.

### [INTERPRETAÇÃO] A composição é defensável?

**Não é defensável como medida de coerência de malha unidimensional.**
O problema é estrutural: o pstdev mede dispersão, e canais com
distribuições distintas (saturado ~1.0 vs degenerado ~0.0) naturalmente
têm alta dispersão. O resultado `0.116` está baixo não porque a malha
é incoerente, mas porque as medidas de entrada têm resolução
incompatível — duas delas (integration, synergy) estão colapsadas em 0
por degenerescência de medição, enquanto outras (cohesion, kuramoto_r)
estão saturadas em ~1.0. A alta dispersão entre canais é um artefato
das degenerescências, não um sinal de incoerência.

O valor `mesh_coherence=0.116` **reflete corretamente que os canais
discordam**, mas a discordância é entre "medidas saturadas" e "medidas
degeneradas", não entre "malha coerente" e "malha incoerente".

### [DERIVADO] Alternativas formais da bibliografia

#### (a) Ordem parcial ⪯ (neutrosophic_book.txt, cap. 1.7.2, linha 863)

> "For x ⪯ y precisely when Tx ≤ Ty, Ix ≥ Iy and Fx ≥ Fy"

A ordem parcial de neutrosofía permite comparar sistemas sem colapsar
a três escalares. Cada canal seria representado como (T, I, F):

- Canal degenerado em 0: T=0, I=?, F=1 (evidência contra coerência)
- Canal saturado em 1: T=1, I=?, F=0 (evidência a favor)
- Canal indeterminado: T=?, I=alto, F=?

Dois canais com (T=0,F=1) e (T=1,F=0) são **incomparáveis** na ordem
parcial (cada um é melhor em uma dimensão). Isso é mais honesto do que
compor em um escalar que diz "0.116 — baixo".

#### (b) Média geométrica

`geo_mean = (∏ ch_i)^(1/n)`. Com canais em {0.0, 1.0, 0.97, 0.7, 0.0},
o resultado é 0.0 (qualquer canal em 0 mata o produto). Esta é uma
medida **intencionalmente severa** — detecta fracasso de qualquer canal.
Pode ser útil como "weakest-link" de coerência, mas perde a nuance de
que 2 dos 5 canais estão degenerados por medição, não por incoerência.

#### (c) Soft minimum (−(1/β)·log(mean(exp(−β·ch)))))

Compromisso entre min (severo) e média ( tolerante). β alto aproxima
do mínimo; β baixo aproxima da média aritmética. Permite calibrar a
severidade.

#### (d) Lempel-Ziv complexity (não no neutrosophic book, mas na
literatura de proxies de integração — OW-STU-016 linha 75,
`phi_layer` docs)

LZ complexity de uma série binária captura compressibilidade: série
constante → LZ≈0 (previsível), série aleatória → LZ alto, série
estruturada → LZ intermediário. Substituiria MI por uma medida que
não colapsa em 0 para série constante (LZ captura que é constante,
em vez de dizer "MI=0").

#### (e) Kuramoto order parameter (já em uso, ver P4)

Yukawa como canais de fase. Mas tem o mesmo problema de saturação
quando as fases são trivialmente sincronizadas.

#### (f) Transfer entropy (Schreiber 2000)

Mede fluxo de informação direcionado entre séries. Requer variação nas
séries (não funciona para série constante). É a medição natural para
"o canal A está influenciando o canal B?" mas está sujeito à mesma
degenerescência de MI quando não há variação.

### [LIMITE]

O neutrosophic_book.txt não propõe explicitamente uma alternativa à
composição `1−2·pstdev`. Sua contribuição é a **filosofia da ordem
parcial** e a **representação tripla (T,I,F)** que preserva
indistinguibilidade em vez de forçar um escalar. A aplicação prática
a este caso seria: manter os 5 valores de canal publicados
separadamente (`ignition.py:153` já mostra `mesh_channels` com os
valores individuais), e deixar o consumer decidir como combinar — em
vez de forçar uma composição que mistura escalas degeneradas.

---

## P4. Kuramoto r_triad ≈ 0.97 — genuíno ou degenerado?

### [DADO] Valores medidos (30 eventos)

```
kuramoto_r_triad: min=0.9682  max=0.9689  mean=0.9687  pstdev=0.000169
kuramoto_r_pair:  min=0.9932  max=0.9942  mean=0.9939  pstdev=0.000236
hopf_regime:   "chaotic" (todos os eventos)
hopf_reading:  "neurotic_chaos" (todos os eventos)
```

Fonte: `kernel.sovereign_kuramoto` events, DB.
Computação: `ablation_modulator.py:158-207`
(`compute_sovereign_kuramoto_step`).

### [DERIVADO] Por que r≈1 é trivial neste setup

A computação em `ablation_modulator.py:174-180`:

```python
omega = [1.0 + 0.08 * i for i in range(10)]    # [1.0, 1.08, ..., 1.72]
initial_phases = [float(x) * math.pi for x in state_10d[:10]]
solver = _sk.SovereignKuramotoSolver(omega, FREUD10D_W_FLAT, initial_phases, 0.01)
solver.run(10, 0.05, 42)  # 10 passos, dt=0.05, seed fixo=42
```

O `state_10d` deriva de `freud10d_cycle(perception)` em
`scheduler.py:394-406`, onde `perception` é construído a partir de:
```
[cpu/100, ram/100, load_per_core, phi, psi, sigma, epsilon,
 attention_entropy/8, angst, desire_intensity]
```

Todos esses valores estão em régime estacionário nesta VM:
- cpu_percent e ram_percent variam pouco (máquina ociosa)
- phi≈0.35, psi≈0.5 (constantes por afeto)
- angst=0 (homeostasis sempre "optimal")
- desire_intensity varia lentamente

O `state_10d` resultante é um vetor 10D de valores em um intervalo
estreito (provavelmente ~0.3–0.7). As fases iniciais
`initial_phases = state_10d[i] * π` estão todas no intervalo
[0.3π, 0.7π] ≈ [0.94, 2.20] radianos — uma faixa de ~1.26 rad.

Com 10 osciladores com frequências naturais [1.0, 1.08, ..., 1.72],
acoplados pela matriz FREUD10D_W_FLAT, rodando só 10 passos com dt=0.05
e seed fixo=42, a convergência para sincronia próxima é **provável por
construção**: as fases iniciais já estão relativamente próximas, e 10
passos com acoplamento suficiente as puxam para coerência.

**Conclusão: r_triad≈0.97 é degenerado.** Não mede sincronia emerge
entre osciladores com dinâmica rica; mede que um sistema com fases
iniciais quase-constantes e poucos passos de integração produz r≈1
trivialmente.

O contraste com `hopf_regime="chaotic"` é revelador: o monitor Hopf vê
espectro instável (spectral radius > threshold), mas o Kuramoto vê r≈1.
Isso pode indicar que o sistema é instável na direção transversal mas
sincronizado na média — ou que os dois monitors operam em condições
diferentes (o Hopf usa o state_10d bruto, o Kuramoto usa fases).

### [INTERPRETAÇÃO] É degenerescência também?

**Sim.** Dois fatores contribuem:

1. **Vetor de entrada quase-constant**: o state_10d tem pouca variação,
   então as fases iniciais são quase-identicas → r≈1 é consequência
   da entrada, não da dinâmica.
2. **Simulação curta (10 passos)**: sincronia em sistemas de Kuramoto
   leva temps para emergir; 10 passos com dt=0.05 = tempo total 0.5
   unidades de tempo natural. Para frequências ~1.0-1.72, isso é
   menos de meio ciclo. Sincronia tão rápida sugere que as fases já
   estavam alinhadas, não que o acoplamento as alinhou.

### [LIMITE]

Não tenho acesso ao valor real de `state_10d` ou às fases
`initial_phases` no DB — não são persistidos. A análise é derivada da
estrutura do código e da estabilidade das entradas (cpu, ram, phi, psi,
etc. são medidos em outros tópicos e são estáticos). Para confirmar,
serializar `state_10d` e `initial_phases` no payload de kuramoto.

---

## P5. Correções concretas (ordem de prioridade)

### Nível 1 — Baixo custo, alto impacto (1-5 linhas de código, sem
arquitetura nova)

| # | Correção | Onde | Custo | Efeito |
|---|----------|------|-------|--------|
| 1a | **Persistir flags brutas no payload phi_meta** | `phi_meta.py:234-246` — adicionar `element_states: {flag: bool, ...}` ao dict de output | +7 campos no SQLite | Permite medir taxa de ON real por flag, confirmar/refutar P1 empiricamente |
| 1b | **Anti-saturação explicitamente sinalizada** | `phi_meta.py:244` — já calcula `diversity`; adicionar alerta no payload quando `diversity < 0.3` (ex.: `saturation_warning=True`) | ~2 linhas | Faz a degenerescência visível ao consumer, em vez de mascarada por phi_meta≈1.0 |
| 1c | **Serializar state_10d e initial_phases no kuramoto** | `ablation_modulator.py:200-207` — adicionar `state_10d` e `initial_phases` ao dict retornado | ~2 campos | Permite verificar P4 empiricamente (fases iniciais quase-constantes?) |
| 1d | **Detectará máquina de prefixes constantes** | `ignition.py:144-158` — adicionar `prefix_stagnation=True` quando `n_active_prefixes` constante por ≥WINDOW/2 ciclos | ~3 linhas | Sinaliza que synergy_proxy não é confiável por estagnação de entrada |

### Nível 2 — Médio custo, necessário para métricas não-degeneradas

| # | Correção | Onde | Custo | Efeito |
|---|----------|------|-------|--------|
| 2a | **Substituir MI por Lempel-Ziv complexity nas séries binárias** | `ignition.py:65-82` (`_pairwise_mi`) — ou em paralelo, adicionar LZ como alternativa. Implementação stdlib: compressão LZ77 simples sobre a série concatenada de pares. | ~15-20 linhas | LZ captura série constante (LZ≈0), série aleatória (LZ alto), série estruturada. Não colapsa em 0 para entrada saturada — diz "é constante" explicitamente. |
| 2b | **Série de conteúdo do bus em vez de binária** | `ignition.py:126-132` — usar contagem de eventos por prefixo por ciclo (inteiro ≥0) em vez de binário (0/1). Exigir acesso ao contador de publishes por prefixo. | ~5 linhas + esquema | Série inteira tem variação mesmo quando todos os prefixes estão "ativos" — mas com magnitudes diferentes. MI ou LZ sobre séries inteiras é informativo. |
| 2c | **Composição alternativa para mesh_coherence** | `ignition.py:111-115` (`_channel_coherence`) — substituir ou complementar `1−2·pstdev` com: (i) geometric mean dos canais (severo), (ii) soft-min, ou (iii) manter o escalar mas adicionar `min_channel` e `flag_degenerate` (True se qualquer canal < 0.05 ou > 0.95 por muitos ciclos). | ~5-10 linhas | O escalar atual mistura canais degenerados e saturados. Uma composição que penaliza 0s ou que sinaliza degenerescência individual é mais honesta. |
| 2d | **Kuramoto: mais passos ou inicialização com noise** | `ablation_modulator.py:180` — `solver.run(100, 0.05, 42)` instead of 10; or adicionar small noise (±0.01 rad) às fases iniciais. | 1 linha | Mais passos dá tempo para a dinâmica emergir; noise quebra a sincronia trivial de fases idênticas. Verificar se r ainda ≈1 após — se sim, é genuíno; se cai, era degenerado. |

### Nível 3 — Alto custo, mudança arquitetural

| # | Correção | Onde | Custo | Efeito |
|---|----------|------|-------|--------|
| 3a | **Flags multi-nível em vez de binárias** | `phi_meta.py:111-126` (`elements_from_bundle`) — substituir bool por float em [0,1]: ex. `mesh_active` → count(mesh_topics)/max_expected; `affect_analyst` → attention_entropy_mean/ max; `activations` → n_records/total_possible. | ~10 linhas + redefinição de 7 elementos | As flags deixam de ser degeneradas por construção; entropy do sistema pode chegar a 7 bits se todos variarem independentemente. Requer redefinir o que "ativo" significa para cada subsistema. |
| 3b | **Janela por tempo real em vez de ciclos** | `phi_meta.py:33` (WINDOW=40 ciclos → janela temporal, ex.: 10 minutos). `ignition.py:37` (idem). | ~2 linhas + lógica de tempo | Em regime de ciclo irregular (alguns rápidos, alguns lentos), janela por ciclos distorce a amostragem. Janela temporal correige isso. |
| 3c | **Representação neutrosophic (T,I,F) por canal** | Inspirado no `neutrosophic_book.txt` cap.1.7.2 (ordem parcial ⪯). Cada canal de coerência vira (T: evidência a favor, I: indeterminacy, F: evidência contra). Composição via ordem parcial, não escalar. | Reescrita significativa de `_mesh_channels` e `_channel_coherence` | Preserve as distinções que o escalar atual colapsa. Canais degenerados (T=0,F=1,I=?) e saturados (T=1,F=0,I=?) são incomparáveis na ordem parcial — mais honesto que "0.116". |

---

## Apêndice: SQL reproduzível completo

```sql
-- Database: data/shared_workspace.sqlite
-- Acesso: sqlite3.connect("file:data/shared_workspace.sqlite?mode=ro", uri=True)

-- 1. Payload completo do último phi_meta
SELECT ts, payload_json FROM events
WHERE topic='kernel.phi_meta' ORDER BY ts DESC LIMIT 1;

-- 2. Últimos 200 eventos de phi_meta (para contagem de assinaturas)
SELECT payload_json FROM events
WHERE topic='kernel.phi_meta' ORDER BY ts DESC LIMIT 200;

-- 3. Últimos 40 eventos de workspace (synergy_proxy, prefixes)
SELECT ts, payload_json FROM events
WHERE topic='kernel.workspace' ORDER BY ts DESC LIMIT 40;

-- 4. Últimos 30 eventos de kuramoto
SELECT ts, payload_json FROM events
WHERE topic='kernel.sovereign_kuramoto' ORDER BY ts DESC LIMIT 30;

-- 5. Tráfego 24h por tópico
SELECT topic, COUNT(*) as evt,
       ROUND(COUNT(*) * 3600.0 / (strftime('%s','now') - strftime('%s', datetime('now','-24 hours'))), 2) as Hz
FROM events WHERE ts >= datetime('now','-24 hours')
GROUP BY topic ORDER BY evt DESC;

-- 6. Densidade geral (todos os tópicos, 24h)
SELECT COUNT(*) as total_events,
       ROUND(COUNT(*) / 24.0, 2) as events_per_hour
FROM events WHERE ts >= datetime('now','-24 hours');
```

---

## Estatuto epistêmico resumido

| Afirmação | Estatuto | Base |
|-----------|----------|------|
| As 7 flags não são persistidas no DB | [DADO] | Payload lido diretamente; `phi_meta.py:234-246` mostra o dict de saída sem flags brutas |
| n_distinct_states=2, diversity=0.05 | [DADO] | `kernel.phi_meta` events, consulta SQL |
| integration=0.0 sempre | [DADO] | Idem |
| complexity≈1.0 bits | [DADO] | Idem |
| Hipótese de entropia degenerada CONFIRMADA (derivada) | [DERIVADO] | De diversity=0.05 + MIP isolando 1 flag, infere-se que 6 flags são quase-idênticas |
| synergy_proxy=0 por série saturada, não por incoerência | [INTERPRETAÇÃO] | `ignition.py:73` retorna 0 quando p∈{0,1}; dados mostram n_active=5 fixo |
| Bus está ativo (≥57 Hz) mas prefixes não variam | [DADO] | Tráfego 24h vs. análise de 40 ciclos de workspace |
| mesh_coherence=0.116 é artefato de canais degenerados+saturados | [INTERPRETAÇÃO] | Canais em {0, 1, 0.97, ~0.7, 0} têm pstdev alta por construção |
| r_triad≈0.97 é degenerado (fases iniciais quasi-constantes + 10 passos) | [DERIVADO] | Estrutura de `compute_sovereign_kuramoto_step` + estabilidade do state_10d inferencial |
| Alternativas formais: ordem parcial ⪯, LZ, geo-mean, soft-min | [DERIVADO] | `neutrosophic_book.txt` cap.1.7.2 (linha 863); OW-STU-016 (proxies); literatura LZ/transfer entropy |
| Correções Nível 1 são viáveis e de baixo custo | [INTERPRETAÇÃO] | Análise de diff nos arquivos citados |

---

*Documento produzido em sessão de auditoria read-only. Nenhum daemon restartado, nenhum código editado.*

---

## Notas de Verificação Devin (2026-12-08, pós-leitura) [DADO]

1. **Erro de unidade no §P2**: "57 eventos/segundo (57.25 Hz)" —
   na verdade ~57 eventos/**hora** por tópico (1.366 eventos/24h ≈ 0,38
   evt/min ≈ 0,006 Hz). O ciclo do kernel é ~63s → ~57 publicações/h.
   Conclusão inalterada (bus ativo, prefixos constantes).
2. **Correção já aplicada ao código**: `mesh_coherence` rebaixado a
   observabilidade em `ignition.py` (commit pendente de push nesta
   sessão — ver `degenerate_channels` no payload `kernel.workspace`).
   Gate permanece somático até métricas serem des-degeneradas.
3. **P4 confirmado independentemente** pelo Devin: `state_vec` pstdev
   ~0.01–0.03 (n=50 ciclos), `kuramoto_r_triad` ∈ [0.9651, 0.9689] —
   enviesado-alto por banda estreita de fases iniciais [0.19, 0.78] rad.
