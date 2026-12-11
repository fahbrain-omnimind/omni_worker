#!/usr/bin/env python3
"""Auditoria multimodal das páginas IO, figuras, commits e issues pelo Gemma 26B (:8098).

pt-BR:
1. Captura snapshot neural/MPS/motor pré-auditoria em :8098.
2. Analisa visualmente as figuras PNG em docs/figures/ via mmproj (image_url base64).
3. Analisa em chunks as páginas IO (docs/index.html, docs/dashboard.html,
   docs/studies/resonant_brain_charts.html, soul/static/index.html,
   soul/static/superapp.html, docs/data/dashboard/latest.json) cruzando com
   git log e issues recentes.
4. Salva relatório/telemetria/conferência em `data/runtime/reviews/`
   (local/ignorado; nunca publicado).
5. Dispara conferência cruzada com devin (free) / kilo (:free) em
   `data/runtime/reviews/GEMMA_IO_AUDIT_CROSSCHECK_2026-12-06.md`.
"""

from __future__ import annotations

import base64
import json
import subprocess
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import httpx

REPO = Path(__file__).resolve().parents[1]
RUNTIME = REPO / "data" / "runtime"
REVIEWS = RUNTIME / "reviews"
BASE_URL = "http://127.0.0.1:8098"
REPORT_PATH = REVIEWS / "GEMMA_IO_AUDIT_2026-12-06.md"
TELEMETRY_PATH = REVIEWS / "GEMMA_IO_AUDIT_TELEMETRY.json"
CROSSCHECK_PATH = REVIEWS / "GEMMA_IO_AUDIT_CROSSCHECK_2026-12-06.md"

IO_FILES = [
    "docs/index.html",
    "docs/dashboard.html",
    "docs/studies/resonant_brain_charts.html",
    "docs/data/dashboard/latest.json",
    "src/omni_coworker/soul/static/index.html",
    "src/omni_coworker/soul/static/superapp.html",
]

CHUNK_CHARS = 9000


def _utcnow() -> str:
    return datetime.now(UTC).isoformat()


def _snapshot_telemetry() -> dict[str, Any]:
    snap: dict[str, Any] = {"utc": _utcnow()}
    with httpx.Client(timeout=15.0) as client:
        for key, ep in (("health", "/health"), ("affect", "/erika/affect"), ("motor", "/erika/motor")):
            try:
                r = client.get(f"{BASE_URL}{ep}")
                snap[key] = r.json() if r.status_code == 200 else {"http_status": r.status_code}
            except (httpx.HTTPError, httpx.TimeoutException, json.JSONDecodeError, ValueError) as exc:
                snap[key] = {"error": str(exc)}
    npz_dir = REPO / "data/monitor/activation_vectors"
    snap["npz_count"] = len(list(npz_dir.glob("*.npz"))) if npz_dir.is_dir() else 0
    return snap


def _ask_gemma(messages: list[dict[str, Any]], max_tokens: int = 900, task: str = "io_audit") -> str:
    payload = {
        "messages": messages,
        "max_tokens": max_tokens,
        "temperature": 0.2,
        "mode": "gemma_io_audit",
        "task": task,
    }
    with httpx.Client(timeout=240.0) as client:
        r = client.post(f"{BASE_URL}/v1/chat/completions", json=payload)
        r.raise_for_status()
        data = r.json()
        return (((data.get("choices") or [{}])[0].get("message") or {}).get("content") or "").strip()


def _git_context() -> str:
    commits = subprocess.run(
        ["git", "log", "-n", "25", "--oneline"],
        cwd=str(REPO), capture_output=True, text=True, check=False,
    ).stdout.strip()
    issues = (
        "Issues GH #10..#17 / GL !#1..#8 (2026-12-05..06):\n"
        "- #10..#16 fechadas: estudos C-1/C-2/C-3, homeostasis/swap_scheduler cooldown, "
        "cobertura 494/494 + 771 corpus, plasticity_resource/adapters VRAM+thermal, "
        "state_guard sqlite3.backup, bion rate-limit, TrustSystem/integration_loop/_CLIENTS locks, "
        "erika_gguf_server VRAM total, supervisor descoberta dinâmica + skills.\n"
        "- #17 fechada após implementar: attention_entropy_mean em /erika/affect, "
        "modulação DETC executor<->analyst (attractor_score>0.35 / s_meta<0.02), "
        "canal vagus_gpu_throttle separado, e merge de /erika/activations vivos em body_vector."
    )
    return f"=== ÚLTIMOS 25 COMMITS ===\n{commits}\n\n=== {issues}"


def _audit_figures() -> list[str]:
    sections: list[str] = []
    figs = sorted((REPO / "docs/figures").glob("*.png"))
    for fig in figs:
        b64 = base64.b64encode(fig.read_bytes()).decode("ascii")
        prompt = (
            f"Analise esta figura do repositório `omni_worker`: `{fig.relative_to(REPO)}`.\n"
            "Entregue em português (máx 20 linhas):\n"
            "1. **O que o desenho/gráfico mostra** (`[DADO]` visual: eixos, curvas, clusters, rótulos).\n"
            "2. **Associação técnica no `omni_worker`** (quais módulos/tópicos de bus ela representa).\n"
            "3. **O que melhorar ou corrigir** na figura/legenda para refletir o estado atual."
        )
        try:
            ans = _ask_gemma(
                [
                    {"role": "system", "content": "Você é o analista multimodal Gemma 26B auditando sua própria página IO."},
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": prompt},
                            {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{b64}"}},
                        ],
                    },
                ],
                max_tokens=700,
                task="vision_audit",
            )
        except (httpx.HTTPError, httpx.TimeoutException, json.JSONDecodeError, ValueError) as exc:
            ans = f"Erro ao analisar imagem: {exc}"
        sections.append(f"### Figura `{fig.relative_to(REPO)}`\n\n{ans}\n")
        print(f"[vision] {fig.name} ok", flush=True)
    return sections


def _audit_io_pages(ctx: str) -> list[str]:
    sections: list[str] = []
    for rel in IO_FILES:
        p = REPO / rel
        if not p.is_file():
            continue
        raw = p.read_text(encoding="utf-8", errors="replace")
        # Sample up to 2 chunks (head + tail if large) to stay within ctx 8192
        if len(raw) <= CHUNK_CHARS:
            chunks = [(1, raw)]
        else:
            chunks = [
                (1, raw[:CHUNK_CHARS]),
                (2, raw[-CHUNK_CHARS:]),
            ]
        for idx, chunk in chunks:
            prompt = (
                f"Você está auditando sua própria página/interface IO `{rel}` (parte {idx}/{len(chunks)}).\n"
                "Compare o código/conteúdo abaixo com os últimos commits e integrações recentes:\n\n"
                f"{ctx}\n\n"
                "Entregue em português (máx 25 linhas):\n"
                "1. **O que modificar/corrigir** (dados antigos, contratos de API ou labels desatualizados).\n"
                "2. **O que melhorar** (novos sinais já disponíveis: `attention_entropy_mean`, `vagus_gpu_throttle`, `per_model_mps` vivo, `discovered` do supervisor, DETC `[regime:verify]`).\n"
                "3. **Desenhos/integrações associadas**.\n\n"
                f"=== CONTEÚDO `{rel}` (parte {idx}) ===\n{chunk}"
            )
            try:
                ans = _ask_gemma(
                    [
                        {"role": "system", "content": "Você é o Gemma 26B auditando suas próprias páginas IO e integrações."},
                        {"role": "user", "content": prompt},
                    ],
                    max_tokens=800,
                    task="io_page_audit",
                )
            except (httpx.HTTPError, httpx.TimeoutException, json.JSONDecodeError, ValueError) as exc:
                ans = f"Erro ao analisar `{rel}` parte {idx}: {exc}"
            sections.append(f"### `{rel}` (parte {idx}/{len(chunks)})\n\n{ans}\n")
            print(f"[io] {rel} part {idx}/{len(chunks)} ok", flush=True)
    return sections


def _crosscheck_with_agent() -> None:
    prompt = (
        "CONFERÊNCIA CRUZADA READ-ONLY: Leia `data/runtime/reviews/GEMMA_IO_AUDIT_2026-12-06.md` "
        "e confira as recomendações do Gemma contra os arquivos reais (`docs/index.html`, "
        "`docs/dashboard.html`, `src/omni_coworker/soul/static/index.html`, "
        "`src/omni_coworker/soul/static/superapp.html`).\n"
        "Entregue em português (máx 80 linhas): "
        "(1) Recomendações do Gemma CONFIRMADAS como reais/prioritárias com linha/arquivo; "
        "(2) Eventuais falsos positivos ou alucinações do Gemma; "
        "(3) Top 5 mudanças concretas ordenadas por impacto para aplicar nas páginas IO."
    )
    for runner, cmd in (
        ("devin", ["devin", "--permission-mode", "dangerous", "--model", "swe-2-flash-high", "-p", prompt]),
        ("kilo", ["kilo", "run", "--auto", "-m", "openrouter/nvidia/nemotron-3.5-lightning:free", prompt]),
    ):
        try:
            r = subprocess.run(cmd, cwd=str(REPO), capture_output=True, text=True, timeout=900, check=False)
            txt = ((r.stdout or "") + (r.stderr or "")).strip()
            if len(txt) >= 300:
                CROSSCHECK_PATH.write_text(
                    f"# Conferência Cruzada — Auditoria IO do Gemma (`{runner}`)\n\n"
                    f"- **utc:** `{_utcnow()}`\n\n{txt}\n",
                    encoding="utf-8",
                )
                print(f"[crosscheck] {runner} ok", flush=True)
                return
        except (subprocess.SubprocessError, OSError) as exc:
            print(f"[crosscheck] {runner} failed: {exc}", flush=True)


def main() -> int:
    pre = _snapshot_telemetry()
    ctx = _git_context()
    fig_sections = _audit_figures()
    io_sections = _audit_io_pages(ctx)
    post = _snapshot_telemetry()

    with httpx.Client(timeout=15.0) as client:
        acts = client.get(f"{BASE_URL}/erika/activations", params={"limit": 32}).json()

    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text(
        "# Auditoria Multimodal IO — Gemma 26B (`:8098`)\n\n"
        f"- **início:** `{pre['utc']}` | **fim:** `{post['utc']}`\n"
        f"- **figuras analisadas:** `{len(fig_sections)}` | **seções IO analisadas:** `{len(io_sections)}`\n\n"
        "## 1. Análise Visual das Figuras (`docs/figures/*.png`)\n\n"
        + "\n".join(fig_sections)
        + "\n## 2. Auditoria das Páginas IO & Dados\n\n"
        + "\n".join(io_sections),
        encoding="utf-8",
    )
    TELEMETRY_PATH.write_text(
        json.dumps({"pre": pre, "post": post, "recent_activations": acts}, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    print(f"[done] saved {REPORT_PATH.name} and {TELEMETRY_PATH.name}", flush=True)
    _crosscheck_with_agent()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
