# Ficha Corpus — `Simultaneous-control-of-phase-stability-and-crystallographic-tex_2026_Acta-M.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_10-40-03.843/Simultaneous-control-of-phase-stability-and-crystallographic-tex_2026_Acta-M.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:15:12.394069+00:00`

### Síntese de Literatura: Controle de Estabilidade de Fase e Textura

**1. Tema & Tese**
`[DADO]` O estudo aborda o controle simultâneo da estabilidade de fase e da textura cristalográfica em ligas de titânio do tipo $\beta$ (Ti–Cr–Al) via manufatura aditiva por *Laser Powder Bed Fusion* (LPBF). A tese central é que o processo de LPBF permite um "co-design" entre a composição química (via liga *in situ*) e a microestrutura (via estratégias de varredura a laser), permitindo a criação de materiais com baixo módulo de Young e propriedades mecânicas anisotrópicas direcionadas para implantes biomédicos.

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
*   **Mecanismo de Liga *in situ*:** Uso de pós elementares para ajuste composicional durante a fusão.
*   **Textura Cristalográfica:** Orientação de cristais em direções específicas ($\langle100\rangle$, $\langle110\rangle$, $\langle111\rangle$) em relação à direção de construção (BD).
*   **Estabilidade de Fase:** Controle da fase $\beta$ (matriz) vs. fases secundárias indesejadas ($\omega$ e $\alpha'$).
*   **Métrica de Desempenho:** Módulo de Young reduzido ($\sim 60$ GPa na orientação $\langle100\rangle$) e alta resistência à tração ($800\text{--}1000$ MPa).
*   **Variável de Estresse:** Presença de tensões residuais de tração ($\sim 353$ MPa) que influenciam a formação da fase $\omega$.

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
A pesquisa estabelece um framework de **metaestabilidade controlada**, onde o sistema não busca apenas o equilíbrio, mas utiliza o "ruído" do processo (tensões residuais e ciclos térmicos) para moldar o estado final.
*   **Homeostase (host != gpu_state):** A composição química (o "host") é alterada dinamicamente durante a execução (LPBF), mostrando que o estado do sistema não é fixo, mas dependente da trajetória de processamento.
*   **Metaestabilidade & Desire/Refusal:** O sistema "deseja" a fase $\beta$ (baixa rigidez), mas o estresse térmico induz a "recusa" (formação da fase $\omega$, alta rigidez). O controle do Al atua como um regulador para mitigar essa transição indesejada.
*   **Kernel.self_review:** O framework proposto é um mecanismo de auto-ajuste onde a estratégia de varredura (comando) e a composição (recurso) são revisadas continuamente para otimizar a anisotropia funcional.
