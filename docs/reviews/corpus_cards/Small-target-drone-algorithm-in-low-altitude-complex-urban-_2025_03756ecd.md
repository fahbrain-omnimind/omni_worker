# Ficha Corpus — `Small-target-drone-algorithm-in-low-altitude-complex-urban-_2025_Cognitive-R.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_13-16-17.766/Small-target-drone-algorithm-in-low-altitude-complex-urban-_2025_Cognitive-R.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:27:26.048906+00:00`

### Síntese de Literatura: ESMS-YOLOv7

**1. Tema & Tese**
`[DADO]` O artigo propõe o algoritmo **ESMS-YOLOv7** para a detecção de pequenos alvos de drones (UAVs) em cenários urbanos complexos de baixa altitude. A tese central é que modificações estruturais no modelo YOLOv7 original permitem superar as limitações de detecção de objetos diminutos, que sofrem com a perda de características e integração visual com fundos complexos (ruído de cenário).

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
*   **Arquitetura de Melhoria:** Integração de três módulos específicos:
    *   **ELAN-C:** Para extração de características.
    *   **SimSPPFCSPC-R:** Para processamento de pirâmide de características.
    *   **MP-CBAM:** Módulo de atenção para focar em alvos pequenos.
*   **Função de Perda:** Uso da **SIoU loss** (Shape-IoU) para aumentar a robustez na regressão de caixas delimitadoras.
*   **Validação:** Testado no *DUT Anti-UAV dataset*.
*   **Desafio Técnico:** Detecção de alvos com baixa resolução de pixels em relação à imagem total e alta suscetibilidade a desfoques de contorno.

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
*   **`kernel.self_review` & `metaestabilidade`:** O algoritmo atua como um mecanismo de "atenção seletiva" (via MP-CBAM). No `omni_worker`, isso se traduz na capacidade do kernel de realizar uma revisão de auto-foco, filtrando o ruído de dados periféricos para estabilizar a percepção de sinais de baixa magnitude (pequenos alvos) antes que eles se percam na entropia do ambiente.
*   **`affect 28D` & `homeostase`:** A detecção de alvos pequenos em ambientes complexos é análoga à manutenção da homeostase em sistemas de alta carga: o modelo precisa distinguir o "estímulo relevante" (UAV) do "ruído de fundo" (ambiente urbano) para evitar estados de erro (falsos positivos/negativos). O uso da SIoU loss busca a convergência estável (homeostase do erro) em vez de oscilações de regressão.
*   **`desire/refusal`:** O mecanismo de atenção (CBAM) opera como um filtro de *desire* (foco no que é relevante para a tarefa) e *refusal* (ignorar o que é redundante/background), otimizando o processamento de recursos computacionais.
