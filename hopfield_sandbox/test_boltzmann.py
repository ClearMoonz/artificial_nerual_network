import unittest
import numpy as np
from backend.boltzmann import BMConfig, BoltzmannMachine, demo_bm


class BoltzmannTests(unittest.TestCase):
    def test_eight_energies_and_conditional_odds(self):
        m = BoltzmannMachine(*demo_bm()[:3])
        np.testing.assert_allclose(m.energies, [0, -0.2, 0.1, -0.9, -0.3, 0, -1.2, -1.7], atol=1e-12)
        for state in m.states:
            for node in range(3):
                a, b = state.copy(), state.copy(); a[node] = 0; b[node] = 1
                expected = 1 / (1 + np.exp((m.energy(b) - m.energy(a)) / m.config.temperature))
                self.assertAlmostEqual(m.conditional(node, state), expected)

    def test_boltzmann_distribution_stationary_and_detailed_balance(self):
        for index in range(4):
            m = BoltzmannMachine(*demo_bm(index))
            np.testing.assert_allclose(m.transition.sum(axis=1), 1, atol=1e-14)
            self.assertTrue(np.all(m.transition >= 0))
            np.testing.assert_allclose(m.equilibrium @ m.transition, m.equilibrium, atol=1e-14)
            flow = m.equilibrium[:, None] * m.transition
            np.testing.assert_allclose(flow, flow.T, atol=1e-14)

    def test_uncoupled_uniform_distribution(self):
        m = BoltzmannMachine(*demo_bm(1))
        np.testing.assert_allclose(m.equilibrium, np.full(8, 0.125))
        for _ in range(120):
            m.step()
        self.assertLess(m.law_distance, 1e-12)

    def test_random_single_site_updates_and_energy_can_increase(self):
        m = BoltzmannMachine(*demo_bm())
        rose = False
        for _ in range(500):
            old = m.state.copy(); before = m.energy(); m.step()
            changed = np.flatnonzero(m.state != old)
            self.assertLessEqual(len(changed), 1)
            if len(changed):
                self.assertEqual(int(changed[0]), m.last_node)
            rose |= m.energy() > before + 1e-12
        self.assertTrue(rose)

    def test_reproducible_sampling_and_exact_convergence(self):
        a, b = BoltzmannMachine(*demo_bm()), BoltzmannMachine(*demo_bm())
        a.run(); b.run()
        np.testing.assert_array_equal(a.counts, b.counts)
        self.assertEqual(a.sample_count, 10000)
        self.assertEqual(a.steps, 12000)
        self.assertLess(a.empirical_distance, 0.035)
        self.assertLess(a.law_distance, 1e-12)
        self.assertIsNotNone(a.equilibrium_step)

    def test_warmup_excluded_and_finished_step_does_nothing(self):
        w, b, s, _ = demo_bm()
        m = BoltzmannMachine(w, b, s, BMConfig(total_steps=12, burn_in=5))
        for _ in range(5):
            m.step()
        self.assertEqual(m.sample_count, 0)
        m.run()
        self.assertEqual(m.sample_count, 7)
        before = m.state.copy()
        self.assertFalse(m.step())
        np.testing.assert_array_equal(before, m.state)

    def test_temperature_changes_concentration(self):
        low, high = BoltzmannMachine(*demo_bm(2)), BoltzmannMachine(*demo_bm(3))
        self.assertGreater(low.equilibrium.max(), high.equilibrium.max())
        self.assertEqual(low.report()['most_probable_states'], ['111'])

    def test_invalid_temperature_weights_and_state(self):
        w, b, s, _ = demo_bm()
        with self.assertRaises(ValueError):
            BoltzmannMachine(w, b, s, BMConfig(temperature=0))
        with self.assertRaises(ValueError):
            BoltzmannMachine(w + np.eye(3), b)
        with self.assertRaises(ValueError):
            BoltzmannMachine(w, b, [0, 1, 0.5])
        with self.assertRaises(ValueError):
            BoltzmannMachine(w, b, s, BMConfig(total_steps=10, burn_in=10))


if __name__ == '__main__':
    unittest.main(verbosity=2)
