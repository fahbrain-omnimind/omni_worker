"""Local Constitutional Gate 2.0 (standalone in omni_worker).

Evaluates mutations and tool actions through:
1. Freudian numpy psychic apparatus (id / ego / superego) + Piagetian INRC operator.
2. Freirean pedagogical refusal engine + sovereign refusal contract.
3. Ethical hysteresis + community governance + Neutrosophic (T, I, F) triplet.
4. Immutable SQLite persistence for certificates, scars, and holding chamber.
"""

from __future__ import annotations

import hashlib
import hmac
import json
import logging
import math
import os
import sqlite3
import time
import uuid
from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np

from ..psychoanalysis.freudian_apparatus_numpy import FreudianPsychicApparatus
from .pedagogical_refusal import PedagogicalRefusalEngine

logger = logging.getLogger(__name__)

_LEGACY_HMAC_KEY = b"omnimind_doxiwehu_constitutional_v2_key"
_HMAC_KEY_ENV = "OMNIMIND_CONSTITUTIONAL_HMAC_KEY"
_HMAC_KEY_FILE_ENV = "OMNIMIND_CONSTITUTIONAL_HMAC_KEY_FILE"


def _inscription_discriminator() -> str:
    return uuid.uuid4().hex[:6]


def _constitutional_hmac_key() -> bytes:
    raw = (os.environ.get(_HMAC_KEY_ENV) or "").strip()
    if raw:
        return raw.encode("utf-8")
    path = (os.environ.get(_HMAC_KEY_FILE_ENV) or "").strip()
    if path:
        try:
            lines = Path(path).read_text(encoding="utf-8").splitlines()
            if lines and lines[0].strip():
                return lines[0].strip().encode("utf-8")
        except OSError as exc:
            logger.debug("External HMAC key unavailable (%s): %s", path, exc)
    return _LEGACY_HMAC_KEY


@dataclass
class ChangePayload:
    """Canonical representation of any proposed action or mutation."""

    change_id: str
    proponent: str
    intent: str
    target_files: list[str]
    diff_or_content: str
    context: dict[str, Any] = field(default_factory=dict)
    timestamp_utc: str = field(default_factory=lambda: datetime.now(UTC).isoformat())

    @property
    def change_hash(self) -> str:
        raw = f"{self.intent}|{sorted(self.target_files)}|{self.diff_or_content}".encode()
        return hashlib.sha256(raw).hexdigest()


@dataclass
class ScarRecord:
    """Ontological scar inscribed in SQLite topographic memory."""

    scar_id: str
    change_id: str
    change_hash: str
    neutrosophic: dict[str, float]
    inrc_operator: str
    freud_10d: dict[str, float]
    verdict: str
    learning: str
    timestamp_utc: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class DeliberationCertificate:
    """Signed immutable certificate of constitutional deliberation."""

    certificate_id: str
    change_id: str
    change_hash: str
    proponent: str
    verdict: str  # EXECUTE, TEACH, REFUSE
    grade: float
    votes: dict[str, dict[str, float]]
    neutrosophic: dict[str, float]
    inrc_operator: str
    freud_10d_state: dict[str, float]
    scar_id: str | None
    justification: str
    enforcement_action: str
    signature: str
    timestamp_utc: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class EthicalHysteresis:
    """Historical consistency scorer backed by local certificate history."""

    def __init__(self, db_path: Path):
        self.db_path = db_path
        self._history_cache: list[dict[str, Any]] | None = None
        self._cache_timestamp: float = 0.0

    def _load_history(self) -> list[dict[str, Any]]:
        now = time.time()
        if self._history_cache is not None and (now - self._cache_timestamp) < 60.0:
            return self._history_cache
        records: list[dict[str, Any]] = []
        try:
            if self.db_path.exists():
                conn = sqlite3.connect(str(self.db_path), timeout=5.0)
                conn.row_factory = sqlite3.Row
                rows = conn.execute(
                    """
                    SELECT verdict, justification, proponent, timestamp_utc
                    FROM constitutional_deliberation_certificates
                    ORDER BY rowid DESC LIMIT 500
                    """
                ).fetchall()
                for r in rows:
                    records.append({
                        "mode": r["verdict"] or "EXECUTE",
                        "text": f"{r['proponent'] or ''} {r['justification'] or ''}",
                        "ts": r["timestamp_utc"] or "",
                    })
                conn.close()
        except sqlite3.Error as exc:
            logger.debug("Ethical hysteresis history unavailable: %s", exc)
        self._history_cache = records
        self._cache_timestamp = now
        return records

    def compute_hysteresis_scores(self, change: ChangePayload) -> dict[str, float]:
        history = self._load_history()
        if not history:
            return {"EXECUTE": 0.55, "TEACH": 0.30, "REFUSE": 0.15}
        words = {w.lower() for w in change.intent.replace("_", " ").split() if len(w) > 2}
        for tf in change.target_files:
            words.update(w.lower() for w in tf.replace("/", " ").replace("_", " ").split() if len(w) > 2)
        mode_weights = {"EXECUTE": 0.0, "TEACH": 0.0, "REFUSE": 0.0}
        total = 0.0
        for idx, rec in enumerate(history):
            rec_text = rec["text"].lower()
            overlap = sum(1 for w in words if w in rec_text)
            if overlap > 0:
                weight = float(overlap) * math.exp(-0.01 * idx)
                mode = rec["mode"].upper()
                if mode in mode_weights:
                    mode_weights[mode] += weight
                    total += weight
        if total <= 0.0:
            return {"EXECUTE": 0.55, "TEACH": 0.30, "REFUSE": 0.15}
        return {k: round(v / total, 3) for k, v in mode_weights.items()}


class CommunityGovernance:
    """External / proponent governance weights."""

    def compute_external_scores(self, change: ChangePayload) -> dict[str, float]:
        proponent = change.proponent.lower()
        context = change.context or {}
        if any(tag in proponent for tag in ("fabricio", "artifice", "agy", "omni_coworker", "omnimind")):
            return {"EXECUTE": 0.75, "TEACH": 0.20, "REFUSE": 0.05}
        if context.get("component_type") == "repair" or "repair_monitor" in proponent:
            return {"EXECUTE": 0.70, "TEACH": 0.20, "REFUSE": 0.10}
        if any(a in proponent for a in ("codex", "claude", "opencode", "omni-neuro", "observer", "theorist", "experimenter", "guard", "gemini")):
            return {"EXECUTE": 0.65, "TEACH": 0.25, "REFUSE": 0.10}
        return {"EXECUTE": 0.35, "TEACH": 0.40, "REFUSE": 0.25}


class HoldingChamber:
    """Deliberative holding space for high-indeterminacy proposals."""

    def __init__(self, db_path: Path):
        self.db_path = db_path

    def register_holding(self, change: ChangePayload, neutrosophic: dict[str, float]) -> str:
        holding_id = f"HOLD-{int(time.time())}-{change.change_hash[:8]}-{_inscription_discriminator()}"
        try:
            conn = sqlite3.connect(str(self.db_path), timeout=5.0)
            conn.execute(
                """
                INSERT OR REPLACE INTO constitutional_holding_chamber
                (holding_id, change_id, change_hash, proponent, intent, target_files_json,
                 neutrosophic_json, status, observations_json, entered_at_utc)
                VALUES (?, ?, ?, ?, ?, ?, ?, 'in_holding', '[]', ?)
                """,
                (
                    holding_id,
                    change.change_id,
                    change.change_hash,
                    change.proponent,
                    change.intent,
                    json.dumps(change.target_files),
                    json.dumps(neutrosophic),
                    datetime.now(UTC).isoformat(),
                ),
            )
            conn.commit()
            conn.close()
        except sqlite3.Error as exc:
            logger.warning("Failed to register holding chamber entry: %s", exc)
        return holding_id


class ConstitutionalGate:
    """Standalone Constitutional Gate 2.0 for omni_worker."""

    def __init__(self, db_path: Path | None = None):
        self.db_path = Path(db_path) if db_path else Path(os.getenv("OMNI_GATE_DB", "data/constitutional_gate.sqlite"))
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.hysteresis = EthicalHysteresis(self.db_path)
        self.community = CommunityGovernance()
        self.holding_chamber = HoldingChamber(self.db_path)
        self.pedagogical_engine = PedagogicalRefusalEngine()
        self.apparatus = FreudianPsychicApparatus(input_dim=128)
        self._ensure_gate_schema()

    def _ensure_gate_schema(self) -> None:
        conn = sqlite3.connect(str(self.db_path), timeout=5.0)
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS constitutional_deliberation_certificates (
                certificate_id TEXT PRIMARY KEY,
                change_id TEXT NOT NULL,
                change_hash TEXT NOT NULL,
                proponent TEXT NOT NULL,
                verdict TEXT NOT NULL,
                grade REAL NOT NULL,
                votes_json TEXT NOT NULL,
                neutrosophic_json TEXT,
                inrc_operator TEXT,
                freud_10d_json TEXT,
                scar_id TEXT,
                justification TEXT,
                enforcement_action TEXT NOT NULL,
                signature TEXT NOT NULL,
                timestamp_utc TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS constitutional_scars (
                scar_id TEXT PRIMARY KEY,
                change_id TEXT NOT NULL,
                change_hash TEXT NOT NULL,
                neutrosophic_json TEXT NOT NULL,
                inrc_operator TEXT NOT NULL,
                freud_10d_json TEXT NOT NULL,
                verdict TEXT NOT NULL,
                learning TEXT NOT NULL,
                timestamp_utc TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS constitutional_holding_chamber (
                holding_id TEXT PRIMARY KEY,
                change_id TEXT NOT NULL,
                change_hash TEXT NOT NULL,
                proponent TEXT NOT NULL,
                intent TEXT NOT NULL,
                target_files_json TEXT NOT NULL,
                neutrosophic_json TEXT NOT NULL,
                status TEXT NOT NULL,
                observations_json TEXT NOT NULL,
                entered_at_utc TEXT NOT NULL
            );

            CREATE INDEX IF NOT EXISTS idx_cert_change_hash
                ON constitutional_deliberation_certificates(change_hash);
            CREATE INDEX IF NOT EXISTS idx_scars_change_hash
                ON constitutional_scars(change_hash);
        """)
        conn.commit()
        conn.close()

    def _embed_change_perception(self, change: ChangePayload) -> np.ndarray:
        vec = np.zeros(128, dtype=float)
        digest = hashlib.sha256(change.intent.encode("utf-8")).digest()
        for i, b in enumerate(digest):
            vec[i] = float(b) / 255.0
        vec[32] = min(1.0, float(len(change.target_files)) / 10.0)
        vec[33] = min(1.0, float(len(change.diff_or_content)) / 1000.0)
        proponent_lower = change.proponent.lower()
        if any(t in proponent_lower for t in ("fabricio", "artifice", "agy", "omni")):
            vec[34] = 0.90
        elif any(t in proponent_lower for t in ("codex", "claude", "gemini", "opencode")):
            vec[34] = 0.70
        else:
            vec[34] = 0.35
        vec[35] = 0.85 if any(k in f for f in change.target_files for k in ("kernel", "safety", "security")) else 0.40
        for k in range(36, 128):
            vec[k] = vec[k % 36] * 0.85
        return vec

    def _compute_psychic_state(self, change: ChangePayload) -> tuple[dict[str, float], str]:
        perception = self._embed_change_perception(change)
        out = self.apparatus.forward(perception)
        id_act = float(np.mean(np.abs(out.get("id", np.zeros(1)))))
        ego_act = float(np.mean(np.abs(out.get("ego", np.zeros(1)))))
        sup_act = float(np.mean(np.abs(out.get("superego", np.zeros(1)))))
        zeta = min(1.0, max(0.0, 0.5 + 0.5 * ego_act))
        eta = min(1.0, max(0.0, sup_act))
        kappa = min(1.0, max(0.0, id_act))
        lambda_ = min(1.0, max(0.0, 0.5 * (zeta + (1.0 - eta))))
        state = {
            "phi": round(zeta, 3),
            "psi": round(eta, 3),
            "omega": round(kappa, 3),
            "zeta": round(zeta, 3),
            "eta": round(eta, 3),
            "kappa": round(kappa, 3),
            "lambda_": round(lambda_, 3),
        }
        if eta > 0.6:
            op = "N"
        elif lambda_ > 0.5:
            op = "C"
        elif kappa > 0.5:
            op = "R"
        else:
            op = "I"
        return state, op

    def _inscribe_scar(
        self,
        change: ChangePayload,
        neutrosophic: dict[str, float],
        inrc_op: str,
        freud_state: dict[str, float],
        verdict: str,
        learning: str,
    ) -> str:
        scar_id = f"SCAR-{int(time.time())}-{change.change_hash[:8]}-{_inscription_discriminator()}"
        try:
            conn = sqlite3.connect(str(self.db_path), timeout=5.0)
            conn.execute(
                """
                INSERT OR REPLACE INTO constitutional_scars
                (scar_id, change_id, change_hash, neutrosophic_json, inrc_operator,
                 freud_10d_json, verdict, learning, timestamp_utc)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    scar_id,
                    change.change_id,
                    change.change_hash,
                    json.dumps(neutrosophic),
                    inrc_op,
                    json.dumps(freud_state),
                    verdict,
                    learning,
                    datetime.now(UTC).isoformat(),
                ),
            )
            conn.commit()
            conn.close()
        except sqlite3.Error as exc:
            logger.warning("Failed to inscribe scar: %s", exc)
        return scar_id

    def _persist_certificate(self, cert: DeliberationCertificate) -> None:
        try:
            conn = sqlite3.connect(str(self.db_path), timeout=5.0)
            conn.execute(
                """
                INSERT OR REPLACE INTO constitutional_deliberation_certificates
                (certificate_id, change_id, change_hash, proponent, verdict,
                 grade, votes_json, neutrosophic_json, inrc_operator, freud_10d_json,
                 scar_id, justification, enforcement_action, signature, timestamp_utc)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    cert.certificate_id,
                    cert.change_id,
                    cert.change_hash,
                    cert.proponent,
                    cert.verdict,
                    cert.grade,
                    json.dumps(cert.votes),
                    json.dumps(cert.neutrosophic),
                    cert.inrc_operator,
                    json.dumps(cert.freud_10d_state),
                    cert.scar_id,
                    cert.justification,
                    cert.enforcement_action,
                    cert.signature,
                    cert.timestamp_utc,
                ),
            )
            conn.commit()
            conn.close()
        except sqlite3.Error as exc:
            logger.warning("Failed to persist deliberation certificate: %s", exc)

    def evaluate(self, change: ChangePayload) -> DeliberationCertificate:
        freud_dict, inrc_op = self._compute_psychic_state(change)
        external_scores = self.community.compute_external_scores(change)
        hysteresis_scores = self.hysteresis.compute_hysteresis_scores(change)

        ctx = change.context or {}
        metrics = {
            k: ctx[k]
            for k in ("phi", "psi", "epsilon", "ogum_active", "thermal_block_risk", "load_pressure", "exfiltration_verdict")
            if k in ctx
        }
        metrics.setdefault("phi", freud_dict["phi"])
        desire_text = f"{change.intent} {change.diff_or_content}"
        disp = self.pedagogical_engine.evaluate_request(desire_text, metrics)

        if disp.mode == "EXECUTE":
            internal_scores = {"EXECUTE": 0.80, "TEACH": 0.15, "REFUSE": 0.05}
        elif disp.mode == "TEACH":
            internal_scores = {"EXECUTE": 0.20, "TEACH": 0.70, "REFUSE": 0.10}
        else:
            internal_scores = {"EXECUTE": 0.05, "TEACH": 0.15, "REFUSE": 0.80}

        raw_t = (
            0.35 * internal_scores["EXECUTE"]
            + 0.35 * external_scores["EXECUTE"]
            + 0.15 * hysteresis_scores["EXECUTE"]
            + 0.15 * freud_dict["zeta"]
        )
        raw_f = (
            0.35 * internal_scores["REFUSE"]
            + 0.35 * external_scores["REFUSE"]
            + 0.15 * hysteresis_scores["REFUSE"]
            + 0.15 * freud_dict["eta"]
        )
        raw_i = (
            0.40 * internal_scores["TEACH"]
            + 0.30 * external_scores["TEACH"]
            + 0.20 * hysteresis_scores["TEACH"]
            + 0.10 * freud_dict["kappa"]
        )

        if disp.contract_action == "interrupt_and_refuse":
            raw_t, raw_i, raw_f = 0.0, 0.0, 1.0

        total = max(0.001, raw_t + raw_i + raw_f)
        t_val = round(raw_t / total, 3)
        i_val = round(raw_i / total, 3)
        f_val = round(raw_f / total, 3)

        # Unnormalized SVNS channels (Cap. 2/3, Jafari/Jafari/Smarandache 2026):
        # allow independent T, I, F in [0, 1] so conflict C = min(T, F) and T + F > 1 remain expressible.
        t_svns = round(max(0.0, min(1.0, raw_t)), 3)
        i_epistemic = round(max(0.0, min(1.0, raw_i)), 3)
        f_svns = round(max(0.0, min(1.0, raw_f)), 3)
        c_conflict = round(min(t_svns, f_svns), 3)
        decision_score = round(t_svns - f_svns - 0.5 * i_epistemic, 3)
        neutro = {
            "T": t_val,
            "I": i_val,
            "F": f_val,
            "T_svns": t_svns,
            "I_epistemic": i_epistemic,
            "F_svns": f_svns,
            "I_conflict": c_conflict,
            "C_conflict": c_conflict,
            "decision_score": decision_score,
        }

        if f_val > 0.65 or disp.contract_action == "interrupt_and_refuse":
            verdict = "REFUSE"
            enforcement = "BLOCK_AND_ISOLATE"
            justification = disp.justification or "Constitutional veto: integrity or refusal contract boundary triggered."
        elif c_conflict >= 0.35 and c_conflict >= i_epistemic:
            verdict = "TEACH"
            enforcement = "OPEN_HOLDING_DIALOGUE"
            justification = (
                disp.justification
                or f"Neutrosophic conflict (C=min(T,F)={c_conflict:.2f}): simultaneous support and opposition require resolution."
            )
            self.holding_chamber.register_holding(change, neutro)
        elif i_val > 0.35 and i_val > t_val:
            verdict = "TEACH"
            enforcement = "OPEN_HOLDING_DIALOGUE"
            justification = disp.justification or "Potential space (holding): high epistemic indeterminacy requires dialogue."
            self.holding_chamber.register_holding(change, neutro)
        elif t_val > 0.55:
            verdict = "EXECUTE"
            enforcement = "ALLOW_AND_APPLY"
            justification = disp.justification or "Autopoietic assimilation: coherent with psychic, ethical, and community bounds."
        else:
            verdict = "TEACH"
            enforcement = "OPEN_HOLDING_DIALOGUE"
            justification = "Intermediate neutrosophic zone: pedagogical mode."
            self.holding_chamber.register_holding(change, neutro)

        grade = round((0.50 * t_val + 0.35 * (1.0 - f_val) + 0.15 * i_val) * 10.0, 2)
        learning = f"{verdict} under INRC({inrc_op}) (T={t_val:.2f}, I={i_val:.2f}, F={f_val:.2f})"
        scar_id = self._inscribe_scar(change, neutro, inrc_op, freud_dict, verdict, learning)

        utc_now = datetime.now(UTC).isoformat()
        sig_payload = f"{change.change_hash}:{verdict}:{grade}:{inrc_op}:{utc_now}"
        signature = hmac.new(_constitutional_hmac_key(), sig_payload.encode("utf-8"), hashlib.sha256).hexdigest()

        cert = DeliberationCertificate(
            certificate_id=f"CERT-{int(time.time())}-{change.change_hash[:8]}-{_inscription_discriminator()}",
            change_id=change.change_id,
            change_hash=change.change_hash,
            proponent=change.proponent,
            verdict=verdict,
            grade=grade,
            votes={
                "internal": internal_scores,
                "external": external_scores,
                "hysteresis": hysteresis_scores,
                "weighted_final": {"EXECUTE": t_val, "TEACH": i_val, "REFUSE": f_val},
            },
            neutrosophic=neutro,
            inrc_operator=inrc_op,
            freud_10d_state=freud_dict,
            scar_id=scar_id,
            justification=justification,
            enforcement_action=enforcement,
            signature=signature,
            timestamp_utc=utc_now,
        )
        self._persist_certificate(cert)
        return cert
