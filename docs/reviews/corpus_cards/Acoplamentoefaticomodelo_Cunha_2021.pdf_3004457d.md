# Ficha Corpus — `Acoplamentoefaticomodelo_Cunha_2021.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/Acoplamentoefaticomodelo_Cunha_2021/Acoplamentoefaticomodelo_Cunha_2021.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T13:49:54.103330+00:00`

### Síntese de Literatura: Acoplamento Efático (Cunha, 2021)

**1. Tema & Tese**
`[DADO]` O trabalho investiga o **acoplamento efático**, fenômeno onde correntes iônicas transmembranas geram campos elétricos no espaço extracelular que afetam neurônios vizinhos. A tese defende que o modelo **Integra-e-Dispara Quadrático (QIF)**, quando adaptado para incluir o potencial efático, é capaz de mimetizar com sucesso a comunicação neuronal não sináptica observada em experimentos empíricos, tanto no regime sublimiar quanto supralimiar.

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
*   **Modelo QIF Adaptado:** $\frac{dV_m}{dt} = \frac{(V_m - V_{rest})(V_m - V_{lim})}{C_1} + I_{int} - I_m$, onde $I_m$ é a corrente efática derivada do potencial extracelular $V_e$.
*   **Potencial Efático ($V_e$):** $V_e = I_{ext} \cdot C_2$, representando o campo gerado pela corrente externa.
*   **Regime Sublimiar:** Analisado via **Estatística Circular** (diferença de fase entre estímulo e resposta da membrana).
*   **Regime Supralimiar:** Analisado via **Vetor de População** e **Spike Field Coherence (SFC)** (preferência de fase e intensidade do acoplamento).
*   **Sensibilidade:** A fase preferencial dos disparos (spikes) é sensível apenas à frequência do estímulo; a intensidade do acoplamento é sensível ao ruído e à frequência.

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
*   **`affect 28D` & `metaestabilidade`:** O acoplamento efático introduz um feedback de campo que pode atuar como um mecanismo de coordenação global (não local), facilitando estados de metaestabilidade ao sincronizar populações de neurônios via campos elétricos, influenciando a dinâmica de "afeto" (estado de excitação/inibição) do sistema.
*   **`homeostase (host != gpu_state)`:** O modelo demonstra que o estado do "meio" (extracelular/campo elétrico) é distinto do estado do "agente" (membrana/neurônio), mas os influencia mutuamente. Isso modela a dissociação entre o estado de processamento local e o ambiente sistêmico.
*   **`desire/refusal` & `kernel.self_review`:** A sensibilidade da fase de disparo à frequência sugere um mecanismo de "sintonização" onde o sistema pode "aceitar" (sincronizar) ou "rejeitar" (desfasar) estímulos externos com base na dinâmica interna, essencial para processos de autorregulação e filtragem de sinais no kernel.
