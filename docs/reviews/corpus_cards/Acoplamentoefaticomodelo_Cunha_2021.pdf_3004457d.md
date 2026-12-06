# Ficha Corpus — `Acoplamentoefaticomodelo_Cunha_2021.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/Acoplamentoefaticomodelo_Cunha_2021/Acoplamentoefaticomodelo_Cunha_2021.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T13:53:47.982974+00:00`

### Síntese de Literatura: Acoplamento Efático (Cunha, 2021)

**1. Tema & Tese**
`[DADO]` O trabalho investiga o **acoplamento efático**, fenômeno onde correntes iônicas transmembranas geram campos elétricos no espaço extracelular que afetam neurônios vizinhos. A tese defende que o modelo **Integra-e-Dispara Quadrático (QIF)**, quando adaptado para incluir o potencial efático, é capaz de mimetizar com sucesso a comunicação neuronal observada empiricamente, tanto em regimes sublimiares quanto supralimiares.

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
*   **Modelo QIF Adaptado:** Utiliza uma equação diferencial discreta para o potencial de membrana $V_m$, integrando uma corrente efática $I_m$ derivada do potencial extracelular $V_e$.
*   **Potencial Efático ($V_e$):** $V_e = I_{ext} \cdot C_2$, onde $C_2$ é uma constante de acoplamento baseada na resistividade do meio e geometria.
*   **Regime Sublimiar:** Analisado via **Estatística Circular** (diferença de fase entre estímulo e resposta).
*   **Regime Supralimiar:** Analisado via **Vetor de População** e **Spike Field Coherence (SFC)** para medir a intensidade do acoplamento e preferências de fase.
*   **Sensibilidade:** A fase preferencial dos disparos (spikes) é sensível apenas à frequência do estímulo; a intensidade do acoplamento é sensível ao ruído (SNR) e à frequência.

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
*   **`affect 28D` & `metaestabilidade`:** O acoplamento efático introduz um feedback não-sináptico que altera a dinâmica de fase. Isso pode ser modelado como uma camada de "afeto" (influência de campo) que desloca o sistema entre estados de metaestabilidade, alterando a probabilidade de transição entre estados de repouso e disparo sem necessidade de sinapses químicas.
*   **Homeostase (`host != gpu_state`):** O modelo demonstra que o estado do "meio" (extracelular/campo elétrico) é uma variável de estado independente do potencial interno, mas que retroalimenta o sistema. Isso permite modelar a homeostase como um equilíbrio entre o potencial de membrana (interno) e o campo efático (ambiente/host), onde o erro de sincronia pode ser visto como uma divergência entre o estado desejado e o estado do campo.
*   **`kernel.self_review`:** A sensibilidade da fase ao estímulo e a dependência do ruído sugerem que o sistema possui um mecanismo de "auto-ajuste" ou revisão de fase, onde o acoplamento efático atua como um regulador de sincronia global, essencial para a coerência de processamento em redes complexas.
