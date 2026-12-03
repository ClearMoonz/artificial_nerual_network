"""Reproducible numerical evidence, independent of the GUI."""
import json
from pathlib import Path
import numpy as np
from backend.discrete import DiscreteHopfield, small_demo, enumerate_basins, picture_patterns, hebbian
from backend.tsp import HopfieldTank, TankConfig, demo_cities, exact_tour


def main():
    folder = Path(__file__).parent / 'results'
    folder.mkdir(exist_ok=True)
    weights, state = small_demo(); network = DiscreteHopfield(weights, state)
    initial = state.tolist(); network.settle()
    evidence = {'discrete': {'weights': weights.tolist(), 'initial': initial,
                            'final': network.state.tolist(), 'energy_history': network.history,
                            'basins': enumerate_basins(weights)}, 'patterns': [], 'tsp': []}
    patterns = picture_patterns()
    for label, pattern in zip(('A', 'X'), patterns):
        noisy = pattern.copy(); noisy[np.random.default_rng(42).choice(25, 5, replace=False)] *= -1
        m = DiscreteHopfield(hebbian(patterns), noisy); m.settle()
        evidence['patterns'].append({'name': label, 'flipped': 5, 'restored': bool(np.array_equal(pattern, m.state)),
                                     'steps': m.steps, 'energy_history': m.history})
    for name in ('square', 'eight', 'ten'):
        m = HopfieldTank(demo_cities(name)); m.run(); exact_route, optimum = exact_tour(m.cities)
        evidence['tsp'].append({'name': name, 'config': vars(m.config), 'cities': m.cities.tolist(),
                                'best_route': m.best_route, 'length': m.best_length,
                                'exact_route': exact_route, 'optimal_length': optimum,
                                'gap_percent': 100 * (m.best_length / optimum - 1) if m.best_length else None,
                                'valid_restarts': len(m.valid_restarts), 'restarts': m.records})
        print(name, 'best=', m.best_length, 'optimal=', optimum, 'valid restarts=', len(m.valid_restarts))
    bad = HopfieldTank(demo_cities(), TankConfig(penalty=0.1, distance_weight=5, iterations=400, restarts=2))
    bad.run()
    evidence['weak_constraint'] = {'config': vars(bad.config), 'best_length': bad.best_length,
                                   'valid_restarts': len(bad.valid_restarts), 'final_matrix': bad.v.tolist()}
    (folder / 'verified_experiments.json').write_text(json.dumps(evidence, ensure_ascii=False, indent=2), encoding='utf-8')
    print('Saved results/verified_experiments.json; weak-constraint best=', bad.best_length)


if __name__ == '__main__':
    main()
