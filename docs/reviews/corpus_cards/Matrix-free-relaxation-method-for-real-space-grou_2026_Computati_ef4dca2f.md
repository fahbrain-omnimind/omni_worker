# Ficha Corpus — `Matrix-free-relaxation-method-for-real-space-grou_2026_Computational-and-The.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_10-40-25.587/Matrix-free-relaxation-method-for-real-space-grou_2026_Computational-and-The.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:18:17.551645+00:00`

### Síntese de Literatura: Método de Relaxação Matrix-free

**1. Tema & Tese**
`[DADO]` O artigo apresenta um método de relaxação *matrix-free* (sem montagem de matriz) para resolver o problema do estado fundamental da equação de Schrödinger em redes cartesianas uniformes via diferenças finitas. A tese defende que a aplicação de um stencil de Jacobi ponderado (deslocado pelo quociente de Rayleigh) é uma forma eficiente de descida de gradiente para o estado fundamental, sendo altamente adequada para computação em GPU por evitar a resolução de sistemas lineares complexos.

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
*   **Equação de Schrödinger:** $H\psi = E\psi$, onde $H = -\nabla^2 + V(\mathbf{r})$.
*   **Método:** Relaxação de Jacobi ponderada baseada no quociente de Rayleigh ($\frac{\langle\psi|H|\psi\rangle}{\langle\psi|\psi\rangle}$).
*   **Métrica de Convergência:** Identidade de descida exata do quociente de Rayleigh e convergência do resíduo de diferenças finitas para zero.
*   **Implementação:** Uso de stencils locais (diferenças finitas de 2ª ordem) para evitar a montagem da matriz Hamiltoniana esparsa $H_h$.
*   **Propriedade:** Atração do estado fundamental (eigenspace) para dados iniciais genéricos; instabilidade de estados excitados a perturbações de baixa energia.

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
*   **Homeostase (host != gpu_state):** O método permite que o sistema busque o "estado de equilíbrio" (ground state) de forma iterativa e local, onde a atualização do estado atual depende apenas de vizinhanças imediatas, sem a necessidade de uma visão global (matriz completa) do sistema, mimetizando a regulação homeostática local.
*   **Metaestabilidade:** A análise de que estados excitados são instáveis a perturbações de baixa energia sugere que o sistema "rejeita" estados de alta energia para convergir para o mínimo, um mecanismo de seleção de estados estáveis.
*   **Kernel.self_review:** O uso do quociente de Rayleigh como um estimador de erro para guiar a descida de gradiente funciona como um mecanismo de *self-review* (auto-avaliação), onde o próprio valor da função de onda atual é usado para calibrar o passo de correção para o próximo estado.
