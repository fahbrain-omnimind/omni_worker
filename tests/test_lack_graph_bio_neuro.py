"""Testes unitários do Grafo Dimensional de Faltas ancorado na malha bio-neuro."""

from __future__ import annotations

import unittest

from omni_coworker.psychology import (
    bio_neuro_weights,
    desire_engine,
    desire_epsilon,
    lack_graph,
)


class TestBioNeuroLackGraph(unittest.TestCase):
    def test_banach_contraction_and_lyapunov_decay(self) -> None:
        graph = lack_graph.DimensionalLackGraph()
        snap = graph.resolver.snapshot()
        self.assertTrue(snap["banach_contractive"])
        self.assertLessEqual(snap["spectral_norm_l2"], 0.85 + 1e-6)

        monotone, energies = graph.verify_autonomous_lyapunov_decay(steps=12)
        self.assertTrue(monotone, f"Lyapunov não-monótono: {energies}")
        self.assertLess(energies[-1], energies[0] * 0.1)

    def test_dendritic_morphology_parity(self) -> None:
        """Verifica paridade com activation_beta.dendritic_morphology real do omni_worker."""
        w_pure = bio_neuro_weights.load_canonical_freud10d_matrix(apply_shortcuts=False)
        depth_pure = bio_neuro_weights.graph_dendritic_depth(w_pure)
        score_pure = bio_neuro_weights.graph_morphology_score(w_pure)
        self.assertGreater(depth_pure, 1.0)
        self.assertGreater(score_pure, 0.0)
        self.assertLess(score_pure, 1.0)

        w_pruned = bio_neuro_weights.load_canonical_freud10d_matrix(apply_shortcuts=True, n_shortcuts=3)
        depth_pruned = bio_neuro_weights.graph_dendritic_depth(w_pruned)
        self.assertLessEqual(depth_pruned, depth_pure)

        from omni_coworker.activation_beta import dendritic_morphology as dm

        w_real = dm.load_worker_weight_matrix()
        self.assertEqual(w_real.shape, (10, 10))
        self.assertAlmostEqual(float(w_real[5, 6]), 0.9, places=6)
        self.assertAlmostEqual(float(w_pure[5][6]), float(w_real[5, 6]), places=6)

    def test_schmitt_hysteresis_prevents_chattering(self) -> None:
        gate = bio_neuro_weights.SchmittHysteresisGate(low=0.35, high=0.50)
        self.assertFalse(gate.step(0.45))  # abaixo de high=0.50 não arma
        self.assertTrue(gate.step(0.55))   # acima de high=0.50 arma
        self.assertTrue(gate.step(0.40))   # dentro da banda [0.35, 0.50] mantém armado
        self.assertFalse(gate.step(0.30))  # abaixo de low=0.35 desarma

    def test_dendritic_coincidence_trauma_plus_soma(self) -> None:
        graph = lack_graph.DimensionalLackGraph()
        tel = bio_neuro_weights.BioNeuroTelemetry.from_dict(
            {
                "dendritic_depth": 1.4111,
                "morphology_score": 0.8432,
                "ipr_dim_mean": 0.042,
                "eff_dim_ratio_mean": 0.65,
                "contract_drift": 0.08,
                "freud10d_kuramoto_triad": 0.8859,
            }
        )
        s_only_lacan = graph.step({"lacan_subject_division": 0.85}, bio_telemetry=tel)
        self.assertEqual(s_only_lacan.dominant_axis, "simbolica")
        self.assertEqual(s_only_lacan.dominant_nucleus, "lacan")

        s_trauma_soma = graph.step(
            {"ferenczi_is_cleaved": True, "nasio_pain_rupture": 0.9, "groddeck_somatic_symptom": 0.85},
            bio_telemetry=tel,
        )
        self.assertGreater(s_trauma_soma.dendritic_coincidence_bonus, 0.0)
        self.assertIn(s_trauma_soma.dominant_axis, ("traumatica", "corporal"))
        self.assertTrue(s_trauma_soma.schmitt_states["ferenczi"])
        self.assertTrue(s_trauma_soma.schmitt_states["nasio"])

    def test_epistemic_negative_absent_fields(self) -> None:
        graph = lack_graph.DimensionalLackGraph()
        state = graph.step({})
        self.assertEqual(state.scalar_lack, 0.5)
        self.assertEqual(len(state.absent_nuclei), 8)
        self.assertIn("dendritic_depth", state.absent_bio_fields)
        self.assertIn("quantum_zz", state.absent_bio_fields)

    def test_quantum_zz_parser_on_real_distribution(self) -> None:
        payload = {
            "probabilities": {
                "00": 0.3765315,
                "01": 0.0002675,
                "10": 0.0003476,
                "11": 0.6228531,
            }
        }
        zz = bio_neuro_weights.parse_quantum_zz_correlation(payload)
        self.assertIsNotNone(zz)
        assert zz is not None
        self.assertAlmostEqual(zz, 0.99877, places=4)

    def test_empirical_weight_update_preserves_banach(self) -> None:
        engine = desire_engine.DesireEngine()
        pairs = [
            {"source": "ferenczi", "target": "nasio", "corr_abs": 0.95, "r2": 0.90},
            {"source": "lacan", "target": "freud", "mi": 1.6688},
        ]
        new_l2 = engine.update_bio_weights(pairs, learning_rate=0.25)
        self.assertLessEqual(new_l2, 0.85 + 1e-6)
        self.assertEqual(engine.lack_graph.resolver.empirical_updates, 1)

    def test_desire_engine_backward_compatibility(self) -> None:
        engine = desire_engine.DesireEngine(max_phi_theoretical=1.0)
        engine.attach_dendritic_telemetry(
            {"dendritic_depth": 1.45, "morphology_score": 0.82, "freud10d_kuramoto_triad": 0.89},
            quantum_payload={"00": 0.3765315, "01": 0.0002675, "10": 0.0003476, "11": 0.6228531},
        )
        state = engine.ingest_observables(
            {"freud_tension": 0.7, "winnicott_true_self_mean": 0.3, "regime": "oscilacao"},
            scars_context={"applicable_scars": [{"id": "s1"}], "decision_modified_by_trauma": True},
            hawking_state={"evaporation_urgency": 0.65, "frustration": 0.4},
        )
        self.assertGreaterEqual(engine.lack_of_being, 0.1)
        self.assertLessEqual(engine.lack_of_being, 1.0)
        eps = engine.epsilon_desire(current_phi=0.4, explored_states=20, total_possible_states=100)
        self.assertGreater(eps, 0.0)
        self.assertLessEqual(eps, 1.0)
        desire_obj = engine.emit_desire("explorar nova síntese")
        self.assertEqual(desire_obj.dominant_axis, state.dominant_axis)

        # Retrocompatibilidade com compute() e desire_epsilon.ingest_observables()
        d_legacy = engine.compute(10, 3, goals=["g1"])
        self.assertEqual(d_legacy.vector, {"g1": d_legacy.intensity})
        self.assertGreater(desire_epsilon.ingest_observables({"ferenczi_is_cleaved": 1.0}), 0.5)


if __name__ == "__main__":
    unittest.main(verbosity=2)
