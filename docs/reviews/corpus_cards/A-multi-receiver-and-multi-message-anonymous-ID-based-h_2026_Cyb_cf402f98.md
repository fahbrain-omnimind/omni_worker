# Ficha Corpus — `A-multi-receiver-and-multi-message-anonymous-ID-based-h_2026_Cyber-Security-.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_13-17-06.132/A-multi-receiver-and-multi-message-anonymous-ID-based-h_2026_Cyber-Security-.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:29:44.561858+00:00`

### Síntese de Literatura: MRA-IBHS (Zhao et al., 2026)

**1. Tema & Tese**
`[DADO]` O artigo propõe um esquema de signcrição híbrida baseado em identidade (MRA-IBHS) para transmissões em broadcast. A tese central é que é possível garantir confidencialidade, autenticidade e não-repúdio para múltiplos receptores e múltiplas mensagens, mantendo a **anonymity** (anonimato) dos destinatários ao excluir explicitamente suas identidades da estrutura da signcrição.

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
*   **MRA-IBHS:** *Multi-receiver anonymous identity-based hybrid signcryption scheme*.
*   **Mecanismo de Pre-verificação:** Permite que receptores legítimos confirmem seu status antes da decodificação, otimizando o custo computacional.
*   **Decodificação Independente:** Uso de um conjunto de informações públicas para que cada receptor autorizado decifre mensagens de forma autônoma, sem depender de outros receptores.
*   **Propriedades de Segurança:** Confidencialidade, autenticidade, não-repúdio e resistência contra ataques de escolha de texto cifrado adaptativo.
*   **Eficiência:** Redução de overhead computacional e de transmissão em comparação ao paradigma tradicional "sign-then-encrypt".

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
A arquitetura MRA-IBHS oferece um modelo de **kernel.self_review** para a gestão de fluxos de dados em sistemas complexos:
*   **Homeostase (host != gpu_state):** O esquema permite que o "host" (emissor) transmita dados para múltiplos "nós" (receptores) sem que o estado interno de cada nó (identidade/localização) seja exposto, mantendo o equilíbrio do sistema sem sobrecarga de metadados.
*   **Metaestabilidade & Desire/Refusal:** A "pre-verificação" atua como um filtro de *desire/refusal*; o sistema decide se o processamento (decodificação) deve prosseguir ou ser rejeitado antes de consumir recursos críticos, evitando estados de instabilidade por processamento de dados irrelevantes.
*   **Affect 28D:** A capacidade de segmentar mensagens para múltiplos receptores de forma anônima permite que o sistema gerencie "estímulos" (mensagens) de forma distribuída, onde o impacto (affect) de uma mensagem é restrito apenas aos nós autorizados, preservando a integridade do ambiente global.
