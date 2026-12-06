# Ficha Corpus — `Simultaneous-control-of-phase-stability-and-crystallographic-tex_2026_Acta-M.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_10-40-03.843/Simultaneous-control-of-phase-stability-and-crystallographic-tex_2026_Acta-M.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:05:37.047848+00:00`

### Síntese de Literatura: Controle de Estabilidade de Fase e Textura

**1. Tema & Tese**
`[DADO]` O estudo aborda o controle simultâneo da estabilidade de fase e da textura cristalográfica em ligas de titânio do tipo $\beta$ (Ti–Cr–Al) via manufatura aditiva por *Laser Powder Bed Fusion* (LPBF) com ligação *in situ*. A tese central é que o processo de LPBF permite um "co-design" entre a composição química (ajustada via mistura de pós elementares) e a microestrutura (orientação cristalográfica via estratégia de varredura), permitindo a criação de materiais com baixo módulo de Young e propriedades mecânicas anisotrópicas para implantes biomédicos.

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
*   **Métricas de Desempenho:** Módulo de Young ($\sim 60$ GPa na orientação $\langle 100 \rangle$); Resistência ao escoamento ($800\text{--}1000$ MPa).
*   **Fases Metaestáveis:** Matriz $\beta$ (desejada); Fases secundárias $\omega$ (indesejadas/rígidas) e $\alpha/\alpha'$.
*   **Variáveis de Controle:** Estratégia de varredura (*scanning strategy*); Profundidade do *melt pool*; Tensões residuais de tração ($353$ MPa).
*   **Texturas Programadas:** Orientações $\langle 100 \rangle$, $\langle 110 \rangle$ ou $\langle 111 \rangle$ em relação à direção de construção (BD).
*   **Mecanismo de Estabilidade:** O Al suprime a formação da fase $\omega$, estabilizando a matriz $\beta$.

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
*   **Metaestabilidade & Homeostase:** O sistema demonstra como a introdução de um elemento (Al) atua como um regulador de homeostase, impedindo a transição para um estado de alta energia/rigidez (fase $\omega$) e mantendo o sistema no estado funcional desejado ($\beta$).
*   **`kernel.self_review` (Feedback de Processo):** A relação entre a história termo-mecânica do LPBF e a formação de fases inesperadas (como a $\omega$ em Ti-12Cr) exemplifica a necessidade de um mecanismo de revisão onde o "histórico de execução" altera o estado final do sistema, exigindo ajuste de parâmetros para evitar o "embrutecimento" (perda de flexibilidade/elasticidade).
*   **`affect 28D` (Anisotropia Direcionada):** A capacidade de programar a textura ($\langle 100 \rangle$ vs $\langle 111 \rangle$) correlaciona-se com a manipulação de vetores de resposta específicos, permitindo que o sistema responda de forma distinta dependendo da direção do estímulo/carga.
