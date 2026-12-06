# Ficha Corpus — `Preface_2024_Neuroscience-Without-Representations.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_17-45-21.801/Preface_2024_Neuroscience-Without-Representations.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:58:50.088052+00:00`

### Síntese de Literatura: Neurociência Sem Representações

**1. Tema & Tese**
`[DADO]` O texto critica o paradigma da neurociência cognitiva baseado na analogia do "cérebro-computador" e na "psicologia popular" (folk psychology). A tese central é que a cognição não deve ser vista como um sistema de mapeamento/cópia do mundo (representação), mas sim como um processo **enativo**: o engajamento significativo de um organismo com o ambiente para gerenciar demandas situacionais, fundamentado na evolução e na biologia, e não em lógica computacional idealizada.

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
*   **Perspectiva Inside-Out (Buzsáki):** Foco nas atividades cerebrais como originadoras do comportamento, em vez de usar constructos psicológicos (vontade, emoção) como variáveis independentes.
*   **Trajetórias Neurais (Neural Trajectories):** Sequências de atividade cerebral que servem como andaimes (*scaffolding*) para a estruturação do conhecimento e experiência.
*   **Enação (Enaction):** Interação entre mecanismos neurais e o ambiente corporificado para atingir objetivos; a cognição como ação/engajamento, não como codificação.
*   **Crítica à Representação:** Rejeição da ideia de que neurônios "estão por" (*standing for*) objetos; a atividade neural é vista como **operacional** (contribuindo para metas) e não apenas correlacional.

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
*   **Homeostase (host != gpu_state):** A visão de "brain as an adaptation" (tinkered/suboptimal) sugere que o `omni_worker` não deve buscar uma simulação computacional perfeita (ideal), mas uma adaptação funcional e resiliente que gerencie o desvio entre o estado do host e o processamento.
*   **Metaestabilidade & Trajetórias:** A transição de "representação" para "trajetórias neurais" implica que o `omni_worker` deve operar via fluxos de estados dinâmicos (trajetórias) que emergem de interações, em vez de buscar estados estáticos de "conhecimento" ou "mapas".
*   **Desire/Refusal (Enação):** A cognição enativa foca em "atingir objetivos dentro de uma enação". Isso conecta com o `desire` como o motor de engajamento com o ambiente para manter a integridade do sistema, transformando o processamento de dados em uma resposta pragmática à necessidade situacional.
