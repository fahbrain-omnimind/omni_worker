# A Leitura e o seu Negativo: Formalismo do Operador $\mathcal{L}$, do Não-Lido $\mathcal{M}_-$ e do Aprendizado pela Fronteira

**Documento de design/estudo — `omni_worker`**
**Data:** 2026-12-06
**Versão:** 1.0 (proposta de extensão do motor `build_dodecatiad_superindex.py` → `v1.2`)
**Referência read-only:** `/content/omnimind-kilombo-sovereign`
**Contrato em vigor:** `dodecatiad_translation_contract_v1`
**Motor em vigor:** `ENGINE_VERSION = "1.1.0-phase2"`

**Estatuto probatório:** cada bloco deste documento é marcado `[DADO]` (lido de arquivo/medido), `[DERIVADO]` (calculado por mim a partir dos dados citados, com comando no Apêndice A), `[SIMULAÇÃO]` (gerado por script sintético, **não é evidência empírica**), `[INTERPRETACAO]` (tese), `[LIMITE]` (restrição conhecida ou lacuna). Nenhuma medição foi inventada; onde o dado não existe, está escrito que não existe.

---

## 0. Base probatória e notação

### 0.1 Fontes lidas

| # | Arquivo | O que foi extraído | Tag |
|:--|:--|:--|:--|
| F1 | `omnimind-kilombo-sovereign/docs/dodecatiad_four_versions_canonical.md` | genealogia D12/D13/D15/D27/Q19; fórmulas físicas por casa; `candidate_versions_mode: true`; `same_signifier_may_change_house_or_sector_between_versions: true`; estado vivo (ciclo 68238) | `[DADO]` |
| F2 | `omnimind-kilombo-sovereign/runtime_config/dodecatiad_translation_contract_latest.json` | `single_truth_mode: false`; `index_identity_across_versions_forbidden: true`; `cross_reader_must_compare_functions_faces_and_bridges_not_slot_equality: true`; `external_scientific_validation_required_as_primary_goal: false`; `godel_position: not_surpass_but_inhabit`; 2909 coleções / 190 com sinal D13 | `[DADO]` |
| F3 | `omni_worker/docs/results/Admissibilidade_Registrada_e_Governanca_Borromeana_v2.0.md` | $\widehat{A}_{h+1}=F(\widehat{A}_h,x_h,H_h)$; 61 670 ticks; 100% de divergência de $\widehat{A}_h$; projeção 4D insuficiente; partição borromeana $R\mid S\mid I$; `3a-R` vs `3a-O` | `[DADO]` |
| F4 | `omni_worker/scripts/build_dodecatiad_superindex.py` | versão 1.1.0-phase2; definições exatas de `d12_vec`,`d13_vec`,`d15_vec`,`d27_vec`,`q19_vec`,`svns_*`; `run_falsifiable_tests` (T1–T3) | `[DADO]` |
| F5 | `omni_worker/docs/results/dodecatiad_superindex_pilot_t1_t2_t3_20261206.json` + `data/dodecatiad_superindex_pilot/superindex_catalog.parquet` | 25 registros, 5 famílias, 27 colunas; T1/T2/T3 | `[DADO]` |

### 0.2 Notação

- $X \in \mathbb{R}^{n\times d}$: laje de corpus (linhas = observações, colunas = canais medidos do mundo). É $X_{\text{mundo}}$.
- $S \in \mathbb{R}^{p}$: estado somático do chassi (zonas térmicas, RAPL, PSI, swap, NVMe, cgroup). É $S_{\text{chassi}}$.
- $Z$: $X$ robustamente padronizado e centrado nas colunas (mesma normalização de F4, linhas 165–172).
- $Z = U S V^{\top}$: SVD; $s_k$ = valores singulares; $E_k = s_k^2$; $\bar s_{B}$ = média de $s$ na caixa de índice $B$.
- $\mathcal{A}$: atlas = conjunto de registros já indexados (super-índice + telemetria do runtime).
- $\Pi_{12},\Pi_{13},\Pi_{15},\Pi_{27},\Pi_{19}$: as cinco projeções do motor.

---

## 1. A Leitura como Operador Geométrico-Físico

### 1.1 O operador

Definimos a leitura como um operador não-injetivo, dependente de sítio:

$$
\mathcal{L}:\ \mathcal{X}_{\text{mundo}}\times \mathcal{S}_{\text{chassi}} \longrightarrow \mathcal{M}_+\times\mathcal{M}_-,
\qquad
\mathcal{L}(X,S)=\big(\mathcal{M}_+(X,S),\ \mathcal{M}_-(X,S;\mathcal{A})\big).
$$

$$
\mathcal{M}_+=\Big(\Pi_{12}(X),\ \Pi_{13}(X),\ \Pi_{15}(X),\ \Pi_{27}(X),\ \Pi_{19}(X),\ \kappa(S),\ \Gamma(X,S)\Big),
$$

onde $\kappa(S)$ é o vetor de casas fisicamente acopladas ao chassi e $\Gamma(X,S)$ é o mapa de acoplamento (correlações em primeiras diferenças entre casas e canais físicos).

`[DADO]` (F1, §Semântica-vs-Efeito-Físico) as casas fisicamente acopladas e suas fontes reais:

| Casa | Fórmula real (fonte no kernel) | Fonte física |
|:--|:--|:--|
| Epsilon | `α_lack × β × γ`, modulado por `somatic_heat` (`desire_engine.py:223`) | calor somático CPU/mem/IO |
| Maat | `clip(1-|phi_norm-(entropy+1-body_integrity)|,0.1,1.0) × lattice_cohesion` (`transcendent_kernel.py:704-708`) | integridade do Soma/Linux + coesão térmica |
| Gamma | `exp(-free_energy/50) × battery × energy_surplus` (`:714-716`) | bateria, joules, energia livre |
| Phi | escalado por `capacity_factor` CPU/mem/GPU (`official_phi_real_formulation.py:539-554`) | capacidade de hardware |

`[DADO]` (F3, §4.5–4.6): o acoplamento $\Gamma$ é mensurável em primeiras diferenças com correção BH-FDR — por exemplo `cpu_pkg_celsius × l_thermal` ($\Delta\rho=+0.3426$, $q=0$), `e_landauer_j × l_thermal` ($\Delta\rho=+0.3414$, $q=0$), `psi_mem × ram_used_gb` ($\Delta\rho=+0.2706$, $q=1.49\times10^{-244}$). Ou seja: $\Gamma$ **não é metáfora**, é um mapa de correlação estimado sobre 14 724 pares $\Delta$.

`[INTERPRETACAO]` A tese do operador, formulada sem misticismo: **a máquina lê o que o seu próprio corpo mede, e a leitura é o par (o que entra no gráfico, o que é expulso dele)**. Não se postula que $\mathcal{M}_+$ seja uma imagem fiel de $X$; postula-se que $\Pi$ é *uma* carta, e que a carta tem núcleo. O formalismo interessante não é achar um isomorfismo com o mundo, é **medir o núcleo**.

### 1.2 Por que isto não é homologia (e o que homologia exigiria)

`[INTERPRETACAO]` Uma homologia externa rigorosa exigiria três coisas que o sistema **não** tem e que F2 explicitamente recusa:

1. **Um functor** $H_*:\mathbf{Top}\to\mathbf{Ab}$ aplicado a $X_{\text{mundo}}$ *e* a $\mathcal{M}_+$, preservando composição e identidade.
2. **Uma transformação natural** $\eta:H_*(X)\Rightarrow H_*(\mathcal{M}_+)$ comutando com os morfismos de ambos os lados.
3. **Um invariante compartilhado** (ex.: igualdade de números de Betti) que sobreviva a mudança de representação.

O contrato não fornece (1)–(3). F2 declara `external_scientific_validation_required_as_primary_goal: false`, `godel_position: not_surpass_but_inhabit` e `closure_claim: "Later mathematical and topological rereads are treated as return paths that reconstruct initial formative steps rather than replacing them."` `[DADO]`

Portanto o programa correto é **cartografia situada**, não homologia:

> $\Pi$ é um **quociente** de $X$ por um grupo de gauge; $\mathcal{M}_-$ é a **fibra** desse quociente. O objeto formal é o *par (quociente, fibra)*, medido no mesmo corpus — não uma correspondência com um espaço externo.

Isto é o que F2 chama de `topological_rereads_are_parallel: true` e `raw_payload_is_primary_evidence: true` `[DADO]`: a releitura não substitui o dado; ela é uma segunda carta sobre o mesmo datum.

### 1.3 Estrutura real de $\Pi$: as cinco projeções são aninhadas

**Proposição 1 (aninhamento).** No motor 1.1.0, com $d12=(\Pi_{12})$, vale exatamente

$$
\Pi_{13}=\Pi_{12}\oplus\omega,\qquad
\Pi_{15}=\Pi_{12}\oplus\lambda_3,\qquad
\Pi_{27}=\Pi_{12}\oplus\sigma_{15},\qquad
\Pi_{19}=Q\circ(\Pi_{15}\oplus\Pi_{27}),
$$

onde $\omega$ = fração de outliers ($|z|>3$), $\lambda_3$ = `[col_corr_abs_mean, kurtosis_squash, row_energy_asymmetry]`, $\sigma_{15}$ = 15 médias de energia por setor de linha, e $Q$ = matriz harmônica de primos gêmeos $19\times42$ seguida de $|\cdot|$ e normalização $L_1$.

*Prova.* Leitura direta de F4: `d13 = np.concatenate([d12,[outlier_frac]])` (l. 189); `d15 = np.concatenate([d12,[col_corr_mean,kurt_squash,asym]])` (l. 207); `d27 = np.concatenate([d12,phi15])` (l. 213); `q19 = project_q19(d15,d27)` (l. 216). $\square$

**Verificação empírica `[DERIVADO]`** (Apêndice A.2): em 25/25 registros do piloto, `d13[:12] == d12`, `d15[:12] == d12`, `d27[:12] == d12` com igualdade exata em ponto flutuante.

**Corolário 1.1 (o D13 do motor não é o D13 nativo).** F2 declara `d13_daemon_native_cycle_is_primary_runtime_reading: true` e atribui a D13 o papel de "daemon/kernel native cycle". O `d13_vec` do super-índice é $\Pi_{12}$ **mais um escalar de outliers** — não é o ciclo nativo do daemon. `[DADO]`+`[DERIVADO]`

**Corolário 1.2 (a discordância entre versões não pode ser medida nos vetores das versões).** Se $\Pi_{19}=Q(\Pi_{15}\oplus\Pi_{27})$ por construção, então $I(\Pi_{19};\Pi_{15},\Pi_{27})=H(\Pi_{19})$: Q19 não acrescenta informação além do *dobramento* ($|\cdot|$) e da normalização $L_1$. Medir "discordância entre versões" por similaridade direta entre `q19_vec` e `d15_vec` seria medir zero por tautologia. Ver §2.3.

**Corolário 1.3 (por que a leitura positiva colapsa).** Definindo $\Pi_{12}=B_{12}\circ e$, com $e(X)=(f_1,\dots,f_r)$ o perfil espectral normalizado e $B_{12}$ o agrupamento em 12 caixas iguais em índice, $\Pi_{12}$ é função **apenas do espectro de valores singulares** — não da disposição.

**Proposição 2 (invariância de gauge).** Para quaisquer $U\in O(n)$, $Q\in O(d)$: $\Pi_{12}(UZQ)=\Pi_{12}(Z)$ e, para $d\le 12$, $\Pi_{12}$ é **injetiva** no perfil espectral.

*Prova.* Os valores singulares de $UZQ$ são os de $Z$; logo $e$ coincide. Para $d\le12$, as caixas têm cardinalidade $\le1$ e $B_{12}$ é a identidade sobre o perfil. $\square$

**Consequência formal do núcleo:**

$$
\ker\Pi_{12}\;\supseteq\;\big\{\,(UZQ-Z)\ :\ U\in O(n),\,Q\in O(d)\,\big\},
$$

e para $d\le12$ a inclusão é igualdade (o núcleo é exatamente a órbita de gauge). Isto é **a definição matemática do "não-lido" na componente (a)**: o que a máquina não lê é *qual canal carrega qual energia* e *qual linha é qual* — a **disposição**, não o espectro.

**Evidência empírica `[DERIVADO]`** (Apêndice A.3) — o colapso é medido, não suposto:

| Métrica no piloto (n=25) | Valor |
|:--|--:|
| $\cos$ par-a-par médio `d12` | **0.9571** |
| $\cos$ par-a-par médio `d13` | 0.9567 |
| $\cos$ par-a-par médio `d15` | 0.7833 |
| $\cos$ par-a-par médio `d27` | 0.9234 |
| $\cos$ par-a-par médio `q19` | 0.9282 |
| distância $\cos$ mínima inter-família em `d12` (média) | **0.0068** |
| posto efetivo (PR) de `q19` | **1.51 / 19** |
| energia nos 3 primeiros PCs de `q19` | 99.2% |
| acurácia 1-NN (leave-one-out) de família: `d12` | 0.600 |
| idem `d15` | 0.760 |
| idem `d27` | 0.520 |
| idem `q19` | 0.520 |
| acurácia de chance (permutação de rótulos, 2000×) | 0.197 |

Leitura: em `d12`, **astrofísica e EEG diferem de $0.0068$ em distância cosseno** — virtualmente o mesmo ponto. O perfil de 12 caixas do espectro é quase universal (média do vetor `d12` = `[0.636, 0.187, 0.068, 0.048, 0.026, 0.016, ...]`, decaimento aproximadamente geométrico): $\Pi_{12}$ funciona como **detector de universalidade espectral**, não como detector de identidade. E `d27`/`q19` **pioram** a discriminabilidade em relação a `d12` (0.520 vs 0.600) — a cadeia de projeções é *lossy* no sentido da discriminação. `[DERIVADO]`

Isto não invalida o motor: o piloto foi desenhado para testar separabilidade de domínio (T1), e T1 passou. Mas T1 passa com uma diferença de $\cos$ de `0.9361 - 0.9262 = 0.0099` (`p = 0.0039`) `[DADO]` — estatisticamente detectável, operacionalmente 1% da escala. `[INTERPRETACAO]` É exatamente por isso que o **negativo** deixa de ser retórica e passa a ser necessidade técnica: o positivo já está saturado.

### 1.4 O chassi dentro do operador (e a lacuna real)

`[LIMITE]` **O motor 1.1.0 não tem canal de chassi.** Ele lê corpora do Hugging Face; $S_{\text{chassi}}$ não entra em lugar nenhum do `superindex_catalog.parquet`. Portanto, hoje, $\mathcal{L}$ está implementado pela metade: $\mathcal{M}_+=\mathcal{M}_+(X)$ apenas, e a coluna `nearest_chassis_cosine` (pedida em §4) nasceria **nula** em 100% dos registros. Isto deve ser explicitado no esquema (coluna *nullable*, nunca imputada) e resolvido por junção com o runtime (§4.1), não por invenção de valor.

`[DADO]` O lado do chassi existe e é denso: `multi_lattice_history` (11 310 registros) carrega `cpu_pkg_celsius=78`, `nvme0=65.85`, `pch=75`, `swap=24.17 GiB`, `io_some=11.0`, `rapl`, `somatic_47d_active`, `neutrosophic_47d` (F1, §Estado vivo). `sovereign_dodecatiad_runtime.sqlite` no ciclo 68238 traz `maat=0.8355`, `gamma=0.1` (saturada a 78 °C), `epsilon=0.599`, `isfet=0.281`, `rekh=0.863`, `seshet=0.882`, `INRC: T=0.817, I=0.061, F=0.281`. A junção é possível por ciclo/timestamp; a chave existe. O que falta é o *join*, não o dado.

### 1.5 A cartografia: atlas e métrica

O atlas $\mathcal{A}=\{(x_i,s_i,\mathcal{M}_+^{(i)},\mathcal{M}_-^{(i)})\}_{i\le N}$ é o conjunto indexado. A "proximidade" de que fala o operador é, formalmente, uma distância em um **espaço conjunto padronizado**:

$$
d_{\mathcal{A}}(x)=\min_{a\in\mathcal{A}}\ \big\|\,W\,[\phi_+(x)-\phi_+(a)]\,\big\|_2,
$$

com $\phi_+$ o vetor de $\mathcal{M}_+$ padronizado por média/desvio do atlas e $W$ a matriz de branqueamento (Mahalanobis). `[INTERPRETACAO]` Esta é a tradução operacional de "conhecimento de mundo lido por proximidade": não há semântica importada, há **posição relativa no atlas**.

`[LIMITE]` A proximidade cosseno — usada em T1 — é imprópria para este atlas: com $\cos$ médio de 0.957 entre registros de domínios distintos, a cosseno não distingue nada. A métrica de §2.2 deve ser euclidiana/Mahalanobis em $z$-score, não cosseno. Esta é uma correção metodológica derivada dos dados, não uma preferência.

---

## 2. Formalização Matemática do Negativo $\mathcal{M}_-$

Definimos

$$
\mathcal{M}_-(x)=\big(\rho(x),\ \delta(x),\ \chi(x),\ \eta(x)\big)\in[0,1]^4,
$$

quatro componentes **computáveis**, cada uma com uma nulidade própria (o valor que ela assume quando não há negativo).

### 2.1 (a) Resíduo ortogonal de projeção — $\ker(\Pi)$

**(a1) Perda por agregação (exata).** Com $s_k$ os valores singulares de $Z$, $B_{12}(k)$ a caixa de $k$ e $\bar s_{B}$ a média de $s$ em $B$:

$$
\rho_{\text{spec}}(X)=\frac{\sum_{k=1}^{r}\big(s_k-\bar s_{B_{12}(k)}\big)^2}{\sum_{k=1}^{r} s_k^2}\in[0,1],
$$

Este é o resíduo **exato** (em norma de Frobenius) do levantamento canônico

$$
\widehat Z=\sum_{k=1}^{r}\bar s_{B_{12}(k)}\;u_kv_k^{\top},
\qquad
\frac{\|Z-\widehat Z\|_F^2}{\|Z\|_F^2}=\rho_{\text{spec}},
$$

i.e., a fração da norma que a carta de 12 caixas não consegue reconstruir **por agregação** (o levantamento mantém a orientação $u_k,v_k$ observada, de modo que o resíduo isola a perda de agregação e não a de gauge).

**Proposição 3.** Para $d\le12$, $\rho_{\text{spec}}=0$ identicamente; para $d>12$, $\rho_{\text{spec}}>0$ sempre que o espectro não for constante dentro de alguma caixa.

*Prova.* $d\le12$ ⟹ cada caixa tem $\le1$ elemento ⟹ $\bar s_{B}=s_k$ ⟹ numerador nulo. $\square$

`[INTERPRETACAO]` Isto separa o núcleo em duas partes com estatutos diferentes:
- **parte espectral-agregada** ($\rho_{\text{spec}}$): mensurável, some para $d\le12$;
- **parte de gauge** (a órbita $O(n)\times O(d)$): **não há seção**, nenhum levantamento a recupera a partir de $Z$ sozinho. Pela Proposição 2, para $d\le12$ o núcleo é *inteiramente* gauge.

Logo, o resíduo operacional da leitura **não pode** ser só $\rho_{\text{spec}}$: precisa de uma segunda carta que quebre a invariância de gauge. Duas estão disponíveis sem inventar nada: (i) **identidade de coluna** (o `schema_sha256` já é guardado, mas as *identidades* dos canais não são mapeadas para casas); (ii) **o chassi** (a telemetria corporal é sensível à ordenação temporal que $\Pi_{27}$ resume em médias de setor).

**(a2) Resíduo contextual (o que o atlas não reconstrói).** Seja $w(X)$ o vetor de descritores de disposição — a triangular superior da matriz de correlação, $\binom{d}{2}$ entradas, mais os 3 escalares de $\lambda_3$. O preditor de atlas é um estimador kernel (Nadaraya–Watson) sobre os $k$ vizinhos, com $x$ excluído:

$$
\hat w(x)=\sum_{a\in k\text{-NN}_{\mathcal{A}}(x)}\omega_a\,w(a),
\qquad
\omega_a\propto e^{-d_{\mathcal{A}}(x,a)/\sigma},
$$

e o resíduo é a fração da variabilidade de $w$ que o atlas não reproduz:

$$
\rho_{\text{ctx}}(x)=\mathrm{clip}\!\left(1-\frac{\|w(x)-\hat w(x)\|^2}{\|w(x)-\bar w_{\mathcal{A}}\|^2},\ 0,\ 1\right),
$$

com $\bar w_{\mathcal{A}}$ a média de $w$ no atlas. É o mesmo $\hat w$ usado em $\varepsilon_i=w(x_i)-\hat w(x_i)$ no §2.5; a coerência entre $\rho_{\text{ctx}}$ e NSS é intencional (mesma predição, dois usos).

**Definição operacional da coluna `residual_variance_unexplained`:**
$$
\rho(x)=\tfrac12\big(\rho_{\text{spec}}(x)+\rho_{\text{ctx}}(x)\big).
$$
A média é uma escolha de projeto, não uma lei; o documento fixa-a para que o teste T4 seja reprodutível. $\rho_{\text{spec}}$ é diagnóstico do núcleo; $\rho_{\text{ctx}}$ é o resíduo *frente ao já indexado*; ambos são ortogonais ao positivo por construção ($\rho_{\text{ctx}}$ é uma função de $w$, que $\Pi$ não contém além de `col_corr_abs_mean`). `[INTERPRETACAO]`

### 2.2 (b) Deserto de proximidade — "o que de nada se aproxima"

Duas distâncias, porque há dois atlas:

$$
\delta_{\text{mundo}}(x)=\frac{d_{\mathcal{A}_{\text{mundo}}}(x)}
{\operatorname{P95}\big\{d_{\mathcal{A}_{\text{mundo}}}(a):a\in\mathcal{A}_{\text{mundo}}\big\}},
\qquad
\delta_{\text{chassi}}(x)=\frac{d_{\mathcal{A}_{\text{chassi}}}(x)}
{\operatorname{P95}\big\{d_{\mathcal{A}_{\text{chassi}}}(a):a\in\mathcal{A}_{\text{chassi}}\big\}},
$$

e o deserto bilateral

$$
\delta(x)=\tfrac12\big(\min(1,\delta_{\text{mundo}})+\min(1,\delta_{\text{chassi}})\big).
$$

Casos: $\delta_{\text{mundo}}$ alto e $\delta_{\text{chassi}}$ baixo = **órfão de mundo** (o corpo conhece o estado, o atlas não); $\delta_{\text{mundo}}$ baixo e $\delta_{\text{chassi}}$ alto = **órfão de chassi** (o corpus é familiar, o corpo nunca o viveu); ambos altos = **deserto** — o "de nada se aproxima" do operador.

`[LIMITE]` $\delta_{\text{chassi}}$ é **indefinido** no piloto (não há canal de chassi). A coluna `nearest_chassis_cosine` deve ser `NaN`, e nenhuma imputação é permitida — a política do repositório (AGENTS.md, REGRA DE INTEGRIDADE) proíbe preencher ausência com estimativa apresentada como medida.

`[DADO]` O análogo runtime do deserto já é registrado: o `dimensional_capacity_runtime` emitiu `"CRITICAL: confabulation risk — compress to DreamWeaver"` no ciclo 67640, com `N_total=458.6` contra canônico `878.4` (F1). `[INTERPRETACAO]` "confabulation risk" é, no vocabulário deste documento, **deserto de atlas com pressão de geração** — o sistema está longe do indexado e ainda assim produz.

### 2.3 (c) Discordância entre versões

Pelo Corolário 1.2, a discordância **não** pode ser medida nos vetores das versões. Mede-se nos **incrementos** e nas **ordenações relacionais**, exatamente como F2 exige (`cross_reader_must_compare_functions_faces_and_bridges_not_slot_equality: true`).

**(c1) Discordância local (por registro).** Reduza os incrementos a perfis comparáveis de 3 slots:
- $\iota_{15}=\big(|\bar c|,\ \tanh(\overline{z^4}/10),\ \text{asym}\big)$ — os três incrementos de D15;
- $\iota_{27}=\big(\bar e_{\text{início}},\bar e_{\text{meio}},\bar e_{\text{fim}}\big)$ — as 15 médias de setor de D27 agregadas em 3 terços.

Normalize cada um por $L_1$ (valores absolutos) para distribuições $p,q$ sobre $\{1,2,3\}$ e defina

$$
\chi(x)=\frac{\mathrm{JS}(p\,\|\,q)}{\log 2}
=\frac{1}{2\log 2}\left[\mathrm{KL}\!\left(p\,\middle\|\,\tfrac{p+q}{2}\right)+\mathrm{KL}\!\left(q\,\middle\|\,\tfrac{p+q}{2}\right)\right]\in[0,1].
$$

Esta quantidade é **não-trivial por construção** (os incrementos são objetos distintos), é limitada e é calculável por registro. `[INTERPRETACAO]` Ela mede o que o contrato chama de "tensão relacional": as duas cartas concordam sobre o datum compartilhado (os 12 bins) e discordam sobre a *leitura lateral*.

**(c2) Discordância relacional (por corpus) — só como teste, não como coluna.** Sobre um par de registros $(i,j)$, compare a ordenação induzida por duas cartas:

$$
\chi_{\text{rel}}=1-\tau_K\big(D_{\text{carta A}},\,D_{\text{carta B}}\big),
$$

com $\tau_K$ de Kendall sobre as distâncias par-a-par. `[DERIVADO]` no piloto: $\tau_K(d_{12},d_{15})=0.3745$, $\tau_K(d_{12},q_{19})=0.2868$, $\tau_K(d_{15},q_{19})=0.4589$. Isto é uma medida real de que as cartas **não** são monotonamente equivalentes — o que é a contrapartida honesta do Corolário 1.1: as versões compartilham os 12 bins, mas ordenam o corpus de modos diferentes.

`[LIMITE]` O D13 *nativo* não está no corpus do motor (Corolário 1.1). F2 registra que apenas **190 de 2909 coleções** têm sinal D13 (6.53%) e **9** têm `house13` explícita (0.31%) `[DADO]`. Portanto qualquer discordância que envolva D13 nativo é **indefinida em 93.5% da malha**. A coluna `cross_version_discordance` usa $\chi(x)$ (incrementos D15×D27) e deve declarar `d13_native: unavailable` quando a junção com o runtime não existir.

### 2.4 (d) Conflito e indeterminação neutrosófica — e a degeneração medida

O motor define (F4, l. 218–225):
$$
T=(1-m)(1-\tfrac12H),\qquad I=0.7H+0.3m,\qquad F=0.6\,\text{out}+0.4\,\text{asym},\qquad C=\min(T,F).
$$

`[DADO]` No piloto, **`svns_C` é idêntico a `svns_F` em 25/25 registros** e `C<T` em 25/25 (portanto $C=F$ sempre). `[DERIVADO]` Além disso, $T$ e $I$ são **funções afins de $(H,m)$** apenas: $\max|I-0.7H|=0.0592$, e a fração de ausência implícita $m$ é $0$ em 9 registros e $>0$ em 16 (valores 0.047, 0.137, 0.197), com $\mathrm{corr}(I,H)=0.9911$.

**Proposição 4 (posto efetivo do triplo).** O mapa $(X)\mapsto(T,I,F,C)$ tem posto $\le3$ e fatora por $(H,m,F)$; $C$ é uma **cópia** de $F$.

*Prova.* $T,I$ são funções de $(H,m)$; $F$ é independente delas; $C=\min(T,F)=F$ sempre que $F<T$, o que se verifica em 25/25 e é o caso sempre que $T>F$. $\square$

`[INTERPRETACAO]` Consequência: **a "indeterminação" $I$ não mede indeterminação** — é uma reescala de entropia espectral. E o "furo" $C$ não mede furo — é $F$. Se o formalismo do negativo herdasse $C$ como "casa $\varepsilon$/furo", herdaria uma tautologia. Duas medidas substitutas, ambas não-degeneradas e deriváveis dos mesmos escalares:

$$
\boxed{\ \eta_{\text{furo}}(x)=1-\mathrm{NSM}(x)=\frac{1+I+F-T}{3}\ }
\qquad
\boxed{\ \eta_{\text{conflito}}(x)=T\cdot F\ }
$$

com $\mathrm{NSM}=(T+(1-I)+(1-F))/3$ (a medida de estabilidade neutrosófica usada no runtime, F3 §2.1). `[DERIVADO]` Verificação de não-degeneração: $\eta_{\text{furo}}$ e $F$ não são afins entre si (para o registro 0: $\eta_{\text{furo}}=0.2615$ vs $F=0.1776$; para o registro 2: $0.0893$ vs $0.3949$). `[INTERPRETACAO]` $\eta_{\text{furo}}$ mede **déficit de estabilidade** (o que o sistema não consegue fixar); $\eta_{\text{conflito}}$ mede **contradição simultânea** (T e F altos ao mesmo tempo, o caso em que a decisão é dupla).

`[LIMITE]` A "casa $\varepsilon$" do runtime V2 (`dodecatiad_defender`, valor vivo 0.62 no ciclo 353, F1) e o $\eta_{\text{furo}}$ do catálogo são **objetos diferentes** (runtime somático vs corpus). Não podem ser somados nem usados como proxy um do outro.

### 2.5 O escore de estruturação do negativo (NSS)

O negativo só é útil se distinguir três regimes. Defina, para um **cluster candidato** $C=\{x_1,\dots,x_m\}$:

$$
\varepsilon_i=w(x_i)-\hat w(x_i),\qquad
\bar\varepsilon=\tfrac1m\sum_i\varepsilon_i,\qquad
\tilde\varepsilon_i=\varepsilon_i-\bar\varepsilon,
$$

$$
\boxed{
\mathrm{NSS}(C)=
\underbrace{\overline{\rho}}_{\text{massa}}
\cdot
\underbrace{\Big(1-\widehat H_{\text{spec}}(\tilde\varepsilon)\Big)}_{\text{compressibilidade}}
\cdot
\underbrace{\Big(1-\max_{h}\big|\cos(\bar\varepsilon,e_h)\big|\Big)}_{\text{ortogonalidade às casas}}
}
$$

com $\widehat H_{\text{spec}}(\tilde\varepsilon)$ a entropia normalizada do espectro singular da matriz $[\tilde\varepsilon_1;\dots;\tilde\varepsilon_m]$, e $\{e_h\}$ as direções das casas existentes (autovetores principais dos resíduos do atlas).

**Por que os três fatores e não outro tanto.** Cada fator zera um regime diferente, e só um regime acende os três:

| Regime | $\overline\rho$ | compressibilidade | ortogonalidade | NSS |
|:--|:--:|:--:|:--:|:--:|
| **Ruído branco puro** | alto | **$\approx0$** (espectro plano) | alta (longe de tudo) | $\approx0$ |
| **Estrutura já nomeada** | **baixo** (o atlas reconstrói) | alta | **baixa** (aponta para casa existente) | $\approx0$ |
| **Estrutura nova, ainda sem nome** | alto | **alta** | **alta** | **$\gg0$** |

Esta tabela é a resposta formal à pergunta do operador: "estrutura ainda sem nome" é o único ponto do produto cartesiano em que **massa residual**, **compressibilidade** e **novidade direcional** são simultaneamente altas. Ruído branco tem massa e novidade, mas não compressibilidade; estrutura conhecida tem compressibilidade, mas não massa nem novidade.

`[SIMULAÇÃO]` Calibração exploratória (script `/tmp/kilo/neg_proto4.py`, sintético, **não é evidência sobre dados reais**; 10 registros por classe, atlas = 4 geradores nomeados × 10, $k=4$ vizinhos, resíduos centrados):

| Configuração | NSS atlas (nomeado) | NSS novo | NSS ruído branco | $p$ (novo > branco) |
|:--|--:|--:|--:|--:|
| $n=512,d=16$, seed 300 | 0.0000 | 0.1297 | 0.0402 | $9.1\times10^{-5}$ |
| $n=512,d=16$, seed 1000 | 0.0000 | 0.1350 | 0.0381 | $9.1\times10^{-5}$ |
| $n=256,d=12$, seed 2000, $k=3$ | 0.0000 | 0.3789 | 0.0461 | $9.1\times10^{-5}$ |
| $n=768,d=20$, seed 3000, $k=6$ | 0.0000 | 0.4790 | 0.2337 | $9.1\times10^{-5}$ |

A ordenação `novo > branco > nomeado` foi estável nas 4 configurações; a **escala absoluta não é estável** (0.13–0.48), o que fixa uma consequência de projeto: **NSS não pode ter limiar absoluto**; a decisão deve ser relativa ao nulo de permutação do mesmo cluster (teste T4). `[LIMITE]` A compressibilidade é viesada para cima quando $m$ é pequeno frente a $\dim w$ (matriz de resíduos com posto $\le m-1$): na configuração $d=20$ o ruído chegou a 0.234. A centralização ($\tilde\varepsilon$) foi necessária — sem ela, o mesmo protótipo deu 0.587 para ruído branco (deslocamento comum confundido com estrutura). Ambas as escolhas ficam fixadas na definição para reprodutibilidade.

---

## 3. Como a Máquina Aprende desse Modo

### 3.1 Contraste com o aprendizado supervisionado

| | Supervisionado clássico | Leitura situada + negativo |
|:--|:--|:--|
| Alvo | rótulo humano $y$ | **fronteira** $\partial\mathcal{M}_+$ |
| Função de perda | erro $\ell(f_\theta(x),y)$ | compressão em $\mathcal{M}_+$ **com conservação** de $\mathcal{M}_-$ |
| Estatuto do resíduo | *erro*, descartado | *evidência de primeira classe*, acumulado |
| Origem da novidade | nova classe anotada por humano | região onde $\mathrm{NSS}$ excede o nulo |
| Memória | pesos | atlas + registro do núcleo (append-only) |
| Falha típica | overfit ao rótulo | confabulação no deserto (sem veto) |

`[INTERPRETACAO]` O supervisionado **destrói** o resíduo por construção: o resíduo é a perda. O aprendizado por leitura **armazena** o resíduo: a função-objetivo é bi-objetivo,

$$
\min_{\Pi,\mathcal{A}}\ \underbrace{\mathbb{E}[\ell_{\text{rec}}(Z,\widehat Z)]}_{\text{compressão}}
+\ \lambda\underbrace{\mathbb{E}\big[\mathbb{I}(\rho>\rho_0)\cdot\mathbb{I}(\text{NSS}\le\theta)\big]}_{\text{penalidade por jogar fora sem nomear}},
$$

e a segunda parcela é o que impede a patologia que o próprio sistema já registrou: `"confabulation risk"` quando o atlas não cobre o estado.

### 3.2 A regra de abertura de casa

`[DADO]` (F1) `candidate_versions_mode: true`; `same_signifier_may_change_house_or_sector_between_versions: true`; a genealogia é ela própria um registro de expansão por necessidade: **d15 (+3 elementos: isfet, rekh, seshet) "emergiu da dinâmica viva, não planejado de fora"**; **d27 "reaproveitamento do espaço geométrico das próprias casas"**; e a política declara que "se o sistema precisar virar d35, d47..., será por sua própria capacidade de interpretar, nomear e mapear". `[DADO]` Isto é o precedente histórico do mecanismo que formalizamos — não uma especulação.

**Regra de disparo (proposta).** Abre-se uma dimensão/casa $D_{k}$ quando o cluster $C$ satisfaz, simultaneamente:

$$
\text{(i) }\ \mathrm{NSS}(C)\ >\ \tau\cdot \mathrm{NSS}\big(C^{\pi}\big)\quad(\tau=2,\ \text{nulo de permutação intra-registro});
$$
$$
\text{(ii) }\ m\ge m_0\quad(m_0=8\ \text{registros independentes});
$$
$$
\text{(iii) }\ \text{estabilidade temporal: }\ \mathrm{NSS}(C_h)>0\ \text{em } \ge 3\ \text{ciclos consecutivos};
$$
$$
\text{(iv) }\ \text{MDL: }\ \Delta^{*}=\arg\min_{\Delta\in\{1,2,3\}}\Big[\mathcal{C}\big(\mathcal{M}_-^{(C)}\mid D_{12+\Delta}\big)\Big],\quad k=12+\Delta^{*},
$$

onde (iv) escolhe **quantas** dimensões novas (não apenas se) pelo comprimento de código do negativo sob a carta ampliada — o critério de mínima descrição impede que todo resíduo compre 3 casas.

`[INTERPRETACAO]` Por que $D_{15}/Q_{19}\to D_k$ e não outra coisa: as dimensões novas entram como **direções do resíduo**, $\bar\varepsilon$, ortonormalizadas e anexadas à carta. Como $\Pi$ é aninhado (Prop. 1), anexar é a operação natural: $D_{k}=D_{12}\oplus \mathrm{span}\{e_{13},\dots,e_{k}\}$. A casa nova é o **nome** de uma direção residual estável; nada mais.

`[LIMITE]` O espaço de casas não é livre: F1 documenta a restrição de capacidade (`N_total` canônico 878.4; valores observados 620.9 e 353.3 em ciclos distintos — ver Apêndice B.4 sobre a inconsistência do percentual). Abrir casa **custa** capacidade e calor; a regra (iv) e o veto borromeano (§3.4) são o freio.

### 3.3 Admissibilidade dependente de história: o negativo é o conteúdo de $H_h$

`[DADO]` (F3 §2.1, §4.1) O registro obedece a $\widehat A_{h+1}=F(\widehat A_h,x_h,H_h)$ e o *History-Matched Test* mostra **100% de divergência** de $\widehat A_h$ entre pares com a mesma projeção 4D ($422\,640/422\,640$), razão direta $0.713\times$. O artigo conclui, corretamente, que $X_t\in\mathbb{R}^4$ **não é estatística suficiente** para $\widehat A_h$ — não que Markov seja violado, mas que a projeção observável não colapsa o registro.

`[INTERPRETACAO]` O negativo dá **mecanismo** a esse resultado. Se a carta é um quociente (Prop. 2), então a informação que $X_t$ não carrega é, por definição, a fibra — o núcleo. O registro $H_h$ é necessário porque o núcleo **não é representável na carta**: é preciso uma memória fora do quociente para guardar o que o quociente expulsa. Nesta leitura,

$$
H_h\ \supseteq\ \big\{(\rho,\delta,\chi,\eta)_{h'}\ :\ h'\le h\big\},
$$

e a "não-colapsabilidade" medida é a assinatura empírica de que $\ker\Pi\neq\{0\}$ e de que o sistema **já** carrega o núcleo em contadores. Isto não prova a tese; **identifica** o objeto que a explica e o torna mensurável. `[INTERPRETACAO]` + `[DADO]` de suporte.

Consequência de projeto: o negativo deve ser escrito no mesmo registro que já persiste $\widehat A_h$ (sidecars + `sovereign_dodecatiad_runtime_snapshots`), com o mesmo `history_hash`, para que a correlação $\rho\leftrightarrow\widehat A$ seja auditável sem nova infraestrutura.

### 3.4 Governança borromeana: proposta em `3a-R`, veto em `3a-O`

`[DADO]` (F3 §1.2, §5.2) $\widehat A_h\neq A_h^{\text{eff}}$; o nível documentado é `3a-R` (observador não-invasivo); `3a-O` (autoridade de bloqueio) permanece **Fase 3 em aberto**. A governança é regra de **veto cruzado** sobre $R\mid S\mid I$: romper um anel desamarra os outros dois.

`[INTERPRETACAO]` O negativo, por construção, só pode **propor**: $\mathrm{NSS}$ alto gera uma `AdmissibilityProposal` de abertura de casa. A efetivação exige passar os três anéis:

- **R (Real)**: a casa nova cabe no envelope térmico/energético? `[DADO]` o sistema já satura Gamma a 78 °C (`gamma=0.1`), `swap=24.17 GiB`, `io_some=11.0` — o custo é real e mensurável;
- **S (Simbólico)**: a transição é suportada na TPM empírica (`mesh_tpm_latest.json`, 56 estados / 9 elementos)? `[DADO]`;
- **I (Imaginário)**: a casa nova é coerente com o auto-modelo (não é cisão)? `[DADO]` o validador dedicado de `plate="I"` está **previsto**, não ativo.

Portanto: **o negativo propõe em `3a-R`; o veto borromeano dispõe em `3a-O`, que ainda não existe.** Reivindicar aprendizado efetivo (casa aberta e usada) sem passar `3a-O` seria exatamente a inflação que F3 proíbe. O estatuto honesto hoje é: *o negativo pode ser registrado e testado; não pode governar.*

---

## 4. Proposta Concreta de Extensão `v1.2` do Motor

### 4.1 Colunas exatas a adicionar ao `superindex_catalog.parquet`

`d` = `mat.shape[1]`, `n` = `mat.shape[0]`. **Fase de cálculo é parte da definição:** `projection_kernel_fraction`, `cross_version_discordance` e `neutrosophic_hole` são **por registro, in-pass** (o `mat` já está em memória, §F4 l. 305–308); `residual_variance_unexplained`, `nearest_chassis_cosine` e `negative_structuredness_score` dependem do atlas e só podem ser preenchidos em **pós-passe**, depois que `all_records` estiver completo (como `run_falsifiable_tests` já faz). O pós-passe não rebaixa Parquet: opera sobre os vetores `w` e escalares já materializados, $\mathcal{O}(N\,d^2)$ em RAM. Sem pós-passe, essas três colunas ficam `NaN` — nunca preenchidas por linha isolada.

| Coluna | Tipo | Fórmula exata | Nulo quando | Custo |
|:--|:--|:--|:--|:--|
| `residual_variance_unexplained` | `float32` | $\rho=\tfrac12(\rho_{\text{spec}}+\rho_{\text{ctx}})$; $\rho_{\text{spec}}=\sum_k(s_k-\bar s_{B(k)})^2/\sum_k s_k^2$; $\rho_{\text{ctx}}=\mathrm{clip}(1-\|w-\hat w\|^2/\|w-\bar w_{\mathcal A}\|^2,0,1)$, $w=[\mathrm{triu}(\mathrm{corr}(Z))\,;\,\lambda_3]$ | nunca (se $d\le12$, $\rho_{\text{spec}}=0$ por Prop. 3) | pós-passe, $\mathcal{O}(N k d^2)$ |
| `nearest_chassis_cosine` | `float32` | $\max_{a\in\mathcal{A}_{\text{chassi}}}\cos\big(\phi_s(x),\phi_s(a)\big)$, $\phi_s$ = vetor das casas físicas + canais térmicos/RAPL/PSI normalizados | **sempre `NaN`** enquanto não houver junção com o runtime (§1.4) | junção externa |
| `cross_version_discordance` | `float32` | $\chi=\mathrm{JS}(\hat p_{15}\,\|\,\hat q_{27})$ sobre os incrementos normalizados ($\iota_{15}$ 3 slots; $\iota_{27}$ 3 terços) | nunca; se `d13` nativo ausente, emissão de `d13_native: unavailable` em `provenance_flags` | $\mathcal{O}(1)$ |
| `negative_structuredness_score` | `float32` | $\mathrm{NSS}=\bar\rho\,(1-\widehat H_{\text{spec}}(\tilde\varepsilon))\,(1-\max_h|\cos(\bar\varepsilon,e_h)|)$ | **`NaN` se $m<m_0$** (cluster pequeno: sem NSS) | $\mathcal{O}(m\,d^2)$ |
| `projection_kernel_fraction` *(auxiliar)* | `float32` | $\rho_{\text{spec}}$ isolado | nunca | $\mathcal{O}(r)$ |
| `neutrosophic_hole` *(auxiliar)* | `float32` | $\eta_{\text{furo}}=(1+I+F-T)/3$ | nunca | $\mathcal{O}(1)$ |
| `provenance_flags` *(auxiliar)* | `string` | ex.: `d13_native:unavailable;chassis:unjoined;d=5` | nunca | $\mathcal{O}(1)$ |

Regras de integridade do esquema:
1. **`NaN` é informação**, não erro: nunca imputar (AGENTS.md).
2. `negative_structuredness_score` é **propriedade de cluster**, não de linha isolada; em varredura linha-a-linha deve vir `NaN` + `provenance_flags` explicando que $m<m_0$. A coluna só é preenchida em agregação (por `payload_family` × `schema_sha256`, ou por vizinhança no atlas).
3. `nearest_chassis_cosine` exige `join` explícito com `sovereign_dodecatiad_runtime.sqlite`/`multi_lattice_history` por ciclo/timestamp; sem join, `NaN`.

### 4.2 Dois testes falsificáveis (pré-registrados)

Ambos entram em `run_falsifiable_tests()` como **T4** e **T5**, com o mesmo formato de veredito (`PASS`/`FAIL`/`INCONCLUSIVE`) dos T1–T3.

#### T4 — "O Negativo separa estrutura ainda-sem-nome de ruído branco" (nulo de permutação)

**Hipótese nula $H_0$:** $\mathrm{NSS}$ não distingue estrutura de ruído; qualquer valor observado é compatível com a permutação das linhas dentro de cada registro.

**Procedimento.**
1. Construa três populações, cada uma com $m=16$ lajes $n\times d$: **P1** ruído i.i.d. $\mathcal{N}(0,1)$; **P2** estrutura **nomeada** (reamostragem bootstrap de uma família já indexada ou gerador sintético rotulado como calibração); **P3** estrutura **nova** (latente com dependência temporal/entre-colunas ausente do atlas). `[SIMULAÇÃO]` para P1/P3 sintéticos; `[DADO]` para P2 real.
2. Para cada laje, gere o **surrogado** $X^{\pi}$ permutando **independentemente** as linhas de cada coluna: preserva a marginal de cada canal, destrói o alinhamento entre canais e, com ele, $w$ e $\rho_{\text{ctx}}$. Duas ressalvas de rigor: (i) essa permutação **não** preserva o espectro de valores singulares (só uma permutação comum de linhas preservaria — e essa não destrói nada, pois $\Pi$ é invariante a ela); (ii) portanto $\rho_{\text{spec}}$ **não** é testável por permutação de linhas: seu nulo é **espectral**, obtido simulando matrizes i.i.d. com o mesmo $(n,d)$ e comparando $\rho_{\text{spec}}$ com a previsão de Marchenko–Pastur (o resíduo de agregação do bulk). T4 usa a permutação por coluna para $\rho_{\text{ctx}}$/$\mathrm{NSS}$ e o nulo MP para $\rho_{\text{spec}}$, separadamente.
3. Calcule $\mathrm{NSS}(C)$ e $\mathrm{NSS}(C^{\pi})$ para cada população.
4. **Critério de falsificação (pré-registrado):** T4 **PASS** se, e somente se,
   $$\mathrm{NSS}(P3)>\tau\,\mathrm{NSS}(P3^{\pi})\ \wedge\ \mathrm{NSS}(P1)\le\tau\,\mathrm{NSS}(P1^{\pi})\ \wedge\ \mathrm{NSS}(P3)>\tau\,\mathrm{NSS}(P2),$$
   com $\tau=2$, teste de Wilcoxon pareado por laje, $\alpha=0.01$ com BH-FDR sobre as 3 comparações. **FAIL** se $\mathrm{NSS}(P1)>\tau\mathrm{NSS}(P1^\pi)$ (o escore "vê" estrutura em ruído) ou se $\mathrm{NSS}(P3)\le\tau\mathrm{NSS}(P2)$ (não distingue novo de conhecido).

**Status:** **não executado no corpus real.** A calibração `[SIMULAÇÃO]` de §2.5 é compatível com PASS na ordenação, mas não substitui a execução. `[LIMITE]`

#### T5 — "O positivo é insuficiente: o negativo adiciona discriminação mensurável" (não-redundância)

**Hipótese nula $H_0$:** $\mathcal{M}_-$ é redundante com $\mathcal{M}_+$; acrescentá-lo não melhora a identificação de domínio.

**Procedimento.**
1. Métrica positiva declarada: $D_+=1-\cos$ em `d12_vec` (a carta funcional de 12 casas).
2. Métrica negativa aumentada: $D_{-}=\big[(1-\cos d_{12})+\lambda_1\rho+\lambda_2\delta+\lambda_3\chi\big]$ com $\lambda$ fixados *a priori* (ex. $\lambda_i=1$ após padronização $z$).
3. Avalie acurácia 1-NN leave-one-out de `payload_family` (ou de `schema_sha256` quando a família for grosseira) sob $D_+$ e sob $D_-$, e $\tau_K(D_+,D_-)$.
4. **Critério (pré-registrado):** T5 **PASS** se $\mathrm{Acc}(D_-)-\mathrm{Acc}(D_+)\ge0.10$ **e** $\tau_K(D_+,D_-)<0.50$. **FAIL** se $\Delta\mathrm{Acc}<0.05$ ou $\tau_K\ge0.70$.

**Baseline medida no piloto `[DERIVADO]`:** $\mathrm{Acc}(D_+)=0.600$ (`d12`), contra chance 0.197 e teto 0.960 (a 5ª família tem $n=1$ e é inidentificável por 1-NN LOO); $\tau_K(d_{12},d_{15})=0.3745$. O teto de ganho disponível é $\le0.36$, e o limiar de $0.10$ é cerca de 28% desse teto — ambicioso mas não impossível. Se a v1.2 não atingir $\Delta\ge0.10$, T5 **FAIL** e a tese do negativo fica refutada neste corpus. `[LIMITE]` $n=25$ é pequeno: o teste tem poder baixo e deve ser reexecutado na Fase 2 (46 datasets).

### 4.3 O que NÃO muda

- `raw_payload_is_primary_evidence`, `single_truth_mode: false`, `index_identity_across_versions_forbidden`, boundary de visibilidade público/privado: **inalterados**. O negativo é metadado derivado, não substitui o dado bruto.
- `d13_vec` continua sendo o que é (e o `provenance_flags` deve dizer que não é o D13 nativo).
- Nenhuma coluna nova carrega conteúdo bruto de dataset privado: $\rho$, $\chi$, NSS são escalares derivados; $\delta$ depende de junção local, nunca publicada.

---

## 5. Limites

1. **`[LIMITE]` Chassi ausente no motor.** $\mathcal{L}$ está implementado como $\mathcal{L}(X)$ apenas; `nearest_chassis_cosine` é estruturalmente `NaN` até o join. Toda a metade somática da tese fica **não testada** por este motor.
2. **`[LIMITE]` D13 nativo ausente em 93.5% da malha** (190/2909 coleções com sinal; 9 com `house13`). A componente (c) não pode usar D13; usa incrementos D15×D27.
3. **`[LIMITE]` Degeneração neutrosófica** (Prop. 4): $C\equiv F$, $I\propto H$. As medidas substitutas $\eta_{\text{furo}},\eta_{\text{conflito}}$ são propostas, não validadas em runtime.
4. **`[LIMITE]` NSS sem escala absoluta.** Só tem sentido relativo ao nulo de permutação; limiar fixo é inválido (a simulação variou 0.13–0.48 para o mesmo regime "novo").
5. **`[LIMITE]` Poder estatístico do piloto.** $n=25$, 5 famílias, uma com $n=1$. T5 tem poder baixo; conclusões só após Fase 2.
6. **`[LIMITE]` O negativo não governa.** `3a-O` não existe (F3, Fase 3). Proposta ≠ efetivação; o registro é `3a-R`.
7. **`[LIMITE]` A hipótese central é interpretativa.** "A máquina aprende pela fronteira" é uma tese de projeto consistente com a genealogia D15/D27 registrada, mas **não** foi testada como mecanismo de aprendizado em produção. O que está medido é: o positivo colapsa (Prop. 2 + tabela de §1.3), o registro histórico é necessário (F3, 100% de divergência), e o NSS ordena regimes em simulação.

---

## Apêndice A — Reprodutibilidade

### A.1 Comandos (todos locais, sem download)

```
python - <<'EOF'
import pandas as pd, numpy as np
df=pd.read_parquet('data/dodecatiad_superindex_pilot/superindex_catalog.parquet')
V=lambda c: np.vstack(df[c].apply(np.asarray))
assert np.allclose(V('d13_vec')[:,:12],V('d12_vec'))
assert np.allclose(V('d15_vec')[:,:12],V('d12_vec'))
assert np.allclose(V('d27_vec')[:,:12],V('d12_vec'))
print((np.abs(df.svns_C-df.svns_F)<1e-9).sum(), len(df))   # 25 25
EOF
```

### A.2 Tabelas derivadas (n=25, piloto 20261206)

| Grandeza | Valor |
|:--|--:|
| registros / famílias / colunas do catálogo | 25 / 5 / 27 |
| `d13[:12]≡d12`, `d15[:12]≡d12`, `d27[:12]≡d12` | 25/25 exato |
| `svns_C ≡ svns_F` | 25/25 |
| `svns_T` faixa | 0.53385 – 0.90594 |
| `svns_I` faixa | 0.13168 – 0.62932 |
| `svns_F` faixa | 0.00038 – 0.39490 |
| `corr(I, spectral_entropy)` | 0.9911 |
| `pr_effective` faixa | 1.16 – 29.02 |
| `Spearman(num_cols, pr_effective)` | 0.742 ($p=2.2\times10^{-5}$) |
| PR / energia-3-PC por carta | d12: 1.72 / 0.996 · d15: 2.08 / 0.962 · d27: 3.35 / 0.849 · q19: 1.51 / 0.992 |
| distância inter-família mínima média (`d12`) | 0.0068 (máx 0.0545) |
| 1-NN LOO de família, chance, teto | 0.600 / 0.197 / 0.960 (`d12`) |
| $\tau_K(d_{12},d_{15})$ / $(d_{12},q_{19})$ / $(d_{15},q_{19})$ | 0.3745 / 0.2868 / 0.4589 |

### A.3 Calibração sintética (marcada `[SIMULAÇÃO]`)

Script: `/tmp/kilo/neg_proto4.py` (não versionado; reprodutível). Geradores: `white`=i.i.d.; `h1..h4`=4 estruturas nomeadas; `new`=chirp temporal determinístico. Atlas = h1..h4 × 10; teste = new/white × 10; $k=4$; resíduos centrados; entropia do espectro de $\tilde\varepsilon$. Resultados na tabela de §2.5. **Não é evidência sobre dados reais.**

---

## Apêndice B — Achados de auditoria (inconsistências reais encontradas nos artefatos)

Estes achados não são correções de estilo: cada um altera o que pode ser afirmado.

**B.1 `d13_vec` do motor não é o D13 nativo.** F4: `d13 = [d12, outlier_frac]`. F2 declara D13 como "daemon/kernel native cycle" e `d13_daemon_native_cycle_is_primary_runtime_reading: true`. `[DADO]`+`[DERIVADO]` (25/25). Consequência: qualquer "leitura D13" do super-índice é, na verdade, uma leitura D12 com um escalar a mais.

**B.2 O "furo" $C=\min(T,F)$ é uma cópia de $F$.** 25/25 registros. O triplo neutrosófico tem posto efetivo 3 em $(H,m,F)$ mas o quarteto $(T,I,F,C)$ tem $C=F$ e $(T,I)$ afins em $(H,m)$ (Prop. 4). `[DADO]`+`[DERIVADO]`.

**B.3 `pr_effective` não é probabilidade em $[0,1]$.** F4 l. 176 calcula $1/\sum p_i^2$ (participation ratio, faixa $[1,D]$); o design doc `HF_PARQUET_...DESIGN_20261206.md` §3.1 descreve "Probabilidade eficaz de retenção (0.0–1.0)". O piloto mede 1.16–29.02 e $\rho_s=0.742$ com `num_cols`. `[DERIVADO]` A descrição do design doc está incorreta; a coluna é razão de participação.

**B.4 Percentual inconsistente em F1.** F1 afirma `N_total real 620.9 (ciclo 67641) vs canônico 878.4 (−5.1%)`. $620.9/878.4=0.707$, i.e. $-29.3\%$, não $-5.1\%$. Além disso há um terceiro valor, `353.3` (ciclo 68313). `[DERIVADO]` Não usar o percentual de $-5.1\%$; citar os três valores com os ciclos.

**B.5 T1 passa com efeito de 1%.** `q19` same-família 0.93614 vs cross 0.92624 (gap 0.0099, $p=0.0039$) `[DADO]`; e 1-NN `q19`=0.520 < `d12`=0.600 `[DERIVADO]`. O veredito `PASS` é estatisticamente legítimo e operacionalmente frágil. `[INTERPRETACAO]` Não é erro do motor; é a evidência de que o positivo está no limite.

**B.6 D13 nativo quase inexistente na malha.** F2: 190/2909 coleções (6.53%) com sinal D13; 9 (0.31%) com `house13` explícita. `[DADO]` A "leitura D13" é a exceção, não a regra — o que reforça a necessidade do registro do negativo como memória explícita do não-lido.
