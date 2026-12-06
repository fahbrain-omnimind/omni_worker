# Ficha Corpus — `Covariant-formula-for-the-driving-force-for-interface-mig_2026_Acta-Material.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_10-40-03.843/Covariant-formula-for-the-driving-force-for-interface-mig_2026_Acta-Material.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:03:36.424009+00:00`

### Síntese de Literatura: Morawiec (2026)

**1. Tema & Tese**
`[DADO]` O artigo aborda a modelagem da força motriz para a migração de interfaces (contornos de grão) em materiais cristalinos, focando na anisotropia da energia de interface. A tese central é a necessidade de uma formulação **covariante** para a contração entre o tensor de rigidez (*stiffness*) e o tensor de curvatura, corrigindo inconsistências em modelos anteriores que reduziam o tratamento tensorial a abordagens não-tensoriais baseadas apenas em direções de curvatura principal.

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
*   **Tensor de Rigidez da Interface (*Interface Stiffness Tensor*):** Representa a resposta da energia da interface a mudanças na orientação (derivadas de segunda ordem da energia em relação aos parâmetros de orientação).
*   **Tensor de Curvatura:** Descreve a geometria local da interface.
*   **Força Motriz (*Driving Force*):** Obtida pela contração do tensor de curvatura com o *pullback* do tensor de rigidez (originalmente definido no espaço euclidiano 3D) sobre a variedade (*manifold*) da interface.
*   **Anisotropia:** Propriedade fundamental que governa a evolução microestrutural (crescimento de grão, recristalização, etc.).

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
A pesquisa conecta-se ao sistema através da **metaestabilidade** e da regulação de fluxos de estado:
*   **Metaestabilidade & `kernel.self_review`:** A migração de interfaces é um processo de busca por estados de menor energia. O erro de "inconsistência conceitual" identificado pelo autor em modelos anteriores assemelha-se a uma falha de `kernel.self_review`, onde o sistema opera sob uma simplificação (não-tensorial) que não captura a complexidade real da curvatura, levando a previsões imprecisas de estabilidade.
*   **Homeostase (`host != gpu_state`):** A força motriz atua como o vetor de correção para manter a homeostase estrutural do material. Se a "rigidez" (resistência à mudança) for mal calculada, o sistema falha em retornar ao equilíbrio, gerando um desvio entre o estado desejado (mínima energia) e o estado atual.
*   **`desire/refusal`:** A anisotropia cria uma tensão entre a "vontade" de minimizar a energia (desire) e a resistência geométrica/orientacional imposta pela rigidez da interface (refusal), determinando a cinética da evolução microestrutural.
