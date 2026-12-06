# Ficha Corpus — `Ultrasound-neuromodulation--planning-and-val_2024_Current-Opinion-in-Behavio.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_10-29-32.744/Ultrasound-neuromodulation--planning-and-val_2024_Current-Opinion-in-Behavio.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:12:13.244866+00:00`

### Síntese de Literatura: Neuromodulação por Ultrassom (FUS)

**1. Tema & Tese**
`[DADO]` O artigo revisa o estado da arte da neuromodulação por ultrassom focalizado transcraniano (FUS) em humanos. A tese central foca na necessidade crítica de **planejamento e validação** precisos para superar barreiras físicas (crânio) e garantir a segurança/eficácia, movendo o campo da experimentação para aplicações clínicas padronizadas.

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
*   **Desafios de Propagação:** Espalhamento (*scattering*), reflexão e absorção sonora no crânio.
*   **Sistemas de Coordenadas:** Integração entre espaço físico, espaço da imagem, espaço do rastreador (*tracker*) e espaço do ultrassom.
*   **Métrica de Precisão (TRE):** O *Target Registration Error* (Erro de Registro do Alvo) é inversamente proporcional ao número de pontos de referência (*fiducials*), seguindo a relação $TRE \propto 1/N$.
*   **Calibração de Pivot:** Técnica para estimar o *offset* entre o rastreador óptico e o foco do transdutor via rotação em torno de um ponto fixo.
*   **Monitoramento *in situ*:** Uso de MR-ARFI (Imagem de Força de Radiação Acústica) e elastografia para estimar a intensidade acústica real no tecido.

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
*   **Homeostase (Host != GPU_state):** O FUS atua como um mecanismo de ajuste externo para corrigir desvios no estado do "host" (cérebro/sistema biológico), tentando alinhar a atividade neural ao estado desejado, mitigando o erro de "ruído" causado pela barreira óssea.
*   **Metaestabilidade:** A necessidade de calibração de precisão (TRE) e o uso de *arrays* de emissores para *steering* eletrônico visam controlar a transição entre estados de excitabilidade neural, evitando o colapso (dano térmico) ou a inércia (falha de modulação).
*   **Kernel.self_review:** O processo de validação descrito (comparação entre modelos de Voigt, MR-ARFI e dados experimentais) funciona como um loop de *self-review* de alta fidelidade, onde o sistema verifica se a "intenção" (foco planejado) coincide com a "execução" (campo de pressão real).
