#!/usr/bin/env python3
"""Loop de cobertura de revisão — VM efêmera (~24h).

EN: Coverage-driven review loop. Each step picks the next unreviewed
batch (code groups by priority, then corpus txt batches), dispatches a
free-model agent (kilo run --auto), persists the full batch output under
`data/review_batches/`, appends a compact section to the ledger in
`data/runtime/`, updates the coverage tracker and commits+pushes (GitHub+GitLab) so progress
survives VM death. When coverage hits 100% (or the deadline hits), it
writes the final report and exits.

pt-BR: loop de revisão por cobertura. Cada passo pega o próximo lote
pendente (grupos de código por prioridade; depois lotes do corpus txt),
despacha um agente free (kilo run --auto), persiste a saída completa em
data/review_batches/, anexa seção compacta no ledger em data/runtime/, atualiza o
tracker de cobertura e commita+pushe — o progresso sobrevive à morte da
VM. Cobertura 100% (ou deadline) → relatório final e encerramento.
"""

from __future__ import annotations

import fcntl
import json
import os
import subprocess
import sys
import time
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
RUNTIME = REPO / "data" / "runtime"
TRACKER = RUNTIME / "review_coverage.json"
LOCK_FILE = RUNTIME / ".coverage.lock"
BATCH_DIR = REPO / "data/review_batches"  # interno: entra no backup Drive horário
TURN = RUNTIME / "TURN_REVIEW_2026-12-06.md"
ACERVO = RUNTIME / "ACERVO_SYNTHESIS_2026-12-06.md"
KILO_FREE_POOL = [
    "openrouter/nvidia/nemotron-3-ultra-550b-a55b:free",
    "openrouter/nvidia/nemotron-3.5-lightning:free",
    "openrouter/particle-ai/particle-1:free",
    "openrouter/baidu/ernie-5.5-flash-preview:free",
    "openrouter/google/gemma-4-31b-it:free",
    "openrouter/google/gemma-4-26b-a4b-it:free",
]
CHEAP_1M_FALLBACK = [
    "openrouter/z-ai/glm-5.2",
    "openrouter/deepseek/deepseek-v4.1-flash-1017",
]
DEVIN_MODEL = os.getenv("REVIEW_DEVIN_MODEL", "swe-2-flash-high")
MODEL = os.getenv("REVIEW_MODEL", KILO_FREE_POOL[0])
CODE_BATCH = int(os.getenv("REVIEW_CODE_BATCH", "24"))
CORPUS_BATCH = int(os.getenv("REVIEW_CORPUS_BATCH", "80"))
DEADLINE = os.getenv("REVIEW_DEADLINE_UTC", "2026-12-06T22:30:00+00:00")

PRIORITY = [
    "kernel_hooks", "kernel_daemon", "soul", "agency", "orchestration",
    "server", "store", "integration_loop", "cosmophysics", "brain",
    "psychoanalysis", "psychology", "safety", "agents", "activation_beta",
    "soma", "shared_workspace", "memory", "metacognition", "narrative",
    "security", "audit",
]


def _utcnow() -> str:
    return datetime.now(UTC).isoformat()


def _collect_files() -> tuple[list[str], list[str]]:
    code: list[str] = []
    pkg = REPO / "src/omni_coworker"
    code += [str(p.relative_to(REPO)) for p in sorted(pkg.glob("*.py"))]
    for name in PRIORITY:
        d = pkg / name
        if d.is_dir():
            code += [str(p.relative_to(REPO)) for p in sorted(d.rglob("*.py"))
                     if "__pycache__" not in p.parts]
    code += [str(p.relative_to(REPO)) for p in sorted((REPO / "scripts").glob("*.py"))]
    code += [str(p.relative_to(REPO)) for p in sorted((REPO / "scripts").glob("*.sh"))]
    code += [str(p.relative_to(REPO)) for p in sorted((REPO / "tests").glob("*.py"))]
    docs = [str(p.relative_to(REPO)) for p in sorted((REPO / "docs").rglob("*.md"))
            if "reviews/" not in p.parts and "datasets/" not in p.parts
            and p.stat().st_size < 300_000]
    corpus = [str(p.relative_to(REPO)) for p in
              sorted((REPO / "data/study_datasets").rglob("*")) if False]
    txt_root = Path("/content/neuro_system_engineering_mathematics/txt")
    corpus = [str(p) for p in sorted(txt_root.glob("*/*.pdf.txt"))]
    for extra in ("/content/livro_vfinal.md",
                  "/content/Admissibilidade_Registrada_e_Governanca_Borromeana_v2.0.md",
                  "/content/neuron_2018_corpus.jsonl"):
        if Path(extra).is_file():
            corpus.append(extra)
    return code + docs, corpus


def _plan() -> dict:
    code, corpus = _collect_files()
    tracker = {
        "version": 1,
        "updated_utc": _utcnow(),
        "code": {p: {"status": "pending"} for p in code},
        "corpus": {p: {"status": "pending"} for p in corpus},
        "batches": [],
    }
    # já despachados no turno (agentes one-off em execução)
    for p in ("/content/livro_vfinal.md",
              "/content/Admissibilidade_Registrada_e_Governanca_Borromeana_v2.0.md",
              "/content/neuron_2018_corpus.jsonl"):
        if p in tracker["corpus"]:
            tracker["corpus"][p] = {"status": "in_flight", "by": "turn-agents"}
    TRACKER.parent.mkdir(parents=True, exist_ok=True)
    TRACKER.write_text(json.dumps(tracker, indent=1, ensure_ascii=False),
                       encoding="utf-8")
    return tracker


@contextmanager
def _coverage_lock():
    LOCK_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(LOCK_FILE, "w", encoding="utf-8") as lf:
        fcntl.flock(lf, fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(lf, fcntl.LOCK_UN)


def _load() -> dict:
    with _coverage_lock():
        if not TRACKER.is_file():
            return _plan()
        return json.loads(TRACKER.read_text(encoding="utf-8"))


def _save(tracker: dict) -> None:
    with _coverage_lock():
        tracker["updated_utc"] = _utcnow()
        TRACKER.write_text(json.dumps(tracker, indent=1, ensure_ascii=False),
                           encoding="utf-8")


def _next_batch(tracker: dict) -> tuple[str, str, list[str]] | None:
    pend_code = [p for p, v in tracker["code"].items()
                 if v["status"] == "pending"]
    pend_corpus = [p for p, v in tracker["corpus"].items()
                   if v["status"] == "pending"]
    if pend_code:
        by_group: dict[str, list[str]] = {}
        for p in pend_code:
            parts = Path(p).parts
            group = parts[2] if len(parts) > 3 and parts[0] == "src" else (
                parts[0] if parts[0] in ("scripts", "tests", "docs") else "core")
            by_group.setdefault(group, []).append(p)
        ordered = [g for g in PRIORITY if g in by_group] + [
            g for g in by_group if g not in PRIORITY]
        g = ordered[0]
        kind = "docs" if g == "docs" else "code"
        return g, kind, by_group[g][:CODE_BATCH]
    if pend_corpus:
        return "corpus", "corpus", pend_corpus[:CORPUS_BATCH]
    return None


def _prompt(group: str, kind: str, files: list[str]) -> str:
    if kind == "corpus":
        return (
            "REVISÃO DE LOTE DO CORPUS (READ-ONLY) — NÃO modifique arquivos; "
            "relatório markdown na resposta final.\n"
            "Lote com %d arquivos .pdf.txt abaixo. Método: use audit.csv/"
            "grep para ranquear por relevância (affect|emotion|stress|"
            "homeostat|oxytocin|psycho|monte|aleatory|dodeca), LEIA os 8 mais "
            "relevantes (abstract+conclusão) e entregue: mapa temático do "
            "lote (grupos+contagens), 10 achados com caminho, cruzamento com "
            "o runtime (affect 28D, host_state, vagus, metaestabilidade, "
            "desire/refusal) e 1 proposta de dataset/módulo p/ treino.\n"
            "Máx 120 linhas. [DADO]/[INTERPRETAÇÃO]/NÃO LOCALIZADO.\n\n"
            "ARQUIVOS DO LOTE:\n" + "\n".join(files)) % len(files)
    return (
        "REVISÃO DE CÓDIGO READ-ONLY no repo /content/omni_worker — NÃO "
        "modifique arquivos; relatório markdown na resposta final.\n"
        f"Grupo `{group}` — revise CADA arquivo listado (%d):\n"
        "Para cada arquivo: (a) bugs/riscos P0/P1/P2 com linha; "
        "(b) gap de sensor/bus (dado coletado e não consumido, ou tópico "
        "sem consumidor); (c) 1 melhoria concreta; (d) cruzamento com o "
        "acervo teórico quando aplicável (cite /content/livro_vfinal.md ou "
        "neuro_system_engineering_mathematics/txt). Se o arquivo for grande, "
        "leia docstrings+cabeçalho+fim. Máx 8 linhas por arquivo; comece com "
        "um resumo do grupo em 5 linhas. [DADO]/[INTERPRETAÇÃO]/NÃO "
        "LOCALIZADO.\n\nARQUIVOS:\n" + "\n".join(files)) % len(files)


def _is_valid_output(txt: str) -> bool:
    bad = ("todos os modelos free falharam" in txt
           or txt.startswith("NÃO DISPONÍVEL") or len(txt.strip()) < 400)
    return not bad


def _candidate_backends(batch_num: int) -> list[tuple[str, str]]:
    """Build ordered (runner, model) rotation for this batch."""
    kilo_idx = batch_num % len(KILO_FREE_POOL)
    rotated_kilo = KILO_FREE_POOL[kilo_idx:] + KILO_FREE_POOL[:kilo_idx]
    devin_entry = ("devin", DEVIN_MODEL)
    kilo_entries = [("kilo", m) for m in rotated_kilo]
    fallback_entries = [("kilo", m) for m in CHEAP_1M_FALLBACK]
    # Alternate primary between devin-free and kilo-free on even/odd batches
    if batch_num % 2 == 0:
        return [devin_entry] + kilo_entries + fallback_entries
    return [kilo_entries[0], devin_entry] + kilo_entries[1:] + fallback_entries


def _run_agent(prompt: str, out_path: Path, batch_num: int = 1,
               timeout: int = 1800) -> str | None:
    """Try rotated backends until one succeeds; return label or None."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    for runner, model in _candidate_backends(batch_num):
        cmd = (["devin", "--permission-mode", "dangerous",
                "--model", model, "-p", prompt]
               if runner == "devin"
               else ["kilo", "run", "--auto", "-m", model, prompt])
        try:
            r = subprocess.run(
                cmd, capture_output=True, text=True, timeout=timeout,
                check=False, cwd=str(REPO))
            out_path.write_text((r.stdout or "") + (r.stderr or ""),
                                encoding="utf-8")
        except (subprocess.TimeoutExpired, FileNotFoundError) as exc:
            out_path.write_text(f"NÃO DISPONÍVEL: {runner}/{model}: {exc}\n",
                                encoding="utf-8")
            continue
        txt = out_path.read_text(encoding="utf-8", errors="replace")
        if _is_valid_output(txt):
            return f"{runner}:{model}"
    return None


def _append_ledger(kind: str, n: int, group: str, batch_path: Path,
                   files: list[str]) -> None:
    ledger = TURN if kind != "corpus" else ACERVO
    txt = batch_path.read_text(encoding="utf-8", errors="replace")
    compact = "\n".join(txt.splitlines()[:30])
    head = (f"\n\n## Batch {n} — {group} ({len(files)} arquivos)\n"
            f"**[DADO]** síntese do lote; bruto em `data/review_batches/` "
            f"(backup Drive horário)\n\n"
            + compact + "\n")
    with open(ledger, "a", encoding="utf-8") as f:
        f.write(head)


def _git_commit_push(message: str) -> None:
    try:
        # Saídas de runtime ficam em data/runtime (ignorado); nunca comitadas.
        subprocess.run(["git", "add", "data/runtime"], cwd=str(REPO),
                       capture_output=True, timeout=60, check=False)
        staged = subprocess.run(
            ["git", "diff", "--cached", "--name-only"],
            cwd=str(REPO), capture_output=True, text=True, timeout=60, check=False,
        ).stdout.strip()
        if not staged:
            return
        subprocess.run(["git", "commit", "-m", message], cwd=str(REPO),
                       capture_output=True, timeout=60, check=False)
        subprocess.run(["git", "push", "origin", "master"], cwd=str(REPO),
                       capture_output=True, timeout=120, check=False)
        subprocess.run(["git", "push", "gitlab", "master"], cwd=str(REPO),
                       capture_output=True, timeout=120, check=False)
    except (subprocess.SubprocessError, OSError) as exc:
        print(f"git sync falhou (continua local): {exc}", flush=True)


def _record_batch_results(key: str, files: list[str], used_by: str, n: int,
                          group: str, kind: str, out: Path) -> None:
    """Read-modify-write tracker under lock so parallel corpus workers don't collide."""
    with _coverage_lock():
        tracker = (json.loads(TRACKER.read_text(encoding="utf-8"))
                   if TRACKER.is_file() else _plan())
        now = _utcnow()
        for p in files:
            tracker[key][p] = {"status": "reviewed", "by": used_by,
                               "utc": now, "batch": n}
        tracker["batches"].append({
            "n": n, "group": group, "kind": kind, "files": len(files),
            "by": used_by,
            "output": str(out.relative_to(REPO)), "ok": True, "utc": now})
        tracker["updated_utc"] = now
        TRACKER.write_text(json.dumps(tracker, indent=1, ensure_ascii=False),
                           encoding="utf-8")


def step() -> int:
    tracker = _load()
    nxt = _next_batch(tracker)
    if not nxt:
        _finalize(tracker)
        return 0
    group, kind, files = nxt
    n = len(tracker["batches"]) + 1
    out = BATCH_DIR / f"batch_{n:03d}_{group}.md"
    used_by = _run_agent(_prompt(group, kind, files), out, batch_num=n)
    if not used_by:
        return 2
    key = "corpus" if kind == "corpus" else "code"
    _record_batch_results(key, files, used_by, n, group, kind, out)
    _append_ledger(kind, n, group, out, files)
    _git_commit_push(
        f"review(loop): batch {n:03d} {group} — {len(files)} arquivos")
    return 1


def _finalize(tracker: dict) -> None:
    pend = sum(1 for v in tracker["code"].values()
               if v["status"] == "pending")
    pend += sum(1 for v in tracker["corpus"].values()
                if v["status"] == "pending")
    report = RUNTIME / "FINAL_REPORT_2026-12-06.md"
    report.write_text(
        f"# FINAL REPORT — cobertura de revisão\n\n"
        f"- atualizado: {_utcnow()}\n"
        f"- arquivos revisados: "
        f"{sum(1 for v in tracker['code'].values() if v['status'] == 'reviewed')}"
        f" code/docs + "
        f"{sum(1 for v in tracker['corpus'].values() if v['status'] == 'reviewed')}"
        f" corpus\n"
        f"- lotes: {len(tracker['batches'])}\n"
        f"- pendentes: {pend}\n"
        f"- ledgers: TURN_REVIEW + ACERVO_SYNTHESIS em data/runtime/; brutos em data/review_batches/\n",
        encoding="utf-8")
    _git_commit_push("review(loop): cobertura concluída — relatório final")


def status() -> None:
    t = _load()
    code_r = sum(1 for v in t["code"].values() if v["status"] == "reviewed")
    corpus_r = sum(1 for v in t["corpus"].values()
                   if v["status"] == "reviewed")
    print(json.dumps({
        "code": {"total": len(t["code"]), "reviewed": code_r},
        "corpus": {"total": len(t["corpus"]), "reviewed": corpus_r},
        "batches": len(t["batches"]),
        "updated_utc": t["updated_utc"]}, indent=1))


def loop() -> int:
    deadline = datetime.fromisoformat(DEADLINE)
    fails = 0
    while datetime.now(UTC) < deadline:
        s = step()
        if s == 0:
            print("COBERTURA CONCLUÍDA")
            return 0
        if s == 2:
            fails += 1
            print(f"falha no lote ({fails}); aguardando 120s", flush=True)
            if fails >= 4:
                print("4 falhas consecutivas — encerrando (cron retoma)",
                      flush=True)
                return 3
            time.sleep(120)
        else:
            fails = 0
            time.sleep(30)
    print("deadline atingida — loop encerrado (cron retoma)")
    return 4


def main() -> int:
    arg = sys.argv[1] if len(sys.argv) > 1 else "--status"
    if arg == "--plan":
        _plan()
        status()
        return 0
    if arg == "--step":
        return step()
    if arg == "--loop":
        return loop()
    status()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())