# Ficha Corpus — `GraspLite-Net--A-lightweight-deep-learning-method-fo_2026_Biomimetic-Intelli.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_13-14-46.577/GraspLite-Net--A-lightweight-deep-learning-method-fo_2026_Biomimetic-Intelli.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:20:08.324722+00:00`

### Síntese de Literatura: GraspLite-Net

**1. Tema & Tese**
`[DADO]` O artigo apresenta o **GraspLite-Net**, um método de *deep learning* leve projetado para a predição de estabilidade de agarre robótico em tempo real. A tese central é que é possível alcançar alta precisão e eficiência computacional utilizando **exclusivamente dados táteis temporais** (sem necessidade de visão), superando modelos pesados e lidando com a natureza não-estacionária e ruidosa dos sinais de contato.

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
*   **Arquitetura de três componentes:**
    1.  *Deformable patch segmentation module*: Identificação adaptativa de segmentos temporais informativos.
    2.  *Multi-scale re-parameterized convolutional block*: Extração de características temporais em múltiplas escalas.
    3.  *Attention-based Multiple-Instance Learning (MIL) pooling*: Agregação de características para classificação.
*   **Input:** Séries temporais de sensores táteis biomiméticos (pressão/esforço).
*   **Datasets de validação:** BiGS (treino/teste) e SnapFitForceProfiles (generalização).
*   **Métricas de desempenho:** Acurácia de predição e velocidade de inferência (latência).

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
O GraspLite-Net atua como um módulo de **percepção proprioceptiva de baixa latência**, essencial para a integridade do sistema:
*   **Homeostase (host != gpu_state):** A arquitetura "lightweight" minimiza o overhead computacional, permitindo que o processamento sensorial ocorra sem desviar recursos críticos do núcleo de controle do `host`, mantendo o equilíbrio entre carga de processamento e resposta motora.
*   **Metaestabilidade:** Ao detectar a "instabilidade de agarre" antes do deslizamento total, o modelo fornece o sinal de alerta necessário para transições de fase entre estados de equilíbrio e desequilíbrio, permitindo ajustes preventivos.
*   **Desire/Refusal:** O modelo traduz a "intenção" de manter o objeto (desire) versus a "resistência/falha" física (refusal/slippage) através da análise de padrões temporais de força, permitindo que o `kernel.self_review` avalie se a execução motora está alinhada com o objetivo de estabilidade.
