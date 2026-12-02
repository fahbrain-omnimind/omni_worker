# PyPhi Cost Profile — Onde a Exponencial Morde (2026-12-02)

[MEDIÇÃO] Telemetria real em `/tmp/profile_pyphi_cost.py` sobre TPMs empíricas do `system_blanket`
(nós `hw_cpu, hw_ram, hw_vram, hw_temp[, sys_coherence]`, quantis 0.35/0.65, Dirichlet 0.5).

## Dados medidos

| N | estados | subsystems (`_sia`) | cuts (`evaluate_cut`) | major_complex | s/cut |
|---|---------|--------------------|-----------------------|---------------|-------|
| 4 | 16 | 15 | 50 | **33.1s** | 0.59s |
| 5 | 32 | 31 | 180 | **421.4s (7min)** | 2.2s |
| 6 | 64 | 63 | ~602 (extrapolado) | ~85min/run [obs: ~1.5–2h c/ phi_null] | ~8.5s |
| 7 | 128 | 127 | ~3108 | ~26h projetado | ~30s |
| 8 | 256 | 255 | ~15k | ~semanas | ~2min |

Dois fatores exponenciais compostos:
1. **Contagem de cuts** ≈ Σ_k C(N,k)·(2^k−2) → ~3.3×/nó (50→180→602)
2. **Custo por cut** ∝ tamanho do repertório 2^N → ~3.7×/nó (0.59→2.2→~8.5s)

Combinado ≈ **12.5×/nó** — exatamente o observado (33s→421s→~5100s).

## Hotspot (cProfile N=4, 33s, 24.6M calls)

```
major_complex → complexes → subsystems (2^N−1) → sia/subsystem
  → _sia → evaluate_cut (89% do tempo)
    → ces → concept (175.560 calls!) → find_mice → find_mip
      → evaluate_partition → partitioned_repertoire + hamming_emd
        → pyemd.emd (C ext, mas ~10k calls c/ overhead Python)
```

`find_mice`/`find_mip` iteram bipartições do purview; cada uma re-marginaliza
o repertório completo e resolve um EMD. O custo é **overhead Python × calls**,
não o EMD em si.

## O que preserva paridade E método (IIT-3.0 exato)

1. **`sia(subsystem_full)` em vez de `major_complex`** — GRÁTIS, ~10×:
   `major_complex` avalia todos os 2^N−1 subsystems p/ achar o de Φ máximo.
   Para "Φ da rede inteira" basta `compute.sia` no subsystem completo:
   602→62 cuts no N=6. **Mesmo valor de Φ** (major_complex retornou todos os
   nós nas nossas corridas — o complexo É a rede toda). Caveat: não detecta
   subconjunto com Φ maior — mas é isso que reportamos.
2. **PARALLEL_CUT_EVALUATION/CUT/COMPLEX** — 12 cores ociosos; `_try_import_pyphi`
   os desliga explicitamente. Re-ligar = speedup grátis (testar overhead joblib).
3. **Numba/torch no `evaluate_partition`** — marginalização + acumulação de
   distâncias é numpy puro; batch dos cuts de um subsystem (todos compartilham
   os mesmos repertórios não-particionados) → 10–50×, mesma matemática.
4. **`config.CUT_ONE_APPROXIMATION`** — flag oficial PyPhi, reduz purviews;
   NÃO é paridade estrita (aproximação sancionada — medir speedup como opção).
5. **Port Rust de `evaluate_partition`/`find_mip`** — mesma exponencial,
   ~10–100× de constante. N=6→~1–2min; N=8→~dia. **NÃO quebra o muro
   assintótico** — a alegação "Rust resolve o custo do PyPhi" é imprecisa:
   resolve a constante, não a exponencial.
6. **Branch-and-bound nos subsystems** — bound admissível para Φ é pesquisa,
   risco de paridade.

## Conclusão operacional

O gargalo não é "PyPhi lento" — é **escopo × exponencial**: 63 subsystems ×
cuts × EMDs. A melhoria real mantendo paridade é hierárquica:
`sia-only` (10×, grátis) → parallel/numba (10–50×) → Φ* Rust segue como
proxy online O(n³); PyPhi exato vira ground-truth offline ~minutos, não horas.
