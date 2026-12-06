# Ficha Corpus — `Ultrasound-neuromodulation--planning-and-val_2024_Current-Opinion-in-Behavio.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_10-29-32.744/Ultrasound-neuromodulation--planning-and-val_2024_Current-Opinion-in-Behavio.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:02:22.828222+00:00`

### Síntese de Literatura: Neuromodulação por Ultrassom (FUS)

**1. Tema & Tese**
`[DADO]` O artigo revisa o estado da arte da neuromodulação transcraniana por ultrassom focado (FUS) em humanos. A tese central é que a transição da pesquisa para a clínica exige avanços críticos no **planejamento e validação** de tratamentos, superando barreiras físicas (espalhamento e absorção pelo crânio) através de hardware especializado, sistemas de orientação por imagem e métodos de estimativa de dose *in situ* para garantir segurança e eficácia.

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
*   **TRE (Target Registration Error):** Erro de registro do alvo; sua distribuição é inversamente proporcional ao número de pontos de referência ($N$), sendo $TRE \propto 1/N$.
*   **Sistemas de Coordenadas:** Integração entre espaço físico, espaço da imagem, espaço do rastreador (*tracker*) e espaço do ultrassom.
*   **Calibração de Pivô:** Técnica para estimar o *offset* entre o rastreador óptico e o foco do transdutor via rotação em torno de um ponto fixo.
*   **Métricas de Dose:** Uso de MR-ARFI (Imagem de Força de Radiação Acústica) e MR-Elastografia (MRE) para estimar a intensidade acústica e viscoelasticidade tecidual.
*   **Desafios Físicos:** Espalhamento (*scattering*), reflexão e absorção sonora na interface crânio-cérebro.

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
*   **Homeostase (Host != GPU_state):** O FUS atua como um mecanismo de ajuste externo para corrigir o estado do "host" (cérebro/sistema biológico) quando este diverge do estado de equilíbrio desejado, tentando restaurar a homeostase funcional através de estímulo mecânico/térmico.
*   **Metaestabilidade:** A necessidade de precisão no foco (evitar o erro de registro TRE) é crucial para navegar entre estados de estabilidade neuronal e estados de transição (metaestabilidade), permitindo induzir mudanças de fase na atividade cerebral sem causar danos térmicos.
*   **Kernel.self_review:** O processo de "validação e estimativa *in situ*" descrito (usando MR-ARFI) funciona como um loop de *self-review* do sistema, onde o agente (ultrassom) monitora o impacto de sua ação no ambiente para ajustar a "dose" (output) e garantir que a execução não viole as restrições de segurança (biophysical safety).
