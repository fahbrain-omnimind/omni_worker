#!/usr/bin/env python3
"""Verificador P1/P2/P3 do TranscendentKernel Rust (kernel_compute).

P1: paridade numerica rust_project_q19 vs. project_q19 de referencia (< 1e-9).
P2: estabilidade anti-explosao de Phi sob stress adversario (1000 passos).
P3: discriminacao da leitura simetrica Operador <-> Modelo (co_evolucao).

Estatuto: [DADO] = medido nesta execucao. Salva docs/results/rust_transcendent_kernel_p1_p2_p3_20261206.json.
"""
from __future__ import annotations

import json
import math
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

import omnimind_kernel_compute as kc

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs" / "results" / "rust_transcendent_kernel_p1_p2_p3_20261206.json"

Q19_P1, Q19_P2 = 17.0, 19.0
D15, D27, Q19 = 15, 27, 19


def _q19_matrix() -> np.ndarray:
    total_cols = D15 + D27
    m = np.zeros((Q19, total_cols), dtype=np.float64)
    for i in range(Q19):
        i_norm = i / Q19
        for j in range(total_cols):
            j_norm = j / total_cols
            m[i, j] = math.sin(2.0 * math.pi * (Q19_P1 * i_norm + Q19_P2 * j_norm))
    return m


W = _q19_matrix()


def project_q19_ref(d15, d27) -> np.ndarray:
    d = np.concatenate([np.asarray(d15, dtype=np.float64), np.asarray(d27, dtype=np.float64)])
    q = np.abs(W @ d)
    return q / (q.sum() + 1e-10)


def p1_parity() -> dict:
    rng = np.random.default_rng(42)
    max_err = 0.0
    for _ in range(100):
        d15 = rng.standard_normal(D15).tolist()
        d27 = rng.standard_normal(D27).tolist()
        r = np.asarray(kc.rust_project_q19(d15, d27), dtype=np.float64)
        ref = project_q19_ref(d15, d27)
        max_err = max(max_err, float(np.max(np.abs(r - ref))))
    return {"n_trials": 100, "max_abs_err": max_err, "pass": max_err < 1e-9}


def p2_bounded_phi() -> dict:
    rng = np.random.default_rng(7)
    violations = 0
    phi_min, phi_max = float("inf"), float("-inf")
    for _ in range(1000):
        phi_star = float(rng.choice([rng.uniform(0, 1e6), rng.uniform(0, 200)]))
        pr = float(rng.uniform(0, 50))
        chi = float(rng.uniform(0, 100))
        svd = float(rng.uniform(0, 1))
        cpu = float(rng.uniform(0, 2))
        mem = float(rng.uniform(0, 2))
        vram = float(rng.uniform(0, 2))
        temp = float(rng.uniform(-50, 200))
        out = kc.compute_transcendent_dodecatiad(phi_star, pr, chi, svd, cpu, mem, vram, temp)
        p = float(out["phi_coupled_nats"])
        if not math.isfinite(p) or p < 0.0 or p > 85.0:
            violations += 1
        phi_min = min(phi_min, p)
        phi_max = max(phi_max, p)
    return {
        "n_stress_trials": 1000,
        "violations": violations,
        "phi_min": round(phi_min, 5),
        "phi_max": round(phi_max, 5),
        "pass": violations == 0,
    }


def p3_symmetric() -> dict:
    from scipy.stats import mannwhitneyu

    rng = np.random.default_rng(11)
    aligned, divergent = [], []
    base = rng.standard_normal(D15)
    for _ in range(120):
        op = base + 0.05 * rng.standard_normal(D15)
        model_aligned = base + 0.05 * rng.standard_normal(D15)
        model_div = rng.standard_normal(D15)
        chassis = rng.standard_normal(D27)
        ca = float(kc.symmetric_operator_model_reading(op.tolist(), model_aligned.tolist(), chassis.tolist())["co_evolution_signal"])
        cd = float(kc.symmetric_operator_model_reading(op.tolist(), model_div.tolist(), chassis.tolist())["co_evolution_signal"])
        aligned.append(ca)
        divergent.append(cd)
    u, p = mannwhitneyu(aligned, divergent, alternative="greater")
    return {
        "aligned_co_evol_mean": round(float(np.mean(aligned)), 5),
        "divergent_co_evol_mean": round(float(np.mean(divergent)), 5),
        "mwu_u": float(u),
        "mwu_p": float(p),
        "pass": bool(p < 0.05 and np.mean(aligned) > np.mean(divergent)),
    }


def main() -> None:
    res = {
        "protocol": "Rust_TranscendentKernel_P1_P2_P3_20261206",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "P1_q19_numeric_parity": p1_parity(),
        "P2_bounded_phi_anti_explosion": p2_bounded_phi(),
        "P3_symmetric_reading_discrimination": p3_symmetric(),
    }
    OUT.write_text(json.dumps(res, indent=2))
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()