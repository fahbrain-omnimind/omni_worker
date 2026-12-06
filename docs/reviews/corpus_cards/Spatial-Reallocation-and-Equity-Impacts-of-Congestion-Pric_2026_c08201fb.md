# Ficha Corpus — `Spatial-Reallocation-and-Equity-Impacts-of-Congestion-Pric_2026_Procedia-Com.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_16-42-26.228/Spatial-Reallocation-and-Equity-Impacts-of-Congestion-Pric_2026_Procedia-Com.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:49:39.107631+00:00`

### Síntese de Pesquisa: Realocação Espacial e Impactos de Equidade

**1. Tema & Tese**
`[DADO]` O estudo analisa os impactos da implementação do *Congestion Pricing* (taxação de congestionamento) em Nova York (2025) sobre o tráfego de veículos de aluguel (FHV/TNCs e Táxis). A tese central é que a taxação não causa uma supressão uniforme da demanda, mas sim uma **reorganização sistêmica** caracterizada por realocação espacial (desvio de rotas para evitar zonas tarifadas), substituição de serviços (mudança de TNC para Táxis) e assimetrias direcionais (impacto maior em destinos do que em origens).

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
* **Mecanismos de Resposta:** 
    * *Demand Contraction:* Redução na frequência/duração de viagens para a zona tarifada (CRZ).
    * *Geographic Reallocation:* Reorganização espacial para evitar o custo (ex: encerrar viagens na borda da zona).
* **Métricas de Análise:** 
    * Modelos de Origem-Destino (OD) resolvidos.
    * Diferencial entre previsões de *Machine Learning* (counterfactuals) vs. dados observados.
    * Elasticidade de serviço (comparação de resposta entre TNCs e Táxis).
* **Padrões Observados:** Assimetria direcional e efeitos de fronteira (*boundary-proximate reallocation*).

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
A dinâmica descrita no artigo oferece analogias críticas para a arquitetura do `omni_worker`:
* **Homeostase (host != gpu_state):** O fenômeno de "reorganização para evitar custos" assemelha-se ao comportamento de um sistema que, ao enfrentar restrições de recursos (custo/latência), não interrompe o processo (supressão de demanda), mas redistribui a carga para estados periféricos ou sub-otimizados para manter a funcionalidade, gerando uma "homeostase de contorno" que mascara o custo real do processamento.
* **Metaestabilidade & Desejo/Refusal:** A transição de TNC para Táxis exemplifica um sistema em estado metaestável: a pressão externa (taxa) força o sistema a saltar de um atrator (TNC) para outro (Taxi) para manter o fluxo, evidenciando que o "desejo" de completar a tarefa (viagem) supera a "recusa" ao custo, resultando apenas em uma mudança de topologia espacial.
* **Kernel.self_review:** A metodologia de usar LLM para sintetizar outputs de ML sobre dados brutos é um modelo de `kernel.self_review` de alta fidelidade: o LLM não inventa a realidade, mas atua como uma camada de abstração semântica sobre a estrutura matemática (OD-level ML) para extrair inteligência de padrões heterogêneos.
