# Ficha Corpus — `Benchmarking-Fully-Homomorphic-Encryption-for-Deep-Neural-N_2026_Procedia-Co.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_16-42-26.228/Benchmarking-Fully-Homomorphic-Encryption-for-Deep-Neural-N_2026_Procedia-Co.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:48:56.224383+00:00`

### Síntese de Pesquisa: Benchmarking FHE para DNNs

**1. Tema & Tese**
`[DADO]` O estudo realiza um benchmark sistemático do uso de Criptografia Totalmente Homomórfica (FHE), especificamente o esquema **CKKS**, para inferência de Redes Neurais Profundas (MLPs) no dataset MNIST. A tese central é que a implementação de FHE exige um equilíbrio crítico entre parâmetros criptográficos (grau do módulo, comprimento da cadeia de modulus e fator de escala) para evitar o "hard failure" (falha por esgotamento do orçamento multiplicativo) e gerenciar o trade-off entre precisão, latência e tamanho do ciphertext.

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
*   **Esquema CKKS:** Criptografia para aritmética aproximada sobre o anel $\mathbb{Z}_q[X]/(X^n+1)$.
*   **Parâmetros:** $n$ (grau do módulo polinomial), $q$ (cadeia de modulus de coeficientes), $\Delta$ (fator de escala).
*   **Orçamento Multiplicativo (Level Budget):** Cada multiplicação homomórfica consome um nível da cadeia de primos; redes de profundidade $d$ com ativação quadrática $x^2$ exigem um orçamento de $d-1$ multiplicações.
*   **Métricas de Performance:** 
    *   **Acurácia:** Queda de $\leq 1.2\%$ em relação ao plaintext.
    *   **Latência:** Varia de $3.2\text{s}$ a $228\text{s}$ por amostra.
    *   **Tamanho do Ciphertext:** Overhead significativo (ex: $>4\text{MB}$ em configurações profundas).
*   **Ativação:** Uso de $\sigma(x) = x^2$ para compatibilidade polinomial.

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
A pesquisa conecta-se ao `omni_worker` através da gestão de **homeostase (host != gpu_state)**: o custo computacional e o "budget" de recursos (níveis de multiplicação) agem como uma restrição de entropia que o sistema deve monitorar para evitar o colapso da computação (hard failure). A necessidade de selecionar o "mínimo parâmetro viável" reflete o princípio de **desire/refusal**: o sistema deve "desejar" a precisão máxima, mas "recusar" (refusal) configurações que excedam o orçamento de latência ou profundidade, preservando a estabilidade do kernel. A transição entre níveis de precisão e latência pode ser vista como um estado de **metaestabilidade** entre a utilidade do modelo e a integridade da privacidade/recurso.
