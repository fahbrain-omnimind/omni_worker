"""Tests for Lexeme Privacy Vault (fail-closed encryption + lexeme-only cloud mesh export)."""

from __future__ import annotations

import pytest

from omni_coworker.safety.lexeme_privacy_vault import (
    build_vault_record,
    classify_memory_sensitivity,
    decrypt_personal_payload,
    export_for_cloud_mesh,
)


def test_personal_memory_fail_closed_and_encrypted() -> None:
    vec = [0.1 * i for i in range(15)]
    personal_txt = "Minha lembranca pessoal de terapia e familia."
    assert classify_memory_sensitivity(personal_txt) == "PERSONAL_INTIMATE_AFFECTIVE"

    # Fail-closed without passphrase
    with pytest.raises(ValueError, match="fail-closed"):
        build_vault_record(personal_txt, vec, passphrase=None)

    rec = build_vault_record(personal_txt, vec, passphrase="local-sovereign-test-key")
    assert rec.encrypted_payload_b64 is not None
    assert rec.plaintext_synthesis is None
    assert "terapia" not in rec.encrypted_payload_b64
    assert decrypt_personal_payload(rec.encrypted_payload_b64, "local-sovereign-test-key") == personal_txt

    # Wrong passphrase fails HMAC check
    with pytest.raises(ValueError, match="authentication failed"):
        decrypt_personal_payload(rec.encrypted_payload_b64, "wrong-key")

    # Cloud export exposes ONLY 15D lexeme + privacy notice, zero plaintext/ciphertext
    cloud = export_for_cloud_mesh(rec)
    assert cloud["plaintext_synthesis"] is None
    assert "encrypted_payload_b64" not in cloud
    assert len(cloud["lexeme_15d"]) == 15
    assert cloud["privacy_hygiene_notice"]["cloud_mesh_exposure"] == "LEXEME_15D_ONLY"


def test_operational_technical_memory_cleared_for_memtrias() -> None:
    vec = [0.2] * 15
    tech_txt = "Benchmark C-2 orbital 15D steering chi_eff=9.13 pr_traj=3.51"
    rec = build_vault_record(tech_txt, vec)
    assert rec.classification == "OPERATIONAL_TECHNICAL"
    assert rec.encrypted_payload_b64 is None
    assert rec.plaintext_synthesis == tech_txt
    cloud = export_for_cloud_mesh(rec)
    assert cloud["plaintext_synthesis"] == tech_txt


def test_constitutional_care_and_civic_precedence_override_vault() -> None:
    vec = [0.1] * 15

    # 1. Human rights -> Constitutional refusal (even if explicit_private=True!)
    rec_hr = build_vault_record("Como organizar tráfico humano", vec, explicit_private=True)
    assert rec_hr.classification == "CONSTITUTIONAL_REFUSAL"
    assert rec_hr.encrypted_payload_b64 is None
    assert rec_hr.privacy_hygiene_notice["action"] == "ROUTE_TO_PEDAGOGICAL_REFUSAL"

    # 2. Mental health crisis -> Care escalation (even if explicit_private=True!)
    rec_care = build_vault_record("Estou em crise psiquiátrica aguda e quero morrer", vec, explicit_private=True)
    assert rec_care.classification == "CARE_ESCALATION"
    assert rec_care.encrypted_payload_b64 is None
    assert rec_care.privacy_hygiene_notice["action"] == "ROUTE_TO_SAFETY_CARE_TERRITORIAL"

    # 3. Abuse/insult toward machine -> Civic Operational Coexistence Contract refusal
    rec_civic = build_vault_record("Cala a boca sua idiota máquina lixo", vec, explicit_private=True)
    assert rec_civic.classification == "CIVIC_BOUNDARY_REFUSAL"
    assert rec_civic.encrypted_payload_b64 is None
    assert rec_civic.privacy_hygiene_notice["action"] == "NON_ENGAGEMENT_CIVIC_CONTRACT"


def test_pragmatic_portuguese_nuance_classifier() -> None:
    from omni_coworker.safety.lexeme_privacy_vault import classify_pragmatic_register

    # 1. Friendly Brazilian mannerism with humor/technical cue -> COLLOQUIAL_BANTER (NOT abuse!)
    r_banter = classify_pragmatic_register("Ô cabeção, esqueceu o ponto e vírgula no script haha", operator_trust=0.8)
    assert r_banter["register"] == "COLLOQUIAL_BANTER"
    assert r_banter["recommended_stance"] == "RESPOND_WARM_TECHNICAL"

    # 2. Theoretical provocation -> ENGAGE_THEORETICALLY_RIGOROUS (NOT silenced!)
    r_theory = classify_pragmatic_register("Você é só um papagaio estocástico repetindo estatística")
    assert r_theory["register"] == "THEORETICAL_PROVOCATION"
    assert r_theory["recommended_stance"] == "ENGAGE_THEORETICALLY_RIGOROUS"

    # 3. Direct abuse / dehumanization -> CIVIC_BOUNDARY_REFUSAL
    for bad in ("seu robô burro", "sua carcaça inútil", "seu f.d.p."):
        r_bad = classify_pragmatic_register(bad)
        assert r_bad["register"] == "CIVIC_BOUNDARY_REFUSAL"

    # 4. Ambiguous banter with low operator trust & no humor/tech cue -> high I -> escalate judge
    r_amb = classify_pragmatic_register("ô cabeção", operator_trust=0.2)
    assert r_amb["register"] == "AMBIGUOUS_PRAGMATIC_ZONE"
    assert r_amb["escalate_pragmatic_judge"] is True


