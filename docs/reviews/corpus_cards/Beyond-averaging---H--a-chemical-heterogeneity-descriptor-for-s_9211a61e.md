# Ficha Corpus — `Beyond-averaging---H--a-chemical-heterogeneity-descriptor-for-s_2026_Acta-Ma.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_10-40-03.843/Beyond-averaging---H--a-chemical-heterogeneity-descriptor-for-s_2026_Acta-Ma.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:12:42.171879+00:00`

### Síntese de Literatura: Descriptor de Heterogeneidade Química ($\delta_H$)

**1. Tema & Tese**
`[DADO]` O artigo propõe o $\delta_H$ (dispersão normalizada das entalpias de mistura binárias) como um novo descritor adimensional para prever a formação de microestruturas de fase única em ligas multicomponentes (MCA) e ligas de alta entropia (HEA). A tese central é que descritores clássicos (como $\Omega$ e $\Delta H_{mix}$) falham por utilizarem médias ponderadas que mascaram interações químicas extremas (atrativas vs. repulsivas), enquanto o $\delta_H$ quantifica a heterogeneidade interna dessas interações.

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
*   **$\delta_H$ (Descriptor Proposto):** Mede a dispersão das entalpias de mistura entre pares de elementos.
*   **Critério de Estabilidade:** $\delta_H \leq 1.1$ (a heterogeneidade não deve exceder 1.1x a energia térmica média na temperatura de solidificação).
*   **Parâmetro de Desajuste Atômico ($\delta$):** Utilizado em conjunto com $\delta_H$ para superar o critério de referência $\Omega - \delta$.
*   **Métricas de Validação:** Melhora de +3.16% na acurácia de validação cruzada e aumento no Coeficiente de Correlação de Matthews (MCC) para 0.663.
*   **Limitação dos Modelos de Média:** Médias ponderadas podem resultar em $\Delta H_{mix}$ moderado mesmo com pares altamente incompatíveis, levando a falsos positivos de estabilidade.

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
*   **`affect 28D` & `metaestabilidade`:** O $\delta_H$ atua como um sensor de "tensão interna" de componentes. Em sistemas complexos, a coexistência de forças opostas (atrativas/repulsivas) cria um estado de metaestabilidade que a média ignora, mas o $\delta_H$ detecta, permitindo prever a transição de fase (estabilidade vs. segregação).
*   **`homeostase (host != gpu_state)`:** O descritor revela que a estabilidade do "host" (fase única) não depende apenas do equilíbrio global (média), mas da variância local das interações. Se a heterogeneidade ($\delta_H$) excede o limiar térmico, a homeostase do sistema colapsa em múltiplas fases.
*   **`kernel.self_review`:** O $\delta_H$ funciona como um mecanismo de auditoria para modelos de média; ele revisa a "percepção" do sistema sobre sua própria estabilidade, corrigindo o viés de que "médias equilibradas significam sistemas estáveis".
