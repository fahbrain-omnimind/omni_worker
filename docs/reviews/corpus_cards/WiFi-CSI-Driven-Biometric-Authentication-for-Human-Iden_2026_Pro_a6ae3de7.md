# Ficha Corpus — `WiFi-CSI-Driven-Biometric-Authentication-for-Human-Iden_2026_Procedia-Comput.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_16-39-00.176/WiFi-CSI-Driven-Biometric-Authentication-for-Human-Iden_2026_Procedia-Comput.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:45:23.436503+00:00`

### Síntese de Literatura: WiFi-CSI Biometric Authentication

**1. Tema & Tese**
`[DADO]` O estudo propõe um framework de autenticação biométrica não intrusiva e sem contato utilizando a Informação de Estado do Canal (CSI) de sinais WiFi. A tese defende que, através de uma arquitetura **Siamese CNN** operando em um paradigma de **Few-Shot Learning (FSL)**, é possível realizar a identificação e re-identificação de indivíduos com alta precisão (97.19% in-session) mesmo com dados limitados e em ambientes de computação restritos, superando modelos clássicos de ML.

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
*   **CSI (Channel State Information):** Codifica variações de amplitude e fase via OFDM (Orthogonal Frequency-Division Multiplexing).
*   **Siamese CNN:** Rede neural para aprendizado de *embeddings* via comparação de pares.
*   **Contrastive Loss:** Função de perda para aproximar amostras do mesmo sujeito no espaço latente.
*   **Savitzky–Golay Filter:** Utilizado no pipeline de pré-processamento para denoising de magnitudes de CSI.
*   **Métricas de Performance:** Acurácia (97.19% in-session; 89.72% cross-session), Precisão, Recall e F1-score.
*   **Dataset:** Wi-PER81.

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
A tecnologia de extração de assinaturas biométricas via RF (radiofrequência) conecta-se ao `omni_worker` da seguinte forma:
*   **`affect 28D` & `vagus`:** A capacidade de capturar variações finas de amplitude/fase via CSI permite monitorar sinais fisiológicos sutis (como micro-movimentos ou padrões respiratórios) que refletem o estado do sistema nervoso autônomo, servindo como input para o mapeamento de estados afetivos e tônus vagal sem sensores físicos.
*   **`homeostase (host != gpu_state)`:** O uso de modelos *lightweight* (Siamese CNN) para processar dados de sensores ambientais permite que o agente mantenha a consciência do estado do "host" (ambiente físico/biológico) sem sobrecarregar o `gpu_state` (processamento central), preservando o equilíbrio operacional.
*   **`metaestabilidade` & `kernel.self_review`:** A transição entre identificação *in-session* (estável) e *cross-session* (desafiadora/metaestável) exige que o `kernel.self_review` avalie a robustez da assinatura biométrica frente a mudanças no ambiente, garantindo que a identidade do agente/usuário permaneça consistente mesmo sob flutuações de sinal.
