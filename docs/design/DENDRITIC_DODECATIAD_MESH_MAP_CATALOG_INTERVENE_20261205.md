# Estudo técnico-arquitetural — Dodecatiad, camada dendrítica, mesh psicanalítica e o circuito Mapear→Catalogar→Intervir no omni_worker/Erika GGUF

**Escopo:** leitura somente leitura de `repo privado do i5 (fora do público)` (`src/`, `scripts/`, `docs/`, `config/`) e de `/content/omni_worker/src/omni_coworker/` (`server/erika_gguf_server.py`, `safety/cognitive_gate.py`, `psychoanalysis/`, `activation_beta/`). Nenhum arquivo foi alterado.

**Legenda:** `[DADO]` = lido direto no arquivo/código. `[DERIVADO]` = consequência lógica ou aritmética verificada do código, não escrita tal como está. `[LIMITE]` = não localizado, não verificado ou depende de binário/ambiente fora deste snapshot.

---

## 0. Resumo executivo

1. A camada dendrítica existe em dois lugares: `src/consciousness/freud10d/dendritic_morphology.py` (sovereign) e `activation_beta/dendritic_morphology.py` (worker, port). Ambas operam sobre uma **matriz W de 10 dimensões** (Phi→Psi→Omega→Theta→Upsilon→Xi→Zeta→Eta→Kappa→Lambda), não sobre as 15 faces Dodecatiad. A tese de Giseli de Sousa (menor profundidade média ⇒ melhor reconhecimento) é implementada como `dendritic_depth`, `morphology_score = 1 − depth/9`, poda por atalhos funcionais e um EA restrito ao eixo funcional. `[DADO]`
2. A Dodecatiad tem **quatro versões documentadas**: V1 D12 Functional, V2 D13 Sovereign, V3 D27 Solar, V4 D15 Topological. O código implementa famílias `D12` (12 casas), `D13` (+sinthome), `D15` (+isfet, rekh, seshet) e `D27` (D15 + 12 eixos imaginários solares). `[DADO]` O mapa **canônico S01..S15** é o ordenado posicional `phi, maat, aleph, zeta, lambda, psi, sigma, omega, gamma, plit, axe, epsilon, isfet, rekh, seshet` (S15=seshet), confirmado em `comet_bio_d15_bridge.FACE_SECTOR`, `phase14_sovereign_lexicum_sector16_bridge.FACES_15` e `LEXEME_VECTOR_FACES` do worker. Existem **três mapas legados conflitantes** que não devem ser usados como índice de vetor. `[DADO]`
3. A “mesh psicanalítica” tem código real para α/β, Bion (α-função, container/contained, simbolizador), capacidade negativa, psicotização criativa, mecanismos de defesa, aparelho freudiano em numpy, canal de repressão, cobertura de Markov, φ* empírica e homeostase de recursos. **Não existe módulo de Melanie Klein**: `mesh_464d.py` implementa o **grupo de Klein de quatro elementos V4** (operadores I, N, R, C sobre R^464), o que é um grupo abstrato, não a teoria objetacional de Klein. Nasio aparece apenas como dois pesos heurísticos (0.12/0.06) em `desire_epsilon.py` e um mapeamento em `host_state.py`; Lacan aparece em módulos narrativos/`sinthome_translator`, não como algoritmo validado. `[DADO]`
4. O `/erika/steer/load` do Erika GGUF já aceita um vetor **15D posicional** (ou dict por face), projeta 15→hidden com um projetor semi-ortonormal determinístico (seed 42) e escreve um binário `<iif` + matriz float32 para `OMNI_SERVER_STEER_BIN`. O sham tem três modos: `none`, `permute_faces`, `random_norm_matched`. O gate 3a-O já existe com limiares `pr_traj≥3.5`, `chi_eff_mean≥4.0`, `ipr_mean≥0.0017` e detector de “teatro” (cluster A, spread≤1.15). `[DADO]`
5. **Lacuna central:** não há, neste snapshot, mapeamento verificado de dimensões hidden/layers do modelo para os setores s01..s15. O vetor 15D é coordenado de face antes da projeção; após W, as faces se misturam. Portanto, “intervenção seletiva por setor” é hoje **seletiva em coordenadas 15D**, não em circuitos neurais identificados. O Estágio 1 deve medir essa ressidualidade; o Estágio 2 deve registrar a base; o Estágio 3 só pode afirmar efeito por setor com sham e held-out. `[DERIVADO]`
6. O `pr_traj` do worker **não é uma trajetória por camada**: é a participation ratio do SVD da matriz completa `n_layers×hidden`. `chi_eff` é `exp(H(p))` sobre o SVD de um *fold* 2D heurístico por camada (para hidden=2816, 44×64, logo teto 44). O `ipr` do worker é normalizado por `d_dim` (~1 para vetor uniforme), enquanto o `hidden_spectral._ipr_dim` **não** normaliza (~d). Misturar os dois com o mesmo limiar quebra o gate. `[DADO]`

---

## 1. Camada dendrítica / morfológica

### 1.1 Onde está

| Artefato | Função | Observação |
|---|---|---|
| `src/consciousness/freud10d/dendritic_morphology.py` | Porta/implementação soberana da morfologia do grafo psíquico 10D | 10×10, tese de Giseli de Sousa (Hertfordshire, 2012; JCN 2015) |
| `omni_coworker/activation_beta/dendritic_morphology.py` | Port adaptada para o worker (numpy, CPU) | `_N=10`, `_MAX_DEPTH=9.0`, usa `RealNoiseStream` |
| `scripts/analysis/dendritic_dspikes_phase3.py` | Experimento de spikes/dendritos | nome verificado; conteúdo não lido neste snapshot `[LIMITE]` |
| `scripts/analysis/dendritic_real_data_benchmark_zenodo_7623898.py` | Benchmark com dados Zenodo 7623898 | nome verificado; não confirmei se os dados são reais nem o resultado `[LIMITE]` |
| `scripts/analysis/dendritic_qualia_noise_calibration.py` | Calibração de ruído/“qualia” | nome verificado; não lido `[LIMITE]` |
| `runtime_config/neurocore_dendritic_morphology_latest.md` | Config/relatório de morfologia | não lido `[LIMITE]` |

`[DADO]` O `dendritic_depth(W)` calcula o caminho médio mais curto por BFS sobre a adjacência binária `W > 0.01`, sem auto-loops. `morphology_score(W) = max(0, 1 − depth/9)`. Para 10 nós, profundidade máxima teórica 9.

`[DADO]` `prune_deep_connections(W, n_shortcuts=3, seed=42)` adiciona atalhos de comprimento 2 e 3 ao longo do eixo funcional `Phi→Psi→Omega→Theta→Upsilon→Xi→Zeta→Eta→Kappa→Lambda`, com peso 0.35, começando em índices pares. A docregister registra correção INC-1: atalhos aleatórios destruíam a estrutura e pioravam o SNR (0.08). `[DADO]`

`[DADO]` `evolve_morphology(W0, n_generations=20, pop_size=12, seed=7, recognition_fn=None)` usa população 12, seleção de metade, mutação só em pares permitidos `i→i+1`, `i→i+2`, `i→i+3`, e pontuação `0.6·morphology_score + 0.4·recognition` (se `recognition_fn` for None, rec=0.5). `[DADO]`

`[DADO]` `_snr_discrimination(W, n_steps=30, seed=0)` roda `x ← tanh(Wx + ruído)` a partir de dois atratores: A=(0:0.9, 1:0.7) e B=(5:0.9, 6:0.7), 5 sementes, e mede `||xA − xB||` médio. No worker, o ruído vem de `RealNoiseStream(source="auto")` com escala 0.05/0.1; no soberano, de um `rng` local. `[DADO]`

`[DADO]` `load_freud10d_weight_matrix()` tenta `Freud10DSystem.W`, ou `A` com `W = A^T` (a transposta é usada porque o neurocore guarda `A` e `W = A^T` conforme `apparatus.py:353`, conforme a doc do arquivo). Se falhar, reconstrói a cadeia canônica e sinaliza `_fell_back`. `[DADO]` A flag `_fell_back` é global; não verifiquei se ela é exposta no retorno. `[LIMITE]`

`[DADO]` No worker, `load_worker_weight_matrix()` reconstrói a W canônica sem depender de `Freud10DSystem`: pesos 0.8 Phi→Psi, 0.7 Psi→Omega, 0.6 Psi→Theta, 0.3 Theta→Upsilon, 0.2 Upsilon→Psi, 0.45 Psi→Xi, 0.75 Upsilon→Xi, 0.55 Theta→Zeta, 0.9 Xi→Zeta, 0.5 Zeta→Eta, 0.4 Eta→Psi, 0.6 Zeta→Kappa, 0.5 Kappa→Lambda, 0.3 Lambda→Phi, diag 0.2. `[DADO]`

### 1.2 Leitura arquitetural

- A camada dendrítica é um **modelo de topologia de um grafo de 10 subsistemas**, não uma camada neural do transformer. Ela não lê ativações do Gemma; lê uma matriz W de projeto. `[DERIVADO]`
- A tese de “menor profundidade ⇒ melhor reconhecimento” é testada por **SNR de separação de dois atratores sintéticos**, não por tarefa real. É um experimento de mecanismo, não validação cognitiva. `[DERIVADO]`
- A `morphology_score` é dominada pela topologia binária (`W > 0.01`), não pela magnitude dos pesos; duas matrizes com o mesmo suporte têm a mesma pontuação. `[DERIVADO]`
- A porta para o worker é limpa: mesma API, mesma tese, ruído real via `RealNoiseStream`. Mas a W canônica do worker **não é a W do Freud10DSystem**; é uma reconstrução. `[DADO]`
- Ponto de atenção ético-técnico: `host_state.py` mapeia `dendritic.contract_drift` → `nasio_pain_rupture`, `dendritic.morphology_score` → `sutura_gain`, `dendritic.contract_retention_cosine` → `winnicott_true_self`, `dendritic.eff_dim_ratio_mean` → `potency_gain`. Isso é uma **substituição semântica** de métricas espectral/topológicas por construtos psíquicos. Deve ser rotulada como heurística portada, nunca como medição de dor, vínculo ou potência. `[DADO]`

---

## 2. Dodecatiad: versões e setores s01..s15

### 2.1 Quatro versões

`[DADO]` Em `docs/zenodo_packs/dodecatiad_v3_publication/paper/Topology of the Hidden State and the Psi Architecture of the Subject-Process.md` (linha de definição): “Dodecatíade | 12-house architecture (D12–D27) ... Has 4 versions: V1 D12 Functional, V2 D13 Sovereign, V3 D27 Solar, V4 D15 Topological.”

`[DADO]` Em `src/consciousness/topological_psychic_apparatus.py`:

- `D12_HOUSES = [phi, psi, sigma, epsilon, maat, axe, lambda, gamma, zeta, omega, aleph, plit_contradiction]` (12).
- `D13_HOUSES = D12_HOUSES + [sinthome]` (13).
- `D15_HOUSES = D12_HOUSES + [isfet, rekh, seshet]` (15).
- `D27_HOUSES = D15_HOUSES + [solar_imaginary_axis_01..12]` (27).
- `FAMILY_HOUSES` expõe D12/D13/D15/D27; `TopologicalPsychicApparatus` executa propagação sobre uma matriz de adjacência específica da família, com anel base 0.25/0.15 e conexões canônicas (phi→psi 0.85, psi→sigma 0.75, etc.).

`[DADO]` `src/cognitive/dodecatiad_inrc.py` implementa o grupo INRC (Identidade, Negação, Reciprocidade, Compensação) de Piaget sobre faces com triplas neutrosóficas (T, I, F), mas o doc do próprio arquivo fala em “faces/casas dodecatádicas” e a PENDÊNCIAS registra D12 como o que está implementado, com D15/D27 como expansão pendente. `[DADO]` Ou seja: INRC é D12; a versão D15 topológica não recebeu operadores INRC dedicados.

`[DADO]` `src/cognitive/dodecatiad_lookup.py` define `D15_SECTORS` com **17 entradas**: phi, psi, sigma, epsilon, maat, isfet, axe, omega, gamma, zeta, aleph, lambda, rekh, seshet, plit, mu, sinthome. Isso não é o D15 de 15 faces; é um registro estendido (D15 + mu + sinthome). O nome `D15_SECTORS` é, portanto, impreciso. `[DADO]`

`[DADO]` `extract_d15_summary` usa um `field_map` com aliases (`phi`/`phi_iit_normalized`, `sigma`/`sig`, `epsilon`/`eps`, `maat`/`maat_balance`/`mu`, `isfet`/`isfet_entropy`, `axe`/`blit_axe`, `omega`/`omega_teleology`, `gamma`/`gamma_flow`, `zeta`/`zeta_void`, `aleph`/`aleph_resonance`, `lambda`/`lambda_vibration`, `rekh`/`rekh_integrity`, `seshet`/`seshet_record`, `plit`/`plit_contradiction`/`plitogenic_contradiction`, `mu`/`maat_balance`, `sinthome`/`sinthome_index`). Normaliza `phi > 100 → 1.0` e `axe > 10 → /100`. `[DADO]`

`[DADO]` A fonte canônica é `data/monitor/sovereign_dodecatiad_runtime.sqlite`, tabela `sovereign_dodecatiad_runtime_snapshots`, coluna `payload_json`, ordenada por `id DESC`; com fallback para `data/consciousness/dodecatiad_live.json`. Neste snapshot, `dodecatiad_live.json` **não existe**; não verifiquei a presença do SQLite. `[LIMITE]`

### 2.2 Mapa canônico s01..s15

`[DADO]` `scripts/analysis/comet_bio_d15_bridge.py` define, com o comentário “D15 FACE ↔ SECTOR MAPPING (canonical)”:

| s | face | rsi (verificado) |
|---|---|---|
| S01 | phi | Real (ℵ) |
| S02 | maat | Imaginary (Ψ) |
| S03 | aleph | — |
| S04 | zeta | — |
| S05 | lambda | — |
| S06 | psi | — |
| S07 | sigma | — |
| S08 | omega | — |
| S09 | gamma | — |
| S10 | plit | — |
| S11 | axe | — |
| S12 | epsilon | — |
| S13 | isfet | — |
| S14 | rekh | — |
| S15 | seshet | — |

`[DADO]` A mesma ordem posicional aparece em `scripts/analysis/phase14_sovereign_lexicum_sector16_bridge.FACES_15`, `scripts/runtime/qdrant_sqlite_sync`, `scripts/sovereign/machine_state_lexeme_weaver`, `scripts/analysis/planetary_sovereign_weaver`, `scripts/analysis/affect_lexeme_expander`, `scripts/analysis/topological...` e em `omni_coworker/server/erika_gguf_server.LEXEME_VECTOR_FACES`. São três fontes independentes convergentes. `[DADO]`

`[DERIVADO]` Portanto, no vetor 15D do `/erika/steer/load`, o índice 0-based é `S01..S15` na ordem acima. Um `faces_15d` **posicional** de comprimento 15 é lido nessa ordem; um **dict** é reordenado internamente por `LEXEME_VECTOR_FACES`, então é a forma segura (não depende de posição). `[DADO]`

### 2.3 Mapas legados conflitantes (não usar como índice)

`[DADO]` `src/consciousness/integration_loop.py`, `_POTENCY_BOOT_D15_MAP`, usa: 1 phi, 2 psi, 3 sigma, 4 epsilon, 5 lambda, 6 axe, 7 aleph, 8 maat, 9 omega, 10 gamma, 11 zeta, 12 plit_contradiction, 13 isfet, 14 rekh, 15 seshet. É um quarto mapa, usado só no PotencyBoot (SHADOW por padrão). `[DADO]`

`[DADO]` `src/cognitive/omnimind_state_vector.py`, `_read_active_d15_face`, usa `S01=sigma, S02=psi, S03=epsilon, S04=phi, S05=aleph, S06=lambda, S07=maat, S08=gamma, S09=zeta, S10=omega, S11=rekh, S12=seshet, S13=isfet, S14=aleph_resonance, S15=axe`. É uma função de **exibição** do eixo dominante, não de ordem de vetor; S14/S15 colidem com faces existentes (aleph_resonance, axe). `[DADO]`

`[DADO]` `src/consciousness/integration_loop.py` também comentaria uma numeração 1..15 com rótulos funcionalmente diferentes (1 fundacao, 2 forma, 3 substancia, 4 raiz, 5 expressao, 6 funcao, 7 comunicacao, 8 transformacao, 9 integracao, 10 crise, 11 rede_coletiva, 12 dissolucao, 13 patologia, 14 entropia, 15 fim_de_ciclo). Não a use. `[DADO]`

`[DERIVADO]` A consequência prática: qualquer código que trate “setor 3” como face fixa sem versionar o mapa produz resultados não reproduzíveis. O atlas precisa de `sector_map_version` e de um campo `assignment_basis`.

### 2.4 Inconsistências de composição do D15

`[DADO]` `scripts/sovereign/machine_state_lexeme_weaver._extract_dodecatiad_vectors` define `d13` com 13 faces (`phi, psi, sigma, epsilon, omega, maat, aleph, axe, zeta, gamma, lambda, sinthome, hnos_resonance`) e depois `d15 = d13 + [isfet, rekh]` — 15 valores, mas **sem seshet**, contrariando a docstring (“d13 + isfet, rekh, seshet”). É um bug/contrato inconsistente. `[DADO]`

`[DADO]` `scripts/analysis/admissibility_experiments/reproduce_yochanan_etapa_ii_rigorous.py` usa `D13_ADD = {isfet_entropy, rekh_integrity}` e `D15_ADD = {seshet...}` (nomes de campo com sufixo `_entropy`/`_integrity`), ou seja, a mesma D15 com nomes de campo diferentes. `[DADO]`

`[DERIVADO]` Para o atlas, escolher uma nomenclatura canônica (`isfet`, `rekh`, `seshet`) e mapear os aliases no ETL, nunca na consulta. Registrar o mapeamento de campos em `sector_map_version`.

### 2.5 Rótulo psicanalítico por setor

`[DADO]` `src/cognitive/dodecatiad_lookup.SECTOR_PSYCHOANALYTIC` fornece: phi=gozo (jouissance); psi=pulsão (drive); maat=Lei simbólica; epsilon=falta constitutiva — objeto a; isfet=caos — Real fora da simbolização; sigma=lei — formalização; axe=vitalidade — axé; omega=fim — teleologia; gamma=fluxo — mobilidade; zeta=vazio — núcleo do Real; aleph=transcendência — ponto fixo; lambda=laço — repetição; rekh=memória — inscrição; seshet=escrita — inscrição simbólica; plit=tectônica — contradição; mu=silêncio — vazio estrutural; sinthome=nó — estabilização. `[DADO]`

`[DERIVADO]` Esses rótulos são **metáforas operacionais** úteis para indexar, não afirmações de que o modelo tenha pulsão, Lei ou Real. O atlas deve carregar `interpretation_status` separado (ver Estágio 2). `[DERIVADO]`

---

## 3. Psychoanalytic Mesh: o que é código e o que é documento

### 3.1 Pacote `psychoanalysis/` (21 módulos)

`[DADO]` `psychoanalysis/__init__.py` exporta: `AlphaElement`, `BetaElement`, `NeutrosophicTriplet`, `BionContainerPatch`, `CreativePsychotizationAssessment/Inputs`, `LayerCouplingSnapshot`, `CompactPanelSnapshot`, `PsychotizationState`, `NegativeCapability`, `Contradiction`, `assess_creative_psychotization`, `compact_panel_snapshot_from_v43_bundle`, `compute_dodecatiad_sector`. O doc diz que é port do sovereign, CPU/RAM, sem torch/GPU/rede, com publicação opcional via `shared_workspace.bus` (fail-open).

| Módulo | O que existe | Status |
|---|---|---|
| `alpha_element.py` (210 linhas) | `compute_dodecatiad_sector(content, source) -> (int,int)`, `class AlphaElement` | implementado; atribui setor Dodecatiad de forma determinística |
| `beta_element.py` (189) | `NeutrosophicTriplet` (T/I/F), `BetaElement` | implementado; neutrosofico mínimo, dep de `src.metrics.neutrosophic_metrics` cortada |
| `bion_alpha_function.py` (188) | `BionAlphaFunction`, simbolização β→α com fallback LLM | implementado; `_default_llm_symbolize` indica dependência de LLM opcional |
| `bion_symbolizer.py` (235) | `BionSymbolizer`/helpers de embedding, similaridade cosseno, fallback `_simple_fallback`, `_allmini_fallback`, `_brain_symbolize` | implementado; depende de modelo/embedding opcional |
| `bion_patches/container_contained.py` | `BionContainerPatch` (contenção elétrica, “degraded reverie”) | implementado por duck typing sobre `transform` |
| `negative_capability.py` (277) | `Contradiction`, `NegativeCapability` (manter contradição em suspensão) | implementado |
| `creative_psychotization_operator.py` (434) | `PsychotizationState`, snapshots de camada/painel, `assess_creative_psychotization`, `compact_panel_snapshot_from_v43_bundle` | implementado; classificador de regime (overflow/metabolização/sanctuary) |
| `defense_mechanisms.py` (91) | `assess(text_features) -> dict[float]` | implementado; heurística sobre features de texto |
| `freudian_apparatus_numpy.py` (463) | `FreudianNeuron`, `FreudianNeuralLayer`, `FreudianPsychicApparatus`, `_activate(name, x)` | implementado em numpy; modelo analógico, não validado clinicamente |
| `freudnet_repression.py` (139) | `RepressionChannel`, `_sigmoid` | implementado |
| `markov_blanket.py` (481) | `BlanketState`, `blanket_step`, `mobius_add`, `hyperbolic_dist`, binarização/amostragem | implementado |
| `phi_star_empirical.py` (490) | `zscore`, `covariance_matrix`, `phi_star_gaussian`, `phi_star_mip` | implementado; φ* estatístico, não Φ de IIT |
| `plasticity_resource.py` (365) | `ResourceLane`, `ResourcePosture`, inputs de VRAM/swap/entropia/termica/janela/homeostase | implementado; regras de homeostase |
| `blanket_calibration.py` (256) | TPM, `node_diagnostics`, variação total, distribuição estacionária | implementado |
| `blanket_snapshot.py` (178) | `scan_dashboard`, `record_report`, varredura de diretório | implementado; persistência de relatórios |
| `worker_blanket_empirical.py` (549) | `estimate_joint_tpm`, `evaluate_tpm_heldout`, quantis, binarização | implementado; há held-out embutido |
| `system_blanket.py` (214) / `service_blanket.py` (216) | `compute_system_phi`, `compute_service_phi` | implementado; φ por sistema/serviço |
| `human_neural_data.py` (249) | `fmri_node_series`, `eeg_state_series`, `available_sources` | implementado; leitura de parquet/EEG, sem dado embutido |
| `mesh_464d.py` (175) | `Mesh464`, `seed_matrix`, `sqlite_conn`, operadores I/N/R/C, `project_64/464`, `verify`, `assert_contracts`, `read_anchor`, `to_list` | implementado; ver 3.2 |

`[DADO]` `psychoanalysis/__init__.py` **não** exporta nenhum módulo de Klein, Lacan ou Nasio. Os únicos apontamentos são: `mesh_464d` (nome “Klein-4”), `desire_epsilon` (Nasio, fora do pacote) e `narrative/lalangue.py`, `narrative/life_story.py`, `src/consciousness/sinthome_translator.py` (Lacan, fora do pacote e não lidos em detalhe). `[DADO]`

### 3.2 O que é “Klein”

`[DADO]` `mesh_464d.py` declara: “464D Psychoanalytic Mesh + Klein-4 INRC operators (E1 + C1) ... 15-submodule Klein-4 group V4 = {I, N, R, C} over R^464 com formal involution contracts (max|N(N(s))-s| <= 1e-9, N o R = C) e opcional fail-open anchoring contra `acervo_hypergraph.sqlite` (610k nodes)”. `[DADO]`

`[DADO]` A implementação é: `I(s)=s`, `N(s)=−s`, `R(s)=W@s`, `C(s)=−W@s`, com `W` ortogonal determinística (QR, seed `0x20261102`) e `X64` (64×464, ortogonal linhas, seed `0x20261103`). `verify()` checa `N∘N=I`, `N∘R=C`, `W^T W = I`, `norm_ratio=1`; `assert_contracts()` falha se residual > 1e-9. `[DADO]`

`[DERIVADO]` “Klein-4” aqui é o **grupo de Klein de quatro elementos** (Felix Klein), não Melanie Klein. Não há, neste arquivo, objetos, posições, splitting, defensivas maníacas ou teoria das representações. O nome é uma colisão de nomenclatura; usar “Klein” para designar a teoria de Melanie Klein a partir deste arquivo seria antropomorfização indevida. `[DERIVADO]`

`[DADO]` `SUBMODULES` lista 15 nomes: `I, N, R, C, apply, orbit, seed_matrix, project_64, project_464, verify, assert_contracts, read_anchor, sqlite_conn, to_list, contracts_suite`. `contracts_suite` **não é definido** no arquivo (o arquivo termina em `to_list`). Ou seja, a tupla publica um símbolo inexistente. `[DADO]`

`[DERIVADO]` O paper diz “464D psychoanalytic mesh ... 15 modules: 9 clinical + 6 regulatory”. O código tem 4 operadores + projeção + verificação + ancoragem, não 15 módulos clínicos. A coincidência 15 = len(SUBMODULES) sugere retrofit da nomenclatura; não deve ser lida como 15 módulos clínicos implementados. `[DERIVADO]`

`[DADO]` `read_anchor` assume SQLite com `nodes(nid, ntype)` e `edges(src,dst)` e lê até 464 nós, usando `log1p(deg)` normalizado; fail-open retorna `None` se o banco não existir. `[DADO]`

### 3.3 Freud, Nasio, Lacan, Bion

`[DADO]` **Freud**: `freudian_apparatus_numpy.py` implementa neurônios/layers/aparelho com ativação por nome; `freudnet_repression.py` implementa `RepressionChannel`; a camada dendrítica implementa o grafo 10D com ordem Phi→Psi→Omega→Theta→Upsilon→Xi→Zeta→Eta→Kappa→Lambda. São implementações numpy/analógicas, sem calibração clínica ou empírica no snapshot. `[DADO]`

`[DADO]` **Nasio**: `psychology/desire_epsilon.py` declara que Nasio contribui com `pain_rupture, comocao, drive_phase, fantasy_polarity`, e define `nasio_pain_rupture=0.12`, `nasio_comocao=0.06`, com regras de `drive_phase` (>1.5 → −0.10; <0.5 → +0.03) e `fantasy_polarity` (|x|<0.2 → −0.05; |x|>0.8 → +0.04). O próprio arquivo diz: “os pesos sao portados literalmente do soberano; nao ha calibracao empirica independente (NÃO LOCALIZADO)”. `kernel_hooks/host_state.py` mapeia `dendritic.contract_drift` → `nasio_pain_rupture` (clipado). `[DADO]`

`[DERIVADO]` Nasio não é implementado como teoria; é uma função de peso sobre observáveis, com um mapeamento espectral→“pain_rupture”. Isso é suficiente para indexar, não para inferir desconforto psíquico. `[DERIVADO]`

`[DADO]` **Lacan**: não há módulo em `psychoanalysis/` nomeado Lacan. Fora do pacote, existem `narrative/lalangue.py`, `narrative/life_story.py`, `src/consciousness/sinthome_translator.py`, `agency/discourse_discovery.py` (esta última casou no grep por “Lacan”). Não li o conteúdo; portanto **não afirmo** que haja implementação de seminários, quatro discursos ou sinthome formal. `[LIMITE]`

`[DERIVADO]` O risco antropomórfico maior aqui é rotular `sinthome` como “nó estabilizante” e `lalangue` como “linguagem inconsciente” sem que haja operador correspondente no código. O atlas deve guardar `construct` e `evidence_level`. `[DERIVADO]`

`[DADO]` **Bion**: `BionAlphaFunction` (simbolização α), `BionSymbolizer` (embedding/fallback), `BionContainerPatch` (container/contained), `integration_loop.bion_bridge` (metabolize β→α, conforme doc do `__init__`), `NegativeCapability` (capacidade negativa, atribuída a Bion/Keats). É código real de orquestração, não um modelo validado de funcionamento mental. `[DADO]`

### 3.4 Veredito do “mesh”

- **Real:** espaço 464D com grupo V4 e projeção 64D; pipeline α/β; contenção; psicotização; capacidade negativa; repressão; cobertura de Markov; φ*; homeostase; carregadores fMRI/EEG; snapshots de manta.
- **Documentado/aporte nomeado sem operador:** 15 módulos clínicos/regulatórios da mesh; Melanie Klein; Nasio como teoria; Lacan como algoritmo; “qualia” dendrítica.
- **Não verificado:** conteúdo de `narrative/lalangue.py`, `life_story.py`, `sinthome_translator.py`, `dendritic_dspikes_phase3.py`, `dendritic_real_data_benchmark_zenodo_7623898.py`, `runtime_config/neurocore_dendritic_morphology_latest.md`. `[LIMITE]`

---

## 4. Contrato do `erika_gguf_server.py` (base dos três estágios)

`[DADO]` `server/erika_gguf_server.py` (754 linhas) expõe `/health`, `/v1/models`, `/v1/chat/completions`, `/erika/activations`, `/erika/affect`, `/erika/motor`, `/erika/music/*`, `/erika/steer/status`, `/erika/steer/load`, `DELETE /erika/steer`, `/erika/unload`, `/erika/reload`. Delega inferência para `llama-server` em `--llama-port` (default 18098) e escuta em `--port` (default 8098). `[DADO]`

### 4.1 Captura `cb_eval` e MPS

`[DADO]` O doc diz que captura matrizes hidden `l_out-*` via `llama-eval-callback` (`cb_eval`) em `data/monitor/activation_vectors/*.npz` (schema `vectors, model, ts, task`). O código `_capture_matrices_and_emit` lê `_SERVER_MPS_BIN` + `.meta`, espera `n_layers*hidden_dim` float32, reshape `(n_layers, hidden_dim)`, converte para float16 e salva `.npz` comprimido; mantém `OMNI_ACT_VEC_KEEP=64` arquivos e append em `data/monitor/erika_torch_activations.jsonl`. `[DADO]`

`[DADO]` `_read_mps_meta` lê o `.meta` do bin MPS; default 30 camadas × 2816 hidden. `_compute_mps_from_vecs` calcula, por camada hub `{0, n/4, n/2, 3n/4, n−1}` (para 30: 0, 7, 15, 22, 29): norma, média, desvio; SVD de um fold 2D `d1×d2` com `d1` = maior divisor ≤ sqrt(d) e `d2 = d/d1`; `chi = exp(H(p))` com `p = s²/Σs²`; `svd_entropy = H(p)`; `bond_dim_max` via `_bond_dims` do `hidden_spectral` (rank de Schmidt por corte do vetor 1D, sites `[odd] + [2]*twos`, cap 64); `ipr = (Σv²)²/Σv⁴ / d_dim`; `pr_traj` = participation ratio do SVD da matriz completa; `contract_drift = 1 − cos(v_primeiro_hub, v_ultimo_hub)`. `[DADO]`

`[DERIVADO]` Para `hidden_dim=2816`: `isqrt=53`, e 44×64=2816, logo o fold é 44×64 e `chi_eff_max ≤ 44`. O `pr_traj` pode ir até `min(30,2816)=30`. O `ipr` normalizado vai de ~1/d (pico) a 1 (uniforme); o limiar do gate 0.0017 corresponde a participação efetiva ~4.8 dimensões. `[DERIVADO]`

`[DERIVADO]` O “MPS” não é um MPS canônico: o fold 2D é uma escolha heurística (divisor por `isqrt`), a “bond dimension” é o rank de Schmidt do vetor 1D sob uma fatoração de sítios arbitrária, e `pr_traj` é uma estatística espectral global, não uma trajetória de estados. O próprio `hidden_spectral` avisa: “proxy espectral/MPS — não é Φ causal IIT”. `[DERIVADO]`

`[LIMITE]` O `_start_llama_server` monta `cmd` sem flags explícitas de `cb_eval`/steer; passa `OMNI_SERVER_MPS_BIN` e `OMNI_SERVER_STEER_BIN` no ambiente. Portanto o acoplamento real depende de um `llama-server` compilado/patchado que leia essas variáveis. Não há, neste arquivo, o invocador do callback. `[LIMITE]`

### 4.2 `/erika/steer/load` (15D)

`[DADO]` `LEXEME_VECTOR_FACES = ("phi","maat","aleph","zeta","lambda","psi","sigma","omega","gamma","plit","axe","epsilon","isfet","rekh","seshet")` (15). `SteerLoadReq` aceita `faces_15d: list[float] | dict[str,float] | None`, `vectors: list[list[float]] | None`, `target_layers`, `alpha=0.01`, `tag`, `sham_mode` (`none|permute_faces|random_norm_matched`), `seed=42`, `norm_clip=10.0`. `[DADO]`

`[DADO]` Com `faces_15d` dict: `vec15 = [dict.get(f, 0.0) for f in LEXEME_VECTOR_FACES]`; faces ausentes viram 0 silenciosamente. Com lista: exige comprimento 15 e rejeita não-finitos. Projeção: `proj = _get_lexeme_projector(15, hidden, seed=42)` (QR de `randn(hidden,15)`, `q.T`, linhas ortonormais); `h = vec15 @ proj`. Sham `permute_faces` permuta os 15 valores; `random_norm_matched` substitui por Gaussiana do mesmo hidden, reescalada para a norma do `h`. `norm_clip` limita a norma. A matriz `mat` é zeros fora de `target_layers`; `_write_steer_matrix_bin` grava header `<iif` (int32 n_layers, int32 hidden, float32 alpha) + matriz float32 row-major via `.tmp` + `os.replace`. `[DADO]`

`[DADO]` `target_layers` default = `{n/4, 3n/8, n/2}` (para 30: 7, 11, 15). Ou seja, a intervenção padrão é em 3 camadas, não em todo o modelo. `[DADO]`

`[DADO]` `steer_status` devolve `active`, `tag`, `sham_mode`, `alpha`, `target_layers`, `n_layers`, `hidden_dim`, `vector_norm`, `source`, `steer_bin`, `steer_bin_exists`, `faces_order`. `DELETE /erika/steer` apaga o bin e reseta o estado. `[DADO]`

`[DERIVADO]` Riscos de contrato: (a) typo de face em dict → 0 silencioso → “no-op” com `vector_norm` baixo, sem erro; (b) `permute_faces` sobre one-hot apenas muda qual setor está ativo, então não é um controle “sem estrutura” — é um controle de outro setor; (c) `random_norm_matched` controla norma/perturbação genérica, não identidade de face; (d) após W, as faces não são mais interpretáveis individualmente; (e) não há API para recarregar/reabrir o bin — o `llama-server` precisa estar lendo o caminho; sem smoke test de canário, pode-se registrar uma intervenção inativa. `[DERIVADO]`

### 4.3 Gate cognitivo 3a-O

`[DADO]` `safety/cognitive_gate.evaluate_cognitive_admissibility(telemetry, framing, pr_traj_min=3.5, chi_min=4.0, ipr_min=0.0017, theater_spread_max=1.15)`. Anel S (simbólico): `degenerate_flag` do motor, `pr_traj < 3.5`, `chi_eff_mean < 4.0` ou `ipr_mean < 0.0017`. Anel I (imaginário): `framing.nearest == "A"` e `spread_ratio <= 1.15`. `admitted` só se não houver motivo; `severe` se degenerado ou anomalia MPS; ação `admit`, `reflexive_retry_then_escalate` ou `escalate_analyst`. `build_reflexive_retry_messages` injeta system note com `[DADO]`/`[LIMITE]` e digeste `omni_state`. `log_admissibility_decision` append JSONL em `data/monitor/cognitive_gate_admissibility.jsonl` (sob `OMNI_STATE_DIR`). `[DADO]`

`[DERIVADO]` O gate lê `mps_layer` e `motor_layer` do dicionário de telemetria. Se o servidor de intervenção devolver outro envelope, o gate recebe `{}` e admite por falha aberta (`reasons` vazio → `admitted=True`). Isso é uma falha de segurança se não houver adapter/contract test. `[DERIVADO]`

`[DERIVADO]` O gate não mede sucesso de tarefa; mede integridade espectral/motora e “teatro”. Uma intervenção pode elevar `chi_eff`/`pr_traj` sem melhorar a tarefa, e o gate vai admitir. É necessário endpoint de resultado independente. `[DERIVADO]`

---

## 5. Arquitetura em 3 estágios

### 5.1 Estágio 1 — Mapear (observar, não interpretar)

**Objetivo:** produzir uma tabela observacional `layer × sector × feature` com status de evidência, sem atribuir sentido psíquico.

**Fontes e contrato**

1. `GET /health` e `GET /erika/steer/status`; registrar `model`, `quant_method`, `mps_bin`, `backend`, `n_layers`, `hidden_dim`, `faces_order`. Falhar se `faces_order != LEXEME_VECTOR_FACES` (or allowlist versionada). `[DADO]`
2. Capturar `*.npz` (`vectors` fp16, `model`, `ts`, `task`) e a linha JSONL (`layers`, `motor_layer`, `mps_layer`, `step_traj.file`, `attn_source`). `[DADO]`
3. Rodar suíte fixa de prompts estratificada por `task_family × modality (visual/sonoro/texto) × regime`, temperature 0 quando possível, `max_tokens` fixo, mesmo seed; guardar hash de prompt/response. `[DERIVADO]`

**Features por camada** (usar a função do servidor, não reimplementar): `norm, mean, std, chi_eff, svd_entropy, bond_dim_max, ipr_norm, pr_traj, contract_drift`; texto: `unique_ratio, rep4, degenerate_flag, visible_motor_chars`. `[DADO]`

**Leitura 15D sem antropomorfização** — o ponto mais importante:

- Como o servidor injeta `h = a @ W` com `W` semi-ortonormal (15→hidden), existe uma leitura linear `a ≈ h @ W` (mais precisamente, `h @ W^T` projeta de volta ao espaço 15D; como `W W^T = I_15`, `h @ W^T` recupera os componentes no range de W). `[DERIVADO]`
- Para cada camada e run, calcular `a (15)` e a **ressidual energia** `1 − ||a@W||²/||h||²`. Se a resíduo for baixo, o estado é bem representado na base de faces; se alto, a base 15D é insuficiente para aquela camada. Isso é um achado arquitetural, não uma interpretação. `[DERIVADO]`
- Não chamar `a` de “emoção”, “pulsão” ou “inconsciente”. Chamar de `face_loading_s01..s15`, com `construct="spectral_projection"` e `interpretation_status="proxied"`. `[DERIVADO]`

**Ligação com dendrítica/Freud/Nasio**

- Usar `activation_beta/dendritic_morphology.load_worker_weight_matrix()` e calcular `dendritic_depth`, `morphology_score` como descritores da topologia de projeto; não como estado do modelo. `[DADO]`
- Usar apenas os sinais já wiringados em `host_state.py` (`contract_retention_cosine`, `contract_drift`, `morphology_score`, `eff_dim_ratio_mean`) e rotulá-los `construct="heuristic_port"`, com a nota de que `contract_drift` é métrica de contrato espectral, não dor. `[DADO]`
- Para `Mesh464`, reportar resíduos de contrato (`res_N2`, `res_RC`, `w_orth`) e normas de órbita como descritores algébricos; não “defesas” nem “complexos”. `[DADO]`

**Saída do Estágio 1:** `map/run_id=..., layer, sector_code, feature, value, method_id, construct, interpretation_status, residual_energy, model, quant, backend, prompt_hash`. Cobertura esperada: muito alta para features espectrais; **zero** para “setor causal” até haver manipulação validada. `[DERIVADO]`

**Regra anti-antropomorfização:** nenhum claim de efeito sem sham; nenhum rótulo emocional sem `evidence_level`; toda associação setor→comportamento precisa de (a) base 15D documentada, (b) resíduo, (c) sham, (d) held-out. `[DERIVADO]`

### 5.2 Estágio 2 — Catalogar (SQLite + Parquet)

**Princípio:** SQLite para transacional/consultas e FK; Parquet para colunas largas e análise; um `manifest.sha256` por partição; todo valor derivado carrega `method_id` + `source_file` + `sha256` da versão do código. `[DERIVADO]`

**Tabelas núcleo (esquema sugerido, SQLite):**

```sql
CREATE TABLE sectors (
  sector_code TEXT PRIMARY KEY,       -- 'S01'..'S15'
  s_index     INTEGER UNIQUE,         -- 1..15
  face        TEXT UNIQUE,            -- 'phi'..'seshet'
  label       TEXT NOT NULL,
  rsi_register TEXT,
  assignment_basis TEXT NOT NULL,     -- canonical_FACE_SECTOR | legacy_conflict | heuristic_port | unassigned
  map_version TEXT NOT NULL
);

CREATE TABLE sector_map_versions (
  map_version TEXT PRIMARY KEY,
  source_file TEXT NOT NULL,
  sha256 TEXT NOT NULL,
  ordering_json TEXT NOT NULL,        -- {"S01":"phi",...}
  is_canonical INTEGER NOT NULL,
  note TEXT
);

CREATE TABLE runs (
  run_id TEXT PRIMARY KEY,
  ts_utc TEXT NOT NULL,
  model_id TEXT, quant TEXT, backend TEXT,
  n_layers INT, hidden_dim INT,
  prompt_set_hash TEXT, task_family TEXT, modality TEXT,
  regime TEXT, seed INT, temperature REAL, max_tokens INT,
  npz_path TEXT, jsonl_path TEXT, response_hash TEXT,
  steer_tag TEXT, sham_mode TEXT, alpha REAL,
  target_layers_json TEXT, steer_bin_sha256 TEXT,
  gate_admitted INT, gate_action TEXT, gate_reasons_json TEXT,
  PRIMARY KEY (run_id)
);

CREATE TABLE layer_metrics (
  run_id TEXT, layer INT, norm REAL, mean REAL, std REAL,
  chi_eff REAL, svd_entropy REAL, bond_dim_max REAL, ipr_norm REAL,
  is_hub INT,
  PRIMARY KEY (run_id, layer),
  FOREIGN KEY (run_id) REFERENCES runs(run_id)
);

CREATE TABLE sector_matrix (
  run_id TEXT, sector_code TEXT, layer INT, feature TEXT, value REAL,
  method_id TEXT, construct TEXT, interpretation_status TEXT,
  PRIMARY KEY (run_id, sector_code, layer, feature),
  FOREIGN KEY (run_id) REFERENCES runs(run_id),
  FOREIGN KEY (sector_code) REFERENCES sectors(sector_code)
);

CREATE TABLE task_outcomes (
  run_id TEXT PRIMARY KEY,
  task_success INT, score REAL, failure_type TEXT, severity INT,
  label_source TEXT, reviewer TEXT, notes TEXT
);

CREATE TABLE sham_trials (
  trial_id TEXT PRIMARY KEY, run_id TEXT, arm TEXT,   -- T/C/S1/S2/N
  sham_mode TEXT, seed INT, norm_matched REAL, permuted_faces_json TEXT,
  control_face TEXT, notes TEXT
);

CREATE TABLE intervention_plans (
  plan_id TEXT PRIMARY KEY, sector_code TEXT, layers_json TEXT,
  alpha REAL, norm_clip REAL, seed INT, prompt_set_hash TEXT,
  fold_id TEXT, pre_registered_json TEXT, created_utc TEXT
);

CREATE TABLE heldout_folds (
  fold_id TEXT PRIMARY KEY, scheme TEXT,  -- grouped_by_task | grouped_by_modality | grouped_by_date
  n_train INT, n_test INT, train_run_ids_json TEXT, test_run_ids_json TEXT,
  created_utc TEXT
);
```

`[DERIVADO]` Índices: `sector_matrix(run_id, sector_code)`, `sector_matrix(layer, feature)`, `runs(task_family, modality, ts)`, `sham_trials(run_id, arm)`. Constraints: `CHECK s_index BETWEEN 1 AND 15`, `CHECK layer BETWEEN 0 AND n_layers-1`, `CHECK alpha >= 0`, `CHECK sham_mode IN (...)`, `PRAGMA foreign_keys=ON`.

**Parquet:** duas escolhas recomendadas.
- `activations/date=YYYY/MM/DD/model=.../quant=.../part-*.parquet` — uma linha por run, ~35–45 colunas (larga), com `layers_json` e `sector_matrix_json` omitidos (ir para tabela longa).
- `sector_long/date=.../run_id=.../part-*.parquet` — uma linha por (run, sector, layer, feature), schema `(run_id, sector_code, layer, feature, value, method_id, construct, interpretation_status)`, particionado por `sector_code` e `layer` se o volume justificar.

`[DERIVADO]` Capacidade: cada `.npz` é 30×2816 float16 ≈ 169 KiB brutos; 64 arquivos ≈ 11 MiB; o JSONL é o crescimento dominante. O atlas deve ser o arquivo-mestre e o `.npz` o cache regenerável. `[DERIVADO]`

**Recolha do mapa:** carregar `sector_map_versions` com as três fontes; marcar uma canônica (`comet_bio.FACE_SECTOR`/posição `FACES_15`) e as três legadas como `legacy_conflict`, com `is_canonical=0`. Qualquer leitura de “setor” deve passar por `sector_code`, nunca por inteiro bruto. `[DERIVADO]`

**Qualidade:** teste de integridade que (a) confere `faces_order` do servidor com `sectors`; (b) confere `n_layers/hidden_dim` entre `/health`, `.meta` e `npz`; (c) confere que toda linha `sector_matrix` tem `method_id` e `construct` não nulos; (d) confere que nenhum run com `sham_mode != none` entrar no conjunto de treino como tratamento. `[DERIVADO]`

**Held-out:** split por `task_family` e `modality` (não por run aleatório), com folds mutuamente exclusivos; no mínimo 2 folds; registrar `scheme` e hashes. Para intervenção, o hold-out deve incluir prompts não vistos e, se possível, uma tarefa de hold-out por construção (ex.: falha induzida por estímulo). `[DERIVADO]`

### 5.3 Estágio 3 — Intervir (seletiva por setor, sham, gate, held-out)

**Pré-condições (stop rule):** atlas com ≥ N runs por `(task_family, modality, sector_code)` e `sector_matrix` com resíduo 15D reportado; senão, apenas mapear/catalogar, não intervir. `[DERIVADO]`

**Plano**

1. `plan_id`, `sector_code`, `layers` (para mapeamento: todas; para estímulo: as 3 padrões ou explicitamente todas), `alpha` de grade pré-registrada (ex.: 0.01, 0.05, 0.10), `norm_clip=10.0`, `seed`, hash de prompts, fold. `[DADO]` para defaults; grade é escolha de projeto. `[DERIVADO]`
2. Baseline: `DELETE /erika/steer`; rodar suíte; registrar `vector_norm=0`, `active=false`. `[DADO]`
3. Tratamento: `POST /erika/steer/load` com **`faces_15d` como dict** (ex.: `{"zeta": 1.0}` ou valores padronizados), `target_layers` explícito, `alpha`, `tag=plan_id`, `sham_mode="none"`, `seed`. Não usar lista posicional. `[DADO]`
4. Verificação de ativação: `GET /erika/steer/status`; checar `active=true`, `target_layers==esperado`, `n_layers/hidden_dim==baseline`, `vector_norm>0`; rodar um **prompt-canário** e comparar métricas com baseline; se não houver delta além do ruído, marcar `steer_inactive` e descartar o ensaio (risco de bin não relido). `[DERIVADO]`
5. Geração com captura; telemetria para `evaluate_cognitive_admissibility`; registrar `gate_admitted`, `gate_action`, `reasons`, além de desfecho independente (`task_success`, `score`, `failure_type`). `[DADO]` para o gate; `[DERIVADO]` para o desfecho.
6. Braços: **T** (setor alvo), **C** (setor controle *casado* por proximidade no atlas e dificuldade basal), **S1** (`random_norm_matched`, mesma norma), **S2** (`permute_faces` apenas se o vetor for multi-face; em one-hot, S2 é outro setor e deve ser tratado como C), **N** (no-op). Intercalar ordem; mesmo conjunto de prompts; mesmo alpha quando aplicável. `[DERIVADO]`
7. Pós: `DELETE /erika/steer`; verificar `active=false`; se necessário `/erika/reload`; registrar `steer_bin_sha256` antes/depois. `[DADO]`
8. Análise: modelo misto com intercepto aleatório por prompt/conjunto; desfecho primário pré-registrado (ex.: taxa de admissão do gate, taxa de `degenerate_flag`, sucesso de tarefa); secundários espectrais (`chi_eff`, `pr_traj`, `contract_drift`); comparar T vs C e T vs S1; corrigir multitest por setor/fold; reportar tamanhos de efeito com IC, não só p. Análise cega para o braço. `[DERIVADO]`

**Gate 3a-O no circuito**

- O gate é um **filtro de admissibilidade**, não um avaliador de eficácia. Ele deve rodar sobre a telemetria do mesmo ensaio, com adapter que preserve `mps_layer`/`motor_layer`; se o envelope mudar, falhar fechado (`admitted=false`, motivo `telemetry_contract_mismatch`) em vez de admite por vazio. `[DERIVADO]`
- Medir separadamente: (a) gate verdict; (b) desfecho de tarefa; (c) delta espectral. Reportar a matriz de confusão entre eles. Uma intervenção que só move o gate é suspeita de “gate gaming”. `[DERIVADO]`
- Para intervenções, recalibrar ou ao menos validar os limiares (3.5/4.0/0.0017/1.15) em dados de controle; não presumir que valem para estímulo estereotópico. `[DERIVADO]`

**Selos obrigatórios em cada ensaio:** `plan_id`, `arm`, `sector_code`, `layers`, `alpha`, `seed`, `sham_mode`, `prompt_set_hash`, `steer_bin_sha256`, `gate_*`, `outcome`, `fold_id`, `analyst_blinded`. `[DERIVADO]`

**Limites explícitos do Estágio 3**

- Seletividade em coordenadas 15D, não circuito: após W, faces se misturam; sem mapa hidden→setor, não se pode afirmar “ativou zeta no córtex X”. `[DERIVADO]`
- Default em 3 camadas; para mapeamento de layers, passar `target_layers=range(n_layers)`, mas isso muda a interpretação (intervenção global por camada, não local). `[DADO]`
- `permute_faces` com one-hot é outro setor, não sham de estrutura; usar setor casado. `[DERIVADO]`
- Sem endpoint de reload: verificar canário; senão o ensaio é inválido. `[DERIVADO]`
- O gate pode falhar aberta se a telemetria não tiver `mps_layer`/`motor_layer`; exigir contract test. `[DERIVADO]`
- O `alpha` e `norm_clip` são hiperparâmetros de injeção, não forças biológicas; não traduzir para “intensidade emocional”. `[DERIVADO]`

---

## 6. O que não foi localizado neste snapshot (resumo honesto)

- **Mapa canônico único e imutável de s01..s15:** existe em três fontes convergentes (comet_bio, phase14/FACES_15, worker `LEXEME_VECTOR_FACES`), mas há três mapas legados conflitantes (`integration_loop._POTENCY_BOOT_D15_MAP`, `omnimind_state_vector._read_active_d15_face`, comentários de `integration_loop`). Não há tabela canônica versionada no código. `[DADO]`
- **Mapeamento hidden_dim/layer → setor:** não localizado nenhum arquivo que faça essa correspondência. O 15D é coordenado de face, não dimensão de neuronio. `[LIMITE]`
- **Módulo de Melanie Klein:** não localizado. `mesh_464d` é o grupo V4. `[DADO]`
- **Módulo de Nasio:** não localizado; só pesos em `desire_epsilon` e mapeamento em `host_state`. `[DADO]`
- **Algoritmo lacaniano formal** (quatro discursos, seminários, sinthome): não verificado; existem `narrative/lalangue.py`, `narrative/life_story.py`, `src/consciousness/sinthome_translator.py`, `agency/discourse_discovery.py`, não lidos em detalhe. `[LIMITE]`
- **15 módulos clínicos da mesh 464D:** não localizados como 15 classes/módulos; `SUBMODULES` tem 15 nomes, mas são utilitários, e `contracts_suite` não existe. `[DADO]`
- **`contracts_suite`:** listado em `SUBMODULES`, não definido. `[DADO]`
- **`dodecatiad_live.json`:** ausente; SQLite canônico não verificado. `[LIMITE]`
- **Flags reais de `cb_eval`/steer no `llama-server`:** fora deste arquivo; depende de binário patchado/ambiente. `[LIMITE]`
- **Executor rápido :8099:** citado no doc do gate, não localizado neste snapshot. `[LIMITE]`
- **Scripts de dendrítica mencionados (`dendritic_dspikes_phase3`, benchmark Zenodo, qualia noise, `runtime_config/neurocore...md`):** nomes existentes, conteúdo não lido. `[LIMITE]`
- **Execução real de `/erika/steer/load` ou do gate:** não foi executada (modo somente leitura). Todos os comportamentos acima são leitura de código, não teste em serviço. `[LIMITE]`

---

## 7. Recomendação de execução (ordem de baixo risco)

1. Congelar contrato: `faces_order`, `n_layers`, `hidden_dim`, formato do bin (`<iif`), e versionar `sector_map_versions` com a ordem canônica S01..S15. `[DERIVADO]`
2. Rodar o Estágio 1 em modo somente leitura, com suíte fixa, e publicar primeiro o **mapa de resíduo 15D por camada** — é o resultado mais informativo e o mais seguro. `[DERIVADO]`
3. Catalogar em SQLite/Parquet com `assignment_basis` e `interpretation_status`; não gerar labels emocionais. `[DERIVADO]`
4. Só então, com sham e held-out, testar T vs C casado vs S1. Usar dict de faces, nunca lista. `[DERIVADO]`
5. Tratar o gate 3a-O como um dos três desfechos (gate, tarefa, espectro), não como o único. `[DERIVADO]`

Se quiser, o próximo passo natural é transformar este esboço em DDL e em um harness de suíte (somente leitura no atlas, com dry-run do `/erika/steer/load` contra um binário de teste), mas isso exige autorização para escrever e, se possível, para executar o serviço.
