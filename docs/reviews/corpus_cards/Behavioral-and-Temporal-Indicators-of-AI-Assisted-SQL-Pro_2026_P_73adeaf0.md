# Ficha Corpus — `Behavioral-and-Temporal-Indicators-of-AI-Assisted-SQL-Pro_2026_Procedia-Comp.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_16-39-00.176/Behavioral-and-Temporal-Indicators-of-AI-Assisted-SQL-Pro_2026_Procedia-Comp.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:41:27.930570+00:00`

### Síntese de Literatura: Indicadores de Uso de IA em SQL

**1. Tema & Tese**
`[DADO]` O estudo investiga se padrões temporais e de interação em logs de processos de tarefas SQL (ambiente Snowflake) podem identificar o uso de IA generativa e prever o desempenho acadêmico. A tese central é que o rastro de interação (processo) é mais revelador do que o resultado final (código entregue), permitindo distinguir perfis de resolução de problemas e o uso de suporte externo.

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
*   **Métricas de Engajamento:** *Engaged time* (união dos intervalos de tarefas), contagem de queries bem-sucedidas vs. falhas.
*   **Indicadores de IA (Grupo AI=1):** Menor tempo de engajamento (40.4 vs 55.4 min), menor número de queries totais (59.6 vs 95.7) e menor taxa de erro (maior *success rate*).
*   **Modelagem Preditiva:** Regressão Logística para detecção do rótulo de uso de IA (Acurácia balanceada: 0.892; ROC AUC: 0.958).
*   **Segmentação:** Clustering não supervisionado para identificação de perfis de estudantes baseados em logs de processo.

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
A pesquisa fornece subsídios para a arquitetura do `omni_worker` em três frentes:
*   **`kernel.self_review` & `desire/refusal`:** O uso de IA reduz o "atrito" de tentativa e erro (menos queries falhas). No `omni_worker`, isso sinaliza um desvio entre o esforço de processamento interno e a entrega de resultados, onde o sistema deve distinguir entre "eficiência cognitiva" e "delegação externa" (refusal de processar o problema localmente).
*   **Homeostase (host != gpu_state):** A discrepância entre o tempo de engajamento e a complexidade da tarefa sugere um estado de desequilíbrio onde o "host" (usuário/agente) utiliza um recurso externo para manter a performance, mascarando o custo computacional real do aprendizado/processamento.
*   **`affect 28D` & Metaestabilidade:** A análise de logs permite monitorar a transição entre estados de erro (instabilidade) e sucesso imediato, permitindo que o `omni_worker` identifique se o agente está em um estado de fluxo ou apenas replicando padrões externos sem estabilidade interna.
