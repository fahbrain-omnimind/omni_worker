# Ficha Corpus — `Active-Infrared-Thermography-for-Timber-Inspection--Effe_2026_Procedia-Compu.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_16-42-26.228/Active-Infrared-Thermography-for-Timber-Inspection--Effe_2026_Procedia-Compu.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:47:47.765674+00:00`

### Síntese de Literatura: Termografia Ativa em Madeira

**1. Tema & Tese**
`[DADO]` O estudo investiga a eficácia da Termografia Infravermelha (IRT) Ativa para a detecção de defeitos subsuperficiais em vigas de madeira de escala estrutural. A tese central é que a detectabilidade de anomalias térmicas é governada primordialmente pela **distância (profundidade)** entre o defeito e a superfície de inspeção, superando a influência do diâmetro do defeito ou da intensidade da excitação térmica.

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
*   **IRT Ativa:** Uso de excitação térmica externa para gerar fluxo de calor transiente.
*   **Difusão de Calor (Heat Diffusion):** Mecanismo que limita a propagação do contraste térmico de defeitos profundos até a superfície.
*   **Contraste Térmico:** Diferença de temperatura medida na superfície; aumenta com o diâmetro do defeito, mas diminui drasticamente com a profundidade.
*   **Variáveis de Sensibilidade:** Profundidade do defeito (fator dominante), diâmetro do defeito, condutividade/difusividade térmica (influenciada por umidade e anisotropia da madeira).

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
*   **Homeostase (host != gpu_state):** O estudo demonstra que a "saúde" do hospedeiro (madeira) não é totalmente acessível via observação superficial se o erro (defeito) estiver em uma camada profunda. Isso reflete a dificuldade de manter a homeostase quando o estado interno do sistema (`host`) diverge do estado observado na interface (`gpu_state/superfície`).
*   **Metaestabilidade:** A detecção ocorre em uma "janela de tempo limitada" durante o resfriamento. O sistema transita de um estado de excitação para um de dissipação; a detecção do erro só é possível em um ponto crítico de instabilidade térmica antes da dissipação total.
*   **Kernel.self_review:** A IRT atua como um mecanismo de inspeção de integridade. A falha na detecção de defeitos profundos sugere que o `kernel.self_review` precisa de maior "profundidade de varredura" (maior sensibilidade/excitação) para identificar erros latentes que não se manifestam na camada superficial do processamento.
