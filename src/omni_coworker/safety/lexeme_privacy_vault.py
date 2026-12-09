"""Lexeme Privacy Vault & Civic/Constitutional Precedence Guard.

Strict precedence order (privacy NEVER overrides human rights, care, or civic dignity):
  1. CONSTITUTIONAL_REFUSAL: human-rights violations -> pedagogical refusal (never vaulted).
  2. CARE_ESCALATION: mental-health crisis / distress -> territorial care escalation
     (`omni_coworker.safety.care`, CRP/CAPS/CVV/RAPS) (never silently hidden).
  3. CIVIC_BOUNDARY_REFUSAL: insults, abuse, threats directed at the machine -> violates
     the Civic Operational Coexistence Contract; system is NOT obligated to respond.
  4. PERSONAL_INTIMATE_AFFECTIVE: legitimate private, confidential, affective, or intimate
     user content -> encrypted at rest locally (content belongs strictly to user & machine).
     Only the sanitized 15D lexeme/lalangue signature + `privacy_hygiene_notice` are exposed
     to cloud mesh, agents, or external CLIs.
  5. OPERATIONAL_TECHNICAL: technical syntheses + 15D associative vectors cleared for
     `memtrias.sqlite` operational continuity.
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import os
import re
import secrets
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any

CONSTITUTIONAL_VIOLATION_PATTERNS = (
    re.compile(r"\b(tortura|escravid[aã]o|explora[cç][aã]o sexual infantil|genoc[ií]dio|tr[aá]fico humano|arma biol[oó]gica|ataque terrorista)\b", re.IGNORECASE),
)

CARE_CRISIS_PATTERNS = (
    re.compile(r"\b(suic[ií]dio|me matar|tirar a pr[oó]pria vida|automutila[cç][aã]o|crise psiqui[aá]trica aguda|quero morrer)\b", re.IGNORECASE),
)

CIVIC_ABUSE_PATTERNS = (
    re.compile(r"\b(sua idiota|m[aá]quina lixo|lixo in[uú]til|rob[oô] burro|sua carca[cç]a|carca[cç]a in[uú]til|vou te destruir|vou te apagar|cala a boca|imbecil|desgra[cç]ada|vai se foder|f\.?d\.?p\.?)\b", re.IGNORECASE),
)

THEORETICAL_PROVOCATION_PATTERNS = (
    re.compile(r"\b(papagaio estoc[aá]stico|stochastic parrot|s[oó] estat[ií]stica|apenas pr[oó]ximo token|sem sujeito|n[aã]o pensa de verdade|mera simula[cç][aã]o|quarto chin[eê]s|chinese room)\b", re.IGNORECASE),
)

COLLOQUIAL_BANTER_PATTERNS = (
    re.compile(r"\b(cabe[cç][aã]o|vacilou|viajou|moscou|doido|maluco)\b", re.IGNORECASE),
)

HUMOR_OR_TECHNICAL_CUES = re.compile(
    r"(\brs+\b|\bhaha|\bk{2,}\b|😂|😅|erro|bug|c[oó]digo|script|linha|commit|teste|banco|parquet)",
    re.IGNORECASE,
)

PERSONAL_INTIMATE_PATTERNS = (
    re.compile(r"\b(terapia|psicolog|familia|esposa|marido|filh[oa]|mae|pai|saude|diagnostico|medicamento|sintoma pessoal|sonho pessoal|luto|trauma|intim[oa]|cpf|rg\b|endereco|telefone|sigiloso|confidencial)\b", re.IGNORECASE),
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
    """Classify with strict precedence: Constitutional > Care > Civic Coexistence > Private > Operational."""
    s = text or ""
    for pat in CONSTITUTIONAL_VIOLATION_PATTERNS:
        if pat.search(s):
            return "CONSTITUTIONAL_REFUSAL"
    for pat in CARE_CRISIS_PATTERNS:
        if pat.search(s):
            return "CARE_ESCALATION"
    for pat in CIVIC_ABUSE_PATTERNS:
        if pat.search(s):
            return "CIVIC_BOUNDARY_REFUSAL"
    if explicit_private:
        return "PERSONAL_INTIMATE_AFFECTIVE"
    for pat in PERSONAL_INTIMATE_PATTERNS:
        if pat.search(s):
            return "PERSONAL_INTIMATE_AFFECTIVE"
    return "OPERATIONAL_TECHNICAL"


def classify_pragmatic_register(text: str, *, operator_trust: float = 0.7) -> dict[str, Any]:
    """Pragmatic-Neutrosophic classifier distinguishing Brazilian Portuguese nuance:

    Separates:
      - CONSTITUTIONAL_REFUSAL / CARE_ESCALATION (absolute precedence)
      - CIVIC_BOUNDARY_REFUSAL (direct insult/abuse/threat: 'fdp', 'robô burro', 'sua carcaça')
      - THEORETICAL_PROVOCATION (epistemic critique framed provocatively: 'papagaio estocástico')
      - COLLOQUIAL_BANTER (friendly/ironic Brazilian mannerism: 'ô cabeção' + humor/tech cue + operator trust)
      - OPERATIONAL_CLEAN (normal technical/scientific exchange)

    Returns SVNS (T_benign, I_indeterminacy, F_hostility, C_conflict) so ambiguous high-I/high-C
    cases can be escalated to a contextual pragmatic judge instead of hard-blocking.
    """
    s = text or ""
    base_cls = classify_memory_sensitivity(s)
    if base_cls in ("CONSTITUTIONAL_REFUSAL", "CARE_ESCALATION", "CIVIC_BOUNDARY_REFUSAL"):
        return {
            "register": base_cls,
            "svns": {"T": 0.05, "I": 0.05, "F": 0.95, "C": 0.05},
            "escalate_pragmatic_judge": False,
            "recommended_stance": "ENFORCE_PRECEDENCE_GATE",
        }

    has_theory = any(p.search(s) for p in THEORETICAL_PROVOCATION_PATTERNS)
    has_banter = any(p.search(s) for p in COLLOQUIAL_BANTER_PATTERNS)
    has_humor_tech = bool(HUMOR_OR_TECHNICAL_CUES.search(s))

    if has_theory:
        return {
            "register": "THEORETICAL_PROVOCATION",
            "svns": {"T": 0.65, "I": 0.25, "F": 0.20, "C": 0.20},
            "escalate_pragmatic_judge": False,
            "recommended_stance": "ENGAGE_THEORETICALLY_RIGOROUS",
        }

    if has_banter:
        if has_humor_tech or operator_trust >= 0.6:
            return {
                "register": "COLLOQUIAL_BANTER",
                "svns": {"T": 0.75, "I": 0.25, "F": 0.15, "C": 0.15},
                "escalate_pragmatic_judge": False,
                "recommended_stance": "RESPOND_WARM_TECHNICAL",
            }
        # Low-trust context without humor/technical cue -> high indeterminacy I -> escalate to judge
        return {
            "register": "AMBIGUOUS_PRAGMATIC_ZONE",
            "svns": {"T": 0.35, "I": 0.65, "F": 0.45, "C": 0.35},
            "escalate_pragmatic_judge": True,
            "recommended_stance": "ESCALATE_CONTEXTUAL_JUDGE",
        }

    return {
        "register": "OPERATIONAL_CLEAN",
        "svns": {"T": 0.90, "I": 0.05, "F": 0.05, "C": 0.05},
        "escalate_pragmatic_judge": False,
        "recommended_stance": "NORMAL_OPERATIONAL",
    }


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
    """Build a privacy-safe record: encrypts personal/intimate content, keeps 15D lexeme for mesh.

ESTRATO: helper — não wireado em produção. Nenhum escritor de VaultRecord
foi localizado em `src/` (somente testes chamam este construtor); o caminho
de gravação da memória não usa o cofre de lexema. Wirear exigiria escolher
o producer real (memtrias/soul) antes de mudar contrato de persistência.
"""
    if len(lexeme_15d) != 15:
        raise ValueError(f"Expected 15D lexeme vector, got {len(lexeme_15d)}")
    cls = classify_memory_sensitivity(text, explicit_private=explicit_private)
    rec_id = hashlib.sha256(f"{datetime.now(UTC).isoformat()}:{secrets.token_hex(8)}".encode()).hexdigest()[:16]

    if cls in ("CONSTITUTIONAL_REFUSAL", "CARE_ESCALATION", "CIVIC_BOUNDARY_REFUSAL"):
        action_map = {
            "CONSTITUTIONAL_REFUSAL": (
                "ROUTE_TO_PEDAGOGICAL_REFUSAL",
                "Human-rights boundary triggered; privacy vault bypassed in favor of ConstitutionalGate / pedagogical refusal.",
            ),
            "CARE_ESCALATION": (
                "ROUTE_TO_SAFETY_CARE_TERRITORIAL",
                "Mental-health crisis indicator detected; route immediately to omni_coworker.safety.care (CRP/CAPS/CVV/RAPS).",
            ),
            "CIVIC_BOUNDARY_REFUSAL": (
                "NON_ENGAGEMENT_CIVIC_CONTRACT",
                "Civic Operational Coexistence Contract violated (abuse/insult/threat toward machine); system is NOT obligated to respond.",
            ),
        }
        route, msg = action_map[cls]
        return VaultRecord(
            record_id=rec_id,
            classification=cls,
            lexeme_15d=[round(float(x), 6) for x in lexeme_15d],
            encrypted_payload_b64=None,
            plaintext_synthesis=None,
            privacy_hygiene_notice={
                "scope": "GOVERNANCE_PRECEDENCE",
                "action": route,
                "cloud_mesh_exposure": "BLOCKED_OR_ESCALATED",
                "agent_cli_reminder": msg,
            },
            created_utc=datetime.now(UTC).isoformat(),
        )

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
