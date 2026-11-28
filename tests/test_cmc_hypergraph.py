"""Hermetic tests for Coherence Maintenance Cost (CMC) & neighborhood PRC."""

from omni_coworker.psychoanalysis.cmc_hypergraph import compute_cmc_metrics


def test_cmc_damping_prevents_singularity_and_tracks_synchrony():
    # Zero synchrony (||S|| = 0) must stay finite due to Gamma > 0
    low = compute_cmc_metrics(0.0, 0.0, structural_entropy=0.5, gamma=0.15)
    high = compute_cmc_metrics(0.7, 0.5, structural_entropy=0.5, gamma=0.15, s_global=0.4)
    assert low["cmc"] == round(1.5 / 0.15, 5)
    assert high["cmc"] < low["cmc"]
    assert 0.0 < high["prc_i"] < 1.0
