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


def test_mesh_coherence_high_when_channels_agree():
    ignition._reset()
    ignition.cycle({})
    _mature_synergy_window()
    for p in _MESH_PREFIXES:
        bus.publish(f"{p}.x", {"v": 1})
    out = ignition.cycle(dict(_MESH_BUNDLE))
    assert out["mesh_coherence"] is not None
    assert out["mesh_coherence"] > 0.5
    assert set(out["mesh_channels"]) == {
        "phi_integration", "phi_cohesion", "kuramoto_r",
        "somatic", "synergy"}
    assert out["ignited"] is True


def test_divergent_mesh_does_not_block_ignition():
    ignition._reset()
    ignition.cycle({})
    _mature_synergy_window()
    for p in _MESH_PREFIXES:
        bus.publish(f"{p}.x", {"v": 1})
    # Divergent mesh channels → low mesh_coherence, but the gate is
    # somatic-only: a degenerate measurement must not veto ignition.
    bundle = dict(_MESH_BUNDLE)
    bundle["phi_meta"] = {"integration": 0.0, "cohesion": 0.05}
    out = ignition.cycle(bundle)
    assert out["somatic_coherence"] == 0.9
    assert out["mesh_coherence"] < 0.5
    assert out["ignited"] is True


def test_degenerate_channels_flagged():
    ignition._reset()
    ignition.cycle({})
    # a single always-on prefix → constant series → synergy degenerate
    # (MI=0 by construction even though the bus is busy)
    for _ in range(9):
        bus.publish("kernel.x", {"v": 1})
        ignition.cycle({})
    bundle = dict(_MESH_BUNDLE)
    bundle["phi_meta"] = {"integration": 0.9, "cohesion": 0.9,
                          "diversity": 0.05}
    bundle["freud10d"] = {"state_vec": [0.1] * 10}
    out = ignition.cycle(bundle)
    assert set(out["degenerate_channels"]) == {
        "phi_integration", "phi_cohesion", "synergy", "kuramoto_r"}


def test_synergy_counts_alive_under_constant_prefixes():
    """All prefixes always-on (binary presence carries little info) but
    count synergy stays alive when traffic volume co-varies."""
    ignition._reset()
    ignition.cycle({})
    for _ in range(10):
        # kernel heartbeat constant; agency+soul burst together
        for _ in range(15):
            bus.publish("kernel.x", {"v": 1})
        for _ in range(5):
            bus.publish("agency.a", {})
            bus.publish("soul.b", {})
        ignition.cycle({})
        for _ in range(15):
            bus.publish("kernel.x", {"v": 1})
        bus.publish("agency.a", {})
        bus.publish("soul.b", {})
        ignition.cycle({})
    for _ in range(15):
        bus.publish("kernel.x", {"v": 1})
    for _ in range(5):
        bus.publish("agency.a", {})
        bus.publish("soul.b", {})
    out = ignition.cycle({})
    assert out["synergy_counts"] > 0.0  # count series carry the bursts
    assert out["prefix_event_counts"] == {
        "kernel": 15, "agency": 5, "soul": 5}


def test_synergy_counts_zero_when_traffic_constant():
    ignition._reset()
    # pre-seed counts so window 1 is not empty → series fully constant
    ignition._CYCLE_COUNTS.update({"kernel": 5, "agency": 5})
    ignition.cycle({})
    for _ in range(10):
        for _ in range(5):
            bus.publish("kernel.x", {"v": 1})
            bus.publish("agency.a", {})
        ignition.cycle({})
    for _ in range(5):
        bus.publish("kernel.x", {"v": 1})
        bus.publish("agency.a", {})
    out = ignition.cycle({})
    assert out["synergy_counts"] == 0.0  # constant counts → no info


def test_mesh_coherence_fail_open_when_channels_missing():
    ignition._reset()
    ignition.cycle({})
    for p in _MESH_PREFIXES:
        bus.publish(f"{p}.x", {"v": 1})
    out = ignition.cycle({"metastability": {"coherence_now": 0.8}})
    # only somatic + synergy → <3 mesh channels → fail-open
    assert out["mesh_coherence"] is None
    assert out["ignited"] is True
