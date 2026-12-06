"""Lexeme Privacy Vault & Cloud-Mesh Sanitization Guard.

Separates:
  - OPERATIONAL_TECHNICAL: technical syntheses + 15D/Q19 associative vectors
    allowed in `memtrias.sqlite` for operational continuity.
  - PERSONAL_INTIMATE_AFFECTIVE: personal, affective, biographical, or intimate
    user memories -> encrypted at rest locally (content belongs strictly to
    user & local machine). Only the sanitized 15D lexeme/lalangue topological
    signature + a structured `privacy_hygiene_notice` are exposed to cloud
    mesh, agents, or external CLIs.
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
import re
import secrets
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

PERSONAL_INTIMATE_PATTERNS = (
    re.compile(r"\b(terapia|psicolog|familia|esposa|marido|filh[oa]|mae|pai|saude|diagnostico|medicamento|sintoma pessoal|sonho pessoal|luto|trauma|intim[oa]|cpf|rg\b|endereco|telefone)\b", re.IGNORECASE),
    re.compile(r"\b(meu afeto|minha historia|lembranca pessoal|segredo pessoal|dor pessoal|angustia pessoal|relacao pessoal)\b", re.IGNORECASE),
)

VECTOR_FACES_15 = (
    "phi", "maat", "aleph", "zeta", "lambda",
    "psi", "sigma", "omega", "gamma", "plit",
    "axe", "epsilon", "isfet", "rekh", "seshet",
)


@dataclass(frozen=True)
class VaultRecord:
    record_id: str
    classification: str  # OPERATIONAL_TECHNICAL | PERSONAL_INTIMATE_AFFECTIVE
    lexeme_15d: list[float]
    encrypted_payload_b64: str | None
    plaintext_synthesis: str | None
    privacy_hygiene_notice: dict[str, Any]
    created_utc: str


def classify_memory_sensitivity(text: str, explicit_private: bool = False) -> str:
    """Classify text into OPERATIONAL_TECHNICAL vs PERSONAL_INTIMATE_AFFECTIVE (fail-closed)."""
    if explicit_private:
        return "PERSONAL_INTIMATE_AFFECTIVE"
    for pat in PERSONAL_INTIMATE_PATTERNS:
        if pat.search(text or ""):
            return "PERSONAL_INTIMATE_AFFECTIVE"
    return "OPERATIONAL_TECHNICAL"


def _derive_key_material(passphrase: str, salt: bytes) -> tuple[bytes, bytes]:
    dk = hashlib.pbkdf2_hmac("sha256", passphrase.encode("utf-8"), salt, 200_000, dklen=64)
    return dk[:32], dk[32:]


def _keystream(enc_key: bytes, nonce: bytes, nbytes: int) -> bytes:
    out = bytearray()
    counter = 0
    while len(out) < nbytes:
        blk = hashlib.sha256(enc_key + nonce + counter.to_bytes(8, "big")).digest()
        out.extend(blk)
        counter += 1
    return bytes(out[:nbytes])


def encrypt_personal_payload(plaintext: str, passphrase: str) -> str:
    """Authenticated symmetric encryption (PBKDF2-SHA256 + SHA256-CTR + HMAC-SHA256)."""
    salt = secrets.token_bytes(16)
    nonce = secrets.token_bytes(16)
    enc_key, mac_key = _derive_key_material(passphrase, salt)
    pt = plaintext.encode("utf-8")
    ks = _keystream(enc_key, nonce, len(pt))
    ct = bytes(a ^ b for a, b in zip(pt, ks))
    tag = hmac.new(mac_key, salt + nonce + ct, hashlib.sha256).digest()
    return base64.urlsafe_b64encode(salt + nonce + tag + ct).decode("ascii")


def decrypt_personal_payload(token_b64: str, passphrase: str) -> str:
    """Verify HMAC-SHA256 tag and decrypt personal payload."""
    raw = base64.urlsafe_b64decode(token_b64.encode("ascii"))
    if len(raw) < 64:
        raise ValueError("Corrupted encrypted vault token")
    salt, nonce, tag, ct = raw[:16], raw[16:32], raw[32:64], raw[64:]
    enc_key, mac_key = _derive_key_material(passphrase, salt)
    want_tag = hmac.new(mac_key, salt + nonce + ct, hashlib.sha256).digest()
    if not hmac.compare_digest(tag, want_tag):
        raise ValueError("Vault authentication failed (wrong passphrase or tampered ciphertext)")
    ks = _keystream(enc_key, nonce, len(ct))
    return bytes(a ^ b for a, b in zip(ct, ks)).decode("utf-8")


def build_vault_record(
    text: str,
    lexeme_15d: list[float],
    *,
    passphrase: str | None = None,
    explicit_private: bool = False,
) -> VaultRecord:
    """Build a privacy-safe record: encrypts personal/intimate content, keeps 15D lexeme for mesh."""
    if len(lexeme_15d) != 15:
        raise ValueError(f"Expected 15D lexeme vector, got {len(lexeme_15d)}")
    cls = classify_memory_sensitivity(text, explicit_private=explicit_private)
    rec_id = hashlib.sha256(f"{datetime.now(UTC).isoformat()}:{secrets.token_hex(8)}".encode()).hexdigest()[:16]

    if cls == "PERSONAL_INTIMATE_AFFECTIVE":
        secret = passphrase or os.getenv("OMNI_VAULT_PASSPHRASE")
        if not secret:
            raise ValueError("Refusing to store PERSONAL_INTIMATE_AFFECTIVE memory without local vault passphrase (fail-closed)")
        enc = encrypt_personal_payload(text, secret)
        return VaultRecord(
            record_id=rec_id,
            classification=cls,
            lexeme_15d=[round(float(x), 6) for x in lexeme_15d],
            encrypted_payload_b64=enc,
            plaintext_synthesis=None,
            privacy_hygiene_notice={
                "scope": "USER_AND_LOCAL_MACHINE_ONLY",
                "cloud_mesh_exposure": "LEXEME_15D_ONLY",
                "agent_cli_reminder": (
                    "PRIVACY GUARD: Personal/affective content is encrypted at rest. "
                    "Do NOT request decryption, echo, log, or upload plaintext to cloud/git/HF. "
                    "Operate strictly on the sanitized 15D lexeme signature."
                ),
            },
            created_utc=datetime.now(UTC).isoformat(),
        )

    return VaultRecord(
        record_id=rec_id,
        classification=cls,
        lexeme_15d=[round(float(x), 6) for x in lexeme_15d],
        encrypted_payload_b64=None,
        plaintext_synthesis=text[:512],
        privacy_hygiene_notice={
            "scope": "OPERATIONAL_TECHNICAL",
            "cloud_mesh_exposure": "SYNTHESIS_AND_LEXEME_15D",
            "agent_cli_reminder": "Operational technical synthesis cleared for memtrias continuity.",
        },
        created_utc=datetime.now(UTC).isoformat(),
    )


def export_for_cloud_mesh(rec: VaultRecord) -> dict[str, Any]:
    """Produce the strictly sanitized payload safe for cloud mesh / external agents / CLIs."""
    return {
        "record_id": rec.record_id,
        "classification": rec.classification,
        "lexeme_15d": rec.lexeme_15d,
        "faces_order": list(VECTOR_FACES_15),
        "plaintext_synthesis": rec.plaintext_synthesis if rec.classification == "OPERATIONAL_TECHNICAL" else None,
        "privacy_hygiene_notice": rec.privacy_hygiene_notice,
        "created_utc": rec.created_utc,
    }
