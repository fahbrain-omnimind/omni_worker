# KILO_ARRHENIUS — Mapeamento da Física Arrhenius / Fadiga / Vacância / Histerese / E04

## 1. thermal.rs (Rust crate)
- Arquivo: `omnimind-native/crates/omnimind-kernel-core/src/thermal.rs`.
- Arrhenius difusão: `D = D0 * exp(-Q/(k_B*T))`, exponent clamped [-700,700], `D0=1.0` [DADO].
- Constantes Q (eV): Si hcp 0.116671; Cu fcc 1.783499; Fe bcc 1.30; W bcc 1.70; Cr bcc 1.40. k_B difusão = 8.6173303e-5 eV/K; k_B wear = 8.617333262145e-5 eV/K [DADO].
- WearCalibration (MetSuperCap INRIM Brand1 10F_3 @65°C): k_ref_per_cycle=4.190393e-5; cycle_s=155.0; t_ref_k=338.15; t_base_c=65.0; ea_ev=0.30; alpha=0.216944; recovery_deep=0.10; recovery_moderate=0.025 [DADO].
- k_eff = alpha*k_ref/cycle_s. f(T)=exp[-Ea/kB*(1/T_K-1/T_ref_K)]. Step dW=k_eff*f(T)*dt se T>t_base, dt clamp [0,120]s [DADO].
- CHUDNOVSKY_RESONANCE_HZ=75.40 [DADO].

## 2. multilattice.rs
- LAMBDA_ANNEAL=0.005 (Stiegler). Baseline: memory_full_avg10=0.36, memory_some_avg10=8.80, io_some_avg10=60.21, swap_used_gib=21.17, cpu_pkg_celsius=75.0, inter_component_t_variance_baseline=175.0 [DADO].
- Sector5 thresholds default: memory_full 5.0/15.0, io_some 80/100, swap 25/28 GiB, cpu_pkg 95/100°C, var 2500/4000 [DADO].
- L_multilattice_var = var(T)/mean(T)^2 [DERIVADO].
- Volition policy: Green temp 0.85/top_p 0.95/4096 tokens; Yellow 0.65/0.85/2048; Red 0.40/0.70/1024 [DADO].

## 3. hysteresis_operator.py
- Fórmula H_t = ((A-A0)/(1-A0))*(1-sigma_res/sigma_init) [DADO].
- DEFAULT_CHANCE=0.125, REFERENCE_HT=0.0634, tau=48h [DADO].
- compute_from_multilattice: A_ml=clip(0.6*c_prox+0.4*c_var,0.10,0.95), A0=0.05, c_prox=exp(-|mean_cpu-h_slow|/25), c_var=clip(1-mean_lvar/2,0,1), sigma_init=max(0.15,(max_cpu-45)/55), sigma_res=sigma_init*(1-0.1121) [DADO].
- compute_from_somatic_db: A=0.7*mean(cohesion)+0.3*mean(phase_lock), A0=0.05, sigma_init=max(0.10,(Tmax-45)/55), sigma_res=clip(mean(thermal_memory),0.01,sigma_init) [DADO].
- Phi_H = (elos_ok/total_elos)*exp(-2*|H_t-0.0634|) [DADO].

## 4. ThermalRainflowFatigue (somatic_sensor.py)
- Params: ea_ev=0.65, q=2.1, a_scale=1e6, kb=8.617333262145e-5 [DADO].
- Micro-noise filter <1.0°C [DADO].
- Nf = A*(ΔT)^-q * exp(Ea/(kB*Tmax)); damage = 1/Nf; implementado como cycle_damage = (ΔT)^q * exp(-Ea/(kB*Tmax))/a_scale [DADO].
- Miner acumulativo em damage_miner [DADO].

## 5. E04 beta_wear
- n=1,280,001 pares T>65°C; β efetivo=0.0133 (R²=0.0032); Ea efetivo=0.0214 eV (R²=0.0043) vs adotado 0.0201 eV; bias ln=+0.0085 [DADO].
- Conclusão: β<0.75 sublinear; modelo superestima wear quente; circularidade declarada [INTERPRETAÇÃO].
- Fonte: Wang CUP 2023 cap.6 [DADO].

## 6. Vacância somática
- test_somatic_vacancy_integration.py valida arrhenius_diffusion_rates [DADO].
- LATTICE_ELEMENTS 8-elementos (Si,Cu,Fe,Al,Au,Nd,Ta,Pt) [DADO].
- LIMITE: testes empíricos de vacância não localizados além da integração; calibração HF não inspecionada nesta fatia [LIMITE].
