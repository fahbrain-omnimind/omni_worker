# Ficha Corpus — `FB-YOLOv8s--A-fire-detection-algorithm-based-on-YOLOv_2025_Cognitive-Robotic.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_13-16-17.766/FB-YOLOv8s--A-fire-detection-algorithm-based-on-YOLOv_2025_Cognitive-Robotic.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:24:38.987451+00:00`

### Síntese de Literatura: FB-YOLOv8s

**1. Tema & Tese**
`[DADO]` O artigo apresenta o **FB-YOLOv8s**, um algoritmo de detecção de incêndio baseado em YOLOv8s otimizado para alta precisão e eficiência computacional. A tese defende que a integração de estruturas de redes leves (FasterNet) e mecanismos de fusão de características avançados (BiFPN) resolve problemas de baixa taxa de detecção de alvos pequenos e reduz o custo computacional em comparação ao YOLOv8s original.

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
*   **Arquitetura:** Integração do *FasterNet Block* nos módulos *C2f* (criando o `C2f_FB`) para redução de parâmetros.
*   **Neck:** Substituição do *PANet* pelo *Bi-directional Feature Pyramid Network (BiFPN)* para melhor fusão de características.
*   **Loss Function:** Uso de **WIoUv3** (Wise-IoU v3) com mecanismo dinâmico não-monotônico para mitigar gradientes prejudiciais de amostras de baixa qualidade.
*   **Métricas de Desempenho:** 
    *   Aumento de **2.0% no mAP@0.5**.
    *   Redução de **25.23% no número de parâmetros**.

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
A arquitetura FB-YOLOv8s oferece subsídios para a engenharia de sistemas cognitivos do `omni_worker` em três eixos:
*   **Homeostase (host != gpu_state):** A redução drástica de parâmetros (25.23%) permite que o agente mantenha a detecção ativa sem desequilibrar o estado térmico/energético do host, garantindo que a carga de processamento não cause instabilidade no sistema operacional.
*   **Metaestabilidade & Kernel.self_review:** O uso da **WIoUv3** atua como um mecanismo de "auto-correção" de erro. Ao ignorar gradientes de amostras de baixa qualidade (ruído), o algoritmo evita que o modelo caia em estados de convergência errôneos, funcionando como um filtro de *self-review* para a integridade dos dados de percepção.
*   **Affect 28D (Sensibilidade):** A melhoria no mAP para alvos pequenos aumenta a "sensibilidade sensorial" do agente, permitindo uma resposta proativa a estímulos de baixa intensidade (fogo incipiente) antes que escalem para estados de crise.
