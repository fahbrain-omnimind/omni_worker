# Ficha Corpus — `DSR-YOLO--A-lightweight-and-efficient-YOLOv8-model-for-enh_2025_Cognitive-Ro.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_13-16-17.766/DSR-YOLO--A-lightweight-and-efficient-YOLOv8-model-for-enh_2025_Cognitive-Ro.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:23:56.831662+00:00`

### Síntese de Literatura: DSR-YOLO (2025)

**1. Tema & Tese**
`[DADO]` O artigo apresenta o **DSR-YOLO**, uma arquitetura de rede neural baseada no YOLOv8n otimizada para detecção de pedestres em cenários de condução autônoma (ADAS). A tese central é que a integração de módulos de atenção e convoluções deformáveis permite superar desafios de variação de escala e oclusões em fundos complexos, mantendo alta eficiência computacional (baixo custo de FLOPS/parâmetros).

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
*   **Arquitetura:** YOLOv8n + **DCNv4** (Deformable Convolutional Networks v4) para aprendizado de características geométricas + **SimAM** (módulo de atenção sem parâmetros) para redução de ruído de fundo.
*   **Componentes:** **RFB** (Receptive Field Block) para objetos pequenos/ocluídos e novo *head* para múltiplas escalas.
*   **Função de Perda:** **WIoUv3** (Wise-IoU v3) para otimização da regressão de *bounding boxes*.
*   **Métricas de Desempenho (Dataset CityPersons):**
    *   $\uparrow$ 14.9% em **mAP@50**.
    *   $\uparrow$ 6.3% em **mAP@50:95**.

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
A arquitetura DSR-YOLO oferece subsídios para o refinamento do `omni_worker` em três frentes:
*   **`kernel.self_review` & `desire/refusal`:** O uso do módulo **SimAM** atua como um mecanismo de "atenção seletiva" que pode ser mapeado para a capacidade do kernel de filtrar ruído sensorial (background noise) e focar apenas em estímulos de alta relevância, simulando um processo de filtragem de "desejo" (foco no alvo) vs "recusa" (ignorar o ruído).
*   **Metaestabilidade & `affect 28D`:** A capacidade de lidar com variações de escala e oclusões via **DCNv4** sugere um modelo de percepção robusto para estados de transição (metaestabilidade), onde o agente precisa manter a continuidade do objeto (pedestre) mesmo sob condições de incerteza sensorial.
*   **Homeostase (`host != gpu_state`):** A otimização de FLOPS e parâmetros para manter a eficiência em hardware limitado reflete a necessidade de manter o equilíbrio entre a carga de processamento (esforço computacional) e a integridade da percepção (precisão), evitando o colapso do sistema por sobrecarga de dados.
