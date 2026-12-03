"""Bipolar Hopfield network: in-place asynchronous updates and basin enumeration."""
from itertools import product
import numpy as np


def hebbian(patterns):
    patterns = np.asarray(patterns, dtype=float)
    if patterns.ndim != 2 or not patterns.size or not np.isin(patterns, [-1, 1]).all():
        raise ValueError('记忆模式必须为只包含 -1/+1 的二维矩阵')
    weights = patterns.T @ patterns / patterns.shape[1]
    np.fill_diagonal(weights, 0)
    return weights


def picture_patterns():
    rows = [('01110', '10001', '11111', '10001', '10001'),
            ('10001', '01010', '00100', '01010', '10001')]
    return np.array([[2 * int(bit) - 1 for row in p for bit in row] for p in rows])


class DiscreteHopfield:
    def __init__(self, weights, state, thresholds=None, order='fixed', seed=42):
        self.weights = np.array(weights, dtype=float, copy=True)
        raw_state = np.asarray(state)
        if not np.isin(raw_state, [-1, 1]).all():
            raise ValueError('状态只能包含 -1/+1，不能包含小数或0')
        self.state = np.array(state, dtype=int, copy=True)
        self.n = len(self.state)
        self.thresholds = np.zeros(self.n) if thresholds is None else np.array(thresholds, dtype=float)
        if not 1 <= self.n <= 100 or self.state.ndim != 1 or not np.isin(self.state, [-1, 1]).all():
            raise ValueError('状态必须是长度1～100、只含 -1/+1 的向量')
        if self.weights.shape != (self.n, self.n) or not np.isfinite(self.weights).all():
            raise ValueError('权值必须是有限数值的 N×N 矩阵')
        if not np.allclose(self.weights, self.weights.T, atol=1e-12, rtol=0):
            raise ValueError('权值矩阵必须对称，才能保证能量不增加')
        if not np.allclose(np.diag(self.weights), 0, atol=1e-12, rtol=0):
            raise ValueError('对角线必须为0（无自连接）')
        if self.thresholds.shape != (self.n,) or not np.isfinite(self.thresholds).all():
            raise ValueError('阈值必须为长度N的有限数值向量')
        if order not in ('fixed', 'shuffle'):
            raise ValueError('未知更新顺序')
        # Remove tolerance-sized asymmetries so the energy identity holds exactly.
        self.weights = (self.weights + self.weights.T) / 2
        np.fill_diagonal(self.weights, 0)
        self.order = order
        self.seed = seed
        self.rng = np.random.default_rng(seed)
        self.sequence = np.arange(self.n)
        self.position = self.steps = self.sweeps = self.changes = 0
        self.stable = False
        self.last_index = -1
        self.last_field = 0.0
        self.history = [self.energy()]

    def energy(self, state=None):
        s = self.state if state is None else np.asarray(state)
        return float(-0.5 * s @ self.weights @ s + self.thresholds @ s)

    def is_fixed(self):
        fields = self.weights @ self.state - self.thresholds
        return bool(np.all((fields == 0) | (fields * self.state > 0)))

    def step(self):
        if self.stable:
            return False
        if self.position == 0:
            self.changes = 0
            if self.order == 'shuffle':
                self.sequence = self.rng.permutation(self.n)
        index = int(self.sequence[self.position])
        field = float(self.weights[index] @ self.state - self.thresholds[index])
        old = int(self.state[index])
        new = 1 if field > 0 else -1 if field < 0 else old
        self.state[index] = new  # Immediately visible to the next neuron.
        self.changes += int(new != old)
        self.last_index, self.last_field = index, field
        self.steps += 1
        self.position += 1
        self.history.append(self.energy())
        if self.position == self.n:
            self.sweeps += 1
            self.position = 0
            self.stable = self.changes == 0
        return True

    def settle(self, max_steps=100000):
        while not self.stable and self.steps < max_steps:
            self.step()
        if not self.stable:
            raise RuntimeError('达到更新次数上限，尚未确认稳定')
        return self.state.copy()


def enumerate_basins(weights, thresholds=None):
    """Exact enumeration for a FIXED cyclic schedule, starting at neuron 0."""
    n = len(weights)
    if n > 12:
        raise ValueError('完整枚举只支持最多12个神经元；图案模式请使用单次恢复')
    basins = {}
    for initial in product((-1, 1), repeat=n):
        network = DiscreteHopfield(weights, initial, thresholds)
        attractor = tuple(int(v) for v in network.settle())
        row = basins.setdefault(attractor, {'state': list(attractor), 'energy': network.energy(),
                                            'count': 0, 'initials': []})
        row['count'] += 1
        row['initials'].append(list(initial))
    return sorted(basins.values(), key=lambda r: (r['energy'], r['state']))


def small_demo():
    w = np.array([[0, 1, 0, 0], [1, 0, 0, 0], [0, 0, 0, 1], [0, 0, 1, 0]], dtype=float)
    return w, np.array([1, -1, 1, -1])


def parse_matrix(text):
    rows = [[float(t) for t in line.replace(',', ' ').replace('，', ' ').split()]
            for line in text.splitlines() if line.strip()]
    try:
        return np.array(rows, dtype=float)
    except ValueError as exc:
        raise ValueError('矩阵每行必须有相同列数') from exc
