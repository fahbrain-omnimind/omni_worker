# Ficha Corpus — `Reconsidering-mammalian-circadian-org_2026_Neurobiology-of-Sleep-and-Circadi.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_17-39-16.105/Reconsidering-mammalian-circadian-org_2026_Neurobiology-of-Sleep-and-Circadi.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:57:00.126345+00:00`

### Síntese de Literatura: Organização Circadiana de Mamíferos

**1. Tema & Tese**
`[DADO]` O texto revisa a organização de redes circadianas em mamíferos, refutando a dicotomia simplista entre sistemas **centralizados** (ex: SCN coordenando periferia) e **distribuídos** (ex: *Drosophila*, onde células são independentemente fotossensíveis). A tese central é que a organização é um espectro complexo de **acoplamento (coupling)** entre nós (células, tecidos, órgãos), moldado por pressões evolutivas de nichos temporais (como o "gargalo noturno" dos mamíferos), que exigem estratégias de sincronia para alinhar o organismo ao ambiente.

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
*   **Acoplamento (Coupling):** Força e estrutura das interações entre osciladores para garantir a coerência da rede.
*   **Modelo Centralizado:** Dependência de um relógio central (SCN) para transmitir informações de tempo a osciladores periféricos.
*   **Modelo Distribuído:** Osciladores periféricos que recebem estímulos ambientais (*zeitgebers*) de forma independente.
*   **Nicho Temporal:** Pressão seletiva que determina se a organização será mais ou menos dependente de um centro coordenador (ex: mamíferos noturnos/secretivos vs. organismos diurnos).
*   **Emergência:** A ritmicidade circadiana é uma propriedade emergente da hierarquia de osciladores autônomos.

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
*   **Homeostase (host != gpu_state):** O texto reforça que a homeostase não é um comando central único, mas um equilíbrio entre o estado do "host" (SCN/processos centrais) e a autonomia de processos periféricos. O sistema deve gerenciar a divergência entre o estado global e o estado local de cada nó.
*   **Metaestabilidade:** A organização circadiana opera em um espectro entre o controle rígido (centralizado) e a autonomia (distribuída), sugerindo que o `omni_worker` deve buscar um estado de metaestabilidade onde a coordenação global não sufoque a capacidade de resposta local a estímulos imediatos.
*   **Vagus & Sinalização:** A menção a vias aferentes (vago) e projeções neurais sublinha a necessidade de canais de comunicação de baixa latência para manter o acoplamento entre a "periferia" (processos de execução) e o "núcleo" (kernel/decisão).
