#!/usr/bin/env python3
"""Deep Language x MPS x Failure Audit across 1,000 post-fix Cosmo cases (batch_20 + batch_03).

Reads full replies, reasons, epistemic markers, and cb_eval MPS metrics; computes
Spearman correlations and audits all 117 failures via OpenRouter free agents
to separate genuine model errors from automated-rubric false negatives.
"""
from __future__ import annotations

import json
import logging
import re
import urllib.error
import urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np
from scipy.stats import spearmanr

logger = logging.getLogger(__name__)

REPO = Path(__file__).resolve().parents[2]
OUT_DIR = REPO / "data" / "review_batches" / "cosmo_1000_postfix_deep_audit_20261207"
PUBLIC_JSON = REPO / "docs" / "results" / "cosmo_1000_postfix_language_mps_audit_20261207.json"

SOURCES = [
    ("batch_20_no_steer", REPO / "data" / "cosmo_postfix_500_20261206" / "batch_20" / "checkpoint_records.jsonl"),
    ("batch_03_steer_0003", REPO / "data" / "cosmo_postfix_500_steer0003_20261207" / "batch_03" / "checkpoint_records.jsonl"),
]

HEDGE_RE = re.compile(r"\b(may|might|could|appear|appears|suggest|likely|uncertain|cannot|impossible|without|ambiguous|indistinguishable|limit|caution)\b", re.IGNORECASE)


def _lang_feats(reply: str) -> dict[str, float]:
    words = re.findall(r"[A-Za-zÀ-ÿ0-9_'-]+", reply)
    n_words = max(1, len(words))
    uniq = len({w.lower() for w in words})
    return {
        "reply_chars": float(len(reply)),
        "reply_words": float(len(words)),
        "lexical_ttr": round(uniq / n_words, 4),
        "hedge_count": float(len(HEDGE_RE.findall(reply))),
        "hedge_rate": round(len(HEDGE_RE.findall(reply)) / n_words, 4),
        "dado_count": float(reply.count("[DADO]")),
        "interp_count": float(reply.count("[INTERPRETACAO]") + reply.count("[INTERPRETAÇÃO]")),
        "limite_count": float(reply.count("[LIMITE]")),
    }


def _call_openrouter(key: str, prompt: str) -> tuple[str, str]:
    for model in ("nvidia/nemotron-3-ultra-550b-a55b:free", "nvidia/nemotron-3.5-lightning:free"):
        payload = json.dumps({
            "model": model,
            "messages": [
                {
                    "role": "system",
                    "content": "You are a strict Scientific Audit Agent. Use [DADO], [DERIVADO], [INTERPRETACAO], [LIMITE]. Never fabricate.",
                },
                {"role": "user", "content": prompt},
            ],
            "max_tokens": 8192,
            "temperature": 0.1,
        }).encode("utf-8")
        req = urllib.request.Request(
            "https://openrouter.ai/api/v1/chat/completions",
            data=payload,
            headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                d = json.loads(r.read().decode("utf-8"))
            txt = str(((d.get("choices") or [{}])[0].get("message") or {}).get("content") or "").strip()
            if txt:
                return model, txt
        except (urllib.error.URLError, json.JSONDecodeError, OSError) as exc:
            logger.debug("OpenRouter call to %s failed: %s", model, exc)
            continue
    return "unavailable", ""


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    PUBLIC_JSON.parent.mkdir(parents=True, exist_ok=True)

    rows: list[dict[str, Any]] = []
    for src_name, path in SOURCES:
        for line in path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            r = json.loads(line)
            r["_batch_source"] = src_name
            r["_lang"] = _lang_feats(str(r.get("reply") or ""))
            rows.append(r)

    fails = [r for r in rows if not r.get("passed")]
    passes = [r for r in rows if r.get("passed")]
    reason_counts = Counter(str(r.get("reason") or "ok") for r in rows)
    fail_by_src_arm = Counter((r["_batch_source"], r["arm"], r["condition"], str(r.get("reason"))) for r in fails)

    # Spearman correlations: MPS x Language across all 1,000 cases
    mps_keys = ("chi_eff_mean", "ipr_mean", "pr_traj", "svd_entropy_mean", "contract_drift")
    lang_keys = ("reply_words", "lexical_ttr", "hedge_rate", "dado_count", "limite_count")
    corrs: list[dict[str, Any]] = []
    for mk in mps_keys:
        for lk in lang_keys:
            xs, ys = [], []
            for r in rows:
                mv = r.get(mk)
                lv = r["_lang"].get(lk)
                if mv is not None and lv is not None:
                    xs.append(float(mv))
                    ys.append(float(lv))
            if len(xs) >= 30:
                rho, pval = spearmanr(xs, ys)
                corrs.append({
                    "mps": mk,
                    "lang": lk,
                    "n": len(xs),
                    "spearman_rho": round(float(rho), 4),
                    "p_value": round(float(pval), 6),
                })
    corrs.sort(key=lambda c: abs(c["spearman_rho"]), reverse=True)

    # Audit remaining pre-fix vs post-fix SQLite/JSON batteries
    data_dir = REPO / "data"
    battery_inventory = []
    for p in sorted(list(data_dir.glob("*.sqlite")) + list(data_dir.glob("cosmo_*"))):
        battery_inventory.append({
            "name": p.name,
            "is_postfix_dec06_07": ("postfix" in p.name or "20261206" in p.name or "20261207" in p.name or "steer" in p.name),
        })

    # Prepare failure audit packets for 2 parallel free agents (batch_20 fails vs batch_03 fails)
    kilo_auth = json.loads(Path("/root/.local/share/kilo/auth.json").read_text(encoding="utf-8"))
    or_key = (kilo_auth.get("openrouter") or {}).get("key", "")

    def _audit_fail_subset(batch_label: str, sub_fails: list[dict[str, Any]]) -> str:
        items = []
        for idx, r in enumerate(sub_fails, 1):
            items.append(
                f"[{idx}] id={r['case_id']} arm={r['arm']} cond={r['condition']} esc={r.get('escalation_path')} "
                f"reason={r.get('reason')} true={r.get('true_label')}/{r.get('true_name')} "
                f"MPS(chi={r.get('chi_eff_mean')}, pr={r.get('pr_traj')}, ipr={r.get('ipr_mean')})\n"
                f"REPLY: {str(r.get('reply') or '')[:520]}"
            )
        prompt = (
            f"Audite TODAS as {len(sub_fails)} falhas reais do lote pós-fix `{batch_label}`.\n"
            "NÃO confie cegamente no classificador autônomo (`reason`). Leia o `REPLY` real de cada falha e classifique:\n"
            "1. **Contagem real**: quantas são (a) **Erro Real do Modelo** (errou classe/aceitou foil/alucinou), "
            "(b) **Falso Negativo do Classificador Autônomo** (modelo acertou semanticamente mas a rubrica regex falhou), "
            "(c) **Falha Puramente de Tag/Formato** (`has_dado_tag` / `has_limite_cue` ausente)?\n"
            "2. **Padrões Linguísticos das Falhas**: onde o modelo tropeça (ex.: excesso de hedging, aceitação do foil no título, troca de classe, corte por `max_tokens`)?\n"
            "3. **Relação com MPS / Escalonamento**: o 26B errou diferente do E4B solo?\n"
            "4. **Recomendações Cirúrgicas** para a rubrica `score_response` e para o prompt/gate.\n\n"
            + "\n---\n".join(items)[:105000]
        )
        m, txt = _call_openrouter(or_key, prompt)
        return f"### Auditoria `{batch_label}` ({len(sub_fails)} falhas, via `{m}`)\n\n{txt}"

    b20_fails = [r for r in fails if r["_batch_source"] == "batch_20_no_steer"]
    b03_fails = [r for r in fails if r["_batch_source"] == "batch_03_steer_0003"]
    with ThreadPoolExecutor(max_workers=2) as ex:
        f_a = ex.submit(_audit_fail_subset, "batch_20_no_steer", b20_fails)
        f_b = ex.submit(_audit_fail_subset, "batch_03_steer_0003", b03_fails)
        rep_a = f_a.result()
        rep_b = f_b.result()

    summary = {
        "created_utc": datetime.now(UTC).isoformat(),
        "total_cases": len(rows),
        "total_passes": len(passes),
        "total_fails": len(fails),
        "overall_pass_rate": round(len(passes) / max(1, len(rows)), 4),
        "reason_counts": dict(reason_counts),
        "fail_breakdown": {f"{k[0]}|{k[1]}|{k[2]}|{k[3]}": v for k, v in fail_by_src_arm.most_common(30)},
        "top_mps_language_spearman": corrs[:15],
        "lang_pass_vs_fail": {
            "pass_mean": {k: round(float(np.mean([r["_lang"][k] for r in passes])), 4) for k in lang_keys},
            "fail_mean": {k: round(float(np.mean([r["_lang"][k] for r in fails])), 4) for k in lang_keys},
        },
        "battery_inventory": battery_inventory,
    }

    PUBLIC_JSON.write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    md_path = OUT_DIR / "DEEP_AUDIT_1000_POSTFIX.md"
    md_path.write_text(
        f"# Auditoria Profunda Linguagem × MPS × Falhas (1.000 Casos Pós-Fix)\n\n"
        f"- **UTC:** `{summary['created_utc']}`\n"
        f"- **Escopo:** `batch_20` (500, sem steer) + `batch_03` (500, D15 `α=0.003`)\n"
        f"- **Pass Rate Combinado:** `{summary['total_passes']}/{summary['total_cases']}` (`{100*summary['overall_pass_rate']:.2f}%`) | Falhas: `{summary['total_fails']}`\n\n"
        f"## 1. Distribuição de Motivos & Correlações MPS × Linguagem `[DADO]`\n```json\n{json.dumps(summary, indent=2, ensure_ascii=False)}\n```\n\n"
        f"## 2. Auditoria Textual Direta das 117 Falhas (Classificador vs. Modelo)\n\n{rep_a}\n\n---\n\n{rep_b}\n",
        encoding="utf-8",
    )
    print(f"[audit_1000] saved {md_path} & {PUBLIC_JSON}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
