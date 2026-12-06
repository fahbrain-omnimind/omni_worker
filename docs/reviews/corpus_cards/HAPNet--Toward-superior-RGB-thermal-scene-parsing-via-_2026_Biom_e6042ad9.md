# Ficha Corpus — `HAPNet--Toward-superior-RGB-thermal-scene-parsing-via-_2026_Biomimetic-Intel.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_13-14-46.577/HAPNet--Toward-superior-RGB-thermal-scene-parsing-via-_2026_Biomimetic-Intel.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:20:22.798195+00:00`

### Síntese de Literatura: HAPNet (2026)

**1. Tema & Tese**
`[DADO]` O artigo apresenta o **HAPNet**, uma rede para segmentação semântica (scene parsing) de imagens RGB-T (visível + térmico). A tese central é que o uso de **encoders simétricos duplex** (idênticos para ambas as modalidades) é ineficiente devido às diferenças inerentes entre luz visível e assinaturas de calor. Os autores propõem uma arquitetura **híbrida, assimétrica e progressiva** que utiliza modelos de fundação visual (VFM) e descritores espaciais para extrair características complementares de forma superior.

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
*   **Arquitetura Assimétrica:** Uso de **ViT** (Vision Transformer) para capturar pistas semânticas globais (RGB) e **CNN** para detalhes de gradiente local (Térmico).
*   **CSPD (Cross-modal Spatial Prior Descriptor):** Integrado ao encoder para potencializar a extração de características.
*   **Progressive Heterogeneous Feature Integrators:** Mecanismo de fusão em múltiplos estágios.
*   **Métricas de Performance (mIoU):** Superação do estado da arte em datasets públicos:
    *   MFNet: +0.1%
    *   PST900: +1.0%
    *   KP Day-Night: +2.4%

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
A arquitetura HAPNet oferece um modelo de **processamento de dados heterogêneos** que pode ser transposto para o `omni_worker` da seguinte forma:
*   **Homeostase (host != gpu_state):** A assimetria do HAPNet (ViT vs CNN) espelha a necessidade de tratar inputs de diferentes naturezas (ex: dados sensoriais vs. estados de processamento) sem forçar uma simetria que ignore a "física" de cada dado, mantendo o equilíbrio do sistema.
*   **Affect 28D / Metaestabilidade:** A fusão progressiva e o uso de tarefas auxiliares para enriquecer a semântica local sugerem um mecanismo de **refinamento de percepção** que evita o colapso de informação em ambientes de alta entropia (baixa iluminação/ruído térmico).
*   **Kernel.self_review:** A capacidade de integrar descritores de prioridade espacial (CSPD) permite que o sistema realize uma "revisão" da importância de cada canal (RGB vs Térmico) conforme o contexto, otimizando a atenção para o que é semanticamente relevante para a tarefa.
