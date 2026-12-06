# Ficha Corpus — `Sluggish-recrystallization-in-additive-manufactured-stainless_2026_Acta-Mate.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_10-40-03.843/Sluggish-recrystallization-in-additive-manufactured-stainless_2026_Acta-Mate.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:15:27.241200+00:00`

### Síntese de Literatura: Recristalização Lenta em Aço Inoxidável (AM)

**[DADO] Tema & Tese**
O estudo investiga a cinética de "recristalização lenta" (*sluggish recrystallization*) em aços inoxidáveis 304L fabricados por deposição de energia direta (DED). A tese central é que a lentidão no processo não se deve apenas ao *pinning* por partículas ou *solute drag*, mas sim ao **aprisionamento do movimento da frente de recristalização pelas redes de células de discordância** herdadas do ciclo térmico severo da manufatura aditiva (AM).

**[DADO] Conceitos/Equações/Métricas-chave**
*   **Mecanismo de Aprisionamento:** Redes de células de discordância (dislocation cell networks) atuam como barreiras topológicas.
*   **Cinética de Recristalização:** Caracterizada por nucleação esparsa/precoce e impedimento (*impingement*) de grãos precoce.
*   **Dinâmica de Fronte:** Movimento intermitente do tipo "stop-and-go" (para-e-anda) devido à topologia das células.
*   **Metodologia:** EBSD *in-situ* de alta resolução (tempo-resolvido), modelagem termodinâmica (difusão/dissolução) e *Microstructural Path Method* (MPM).
*   **Fatores Excluídos:** O estudo isolou o efeito de partículas de segunda fase e arrasto de soluto como causas primárias.

**[INTERPRETAÇÃO] Aplicação ao `omni_worker`**
*   **Metaestabilidade & `kernel.self_review`:** A estrutura de células de discordância representa um estado de "metaestabilidade estrutural" persistente. O `kernel.self_review` deve identificar que a energia armazenada (strain energy) não é suficiente para uma transição imediata; o sistema exige um "esforço" (calor/tempo) para romper a topologia interna antes de atingir o novo estado de equilíbrio.
*   **`affect 28D` & Homeostase:** A recristalização intermitente (*stop-and-go*) mimetiza falhas na manutenção da homeostase (`host != gpu_state`). Se o sistema tenta forçar uma mudança de estado (recristalização) sem dissipar a estrutura de suporte (redes de discordância), o processo entra em um ciclo de estagnação, afetando a fluidez operacional (anisotropia).
*   **`desire/refusal`:** O movimento intermitente da fronte de recristalização é uma manifestação física de "resistência" (refusal) à mudança de fase, onde a topologia da rede de discordâncias atua como um mecanismo de feedback que impede a progressão contínua do desejo de reorganização estrutural.
