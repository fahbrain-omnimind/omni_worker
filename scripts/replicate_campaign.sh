#!/usr/bin/env bash
# ============================================================================
# replicate_campaign.sh — replica uma campanha declarada na matrix.
#
# Uso:
#   scripts/replicate_campaign.sh <campanha> [--run]
#
# Sem --run: dry-run — imprime o comando exato que seria executado.
# Com --run: executa, sempre escrevendo em data/replications/<campanha>_<ts>/
# (o original jamais é tocado).
# ============================================================================
set -uo pipefail
REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PY="$REPO/.venv/bin/python"
MATRIX="$REPO/scripts/experiments/replication_matrix.json"

CAMP="${1:-}"
MODE="${2:---dry}"
if [[ -z "$CAMP" ]]; then
  "$PY" -c "import json; d=json.load(open('$MATRIX')); print('Campanhas declaradas:'); [print(' -', k) for k in d['campaigns']]"
  exit 1
fi

TS="$(date -u +%Y%m%dT%H%M%SZ)"
OUT="$REPO/data/replications/${CAMP}_${TS}"

plan="$("$PY" - "$MATRIX" "$CAMP" "$OUT" <<'PYEOF'
import json, sys
matrix, camp, out = sys.argv[1:4]
d = json.load(open(matrix))["campaigns"].get(camp)
if not d:
    print(f"ERRO: '{camp}' não está na matrix"); sys.exit(2)
lines = []
env = " ".join(f"{k}={v}" for k, v in d.get("env", {}).items())
if "arms" in d:
    for arm, args in d["arms"].items():
        lines.append(f"{env} {d['entry']} {args.replace('{OUT}', out)}")
elif d.get("per_batch"):
    print(f"INFO: campanha por-batch — rode --run-batch N (1..20) individualmente; args base:")
    print(f"{env} {d['entry']} {d['args'].replace('{OUT}', out)}")
    sys.exit(0)
else:
    lines.append(f"{env} {d['entry']} {d.get('args','').replace('{OUT}', out)}")
print("\n".join(lines))
PYEOF
)"

[[ $? -ne 0 ]] && { echo "$plan"; exit 2; }
[[ "$plan" == INFO:* ]] && { echo "$plan"; exit 0; }

echo "[replicate] $CAMP → $OUT"
echo "$plan"
if [[ "$MODE" = "--run" ]]; then
  mkdir -p "$OUT"
  echo "$plan" | while IFS= read -r cmd; do
    echo "[run] $cmd"
    (cd "$REPO" && eval "$cmd")
  done
  echo "[replicate] concluído → $OUT"
else
  echo "(dry-run — passe --run para executar)"
fi
