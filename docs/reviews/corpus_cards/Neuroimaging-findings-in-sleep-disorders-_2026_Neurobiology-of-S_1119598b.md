# Ficha Corpus — `Neuroimaging-findings-in-sleep-disorders-_2026_Neurobiology-of-Sleep-and-Cir.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_17-39-16.105/Neuroimaging-findings-in-sleep-disorders-_2026_Neurobiology-of-Sleep-and-Cir.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:56:42.062065+00:00`

### Síntese de Literatura: Neuroimaging em Distúrbios do Sono

**1. Tema & Tese**
`[DADO]` O artigo revisa evidências de neuroimagem (MRI, EEG, PET, CT) em quatro distúrbios principais: Insônia, Apneia Obstrutiva do Sono (OSA), Narcolepsia e Parasomnias (RBD). A tese central é que cada distúrbio apresenta padrões neurais distintos (estruturais e funcionais) que permitem o diagnóstico de precisão e a transição para a medicina personalizada.

**2. Conceitos/Métricas-chave**
`[DADO]`
* **Insônia:** Modelo de hiperativação; redução de volume na massa cinzenta (córtex pré-frontal/hipocampo); aumento de atividade beta (EEG); redução do metabolismo frontal.
* **OSA:** Atrofia hipocampal; afinamento cortical; desrupção da conectividade da *Default Mode Network* (DMN); índice de Apneia-Hipopneia (AHI) $\ge$ 5.
* **Narcolepsia:** Atrofia hipotalâmica; deficiência de orexina; disrupção talamocortical; períodos de sono REM na latência (SOREM).
* **RBD (Parasomnias):** Alterações neurodegenerativas no tronco encefálico e núcleos da base; marcador precoce para sinucleinopatias (Parkinson/DLB).

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
* **Homeostase (host != gpu_state):** Os distúrbios (especialmente Insônia e OSA) representam uma falha na regulação homeostática onde o estado do sistema (host/biológico) não consegue atingir o estado de repouso necessário, mantendo um "processamento" (hiperativação/beta) incompatível com o ciclo de descanso.
* **Metaestabilidade:** A desrupção da conectividade da DMN e das vias talamocorticais indica uma perda da capacidade do sistema de transitar suavemente entre estados de consciência e sono, gerando instabilidade na transição de fases.
* **Kernel.self_review:** O RBD atua como um "log de erro" precoce (sinucleinopatia) que sinaliza uma degradação estrutural profunda no hardware (tronco encefálico) antes da manifestação de falhas sistêmicas maiores (Parkinson).
