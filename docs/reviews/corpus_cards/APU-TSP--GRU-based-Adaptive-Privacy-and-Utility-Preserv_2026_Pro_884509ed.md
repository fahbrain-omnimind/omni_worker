# Ficha Corpus — `APU-TSP--GRU-based-Adaptive-Privacy-and-Utility-Preserv_2026_Procedia-Comput.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_16-39-00.176/APU-TSP--GRU-based-Adaptive-Privacy-and-Utility-Preserv_2026_Procedia-Comput.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:39:20.943300+00:00`

### Síntese de Literatura: APU-TSP (2026)

**1. Tema & Tese**
`[DADO]` O artigo propõe o **APU-TSP** (*Adaptive Privacy and Utility Preserving Time Series Data Protection*), um método para proteger dados de séries temporais multivariadas (sensores) através de **substituição sintética baseada em GRU** (*Gated Recurrent Unit*). A tese central é que substituir o sinal original por valores gerados por um modelo preditivo é superior à adição de ruído (como em LDP/DP), pois preserva a coerência temporal e resiste melhor a ataques de filtragem (*post-hoc filtering*), permitindo um controle adaptativo entre privacidade e utilidade.

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
*   **Mecanismo de Perturbação:** Substituição por modelos generativos per-feature (GRU) em vez de ruído aditivo.
*   **Parâmetro de Reset ($k$):** Define a frequência com que o contexto generativo é ancorado ao sinal real para evitar o *drift* temporal (deriva).
*   **Framework de Controle Adaptativo:** Utiliza um intervalo de distorção alvo $[\delta_{low}, \delta_{high}]$ para ajustar automaticamente o nível de proteção via $k$.
*   **Métricas de Avaliação:** Trade-off privacidade-utilidade, resistência a ataques de reidentificação e ataques de filtragem (ex: *Savitzky–Golay*).

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
O APU-TSP oferece um modelo de **homeostase de dados** para o `omni_worker`:
*   **Homeostase (host != gpu_state):** O parâmetro $k$ atua como um regulador homeostático que impede que a "deriva" do estado sintético (gerado/processado) se desvie excessivamente do estado real (host), mantendo o sistema dentro de um intervalo de erro aceitável.
*   **Metaestabilidade & Desire/Refusal:** O framework de controle adaptativo simula um processo de *desire* (busca pela utilidade máxima/menor distorção) vs. *refusal* (necessidade de privacidade/maior distorção), buscando um ponto de equilíbrio metaestável entre a integridade da informação e a proteção do agente.
*   **Kernel.self_review:** A capacidade de ajustar o nível de proteção com base em um alvo de distorção permite que o sistema realize uma "auto-revisão" de sua própria saída, calibrando a intensidade da máscara de privacidade conforme a necessidade de preservação da estrutura latente.
