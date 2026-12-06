# Ficha Corpus — `Acoplamentoefaticomodelo_Cunha_2021.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/Acoplamentoefaticomodelo_Cunha_2021/Acoplamentoefaticomodelo_Cunha_2021.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T13:59:06.177364+00:00`

### Síntese de Literatura: Acoplamento Efático (Cunha, 2021)

**1. Tema & Tese**
`[DADO]` O trabalho investiga a **comunicação efática**, fenômeno onde correntes iônicas transmembranas geram campos elétricos no espaço extracelular que afetam neurônios vizinhos. A tese defende que o modelo **Integra-e-Dispara Quadrático (QIF)**, quando adaptado para incluir o acoplamento efático, é capaz de mimetizar com sucesso o comportamento neuronal observado empiricamente, tanto em regimes sublimiares quanto supraliares.

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
*   **Modelo QIF Adaptado:** Utiliza uma equação diferencial discreta para o potencial de membrana $V_m$, onde o termo de corrente efática $I_m$ é derivado do potencial extracelular $V_e$.
*   **Potencial Efático ($V_e$):** $V_e = I_{ext} \cdot C_2$, onde $C_2$ é uma constante baseada na resistividade do meio e geometria.
*   **Regime Sublimiar:** Analisado via **Estatística Circular** (diferença de fase entre estímulo e resposta).
*   **Regime Supralimiar:** Analisado via **Vetor de População** e **Spike Field Coherence (SFC)** (preferência de fase e intensidade do acoplamento).
*   **Sensibilidade:** A fase preferencial dos potenciais de ação é sensível apenas à frequência do estímulo; a intensidade do acoplamento é sensível ao ruído (SNR) e à frequência.

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
*   **`affect 28D` & `metaestabilidade`:** O acoplamento efático introduz um feedback não-sináptico que altera a dinâmica de fase. Isso pode ser usado para modelar como estados afetivos (modulações de ganho/ruído) alteram a **metaestabilidade** de redes, permitindo que o sistema transite entre estados de processamento sem necessidade de sinapses químicas diretas.
*   **Homeostase (`host != gpu_state`):** O campo elétrico extracelular atua como um "meio ambiente" (host) que carrega informações de estados de atividade de outros processos. Isso cria uma camada de regulação homeostática onde o estado do "hardware" (campo elétrico/extracelular) influencia o "software" (potencial de membrana) de forma global e não apenas local.
*   **`desire/refusal` & `kernel.self_review`:** O acoplamento efático pode ser interpretado como um mecanismo de **self-review** (auto-monitoramento): o output de um neurônio (spike) altera o campo que o próprio neurônio (ou seus vizinhos) "sente", criando um loop de retroalimentação que pode sustentar ou recusar (refusal) padrões de atividade, essencial para a regulação de estados de atenção ou desejo em modelos de agentes.
