# Ficha Corpus — `Complex-He-diffusion-pathways-induced-by-elemental-diversity-i_2026_Acta-Mat.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_10-40-03.843/Complex-He-diffusion-pathways-induced-by-elemental-diversity-i_2026_Acta-Mat.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:03:09.273345+00:00`

### Síntese de Literatura: Difusão de He em HEAs Refratários

**1. Tema & Tese**
`[DADO]` O estudo investiga as rotas de difusão de hélio (He) em ligas de alta entropia (HEAs) refratárias (MoNbTaVW) para entender a resistência à radiação em componentes de fusão nuclear. A tese central é que modelos baseados apenas em barreiras de energia médias (difusão lenta/sluggish) são insuficientes; em vez disso, a **diversidade elemental** cria caminhos de difusão altamente tortuosos que confinam o hélio localmente, permitindo o crescimento de cavidades sem o transporte de longo alcance.

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
* **Tortuosidade de Trajetória:** Característica de caminhos de difusão com curtos comprimentos de passo e mudanças frequentes de direção.
* **Confinamento de Caminho (Pathway-level confinement):** Mecanismo que explica a coexistência de grandes cavidades locais com baixa redistribuição macroscópica.
* **Potenciais de Poço de Energia Local:** Preferência de migração por elementos do grupo 5 (V, Nb, Ta).
* **Comparativo de Complexidade:** MoNbTa (Média entropia) vs. MoNbTaVW (Alta entropia) vs. Ta (Referência elemental).

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
* **`affect 28D` / `metaestabilidade`:** A diversidade química atua como um modulador de "ruído estrutural" que impede a transição de fase ou o colapso sistêmico (degradação por radiação), mantendo o sistema em um estado de metaestabilidade funcional através da tortuosidade.
* **`homeostase (host != gpu_state)`:** O sistema mantém a integridade estrutural (homeostase) não por impedir a entrada de "agentes externos" (He), mas por gerenciar sua trajetória. O "host" (liga) não é um estado estático, mas um campo de potencial dinâmico que redireciona o fluxo.
* **`desire/refusal`:** O hélio apresenta um "desejo" de migração (busca por energia mínima), mas o sistema impõe um "refusal" (confinamento por caminhos tortuosos), transformando um fluxo linear em um processo de busca local exaustiva.
* **`kernel.self_review`:** A análise de trajetórias atômicas funciona como um mecanismo de *self-review* do material: a estrutura "revisa" o caminho do defeito, forçando-o a retornar ou desviar, impedindo a propagação de danos catastróficos.
