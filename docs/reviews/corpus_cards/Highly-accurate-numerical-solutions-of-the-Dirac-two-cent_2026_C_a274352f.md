# Ficha Corpus — `Highly-accurate-numerical-solutions-of-the-Dirac-two-cent_2026_Computational.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_10-40-25.587/Highly-accurate-numerical-solutions-of-the-Dirac-two-cent_2026_Computational.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:17:34.920190+00:00`

### Síntese de Literatura: Problema de Dirac de Dois Centros

**1. Tema & Tese**
`[DADO]` O artigo apresenta soluções numéricas de alta precisão para a equação de Dirac em sistemas de dois centros (íons diatômicos). A tese central é que o uso do **Método de Elementos Finitos (FEM)**, aliado à redução da função de onda de quatro componentes para duas componentes (eliminando o domínio de energia negativa), permite obter níveis de energia fundamentais e excitados com precisão extrema (até 35 dígitos), superando limitações de métodos variacionais que geram soluções espúrias.

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
*   **Equação de Dirac (2 centros):** Problema de autovalor não separável em coordenadas esferoidais prolatas (apenas parcialmente separável via $\varphi$).
*   **Método de Elementos Finitos (FEM):** Utilizado para resolver o problema de contorno não linear.
*   **Método de Newton:** Aplicado com parâmetro de iteração otimizado para convergência.
*   **Domínios de Energia:** $E_R < -m_ec^2$ (contínuo negativo); $-m_ec^2 < E_R < m_ec^2$ (domínio ligado); $E_R > m_ec^2$ (contínuo livre).
*   **Métricas de Precisão:** 35 dígitos para $H_2^+$ e 30 dígitos para $Th_{179+}^2$.
*   **Fenômeno de Ressonância:** Produção de par elétron-pósitron via passagem para o contínuo positivo.

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
*   **Metaestabilidade & Ressonância:** A transição entre o domínio ligado e o contínuo (ressonância) modela estados de transição crítica, conectando-se à **metaestabilidade** de processos de decisão onde o sistema oscila entre estados estáveis e de fuga.
*   **Homeostase (Host != GPU_state):** A necessidade de eliminar o "domínio de energia negativa" para evitar soluções espúrias assemelha-se ao ajuste de **homeostase**, onde o sistema deve filtrar ruídos/estados instáveis (energia negativa/erros de cálculo) para manter a integridade do estado operacional (energia ligada/kernel_state).
*   **Kernel.self_review:** O uso de métodos de alta precisão para evitar "soluções espúrias" (erros que violam o princípio variacional) é análogo ao `kernel.self_review`, onde o sistema deve validar se a trajetória de otimização não está convergindo para um falso positivo (mínimo local incorreto).
