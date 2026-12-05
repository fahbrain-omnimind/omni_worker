"""[F-22] Unit tests for the compiled Rust crate `omnimind_sovereign_kuramoto`.

Covers all PyO3 classes and methods exposed in
`vendor/kernel/sovereign_kuramoto/src/lib.rs`:
- SovereignKuramotoSolver (order_parameter_pair, order_parameter_triad, step,
  run, set_geometry, set_psychoanalytic, set_hypergraph,
  set_inrc_field_pressure, get_phases, set_phases, set_coupling, n)
- PsychoanalyticLIF (dynamic_threshold, dynamic_reset, step, reset,
  set_neutrosophic, getters)
- PsychoanalyticLIFBatch (step_batch, set_neutrosophic_batch, get_potentials,
  get_thresholds, reset_all, n)
- HopfBifurcationMonitor (update, spectral_radius, classify_regime,
  bifurcation_just_occurred, spectral_radius_trend, summary, getters)
"""

from __future__ import annotations

import math

import numpy as np
import pytest

try:
    import omnimind_sovereign_kuramoto as kuramoto

    HAS_KURAMOTO = True
except ImportError:
    HAS_KURAMOTO = False

pytestmark = pytest.mark.skipif(
    not HAS_KURAMOTO,
    reason="omnimind_sovereign_kuramoto compiled extension not available",
)


class TestSovereignKuramotoSolver:
    """Mathematical invariants of SovereignKuramotoSolver."""

    def test_perfect_synchrony_r_pair_equals_one(self):
        n = 10
        solver = kuramoto.SovereignKuramotoSolver(
            [0.0] * n, [0.0] * (n * n), [1.234] * n, noise_amp=0.0
        )
        assert solver.n == n
        assert solver.order_parameter_pair() == pytest.approx(1.0, abs=1e-12)
        assert "SovereignKuramotoSolver" in repr(solver)

    def test_antiphase_pairs_r_pair_zero(self):
        n = 4
        solver = kuramoto.SovereignKuramotoSolver(
            [0.0] * n, [0.0] * (n * n), [0.0, math.pi, 0.0, math.pi], noise_amp=0.0
        )
        assert solver.order_parameter_pair() == pytest.approx(0.0, abs=1e-12)

    def test_uniform_random_phases_r_pair_small(self):
        n = 100
        rng = np.random.default_rng(42)
        phases = (rng.random(n) * 2.0 * math.pi).tolist()
        solver = kuramoto.SovereignKuramotoSolver(
            [0.0] * n, [0.0] * (n * n), phases, noise_amp=0.0
        )
        assert solver.order_parameter_pair() < 3.0 / math.sqrt(n)

    def test_determinism_same_seed_same_trajectory(self):
        n = 5
        omega = [0.1 * i for i in range(n)]
        coupling = [0.1 if i != j else 0.0 for i in range(n) for j in range(n)]
        phases = [0.0] * n

        s1 = kuramoto.SovereignKuramotoSolver(omega, coupling, phases, noise_amp=0.05)
        s2 = kuramoto.SovereignKuramotoSolver(omega, coupling, phases, noise_amp=0.05)
        assert s1.run(50, 0.01, seed=123) == s2.run(50, 0.01, seed=123)

    def test_determinism_different_seed_different_trajectory(self):
        n = 5
        omega = [0.1] * n
        coupling = [0.0] * (n * n)
        phases = [0.0] * n

        s1 = kuramoto.SovereignKuramotoSolver(omega, coupling, phases, noise_amp=0.05)
        s2 = kuramoto.SovereignKuramotoSolver(omega, coupling, phases, noise_amp=0.05)
        assert s1.run(20, 0.01, seed=1) != s2.run(20, 0.01, seed=2)

    def test_r_pair_bounded_0_1(self):
        n = 8
        omega = np.random.default_rng(1).normal(0, 1, n).tolist()
        coupling = np.random.default_rng(2).normal(0, 0.1, n * n).tolist()
        phases = np.random.default_rng(3).random(n).tolist()
        solver = kuramoto.SovereignKuramotoSolver(omega, coupling, phases, noise_amp=0.1)
        for step_idx in range(1, 51):
            r_pair = solver.step(0.01, seed=step_idx)
            assert 0.0 <= r_pair <= 1.0

    def test_inrc_field_pressure_shifts_phases(self):
        n = 4
        solver = kuramoto.SovereignKuramotoSolver(
            [0.0] * n, [0.0] * (n * n), [math.pi] * n, noise_amp=0.0
        )
        solver.set_inrc_field_pressure(1.0)
        # dtheta = F_inrc * cos(pi) = -1.0 -> phases decrease from pi
        solver.step(0.1, seed=0)
        new_phases = solver.get_phases()
        assert all(p == pytest.approx(math.pi - 0.1, abs=1e-9) for p in new_phases)

    def test_hyper_kuramoto_triad_order_parameter(self):
        n = 6
        solver = kuramoto.SovereignKuramotoSolver(
            [0.0] * n, [0.0] * (n * n), [0.0] * n, noise_amp=0.0
        )
        assert solver.order_parameter_triad() == 0.0
        solver.set_hypergraph([(0, 1, 2)], [1.0], 1.0)
        assert solver.order_parameter_triad() == pytest.approx(1.0, abs=1e-12)

    def test_geometry_psychoanalytic_and_setters(self):
        n = 3
        zeros = [0.0] * (n * n)
        all_to_all = [1.0 if i != j else 0.0 for i in range(n) for j in range(n)]
        solver = kuramoto.SovereignKuramotoSolver(
            [0.0] * n, zeros, [0.0, 1.0, 2.0], noise_amp=0.0
        )
        r_initial = solver.order_parameter_pair()
        solver.set_geometry(all_to_all, 0.5)
        solver.set_psychoanalytic(all_to_all, 0.5)
        solver.set_coupling(all_to_all)
        r_after = solver.run(40, 0.05, seed=0)[-1]
        assert r_after > r_initial

        solver.set_phases([0.5, 0.5, 0.5])
        assert solver.get_phases() == pytest.approx([0.5, 0.5, 0.5], abs=1e-12)
        assert solver.order_parameter_pair() == pytest.approx(1.0, abs=1e-12)


class TestPsychoanalyticLIF:
    """Invariants of PsychoanalyticLIF."""

    def test_threshold_formula_t_i(self):
        neuron = kuramoto.PsychoanalyticLIF(
            v_rest=-65.0, v_reset=-70.0, v_threshold=-50.0
        )
        # T=1, I=0 -> multiplier = clamp(1 + 0 - 1, 0.3, 2.0) = 0.3
        neuron.set_neutrosophic(1.0, 0.0, 0.0)
        assert neuron.t_neutro == pytest.approx(1.0)
        assert neuron.i_neutro == pytest.approx(0.0)
        assert neuron.f_neutro == pytest.approx(0.0)
        assert neuron.dynamic_threshold() == pytest.approx(-65.0 + 15.0 * 0.3, abs=1e-9)

        # T=0, I=1 -> multiplier = clamp(1 + 1 - 0, 0.3, 2.0) = 2.0
        neuron.set_neutrosophic(0.0, 1.0, 0.0)
        assert neuron.dynamic_threshold() == pytest.approx(-65.0 + 15.0 * 2.0, abs=1e-9)

        # T=0.5, I=0.5 -> multiplier = 1.0
        neuron.set_neutrosophic(0.5, 0.5, 0.0)
        assert neuron.dynamic_threshold() == pytest.approx(-50.0, abs=1e-9)

    def test_reset_potential_modulated_by_f(self):
        neuron = kuramoto.PsychoanalyticLIF(v_reset=-70.0)
        neuron.set_neutrosophic(0.5, 0.5, 0.0)
        assert neuron.dynamic_reset() == pytest.approx(-70.0, abs=1e-9)
        neuron.set_neutrosophic(0.5, 0.5, 1.0)
        assert neuron.dynamic_reset() == pytest.approx(-35.0, abs=1e-9)

    def test_refractory_period_blocks_spike_and_reset_restores_state(self):
        neuron = kuramoto.PsychoanalyticLIF(
            v_rest=-65.0,
            v_reset=-70.0,
            v_threshold=-50.0,
            refractory_period=2,
            leak_rate=0.0,
        )
        neuron.set_neutrosophic(0.5, 0.5, 0.0)  # dynamic_threshold = -50.0
        # Large input drives v from -65.0 to -45.0 >= -50.0 -> spike
        assert neuron.step(20.0) == 1.0
        assert neuron.refractory_counter == 2
        assert neuron.v == pytest.approx(-70.0, abs=1e-9)

        # During refractory period, even huge input produces no spike
        assert neuron.step(100.0) == 0.0
        assert neuron.refractory_counter == 1
        assert neuron.step(100.0) == 0.0
        assert neuron.refractory_counter == 0

        # Refractory period elapsed -> neuron can spike again
        assert neuron.step(25.0) == 1.0
        assert neuron.refractory_counter == 2

        neuron.reset()
        assert neuron.v == pytest.approx(-65.0, abs=1e-9)
        assert neuron.refractory_counter == 0

    def test_determinism_same_inputs_same_outputs(self):
        n1 = kuramoto.PsychoanalyticLIF()
        n2 = kuramoto.PsychoanalyticLIF()
        for _ in range(10):
            assert n1.step(10.0) == n2.step(10.0)


class TestPsychoanalyticLIFBatch:
    """Batch neuron operations and consistency."""

    def test_batch_size_and_reset_all(self):
        batch = kuramoto.PsychoanalyticLIFBatch(n=12)
        assert batch.n == 12
        assert len(batch.get_potentials()) == 12
        assert len(batch.get_thresholds()) == 12

        batch.step_batch([5.0] * 12)
        batch.reset_all()
        assert batch.get_potentials() == pytest.approx([-65.0] * 12, abs=1e-9)

    def test_set_neutrosophic_batch_applies_to_all(self):
        batch = kuramoto.PsychoanalyticLIFBatch(n=3)
        batch.set_neutrosophic_batch(
            [(1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.5, 0.5, 0.5)]
        )
        thresholds = batch.get_thresholds()
        assert thresholds[0] < thresholds[2] < thresholds[1]

    def test_step_batch_returns_spike_vector(self):
        batch = kuramoto.PsychoanalyticLIFBatch(n=4, v_threshold=-50.0)
        batch.set_neutrosophic_batch([(0.5, 0.0, 0.0)] * 4)
        spikes = batch.step_batch([10.0, 0.0, 10.0, 0.0])
        assert spikes == [1.0, 0.0, 1.0, 0.0]


class TestHopfBifurcationMonitor:
    """Hopf bifurcation monitor regime classification and trend detection."""

    def test_fixed_point_regime(self):
        monitor = kuramoto.HopfBifurcationMonitor(n=3)
        w = [0.5, 0.1, 0.0, 0.1, 0.5, 0.1, 0.0, 0.1, 0.5]
        state = [0.1, 0.1, 0.1]
        regime, sr = monitor.update(w, state)
        assert regime == "fixed_point"
        assert sr < 0.95
        assert monitor.last_regime == "fixed_point"
        assert monitor.last_spectral_radius == pytest.approx(sr, abs=1e-12)
        assert monitor.last_psychoanalytic_reading == "neurotic_equilibrium"

    def test_limit_cycle_at_hopf_band(self):
        monitor = kuramoto.HopfBifurcationMonitor(n=2)
        # Identity matrix has real eigenvalue 1.0 so power iteration converges to 1.0
        w = [1.0, 0.0, 0.0, 1.0]
        state = [0.0, 0.0]
        regime, sr = monitor.update(w, state)
        assert regime == "limit_cycle"
        assert sr == pytest.approx(1.0, abs=1e-6)
        assert monitor.last_psychoanalytic_reading == "oscillatory_affect"

    def test_chaotic_above_threshold(self):
        monitor = kuramoto.HopfBifurcationMonitor(n=2)
        w = [1.5, 0.0, 0.0, 1.5]
        state = [0.0, 0.0]
        regime, sr = monitor.update(w, state)
        assert regime == "chaotic"
        assert sr == pytest.approx(1.5, abs=1e-6)
        assert monitor.last_psychoanalytic_reading == "neurotic_chaos"

    def test_spectral_radius_and_classify_regime_direct(self):
        monitor = kuramoto.HopfBifurcationMonitor(n=2)
        sr = monitor.spectral_radius([0.8, 0.0, 0.0, 0.8], [0.0, 0.0])
        assert sr == pytest.approx(0.8, abs=1e-6)
        assert monitor.classify_regime(0.5) == "fixed_point"
        assert monitor.classify_regime(1.0) == "limit_cycle"
        assert monitor.classify_regime(1.3) == "chaotic"

    def test_bifurcation_just_occurred_and_summary(self):
        monitor = kuramoto.HopfBifurcationMonitor(n=2)
        state = [0.0, 0.0]

        monitor.update([0.5, 0.0, 0.0, 0.5], state)
        assert monitor.bifurcation_just_occurred() is False

        monitor.update([1.5, 0.0, 0.0, 1.5], state)
        assert monitor.bifurcation_just_occurred() is True

        summary = monitor.summary()
        assert summary["regime"] == "chaotic"
        assert summary["psychoanalytic_reading"] == "neurotic_chaos"
        assert summary["bifurcation_just_occurred"] is True
        assert summary["history_len"] == 2
        assert summary["spectral_radius"] == pytest.approx(1.5, abs=1e-6)

    def test_spectral_radius_trend(self):
        monitor = kuramoto.HopfBifurcationMonitor(n=2)
        state = [0.0, 0.0]

        for val in (0.5, 0.7, 0.9):
            monitor.update([val, 0.0, 0.0, val], state)
        assert monitor.spectral_radius_trend() == 1

        for val in (0.9, 0.7, 0.5):
            monitor.update([val, 0.0, 0.0, val], state)
        assert monitor.spectral_radius_trend() == -1

        for _ in range(3):
            monitor.update([1.0, 0.0, 0.0, 1.0], state)
        assert monitor.spectral_radius_trend() == 0
