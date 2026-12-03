"""Continuous Hopfield-Tank variant with explicit energy and accepted Euler steps.

Binary tour constraints are relaxed to [0,1]. A finite-gain logistic neuron adds
an entropy integral to the Lyapunov energy. No permutation repair or 2-opt is
performed by this network; only threshold-valid tours count as solutions.
"""
from dataclasses import dataclass
import numpy as np


@dataclass
class TankConfig:
    penalty: float = 2.0
    distance_weight: float = 1.0
    temperature: float = 0.02
    step_size: float = 0.1
    iterations: int = 800
    restarts: int = 8
    seed: int = 42

    def validate(self):
        for name in ('penalty', 'distance_weight', 'temperature', 'step_size'):
            value = getattr(self, name)
            if not np.isfinite(value) or value <= 0:
                raise ValueError(f'{name} 必须为有限正数')
        if not isinstance(self.iterations, int) or not isinstance(self.restarts, int) or not 1 <= self.iterations <= 20000 or not 1 <= self.restarts <= 100:
            raise ValueError('每次迭代数应为1～20000，重启次数为1～100')
        if not isinstance(self.seed, int) or self.seed < 0:
            raise ValueError('随机种子必须非负')


def demo_cities(name='eight'):
    if name == 'square':
        return np.array([[0, 0], [1, 0], [1, 1], [0, 1]], dtype=float)
    if name == 'ten':
        return np.random.default_rng(19).uniform(0, 100, (10, 2))
    return np.array([[10, 10], [45, 5], [85, 15], [95, 55],
                     [70, 90], [30, 95], [5, 60], [45, 50]], dtype=float)


def distances(cities):
    xy = np.asarray(cities, dtype=float)
    return np.linalg.norm(xy[:, None, :] - xy[None, :, :], axis=2)


def route_length(route, d):
    return float(sum(d[route[i], route[(i + 1) % len(route)]] for i in range(len(route))))


def exact_tour(cities):
    """Held-Karp DP, anchored at city 0. A comparator, NEVER a network output."""
    n = len(cities)
    if not 3 <= n <= 10:
        raise ValueError('精确解对照支持3～10个城市')
    d = distances(cities)
    costs, parents = {}, {}
    for j in range(1, n):
        costs[(1 << j, j)] = d[0, j]
        parents[(1 << j, j)] = 0
    for mask in range(1 << n):
        if mask & 1:
            continue
        for end in range(1, n):
            key = (mask, end)
            if key not in costs:
                continue
            for nxt in range(1, n):
                if mask & (1 << nxt):
                    continue
                new_key = (mask | (1 << nxt), nxt)
                value = costs[key] + d[end, nxt]
                if value < costs.get(new_key, np.inf):
                    costs[new_key] = value
                    parents[new_key] = end
    full = ((1 << n) - 1) ^ 1
    end = min(range(1, n), key=lambda j: costs[(full, j)] + d[j, 0])
    optimal = float(costs[(full, end)] + d[end, 0])
    route, mask = [], full
    while end:
        route.append(end)
        previous = parents[(mask, end)]
        mask ^= 1 << end
        end = previous
    return [0] + list(reversed(route)), optimal


class HopfieldTank:
    def __init__(self, cities, config=None):
        self.config = config or TankConfig()
        self.config.validate()
        self.cities = np.array(cities, dtype=float)
        if self.cities.ndim != 2 or self.cities.shape[1] != 2 or not 3 <= len(self.cities) <= 20:
            raise ValueError('需要3～20个城市，每行填写 x,y 坐标')
        if not np.isfinite(self.cities).all() or len(np.unique(self.cities, axis=0)) != len(self.cities):
            raise ValueError('城市坐标必须是有限数值且不能重复')
        self.n = len(self.cities)
        self.d = distances(self.cities)
        if not np.isfinite(self.d).all() or self.d.max() == 0:
            raise ValueError('坐标数值过大或城市距离无效')
        self.normalized_d = self.d / self.d.max()
        self.rng = np.random.default_rng(self.config.seed)
        self.restart = self.iteration = 0
        self.finished = False
        self.best_route = None
        self.best_length = None
        self.valid_restarts = set()
        self.records = []
        self._initialize()

    @staticmethod
    def sigmoid(z):
        a = np.exp(-np.abs(z))
        return np.where(z >= 0, 1 / (1 + a), a / (1 + a))

    def _initialize(self):
        self.restart += 1
        self.iteration = 0
        # Perturb every neuron, without a supplied route or permutation seed.
        v = np.clip(1 / self.n + self.rng.normal(0, 0.04, (self.n, self.n)), 0.001, 0.999)
        self.u = self.config.temperature * np.log(v / (1 - v))
        self.v = v
        self.history = [self.energy(v)]
        self.last_step = 0.0

    def energy_parts(self, v):
        cfg = self.config
        row = v.sum(axis=1) - 1
        col = v.sum(axis=0) - 1
        constraint = cfg.penalty / 2 * (row @ row + col @ col)
        path = cfg.distance_weight * np.sum(v * (self.normalized_d @ np.roll(v, -1, axis=1)))
        q = np.clip(v, 1e-15, 1 - 1e-15)
        # Binary-output penalty discourages the uniform fractional fixed point.
        binary = cfg.penalty * np.sum(v * (1 - v))
        entropy = cfg.temperature * np.sum(q * np.log(q) + (1 - q) * np.log1p(-q))
        return float(constraint), float(path), float(binary), float(entropy)

    def energy(self, v):
        return float(sum(self.energy_parts(v)))

    def gradient(self, v):
        cfg = self.config
        return (cfg.penalty * ((v.sum(axis=1) - 1)[:, None] + (v.sum(axis=0) - 1)[None, :])
                + cfg.penalty * (1 - 2 * v)
                + cfg.distance_weight * (self.normalized_d @ (np.roll(v, -1, axis=1) + np.roll(v, 1, axis=1))))

    def decode(self):
        binary = self.v > 0.5
        valid = bool(np.all(binary.sum(axis=0) == 1) and np.all(binary.sum(axis=1) == 1))
        route = np.argmax(self.v, axis=0).astype(int).tolist()
        return valid, route

    def step(self):
        if self.finished:
            return False
        if self.iteration >= self.config.iterations:
            if self.restart >= self.config.restarts:
                self.finished = True
                return False
            self._initialize()
        cfg = self.config
        # Continuous finite-gain Hopfield dynamics: du/dt = -u - dE0/dv.
        direction = -self.u - self.gradient(self.v)
        old_energy = self.energy(self.v)
        dt = cfg.step_size
        for _ in range(35):
            proposed_u = self.u + dt * direction
            proposed_v = self.sigmoid(proposed_u / cfg.temperature)
            proposed_energy = self.energy(proposed_v)
            if np.isfinite(proposed_energy) and proposed_energy <= old_energy + 1e-12:
                break
            dt *= 0.5
        else:
            proposed_u, proposed_v, proposed_energy, dt = self.u, self.v, old_energy, 0.0
        self.u, self.v, self.last_step = proposed_u, proposed_v, dt
        self.iteration += 1
        self.history.append(proposed_energy)
        valid, route = self.decode()
        if valid:
            self.valid_restarts.add(self.restart)
            length = route_length(route, self.d)
            if self.best_length is None or length < self.best_length:
                self.best_route, self.best_length = route, length
        if self.iteration == cfg.iterations:
            self.records.append({'restart': self.restart, 'valid': valid,
                                 'energy': proposed_energy, 'best_length': self.best_length})
        return True

    def run(self):
        while self.step():
            pass
        return self.best_route
