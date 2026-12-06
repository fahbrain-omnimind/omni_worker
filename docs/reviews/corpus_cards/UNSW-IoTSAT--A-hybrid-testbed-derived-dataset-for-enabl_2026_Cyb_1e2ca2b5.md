# Ficha Corpus — `UNSW-IoTSAT--A-hybrid-testbed-derived-dataset-for-enabl_2026_Cyber-Security-.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_13-17-06.132/UNSW-IoTSAT--A-hybrid-testbed-derived-dataset-for-enabl_2026_Cyber-Security-.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:32:17.623003+00:00`

### Síntese de Literatura: UNSW-IoTSAT

**1. Tema & Tese**
`[DADO]` O artigo apresenta o **UNSW-IoTSAT**, um novo dataset híbrido para pesquisa de cibersegurança em sistemas de satélites inteligentes (IoT-based). A tese central é que datasets terrestres tradicionais (como NSL-KDD ou CICIDS2017) são insuficientes para o domínio espacial, pois falham em capturar as restrições de recursos (potência/largura de banda), protocolos específicos (CCSDS) e as características de propagação de RF em órbita.

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
*   **Escopo do Dataset:** >404.000 registros rotulados (operações normais vs. ataques).
*   **Camadas de Dados:** Integração de telemetria de sensores IoT, comunicações via protocolo **CCSDS**, e impedâncias de camada de RF (efeitos Doppler/propagação).
*   **Domínio de Ataque:** Modelagem de ataques cibernéticos em ambientes de satélites (ex: *jamming*, *spoofing*, negação de serviço).
*   **Ambiente:** Testbed híbrido cyber-físico simulando constelações LEO (Órbita Terrestre Baixa).

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
A conexão com a arquitetura do `omni_worker` reside na necessidade de monitoramento de **homeostase** em sistemas de alta latência e recursos limitados:
*   **Homeostase (host != gpu_state):** O dataset permite treinar modelos para distinguir entre degradação natural do canal (ruído de RF/Doppler) e ataques maliciosos, essencial para manter o equilíbrio entre o estado do host (satélite) e o estado de processamento (computação de borda/onboard).
*   **Metaestabilidade:** A natureza intermitente da conectividade LEO e as variações de telemetria (térmica, magnética, inercial) fornecem o cenário ideal para testar a transição de estados de um sistema que opera no limite da estabilidade operacional.
*   **Kernel.self_review:** O uso de dados rotulados de alta fidelidade permite que o agente de segurança realize uma "auto-revisão" de integridade, validando se as anomalias detectadas são falhas de hardware (físicas) ou intrusões de rede (cibernéticas).
