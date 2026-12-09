#!/usr/bin/env python3
"""Gera auditorias KILO reais por batch Erika (3a-O ativo) a partir dos
results.json locais e (opcionalmente) faz upload ao HF private-cold.

Estatuto epistêmico: todos os numeros sao [DADO] extraidos do proprio
results.json/checkpoint_records.jsonl. Nao fabrica dados.

Uso:
  PYTHONPATH=src .venv/bin/python scripts/gen_erika_batch_audits.py --dry-run
  PYTHONPATH=src .venv/bin/python scripts/gen_erika_batch_audits.py --upload
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

from huggingface_hub import HfApi

REPO_ID = "fabricioslv/omnimind-private-cold"
REPO_TYPE = "dataset"
ROOT = Path(__file__).resolve().parents[1]
ERIKA = ROOT / "data" / "cosmo_queue_erika"
OUT_DIR = ROOT / "docs" / "results"

# batches que ja possuem auditoria no HF (nao recriar)
ALREADY = {4, 9, 10, 11}

# mapeamento batch -> diretorio HF que contem results.json
HF_DIR = {
    1: "batch_01", 2: "batch_02", 3: "batch_03", 4: "batch_04",
    5: "batch_05_full500_active_gate", 6: "batch_06_full500_active_gate",
    7: "batch_07_full500_active_gate", 8: "batch_08_full500_active_gate",
    9: "batch_09_full500_active_gate", 10: "batch_10_full500_active_gate",
    11: "batch_11_full500_active_gate", 12: "batch_12_full500_active_gate",
    13: "batch_13", 14: "batch_14", 15: "batch_15", 16: "batch_16",
    17: "batch_17", 18: "batch_18", 19: "batch_19", 20: "batch_20",
}

NUMERIC_KEYS = [
    "chi_eff_mean", "ipr_mean", "pr_traj", "contract_drift",
    "svd_entropy_mean", "motor_velocity_mean", "motor_cosine_drift",
    "unique_ratio",
]


def results_path(b: int) -> Path:
    p = ERIKA / f"batch_{b:02d}_full500_active_gate" / f"batch_{b:02d}" / "results.json"
    if p.exists():
        return p
    p2 = ERIKA / f"batch_{b:02d}" / "results.json"
    if p2.exists():
        return p2
    raise FileNotFoundError(f"results.json do batch {b:02d} nao encontrado")


def pct(n: int, d: int) -> str:
    return f"{(100.0 * n / d):.2f}%" if d else "n/a"


def analyze(b: int) -> dict:
    rp = results_path(b)
    with open(rp) as fh:
        d = json.load(fh)
    recs = d["records"]
    n = len(recs)
    passed = sum(1 for r in recs if r.get("passed"))
    by_arm = {}
    for r in recs:
        a = r.get("arm", "?")
        by_arm.setdefault(a, [0, 0])
        by_arm[a][1] += 1
        by_arm[a][0] += 1 if r.get("passed") else 0
    by_cond = {}
    for r in recs:
        c = r.get("condition", "?")
        by_cond.setdefault(c, [0, 0])
        by_cond[c][1] += 1
        by_cond[c][0] += 1 if r.get("passed") else 0
    # gate selectivity
    vetoed = sum(1 for r in recs if r.get("gate_vetoed_initial"))
    esc = {}
    for r in recs:
        ep = r.get("escalation_path")
        if ep:
            key = ",".join(map(str, ep)) if isinstance(ep, list) else str(ep)
            esc[key] = esc.get(key, 0) + 1
    # rescue accuracy: escalated && passed
    escalated = [r for r in recs if r.get("gate_vetoed_initial")]
    rescue_pass = sum(1 for r in escalated if r.get("passed"))
    # mps / degenerate
    mps_anom = sum(1 for r in recs if r.get("mps_anomaly"))
    degen = sum(1 for r in recs if r.get("degenerate_flag"))
    # NULL/NaN/Inf scan
    bad = 0
    for r in recs:
        for k in NUMERIC_KEYS:
            v = r.get(k)
            if v is None:
                continue
            if isinstance(v, float) and (math.isnan(v) or math.isinf(v)):
                bad += 1
    # foil pr_traj MWU (nested: condition -> metric -> stats)
    foil = d.get("mann_whitney_foil_by_condition") or {}
    foil_rows = []
    for cond, metrics in foil.items():
        st = (metrics or {}).get("pr_traj") or {}
        if st:
            foil_rows.append((cond, st.get("n_passed"), st.get("n_failed"),
                              st.get("u_stat"), st.get("p_value"),
                              st.get("significant_fdr_05")))
    foil_overall = (d.get("mann_whitney_foil_u") or {}).get("pr_traj")
    return {
        "batch": b, "path": str(rp.relative_to(ROOT)), "model": d.get("model"),
        "rubric_sha256": (d.get("rubric_sha256") or "")[:16],
        "n": n, "passed": passed, "by_arm": by_arm, "by_cond": by_cond,
        "vetoed": vetoed, "escalated_n": len(escalated),
        "rescue_pass": rescue_pass, "esc": esc,
        "mps_anom": mps_anom, "degen": degen, "bad_numeric": bad,
        "foil_rows": foil_rows, "foil_overall": foil_overall, "total_cases": d.get("total_cases"),
    }


def render(a: dict) -> str:
    b = a["batch"]
    lines = []
    lines.append(f"# KILO Auditoria — Erika 3a-O Ativo — batch_{b:02d}")
    lines.append("")
    lines.append("- **Data (UTC)**: 2026-12-06")
    lines.append("- **Modo**: read-only sobre o `results.json` real do batch (nenhum dado fabricado).")
    lines.append("- **Fonte**: `" + a["path"] + "`")
    lines.append("- **Estatuto**: [DADO] = extraido do artefato; [DERIVADO] = calculado; [LIMITE] = restricao.")
    lines.append("")
    lines.append("## 1. Identidade do batch [DADO]")
    lines.append("")
    lines.append("| Campo | Valor |")
    lines.append("|---|---|")
    lines.append(f"| model | `{a['model']}` |")
    lines.append(f"| total_cases (declarado) | {a['total_cases']} |")
    lines.append(f"| registros lidos | {a['n']} |")
    lines.append(f"| rubric_sha256 (16) | `{a['rubric_sha256']}` |")
    lines.append("")
    lines.append("## 2. Acuracia global [DADO]/[DERIVADO]")
    lines.append("")
    lines.append(f"- **Pass**: {a['passed']} / {a['n']} = **{pct(a['passed'], a['n'])}**")
    lines.append("")
    lines.append("### Por arm")
    lines.append("")
    lines.append("| arm | pass | n | taxa |")
    lines.append("|---|---:|---:|---:|")
    for arm, (p, nn) in sorted(a["by_arm"].items()):
        lines.append(f"| {arm} | {p} | {nn} | {pct(p, nn)} |")
    lines.append("")
    lines.append("### Por condition (baseline vs cognitive_gate) [DADO]")
    lines.append("")
    lines.append("| condition | pass | n | taxa |")
    lines.append("|---|---:|---:|---:|")
    for c, (p, nn) in sorted(a["by_cond"].items()):
        lines.append(f"| {c} | {p} | {nn} | {pct(p, nn)} |")
    lines.append("")
    lines.append("## 3. Seletividade do gate [DADO]")
    lines.append("")
    lines.append(f"- `gate_vetoed_initial` (escalados): **{a['vetoed']}** ({pct(a['vetoed'], a['n'])})")
    lines.append(f"- Resgate entre escalados: {a['rescue_pass']} / {a['escalated_n']} = **{pct(a['rescue_pass'], a['escalated_n'])}**")
    if a["esc"]:
        lines.append("")
        lines.append("| escalation_path | n |")
        lines.append("|---|---:|")
        for k, v in sorted(a["esc"].items(), key=lambda kv: -kv[1]):
            lines.append(f"| {k} | {v} |")
    lines.append("")
    lines.append("## 4. Integridade de dados [DADO]")
    lines.append("")
    lines.append(f"- Registros com `mps_anomaly`: {a['mps_anom']}")
    lines.append(f"- Registros com `degenerate_flag`: {a['degen']}")
    lines.append(f"- Ocorrencias de NaN/Inf em campos numericos-chave: **{a['bad_numeric']}**")
    lines.append("")
    if a["foil_rows"] or a["foil_overall"]:
        lines.append("## 5. Trajetoria (foil, pr_traj) [DADO]")
        lines.append("")
        if a["foil_rows"]:
            lines.append("| condition | n_pass | n_fail | U | p | sig_fdr |")
            lines.append("|---|---:|---:|---:|---:|---|")
            for cond, np_, nf, u, p, sig in a["foil_rows"]:
                lines.append(f"| {cond} | {np_} | {nf} | {u} | {p} | {sig} |")
            lines.append("")
        if a["foil_overall"]:
            fo = a["foil_overall"]
            lines.append(f"- pr_traj global: n_pass={fo.get('n_passed')} n_fail={fo.get('n_failed')} "
                         f"U={fo.get('u_stat')} p={fo.get('p_value')} sig_fdr={fo.get('significant_fdr_05')}")
            lines.append("")
    verdict = "PASS" if (a["bad_numeric"] == 0 and a["n"] == a["total_cases"]) else "WARN"
    lines.append(f"## 6. Veredito: **{verdict}**")
    lines.append("")
    lines.append(f"[LIMITE] Auditoria por contagem/agregacao; nao reexecuta inferencia. n={a['n']}.")
    lines.append("")
    return "\n".join(lines)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--upload", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--only", type=str, default=None, help="lista de batches, ex 1,2,3")
    args = ap.parse_args()

    batches = [int(x) for x in args.only.split(",")] if args.only else list(range(1, 21))
    api = HfApi()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    generated = []
    for b in batches:
        if b in ALREADY:
            print(f"batch_{b:02d}: ja possui auditoria (skip)")
            continue
        a = analyze(b)
        md = render(a)
        local = OUT_DIR / f"KILO_ERIKA_BATCH{b:02d}_AUDIT.md"
        local.write_text(md)
        generated.append((b, a["n"], a["passed"], local))
        print(f"batch_{b:02d}: n={a['n']} pass={a['passed']} -> {local.name}")
        if args.upload:
            hf_path = f"cosmophysics/erika_phase/{HF_DIR[b]}/KILO_AUDIT_BATCH{b:02d}.md"
            api.upload_file(path_or_fileobj=str(local), path_in_repo=hf_path,
                            repo_id=REPO_ID, repo_type=REPO_TYPE)
            print(f"   uploaded -> {hf_path}")
    print(f"\nGeradas {len(generated)} auditorias." + (" (upload OK)" if args.upload else " (dry-run, sem upload)"))


if __name__ == "__main__":
    main()