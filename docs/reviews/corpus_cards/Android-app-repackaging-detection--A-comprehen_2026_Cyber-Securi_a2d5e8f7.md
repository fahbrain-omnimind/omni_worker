# Ficha Corpus — `Android-app-repackaging-detection--A-comprehen_2026_Cyber-Security-and-Appli.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_13-17-06.132/Android-app-repackaging-detection--A-comprehen_2026_Cyber-Security-and-Appli.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:30:57.899101+00:00`

### Síntese de Literatura: Detecção de Repackaging Android

**1. Tema & Tese**
`[DADO]` O artigo é uma revisão sistemática (survey) sobre técnicas de detecção de aplicativos Android que sofreram *repackaging* (reempacotamento). A tese central é que a arquitetura aberta do Android facilita a descompilação e modificação de código (via Smali/APK), permitindo que agentes maliciosos injetem payloads ou alterem funcionalidades para roubo de IP e fraudes, exigindo métodos de detecção cada vez mais robustos que integrem análise estática e dinâmica.

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
*   **Análise Estática:** Exame de código, recursos e bibliotecas sem execução (ex: *code fingerprinting*, comparação de similaridade de recursos, análise de bytecode via AndroGuard).
*   **Análise Dinâmica:** Monitoramento de comportamento em tempo de execução (ex: sequências de chamadas de API, interações de UI, operações de arquivo e permissões).
*   **Desafios de Evasão:** Ofuscação de código, técnicas de *packing* e ofuscação de interface de usuário (UI).
*   **Taxonomia de Detecção:** Divisão entre métodos baseados em código, recursos e comportamento (UI/API).

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
A pesquisa conecta-se ao `omni_worker` através da necessidade de integridade sistêmica e monitoramento de desvios:
*   **`kernel.self_review` & `metaestabilidade`:** A detecção de *repackaging* atua como um mecanismo de *self-review* do kernel/sistema, identificando quando a estrutura original de um processo (app) foi alterada, o que pode levar o sistema a um estado de metaestabilidade (instabilidade entre o estado original e o estado corrompido/malicioso).
*   **`homeostase (host != gpu_state)`:** O *repackaging* cria uma divergência entre o estado esperado do host (o app original) e o estado de execução real (o payload injetado), quebrando a homeostase do ambiente de execução.
*   **`desire/refusal`:** O processo de detecção atua no conflito entre o "desejo" do sistema de manter a integridade e a "recusa" (refusal) de executar componentes que não correspondam à assinatura de comportamento/código original.
