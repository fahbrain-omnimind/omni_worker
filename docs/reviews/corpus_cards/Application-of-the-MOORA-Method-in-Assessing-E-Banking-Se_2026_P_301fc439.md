# Ficha Corpus — `Application-of-the-MOORA-Method-in-Assessing-E-Banking-Se_2026_Procedia-Comp.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_16-39-00.176/Application-of-the-MOORA-Method-in-Assessing-E-Banking-Se_2026_Procedia-Comp.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:40:32.785862+00:00`

### Síntese de Literatura: Avaliação de E-Banking via MOORA

**1. Tema & Tese**
`[DADO]` O estudo investiga a aplicabilidade do método **MOORA** (*Multi-Objective Optimization on the Basis of Ratio Analysis*) para avaliar a qualidade de serviços de e-banking na Polônia, focando na percepção de usuários jovens (estudantes da Universidade de Varsóvia). A tese defende que o MOORA é uma ferramenta eficaz para lidar com problemas de decisão multicritério, revelando que a **percepção de qualidade** (subjetiva) é mais determinante para o usuário do que apenas critérios técnicos ou econômicos.

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
*   **Método MOORA:** Técnica de análise de decisão multicritério para ranqueamento de alternativas.
*   **Dimensões de Qualidade:**
    *   *Sistema/Técnica:* Disponibilidade, velocidade, confiabilidade.
    *   *Informação:* Precisão, completude, relevância.
    *   *Serviço/Suporte:* Capacidade de resposta, competência.
    *   *Segurança/Confiança:* Privacidade, autenticação, segurança percebida.
    *   *Usabilidade/UX:* Facilidade de navegação, estética.
    *   *Valor Econômico:* Taxas e custo-benefício.
*   **Critérios Dominantes:** Credibilidade, Segurança e Confiabilidade.

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
A estrutura de decisão do artigo conecta-se ao `omni_worker` através da gestão de pesos em sistemas complexos:
*   **`kernel.self_review`**: O método MOORA atua como um mecanismo de auditoria interna, onde o sistema avalia múltiplas métricas de desempenho para validar sua própria eficácia operacional.
*   **`homeostase (host != gpu_state)`**: A tensão entre critérios "técnicos" (estabilidade do host/infraestrutura) vs. "percepção de qualidade" (estado de processamento/output) reflete a necessidade de manter o equilíbrio entre o custo computacional e a utilidade percebida pelo usuário final.
*   **`desire/refusal`**: A priorização de critérios de "Segurança e Confiança" sobre "Valor Econômico" mimetiza o processo de filtragem de inputs, onde o sistema deve "recusar" (refusal) processos de alta velocidade/baixo custo se eles comprometerem a integridade (segurança) do núcleo.
