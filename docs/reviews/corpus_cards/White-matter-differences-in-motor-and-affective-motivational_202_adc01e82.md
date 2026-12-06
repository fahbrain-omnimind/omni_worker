# Ficha Corpus — `White-matter-differences-in-motor-and-affective-motivational_2026_Neurobiolo.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_17-38-00.731/White-matter-differences-in-motor-and-affective-motivational_2026_Neurobiolo.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:55:33.521181+00:00`

### Síntese de Literatura: Neurobiologia da Mutação R221W

**1. Tema & Tese**
`[DADO]` O estudo investiga as diferenças na substância branca de portadores heterozigotos da mutação R221W (gene do fator de crescimento nervoso), que causa insensibilidade congênita à dor (CIP). A tese central é que a indiferença à dor nesses indivíduos não decorre apenas da insensibilidade sensorial periférica, mas de uma **sub-reatividade motora** e isolamento estrutural de redes afetivo-motivacionais no cérebro.

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
*   **Fixel-based analysis (FBA):** Utilizado para avaliar integridade da substância branca (densidade de fibras e área de secção transversal).
*   **Teoria dos Grafos:** Métricas de conectividade de rede aplicadas a regiões de interesse (ROI).
    *   *Node degree* (grau do nó) e *Betweenness centrality* (centralidade de intermediação).
*   **Achados Estruturais:** Redução na densidade de fibras em tratos motores do tronco encefálico (corticospinal, pedúnculos cerebelares, cápsula externa) e isolamento estrutural do **Córtex Cingulado Anterior (ACC) Esquerdo**.
*   **Conectividade Compensatória:** Aumento da conectividade entre o Tálamo Direito e o ACC Direito.

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
*   **`affect 28D` & `desire/refusal`:** A mutação altera o "drive" motivacional. O isolamento do ACC (hub afetivo) sugere uma falha na conversão de um estímulo de erro/dor em uma resposta de "desejo de fuga" ou "recusa", descolando o input sensorial da resposta motivacional.
*   **`homeostase (host != gpu_state)`:** O sistema apresenta um descompasso entre o estado de entrada (input sensorial preservado) e o estado de processamento central (output motor/afetivo reduzido). A homeostase é comprometida porque o "host" (cérebro) não processa o erro (dor) como uma prioridade de correção.
*   **`metaestabilidade`:** A conectividade compensatória (Tálamo $\to$ ACC Direito) indica uma tentativa do sistema de manter a estabilidade funcional através de rotas alternativas, alterando a topologia da rede para evitar o colapso da resposta ao estímulo.
*   **`vagus`:** A redução na integridade dos tratos motores do tronco encefálico pode impactar as vias de feedback autonômico, afetando a modulação vagal em resposta a estressores físicos.
