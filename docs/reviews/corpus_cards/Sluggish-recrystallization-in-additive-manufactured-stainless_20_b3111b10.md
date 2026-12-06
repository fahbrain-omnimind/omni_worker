# Ficha Corpus — `Sluggish-recrystallization-in-additive-manufactured-stainless_2026_Acta-Mate.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_10-40-03.843/Sluggish-recrystallization-in-additive-manufactured-stainless_2026_Acta-Mate.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:05:52.240382+00:00`

### Síntese de Literatura: Recristalização Lenta em Aço Inoxidável (AM)

**[DADO] Tema & Tese**
O estudo investiga a cinética de "recristalização lenta" (*sluggish recrystallization*) em aços inoxidáveis 304L fabricados por deposição de energia direcionada (DED). A tese central é que a recristalização é retardada não apenas por partículas de segunda fase ou arrasto de soluto, mas principalmente pela **rede de células de discordância** (estruturas de alta densidade de defeitos) herdada do ciclo térmico da manufatura aditiva, que atua como um obstáculo topológico ao movimento da frente de recristalização.

**[DADO] Conceitos/Equações/Métricas-chave**
*   **Mecanismo de Pinagem:** Redes de células de discordância (dislocation cell networks) que causam movimento intermitente (*stop-and-go*).
*   **Cinética de Recristalização:** Caracterizada por nucleação precoce, porém esparsa, e impedimento por topologia de rede.
*   **Técnicas de Observação:** EBSD *in-situ* de alta resolução (time-resolved) e método de caminho microestrutural (MPM).
*   **Variáveis de Processo:** Ciclos térmicos de rápida solidificação e gradientes térmicos acentuados (DED).
*   **Propriedades de Contorno:** Fronteiras de macla (*Twin Boundaries - TBs*) e sua importância na engenharia de contorno de grão (GBE).

**[INTERPRETAÇÃO] Aplicação ao `omni_worker`**
*   **`metaestabilidade` & `desire/refusal`:** A estrutura de células de discordância representa um estado de "desejo" de mudança (energia armazenada) que sofre "recusa" (pinagem topológica). O sistema está em um estado metaestável onde a força motriz existe, mas a trajetória de transição é obstruída por sua própria arquitetura interna.
*   **`homeostase (host != gpu_state)`:** A "lentidão" demonstra que o estado de equilíbrio (recristalizado) não é alcançado apenas por temperatura, mas depende da resolução de conflitos estruturais internos (a rede de discordâncias). O "host" (material) possui uma inércia estrutural que impede a transição rápida para o estado de repouso.
*   **`kernel.self_review`:** O processo de recristalização atua como um mecanismo de *self-review* do material para corrigir heterogeneidades (anisotropia) geradas pelo processo de construção, mas a "topologia da rede" exige um tratamento térmico que não apenas forneça energia, mas que "desloque" ou "relaxe" a estrutura de erro (células de discordância) para permitir a homogeneização.
