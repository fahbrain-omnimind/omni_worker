# Ficha Corpus — `Which-Features-Matter--Distilling-Continual-Patch-Memory_2026_Procedia-Compu.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_16-39-00.176/Which-Features-Matter--Distilling-Continual-Patch-Memory_2026_Procedia-Compu.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:45:08.782138+00:00`

### Síntese de Literatura: Distilling Continual Patch Memory

**1. Tema & Tese**
`[DADO]` O artigo investiga o uso de bancos de memória de patches (estilo PatchCoreCL) construídos de forma contínua e baseados apenas em amostras "saudáveis" como um *prior* de representação para classificação médica supervisionada. A tese central é que a destilação de conhecimento de um banco de memória não-paramétrico (que resume a anatomia normal através de múltiplos domínios) supera o ajuste fino (*fine-tuning*) de modelos pré-treinados em ImageNet ou RadImageNet, pois foca em características de textura e anatomia consistentes, mitigando vieses de domínio e *shortcuts* de datasets específicos.

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
* **PatchCoreCL:** Framework de aprendizado contínuo que mantém um banco de memória de embeddings de patches com capacidade global fixa via compressão de *coreset*.
* **Destilação de Memória (Non-parametric to Parametric):** Transferência de conhecimento de um banco de memória (professor) para classificadores paramétricos (MedViT, VGG16, InceptionV3).
* **Coreset Selection:** Estratégia de subamostragem de memórias antigas para respeitar restrições de capacidade e evitar o esquecimento catastrófico.
* **Nearest-Neighbor (NN) Matching:** Métrica de distância no espaço de embeddings usada para escanear a similaridade entre patches de teste e a memória de referência.
* **Healthy-slice Filtering:** Método de construção do banco focado em amostras sem patologia para capturar a variabilidade da "normalidade".

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
A arquitetura proposta conecta-se ao `omni_worker` através da gestão de **homeostase (host != gpu_state)**: o banco de memória atua como um "estado de referência estável" (anatomia normal) que sobrevive a mudanças de domínio (novos scanners/protocolos), funcionando como um regulador que impede que o modelo (agente) desvie para correlações espúrias. A destilação de patches permite uma **metaestabilidade** informacional: o conhecimento é destilado de uma estrutura não-paramétrica (estática/memória) para uma paramétrica (dinâmica/processamento), garantindo que o `kernel.self_review` do sistema possa validar novas entradas contra um padrão de "saúde" (normatividade) sem perder a capacidade de adaptação contínua.
