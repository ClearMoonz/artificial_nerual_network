import itertools
import unittest
import numpy as np
from backend.discrete import DiscreteHopfield, small_demo, hebbian, picture_patterns, enumerate_basins
from backend.tsp import HopfieldTank, TankConfig, demo_cities, distances, route_length, exact_tour


class DiscreteTests(unittest.TestCase):
    def test_single_update_uses_latest_state_and_energy_identity(self):
        w = np.array([[0, 1], [1, 0]])
        m = DiscreteHopfield(w, [1, -1])
        for _ in range(2):
            old = m.state.copy()
            index = m.sequence[m.position]
            field = w[index] @ old
            before = m.energy()
            m.step()
            self.assertAlmostEqual(m.energy() - before, -(m.state[index] - old[index]) * field)
        # A synchronous update would give [-1,+1], whereas asynchronous gives [-1,-1].
        np.testing.assert_array_equal(m.state, [-1, -1])

    def test_all_initial_states_exact_known_basins(self):
        w, _ = small_demo()
        basins = enumerate_basins(w)
        self.assertEqual(len(basins), 4)
        self.assertEqual(sum(b['count'] for b in basins), 16)
        self.assertTrue(all(b['count'] == 4 and b['energy'] == -2 for b in basins))
        for row in basins:
            self.assertTrue(DiscreteHopfield(w, row['state']).is_fixed())

    def test_random_symmetric_networks_monotonic_and_stable(self):
        for seed in range(12):
            rng = np.random.default_rng(seed)
            w = rng.normal(size=(7, 7)); w = (w + w.T) / 2; np.fill_diagonal(w, 0)
            for order in ('fixed', 'shuffle'):
                m = DiscreteHopfield(w, rng.choice([-1, 1], 7), rng.normal(size=7), order, seed)
                m.settle()
                self.assertTrue(m.is_fixed())
                self.assertTrue(np.all(np.diff(m.history) <= 1e-10))

    def test_zero_field_tie_retains_state(self):
        m = DiscreteHopfield(np.zeros((3, 3)), [1, -1, 1])
        m.settle()
        np.testing.assert_array_equal(m.state, [1, -1, 1])
        self.assertEqual(m.steps, 3)
        self.assertTrue(all(e == 0 for e in m.history))

    def test_pattern_memory_and_noise_recovery(self):
        patterns = picture_patterns(); w = hebbian(patterns)
        for pattern in patterns:
            self.assertTrue(DiscreteHopfield(w, pattern).is_fixed())
            corrupted = pattern.copy()
            indices = np.random.default_rng(42).choice(25, 5, replace=False)
            corrupted[indices] *= -1
            m = DiscreteHopfield(w, corrupted)
            m.settle()
            np.testing.assert_array_equal(m.state, pattern)

    def test_validation_rejects_wrong_models(self):
        for w, s in (([[1, 0], [0, 0]], [1, -1]), ([[0, 1], [0, 0]], [1, -1]),
                     ([[0]], [0]), ([[0]], [1.2])):
            with self.assertRaises(ValueError):
                DiscreteHopfield(w, s)


class TankTests(unittest.TestCase):
    def test_continuous_energy_gradient_matches_finite_differences(self):
        m = HopfieldTank(demo_cities('square'))
        v = np.random.default_rng(4).uniform(0.1, 0.9, (4, 4))
        analytical = m.gradient(v) + m.config.temperature * np.log(v / (1 - v))
        numerical = np.zeros_like(v)
        for index in np.ndindex(v.shape):
            old = v[index]; v[index] = old + 1e-6; plus = m.energy(v)
            v[index] = old - 1e-6; minus = m.energy(v); v[index] = old
            numerical[index] = (plus - minus) / 2e-6
        np.testing.assert_allclose(analytical, numerical, rtol=2e-6, atol=2e-8)

    def test_euler_steps_lower_energy_with_backtracking(self):
        m = HopfieldTank(demo_cities(), TankConfig(step_size=2, iterations=150, restarts=2))
        previous_restart, previous_energy = m.restart, m.energy(m.v)
        while m.step():
            energy = m.energy(m.v)
            if m.restart == previous_restart:
                self.assertLessEqual(energy, previous_energy + 1e-10)
            previous_restart, previous_energy = m.restart, energy
            self.assertTrue(np.all((m.v >= 0) & (m.v <= 1)))

    def test_square_and_eight_cities_feasible_best(self):
        for name in ('square', 'eight'):
            m = HopfieldTank(demo_cities(name), TankConfig(iterations=650, restarts=6))
            m.run()
            self.assertEqual(sorted(m.best_route), list(range(m.n)))
            _, optimum = exact_tour(m.cities)
            self.assertAlmostEqual(m.best_length, optimum, places=8)

    def test_exact_comparator_matches_bruteforce_and_includes_return_edge(self):
        cities = np.random.default_rng(5).uniform(0, 10, (6, 2)); d = distances(cities)
        _, result = exact_tour(cities)
        brute = min(route_length((0,) + p, d) for p in itertools.permutations(range(1, 6)))
        self.assertAlmostEqual(result, brute)
        self.assertEqual(exact_tour(demo_cities('square'))[1], 4)

    def test_invalid_fractional_matrix_does_not_count_as_route(self):
        m = HopfieldTank(demo_cities('square'))
        m.v[:] = 0.25
        self.assertFalse(m.decode()[0])
        self.assertIsNone(m.best_route)
        m.v[:] = np.eye(4)
        self.assertTrue(m.decode()[0])

    def test_input_validation_and_seed_reproducibility(self):
        a, b = HopfieldTank(demo_cities()), HopfieldTank(demo_cities())
        np.testing.assert_array_equal(a.v, b.v)
        for cities in ([[0, 0], [0, 0], [1, 1]], [[0, 0], [1, 1]], [[0, 0], [1, 1], [float('nan'), 2]]):
            with self.assertRaises(ValueError):
                HopfieldTank(cities)


if __name__ == '__main__':
    unittest.main(verbosity=2)
