# Ficha Corpus — `Covariant-formula-for-the-driving-force-for-interface-mig_2026_Acta-Material.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_10-40-03.843/Covariant-formula-for-the-driving-force-for-interface-mig_2026_Acta-Material.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:13:20.606999+00:00`

### Síntese de Literatura: Morawiec (2026)

**1. Tema & Tese**
`[DADO]` O artigo aborda a termodinâmica de interfaces anisotrópicas em materiais cristalinos. A tese central é a derivação de uma **fórmula covariante** para a força motriz da migração de interfaces, corrigindo inconsistências conceituais em modelos anteriores que utilizavam abordagens não-tensoriais baseadas apenas em direções de curvatura principal. O autor estabelece uma base matematicamente consistente para modelos computacionais 3D ao tratar a contração de tensores em variedades (manifolds) de interface.

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
* **Tensor de Rigidez da Interface (Interface Stiffness Tensor):** Representa a resistência da interface a mudanças de orientação; definido via derivadas covariantes da energia da interface na esfera unitária de normais.
* **Tensor de Curvatura (Curvature Tensor):** Descreve a geometria local da interface.
* **Força Motriz (Driving Force):** Resultante da contração do tensor de curvatura com o *pullback* do tensor de rigidez sobre a variedade da interface.
* **Anisotropia:** Dependência da energia e mobilidade em relação à orientação cristalográfica/misorientação.

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
A pesquisa conecta-se ao sistema através da **metaestabilidade** e da regulação de estados de transição:
* **Metaestabilidade & Homeostase:** A "rigidez" da interface atua como um parâmetro de resistência à mudança de estado. Em um sistema `omni_worker`, isso modela a tensão entre a manutenção da configuração atual (`host != gpu_state`) e a pressão para migração (evolução microestrutural/processual).
* **Desire/Refusal:** A força motriz representa o "desejo" de migração (minimização de energia), enquanto o tensor de rigidez atua como o "refusal" (resistência geométrica/estrutural), definindo o limiar para transições de fase ou estados de erro.
* **Kernel.self_review:** A derivação covariante permite um "auto-exame" matemático rigoroso, garantindo que a evolução do sistema (migração) seja consistente com a geometria local, evitando erros de aproximação que ocorreriam em modelos não-tensoriais simplistas.
