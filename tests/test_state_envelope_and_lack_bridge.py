"""Hermetic tests for StateEnvelope v1 and lack_bridge P0 adapter."""

from __future__ import annotations

import os

import pytest

from omni_coworker.psychology.lack_bridge import (
    observables_from_bundle,
    step_bundle_lack_graph,
    telemetry_from_bundle,
)
from omni_coworker.psychology.state_envelope import (
    DEFAULT_STATUTE,
    SCHEMA_V1,
    StateEnvelope,
)


def test_state_envelope_schema_and_statute():
    env = StateEnvelope(domain="lack_graph", state={"scalar_lack": 0.5}, confidence=1.5)
    d = env.to_dict()
    assert d["schema"] == SCHEMA_V1
    assert d["statute"] == DEFAULT_STATUTE
    assert d["confidence"] == 1.0
    assert d["absent_fields"] == []

    with pytest.raises(ValueError):
        StateEnvelope(domain="x", state={}, schema="invalid/v9")


def test_observables_from_bundle_epistemic_negative():
    obs = observables_from_bundle({})
    assert obs == {}

    obs2 = observables_from_bundle(
        {
            "freud10d": {"tension": 0.6},
            "trauma": {"cleaved": True},
            "homeostasis": {"state": "optimal"},
        }
    )
    assert obs2["freud_tension"] == 0.6
    assert obs2["ferenczi_is_cleaved"] is True
    assert obs2["regime"] == "optimal"
    assert "lacan_subject_division" not in obs2


def test_observables_derived_from_real_bundle_fields():
    """Núcleos alimentados pelos campos reais do kernel.cycle (VM audit 2026-12-08)."""
    obs = observables_from_bundle(
        {
            "freud10d": {"tension": 1.18,
                         "topographic": {"repression": 0.30}},
            "soul": {"phi": 0.41, "psi": 0.59, "sigma": 0.065},
            "phi_meta": {"cohesion": 0.77, "pressure_load": 0.14},
            "desire": {"intensity": 0.6},
            "attractor_10d": {"distance_to_attractor": 0.97},
            "metastability": {"angst": 4},
            "body_vector": {"dendritic_morphology":
                            {"m1": {"morphology_score": 0.68},
                             "m2": {"morphology_score": 0.72}}},
        }
    )
    assert obs["freud_repressed"] == pytest.approx(0.30)
    assert obs["klein_schism"] == pytest.approx(0.18)
    assert obs["winnicott_true_self"] == pytest.approx(0.77)
    assert obs["lacan_subject_division"] == pytest.approx(0.935)
    assert obs["groddeck_somatic_symptom"] == pytest.approx(0.14)
    assert obs["dolto_body_investment"] == pytest.approx(0.70)
    assert obs["nasio_drive_phase"] == pytest.approx(1.8)
    assert obs["nasio_pain_rupture"] == pytest.approx(0.97)
    assert obs["ferenczi_trauma_load"] == pytest.approx(0.4)


def test_extractors_klein_schism_and_ferenczi_graded():
    """Audit i5 A1/M1: klein_schism era canal morto; ferenczi saturava bool."""
    from omni_coworker.psychology.lack_graph import _extract_ferenczi, _extract_klein
    v, present = _extract_klein({"klein_schism": 0.8})
    assert present and v == pytest.approx(0.8)
    # cleaved graduado: 0.5 ≠ saturação 1.0
    v, present = _extract_ferenczi({"ferenczi_is_cleaved": 0.5})
    assert present and v == pytest.approx(0.5)
    v, _ = _extract_ferenczi({"ferenczi_is_cleaved": True})
    assert v == pytest.approx(1.0)


def test_step_bundle_lack_graph_produces_valid_envelope():
    state, env = step_bundle_lack_graph(
        {
            "freud10d": {"tension": 0.72},
            "dendritic": {"morphology_score": 0.84, "contract_drift": 0.05},
            "sovereign_kuramoto": {"kuramoto_r_triad": 0.89},
        }
    )
    d = env.to_dict()
    assert d["schema"] == SCHEMA_V1
    assert d["domain"] == "lack_graph"
    assert d["state"]["scalar_lack"] == pytest.approx(state.scalar_lack, abs=1e-4)
    assert "nucleus.lacan" in d["absent_fields"]
    # quantum_zz agora vem do ruído LHC real quando disponível;
    # sem arquivo env apontado ele fica ausente (negativo epistêmico)
    assert d["provenance"]["banach_contractive"] is True
    assert 0.0 < d["confidence"] < 1.0
    tel = telemetry_from_bundle({"dendritic": {"morphology_score": 0.84}})
    assert tel.morphology_score == 0.84


def test_dendritic_fallback_via_body_vector_mean():
    """Sem seção `dendritic`, usa média sobre modelos em body_vector.dendritic_morphology."""
    bundle = {
        "body_vector": {
            "dendritic_morphology": {
                "modelA": {"dendritic_depth": 4.0, "morphology_score": 0.6, "ipr_dim_mean": 0.5,
                           "eff_dim_ratio_mean": 0.002, "contract_drift": 0.8},
                "modelB": {"dendritic_depth": 6.0, "morphology_score": 0.8, "ipr_dim_mean": 0.3,
                           "eff_dim_ratio_mean": 0.004, "contract_drift": 0.6},
            }
        }
    }
    tel = telemetry_from_bundle(bundle)
    assert tel.dendritic_depth == pytest.approx(5.0)
    assert tel.morphology_score == pytest.approx(0.7)
    assert tel.ipr_dim_mean == pytest.approx(0.4)
    assert tel.eff_dim_ratio_mean == pytest.approx(0.003)
    assert tel.contract_drift == pytest.approx(0.7)


def test_dendritic_section_takes_precedence_over_body_vector():
    bundle = {
        "dendritic": {"dendritic_depth": 9.9, "morphology_score": 0.11},
        "body_vector": {"dendritic_morphology": {"m": {"dendritic_depth": 1.0}}},
    }
    tel = telemetry_from_bundle(bundle)
    assert tel.dendritic_depth == pytest.approx(9.9)


def test_angst_zero_is_present_zero_not_absent():
    """angst=0 medido deve gerar ferenczi trauma_load=0.0, não núcleo ausente."""
    obs = observables_from_bundle({"metastability": {"angst": 0}})
    assert obs["ferenczi_trauma_load"] == 0.0
    obs = observables_from_bundle({"metastability": {"angst": 15}})
    assert obs["ferenczi_trauma_load"] == pytest.approx(1.0)


def test_allen_ri_gain_from_real_baseline(tmp_path):
    """RI real do Allen baseline alimenta allen_ri_gain (54..310 -> [0.5,1.5])."""
    import pandas as pd

    from omni_coworker.psychology import lack_bridge
    df = pd.DataFrame({"ri": [100.0, 118.125, 200.0]})
    pq = tmp_path / "ephys.parquet"
    df.to_parquet(pq)
    lack_bridge._allen_ri_gain.cache_clear()
    try:
        os.environ["OMNI_ALLEN_EPHYS_PARQUET"] = str(pq)
        gain = lack_bridge._allen_ri_gain()
        # mediana 118.125 -> 0.5 + 64.125/256 = 0.7505
        assert gain == pytest.approx(0.7505, abs=1e-3)
        tel = telemetry_from_bundle({})
        assert tel.allen_ri_gain == pytest.approx(0.7505, abs=1e-3)
    finally:
        os.environ.pop("OMNI_ALLEN_EPHYS_PARQUET", None)
        lack_bridge._allen_ri_gain.cache_clear()


def test_allen_ri_gain_absent_without_file():
    import os

    from omni_coworker.psychology import lack_bridge
    lack_bridge._allen_ri_gain.cache_clear()
    os.environ["OMNI_ALLEN_EPHYS_PARQUET"] = "/nonexistent/x.parquet"
    try:
        assert lack_bridge._allen_ri_gain() is None
    finally:
        os.environ.pop("OMNI_ALLEN_EPHYS_PARQUET", None)
        lack_bridge._allen_ri_gain.cache_clear()


def test_quantum_zz_from_real_lhc_noise(tmp_path):
    """|ZZ| sobre ruído de colisor real: valor em [0,1], varia por janela."""
    import numpy as np
    import pandas as pd

    from omni_coworker.psychology import lack_bridge
    rng = np.random.default_rng(7)
    data = rng.normal(size=(lack_bridge._ZZ_WINDOW * 3, 8))
    # 2ª e 3ª janelas com correlação real injetada -> |ZZ| distintos
    w = lack_bridge._ZZ_WINDOW
    data[w:, 1] = data[w:, 0] + rng.normal(scale=0.1, size=w * 2)
    df = pd.DataFrame(data, columns=[f"z{i}" for i in range(8)])
    pq = tmp_path / "latent.parquet"
    df.to_parquet(pq)
    lack_bridge._lhc_latent_matrix.cache_clear()
    try:
        os.environ["OMNI_LHC_LATENT_PARQUET"] = str(pq)
        v1 = lack_bridge._zz_from_lhc_noise()
        v2 = lack_bridge._zz_from_lhc_noise()
        assert v1 is not None and 0.0 <= v1 <= 1.0
        assert v2 is not None and v1 != v2  # janela rotativa → varia
        tel = telemetry_from_bundle({})
        assert tel.quantum_zz is not None
        # payload quântico explícito prevalece sobre o ruído LHC
        tel2 = telemetry_from_bundle({"quantum_zz": 0.99})
        assert tel2.quantum_zz == 0.99
    finally:
        os.environ.pop("OMNI_LHC_LATENT_PARQUET", None)
        lack_bridge._lhc_latent_matrix.cache_clear()


def test_quantum_zz_from_real_qpu_pack(tmp_path):
    """Pack público com |ZZ| de QPU real prevalece sobre LHC; rotaciona."""
    import numpy as np

    from omni_coworker.psychology import lack_bridge
    pq = tmp_path / "pack.npz"
    np.savez(pq, qtask_zz=np.array([0.9988, 0.97, 0.5]),
             ibm_job_zz=np.array([0.93]))
    lack_bridge._quantum_real_zz_stream.cache_clear()
    lack_bridge._ZZ_OFFSET = 0
    try:
        os.environ["OMNI_QUANTUM_PACK"] = str(pq)
        v1 = lack_bridge._zz_from_real_quantum()
        v2 = lack_bridge._zz_from_real_quantum()
        assert v1 == pytest.approx(0.9988) and v2 == pytest.approx(0.97)
        tel = telemetry_from_bundle({})
        assert tel.quantum_zz is not None
    finally:
        os.environ.pop("OMNI_QUANTUM_PACK", None)
        lack_bridge._quantum_real_zz_stream.cache_clear()
        lack_bridge._ZZ_OFFSET = 0


def test_nucleus_phases_from_kuramoto_seats():
    """Fases reais do Kuramoto soberano modulam pair_phase por núcleo."""
    tel = telemetry_from_bundle({
        "sovereign_kuramoto": {"initial_phases": [0.1, 0.2, 0.3, 0.4, 0.5,
                                                  0.6, 0.7, 0.8, 0.9, 1.0]}
    })
    assert tel.nucleus_phases == {
        "freud": 0.5, "ferenczi": 0.2, "klein": 0.8, "winnicott": 0.7,
        "lacan": 0.4, "groddeck": 0.1, "dolto": 0.9, "nasio": 0.6,
    }
    tel2 = telemetry_from_bundle({"sovereign_kuramoto": {}})
    assert tel2.nucleus_phases is None
