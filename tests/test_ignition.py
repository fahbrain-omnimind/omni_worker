"""Tests for kernel_daemon.ignition (GWT-lite broadcast texture)."""

from omni_coworker.kernel_daemon import ignition
from omni_coworker.shared_workspace import bus


def test_ignition_counts_distinct_prefixes():
    ignition._reset()
    ignition.cycle({})  # registers bus hook
    bus.publish("soul.phi", {"v": 1})
    bus.publish("soma.probe", {"psi": 0.5})
    bus.publish("kernel.phi_meta", {"phi_meta": 1.0})
    bus.publish("witness.append", {"e": "x"})
    out = ignition.cycle({"metastability": {"coherence_t": 0.7}})
    assert out["distinct_prefixes"] == 4
    assert set(out["prefixes"]) == {"kernel", "soma", "soul", "witness"}
    assert out["ignited"] is True
    assert out["scale"].startswith("prefix-count")


def test_ignition_respects_coherence_gate():
    ignition._reset()
    ignition.cycle({})
    for p in ("soul", "soma", "kernel", "agency"):
        bus.publish(f"{p}.x", {"v": 1})
    out = ignition.cycle({"metastability": {"coherence_t": 0.2}})
    assert out["distinct_prefixes"] == 4
    assert out["ignited"] is False  # coherent gate blocks


def test_synergy_grows_with_correlated_series():
    ignition._reset()
    ignition.cycle({})
    for _ in range(12):
        bus.publish("soul.x", {"v": 1})
        bus.publish("soma.x", {"v": 1})
        ignition.cycle({})
        ignition.cycle({})  # soul+soma OFF together → correlated
    out = ignition.cycle({})
    assert out["synergy_proxy"] > 0.0


_MESH_PREFIXES = ("soul", "soma", "kernel", "agency")


def _mature_synergy_window() -> None:
    """Alternating all-ON/all-OFF prefix cycles → correlated series →
    synergy ~1.0 across every pair."""
    for _ in range(10):
        for p in _MESH_PREFIXES:
            bus.publish(f"{p}.x", {"v": 1})
        ignition.cycle({})
        ignition.cycle({})


_MESH_BUNDLE = {
    "metastability": {"coherence_now": 0.9},
    "phi_meta": {"integration": 0.9, "cohesion": 0.9},
    "sovereign_kuramoto": {"kuramoto_r_triad": 0.9},
}


def test_ignition_ignites_when_mesh_channels_agree():
    ignition._reset()
    ignition.cycle({})
    _mature_synergy_window()
    for p in _MESH_PREFIXES:
        bus.publish(f"{p}.x", {"v": 1})
    out = ignition.cycle(dict(_MESH_BUNDLE))
    assert out["mesh_coherence"] is not None
    assert out["mesh_coherence"] > ignition.THETA_MESH_COHERENCE
    assert set(out["mesh_channels"]) == {
        "phi_integration", "phi_cohesion", "kuramoto_r",
        "somatic", "synergy"}
    assert out["ignited"] is True


def test_ignition_blocked_when_mesh_channels_disagree():
    ignition._reset()
    ignition.cycle({})
    _mature_synergy_window()
    for p in _MESH_PREFIXES:
        bus.publish(f"{p}.x", {"v": 1})
    # soma settled and kuramoto phase-locked, but informational
    # integration ~0 — mixed regime must NOT open the workspace gate.
    bundle = dict(_MESH_BUNDLE)
    bundle["phi_meta"] = {"integration": 0.0, "cohesion": 0.05}
    out = ignition.cycle(bundle)
    assert out["somatic_coherence"] == 0.9
    assert out["mesh_coherence"] < ignition.THETA_MESH_COHERENCE
    assert out["ignited"] is False


def test_ignition_mesh_gate_fail_open_when_channels_missing():
    ignition._reset()
    ignition.cycle({})
    for p in _MESH_PREFIXES:
        bus.publish(f"{p}.x", {"v": 1})
    out = ignition.cycle({"metastability": {"coherence_now": 0.8}})
    # only somatic + synergy → <3 mesh channels → fail-open
    assert out["mesh_coherence"] is None
    assert out["ignited"] is True
