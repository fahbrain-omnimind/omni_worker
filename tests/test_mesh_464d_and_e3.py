"""Hermetic tests for E1+C1 (Mesh464), E3 (imagination/sovereign_logic), and O1/scheduler."""

import numpy as np

from omni_coworker.integration_loop import stages
from omni_coworker.kernel_daemon import phi_meta, scheduler
from omni_coworker.psychoanalysis.mesh_464d import Mesh464


def test_mesh464_inrc_involution_and_orthogonality():
    mesh = Mesh464()
    metrics = mesh.assert_contracts()
    assert metrics["res_N2"] <= 1e-9
    assert metrics["res_RC"] <= 1e-9
    assert metrics["w_orth"] <= 1e-9
    s = np.ones(Mesh464.DIM, dtype=np.float64)
    assert np.allclose(mesh.orbit(s, "N", 2), s, atol=1e-12)
    x64 = mesh.project_64(s)
    assert x64.shape == (64,)
    rec = mesh.project_464(x64)
    assert rec is not None and rec.shape == (464,)
    assert mesh.read_anchor("/nonexistent/path.sqlite") is None


def test_e3_imagination_and_sovereign_logic_fail_closed():
    rng = np.random.default_rng(7)
    hist = [rng.normal(0.0, 0.2, size=64) for _ in range(5)]
    x = hist[-1].copy()
    ctx = {"history": hist, "rng": rng, "inrc": {"op": "R"}}
    exp = stages.expectation(ctx, x)
    img = stages.imagination(ctx, x, exp.metadata)
    assert len(img.embedding) == 64
    assert 0.0 <= img.metadata["pred_err_imagine"] <= 2.0

    # Force pass case (pe_1 < pe_0) and open case (pe_1 >= pe_0)
    sov_pass = stages.sovereign_logic(ctx, {"pred_err": 0.5}, {"pred_err_imagine": 0.2})
    assert sov_pass.metadata["gate"] == "pass"
    assert sov_pass.metadata["final_pred_err"] == 0.2
    fb = stages.sensory_feedback("c_test", {"sovereign_logic": sov_pass, "expectation": exp})
    assert fb.metadata["pred_err"] == 0.2

    sov_open = stages.sovereign_logic(ctx, {"pred_err": 0.2}, {"pred_err_imagine": 0.5})
    assert sov_open.metadata["gate"] == "open"
    assert sov_open.metadata["final_pred_err"] == 0.2


def test_o1_phi_meta_cache_and_scheduler_phi_iit():
    phi_meta._reset()
    b1 = scheduler.run_cycle()
    b2 = scheduler.run_cycle()
    assert b1["phi_meta"]["phi_meta"] >= 0.0
    assert b2["phi_meta"]["phi_meta"] >= 0.0
    assert b2["phi_iit"]["phi_contract_version"] == "2.1"
    assert b2["phi_iit"]["major_complex"] == ["M", "R"]
    assert "phi_raw" in b2["phi_iit"]
