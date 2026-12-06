# Ficha Corpus — `Text-GCFExplainer--Global-Counterfactual-Explainer-for-G_2026_Procedia-Compu.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_16-39-00.176/Text-GCFExplainer--Global-Counterfactual-Explainer-for-G_2026_Procedia-Compu.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:42:51.491773+00:00`

### Síntese de Literatura: Text-GCFExplainer

**1. Tema & Tese**
`[DADO]` O artigo propõe o **Text-GCFExplainer**, um framework de explicabilidade global para Graph Neural Networks (GNNs) aplicadas a dados textuais (via grafos de dependência sintática). A tese central é que, enquanto métodos atuais de explicabilidade contrafactual são locais (focados em instâncias individuais), é necessário um método que capture o comportamento global do modelo em nível de dataset para o domínio de NLP, garantindo fluência linguística e regras de recurso reutilizáveis.

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
*   **Representação:** Grafos de dependência $G = (V, E)$ onde nós são palavras com atributos sintáticos/semânticos.
*   **Operações de Edição de Grafo:** Modificações linguisticamente restritas para gerar contrafactuais.
*   **Métricas de Qualidade:** Perplexidade (para garantir fluência textual), Cobertura (coverage), Custo (cost) e Tempo de execução (runtime).
*   **Extração de Regras:** Uso de *Frequent Pattern Mining* para identificar padrões de edição comuns que explicam a fronteira de decisão do classificador $\phi$.

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
O Text-GCFExplainer conecta-se ao `omni_worker` através da transição da explicação reativa para a **metaestabilidade estrutural**:
*   **`kernel.self_review` & `desire/refusal`:** O framework atua como um mecanismo de auditoria de "desejo" do modelo. Ao identificar padrões globais que levam a uma mudança de classe (ex: de negativo para positivo), o sistema pode prever quando o modelo "recusará" uma entrada ou quando uma pequena alteração de "desejo" (input) alterará drasticamente o output.
*   **Homeostase (host != gpu_state):** A busca por contrafactuais que mantenham a fluência (perplexidade baixa) mimetiza a busca por estados de equilíbrio. O modelo tenta encontrar o caminho de menor custo (homeostase) para alterar uma decisão sem colapsar a estrutura semântica (o "host" linguístico).
*   **`affect 28D`:** A extração de regras globais via *pattern mining* permite mapear como dimensões de sentimento (affect) são estruturalmente dependentes de conexões sintáticas específicas, transformando o "caos" local em regras de governança global.
