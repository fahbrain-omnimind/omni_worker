# Ficha Corpus — `A-safety-constrained-platform-for-multilingual-phishing-simul_2026_Procedia-.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_16-42-26.228/A-safety-constrained-platform-for-multilingual-phishing-simul_2026_Procedia-.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:47:03.435536+00:00`

### Síntese de Literatura: Plataforma de Simulação de Phishing Multilingue

**1. Tema & Tese**
`[DADO]` O artigo apresenta uma plataforma de pesquisa para simulação e detecção de phishing multilingue (Inglês, Russo e Cazaque) em canais de e-mail e SMS/Smishing. A tese central é a necessidade de ferramentas de detecção que contemplem idiomas sub-representados e canais móveis, utilizando uma arquitetura de "segurança por design" para gerar dados sintéticos sem risco de uso malicioso real.

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
* **Arquitetura de Segurança:** *Three-layer safety stack* (incluindo marcas d'água em mensagens e bloqueio de domínios reais).
* **Modelos de Classificação:** TF-IDF (Logistic Regression, SVM, Random Forest, XGBoost), XLM-RoBERTa (Transformer) e um Detector Híbrido (Texto + Heurística de URL).
* **Métricas de Avaliação:** F1-Score (atingiu 1.00 em modelos lineares devido ao gap lexical artificial; 0.94 no Random Forest).
* **Variáveis de Ablação:** Texto, URL, Metadados, Idioma, Nível de Dificuldade e Canal.
* **Implementação:** API REST para integração em sistemas de gerenciamento de dispositivos móveis e IoT.

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
* **`kernel.self_review` & `desire/refusal`:** A "camada de segurança de três níveis" atua como um mecanismo de *refusal* (recusa) preventivo, garantindo que o sistema não gere conteúdo perigoso, funcionando como um protocolo de auto-revisão para evitar a transição de simulação para ataque real.
* **Homeostase (`host != gpu_state`):** A plataforma busca manter o equilíbrio entre a necessidade de dados realistas para pesquisa e a restrição de segurança (evitar o uso malicioso), tentando estabilizar o ambiente de teste sem comprometer a integridade do sistema host.
* **`affect 28D` (Multilinguismo):** A inclusão de Russo e Cazaque expande a dimensionalidade semântica do sistema, permitindo que o modelo processe nuances linguísticas que fogem do padrão dominante (Inglês), essencial para uma percepção de "contexto" mais ampla.
* **Metaestabilidade:** O uso de modelos híbridos (Texto + URL) busca evitar estados de erro (falsos positivos/negativos) ao cruzar diferentes domínios de dados, tentando encontrar um ponto de equilíbrio estável na classificação de ameaças.
