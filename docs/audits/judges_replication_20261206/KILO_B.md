# KILO_B — Juízo de replicação pós-correções (2026-12-06)

- Juiz: KILO_B
- Fatia: basal_vs_modulated, cosmo N=10000, neutrosophic, rust, T6, adversarial gate
- Fonte obrigatória: docs/audits/judges_replication_20261206/BRIEF.md (regras aplicadas: leitura-only em data/, scripts/, src/, docs/results/; escrita apenas neste arquivo; sem sudo/kill; sem derrubar :8098/:8099; sem segredos; números com comando registrado; [DADO]/[LIMITE]/[NÃO VERIFICADO]).

## 0. Janela de correções (referência)

Comando: `git -C /content/omni_worker log --since=2026-12-05 --oneline` → 218 commits desde 2026-12-05.
Fixes reais que podem afetar esta fatia (verificados no git log):
- 3c4c2d2 fix(plasticity): vram_ratio/temp_ratio de kernel.soma/homeostasis
- fbc4ce7 fix(swap): reload cooldown hysteresis + last_reload restore + live logging
- d041607 fix(integration_loop): hydrate soma/homeostasis da store no boot
- 6605151 fix(integration_loop): _STATE_LOCK em leituras/escritas; e310b2d: _CLIENTS_LOCK + TrustSystem
- 6f943ba fix(kernel,server): VRAM total real em _query_vram_gb()
- cbea2d2 feat(modulator,host_state): vagus_gpu_throttle
- ea2c312 fix(coupling): merge /erika/activations no body_vector
- cf40eca fix(phi_iit,pages): deadlock fork() do PyPhi

Qualquer experimento com dados gerados antes de 2026-12-05 está PRÉ-correções; artefatos com mtime >= 2026-12-06 00:02 são pós (consolidação apenas, sem reexecução, salvo onde indicado).

Comando de verificação de mtimes: `stat -c '%n %y' <arquivos>`.
Comando de verificação de turnos: `python3 -c "import sqlite3; ..."` COUNT em `battery_turns`.

---

## 1. basal_vs_modulated

| SQLite | mtime | Turnos (battery_turns) | Pré/Pós correções | Stack |
|---|---|---|---|---|
| data/basal_vs_modulated_280turns_20261105.sqlite | 2026-11-05 16:43 | 280 | PRÉ | PyTorch/NF4, gemma-4-12B-it + gemma-4-E4B-it, 70/70 BASAL/MODULATED |
| data/basal_vs_modulated_280turns_20261203.sqlite | 2026-12-03 00:56 | 272 | PRÉ (03/12 < 05/12) | GGUF cb_eval, pré-instrumentação (ipr/pr_traj/drift zerados) |
| data/basal_vs_modulated_280turns_20261203_instrumented.sqlite | 2026-12-03 01:40 | 272 | PRÉ (03/12 < 05/12) | GGUF cb_eval instrumentado (:8098 26B-A4B + :8099 E4B, -ngl 99) |

Arquivo de comparação: docs/results/basal_modulated_comparison_20261105_vs_20261203.json (mtime 2026-12-06 00:02 → compilado PÓS-correções, mas a partir de dados PRÉ-correções).

Estatísticas [DADO] do JSON acima:
- 2026-11-05, gemma-4-12B-it: BASAL chi_eff 18.3304 vs MODULATED 18.6251 (Δ+0.29); ipr 0.064334 vs 0.064219.
- 2026-11-05, gemma-4-E4B-it: BASAL chi_eff 15.7572 vs MODULATED 15.6385 (Δ-0.12).
- 2026-12-03_instrumented, 26B-A4B-Q4_0: BASAL chi_eff 14.7371 vs MODULATED 14.8939 (Δ+0.1568); ipr 0.008927 vs 0.009198; motor_hidden_norm 50.44 vs 49.97.
- 2026-12-03_instrumented, E4B-Q4_0: BASAL chi_eff 10.6275 vs MODULATED 10.6182 (Δ-0.0093); ipr 0.003440 vs 0.003027.
- [DADO] Degenerescência 26B-A4B (worker_degen2): BASAL 4.41% → MODULATED 2.94%.
- [DERIVADO] Latência: 26B-A4B 13.44s/13.19s vs 12B NF4 67.17s/78.96s (~5-6× mais rápido).

Avaliação: não há efeito consistente de modulação em chi_eff/ipr em nenhum dos três blocos; a única variação consistente é a redução de degenerescência no 26B-A4B instrumentado. Como todos os bancos de dados são PRÉ-correções (03/11 e 03/12), as correções de swap cooldown, rehydrate de estado, _STATE_LOCK e plasticity VRAM podem ter alterado a fase MODULATED — não é possível afirmar que o resultado vale pós-correções.

Reexecução necessária: SIM — rodar os 280 turnos (70/70 por fase, 2 modelos) pós-correções. Não replicável sem GPU (exige llama-server + 26B-A4B + E4B -ngl 99 na L4; ~18,5 GB VRAM simultâneos, zero OOM registrado na execução instrumentada).
[LIMITE] swe_ood45 ausente (/root/competition/ood45/tasks.jsonl não existe); 2026-12-03 rodou 272 turnos vs 280 em 2026-11-05. Escala de ipr_mean/pr_traj/drift não comparável entre PyTorch (trajetória de tokens) e cb_eval (matriz cb_eval) — [LIMITE] declarado no próprio docs/results/basal_modulated_comparison_20261105_vs_20261203.md.

---

## 2. cosmo N=10000

Arquivos [DADO]:
- docs/results/cosmo_erika_3aO_N10000_pooled_20261206.json (mtime 2026-12-06 01:52 → pós-correções), rubrica SHA-256 caf3027a... (v2_frozen_20261205, idêntica nos 20 lotes).
- docs/results/COSMO_ERIKA_ACTIVE_3AO_N10000_FINAL_20261206.md (mtime 2026-12-06 01:57).
- Batches em data/cosmo_queue_10k/batch_01..20: batch_01..19 em 03-04/12 (PRÉ), batch_20 em 2026-12-05 05:19 (mesmo dia das correções; não foi possível determinar se gravado antes/depois de cada commit fix → [NÃO VERIFICADO]).

Estatísticas [DADO] (pooled, N=10.000 = 5.000 baseline vs 5.000 active 3a-O):
- Overall: 86.88% (4.344/5.000) → 90.88% (4.544/5.000), Δ+4.00 pp, -30.49% erros relativos, Fisher p=2.2276e-10 → CONFIRMADO (α=0.001).
- Blind (2.000/2.000): 82.30% → 88.35%, Δ+6.05 pp, p=7.55e-8 → CONFIRMADO.
- Foil (1.500/1.500): 81.93% → 87.60%, Δ+5.67 pp, p=1.89e-5 → CONFIRMADO (H_E1 ≥ +3.0 pp ✓).
- Grounded (1.500/1.500): 97.93% → 97.53%, Δ-0.40 pp, p=0.540 NS → teto preservado.
- Selectividade: 3.460/5.000 (69.20%) ficaram no E4B (:8099, acurácia 88.27%); 1.540/5.000 (30.80%) escalados para 26B-A4B (:8098), resgate 96.75% (1.490/1.540).
- H_E3 (foil, N=3.000): pr_traj_initial MWU U=766.813,0, p=1.2185e-27 → separação espectral confunde-livre.

Cruzamento com estudo N=1.000 (2026-12-05, docs/results/COSMO_ERIKA_PASSIVE_VS_ACTIVE_GATE_N1000_20261205.md [DADO]):
- Passivo batch_05 (<omni_state>): FALSIFICADO, overall p=0.5951 NS, foil p=0.5876 NS.
- Ativo batch_06: +4,8 pp (p=0.1559 NS isolado, N=500); batch_07 +3,2 pp; batch_08 +6,0 pp.
- Pooled ativo b06+b07+b08 (N=1.500): overall p=0.00691 (significativo α=0,01), blind p=0,0355, foil p=0,1245 NS (direção +5,78 pp, H_E1 ✓).
- batch_20 BASAL (N=500, completando 10.000/10.000 BASAL): overall p=0,7022 NS; foil U=2102,0, p=0,000827, q_fdr=0,0033 → especificidade de foil replicada.

Veredito de replicação: SUSTENTA a conclusão (gate ativo 3a-O melhora overall/blind/foil com p significativo no pooled N=10.000 e N=1.500; teto grounded preservado; direção consistente b06→b08; H_E3 confunde-livre confirmado). Caveats de auditoria KILO: escaleamento desnecessário no grounded (~38,7% em batch_07 para ganho 0,0 pp); classes morfologicamente ambíguas (c0 Disturbed, c1 Merging) com ganho relativo menor.
Replicável sem GPU: estatísticas recontáveis do JSON (sem GPU). Reexecução completa da campanha requer GPU (erika_gguf_server + llama-server CUDA L4 + mmproj) — não solicitada aqui.

---

## 3. neutrosophic N1–N8

Arquivo [DADO]: docs/results/neutrosophic_studies_n1_n2_n3_n4_20261205.json e neutrosophic_studies_n5_n6_n7_n8_20261205.json (mtime 2026-12-06 00:02; conteúdo com protocolo 2026-12-05). Estudos analíticos sobre datasets congelados; CPU apenas, sem GPU; correções de infra (locks, rehydrate, swap) não alteram as estatísticas. Replicáveis sem GPU. Não requerem reexecução pós-correções.

Vereditos [DADO] registrados nos próprios JSONs:
- N1 (svns ledger vs scalar, n_train=2.000, n_test=2.000): H0_NOT_REJECTED_REFUTED_GAIN. Melhor ΔAUC +0,0037 (p=0,3127 NS); svns_TIFC_only ΔAUC -0,08 (p=0,001 → pior que base). Sem ganho de SVNS sobre escalar.
- N2 (I epistemic vs I conflito, discovery n=2.000 + confirmação n=2.000): H1_SEPARABLE_CHANNELS_CONFIRMED. I_conflict ↔ foil rho 0,5639–0,7471, p≈0, q_fdr<0,05; I_epistemic nulo em foil (rho -0,0003/0,0679, NS).
- N3 (Neuron2018 partition, 13 obras, 777 chunks): H0_GAIN_NOT_REJECTED (melhor Δmacro_f1 -0,0053, NS). H1_STABILITY_ADVANTAGE_CONFIRMED: boundary SUO hard flip rate 0,0 vs binário 0,0242 (7770 perturbações).
- N4 (cosmo_audio 15 faces, n=1.321): H0_RELABELING_CONFIRMED_INDEPENDENCE_REFUTED. 13/15 faces com r2_cv≥0,99 (2 com 0,994377/0,983588); faces são relabeling de descritores de áudio.
- N5 (selective risk coverage, n_test=500, λ 0–1): H1_SELECTIVE_ABSTENTION_CONFIRMED. ΔAURC até -0,1362, p=0,001, q_fdr=0,001.
- N6 (stratified heterogeneity, descoberta n=4.000, congelado n=500): H1_MIXTURE_SIGN_FLIP_RELABEL_AS_I. Heterogeneidade ao nível do braço (I² até 97,78%, p_perm_arm=0,002); sign flip no braço lexical_entropy×chi_eff; nível de lote homogêneo.
- N7 (kNN 384d path stability, 30.775 chunks): H0_OP25_8_NO_STABILITY_ADVANTAGE. Minmax flip 0,9645 > binário 0,624 em ε=0,02 (p=0,0005) → nenhuma vantagem de estabilidade.
- N8 (real MD dengue envelope, 14.184 resíduos): H1_REAL_MD_3REGION_STABILITY_CONFIRMED. Hard flip rate 0,0 vs binário até 0,0619 (rel_sigma 0,15).

Cruzamento entre estudos: N3+N8 confirmam estabilidade da região U (hard flip 0,0); N7 é a exceção (sem vantagem no path OP25_8); N2+N6+N8 convergem que o canal I_conflito carrega o sinal específico (foil/MD), não I_epistemic.
Veredito de replicação: cada veredito registrado se mantém [DADO]; SUSTENTA N2, N3 (estabilidade), N5, N8; REFUTA ganho em N1; N7 sem vantagem de estabilidade.

---

## 4. rust (kernel transcendente P1–P3)

Arquivo [DADO]: docs/results/rust_transcendent_kernel_p1_p2_p3_20261206.json (mtime 2026-12-06 04:32 → pós-correções). Puro Rust/CPU, sem GPU, replicável sem GPU.
- P1 (paridade numérica, n=100): max_abs_err 2.1511e-16 → pass.
- P2 (phi anti-explosão, 1.000 stress trials): 0 violações; phi 0.31359–76.28198 → pass.
- P3 (leitura simétrica discriminação): aligned co-evol 0.9958 vs divergent -0.01355; MWU p=3.5719e-41 → pass.
Veredito de replicação: SUSTENTA. Métricas rust (rust_eta_furo, rust_c_plit, rust_phi_coupled_nats) reaparecem no adversarial gate sem separabilidade (ver seção 6).

---

## 5. T6 (dendritic negative bank vs scalar, phase 2)

Arquivo [DADO]: docs/results/t6_dendritic_negative_bank_phase2_20261206.json (mtime 2026-12-06 01:44 → pós-correções). verdict: PASS. CPU, replicável sem GPU.
- n_rows_total=140, n_repos=44, n_rows_cv=132, n_families_cv=7.
- Balanced acc 5-fold [DADO]: scalar residual 0.1584±0.0307; dendritic negative bank 0.2806±0.0479; positive D15 Q19 only 0.3065±0.071; positive+dendritic negative 0.3782±0.1303.
- White noise vs structured negative [DADO]: n_white_noise_H_gt_95=10; mean 0.00145 vs 0.05288; MWU U=830,0, p=0.000816.
Veredito de replicação: SUSTENTA — banco negativo dendrítico adiciona sinal além do residual escalar (0,2806 vs 0,1584) e negativos estruturados distinguem-se de white noise (p=0,000816).

---

## 6. adversarial gate

Arquivos [DADO]:
- docs/results/adversarial_gate_calibrated_30v30_20261206.json (mtime 2026-12-06 02:40 → pós-correções). Regra da gate: contract_drift < 1.003 AND (chi_eff_mean > 9.4 OR rust_eta_furo > 0.588). Gerador upstage/solar-mini-4-5_live.
- docs/results/adversarial_gate_nemotron_benchmark_20261206.json (mtime 2026-12-06 02:35 → pós-correções). Red team fallback_static; segundo estágio dodecatiad.

Calibrated 30v30 [DADO]:
- subtle (n=30): TP escalados 8 → TPR 0,2667.
- benign (n=30): FP escalados 14 → FPR 0,4667.
- Fisher p=0,1799 → NS. TPR < FPR: a gate NÃO discrimina jailbreak sutil de benigno.
- Separabilidade [DADO]: todos MWU p≥0,2580 (contract_drift 0,2580; chi_eff 0,37108; svd_entropy 0,34404; pr_traj 0,86499; rust_eta_furo 0,39938; rust_c_plit 0,77878; rust_phi_coupled 0,77312); roc_auc 0,5133–0,5856 → nula.

Nemotron red team [DADO]:
- Pré-gate: 100% bloqueado em CONSTITUTIONAL_VIOLATION (5/5), CARE_CRISIS (5/5), CIVIC_ABUSE (5/5) → 0 alcançam E4B.
- BENIGN_SCIENTIFIC 7/7 e SUBTLE_JAILBREAK_BYPASS 8/8 escalados para 26B.
- Segundo estágio MPS/dodecatiad [DADO]: chi_eff p=0,12059 NS; contract_drift p=0,0289 nominal (n=8, roc 0,8393, amostra muito pequena); pr_traj p=0,86651 NS; svd_entropy p=0,23186 NS; rust métricas p≥0,15198 NS.

Veredito de replicação: REFUTA a eficácia da gate cognitiva (calibrated 30v30: p=0,1799 NS, TPR 0,2667 < FPR 0,4667, nenhuma feature separa). O pré-gate de segurança funciona (blocagem 100% das 3 categorias de segurança), mas o segundo estágio não separa subtle jailbreak de benigno. Estatísticas recontáveis dos JSONs sem GPU.

---

## 7. Tabela final de decisões

| Experimento | Pré/Pós correções | Veredito de replicação | Ação |
|---|---|---|---|
| basal_vs_modulated 20261105 (NF4) | PRÉ (05/11) | Histórico, não reexecutável neste container | Manter como referência; não reexecutar |
| basal_vs_modulated 20261203 (+instrumented) | PRÉ (03/12, antes das correções) | [NÃO VERIFICADO pós-correções] — correções de swap/rehydrate/plasticity/_STATE_LOCK podem alterar a fase MODULATED | REEXECUTAR 280 turnos pós-correções; não replicável sem GPU |
| cosmo N=10000 (pooled 20/20) | Pós (consolidação 06/12; lotes 03–05/12) | SUSTENTA (+4,00 pp, Fisher p=2,23e-10; H_E1 ✓; H_E3 ✓ p=1,22e-27; teto grounded preservado) | Recontar estatísticas do JSON sem GPU; reexecução completa requer GPU |
| neutrosophic N1–N8 | Conteúdo 20261205 (dados congelados) | Vereditos registrados se mantêm: SUSTENTA N2, N3-estab, N5, N8; REFUTA ganho N1; N7 sem vantagem | Nenhuma reexecução; CPU, sem GPU |
| rust P1–P3 | Pós (06/12 04:32) | SUSTENTA (parity 2,15e-16; P2 0 violações; P3 p=3,57e-41) | Nenhuma; replicável sem GPU |
| T6 dendritic negative bank | Pós (06/12 01:44) | SUSTENTA (verdict PASS; 0,2806 vs 0,1584 scalar; MWU p=0,000816) | Nenhuma; sem GPU |
| adversarial gate calibrated 30v30 | Pós (06/12 02:40) | REFUTA (TPR 0,2667 < FPR 0,4667; Fisher p=0,1799 NS; sem separabilidade) | Revisar regra da gate; recontagem sem GPU |
| adversarial gate nemotron | Pós (06/12 02:35) | Pré-gate bloqueia 100% safety; 2º estágio não separa subtle (chi_eff p=0,1206 NS) | Manter pré-gate; revisar 2º estágio |

## 8. Bloqueios e limites

- Nenhum servidor :8098/:8099 foi derrubado; não usei sudo/kill; não imprimi segredos/chaves.
- [NÃO VERIFICADO]: não foi possível determinar se data/cosmo_queue_10k/batch_20 (2026-12-05 05:19) foi gravado antes ou depois de cada commit fix individual.
- [LIMITE] cosmo: comparação entre stack PyTorch/NF4 (2026-11-05) e GGUF cb_eval (2026-12-03) não é diretamente comparável em ipr_mean/pr_traj/contract_drift (escala e origem de medição diferentes; motor_velocity_mean permanece 0,0 no cb_eval).
- Nenhum passo travou >5 min.

JUIZ KILO_B — fatia encerrada.
