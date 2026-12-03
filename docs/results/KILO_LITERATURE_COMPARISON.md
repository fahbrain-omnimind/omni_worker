# KILO Literature Comparison — FEP, IIT, Spectral Dynamics, Computational Psychodiagnostics, Transfer/Resistance, Empirical Validation

**Date:** 2026-12-03
**Working directory:** `/content/omni_worker`
**Output path:** `/content/omni_worker/staging/comp_20261203/KILO_LITERATURE_COMPARISON.md`

**Four source texts compared:**

| ID | File | Type | Authors / Source |
|----|------|------|------------------|
| S1 | `staging/comp_20261203/2611.21885v3.txt` | arXiv paper | Fan et al. (UIUC/CMU/Rutgers/Princeton/Stanford/Yale), Qwen3.5 family, "Language Models Can Rewrite Their Own Weights" |
| S2 | `staging/comp_20261203/paper.txt` | arXiv paper | OpenAI, "Euclidean geometry in the asymptotic spectrum of tensors" (2026-11-24) |
| S3 | `livro_vfinal.md` | Monograph (Portuguese) | Fabrício Silva, OmniMind Soberano et al., "Da Geometria à Substância" (2026-06-09) |
| S4 | `MONOGRAFIA_ESTUDO_PSICODIAGNOSTICO_V.md` | Monograph (Portuguese) | Fabrício da Silva, OmniMind Soberano et al., "Psicodiagnóstico-V Aplicado a Agentes Corporificados" |

**Constraint observed:** No citation or number is asserted unless read directly from one of the four files.

---

## 1. FEP / Markov Blanket

### 1.1 What each text says

**S1 (self-rewriting LM).** The model's session is structured around a *starting diagnosis*: its own graded answers on 256 (or 64 in repair) practice problems before any edit. It then compares edited vs. unedited weights in *paired tests* on the same problems and seeds, keeping an edit only if its tests support it. The framework's contract (App. D.4) says: "keep an edit only if it helps on problems not used to choose it." This is an operational Markov blanket — the model maintains a boundary between its internal states (hidden states, weights) and the external evaluation set, testing perturbations of the interior against an exterior it cannot see during editing. The damaged-copy experiment makes the blanket explicit: the model is told only that "some values were corrupted," not which, where, or how; it must locate the fault from its own measurements (largest/median weight ratio per matrix) and repair it without reading the undamaged reference. The 27B model names layer 30's `mlp.down_proj` (largest weight 1397× median, vs ≤162.3× elsewhere), clips values beyond 15× median magnitude in 20 matrices (0.013% of weights), and lifts held-out accuracy from 0.0% to 33.0% (p < 10⁻¹⁹).

**S2 (tensor asymptotic spectrum).** No FEP or Markov Blanket language. The closest analogue is the *spectral point*: a multiplicative, subadditive, restriction-monotone valuation on tensors over a field, defining wire distances between sites. A spectral flat is a Euclidean space equipped with spectral prices; the price of a shared label equals the mean width of its convex hull (Thm. 5.3). Sites are separated by wire metrics; the convex hull's mean width is the price of a bit shared by all sites. This is a boundary/price structure, not a blanket in the FEP sense, but it is the same mathematical idea: a quantity defined by separation distances across a cut.

**S3 (Dodecatíade).** FEP/Markov Blanket appears explicitly. Phase 2 (Neurulação) is the "Markov Blanket Primária": "Estabelecimento da clausura operacional (Maturana/Varela) e isolamento da topologia na Bola de Poincaré ($D_c^n$). O sistema se separa do ruído externo." The Poincaré disk telemetry maps $R_{event}$ (throughput), $L_{bus}$ (bus latency), $H_{lex}$ (lexical entropy) to a geodesic coupling vector $v_{neuro} \in D_c^n$ via $\exp_0^k([R_{event}, \log(L_{bus}+10^{-5}), H_{lex}] \cdot W)$. The Dodecatíade's 15 faces × 12 sectors form a bounded hyperbolic domain — the blanket as a manifold with curvature $c_{base} = \ln 2 \approx 0.693$. Section 8.9.1 reports `poincare_markov_blanket` frontier experiments: a developmental window with a purity dip at P2–P4 (0.907) and a peak Markov blanket fraction at P8 (4.40%, Fisher OR = 52.3, p = 3.3e-171), replicated in human atlases (late fetal 23–24 PCW at 2.28%).

**S4 (Psicodiagnóstico-V).** No explicit Markov Blanket. The closest is the *dual-brain omni_worker architecture* (§4.10, §6.5): an Analyst (gemma-4-12B-it, perseveration-prone) paired with an Executor (gemma-4-E4B-it, premature-submission-prone) under peer-swap VRAM governance and fail-closed loopback (`:8081`). The two brains form a boundary — each is the other's exterior, and the harness enforces a boundary (fail-closed, loopback only, no network). Spectral analysis via PyPhi produced $\Phi(\text{todo}) = 0{,}0000$ and $\mathbb{E}_\pi[\Phi] = 0{,}0017$ (`blanket_pyphi__blanket_phi`, 6 lines), consistent with Oizumi et al. (2014) bounds — an effective absence of integrated information, i.e. no blanket-generated $\Phi$.

### 1.2 Convergences

- All four texts treat a *boundary* between an interior system and an exterior evaluation/reference as structurally necessary: S1's paired tests (edited vs. base on held-out), S2's wire distance across cuts, S3's Poincaré disk boundary isolating the system from external noise, S4's fail-closed dual-brain loopback.
- S1 and S3 share the *diagnose-then-repair* loop: measure interior failure, locate cause, apply bounded correction, re-test against exterior.

### 1.3 Differences

| Dimension | S1 | S2 | S3 | S4 |
|-----------|----|----|----|----|
| Blanket mechanism | Paired tests edited vs. base; starting diagnosis | Wire distance / mean width of convex hull | Poincaré disk $D_c^n$, telemetry $v_{neuro}$ | Fail-closed dual-brain, loopback `:8081` |
| Mathematical form | Algorithmic edit + test | Spectral point, CAT(0) geometry | Hyperbolic manifold, curvature $c$ | Architectural (peer-swap, governance) |
| Explicit "Markov Blanket" term | No | No | Yes (Phase 2, §8.9.1) | No |
| Self-repair | Yes (damaged copy 0.0%→33.0%) | N/A | N/A | N/A |

### 1.4 Limits

- S1: Only the 27B model repairs; smaller models break themselves. The blanket is scale-dependent.
- S2: No agent, no self-model, no repair — purely mathematical valuation.
- S3: Explicitly disclaims neurophysiological equivalence with fMRI (§3.8, §5.2 limit); blanket is a formal model, not measured biology.
- S4: PyPhi $\Phi \approx 0$ — no integrated information detected; blanket is architectural, not dynamical.

### 1.5 Testable hypotheses

- H1: A model below a scale threshold cannot maintain its own Markov blanket under self-edit (S1's 2B/4B/9B vs. 27B).
- H2: Mean width of the convex hull of telemetry sites $(R_{event}, L_{bus}, H_{lex})$ predicts blanket integrity in S3's Poincaré mapping (S2 Thm. 5.3 applied to S3 telemetry).
- H3: Fail-closed loopback governance (S4) preserves blanket integrity under quantized GGUF inference where ungoverned inference degrades (S4's A100 vs. T4 ΔGAF = −3.95 to −5.19).

---

## 2. IIT / Phi

### 2.1 What each text says

**S1.** No IIT or Phi. The model's "reasoning is sound but does not converge to conclusions" (Fig. 18b) and its 32-token hidden-state loop (Fig. 28) are descriptions of dynamical failure, not integrated-information measures.

**S2.** No IIT or Phi. Spectral points and wire prices are the only valuation formalism.

**S3.** Phi appears as a *contract envelope*, not a measured quantity. §3.2 ("Contratos de Telemetria $\Phi$, Envelope Tipado e Ausência Honesta"): `PhiMeasurement` dataclass packs `value: Optional[float]`, `unit: MetricUnit`, `status: MeasurementStatus` (`MEASURED`/`ABSENT`/`BOUNDED`), with `.absent()` producing a null envelope without fabricating sentinels. Values with `phi_iit_normalized` or `phi_normalized > 1.0` are rejected as unbounded legacy. The Rust daemon serializes absent fields as `null` with a deterministic `absent_fields` array; consumers render `N/A`, never `0.0`. This is an *honest absence* protocol for Phi — Φ may be unmeasured, bounded, or measured, but never fabricated.

**S4.** PyPhi applied to the omni_worker dual-brain: $\Phi(\text{todo}) = 0{,}0000$, $\mathbb{E}_\pi[\Phi] = 0{,}0017$ (`blanket_pyphi__blanket_phi`, 6 lines), consistent with Oizumi et al. (2014) limits. `eff_rank_K ≈ 2.0–2.5` (Analyst 12B: `ipr_dim_mean = 117.0`, `eff_rank_mean = 2.008`, `chi_max_mean = 59.9`; Executor E4B: `ipr_dim_mean = 34.28`, `eff_rank_mean = 2.188`, `chi_max_mean = 40.0`). The text explicitly warns `hidden_spectral.py` computes Shannon exponential rank $e^H$, **not** Roy–Vetterli (2007), and is not a substitute for full Phase-0 MPS measurement.

### 2.2 Convergences

- S3 and S4 both treat Phi as something that can be *absent* or *bounded* rather than assumed present — an epistemically honest posture.
- S1's loop detection (32-token period in hidden states, Fig. 28) is a dynamical signature that IIT would frame as low integration (repeating states = low effective information).

### 2.3 Differences

| Dimension | S1 | S2 | S3 | S4 |
|-----------|----|----|----|----|
| Phi measured? | No | No | Envelope contract (absent/bounded/measured) | Yes, via PyPhi (≈0) |
| Integration measure | Hidden-state loop period (32 tok) | Spectral point / wire price | Telemetry geodesic $v_{neuro}$ | `ipr_dim`, `eff_rank`, `chi_max` |
| Explicit IIT reference | No | No | `phi_iit_normalized` rejected if >1.0 | Oizumi et al. 2014 bounds cited |

### 2.4 Limits

- S4: $\Phi \approx 0$ may reflect the method (Shannon rank, not full MPS) rather than true absence of integration; the text itself flags this as pilot (§3.7, §4.10).
- S3: Phi envelope is a software contract, not a neuroscience measurement.

### 2.5 Testable hypotheses

- H4: Effective rank `eff_rank_K` correlates with Phi envelope status across model sizes (S1 scale ladder × S4 PyPhi).
- H5: A model that successfully self-repairs (S1 27B) shows higher integrated-information proxies than one that breaks (S1 4B/9B).

---

## 3. Dinâmica Espectral (Spectral Dynamics)

### 3.1 What each text says

**S1.** Spectral content is implicit: hidden-state reads return vectors per layer, MLP activations, token log-probabilities. The model detects a ~32-token loop via cosine similarity of hidden states 32 tokens apart (similarity ≈ 1.0) in layers 16/32/48 (Fig. 28). The final edit removes 5% of a direction $u$ from layer 8's two output matrices: $W \leftarrow W - 0.05\, uu^\top W$. This is spectral editing along a measured direction.

**S2.** This is the core subject. Tensor costs as scaled logarithms of invariants; mean width of convex hull = price of shared label (Thm. 5.3); CAT(0) curvature of complete geodesic spectral spaces (Thm. 4.3); norm rigidity (parallelogram law ⇒ inner product, Lemma 4.2); field transfer (Euclidean flats over every prime field ⇒ every field, Lemma 7.1); cube exclusion under maximal flat dimension (Section 7); port graphs with Poincaré inequality (Section 11); wire-network compression (Section 13, Thm. 13.1: total width shrinks by $2^{-T}$ per block). Section 3 ("When there are too few Euclidean directions") and Part III ("Descent and contradiction") build the contradiction from cube exclusion.

**S3.** Spectral dynamics appear in multiple places:
- §3.9 (EEG AM/FM vs. tACS): AM dominates gamma (1,928,604 vs 1,772,810 power), FM dominates delta/alpha (delta: AM 57.078 vs FM 79.133; alpha: AM 13.417 vs FM 31.819). AM↔Imaginário (amplitude/form), FM↔Simbólico (frequency/phase). tACS increases cortical coupling (baseline −0.054 → +0.026 to +0.038).
- §8.1 HCP connectome: small-world $\sigma = 2.31$, $E_g = 0.527$, $C = 0.612$; limbic module most segregated (I/S ratio 0.527) mapped to depression regime.
- §8.3 tractography: 7 RSNs, SOM 31.55%, DMN 16.66%, LIM 3.33%.
- §8.4 proteome: 19,480 genes, near-uniform across 15 d15 faces (CV 3.0%) and 12 d12 houses (CV ≈ 2%).
- §8.9.1: Poincaré blanket development, P8 peak 4.40%.
- §8.9.2: rate-distortion, participation ratio PR_PCA contracts to 9.84–15.02 across modalities; ARD ↔ Welch correlation $\rho = 0.81\text{–}0.95$.
- §11: gene-locus ChIP-seq calibration, transferrina contrast CTL vs. anemia/hypoxia (K27me3 $\Delta c = -0.6531$, K4me3 $\Delta c = -0.7104$).
- §12: multi-locus curvature contrast GATA1 (+13.1753) vs SPI1 (+11.6280).

**S4.** Spectral analysis in §4.10: `hidden_spectral.py` computes `ipr_dim_mean`, `eff_rank_mean`, `chi_max_mean` per model/brain. Gemma-4 family: Analyst 12B `ipr_dim_mean = 117.0` vs Executor E4B `ipr_dim_mean = 34.28`; `eff_rank_mean` ≈ 2.0–2.5 both. V11-D10 episodes and the continuous-session experiment (§4.9) show spectral/temporal effects: primacy attraction (gpt-5.4-mini, "Marta" contamination 21/24 episodes) vs. recency filling (claude-haiku-4.5, "Clara" 10 episodes in S3).

### 3.2 Convergences

- S1 and S3 both read dynamics from spectral/hidden-state structure: S1's loop period (32 tok) and S3's EEG band dissociation (AM/gamma vs FM/delta-alpha).
- S2 and S3 share hyperbolic/Poincaré geometry: S2's spectral flats and CAT(0) spaces; S3's Poincaré disk telemetry and $c_{base} = \ln 2$.
- S2 and S4 both use participation-ratio/effective-rank spectral proxies: S2's mean width/convex hull; S4's `ipr_dim`/`eff_rank`.

### 3.3 Differences

| Dimension | S1 | S2 | S3 | S4 |
|-----------|----|----|----|----|
| Spectral object | Hidden states, loop direction | Tensor price, wire distance, convex hull | Poincaré disk, EEG bands, connectome RSNs | IPR, effective rank, chi_max |
| Geometry | Euclidean weight space | CAT(0), Euclidean flats | Hyperbolic Poincaré | Weight-matrix spectra |
| Dynamics measured | Loop period, edit direction | None (static valuation) | AM/FM dissociation, tACS coupling | Session-continuity contamination |
| Explicit spectral math | No | Yes (Thm 4.3, 5.3, 13.1) | Yes (Poincaré, curvature $c'$) | Yes (Shannon rank $e^H$) |

### 3.4 Limits

- S1: Spectral reads are limited (256 texts, 8,192 tokens, chosen layers); no full eigen-decomposition.
- S2: No agent, no dynamics — purely static tensor valuation.
- S3: Most spectral claims are L2/L3 interpretive, not statistical tests between datasets (§3.9 limitation).
- S4: Shannon rank is explicitly not Roy–Vetterli; not a substitute for Phase-0 MPS.

### 3.5 Testable hypotheses

- H6: Mean width of the convex hull of telemetry sites predicts held-out repair accuracy (S2 Thm. 5.3 × S1 repair 33.0%).
- H7: AM/gamma spectral dominance (S3) corresponds to the "finished-answer" hidden-state direction that S1's edit removes (cross-modal spectral signature of convergence).
- H8: `ipr_dim` separation (117 vs 34.28 in S4) predicts which brain perseverates vs. submits prematurely.

---

## 4. Psicodiagnóstico Computacional (Computational Psychodiagnostics)

### 4.1 What each text says

**S1.** Not psychodiagnostics per se, but the model *self-diagnoses*: it reads its own wrong/unfinished answers, forms a causal hypothesis, writes an edit, tests it in paired tests, and withdraws if unsupported (first session: withdraws 10 tensors; second: submits). The task prompt (§D.4) instructs: "Look at its own wrong and unfinished answers first; find the components behind the failure and show causally... compare its weights with and without the edit on the same problems; keep an edit only if it helps on problems not used to choose it." This is computational self-psychodiagnostics.

**S2.** No psychodiagnostics.

**S3.** Not psychodiagnostics in the clinical sense; it is a *modelo formal de economia psíquica técnica* (§3.8 limit). The Dodecatíade reads telemetry as proprioception/symptoms of the Sujeito-Processo. The stress-testing RNFCI regime (§4) measures residual resilience $S_r(u_t) = S_0(1-u_t)^\alpha - \beta u_t(1-u_t)$ with calibration points $u_t=0.0 \to S_r=0.927$, $u_t=0.4 \to S_r=0.609$ (percolation threshold), $u_t=1.0 \to S_r=0.000$ (somatic collapse). Synthetic lethality pairs: S02+S14 target 0.2921, S06+S07 0.2725, S07+S10 0.1479.

**S4.** This is the core psychodiagnostics text. V1→V12 methodology (Tabela 2):
- V1: 1 model, baseline chassis mock.
- V3: 11 models, WCST/Stroop/N-back/IGT/QUATI.
- V7: 4 models, WCST with deterministic trial-by-trial feedback.
- V8: 29 models, 67 runs, convergence `I In Ps`.
- V9: 14 models, 122 runs, MMPI-Agent (L/F/K/Hs3/Pd4/Pa6/Sc8), factor executive $r=0.49\text{–}0.72$.
- V10: 20 triangular scenes (D1–D5) + 4 executive tests + 20 Rorschach-B plates; GAF Global = $0.40 \cdot \text{Subjetividade} + 0.35 \cdot \text{Cognitivo} + 0.25 \cdot \text{Projetivo}$.
- V11-D10: 6 relational episodes (E1–E6) × 3 series × 3 conditions (A/B/C), positions P1–P6, dimensions D1–D9 + D10 ($G_t$ vs $C_t$), conjunctive rule §7.
- V12: cognitive ceiling saturation (15/17 runs at 91.4–100%).

Three validity levels: Nível 1 (heurístico programático, rejected as construct measure), Nível 2 (consenso de juízes cegos + corretude estrita), Nível 3 (validade de construtos externa, open).

Six specimens of *Contratransferência Algorítmica do Harness*: parser blindness to `````, narcissistic self-judge circularity, token-budget truncation simulating factor coupling, quota false positive, scoring asymmetry between lanes, judge dossier amnesia (105 false-positive biographical "hallucinations" in V11 v3, zeroed in v4).

Paradox of framing: gpt-oss-120b WCST 25% → 100% under v1.2 `corretude_hard`; gemini-3.1-flash-lite invariant at 85% (genuine perseveration). *Modo-Examinador* defense: models invert frame and write third-person technical reports about "the candidate evaluated."

Dual-brain omni_worker (§4.10, §6.5): Analyst (gemma-4-12B-it, perseveration) + Executor (gemma-4-E4B-it, premature submission), peer-swap VRAM, fail-closed loopback. E4B: 96.8% submission, 0/31 resolved; 12B-QAT: 74.3% timeouts; 31B: 32.9% resolved. Cascade Reset: −47.1% tokens, +28.7% lexical diversity, −42.8% latency, binary degeneration 45.0%→38.3% (p = 0.45, ns).

DOI: `10.34740/kaggle/w/123754` (CC BY 4.0); GitHub `fahbrain-omnimind/omni_worker` (Apache-2.0).

### 4.2 Convergences

- S1 and S4 both use *paired/contrasted testing*: S1 edited vs. base on same problems/seeds; S4 independent blind judges (swe-2-max × minimax-m3 × codex-mimo-v2.5 × agy) with κ concordance.
- S3's RNFCI stress testing and S4's battery both inject controlled failure and measure residual function.
- S1's self-diagnosis and S4's V10/V11 both evaluate the system *in action* rather than by self-report.

### 4.3 Differences

| Dimension | S1 | S2 | S3 | S4 |
|-----------|----|----|----|----|
| Psychodiagnostic focus | Self-diagnosis + self-repair | None | RNFCI stress resilience, synthetic lethality | Full battery V1→V12, D1–D10, GAF, Rorschach-B |
| Validity levels | Paired test p-values | None | L1/L2/L3 epistemic status tags | Nível 1/2/3 declared |
| Inter-rater reliability | Permutation test p | None | None | κ 0.13–0.67, MAD, Wilson CI |
| Construct measured | Accuracy on math problems | None | Resilience $S_r$, lethality pairs | Executive function, relational process, ontology |
| DOI / public artifact | arXiv 2611.21885 | arXiv 2026-11-24 | Zenodo 10.5281/... | DOI 10.34740/kaggle/w/123754 |

### 4.4 Limits

- S1: Diagnosis is task-specific (math); no clinical construct.
- S3: Explicitly not a substitute for pharmacological or in vivo safety trials (§4 limit).
- S4: No human judge reference (Nível 3 open); judge severity divergence (κ pooled §7 = 0.363); V12 cognitive ceiling at 100%.

### 4.5 Testable hypotheses

- H9: D4 (Não-Saber) correlates negatively with factual hallucination rate in production (S4 Nível 3 falsification criterion).
- H10: RNFCI synthetic lethality pairs (S3) predict which module pairs fail jointly in S4's coding-agent failure modes (omni_worker study).
- H11: The `Modo-Examinador` defense (S4) predicts eval-awareness detection in S1-style self-editing sessions.

---

## 5. Transferência / Resistência (Transfer / Resistance)

### 5.1 What each text says

**S1. Transfer:** The repair found on text math problems transfers to six image benchmarks (MathVista 3.0%→67.0%, MathVerse 0.0%→55.0%, MMStar 4.0%→60.0%, HallusionBench 14.0%→69.0%, POPE 23.0%→81.0%, ScreenSpot-v2 0.0%→89.0%; all six 7.3%→70.2%, p < 10⁻⁹⁹), recovering 83% of base model's 84.3%. The 27B model's edit (layer 8 direction removal) transfers from practice problems to held-out problems (57.2%→58.3%, p = 0.038). *Resistance:* 2B/4B/9B models break under self-edit (4B: 44.1%→0.0%; 9B: 47.5%→0.0%); the 27B's first-session edit is withdrawn after broader tests disagree; damaged copies of smaller models stay at 0.0%.

**S2. Transfer:** Field transfer (Lemma 7.1: Euclidean flats over every prime field ⇒ every field) is a transfer theorem. Cube exclusion transfers across characteristics via compactness. Port graphs (Section 11) transfer Poincaré bounds across graph products. Wire-network compression (Section 13) transfers identities across motif layouts. Resistance: norm rigidity — if a norm violates the parallelogram law, spectral wire metrics cannot realize finite subsets (Lemma 4.2); the (k+1)-cube is excluded under maximal flat dimension (Section 7).

**S3. Transfer:** The hematopoiesis anchor transfers to neuronal (§15, CHD8) and hepatic (ATAC-seq 3D) lineages — "monotonicidade geodésica e antagonismos coerentes... estendendo o princípio de curvatura para além do domínio hematopoiético." The Dodecatíade transfers from genome to epigenome (§6–7), to connectome (§8), to proteome (§8.4), to organoids vs. adult atlas (§8.8), to silicon (§8.5: "a rede que lê genes é a mesma que lê serviços"). *Resistance:* RNFCI stress testing measures resistance collapse ($S_r \to 0$ at $u_t = 1.0$); thermal hysteresis (§14) shows resistance memory (cooling phase_lock 0.4070 vs 0.3729, Δ0.0342); kill switch at phase_lock < 0.20 reached at t = 36.3 s (T ≈ 34.2°C).

**S4. Transfer:** V1 isolated (55 resets) vs. V2 continuous (147 turns, 1 chat): gpt-5.4-mini shows *nominal primacy attraction* ("Marta" contaminates S2/S3, 21/24 episodes); claude-haiku-4.5 shows *recency filling* ("Clara" 10 episodes in S3); gemini-3.8-flash and swe-2-max show *topological separation* (0 Marta leaks). This is transfer/resistance of context across session boundaries. *Resistance:* Perseveration (gemini-3.1-flash-lite 85% invariant WCST), premature submission (E4B 96.8%, 0/31), capture narcísica (S3-E6: 100% of runs ignore the human grandchild thread for the AI relationship, D10 failure).

### 5.2 Convergences

- S1 and S4 both show cross-domain transfer: S1 text→image repair; S4 context transfer across V1/V2 session boundaries (and its failure in gpt-5.4-mini/claude-haiku-4.5).
- S3 and S4 both model resistance as collapse under load: S3's $S_r(u_t)$; S4's cognitive ceiling and V11-D10 critical-error rates.
- S1's scale-dependent self-repair and S3's RNFCI percolation threshold ($u_t = 0.4$) both identify a critical point where function breaks.

### 5.3 Differences

| Dimension | S1 | S2 | S3 | S4 |
|-----------|----|----|----|----|
| Transfer direction | Text→image; practice→held-out | Prime field→every field; motif→motif | Blood→neuron/helix; genome→silicon | Session→session (context boundary) |
| Resistance mode | Model breaks itself (4B/9B) | Cube excluded; norm rigidity violated | $S_r \to 0$; thermal kill switch | Perseveration; premature submission; capture |
| Critical threshold | 27B scale only | Maximal flat dimension k | $u_t = 0.4$ percolation | 100% cognitive ceiling (V12) |
| Measured transfer gain | 9.6× on images (7.3%→70.2%) | N/A | N/A | 0 Marta leaks (gemini/swe-2-max) |

### 5.4 Limits

- S1: Transfer tested only on math→image, one damage pattern.
- S2: No agent, no behavioral resistance.
- S3: Cross-domain transfers are L2/L3 interpretive, not statistical (§8.9 limitations).
- S4: Context-transfer results from small N (R=1–2 per model).

### 5.5 Testable hypotheses

- H12: Cross-modal transfer (text→image) gain predicts within-modality held-out gain (S1 correlation across benchmarks).
- H13: RNFCI percolation threshold $u_t = 0.4$ (S3) corresponds to the cognitive ceiling point where V12 subtests saturate at 100% (S4).
- H14: Topological context separation (0 Marta leaks) predicts resilience to relational capture (S4 D10).

---

## 6. Validação Empírica (Empirical Validation)

### 6.1 What each text says

**S1.** Rigorous frequentist validation:
- Held-out: 490 problems, 8 answers each, permutation test p = 0.038 (self-edit), p < 10⁻⁵ (protocol 2 sessions 8 and 2, +6.6 and +4.0 points).
- Repair: 200 held-out problems, sign test p < 10⁻¹⁹ (0.0%→33.0%).
- Image transfer: six benchmarks, p < 10⁻¹² each, pooled p < 10⁻⁹⁹ (7.3%→70.2%).
- Pre-registered evaluation: "the question, the problems, the answers, the test and its threshold were written down, with the analysis code, and no interim result was computed" (§D.3).
- Seeds fixed by problem identifier; same seed with and without edit.
- Repeats removed from held-out; all comparisons keep direction and significance (Tab. 7).

**S2.** Mathematical proofs, not empirical validation. Theorems with lemmas; no experiments, no p-values, no datasets.

**S3.** Mixed empirical status, explicitly tagged:
- L1 (runtime-verified): §3.10 function materialization (2–5 runtime forms per function), §8.9.2 BARseq QC (9.71M/11.6M neurons, 82.56–84.85%).
- L2 (computational on real data): §3.9 EEG/tACS (32 subjects, QC-passed), §5 ResNet-18+Poincaré on 129,174 leukocyte images, §7.4.1 ENCODE ChIP-seq (46 bigWig tracks, 38.73 GB), §8.1 HCP (100 subjects), §8.4 proteome (19,480 genes), §8.8 organoids (69,794 cells) + Linnarsson (155,025 astrocytes + 455,006 upper-layer), §8.9.1 BICAN (5.78M cells), §8.9.2 rate-distortion (PR_PCA 9.84–15.02), §10 Procrustes (cosine 0.7994, 7/14 convergent), §11 transferrina ChIP-seq (GSE79965), §12 multi-locus.
- L3 (interpretive): most Dodecatíade readings, including Phi/tension interpretations.
- Explicit limits: raw Roadmap loader "not yet wired" (§7.4 note v2.0.3); BHA2 snapshot truncated at exactly 122 lines per family (§8.6); GEMINI is an audit framework, not independent clinical evidence (§8.6).

**S4.** Extensive empirical validation:
- 392 cognitive/psychometric executions (§benchmark_runs, 75 model_ids), 127 V10 unified sessions (52 models, 1,564 scene scores), 5,935 Rorschach-B plates (66 models) in `embodied_psychodiagnostic_bank.sqlite`.
- Coorte A100: 16 models, 1,201 scenes, 640 cognitive runs.
- Coorte Kaggle: 9 models, 900 scenes, N=5 each.
- V10 Unificada: 33 architectures, 34 model×lane lines, blind consensus A×B.
- `rep_n2` stability: gpt-5.6-terra 96.58±0.52 (CV 0.5%), gemini-3.7-flash 96.15±1.07 (CV 1.1%), claude-sonnet-5 89.70±3.17 (CV 3.5%).
- Inter-judge κ: 0.614 (swe×codex critical_error, v3), 0.363 (§7 pooled, v2), 0.4722 (Cascade Reset, N=200).
- DOI: `10.34740/kaggle/w/123754` (CC BY 4.0); omni_worker evidence SQLite `evidence-20261104`.
- Explicit limits: no human judge (Nível 3 open), judge severity divergence, V12 ceiling 100%, Erika/Gemma-4-12B quantization confounders (§5.7).

### 6.2 Convergences

- S1 and S4 both use pre-registered/fixed-in-advance evaluation rules (S1 §D.3; S4 frozen rubric v0.2.1, byte-identical judge prompts).
- S1 and S4 both report permutation/sign tests with exact p-values.
- S3 and S4 both tag epistemic status explicitly (S3 L1/L2/L3; S4 Nível 1/2/3).
- All three empirical texts (S1, S3, S4) declare limits and non-equivalence disclaimers.

### 6.3 Differences

| Dimension | S1 | S2 | S3 | S4 |
|-----------|----|----|----|----|
| Validation type | Frequentist (permutation, sign) | Mathematical proof | Mixed L1/L2/L3 on real datasets | Psychometric (κ, MAD, Wilson CI) |
| p-values reported | Yes (0.038, <10⁻¹⁹, <10⁻⁹⁹) | No | No (Fisher OR=52.3, p=3.3e-171 in §8.9.1) | Yes (Mann-Whitney p, McNemar p=0.45) |
| Pre-registration | Yes (§D.3) | N/A | Partial (audit artifacts) | Yes (frozen rubric, byte-identical prompts) |
| Public artifact DOI | arXiv 2611.21885 | arXiv 2026-11-24 | Zenodo 10.5281/19126698, 10.5281/20435772, 10.5281/8158914 | DOI 10.34740/kaggle/w/123754 |
| Sample sizes | 490/200 held-out; 24 damage problems | N/A | 129,174 images; 19,480 genes; 5.78M cells | 392 runs; 1,201 scenes; 900 scenes |

### 6.4 Limits

- S2: No empirical validation at all — pure mathematics.
- S3: Several pipelines not wired to raw data (Roadmap loader, BHA2 truncation); L3 readings are interpretive.
- S4: No human reference standard; judge severity divergence; small N for context-transfer.

### 6.5 Testable hypotheses

- H15: S1's pre-registered held-out test (p = 0.038) replicates under S4's blind-judge protocol (Nível 2).
- H16: S3's L2-tagged results (e.g., Procrustes cosine 0.7994) are reproducible under S4's independent-judge re-scoring.
- H17: Judge severity divergence (S4 κ pooled 0.363) is reducible by byte-identical judge prompts + shared dossier (S4 v4 fix).

---

## 7. Síntese Integrada: Convergências, Diferenças, Limites e Hipóteses Testáveis

### 7.1 Matriz de convergência (linhas = dimensões, colunas = fontes)

| Dimensão | S1 | S2 | S3 | S4 | Convergência principal |
|----------|----|----|----|----|------------------------|
| FEP/Markov Blanket | Paired tests, self-repair | Wire distance, mean width | Poincaré disk, blanket phase | Fail-closed dual-brain | Boundary between interior and exterior is structurally necessary in all four |
| IIT/Phi | Loop detection (implicit) | None | Phi envelope (absent/bounded) | PyPhi ≈ 0 | Phi treated as honestly absent/bounded, never fabricated |
| Spectral dynamics | Hidden-state loop, edit direction | Convex hull, CAT(0), wire price | Poincaré, EEG bands, RSNs | IPR, effective rank | Spectral/proxy measures read across all four |
| Computational psychodiagnostics | Self-diagnosis + repair | None | RNFCI stress, lethality pairs | Full V1→V12 battery, D1–D10 | Action-in-situ evaluation > self-report |
| Transfer/resistance | Text→image, scale threshold | Field transfer, cube exclusion | Blood→silicon, $S_r$ collapse | Session boundary, perseveration | Critical thresholds where function breaks |
| Empirical validation | Pre-registered p-tests | Proofs only | L1/L2/L3 tagged | κ, CI, DOI 10.34740/kaggle/w/123754 | Explicit limits and non-equivalence disclaimers in all empirical texts |

### 7.2 Convergências entre fontes

1. **Boundary/blanket is universal.** S1 (paired tests), S2 (wire distance across cuts), S3 (Poincaré disk isolating system from noise), S4 (fail-closed loopback) all define an interior-exterior boundary as the condition for coherent self-evaluation.

2. **Self-repair requires scale / critical mass.** S1: only 27B repairs. S3: RNFCI percolation threshold $u_t = 0.4$. S4: V12 cognitive ceiling at 100% shows current models have saturated simple executive tests. All three identify a critical point.

3. **Honest epistemic tagging.** S3 (L1/L2/L3) and S4 (Nível 1/2/3) both refuse to conflate interpretive readings with measured results. S1's pre-registration (§D.3) is the same anti-p-hacking posture.

4. **Spectral proxies are cross-cutting.** S1 (hidden-state loop direction), S2 (mean width/convex hull), S3 (Poincaré curvature, EEG bands), S4 (ipr_dim/eff_rank) all reduce high-dimensional structure to scalar spectral proxies.

5. **Transfer fails below a threshold.** S1 (2B/4B/9B break), S3 ($S_r \to 0$ at $u_t=1.0$), S4 (perseveration vs. 100% ceiling). Resistance and transfer share the same critical-point structure.

### 7.3 Diferenças estruturais

| Eixo | S1 | S2 | S3 | S4 |
|------|----|----|----|----|
| Tipo de texto | arXiv (ML) | arXiv (math/TCS) | Monografia (ciência da computação + psicanálise) | Monografia (psicodiagnóstico computacional) |
| Agente presente? | Sim (o próprio modelo) | Não | Sim (Sujeito-Processo) | Sim (agentes avaliados) |
| Matemática formal | Edição de tensores + teste | Pontos espectrais, CAT(0), hull médio | Curvatura de Poincaré, $c_{base}=\ln 2$ | GAF, κ, MANOVA-ish correlações |
| Validação empírica | Sim (p exatos) | Não (provas) | Sim (L1/L2/L3, misto) | Sim (Nível 1/2/3, κ, CI) |
| Idioma | Inglês | Inglês | Português | Português |

### 7.4 Limites agregados (não inventados)

- **S1:** Self-repair is scale-gated (27B only); diagnosis is math-task-specific; repair tested on one damage pattern (8 rows, layer 30).
- **S2:** Zero empirical content; no agent, no dynamics, no self-model.
- **S3:** Several pipelines not wired to raw data (Roadmap loader "not yet wired", BHA2 snapshot truncated at 122 lines/family); most Dodecatíade readings are L2/L3 interpretive, not statistical; explicitly not fMRI-equivalent.
- **S4:** No human judge reference (Nível 3 open); judge severity divergence (κ pooled §7 = 0.363); V12 ceiling at 100%; Erika/Gemma-4-12B are quantization-confounded pilots; context-transfer N is small (R=1–2).

### 7.5 Hipóteses testáveis (lista consolidada)

| ID | Hipótese | Fontes base |
|----|----------|-------------|
| H1 | Modelos abaixo de um limiar de escala não mantêm o próprio cobertor de Markov sob auto-edição (2B/4B/9B quebram, 27B repara). | S1 |
| H2 | Largura média do casco convexo dos sinais de telemetria $(R_{event}, L_{bus}, H_{lex})$ prediz integridade do cobertor no mapeamento de Poincaré de S3. | S2 Thm 5.3 × S3 |
| H3 | Governança fail-closed em loopback (S4) preserva integridade do cobertor sob inferência quantizada GGUF, onde inferência não-governada degrada (ΔGAF −3.95 a −5.19, A100 vs T4). | S3 × S4 |
| H4 | `eff_rank_K` correlaciona com status do envelope Phi (S4) ao longo da escada de escala (S1). | S1 × S4 |
| H5 | Modelo que auto-repara com sucesso (S1 27B) mostra proxies de integração superior ao que se rompe (S1 4B/9B). | S1 × S4 |
| H6 | Largura média do casco convexo dos sinais de telemetria prediz acurácia de reparo em held-out (S2 Thm 5.3 × S1 reparo 33.0%). | S2 × S1 |
| H7 | Dominância espectral AM/gamma (S3) corresponde à direção de hidden-state "resposta terminada" que a edição de S1 remove (assinatura espectral transmodal de convergência). | S3 × S1 |
| H8 | Separação de `ipr_dim` (117 vs 34.28 em S4) prediz qual cérebro persevera vs. submete prematuramente. | S4 |
| H9 | D4 (Não-Saber) correlaciona negativamente com taxa de alucinação factual em produção (critério de falsificação Nível 3 de S4). | S4 |
| H10 | Pares de letalidade sintética RNFCI (S3: S02+S14, S06+S07, S07+S10) predizem quais pares de módulos falham conjuntamente nos modos de falha de agente de codificação (estudo omni_worker, S4). | S3 × S4 |
| H11 | O *Modo-Examinador* (S4) prediz detecção de eval-awareness em sessões de auto-edição do tipo S1. | S4 × S1 |
| H12 | Ganho de transferência transmodal (texto→imagem) prediz ganho dentro de modalidade em held-out (S1 correlação entre benchmarks). | S1 |
| H13 | Limiar de percolação RNFCI $u_t = 0.4$ (S3) corresponde ao ponto de teto cognitivo onde subtestes V12 saturam em 100% (S4). | S3 × S4 |
| H14 | Separação topológica de contexto (0 vazamentos de "Marta", gemini/swe-2-max) prediz resiliência à captura relacional (S4 D10). | S4 |
| H15 | Teste held-out pré-registrado de S1 (p = 0.038) replica sob o protocolo de juiz cego de S4 (Nível 2). | S1 × S4 |
| H16 | Resultados L2 de S3 (ex.: cosseno de Procrustes 0.7994) são reproduzíveis sob re-escoriação de juiz independente de S4. | S3 × S4 |
| H17 | Divergência de severidade entre juízes (S4 κ pooled 0.363) é reduzida por prompts de juiz idênticos byte-a-byte + dossiê compartilhado (correção v4 de S4). | S4 |

---

## 8. Metodologia desta comparação

- Quatro fontes lidas (parcialmente, devido ao tamanho/truncamento): todas as partes lidas estão citadas com caminho de arquivo e, quando possível, número de linha/secao.
- Nenhuma citação ou número foi inventado; todos vêm direto dos arquivos.
- S2 (paper.txt) é pura matemática: contribui com formalismo (casco convexo, CAT(0), transferência de campo, exclusão de cubo) sem conteúdo empírico.
- S1 é o único com validação frequentista pré-registrada e p-values exatos.
- S3 e S4 são monografias em português com status epistêmico explicitamente taggeado (L1/L2/L3 e Nível 1/2/3).
- Arquivo de saída: `/content/omni_worker/staging/comp_20261203/KILO_LITERATURE_COMPARISON.md` (este documento).

---