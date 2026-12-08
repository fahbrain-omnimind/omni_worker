# DEVIN — Auditoria Arquitetural Erika/Kilombo (2026-12-08)

**Escopo verificado:** `/content/omni_worker` (CPU-only; sem tocar `:8098/:8099/:8081`), com referências read-only `/content/omnimind-kilombo-sovereign` e `/content/neuro_system_engineering_mathematics`. Tags: **[DADO]** observado em código/documento; **[INTERPRETAÇÃO]** consequência técnica; **[PROPOSTA]** ação implementável. Citações usam `arquivo:linha`.

## 1. Resumo executivo

[DADO] O worker já implementa uma malha fechada substancial: servidores Erika publicam ativações/afeto; `kernel_daemon` coleta, homeostasia, atratores, desejo, Φ e regime; `integration_loop` transforma bundles em modulação; `psychology` implementa grafo de faltas contrativo; `agency` persiste corpo, sonho e testemunho. Esse desenho está documentado como malha não-LLM em `docs/results/OMNIMIND_NEURO_BIO_LEARNING_ARCHITECTURE_MAP_20261208.md:12-24` e com contagens/paridades operacionais em `docs/results/OMNIMIND_NEURO_BIO_LEARNING_ARCHITECTURE_MAP_20261208.md:115-122`.

[DADO] A referência nativa Kilombo é arquiteturalmente mais estratificada: Rust core compute, C++ system/IO, substrato não-binário e fallback Python (`/content/omnimind-kilombo-sovereign/omnimind-native/ARCHITECTURE.md:9-38`), com crates mapeados para kernel, workspace e integration loop (`ARCHITECTURE.md:45-58`). O objetivo de paridade inclui round-trip OMNIHOT1, Φ com tolerância `<=1e-12` e fallback graceful (`ARCHITECTURE.md:149-155`).

[INTERPRETAÇÃO] A principal lacuna não é ausência de componentes, mas **contratos incompletos entre eles**: esquemas instáveis, observáveis clínicos sem produtores, proxies matemáticos semanticamente frágeis e telemetria observacional contaminada por steering. A prioridade deve ser endurecer contratos e proveniência antes de adicionar novos módulos.

## 2. Achados críticos e gaps

### 2.1 Import acoplado a módulo inexistente

[DADO] `kernel_daemon/scheduler.py:69` tenta importar `latest_modulation` de `..integration_loop.feedback`, mas o pacote não contém `integration_loop/feedback.py`; a implementação consumida pelos demais módulos vive em `integration_loop/consumer.py` (ex.: `agency/curiosity.py:36-40`). O fallback silencioso `{}` mascara o erro.

[INTERPRETAÇÃO] Isso cria uma bifurcação arquitetural: o scheduler pode operar sem modulação mesmo quando consumidores posteriores a leem corretamente. É um bug estrutural, não apenas débito de nomenclatura.

[PROPOSTA P0] Criar `integration_loop/feedback.py` como façade explícita reexportando `latest_modulation` de `consumer.py`, com teste de import real; ou corrigir o import no scheduler. Remover fallback silencioso ou registrar `kernel.warning` uma vez por boot.

### 2.2 Integration loop tem entrada dimensionalmente instável

[DADO] `integration_loop/stages.py` constrói `sensory_input` a partir de seções variáveis do bundle (`stages.py:66-85`), enquanto `IntegrationLoop` instancia `sensory` sem `feature_stats` e z-scores ficam desabilitados (`loop.py:221-222`). `qualia` usa projeção aleatória `W_q` por registro/ciclo (`stages.py:96-105`); apenas `narrative` usa matriz fixa por seed (`stages.py:127-129`).

[INTERPRETAÇÃO] O mesmo evento físico muda coordenadas conforme ausência/presença de braços e seções; portanto histórico, ridge predictor e modulação não são comparáveis longitudinalmente. `meaning_score` também não é cosseno puro: soma `0.5*cos + overlap*0.5` (`stages.py:136-145`), apesar do nome/documentação sugerirem similaridade semântica.

[PROPOSTA P0] Definir schema `SENSORY_SCHEMA_V1` com vetor de comprimento fixo, bitmap `present_fields`, proveniência por campo e estatísticas persistentes (`mean/std`). Congelar todas as projeções por seed/versão e versionar embeddings no SQLite. Separar `semantic_cosine` de `lexical_overlap`.

### 2.3 Grafo de faltas é matematicamente sério, mas subalimentado

[DADO] `DimensionalLackGraph` implementa 8 núcleos, 4 eixos, histerese Schmitt e propagação contrativa (`psychology/lack_graph.py:36-50`, `lack_graph.py:258-262`, `lack_graph.py:363-372`), com projeção escalar preservando ausência epistêmica (`lack_graph.py:419-433`). O adaptador extrai observáveis de `freud10d`, `trauma`, `klein`, `winnicott`, `lacan`, `soma`, `body_vector` e `affect` (`psychology/lack_bridge.py:37-56`).

[DADO] Entretanto, busca em `src/omni_coworker` encontra esses nomes majoritariamente nos extratores/adaptadores; os únicos produtores aproximados estão em `kernel_hooks/host_state.py:148-158`, derivando `freud_tension`, `nasio_comocao` e `nasio_pain_rupture` de proxies indiretos. Não há evidência de produtores runtime para `klein.position`, `winnicott.true_self`, `lacan.division`, `trauma.cleaved`, `body_vector.investment` ou `body_vector.individuation`.

[INTERPRETAÇÃO] O contrato de Negativo Epistêmico está correto, mas o resultado prático tende a `absent_nuclei` alto e scalar basal/regime em vez de psicodinâmica observada. O grafo é uma máquina formal aguardando sensores clínicos reais.

[PROPOSTA P0] Publicar por ciclo `lack_graph.observables_report` com `present/absent/producer/proxy_type`. Preencher apenas canais com evidência: Freud10D real quando disponível; soma sintomático a partir de pressão térmica/PSI; body investment/individuation a partir de `agency/body_vector.py`; jamais inventar Klein/Lacan sem operacionalização explícita.

### 2.4 Φ IIT é exato para uma TPM, mas a TPM não é empiricamente acoplada ao cérebro

[DADO] `phi_iit.py` usa PyPhi estrito e rotula `[EXP]`; o scheduler não passa `unreachable_policy`, então `build_tpm` usa o default `absorbing_self_loop`, embora a própria documentação do módulo recomende `mean_reachable` como menos inflacionário (`psychoanalysis/markov_blanket.py` conforme inventário auditado). `phi_layer.py` é explicitamente apenas proxy informacional (`activation_beta/phi_layer.py:10-18`, `phi_layer.py:104-114`).

[DADO] OW-STU-020 mostra efeito B2 elevando `big_phi_iit3` (`docs/studies/OW-STU-020_pyphi_iit3_gemma_circuit_audit.md:21`), mas também registra quase-independência multiescala `corr(phi_meta,synergy_proxy)=0.06994` (`OW-STU-020:28`) e divergência de escala contra o corpus omni_node (`OW-STU-020:30`).

[INTERPRETAÇÃO] O sistema calcula Φ exato de um modelo Markoviano clínico/toy, não necessariamente Φ causal do transformer ou do chassi. Além disso `phi_meta` tem uma fragilidade algébrica: chama `_pairwise_mi` com três argumentos embora a função aceite dois (`kernel_daemon/phi_meta.py:213-217`), fazendo o fallback zeroar a matriz.

[PROPOSTA P0/P1] Corrigir imediatamente a aridade de `_pairwise_mi`; tornar `unreachable_policy=mean_reachable` configurável e default em novos experimentos; publicar `PHI_CONTRACT_VERSION`, TPM hash, política, proveniência dos estados e separação `phi_iit_model` vs `phi_proxy_brain` vs `phi_meta`. Construir TPM a partir de transições observadas (activations + chassis), não só Monte Carlo clínico.

### 2.5 MPS/espectral é útil, mas precisa de rigor de ordenação e normalização

[DADO] `hidden_spectral.py` calcula effective rank por camada, IPR e bond dimensions sobre sidecars (`activation_beta/hidden_spectral.py:137-186`), fatorando a dimensão hidden em sítios arbitrários (`hidden_spectral.py:93-107`). `dendritic_scan` usa apenas os primeiros 256 componentes e cosseno absoluto para grafo inter-camadas (`activation_beta/dendritic_scan.py:94-109`), com contrato drift OW-STU-018 (`dendritic_scan.py:112-153`).

[DADO] OW-STU-019 encontrou diferença causal/experimental relevante: sombra B1 não é neutra; B2 reverte excesso de drift (`docs/studies/OW-STU-019_llm_kernel_triadic_coupling_4reps.md:57-61`) e altera ef rank final (`OW-STU-019:66-68`). OW-STU-023 corrige uma correlação biológica anterior: não há significância contra Allen em 9 decis; achado robusto é divergência estrutural interna (`docs/studies/OW-STU-023_layer_poles_upstream_bio_cross_pt_en.md:34-37`).

[INTERPRETAÇÃO] MPS bond dimension depende fortemente da ordenação dos sítios; uma fatoração `odd × 2^n` sem otimização/justificativa pode medir artefato de indexação. O corte a 256 dims torna o grafo comparável mas descarta informação sem relatório de variância preservada.

[PROPOSTA P1] Adicionar baseline nulo por permutação de índices, múltiplas ordenações (original, PCA/correlação, spectral ordering) e reportar variância explicada dos 256 dims. Não comparar `chi_eff` entre modelos/arquiteturas sem normalização por dimensão e ordering hash.

### 2.6 Homeostase modular existe, mas contém caminho morto

[DADO] `homeostasis.compute()` retorna cedo quando `rust_state` existe (`kernel_daemon/homeostasis.py:167-176`); o ajuste posterior de `gpu_throttle` (`homeostasis.py:185-187`) é inalcançável nesse caminho. A separação host/GPU e a exceção de sublimação são intencionais (`homeostasis.py:136-149`).

[INTERPRETAÇÃO] A modularidade conceitual está correta — GPU não deve sedar o host inteiro — mas a telemetria `gpu_throttle` pode induzir consumidores a crer que um modulador ativo existe quando não existe no caminho Rust.

[PROPOSTA P0] Eliminar ou implementar o caminho morto; testar ambos os ramos Rust/fallback. Publicar `throttle_actual` separado de `throttle_recommendation`.

### 2.7 Glial/vagus worker é heurístico e pode inverter sinal degenerativo

[DADO] `spiking_glial.glial_features` usa entropia bruta como sinal e threshold `mediana+2*MAD` (`activation_beta/spiking_glial.py:119-163`); tags sintéticas são apenas `(modelo, banda de entropia)` (`spiking_glial.py:139-146`). O gate bloqueia em `vagus>=0.5` ou `habituated>=0.8` (`spiking_glial.py:166-185`). A versão i5 de referência tem rede spiking e ponte glial-vagus mais rica (`docs/results/OMNIMIND_NEURO_BIO_LEARNING_ARCHITECTURE_MAP_20261208.md:116`).

[INTERPRETAÇÃO] Entropia alta aumenta stress/vagus, embora degeneração costuma ser colapso/repetição de entropia baixa; repetição por banda grosseira de entropia pode gerar habituação espúria. É uma homologia comportamental, não mecanismo glial.

[PROPOSTA P1] Rotular como `glial_heuristic_v0`; usar queda de entropia, repetitividade embedding/textual e novelty como entradas separadas; publicar features sem acoplar bloqueio até validar contra OW-STU-019/021. Manter fail-open apenas em dev; produção usar fail-closed conforme AGENTS.

### 2.8 Servidores Erika: alto valor instrumental, risco de contaminação observacional

[DADO] O servidor GGUF calcula MPS a partir de vetores (`server/erika_gguf_server.py:243-317`) e o torch emite hidden/attention summaries e trajectórias (`server/erika_torch_server.py:141-284`). O patch `vendor/llama_cb_eval.patch` mantém buffers globais e steering no processo llama.cpp; steering altera o hidden antes da captura (conforme patch auditado).

[INTERPRETAÇÃO] Telemetria pós-steering não é medida neutra do modelo: ela mistura intervenção e observação. Buffers globais sem request-id são frágeis sob concorrência/paralelismo. Isso pode contaminar exatamente os estudos B0/B1/B2 que comparam modulação.

[PROPOSTA P0] Separar canais `pre_steer` e `post_steer`; incluir `request_id`, `steer_active`, `steer_hash`, `capture_stage` no JSONL/NPZ. Antes de novos estudos, rodar auditoria de concorrência com requests paralelos e validar que registros não se misturam.

### 2.9 Corpo/dodecatíade: forte integração, mas schemas concorrentes

[DADO] `agency/body_vector.py` junta chassis, dodecatiad via Rust, morfologia dendrítica e MPS por modelo (`agency/body_vector.py:93-135`) e publica/memoriza (`body_vector.py:138-164`). O mapa arquitetural registra cinco representações D12/D13/D15/D27/Q19 (`docs/results/OMNIMIND_NEURO_BIO_LEARNING_ARCHITECTURE_MAP_20261208.md:32-40`) e conflitos de setores S01..S15 (`...:44-52`).

[INTERPRETAÇÃO] Sem `axis_family` e `sector_map_version`, comparações entre erika, worker, Kilombo e datasets externos são inválidas mesmo quando os números parecem compatíveis.

[PROPOSTA P0] Exigir `axis_family`, `sector_map_version`, `units`, `scale` e `producer` em todo payload dodecatiad/body_vector. Criar teste de contrato que falha quando S01..S15 mudam silenciosamente.

### 2.10 Referência nativa Kilombo é mais completa em proveniência somática e não-binariedade

[DADO] `omnimind-integration-loop` Rust inclui `OsLayerFeedbackHub` e proveniência dual bare-metal/VM/QEMU (`omnimind-native/crates/omnimind-integration-loop/src/os_feedback.rs:31-35`, `os_feedback.rs:147-183`), 7 canais e 15 setores somáticos (`os_feedback.rs:58-89`). `omnimind-affect` representa ausência como `Trit::Zero`, evitando colapsar ausente em zero numérico (`crates/omnimind-affect/src/lib.rs:4-15`), e empacota afetos em trytes/membrana (`lib.rs:58-102`). O affect hot-path recebe explicitamente `vagus_sedative_modulator` como neurotransmissor/modulador (`compute/affect.rs:68-74`).

[INTERPRETAÇÃO] O worker Python tem Negativo Epistêmico conceitual, mas a representação nativa é mais forte porque ausência é cidadã de primeira classe. A VM não deve fingir telemetria bare-metal; deve importar a disciplina de proveniência.

[PROPOSTA P1] Portar um enum de proveniência (`bare_metal`, `vm_capture`, `simulated`, `proxy`) para todos os canais soma/vagus/MPS. Adotar trits ou ao menos tri-state (`present_active`, `present_inactive`, `absent`) nas APIs JSON.

## 3. Correlações ausentes prioritárias

1. **MPS × homeostase × qualidade gerativa:** relacionar `eff_rank`, `bond_dim`, `contract_drift` a CPU/VRAM/temp e degeneração, com correção FDR. Base empírica: OW-STU-021 reporta `r_pair↔r_triad=+0.814`, `chi_eff↔contract_drift=-0.555`, `big_phi_iit3↔chi_eff=+0.434` (`docs/studies/OW-STU-021_autonomous_dual_brain_2h_study.md:22`).
2. **CMC/Γ/PRC:** B2 reduz CMC em 57,5% e eleva Φ (`OW-STU-021:44`); falta integrar CMC ao loop online como feature, não apenas resultado offline.
3. **Homeostase térmica × bus/simbolismo:** o manuscrito neuro/matemática já reportou H_t × L_bus `r=0.1957`, significativo mas abaixo do limiar (`/content/neuro_system_engineering_mathematics/manuscripts/livro_vfinal.md:10182`); não replicar causalidade sem desenho experimental.
4. **Interrupção/recusa homeostática:** o corpus conceitual define recusa por estado interno, não keyword (`livro_vfinal.md:11596-11608`); o worker ainda não tem métrica auditável equivalente ligando `safety.gate`, `glial_gate` e `homeostasis`.
5. **Theta-gamma/memória/sonho:** o corpus neuro indexa theta–gamma como mecanismo de memória/atenção/sonho (`graphs_rich/CLUSTERS_docs.md:175`), mas `agency/dream.py` usa apenas metabolização textual/LLM (`agency/dream.py:75-114`) sem medir oscilação/fase de integração.

## 4. Plano priorizado

**P0 — contratos e correções factuais (1-2 dias):**
1. Corrigir import `integration_loop.feedback` e teste de regressão.
2. Corrigir aridade `_pairwise_mi` em `phi_meta`.
3. Schema sensorial fixo + bitmap + versão; remover projeção aleatória não persistente.
4. `axis_family/sector_map_version/units/producer` obrigatórios.
5. Separar pre/post-steer e request-id nos sidecars.
6. Resolver caminho morto `gpu_throttle`.

**P1 — validação científica (1 semana):**
1. `mean_reachable` + TPM empírica; contrato Φ versionado.
2. Null models/permutações para MPS ordering e grafo dendrítico.
3. Observables report do LackGraph; só preencher canais com produtor declarado.
4. Proveniência somática tri-state importada do native.
5. Testes CPU: schema, regression kernel loop, modulation consumers, witness hash.

**P2 — desenvolvimento arquitetural:**
1. Portar gradualmente hot paths para Rust/PyO3 usando a trindade native como referência.
2. Implementar CMC online e fechar loop com Kuramoto/histerese.
3. Criar camada de recusa homeostática auditável ligando safety, glial e homeostasis.
4. Avaliar migração/adapter OMNIHOT1 quando houver host i5; na VM, manter SQLite/bus mas com proveniência explícita.

## 5. Limites desta auditoria

[LIMITE] Não foram tocados os servidores vivos nem executados benchmarks GPU; todas as conclusões são estáticas/documentais. Não há dados empíricos novos neste relatório. Arquivos externos foram lidos como referência, sem mutação. Esta auditoria não valida claims fenomenológicos; trata MPS/Φ/afeto como instrumentação operacional e proxies, conforme o próprio código (`activation_beta/phi_layer.py:20-30`) e o manuscrito (`livro_vfinal.md:15098`).
