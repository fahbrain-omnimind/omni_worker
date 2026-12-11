"""Testa assinatura OpenSSL dos sidecars .sha256 dos backups.

Cobertura:
  - archive gera tarball + manifest + sha256 + .sha256.sig
  - --verify aceita pacote assinado e íntegro
  - --verify rejeita tarball adulterado
  - --verify rejeita pacote sem assinatura (padrão fail-closed)
  - --verify com BACKUP_ALLOW_UNSIGNED=1 aceita legado sem assinatura
  - restore_worker_state.sh verifica assinatura antes de extrair
"""

from __future__ import annotations

import os
import subprocess
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
ARCHIVE_SCRIPT = REPO / "scripts" / "archive_worker_state.sh"
RESTORE_SCRIPT = REPO / "scripts" / "restore_worker_state.sh"


def _run(cmd: list[str], env: dict[str, str] | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, text=True, capture_output=True, env=env)


def _make_keyring(tmp_path: tuple[Path, ...]) -> tuple[Path, Path]:
    key = tmp_path / "signing_key.pem"
    pub = tmp_path / "signing_pub.pem"
    assert _run([
        "openssl", "genpkey", "-algorithm", "EC",
        "-pkeyopt", "ec_paramgen_curve:P-256", "-out", str(key),
    ]).returncode == 0
    assert _run([
        "openssl", "pkey", "-in", str(key), "-pubout", "-out", str(pub),
    ]).returncode == 0
    key.chmod(0o600)
    return key, pub


def _make_repo(tmp_path: Path) -> tuple[Path, Path, dict[str, str]]:
    repo = tmp_path / "repo"
    for d in ("data", "logs", "omni_code_index", "runtime_config", "staging", "scripts"):
        (repo / d).mkdir(parents=True)
    (repo / "data" / "sample.txt").write_text("omni-worker-test\n", encoding="utf-8")
    (repo / "scripts" / "archive_worker_state.sh").write_bytes(ARCHIVE_SCRIPT.read_bytes())
    (repo / "scripts" / "restore_worker_state.sh").write_bytes(RESTORE_SCRIPT.read_bytes())
    backups = tmp_path / "backups"
    backups.mkdir()
    env = os.environ.copy()
    env["BACKUP_SIGNING_PUBLIC_KEY"] = str(tmp_path / "signing_pub.pem")
    return repo, backups, env


def _archive(repo: Path, backups: Path, env: dict[str, str]) -> Path:
    r = _run(["bash", str(repo / "scripts" / "archive_worker_state.sh")],
             env={**env, "DRIVE_BACKUP_DIR": str(backups)})
    assert r.returncode == 0, r.stdout + r.stderr
    archives = sorted(backups.glob("omni_worker_*.tar.gz"))
    assert len(archives) == 1
    return archives[0]


def _sidecar_paths(archive: Path) -> tuple[Path, Path]:
    base = archive.name[: -len(".tar.gz")]
    sha = archive.with_name(base + ".sha256")
    sig = archive.with_name(base + ".sha256.sig")
    return sha, sig


def _verify(repo: Path, archive: Path, env: dict[str, str], allow_unsigned: bool = False):
    e = dict(env)
    e["BACKUP_SIGNING_PUBLIC_KEY"] = str(repo.parent / "signing_pub.pem")
    if allow_unsigned:
        e["BACKUP_ALLOW_UNSIGNED"] = "1"
    return _run(["bash", str(repo / "scripts" / "archive_worker_state.sh"),
                 "--verify", str(archive)], env=e)


def test_archive_signs_and_verify_accepts(tmp_path: Path) -> None:
    key, pub = _make_keyring(tmp_path)
    repo, backups, env = _make_repo(tmp_path)
    env["BACKUP_SIGNING_KEY"] = str(key)
    archive = _archive(repo, backups, env)
    sha, sig = _sidecar_paths(archive)
    assert sha.is_file() and sig.is_file()
    r = _verify(repo, archive, env)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "assinatura OK" in r.stdout


def test_verify_rejects_tampered_tarball(tmp_path: Path) -> None:
    key, pub = _make_keyring(tmp_path)
    repo, backups, env = _make_repo(tmp_path)
    env["BACKUP_SIGNING_KEY"] = str(key)
    archive = _archive(repo, backups, env)
    with archive.open("ab") as f:
        f.write(b"tamper")
    r = _verify(repo, archive, env)
    assert r.returncode != 0
    assert "FALHA" in r.stdout


def test_verify_rejects_missing_signature(tmp_path: Path) -> None:
    key, pub = _make_keyring(tmp_path)
    repo, backups, env = _make_repo(tmp_path)
    env["BACKUP_SIGNING_KEY"] = str(key)
    archive = _archive(repo, backups, env)
    _, sig = _sidecar_paths(archive)
    sig.unlink()
    r = _verify(repo, archive, env)
    assert r.returncode != 0
    assert "sem assinatura" in (r.stdout + r.stderr)


def test_verify_unsigned_opt_in(tmp_path: Path) -> None:
    key, pub = _make_keyring(tmp_path)
    repo, backups, env = _make_repo(tmp_path)
    env["BACKUP_SIGNING_KEY"] = str(key)
    archive = _archive(repo, backups, env)
    _, sig = _sidecar_paths(archive)
    sig.unlink()
    r = _verify(repo, archive, env, allow_unsigned=True)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "AVISO" in r.stdout


def test_restore_requires_signature(tmp_path: Path) -> None:
    key, pub = _make_keyring(tmp_path)
    repo, backups, env = _make_repo(tmp_path)
    env["BACKUP_SIGNING_KEY"] = str(key)
    archive = _archive(repo, backups, env)
    # restauração limpa: remove o conteúdo antes de extrair
    for p in (repo / "data").iterdir():
        p.unlink()
    e = dict(env)
    e["BACKUP_DIR"] = str(backups)
    e["BACKUP_SIGNING_PUBLIC_KEY"] = str(pub)
    r = _run(["bash", str(repo / "scripts" / "restore_worker_state.sh")], env=e)
    assert r.returncode == 0, r.stdout + r.stderr
    assert (repo / "data" / "sample.txt").is_file()

    # sem assinatura: aborta antes de extrair
    _, sig = _sidecar_paths(archive)
    sig.unlink()
    for p in (repo / "data").iterdir():
        p.unlink()
    r2 = _run(["bash", str(repo / "scripts" / "restore_worker_state.sh")], env=e)
    assert r2.returncode != 0
    assert not (repo / "data" / "sample.txt").exists()


def test_restore_uses_public_key_sidecar(tmp_path: Path) -> None:
    key, pub = _make_keyring(tmp_path)
    repo, backups, env = _make_repo(tmp_path)
    env["BACKUP_SIGNING_KEY"] = str(key)
    env["BACKUP_SIGNING_PUBLIC_KEY"] = str(pub)
    # data/backups não deve ser recursivo no archive (H-015)
    (repo / "data" / "backups").mkdir(parents=True, exist_ok=True)
    (repo / "data" / "backups" / "old.tar.gz").write_text("old", encoding="utf-8")
    archive = _archive(repo, backups, env)
    base = archive.name[: -len(".tar.gz")]
    sidecar = archive.with_name(base + ".pub.pem")
    assert sidecar.is_file(), "sidecar da chave pública ausente ao lado do archive"
    assert sidecar.read_bytes() == pub.read_bytes()
    listing = subprocess.run(["tar", "tzf", str(archive)], capture_output=True, text=True)
    assert listing.returncode == 0, listing.stderr
    assert "data/backups/old.tar.gz" not in listing.stdout
    # remove a chave do repo (o tar não inclui scripts/) e não informa
    # BACKUP_SIGNING_PUBLIC_KEY: o restore deve usar o sidecar do archive
    (repo / "data" / "backups" / "old.tar.gz").unlink()
    (repo / "data" / "backups").rmdir()
    for p in (repo / "data").iterdir():
        p.unlink()
    e = dict(env)
    e.pop("BACKUP_SIGNING_PUBLIC_KEY", None)
    e["BACKUP_DIR"] = str(backups)
    r = _run(["bash", str(repo / "scripts" / "restore_worker_state.sh")], env=e)
    assert r.returncode == 0, r.stdout + r.stderr
    assert (repo / "data" / "sample.txt").is_file()


def _clean_data(repo: Path) -> None:
    for p in (repo / "data").iterdir():
        if p.is_dir():
            p.rmdir()
        else:
            p.unlink()


def test_restore_unsigned_requires_dest(tmp_path: Path) -> None:
    key, pub = _make_keyring(tmp_path)
    repo, backups, env = _make_repo(tmp_path)
    env["BACKUP_SIGNING_KEY"] = str(key)
    env["BACKUP_SIGNING_PUBLIC_KEY"] = str(pub)
    archive = _archive(repo, backups, env)
    _, sig = _sidecar_paths(archive)
    sig.unlink()
    _clean_data(repo)
    e = dict(env)
    e["BACKUP_ALLOW_UNSIGNED"] = "1"
    r = _run(["bash", str(repo / "scripts" / "restore_worker_state.sh"), str(archive)], env=e)
    assert r.returncode != 0
    assert "--dest" in (r.stdout + r.stderr)
    assert not (repo / "data" / "sample.txt").exists()


def test_restore_unsigned_to_dest(tmp_path: Path) -> None:
    key, pub = _make_keyring(tmp_path)
    repo, backups, env = _make_repo(tmp_path)
    env["BACKUP_SIGNING_KEY"] = str(key)
    env["BACKUP_SIGNING_PUBLIC_KEY"] = str(pub)
    archive = _archive(repo, backups, env)
    _, sig = _sidecar_paths(archive)
    sig.unlink()
    _clean_data(repo)
    staging = tmp_path / "staging"
    e = dict(env)
    e["BACKUP_ALLOW_UNSIGNED"] = "1"
    r = _run([
        "bash", str(repo / "scripts" / "restore_worker_state.sh"),
        "--allow-unsigned", "--dest", str(staging), str(archive),
    ], env=e)
    assert r.returncode == 0, r.stdout + r.stderr
    assert (staging / "data" / "sample.txt").is_file()
    assert not (repo / "data" / "sample.txt").exists()


def test_restore_signed_to_dest(tmp_path: Path) -> None:
    key, pub = _make_keyring(tmp_path)
    repo, backups, env = _make_repo(tmp_path)
    env["BACKUP_SIGNING_KEY"] = str(key)
    env["BACKUP_SIGNING_PUBLIC_KEY"] = str(pub)
    archive = _archive(repo, backups, env)
    _clean_data(repo)
    staging = tmp_path / "staging"
    r = _run([
        "bash", str(repo / "scripts" / "restore_worker_state.sh"),
        "--dest", str(staging), str(archive),
    ], env=env)
    assert r.returncode == 0, r.stdout + r.stderr
    assert (staging / "data" / "sample.txt").is_file()