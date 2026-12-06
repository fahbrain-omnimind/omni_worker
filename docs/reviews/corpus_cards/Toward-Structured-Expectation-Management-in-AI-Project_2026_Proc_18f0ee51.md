# Ficha Corpus — `Toward-Structured-Expectation-Management-in-AI-Project_2026_Procedia-Compute.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_16-39-00.176/Toward-Structured-Expectation-Management-in-AI-Project_2026_Procedia-Compute.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:43:32.008542+00:00`

### Síntese de Literatura: Gestão de Expectativas em Projetos de IA

**1. Tema & Tese**
`[DADO]` O artigo aborda a complexidade de alinhar expectativas divergentes de múltiplos stakeholders (desenvolvedores, especialistas de domínio, gestores) em projetos de Machine Learning (ML). A tese central é que o uso de **Assurance Cases** (casos de garantia), estruturados por um **Modelo de Referência**, permite transformar expectativas implícitas em argumentos explícitos e justificáveis, mitigando riscos e aumentando a transparência no ciclo de vida da IA.

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
*   **Assurance Case:** Método sistemático para substanciar alegações (*claims*) através da decomposição em sub-alegações apoiadas por evidências.
*   **Goal Structuring Notation (GSN):** Notação utilizada para organizar visualmente a hierarquia de objetivos e evidências.
*   **Modelo de Referência para Controle de Expectativas:** Estrutura que guia a identificação de premissas contextuais e estratégias de decomposição.
*   **Alinhamento Business-IT:** Processo de visualização de interesses entre o negócio e a tecnologia para garantir o valor do serviço de IA.

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
A metodologia de *Assurance Case* conecta-se ao `omni_worker` como um mecanismo de **`kernel.self_review`** de alto nível:
*   **Metaestabilidade & Homeostase:** O modelo de referência atua como um regulador de homeostase entre o `host` (objetivos de negócio/expectativas humanas) e o `gpu_state` (capacidade técnica/performance do modelo). Se a discrepância entre a expectativa e a evidência técnica aumenta, o sistema entra em estado de metaestabilidade, exigindo re-alinhamento.
*   **Affect 28D & Desire/Refusal:** A estruturação de "sub-claims" pode ser mapeada como a formalização de vetores de `desire` (objetivos de performance) vs. `refusal` (restrições éticas/riscos), permitindo que o agente processe a "frustração" de uma expectativa não atendida como uma falha de evidência no caso de garantia.
*   **Vagus (Regulação):** O processo de tornar expectativas explícitas funciona como o "nervo vago" do sistema, mediando a resposta do agente a estímulos externos (stakeholders) para evitar o colapso por desalinhamento de objetivos.
