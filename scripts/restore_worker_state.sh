#!/usr/bin/env bash
# ============================================================================
# restore_worker_state — restaura o último backup do Drive após reciclagem
#
# English: Untars the newest omni_worker_*.tar.gz from the mounted Drive
# (data/, logs/, state/, runtime ledgers, battery sqlites) back into the
# repo. Verify-first: checks the .sha256 sidecar before extracting.
# Archives are already WAL-consolidated (archive_worker_state runs
# PRAGMA wal_checkpoint(TRUNCATE) before taring).
#
# pt-BR: Descompacta o omni_worker_*.tar.gz mais novo do Drive montado
# (data/, logs/, state/, ledgers, sqlites de baterias) de volta ao repo.
# Verifica o sidecar .sha256 antes de extrair. Os archives já vêm com
# WAL consolidado (archive_worker_state roda PRAGMA
# wal_checkpoint(TRUNCATE) antes de empacotar).
#
# Usage:
#   bash scripts/restore_worker_state.sh              # latest archive
#   bash scripts/restore_worker_state.sh <archive.tar.gz>
# Env: DRIVE_BACKUP_DIR (default /content/drive/MyDrive/omni_worker_backups)
# ============================================================================
set -euo pipefail

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DRIVE_BACKUP_DIR="${DRIVE_BACKUP_DIR:-/content/drive/MyDrive/omni_worker_backups}"
BACKUP_DIR="${BACKUP_DIR:-$DRIVE_BACKUP_DIR}"
if [[ ! -d "$BACKUP_DIR" ]] && [[ -d "$REPO/data/backups" ]]; then
  BACKUP_DIR="$REPO/data/backups"
fi

DEST="$REPO"
DEST_SET=0
ALLOW_CLI=0
ARCHIVE=""
while [[ $# -gt 0 ]]; do
  case "$1" in
    --dest)
      [[ -n "${2:-}" ]] || { echo "[restore] --dest requires a directory" >&2; exit 6; }
      DEST="$2"; DEST_SET=1; shift 2 ;;
    --allow-unsigned)
      ALLOW_CLI=1; shift ;;
    -h|--help)
      cat <<'EOF'
Usage: restore_worker_state.sh [--dest DIR] [--allow-unsigned] [archive.tar.gz]

  --dest DIR           extract into DIR (default: the deploy repo $REPO)
  --allow-unsigned     legacy opt-in; requires --dest DIR (staging), never the live repo
  -h, --help           this help

Without --allow-unsigned the archive must be signed (sha256 + ECDSA P-256).
EOF
      exit 0 ;;
    *)
      ARCHIVE="$1"; shift ;;
  esac
done
if [[ -z "$ARCHIVE" ]]; then
  ARCHIVE="$(ls -1t "$BACKUP_DIR"/omni_worker_*.tar.gz 2>/dev/null | head -1 || true)"
fi
[[ -n "$ARCHIVE" ]] || { echo "[restore] nenhum omni_worker_*.tar.gz em $BACKUP_DIR (operação com estado limpo/novo)"; exit 0; }
echo "[restore] archive: $ARCHIVE"
echo "[restore] dest: $DEST"

if [[ -z "${BACKUP_SIGNING_PUBLIC_KEY:-}" ]]; then
  if [[ -f "${ARCHIVE%.tar.gz}.pub.pem" ]]; then
    BACKUP_SIGNING_PUBLIC_KEY="${ARCHIVE%.tar.gz}.pub.pem"
  else
    BACKUP_SIGNING_PUBLIC_KEY="$REPO/scripts/backup_signing.pub.pem"
  fi
fi
BACKUP_ALLOW_UNSIGNED="${BACKUP_ALLOW_UNSIGNED:-0}"
[[ "$ALLOW_CLI" = "1" ]] && BACKUP_ALLOW_UNSIGNED=1
if [[ "$BACKUP_ALLOW_UNSIGNED" = "1" ]] && [[ "$DEST_SET" = "0" ]]; then
  echo "[restore] FALHA: restore sem assinatura exige --dest DIR (staging); use --allow-unsigned --dest DIR" >&2
  exit 6
fi
SHA_FILE="${ARCHIVE%.tar.gz}.sha256"
SIG_FILE="${SHA_FILE}.sig"
if [[ -f "$SHA_FILE" ]]; then
  want="$(awk 'NR==1{print $1}' "$SHA_FILE")"
  got="$(sha256sum "$ARCHIVE" | awk '{print $1}')"
  if [[ "$want" != "$got" ]]; then
    echo "[restore] SHA256 MISMATCH — abortando (integridade falhou)"
    exit 2
  fi
  echo "[restore] sha256 ok"
  if [[ "$BACKUP_ALLOW_UNSIGNED" != "1" ]]; then
    if [[ ! -f "$SIG_FILE" ]]; then
      echo "[restore] FALHA: sem assinatura $SIG_FILE — abortando (use BACKUP_ALLOW_UNSIGNED=1 só para legado)"
      exit 3
    fi
    if ! openssl dgst -sha256 -verify "$BACKUP_SIGNING_PUBLIC_KEY" -signature "$SIG_FILE" "$SHA_FILE" >/dev/null 2>&1; then
      echo "[restore] FALHA: assinatura inválida em $SIG_FILE — abortando"
      exit 4
    fi
    echo "[restore] assinatura ok"
  else
    echo "[restore] AVISO: assinatura não verificada (BACKUP_ALLOW_UNSIGNED=1)"
  fi
else
  echo "[restore] sem .sha256 —"
  if [[ "$BACKUP_ALLOW_UNSIGNED" != "1" ]]; then
    echo "[restore] FALHA: backup sem sha256/assinatura — abortando (use BACKUP_ALLOW_UNSIGNED=1 para legado)"
    exit 5
  fi
  echo "[restore] AVISO: extraindo sem integridade (BACKUP_ALLOW_UNSIGNED=1)"
fi

mkdir -p "$DEST"
tar xzf "$ARCHIVE" -C "$DEST"
echo "[restore] extraído em $DEST (data/, logs/, ledgers, sqlites)"
