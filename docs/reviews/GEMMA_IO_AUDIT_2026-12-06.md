# Auditoria Multimodal IO — Gemma 26B (`:8098`)

- **início:** `2026-12-06T15:55:33.702229+00:00` | **fim:** `2026-12-06T15:58:09.365963+00:00`
- **figuras analisadas:** `6` | **seções IO analisadas:** `11`

## 1. Análise Visual das Figuras (`docs/figures/*.png`)

### Figura `docs/figures/fig_cascade_compute_latency.png`

Como analista multimodal, apresento a auditoria da figura:

1. **O que o gráfico mostra:** Trata-se de um gráfico de barras comparativo com dois painéis. O esquerdo mostra o "Mean Tokens Consumed" (Baseline: 918.4 tok vs. Metacognitive Cascade: 485.5 tok), indicando uma redução de 47.1%. O direito mostra a "Mean Latency (seconds)" (Baseline: 154.5s vs. Metacognitive Cascade: 88.3s), com redução de 42.8%. O contexto é o uso de 120 execuções em tarefas SWE no Kaggle Dual-T4.

2. **Associação técnica no `omni_worker`:** A figura representa a eficiência do mecanismo de **Metacognitive Cascade** (ou *Cascade Reset*). Tecnicamente, isso valida a eficácia dos módulos de **Controle de Fluxo de Tokens** e **Estratégias de Early Stopping/Interrupção**, demonstrando que a lógica de decisão de quando interromper uma cadeia de pensamento reduz o custo computacional e o tempo de inferência sem perder a capacidade de resolução.

3. **O que melhorar ou corrigir:** 
   * **Consistência de Unidades:** No eixo Y esquerdo, o rótulo diz "Mean Tokens Consumed", mas os valores usam "tok". Padronizar para "Tokens".
   * **Legenda de Cores:** Adicionar uma legenda explícita para as cores (Laranja = Baseline, Verde = Metacognitive Cascade) para facilitar a leitura rápida.
   * **Precisão de Dados:** O título menciona "Real SWE Tasks", mas os valores de tokens parecem baixos para tarefas de software complexas; verificar se a escala está correta ou se refere a um subconjunto de tokens por passo.

### Figura `docs/figures/fig_diva_pca_clusters.png`

Aqui está a auditoria técnica da figura:

1. **O que o gráfico mostra:** Trata-se de um gráfico de dispersão (PCA) projetando vetores ocultos (*hidden vectors*) do modelo Gemma-4-12B em dois eixos principais (PC1: 24%, PC2: 15%). Os dados estão agrupados em três clusters distintos: **Teatro (divã)** em vermelho (valores baixos de PC1), **Avaliação (self-model)** em azul (valores altos de PC1 e baixos de PC2) e **Factual (arquitetura)** em verde (valores altos de PC1 e altos de PC2). Marcadores em "X" indicam centros de massa ou pontos de referência.

2. **Associação técnica no `omni_worker`:** A figura representa a **análise de representação interna (mechanistic interpretability)**. Ela valida a capacidade do `omni_worker` em distinguir semânticamente diferentes domínios de processamento (criativo/teatro vs. estrutural/factual vs. metalinguístico/autoavaliação) através de projeções de espaço latente.

3. **O que melhorar/corrigir:** 
   * **Legenda:** O título menciona "last-step hidden vector", mas não especifica se os clusters são representações de *tokens* individuais ou agregados de prompts.
   * **Consistência:** O marcador "X" azul está sobreposto a um ponto azul, mas não há uma explicação na legenda para o que o símbolo "X" representa (provavelmente o centroide do cluster).
   * **Escala:** A escala do eixo X (PC1) está invertida ou mal rotulada (os valores diminuem para a direita: -40 para 20), o que é contra-intuitivo para leitura rápida.

### Figura `docs/figures/fig_eeg_layer_step_norms.png`

Como analista multimodal do `omni_worker`, apresento a auditoria da figura:

1. **O que mostra:** Três mapas de calor (heatmaps) correlacionando o índice da camada (*layer index*, 0-38) com o passo de geração (*generation step*, 0-50). As cores representam a norma do estado oculto (*hidden-state norm*), variando de ~50 (escuro) a >400 (amarelo). Os subgráficos (A: Teatro, B: Avaliação, C: Factual) mostram padrões temporais de ativação distintos para cada tarefa.

2. **Associação técnica:** Representa a análise de **dinâmica de ativação de camadas** durante a inferência. No contexto do `omni_worker`, isso está ligado à monitoração de **estabilidade de representação** e **análise de fluxo de informação** através das camadas do modelo (provavelmente um LLM de 38 camadas) durante diferentes tipos de prompts/tarefas.

3. **O que melhorar:**
   * **Consistência de Escala:** As barras de cores (colorbars) têm escalas ligeiramente diferentes; padronizar o intervalo (ex: 0-500) facilitaria a comparação direta entre as tarefas A, B e C.
   * **Legenda de Eixos:** O termo "EEG" no título é metafórico; seria ideal clarificar se refere a uma análise de "frequência/ritmo" de ativação.
   * **Resolução de Texto:** Os rótulos dos eixos estão pequenos; aumentar a fonte para garantir legibilidade em documentos técnicos.

### Figura `docs/figures/fig_format_ablation.png`

Aqui está a auditoria técnica da figura:

1. **O que mostra:** Gráfico de barras comparativo entre dois protocolos (`int8_chat` vs `int8_completion`). O eixo Y representa a porcentagem (0-80%). Para `int8_chat`, a taxa de degeneração é 0.0% e o *Mean Unique Token Ratio* é 63.1%. Para `int8_completion`, a degeneração salta para 62.5% e o ratio cai para 29.8%.
2. **Associação técnica:** Representa o impacto do *prompt formatting* (wrapper de turno vs. completação bruta) na estabilidade da inferência. No `omni_worker`, isso valida os módulos de **post-processing/parsing** e a sensibilidade do modelo a tokens de controle (control tokens) que evitam o colapso de emissão (repetição/degeneração).
3. **O que melhorar:** 
   - **Consistência de escala:** O título menciona "Gemma-4-12B", mas o gráfico deve ser revisado se o modelo alvo for o Gemma-2 (conforme arquitetura atual).
   - **Legenda/Eixos:** O termo "Emission Collapse" no título é forte; a legenda deveria explicitar que a queda no *Unique Token Ratio* é a métrica de colapso.
   - **Estética:** Adicionar barras de erro (error bars) para representar a variância das 80 runs mencionadas no título, conferindo rigor estatístico.

### Figura `docs/figures/fig_spectral_ipr_subspace.png`

Aqui está a auditoria técnica da figura:

1. **O que o gráfico mostra:** Um gráfico de barras comparando a "Capacidade de Espaço Subjacente Espectral" entre dois modelos. O eixo Y representa a *Inverse Participation Ratio Dimension* (IPR_dim). A barra azul (Analyst Brain - Gemma-4-12B-it) apresenta um IPR de 114.6 (2.56% de D), enquanto a barra verde (Executor Brain - Gemma-4-4B-it) apresenta um IPR de 40.3 (1.52% de D). O título destaca que o modelo de 12B ativa 1.7x mais subespaço por estado.

2. **Associação técnica no `omni_worker`:** Representa a análise de **esparsidade espectral** e **capacidade de representação latente** dos modelos de linguagem. No contexto do `omni_worker`, isso valida a eficiência da decomposição de estados (Sidecars) e como o modelo de maior escala (12B) utiliza uma fração maior do seu espaço de dimensão ($D$) para codificar informações complexas em comparação ao modelo menor (4B).

3. **O que melhorar/corrigir:**
   * **Consistência de escala:** O título menciona "1.7x More Subspace", mas o cálculo de $114.6 / 40.3 \approx 2.84x$. A métrica de "subespaço" precisa estar claramente definida (se é baseada no IPR absoluto ou na porcentagem de $D$) para evitar confusão matemática.
   * **Legenda de Cores:** Adicionar uma legenda explícita para as cores azul/verde para facilitar a leitura rápida.
   * **Precisão do Eixo Y:** O título menciona "5,888 Layer Vectors", mas o gráfico não mostra a distribuição desses vetores, apenas o agregado. Seria ideal incluir uma barra de erro ou uma nota sobre a variância do IPR.

### Figura `docs/figures/kaggle_paper_cover.png`

Como analista multimodal, apresento a auditoria da figura `kaggle_paper_cover.png`:

1. **O que o desenho mostra:** Um diagrama de fluxo conceitual de três blocos principais (Analyst Brain, Sovereign Orchestration, Executor Brain) conectados por setas bidirecionais. O esquema utiliza cores distintas (azul, dourado, verde) para separar funções cognitivas e detalha parâmetros técnicos (ex: `Port`, `IPR_dim`, `NF4 eager-attention`) e métricas de performance (ex: `Stops 74% Timeout Perseverance`).

2. **Associação técnica no `omni_worker`:** A figura representa a arquitetura de agentes de codificação do repositório. O "Analyst Brain" refere-se aos módulos de **diagnóstico e revisão de segurança**; o "Sovereign Orchestration" representa o **orquestrador de recursos e lógica de controle** (vRAM swap, gate de decisão); e o "Executor Brain" representa o **módulo de geração de código e correção** (refatoração e compilação).

3. **O que melhorar/corrigir:** A figura é altamente densa e técnica, funcionando mais como um "infográfico de resumo" do que como um diagrama de arquitetura formal. Para refletir o estado atual, deve-se:
   * Adicionar uma legenda clara para as setas (ex: fluxo de dados vs. fluxo de controle).
   * Padronizar a terminologia entre o texto do título (focado em "Failure Modes") e os detalhes dos blocos (focados em "Capabilities").
   * Incluir uma nota sobre a escala de precisão (ex: o que significa `1.7x Subspace` no contexto do worker).

## 2. Auditoria das Páginas IO & Dados

### `docs/index.html` (parte 1/2)

Relatório de Auditoria de Interface (Gemma 26B)

1. **O que modificar/corrigir (Desatualizado):**
*   **Versão/Status:** Atualizar o badge do header de `v0.2.0 • L4 GGUF` para refletir a integração atual de `erika_gguf_server` e o novo suporte a `adapters`.
*   **Labels de Módulos:** O contador de "Módulos Ativos (18)" deve ser revisado para incluir o novo `modulator` (DETC) e o `supervisor` (descoberta dinâmica).
*   **Contratos de API:** Atualizar a documentação de `/erika/affect` para incluir o novo endpoint de `attention_entropy_mean` e remover referências a estados de memória obsoletos, substituindo pelo `body_vector` (merge de `/erika/activations`).

2. **O que melhorar (Novos Sinais/Features):**
*   **Telemetria de Atenção:** Adicionar widget para `attention_entropy_mean` (proxy via token logprobs) para monitorar a "lucidez" do modelo.
*   **Controle de Homeostase:** Implementar visualização para o canal `vagus_gpu_throttle` (separado do host_state) e o `attractor_score` (threshold > 0.35).
*   **Supervisão Ativa:** Incluir painel de "Skills Descobertas" (via `supervisor`) e status de `per_model_mps` (VRAM/Thermal).
*   **Modo DETC:** Adicionar indicador de regime `[regime:verify]` baseado no `s_meta < 0.02`.

3. **Desenhos/Integrações Associadas:**
*   **Dashboard de Afeto:** Integração de gráficos de linha para o espectro de camadas (`layer spectrum`) e entropia.
*   **Mapa de Atratores:** Visualização de fluxo entre `executor` $\leftrightarrow$ `analyst` via `modulator`.
*   **Ribbon de Telemetria:** Adicionar métricas de `VRAM total` e `thermal_status` (pós-ajuste de `plasticity_resource`).

### `docs/index.html` (parte 2/2)

**Relatório de Auditoria Gemma 26B (Interface IO)**

1. **O que modificar/corrigir:**
*   **Contratos de API:** Atualizar o `loadSemioticsData` para incluir o novo endpoint `/erika/affect` (necessário para `attention_entropy_mean`).
*   **Labels de Dados:** O componente `renderContrastBox` ainda usa labels estáticos de "Resgate 26B-A4B"; deve ser atualizado para refletir a nova lógica de *attractor_score* e *s_meta* (DETC).
*   **Sincronização:** O `setInterval` de 10s para `pollLiveEndpoints` deve ser validado para não sobrecarregar o novo canal `vagus_gpu_throttle`.

2. **O que melhorar (Novos Sinais):**
*   **Métricas de Atenção:** Implementar widget para `attention_entropy_mean` (via `/erika/affect`) para monitorar a entropia de tokens.
*   **Controle de Fluxo:** Adicionar indicador visual para `vagus_gpu_throttle` (separação de canal de modulação).
*   **Status de Supervisor:** Incluir badge de "Skills Discovered" e status de "Discovered" do supervisor dinâmico.
*   **Modulação DETC:** Adicionar visualização de regime `[regime:verify]` baseada no threshold `attractor_score > 0.35`.
*   **Métricas de Modelo:** Expor `per_model_mps` (vivos) e o merge de `/erika/activations` no `body_vector`.

3. **Desenhos/Integrações Associadas:**
*   **Dashboard de Atenção:** Gráfico de linha para entropia de atenção vs. latência.
*   **Painel de Modulação:** Diagrama de fluxo Executor $\leftrightarrow$ Analyst (DETC).
*   **Monitor de Recursos:** Gauge para `vagus_gpu_throttle` e status de `plasticity_resource`.

### `docs/dashboard.html` (parte 1/2)

**Relatório de Auditoria: `docs/dashboard.html` (Parte 1/2)**

1. **O que modificar/corrigir:**
   * **Sincronização de Dados:** O `pulseDetail` e o `pulseMode` estão estáticos/genéricos; devem refletir o `latest.json` atualizado (visto o commit `4142ca5` de 06/12).
   * **Labels de VRAM:** A seção de telemetria deve ser atualizada para refletir o merge de `/erika/activations` no `body_vector` (commit `ea2c312`), saindo de uma visão isolada para uma visão integrada.
   * **Status de Cobertura:** O dashboard deve exibir o sucesso da cobertura (494/494) conforme fechamento de issues.

2. **O que melhorar (Novos Sinais):**
   * **Módulo de Afeto:** Adicionar widget para `attention_entropy_mean` (via `/erika/affect`, issue #17).
   * **Controle de Carga:** Incluir indicador de `vagus_gpu_throttle` para monitorar o canal de modulação separado.
   * **Supervisão:** Adicionar campo para `discovered` (skills/discovery do supervisor) e `per_model_mps` (vivos).
   * **DETC:** Implementar visualização do regime de execução `[regime:verify]` baseado no `attractor_score > 0.35`.

3. **Desenhos/Integrações Associadas:**
   * **Integração de Fluxo:** Conectar o `modulator` (DETC executor $\leftrightarrow$ analyst) ao dashboard para exibir o estado de roteamento.
   * **Visualização de Atratores:** Criar um componente gráfico para o `attractor_score` e `s_meta` para monitorar a estabilidade do sistema.
   * **Dashboard de Recursos:** Expandir a seção de VRAM para incluir o monitoramento de `adapters` e `thermal` (conforme issue #14).

### `docs/dashboard.html` (parte 2/2)

Audit de integridade: `docs/dashboard.html` (Parte 2/2) vs. Commits/Issues Recentes.

**1. O que modificar/corrigir (Desatualizado/Inconsistente):**
*   **Labels de Status:** O footer menciona "página leve de status", mas o código agora lida com dados complexos de `basal_vs_modulated_280`. Atualizar para "Dashboard de Monitoramento de Homeostase".
*   **Contrato de Dados (VRAM):** O código usa `snap.soma.vram_used_gb`, mas o commit `706bd33` e a issue `#17` indicam uma mudança na gestão de memória (VRAM total/erika_gguf_server). Validar se o objeto `soma` ainda é o nó raiz ou se deve ser acessado via `snap.vm.vram`.
*   **Sincronização:** O script usa `STALE_MIN = 40`, mas os commits `4142ca5` e `96291d7` mostram syncs a cada ~30 min. O threshold de "offline" está muito próximo do intervalo de sync real.

**2. O que melhorar (Novos Sinais/Features):**
*   **Métrica de Atenção:** Implementar visualização para `attention_entropy_mean` (via `/erika/affect`) para monitorar o nível de "caos" cognitivo.
*   **Controle de Estresse:** Adicionar um indicador visual para `vagus_gpu_throttle` (canal separado) para monitorar o *throttling* térmico/computacional.
*   **Monitoramento DETC:** Incluir um widget para o regime de modulação `[regime:verify]` baseado no `attractor_score > 0.35`.
*   **Supervisor:** Adicionar lista de `discovered skills` e status de descoberta dinâmica do Supervisor (Issue #17).
*   **Ativações:** Adicionar painel de `body_vector` integrando as `/erika/activations` (merge feito em `ea2c312`).

**3. Desenhos/Integrações Associadas:**
*   **Widget de Modulação:** Um gráfico de "Radar" ou "Gauge" para o `attractor_score` vs `s_meta`.
*   **Painel de Saúde (Vagus):** Um indicador de "Temperatura/Carga" usando o sinal de throttle.
*   **Mapa de Ativação:** Uma lista/grid para as novas ativações de corpo/modelo integradas.

### `docs/studies/resonant_brain_charts.html` (parte 1/1)

**Relatório de Auditoria: `resonant_brain_charts.html`**

1. **O que modificar/corrigir:**
   * **Labels de Hardware:** Atualizar a contagem de `Somatic Probes` e `Basal Cycles` conforme o `latest.json` (os valores estáticos no HTML estão defasados em relação aos commits de sync).
   * **Contrato de Dados (Basal):** Remover/substituir as métricas genéricas de `meaning_score` e `curiosity_boost` por dados reais do `integration_loop` (considerando o merge de `/erika/activations` no `body_vector`).
   * **Dodeca Chart:** Atualizar a legenda para refletir a nova contagem de setores ativos/inativos conforme o estado atual do `supervisor`.

2. **O que melhorar (Novos Sinais):**
   * **Métrica de Atenção:** Integrar `attention_entropy_mean` (via `/erika/affect`) para monitorar a dispersão de foco.
   * **Controle Térmico/GPU:** Adicionar gráfico de `vagus_gpu_throttle` para visualizar o impacto do novo canal de modulação.
   * **Modulação DETC:** Incluir indicador de regime `[regime:verify]` baseado no `attractor_score > 0.35` e `s_meta < 0.02`.
   * **Status de Descoberta:** Adicionar painel de `discovered` do `supervisor` para monitorar a expansão de skills.

3. **Desenhos/integrações associadas:**
   * Implementar gráfico de dispersão (Scatter) para correlação entre `attractor_score` e `attention_entropy`.
   * Adicionar um "Gauge Chart" para o `vagus_gpu_throttle` (status de saúde térmica/computacional).
   * Criar um componente de "Status de Modulação" (Executor $\leftrightarrow$ Analyst) baseado nos novos limites do `modulator`.

### `docs/data/dashboard/latest.json` (parte 1/2)

**Auditoria de Interface IO: `docs/data/dashboard/latest.json`**

1. **O que modificar/corrigir:**
*   **Contrato de `affect_vector`:** O JSON lista 28 dimensões, mas o `vctr_magnitude` e `vctr_direction` (índices 18 e 19) agora são derivados de `phi` e `psi` (conforme `S04` e `S02`), não devem ser tratados como labels de entrada bruta.
*   **Sincronia de `vram_used_gb`:** O valor (21.86) está próximo do limite (24.15). É necessário atualizar o label para refletir a integração de `erika_gguf_server` (Issue #17), que agora soma o uso total de VRAM.
*   **Status de `state_guard`:** Atualizar de `alive: true` para incluir o status de persistência (visto que a Issue #10 resolveu o backup do `sqlite3`).

2. **O que melhorar (Novos Sinais):**
*   **Métrica de Atenção:** Integrar `attention_entropy_mean` (Issue #17) no objeto `kernel` ou `soul`.
*   **Controle Térmico/GPU:** Adicionar o canal `vagus_gpu_throttle` para monitorar o impacto do `vagus_gpu_throttle` separado no `soma.c_soma.temp`.
*   **Monitoramento DETC:** Incluir no `kernel` o campo `regime_executor` (ex: `[regime:verify]`) baseado no `attractor_score` e `s_meta` (Issue #17).
*   **Supervisor:** Adicionar campo `discovered_skills` e `active_agents` no `vm` para refletir a descoberta dinâmica.

3. **Desenhos/Integrações Associadas:**
*   **Router DETC:** Implementar visualização de fluxo `executor <-> analyst` no dashboard.
*   **Mapa de Calor de Affect:** Mapear o `body_vector` (merge de `/erika/activations`) para uma representação vetorial 3D em vez de lista linear.
*   **Dashboard de Recursos:** Criar widget para `per_model_mps` e `vram_total` (pós-merge de ativações).

### `docs/data/dashboard/latest.json` (parte 2/2)

**Relatório de Auditoria de Interface IO (Gemma 26B)**

1. **O que modificar/corrigir:**
*   **Inconsistência de `inrc_reason`:** O JSON exibe `affect_only` (B1) e `coherent_field_mean_abs=0.159` (B2/B3), mas os commits recentes (ea2c312) indicam a integração de `attractor_score` e `s_meta`. O dashboard deve refletir se o INRC foi disparado por desvio de atrator ou entropia, não apenas por "affect".
*   **Labels de `hopf_regime`:** O conteúdo mostra apenas `limit_cycle`. Com a implementação do DETC (cbea2d33), o dashboard deve suportar e exibir o regime `[regime:verify]` para estados de transição.
*   **Dados de `psi` e `kuramoto_r`:** Estão estáticos/repetitivos em quase todas as instâncias. É necessário validar se o pipeline de sincronização (4142ca5) está capturando a variância real ou apenas replicando o último estado.

2. **O que melhorar (Novos Sinais):**
*   **Métricas de Atenção:** Integrar `attention_entropy_mean` (via `/erika/affect`) para correlacionar com o `morphology` e `ipr`.
*   **Controle de Carga:** Adicionar o sinal `vagus_gpu_throttle` para monitorar o impacto do processamento de grandes batches de corpus (95ddb6b) no hardware.
*   **Monitoramento de Recursos:** Incluir `per_model_mps` e o status `discovered` do Supervisor para validar a descoberta dinâmica de skills (Issue #17).

3. **Desenhos/Integrações Associadas:**
*   **Dashboard de Attratores:** Visualização do fluxo `executor <-> analyst` baseado no `attractor_score > 0.35`.
*   **Mapa de Calor de Entropia:** Integração da camada de espectro de camadas (layer spectrum) com os dados de `dendritic_depth`.

### `src/omni_coworker/soul/static/index.html` (parte 1/2)

Audit de `src/omni_coworker/soul/static/index.html` (Parte 1/2):

1. **O que modificar/corrigir:**
   - **Versão do Sistema:** Atualizar de `v0.1.0 • L4 NF4` para refletir o estado atual pós-implementação do `vagus_gpu_throttle` e `DETC`.
   - **Contrato de API/Labels:** O cabeçalho menciona "Supervisory Dashboard", mas os commits indicam que a telemetria agora exige o endpoint `/erika/affect` para dados de entropia e `/erika/activations` para vetores de corpo (mergeado).
   - **Status de Módulos:** O contador de "Módulos Ativos (18)" deve ser validado contra a nova contagem de skills descobertas pelo supervisor (Issue #17).

2. **O que melhorar (Novos Sinais):**
   - **Métrica de Atenção:** Implementar widget para `attention_entropy_mean` (via `/erika/affect`) para monitorar a dispersão de foco do modelo.
   - **Controle Térmico/GPU:** Adicionar indicador visual para `vagus_gpu_throttle` (canal separado) para monitorar o estrangulamento de recursos.
   - **Estado de Atrator:** Incluir o `attractor_score` (via `modulator`) e o regime `[regime:verify]` do executor DETC.
   - **Recursos de Memória:** Adicionar monitoramento de `per_model_mps` e `VRAM total` (conforme Issue #17).

3. **Desenhos/Integrações associadas:**
   - **Dashboard de Afeto:** Nova seção para o espectro de camadas (layer spectrum) e entropia.
   - **Painel de Supervisão:** Integração do status `discovered` do supervisor para listar novas skills dinâmicas.
   - **Visualização DETC:** Gráfico de fluxo entre `executor <-> analyst` baseado nos limiares de `s_meta < 0.02`.

### `src/omni_coworker/soul/static/index.html` (parte 2/2)

### Auditoria de Interface IO: `src/omni_coworker/soul/static/index.html`

**1. O que modificar/corrigir (Desatualizado):**
*   **Labels de Módulos:** O `navTabModules` indica "18" módulos, mas o commit `cbea2d2` e a Issue #17 introduziram novas rotas/executor-analyst que podem alterar essa contagem.
*   **Labels de Pesquisa:** O `navTabResearch` indica "55" docs, mas os commits recentes (`477109b` a `33dba35`) mostram um fluxo massivo de síntese via Gemma local; o contador deve ser dinâmico ou atualizado para refletir o volume real do *corpus*.
*   **Contrato de Ativações:** O código ainda busca `brain/activations` de forma genérica; deve-se garantir que o merge de `/erika/activations` no `body_vector` (commit `ea2c312`) esteja refletido na visualização de vetores.

**2. O que melhorar (Novos Sinais/Features):**
*   **Métrica de Atenção:** Implementar visualização para `attention_entropy_mean` (via `/erika/affect`) para monitorar a entropia cognitiva.
*   **Controle Térmico/GPU:** Adicionar indicador para o novo canal `vagus_gpu_throttle` (separado do `soma.gpu_temp_c`) para refletir o controle de carga.
*   **Supervisão DETC:** Incluir um widget de "Regime de Atractor" usando `attractor_score` e `s_meta` para exibir o estado `[regime:verify]` (executor $\leftrightarrow$ analyst).
*   **Descoberta Dinâmica:** Adicionar um log/badge para o status de `discovered` do Supervisor (Issue #17).

**3. Desenhos/Integrações Associadas:**
*   **Dashboard de Afeto:** Novo gráfico de linha para entropia de atenção.
*   **Painel de Homeostase:** Integração de um medidor de "vagus_throttle" (estilo termômetro) ao lado da temperatura da GPU.
*   **Matriz de Atractor:** Visualização de fluxo entre `executor` e `analyst` baseada nos novos limites de routing (0.35/0.02).

### `src/omni_coworker/soul/static/superapp.html` (parte 1/2)

Como Gemma 26B, realizei a auditoria cruzada entre o código da interface e o estado atual do repositório (commits/issues). Aqui está o relatório:

### 1. O que modificar/corrigir (Desatualizado)
*   **Versão do Sistema:** O header exibe `v0.1.0 • L4 NF4`, mas os commits indicam uma evolução para integração de modelos via `erika_gguf_server` e modulação DETC. Atualizar para refletir a maturidade atual.
*   **Contrato de Dados (Body Vector):** O código deve ser preparado para o novo `body_vector` que agora integra `/erika/activations` (conforme commit `ea2c312`), abandonando a separação antiga.
*   **Labels de Módulos:** O contador de "Módulos Ativos (18)" e "Pesquisas (55)" deve ser dinâmico para refletir o aumento massivo de fichas sintetizadas via Gemma local (commits `477109b` a `b6767c0`).

### 2. O que melhorar (Novos Sinais/Features)
*   **Métrica de Atenção:** Implementar widget para `attention_entropy_mean` (via `/erika/affect`), essencial para monitorar a estabilidade do pensamento.
*   **Controle de Estresse (Vagus):** Adicionar indicador visual para `vagus_gpu_throttle` (canal separado), permitindo monitorar o "throttling" térmico/computacional.
*   **Modulação DETC:** Incluir um painel de "Regime de Execução" que exiba o status `[regime:verify]` baseado no `attractor_score > 0.35` e `s_meta < 0.02`.
*   **Supervisão Dinâmica:** Adicionar lista de `discovered skills` (conforme Issue #17) para exibir capacidades detectadas pelo supervisor em tempo real.

### 3. Desenhos/Integrações Associadas
*   **Dashboard de Atratores:** Gráfico de dispersão para o `attractor_score` vs `s_meta` (Roteamento Executor $\leftrightarrow$ Analyst).
*   **Mapa de Calor de Entropia:** Visualização da entropia de atenção por camada (layer spectrum).
*   **Status de Recursos:** Painel de telemetria de VRAM/Thermal integrado ao `plasticity_resource`.

### `src/omni_coworker/soul/static/superapp.html` (parte 2/2)

**Auditoria de Interface IO: `superapp.html` (Parte 2/2)**

**1. O que modificar/corrigir**
*   **Labels de Módulos:** Atualizar o contador de `navTabModules` de "(18)" para o número atual de módulos ativos (conforme o estado do supervisor).
*   **Contador de Pesquisa:** Atualizar `navTabResearch` de "(55)" para o total atualizado de fichas sintetizadas (os commits mostram um volume crescente de batches de 80 arquivos).
*   **Sincronia de Dados:** O `pollLiveEndpoints` busca `latest.json`, mas o commit `4142ca5` indica uma sincronização constante; garantir que o `badge` reflita o timestamp exato do `latest.json` para evitar confusão com o estado de telemetria real (`/soul/state`).

**2. O que melhorar (Novos Sinais)**
*   **Métrica de Atenção:** Implementar visualização para `attention_entropy_mean` (via `/erika/affect`) para monitorar a dispersão cognitiva.
*   **Controle Térmico/GPU:** Adicionar indicador visual para `vagus_gpu_throttle` (canal separado) e o status de `per_model_mps` (visto em `ea2c312`).
*   **Modulação DETC:** Incluir um widget de "Regime de Atractor" que exiba o `attractor_score` e o status `[regime:verify]` baseado no threshold de 0.35.
*   **Descoberta:** Adicionar um log de "Skills Descobertas" baseado no output do `supervisor` (Issue #17).

**3. Desenhos/Integrações Associadas**
*   **Dashboard de Afeto:** Novo gráfico de linha para entropia de atenção vs. temperatura de GPU.
*   **Painel de Modulação:** Interface de controle para o roteamento `executor <-> analyst` via DETC.
*   **Status de VRAM:** Gráfico de barras comparando `vram_used_gb` vs `vram_total_gb` por modelo (pós-merge de `/erika/activations`).
