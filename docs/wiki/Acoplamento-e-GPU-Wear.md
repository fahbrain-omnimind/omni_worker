# Acoplamento & Desgaste Físico da GPU (`gpu_wear`) / Architectural Coupling & Physical GPU Wear

## 1. Por que um 3º eixo? (Capacidade ≠ Degradação) / Why a 3rd Axis?
- **pt-BR:** VRAM cheia e ociosa (`gpu_util ≈ 0%`, GPU fria `45–55 °C`) representa **ocupação de capacidade**, não desgaste termodinâmico. O gate estático anterior (`vram_ratio ≥ 80% → vagus_gpu_throttle = 1.0`) saturava falsamente em GPUs frias e ficava cego a cargas compute-bound quentes com VRAM baixa.
- **EN:** Full idle VRAM is **capacity occupancy**, not physical wear. Over `8,893` real L4 probes (`32.4` days in `data/somatic_probes.sqlite`), `52 h` accumulated real thermal wear with `VRAM < 90%` (static false negatives) and `2 h` had `VRAM ≥ 90%` with `wear ≈ 0` (static false positives); daily correlation `r(ΔW, T̄) = 0.80 > r(ΔW, VRAM≥90%) = 0.66`.

## 2. Física Portada (`omnimind-kilombo-sovereign` → L4, commit `c2dac1e`)
- **Arrhenius empírico (`arrhenius_empirical_v1`):** `k_ref = 4.190393e-5/ciclo @65 °C`, `cycle_s = 155 s`, `Ea = 0.0201 eV` (EDLC Brand1), `α = 0.269760`, piso `0.05`, *annealing recovery* abaixo de `60 °C` / `50.5 °C`.
- **Fadiga Rainflow (`ThermalRainflowFatigue`):** ASTM E1049-85 (3 pontos) + Coffin-Manson/Norris-Landzberg (`Ea_rf = 0.65 eV`, `q = 2.1`) com **reset de `reversals` em gaps `> 300 s`** para eliminar ciclos espúrios de downtime.
- **Gate com histerese (`GpuWearGate`):** estados `green (0.0) / yellow (0.5) / red (1.0)` sobre `cohesion`, `acc_rate_norm_1h`, `thermal_duty_1h`, `shock_cycles_1h` e `excursion` vs mediana 24 h (`10` ciclos frios para sair de `red`, `5` para sair de `yellow`).

## 3. Evidência de Acoplamento Medido (`2026-12-06`)
- Homeostase (`ee6cd8d`): `host_state=optimal` em `87,6%` (`277/316`), `0/316` divergências nos eixos host/GPU.
- Plasticidade (`3c4c2d2`): de `0` holds em `1.560` ciclos para `112/158` ciclos pós-fix (`3/152` divergências na lane VRAM).
- Modulação (`integration_loop`): `swap_threshold_delta ↔ vram_ratio` passou de `r = -0,077` para **`r = +0,792`** (`p < 0,002`, permutação `500×`).
- `kernel.coupling_snapshot` sob carga (35 ciclos): `attractor_ceiling = 0/35`, `entropy_missing = 0/35`, `s_meta_low = 0/35`.

*Links:* [gpu_wear.py](../blob/master/src/omni_coworker/soma/gpu_wear.py) · [test_gpu_wear.py](../blob/master/tests/test_gpu_wear.py) · [DEVIN_WEAR.md](../blob/master/docs/audits/judges_wear_arrhenius_20261206/DEVIN_WEAR.md)
