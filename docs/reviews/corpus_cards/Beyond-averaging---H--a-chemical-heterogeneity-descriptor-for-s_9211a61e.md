# Ficha Corpus — `Beyond-averaging---H--a-chemical-heterogeneity-descriptor-for-s_2026_Acta-Ma.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_10-40-03.843/Beyond-averaging---H--a-chemical-heterogeneity-descriptor-for-s_2026_Acta-Ma.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:02:53.713114+00:00`

### Síntese de Literatura: Beyond Averaging ($\delta_H$)

**1. Tema & Tese**
`[DADO]` O artigo propõe o $\delta_H$ (dispersão normalizada das entalpias de mistura binárias) como um novo descritor adimensional para prever a formação de microestruturas de fase única em ligas multicomponentes (MCA) e ligas de alta entropia (HEA). A tese central é que descritores baseados em médias ponderadas (como $\Omega$ e $\Delta H_{mix}$) falham ao mascarar a coexistência de pares atômicos altamente atrativos e repulsivos, enquanto o $\delta_H$ captura a heterogeneidade química interna que promove a segregação.

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
*   **$\delta_H$ (Descriptor de Heterogeneidade):** Quantifica a dispersão das interações químicas entre pares de elementos.
*   **Critério de Estabilidade:** $\delta_H \leq 1.1$ (a heterogeneidade não deve exceder 1.1 vezes a energia térmica média na temperatura de solidificação).
*   **Parâmetro de Desajuste Atômico ($\delta$):** Medida de distorção de raio atômico.
*   **Combinação $\delta_H - \delta$:** Supera o critério de referência $\Omega - \delta$ (Yang & Zhang, 2012) em precisão (+3.16% de acurácia e melhor MCC).
*   **Limitação dos modelos clássicos:** Médias ponderadas de entalpia podem resultar em valores moderados que ocultam incompatibilidades locais.

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
A lógica do $\delta_H$ oferece uma analogia direta para o controle de complexidade no sistema:
*   **`affect 28D` & `metaestabilidade`:** Assim como o $\delta_H$ identifica se a "média" de interações esconde instabilidades locais que levam à segregação de fases, o `affect 28D` deve monitorar se a média de estados de um agente esconde flutuações extremas que rompem a estabilidade do sistema.
*   **`homeostase (host != gpu_state)`:** O $\delta_H$ prova que a estabilidade de um sistema complexo não depende apenas do estado médio (host), mas da variância das interações internas. Para o `omni_worker`, a homeostase exige que a "heterogeneidade" de processos não ultrapasse um limiar crítico de "energia térmica" (capacidade de processamento/estabilidade).
*   **`kernel.self_review`:** O descritor atua como um mecanismo de auditoria de "ruído vs. sinal": ele avalia se a complexidade de um conjunto de dados (ou tarefas) é uma diversidade funcional (fase única/estável) ou uma desordem destrutiva (multifase/instável).
