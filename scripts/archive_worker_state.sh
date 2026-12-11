#!/usr/bin/env bash
# ============================================================================
# archive_worker_state — preservação automática para retomada de VM
#
# English: Tars the worker's runtime artifacts (state, ledgers, logs,
# code index, battery sqlites) into the mounted Drive with retention,
# so a recycled VM can resume. Before taring, every *.sqlite/*.db under
# data/, scripts/ and state/ gets PRAGMA wal_checkpoint(TRUNCATE) so no
# committed rows stay trapped in -wal/-shm sidecars; the sidecars are
# excluded from the tarball. Secret-ish patterns are excluded too.
# Designed to run as a loop daemon (default 1h) or one-shot.
#
# pt-BR: Empacota os artefatos de runtime do worker (estado, ledgers,
# logs, índice, sqlites de baterias) no Drive montado com retenção,
# para retomar após a VM reciclar. Antes do tar, todo *.sqlite/*.db em
# data/, scripts/ e state/ recebe PRAGMA wal_checkpoint(TRUNCATE) para
# que nenhuma linha commitada fique retida em -wal/-shm; os sidecars
# são excluídos do tarball. Padrões de segredo também são excluídos.
# Roda como loop daemon (default 1h) ou one-shot.
#
# Usage / Uso:
#   bash scripts/archive_worker_state.sh            # one-shot
#   bash scripts/archive_worker_state.sh --loop 3600   # loop daemon
#   bash scripts/archive_worker_state.sh --verify <archive.tar.gz>  # integrity
# Env: DRIVE_BACKUP_DIR (default /content/drive/MyDrive/omni_worker_backups)
#      BACKUP_KEEP=5   REPO=auto
#
# Provenance (RNFCI pack pattern, OW-SYN-001 D2): each archive ships a
# <name>.manifest.json (entries, boundary, prev_archive lineage, size) and
# <name>.sha256 (double hash: tarball + manifest) — restorable-verifiable.
# ============================================================================
set -uo pipefail

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DRIVE_BACKUP_DIR="${DRIVE_BACKUP_DIR:-/content/drive/MyDrive/omni_worker_backups}"
KEEP="${BACKUP_KEEP:-5}"

# Assinatura detalhada do sidecar .sha256 (OpenSSL EC P-256/SHA-256).
# Chave privada: BACKUP_SIGNING_KEY (default fora do repo, modo 600).
# Chave pública: BACKUP_SIGNING_PUBLIC_KEY (default scripts/backup_signing.pub.pem).
# BACKUP_ALLOW_UNSIGNED=1 só para legado; o padrão exige assinatura.
BACKUP_SIGNING_KEY="${BACKUP_SIGNING_KEY:-/root/.config/omni_worker/backup_signing_key.pem}"
BACKUP_SIGNING_PUBLIC_KEY="${BACKUP_SIGNING_PUBLIC_KEY:-$REPO/scripts/backup_signing.pub.pem}"
BACKUP_ALLOW_UNSIGNED="${BACKUP_ALLOW_UNSIGNED:-0}"

sign_sidecar() {
  local sha="$1" sig="$1.sig"
  if [[ ! -f "$BACKUP_SIGNING_KEY" ]]; then
    echo "[sign] FALHA: chave privada não encontrada: $BACKUP_SIGNING_KEY" >&2
    return 1
  fi
  if ! openssl dgst -sha256 -sign "$BACKUP_SIGNING_KEY" -out "$sig" "$sha" 2>/dev/null; then
    echo "[sign] FALHA: erro ao assinar $sha" >&2
    return 1
  fi
  echo "[sign] OK $sig"
}

verify_sidecar_signature() {
  local sha="$1" sig="$1.sig"
  if [[ "$BACKUP_ALLOW_UNSIGNED" = "1" ]]; then
    echo "[verify] AVISO: assinatura não exigida (BACKUP_ALLOW_UNSIGNED=1) para $(basename "$sha")"
    return 0
  fi
  if [[ ! -f "$BACKUP_SIGNING_PUBLIC_KEY" ]]; then
    echo "[verify] FALHA: chave pública não encontrada: $BACKUP_SIGNING_PUBLIC_KEY" >&2
    return 1
  fi
  if [[ ! -f "$sig" ]]; then
    echo "[verify] FALHA: sem assinatura $sig" >&2
    return 1
  fi
  if ! openssl dgst -sha256 -verify "$BACKUP_SIGNING_PUBLIC_KEY" -signature "$sig" "$sha" >/dev/null 2>&1; then
    echo "[verify] FALHA: assinatura inválida em $sig" >&2
    return 1
  fi
  echo "[verify] assinatura OK $(basename "$sha")"
}

write_provenance() {
  local tarball="$1" ts="$2" outdir="${3:-$DRIVE_BACKUP_DIR}" prev
  prev="$(ls -1t "$outdir"/omni_worker_*.tar.gz 2>/dev/null \
          | grep -v "/$(basename "$tarball")$" | head -1 | xargs -r basename)"
  python3 - "$tarball" "$ts" "$prev" "$outdir" <<'PY'
import hashlib, json, subprocess, sys, tarfile, os
tarball, ts, prev, outdir = sys.argv[1:5]
h = hashlib.sha256()
with open(tarball, "rb") as f:
    for chunk in iter(lambda: f.read(1 << 20), b""):
        h.update(chunk)
entries, top = 0, set()
with tarfile.open(tarball, "r:gz") as t:
    for m in t:
        entries += 1
        top.add(m.name.split("/", 1)[0])
mani = {
    "archive": os.path.basename(tarball),
    "created_utc": ts,
    "size_bytes": os.path.getsize(tarball),
    "entry_count": entries,
    "top_level": sorted(top),
    "sha256": h.hexdigest(),
    "prev_archive": prev or None,
    "boundary": {
        "public_safe": True,
        "secrets_excluded": ["*.env", "*token*", "*secret*", "*.pem", "*backup_signing_key.pem",
                             "*.key", "*credential*", "*id_rsa*",
                             "*id_ed25519*"],
        "note": "runtime artifacts only; source history lives in git",
    },
}
mpath = os.path.join(outdir, os.path.basename(tarball).replace(
    ".tar.gz", ".manifest.json"))
with open(mpath, "w") as f:
    json.dump(mani, f, indent=2)
mh = hashlib.sha256(open(mpath, "rb").read()).hexdigest()
with open(mpath.replace(".manifest.json", ".sha256"), "w") as f:
    f.write(f"{h.hexdigest()}  {os.path.basename(tarball)}\n")
    f.write(f"{mh}  {os.path.basename(mpath)}\n")
PY
}

verify_archive() {
  local tarball="$1" base sha mpath want got want_manifest got_manifest
  base="$(basename "$tarball")"
  sha="$(dirname "$tarball")/${base%.tar.gz}.sha256"
  mpath="$(dirname "$tarball")/${base%.tar.gz}.manifest.json"
  [[ -s "$sha" ]] || { echo "[verify] FALHA $base — sem sha256 sidecar"; return 1; }
  [[ -s "$mpath" ]] || { echo "[verify] FALHA $base — sem manifest"; return 1; }
  want="$(awk 'NR==1{print $1}' "$sha")"
  want_manifest="$(awk 'NR==2{print $1}' "$sha")"
  got="$(sha256sum "$tarball" | awk '{print $1}')"
  got_manifest="$(sha256sum "$mpath" | awk '{print $1}')"
  if [[ -z "$want" ]] || [[ "$want" != "$got" ]] || [[ -z "$want_manifest" ]] || [[ "$want_manifest" != "$got_manifest" ]]; then
    echo "[verify] FALHA $base — sha256 divergente (tarball ou manifest)"
    return 1
  fi
  verify_sidecar_signature "$sha" || return 1
  echo "[verify] OK $base (manifest + sha256 + assinatura)"
  return 0
}

checkpoint_sqlite() {
  # Consolidate WAL into the main db file so the tarball carries 100%
  # of committed state (nothing left in -wal/-shm sidecars). Best-effort:
  # a busy db logs a warning but never aborts the archive.
  python3 - "$REPO" <<'PY'
import os, sqlite3, sys
repo = sys.argv[1]
found = []
for root in ("data", "scripts", "state"):
    base = os.path.join(repo, root)
    if not os.path.isdir(base):
        continue
    for dirpath, _, files in os.walk(base):
        for f in files:
            if f.endswith((".sqlite", ".db")):
                found.append(os.path.join(dirpath, f))
for p in sorted(set(found)):
    rel = os.path.relpath(p, repo)
    try:
        con = sqlite3.connect(p, timeout=15)
        con.execute("PRAGMA busy_timeout=15000")
        busy, log, ckpt = con.execute("PRAGMA wal_checkpoint(TRUNCATE)").fetchone()
        con.close()
        wal = p + "-wal"
        wal_sz = os.path.getsize(wal) if os.path.exists(wal) else 0
        tag = "ok" if busy == 0 else "BUSY(parcial)"
        print(f"[checkpoint] {tag} frames={ckpt}/{log} wal_restante={wal_sz} {rel}")
    except Exception as e:
        print(f"[checkpoint] FALHA {rel}: {e}")
PY
}

archive_once() {
  local target_dir="$DRIVE_BACKUP_DIR"
  if [[ "$target_dir" == /content/drive/* ]] && ! mountpoint -q /content/drive 2>/dev/null; then
    target_dir="$REPO/data/backups"
    mkdir -p "$target_dir" 2>/dev/null || {
      echo "[archive] destino indisponível ($target_dir) — skip"; return 1; }
    echo "[archive] Drive não montado — fallback para diretório local: $target_dir"
  elif [[ ! -d "$target_dir" ]] && ! mkdir -p "$target_dir" 2>/dev/null; then
    target_dir="$REPO/data/backups"
    mkdir -p "$target_dir" 2>/dev/null || {
      echo "[archive] destino indisponível ($target_dir) — skip"; return 1; }
    echo "[archive] fallback para diretório local: $target_dir"
  fi
  local ts name
  ts="$(date -u +%Y%m%dT%H%M%SZ)"
  name="omni_worker_${ts}.tar.gz"
  checkpoint_sqlite
  # runtime artifacts the git history does NOT cover; secrets + sqlite
  # transient sidecars excluded (state já consolidado via checkpoint)
  # staging/ incluído para proteger reports/audits pequenos não commitados,
  # MAS os datasets científicos grandes são excluídos: são re-baixáveis do
  # HuggingFace e inflariam cada ciclo horário (decisão 2026-12-02).
  local members=(data logs omni_code_index runtime_config staging)
  [[ -d "$REPO/state" ]] && members+=(state)
  local db
  for db in "$REPO"/scripts/*/*.sqlite "$REPO"/scripts/*/*.db; do
    [[ -e "$db" ]] && members+=("${db#"$REPO"/}")
  done
  tar -czf "$target_dir/.$name.tmp" \
    --exclude='*.env' --exclude='*token*' --exclude='*secret*' \
    --exclude='*.pem' --exclude='*.key' --exclude='*credential*' \
    --exclude='*id_rsa*' --exclude='*id_ed25519*' \
    --exclude='*-wal' --exclude='*-shm' --exclude='*-journal' \
    --exclude='staging/neuro_nano_01_12' \
    --exclude='staging/neuro_nano_01_12_parquets' \
    --exclude='staging/neuro_nano_01_12_txt' \
    --exclude='staging/fmri_parquets' \
    --exclude='staging/rem_parquets' \
    --exclude='data/cosmo_audio*' \
    --exclude='data/study_datasets' \
    --exclude='data/public_bio_neuro_384d' \
    --exclude='data/backups' \
    --exclude='data/state_snapshots' \
    --exclude='data/gaia_dr4_parquet' \
    --exclude='data/hf_gemma4' \
    -C "$REPO" \
    --ignore-failed-read \
    "${members[@]}" \
    2>/dev/null
  if [[ -s "$target_dir/.$name.tmp" ]]; then
    local base="${name%.tar.gz}"
    mv "$target_dir/.$name.tmp" "$target_dir/$name"
    if ! write_provenance "$target_dir/$name" "$ts" "$target_dir"; then
      rm -f "$target_dir/$name" "$target_dir/$base.manifest.json" "$target_dir/$base.sha256" "$target_dir/$base.sha256.sig"
      echo "[archive] FALHA ao gerar manifest/sha256 — removendo artefatos órfãos" >&2
      return 1
    fi
    if ! sign_sidecar "$target_dir/$base.sha256"; then
      rm -f "$target_dir/$name" "$target_dir/$base.manifest.json" "$target_dir/$base.sha256" "$target_dir/$base.sha256.sig"
      echo "[archive] FALHA ao assinar — backup não publicado (fail closed)" >&2
      return 1
    fi
    if [[ -f "$BACKUP_SIGNING_PUBLIC_KEY" ]]; then
      cp "$BACKUP_SIGNING_PUBLIC_KEY" "$target_dir/$base.pub.pem"
    else
      rm -f "$target_dir/$name" "$target_dir/$base.manifest.json" "$target_dir/$base.sha256" "$target_dir/$base.sha256.sig"
      echo "[archive] FALHA: chave pública não encontrada: $BACKUP_SIGNING_PUBLIC_KEY — backup não publicado (fail closed)" >&2
      return 1
    fi
    echo "[archive] $name ($(du -h "$target_dir/$name" | cut -f1)) +manifest +sha256 +assinatura +pubkey"
    ls -1t "$target_dir"/omni_worker_*.tar.gz | tail -n +$((KEEP+1)) | while read -r old; do
      rm -f "$old" "${old%.tar.gz}.manifest.json" "${old%.tar.gz}.sha256" "${old%.tar.gz}.sha256.sig" "${old%.tar.gz}.pub.pem"
    done
    return 0
  fi
  rm -f "$target_dir/.$name.tmp"
  echo "[archive] tar vazio — nada a preservar"; return 1
}

case "${1:-}" in
  --loop)
    iv="${2:-3600}"
    echo "[archive] loop ${iv}s → $DRIVE_BACKUP_DIR (keep $KEEP)"
    while true; do archive_once; sleep "$iv"; done ;;
  --verify)
    verify_archive "${2:?uso: --verify <archive.tar.gz>}" ;;
  *) archive_once ;;
esac
