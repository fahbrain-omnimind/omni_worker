# Ficha Corpus — `Complex-He-diffusion-pathways-induced-by-elemental-diversity-i_2026_Acta-Mat.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_10-40-03.843/Complex-He-diffusion-pathways-induced-by-elemental-diversity-i_2026_Acta-Mat.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:12:55.838601+00:00`

### Síntese de Literatura: Difusão de He em HEAs Refratários

**1. Tema & Tese**
`[DADO]` O estudo investiga as rotas de difusão de hélio (He) em ligas de alta entropia (HEAs) refratárias (MoNbTaVW) para entender a resistência à radiação em componentes de fusão nuclear. A tese central é que modelos baseados apenas em barreiras de energia médias (difusão lenta/sluggish) são insuficientes; em vez disso, a **diversidade elemental** cria caminhos de difusão altamente tortuosos que confinam o hélio localmente, permitindo o crescimento de cavidades sem necessariamente promover o transporte de longo alcance.

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
* **Tortuosidade de Trajetória:** Característica de caminhos não lineares com curtos comprimentos de passo e mudanças frequentes de direção.
* **Confinamento de Caminho (Pathway-level confinement):** Coexistência de alta mobilidade local (crescimento de bolhas) com baixa redistribuição macroscópica.
* **Potenciais de Poço de Energia Local:** Preferência de difusão por elementos do grupo 5 (V, Nb, Ta).
* **Comparação de Complexidade:** MoNbTa (Média entropia) vs. MoNbTaVW (Alta entropia) vs. Ta (Referência).

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
* **`affect 28D` / `metaestabilidade`:** A diversidade química atua como um mecanismo de "atrito estrutural", onde a complexidade do sistema impede a transição de estado (difusão de longo alcance), mantendo o sistema em um estado de metaestabilidade funcional (o hélio está "preso" em trajetórias tortuosas, mas ativo localmente).
* **`homeostase (host != gpu_state)`:** O "host" (a rede da liga) impõe restrições espaciais que impedem que o "agente" (He) atinja o equilíbrio global rapidamente, criando uma homeostase de danos onde a degradação é contida localmente.
* **`kernel.self_review`:** O modelo de "barreira média" é o erro de processamento; o `kernel` deve analisar a **trajetória detalhada** (o caminho percorrido) e não apenas o custo energético médio para prever o comportamento sistêmico em ambientes de alta entropia/complexidade.
