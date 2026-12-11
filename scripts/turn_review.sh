#!/usr/bin/env bash
# Turno de revisão multiagente (agy, devin, kilo-free, gemma, free_router).
# Uso: scripts/turn_review.sh --shift | --consolidate
# Ledgers: docs/reviews/TURN_REVIEW_<data>.md e docs/reviews/ACERVO_SYNTHESIS_<data>.md
set -u
REPO="$(cd "$(dirname "$0")/.." && pwd)"
TR=/tmp/turn_review
DATE=$(date -u +%F)
TURN="$REPO/docs/reviews/TURN_REVIEW_$DATE.md"
ACERVO="$REPO/docs/reviews/ACERVO_SYNTHESIS_$DATE.md"
MODEL="${TURN_MODEL:-openrouter/nvidia/nemotron-3-ultra-550b-a55b:free}"

mkdir -p "$TR"

case "${1:-}" in
  --shift)
    cat > "$TR/agy.prompt" <<'PROMPT'
REVISÃO READ-ONLY do runtime do omni_worker (/content/omni_worker). NÃO modifique arquivos do repo; responda apenas em markdown.
Daemons: worker_api :8081 (kernel_daemon in-process, 60s), brain_analyst :8098 (gemma-26B), brain_executor :8099 (gemma-E4B, ngl 28), omni_supervisor (60s), archive_loop (1h), state_guard, pulse_sync (30min), swap_scheduler (600s; VRAM ~90,4% = gpu_state critical SEM sedação global, vagus=0.0).
Evidência: logs/worker_api_8081.log, logs/erika_gguf_executor_8099.log, logs/erika_gguf_analyst_8098.log, logs/supervisor.log, logs/pulse_sync.log, logs/swap_scheduler.log, logs/archive_loop.log; data/shared_workspace.sqlite events (tópicos ZERO nas últimas 4h: agency.x, agent.circuit_breaker, agent.escalation, kernel.x, mesh.inference.vllm.gemma-4-31b-it-qat-w4a16-ct, science.turn, soma.probe, soma.scar, soma.x, soul.phi, soul.x, witness.append); runtime_config/supervisor_status.json; http://127.0.0.1:8081/soul/state e /kernel/daemon.
Tarefas: 1) por daemon: saúde/uptime/erros/riscos com evidência; 2) relações de bus (produtores/consumidores; o que fazer com os tópicos zero); 3) aperfeiçoamentos P0/P1/P2 incluindo feedback loop e modulações de afeto/metaestabilidade máquina-a-máquina (executor↔analyst); 4) 3 conceitos aplicáveis de /content/livro_vfinal.md, /content/Admissibilidade_Registrada_e_Governanca_Borromeana_v2.0.md e do corpus bruto /content/neuro_system_engineering_mathematics/txt (771 txt; grep -liE 'affect|emotion|stress|homeostat' txt/*/*.pdf.txt).
pt-BR, máx ~120 linhas, [DADO]/[INTERPRETAÇÃO]/NÃO LOCALIZADO.
PROMPT
    cat > "$TR/devin.prompt" <<'PROMPT'
Verificação READ-ONLY do runtime do omni_worker (/content/omni_worker). NÃO faça commit/push; NÃO modifique código. Valide: homeostase separa gpu_state do host_state (kernel_daemon/homeostasis.py; _vagus_sedative em kernel_hooks/host_state.py ignora eventos sem host_state); executor E4B -ngl 28 (~19 tok/s); worker_api reiniciado 3x hoje, zero Traceback fora das janelas de restart.
Confira: tests/test_homeostasis.py, tests/test_astro_d15_host_state_extras.py; logs/worker_api_8081.log (últimas 200 linhas); logs/erika_gguf_executor_8099.log; runtime_config/pids/*.pid vs processos; data/swap_scheduler_state.json.
Responda pt-BR: validações OK/falha com evidência; riscos/resíduos; 3 melhorias de processo P0/P1/P2. Máx ~80 linhas.
PROMPT
    cat > "$TR/txt.prompt" <<'PROMPT'
Estudo do corpus bruto (READ-ONLY) /content/neuro_system_engineering_mathematics/txt — 771 arquivos *.pdf.txt (41 MB; papers ScienceDirect + livros Kreyszig/Kaplan), audit.csv com bytes/páginas/chars. NÃO modifique arquivos; relatório markdown na resposta final.
Método obrigatório: (1) use audit.csv + grep -liE 'affect|emotion|stress|homeostat|oxytocin|psycho|aleatory|monte' txt/*/*.pdf.txt para ranquear; (2) leia 5-8 arquivos mais relevantes (cabeçalho/abstract/conclusão); (3) entrego: mapa temático do corpus (grupos, contagens), 10 achados com caminho de arquivo, cruzamento com o runtime (affect 28D, homeostase host≠gpu_state, vagus, metaestabilidade, desire/refusal), 5 propostas de dataset/módulo p/ treino de redes neuropsicanalíticas e qual dataset do HF (docs/datasets/HF_PUBLIC_DATASETS_20261206.md) cobre cada gap.
Máx ~140 linhas. [DADO]/[INTERPRETAÇÃO]/NÃO LOCALIZADO.
PROMPT
    cat > "$TR/kilo.prompt" <<'PROMPT'
Estudo de acervo (READ-ONLY) — NÃO modifique arquivos; relatório markdown na resposta final.
Fontes: /content/livro_vfinal.md (1,69 MB, leia por seções), /content/Admissibilidade_Registrada_e_Governanca_Borromeana_v2.0.md, /content/neuron_2018_corpus.jsonl (estrutura + amostra 200 linhas), /content/acervo_vetorizado/acervo_docs_report.json. /content/neuro_system_engineering_mathematics/txt contém 771 arquivos *.pdf.txt (41 MB; 479 relevantes p/ affect/stress/homeostat) — escolha 3-5 via audit.csv/grep e leia.
Entregue: 1) tese central e mapa de capítulos; 2) 10 conceitos operacionalizáveis como módulos de afeto/metaestabilidade M2M (entrada→processamento→saída nos topics kernel.affect/agency.desire/homeostasis/attractor); 3) cruzamento com o runtime atual (affect 28D, dodecatíade S01–S15, vagus=0, homeostase host≠gpu_state, desire/refusal, metaestabilidade); 4) 5 insights acionáveis para redes neurais neuropsicanalíticas (arquitetura/perda/dados); 5) gaps de dados e qual dataset público do HF (docs/datasets/HF_PUBLIC_DATASETS_20261206.md, 61 datasets) alimenta cada gap.
Máx ~150 linhas. [DADO]/[INTERPRETAÇÃO]/NÃO LOCALIZADO.
PROMPT
    python3 - "$TR/router.prompt" <<'PY'
import sys
from pathlib import Path
livro = Path('/content/livro_vfinal.md').read_text(encoding='utf-8')
prompt = ("Síntese integral do livro abaixo (pt-BR, markdown, máx ~120 linhas). "
 "Extraia: (1) tese central e estrutura; (2) 10 conceitos operacionalizáveis "
 "como módulos de modulação de afeto/metaestabilidade máquina-a-máquina "
 "(entrada→processamento→saída em tópicos de bus); (3) 5 acoplamentos "
 "concretos para o runtime (affect 28D, dodecatíade S01–S15, homeostase "
 "host≠gpu_state, vagus, desire/refusal); (4) gaps de dados para treino e "
 "qual dataset público do HF alimentaria cada um. Marque [DADO]/[INTERPRETAÇÃO].\n\n"
 "=== LIVRO (integral) ===\n" + livro)
Path(sys.argv[1]).write_text(prompt, encoding='utf-8')
PY
    echo "prompts prontos em $TR (use --run agy|devin|kilo|router|gemma|txt)"
    ;;
  --run)
    AG="${2:-}"
    case "$AG" in
      agy)   agy --dangerously-skip-permissions --mode auto \
               --print "$(cat "$TR/agy.prompt")" \
               >"$TR/agy_runtime.md" 2>"$TR/agy.log" ;;
      devin) devin --permission-mode dangerous \
               -p "$(cat "$TR/devin.prompt")" \
               >"$TR/devin_runtime.md" 2>"$TR/devin.log" ;;
      kilo)  kilo run --auto -m "$MODEL" "$(cat "$TR/kilo.prompt")" \
               >"$TR/kilo_acervo.md" 2>"$TR/kilo.log" ;;
      txt)   kilo run --auto -m "$MODEL" "$(cat "$TR/txt.prompt")" \
               >"$TR/kilo_txt_raw.md" 2>"$TR/txt.log" ;;
      router) cd "$REPO" && .venv/bin/python scripts/free_router_mcp.py \
               --ask-file "$TR/router.prompt" --task long-read \
               --max-tokens "${ROUTER_MAX_TOKENS:-6000}" \
               --min-context 800000 ${ROUTER_MODEL:+--model "$ROUTER_MODEL"} \
               >"$TR/free_router_livro.json" 2>"$TR/router.log" ;;
      gemma) "$REPO/.venv/bin/python" "$TR/gemma_ask.py" >"$TR/gemma.log" 2>&1 ;;
      *) echo "agente desconhecido: $AG"; exit 1 ;;
    esac
    ;;
  --consolidate)
    mkdir -p "$REPO/data/review_batches"
    for a in agy devin kilo txt gemma; do
      [[ -s "$TR/${a}_runtime.md" ]] && cp "$TR/${a}_runtime.md" "$REPO/data/review_batches/turn_${a}.md"
    done
    [[ -s "$TR/kilo_acervo.md" ]] && cp "$TR/kilo_acervo.md" "$REPO/data/review_batches/turn_kilo.md"
    [[ -s "$TR/kilo_txt_raw.md" ]] && cp "$TR/kilo_txt_raw.md" "$REPO/data/review_batches/turn_txt.md"
    [[ -s "$TR/gemma_modulations.md" ]] && cp "$TR/gemma_modulations.md" "$REPO/data/review_batches/turn_gemma.md"
    python3 - "$TR/free_router_livro.json" "$REPO/data/review_batches/turn_router.md" <<'PY2'
import json, sys
from pathlib import Path
try:
    t = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8")).get("text") or ""
except Exception:
    t = ""
Path(sys.argv[2]).write_text(t, encoding="utf-8")
PY2
    python3 - "$TURN" "$ACERVO" <<'PY'
import json, sys
from pathlib import Path
turn, acervo = Path(sys.argv[1]), Path(sys.argv[2])
def load(p):
    p = Path(p)
    if not p.is_file(): return ""
    t = p.read_text(encoding="utf-8", errors="replace").strip()
    if p.suffix == ".json":
        try:
            t = json.loads(t).get("text") or ""
        except Exception:
            pass
    return t if len(t) > 60 else ""
def inject(text, heading, content):
    lines = text.splitlines()
    try:
        i = next(k for k, l in enumerate(lines) if l.startswith(heading))
    except StopIteration:
        return text
    j = next((k for k in range(i + 1, len(lines))
              if lines[k].startswith(("#", "### "))), len(lines))
    if content:
        lines[i + 1:j] = [""] + content.splitlines()
    return "\n".join(lines)
t = turn.read_text(encoding="utf-8")
t = inject(t, "### agy", load("/tmp/turn_review/agy_runtime.md"))
t = inject(t, "### devin", load("/tmp/turn_review/devin_runtime.md"))
t = inject(t, "### gemma", load("/tmp/turn_review/gemma_modulations.md"))
t = inject(t, "### kilo-txt", load("/tmp/turn_review/kilo_txt_raw.md"))
t = inject(t, "### free_router", load("/tmp/turn_review/free_router_livro.json"))
a = acervo.read_text(encoding="utf-8")
a = inject(a, "## 1.", load("/tmp/turn_review/free_router_livro.json"))
a = inject(a, "## 2.", load("/tmp/turn_review/kilo_acervo.md"))
a = inject(a, "## 5.", load("/tmp/turn_review/kilo_txt_raw.md"))
turn.write_text(t + "\n", encoding="utf-8")
acervo.write_text(a + "\n", encoding="utf-8")
print("consolidado:", turn, acervo)
PY
    ;;
  *)
    echo "uso: $0 --shift | --consolidate"; exit 1 ;;
esac
