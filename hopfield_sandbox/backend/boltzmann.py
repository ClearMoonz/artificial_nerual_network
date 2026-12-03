"""Three binary stochastic neurons at fixed temperature, random-scan Gibbs.

E(s) = -s.T W s / 2 - b.T s, s in {0,1}^3. All eight states are enumerated
to obtain the exact Boltzmann distribution and the random-scan transition matrix.
The deterministic law q[k+1]=q[k]P is tracked separately from one sampled chain.
"""
from dataclasses import dataclass
from itertools import product
import numpy as np


@dataclass
class BMConfig:
    temperature: float = 1.0
    total_steps: int = 12000
    burn_in: int = 2000
    seed: int = 42
    equilibrium_tolerance: float = 0.001

    def validate(self):
        if not np.isfinite(self.temperature) or self.temperature <= 0:
            raise ValueError('温度T必须是大于0的有限数值')
        if not isinstance(self.total_steps, int) or not 1 <= self.total_steps <= 200000:
            raise ValueError('总更新次数必须为1～200000的整数')
        if not isinstance(self.burn_in, int) or not 0 <= self.burn_in < self.total_steps:
            raise ValueError('预热次数必须为非负整数，并且小于总更新次数')
        if not isinstance(self.seed, int) or self.seed < 0:
            raise ValueError('随机种子必须为非负整数')
        if not np.isfinite(self.equilibrium_tolerance) or not 0 < self.equilibrium_tolerance < 1:
            raise ValueError('分布判定阈值必须在0和1之间')


def demo_bm(index=0):
    weights = np.array([[0, 1, -0.5], [1, 0, 0.8], [-0.5, 0.8, 0]], dtype=float)
    biases = np.array([0.3, -0.1, 0.2])
    temperature = 1.0
    if index == 1:
        weights, biases = np.zeros((3, 3)), np.zeros(3)
    elif index == 2:
        temperature = 0.3
    elif index == 3:
        temperature = 3.0
    return weights, biases, np.array([0, 0, 0]), BMConfig(temperature=temperature)


class BoltzmannMachine:
    def __init__(self, weights, biases, initial=(0, 0, 0), config=None):
        self.config = config or BMConfig()
        self.config.validate()
        self.weights = np.asarray(weights, dtype=float).copy()
        self.biases = np.asarray(biases, dtype=float).copy()
        raw_state = np.asarray(initial)
        if self.weights.shape != (3, 3) or not np.isfinite(self.weights).all():
            raise ValueError('BM权值必须是3×3的有限数值矩阵')
        if not np.allclose(self.weights, self.weights.T, atol=1e-12, rtol=0):
            raise ValueError('BM权值必须对称')
        if not np.allclose(np.diag(self.weights), 0, atol=1e-12, rtol=0):
            raise ValueError('BM权值对角线必须为0')
        if self.biases.shape != (3,) or not np.isfinite(self.biases).all():
            raise ValueError('偏置必须是3个有限数值')
        if raw_state.shape != (3,) or not np.isin(raw_state, [0, 1]).all():
            raise ValueError('初始状态必须是3个0或1')
        self.weights = (self.weights + self.weights.T) / 2
        np.fill_diagonal(self.weights, 0)
        self.initial = raw_state.astype(int).copy()
        self.state = self.initial.copy()
        self.states = np.array(list(product((0, 1), repeat=3)), dtype=int)
        self.energies = np.array([self.energy(s) for s in self.states])
        # Shift before exponentiation; no exp(+large number) or partition overflow.
        shifted = -(self.energies - self.energies.min()) / self.config.temperature
        masses = np.exp(shifted)
        self.equilibrium = masses / masses.sum()
        self.log_partition = float(-self.energies.min() / self.config.temperature + np.log(masses.sum()))
        self.transition = self._transition_matrix()
        self.law = np.zeros(8)
        self.law[self.state_index(self.state)] = 1
        self.rng = np.random.default_rng(self.config.seed)
        self.counts = np.zeros(8, dtype=int)
        self.steps = 0
        self.last_node = -1
        self.last = None
        self.energy_history = [self.energy()]
        self.distance_history = [self.law_distance]
        self.equilibrium_step = 0 if self.law_distance <= self.config.equilibrium_tolerance else None
        self.recent = []

    @staticmethod
    def state_index(state):
        return int(np.asarray(state) @ np.array([4, 2, 1]))

    @staticmethod
    def sigmoid(value):
        z = float(value)
        e = np.exp(-abs(z))
        return float(1 / (1 + e) if z >= 0 else e / (1 + e))

    def energy(self, state=None):
        s = self.state if state is None else np.asarray(state, dtype=float)
        return float(-0.5 * s @ self.weights @ s - self.biases @ s)

    def conditional(self, node, state=None):
        s = self.state if state is None else state
        field = float(self.weights[node] @ s + self.biases[node])
        return self.sigmoid(field / self.config.temperature)

    def _transition_matrix(self):
        matrix = np.zeros((8, 8))
        for row, state in enumerate(self.states):
            for node in range(3):
                p = self.conditional(node, state)
                for value, chance in ((0, 1 - p), (1, p)):
                    next_state = state.copy()
                    next_state[node] = value
                    matrix[row, self.state_index(next_state)] += chance / 3
        return matrix

    @property
    def finished(self):
        return self.steps >= self.config.total_steps

    @property
    def sample_count(self):
        return int(self.counts.sum())

    @property
    def empirical(self):
        return self.counts / self.sample_count if self.sample_count else np.zeros(8)

    @property
    def law_distance(self):
        return float(0.5 * np.abs(self.law - self.equilibrium).sum())

    @property
    def empirical_distance(self):
        return float(0.5 * np.abs(self.empirical - self.equilibrium).sum()) if self.sample_count else None

    def step(self):
        if self.finished:
            return False
        node = int(self.rng.integers(3))
        probability = self.conditional(node)
        draw = float(self.rng.random())
        old_state = self.state.copy()
        old_energy = self.energy()
        self.last_node = node
        self.state[node] = int(draw < probability)
        self.steps += 1
        self.law = self.law @ self.transition
        self.law /= self.law.sum()
        if self.steps > self.config.burn_in:
            self.counts[self.state_index(self.state)] += 1
        distance = self.law_distance
        if self.equilibrium_step is None and distance <= self.config.equilibrium_tolerance:
            self.equilibrium_step = self.steps
        energy = self.energy()
        self.energy_history.append(energy)
        self.distance_history.append(distance)
        self.last = {'step': self.steps, 'node': node, 'field': float(self.weights[node] @ old_state + self.biases[node]),
                     'probability': probability, 'draw': draw, 'old': old_state.tolist(),
                     'new': self.state.tolist(), 'before_energy': old_energy, 'energy': energy}
        self.recent.append(self.last)
        self.recent = self.recent[-12:]
        return True

    def run(self):
        while self.step():
            pass
        return self.empirical

    def report(self):
        labels = [''.join(map(str, s)) for s in self.states]
        most = np.flatnonzero(np.isclose(self.equilibrium, self.equilibrium.max(), atol=1e-12, rtol=0))
        return {'config': vars(self.config), 'weights': self.weights.tolist(), 'biases': self.biases.tolist(),
                'initial': self.initial.tolist(), 'last_state': self.state.tolist(), 'steps': self.steps,
                'samples': self.sample_count, 'energy': self.energy(), 'energies': self.energies.tolist(),
                'state_labels': labels, 'equilibrium': self.equilibrium.tolist(),
                'empirical': self.empirical.tolist(), 'counts': self.counts.tolist(),
                'law': self.law.tolist(), 'transition': self.transition.tolist(),
                'law_tv': self.law_distance, 'empirical_tv': self.empirical_distance,
                'equilibrium_step': self.equilibrium_step, 'most_probable_states': [labels[i] for i in most],
                'max_probability': float(self.equilibrium.max()),
                'mean_energy_exact': float(self.equilibrium @ self.energies),
                'mean_energy_empirical': float(self.empirical @ self.energies) if self.sample_count else None,
                'stationarity_error': float(np.max(np.abs(self.equilibrium @ self.transition - self.equilibrium))),
                'log_partition': self.log_partition}
