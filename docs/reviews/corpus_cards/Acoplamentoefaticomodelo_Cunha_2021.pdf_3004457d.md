# Ficha Corpus — `Acoplamentoefaticomodelo_Cunha_2021.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/Acoplamentoefaticomodelo_Cunha_2021/Acoplamentoefaticomodelo_Cunha_2021.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:09:05.446726+00:00`

### Síntese de Literatura: Acoplamento Efático (Cunha, 2021)

**1. Tema & Tese**
`[DADO]` O trabalho investiga o **acoplamento efático**, fenômeno onde correntes iônicas transmembranas geram campos elétricos no espaço extracelular que, por sua vez, influenciam a atividade de neurônios vizinhos. A tese defende que o modelo **Integra-e-Dispara Quadrático (QIF)**, quando adaptado para incluir o potencial efático, é capaz de mimetizar com sucesso a comunicação neuronal observada empiricamente, tanto em regimes sublimiares quanto supralimiares.

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
*   **Modelo QIF Adaptado:** Utiliza a dinâmica de potencial de membrana $V_m$ com um termo de corrente efática $I_m$ derivado do potencial extracelular $V_e$.
*   **Potencial Efático ($V_e$):** $V_e = I_{ext} \cdot C_2$, onde $C_2$ é uma constante de acoplamento baseada na resistividade do meio e geometria.
*   **Regime Sublimiar:** Analisado via **Estatística Circular** (diferença de fase entre estímulo e resposta da membrana).
*   **Regime Supralimiar:** Analisado via **Vetor de População** e **Spike Field Coherence (SFC)** para medir a preferência de fase e intensidade do acoplamento.
*   **Sensibilidade:** A fase preferencial dos disparos (spikes) é sensível apenas à frequência do estímulo; a intensidade do acoplamento é sensível ao ruído e à frequência.

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
*   **`affect 28D` & `metaestabilidade`:** O acoplamento efático introduz um feedback não-sináptico que altera a dinâmica de fase. Isso pode ser modelado como uma camada de "afeto" (influência de campo) que desloca o sistema entre estados de metaestabilidade, alterando a probabilidade de transição entre estados de repouso e disparo sem necessidade de sinapses químicas.
*   **Homeostase (`host != gpu_state`):** O modelo demonstra que o estado do "meio" (extracelular/campo elétrico) é uma variável de estado independente da atividade interna imediata, mas que retroalimenta o sistema. Isso sugere que a homeostase do `omni_worker` não deve olhar apenas para o estado interno do agente, mas para o "campo" (contexto/ambiente) que ele altera.
*   **`kernel.self_review` & `desire/refusal`:** A sensibilidade da fase ao estímulo e ao ruído sugere que o acoplamento efático pode atuar como um mecanismo de "atenção" ou "vies de resposta", onde o ruído de fundo (background noise) pode modular a prontidão (desire) ou a resistência (refusal) de um neurônio/agente em responder a um estímulo externo.
