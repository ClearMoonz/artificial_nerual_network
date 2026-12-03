"""Qt bridge layer: animation timers keep numerical updates inspectable."""
import json
from pathlib import Path
import numpy as np
from PyQt5.QtCore import QObject, QTimer, QThread, pyqtProperty, pyqtSignal, pyqtSlot
from backend.discrete import DiscreteHopfield, small_demo, picture_patterns, hebbian, enumerate_basins, parse_matrix
from backend.tsp import HopfieldTank, TankConfig, demo_cities, exact_tour


def sampled(values, limit=1600):
    if len(values) <= limit:
        return [[i, float(v)] for i, v in enumerate(values)]
    indices = np.unique(np.linspace(0, len(values) - 1, limit).astype(int))
    return [[int(i), float(values[i])] for i in indices]


class BasinWorker(QThread):
    ready = pyqtSignal(str)
    failed = pyqtSignal(str)

    def __init__(self, weights, thresholds):
        super().__init__()
        self.weights, self.thresholds = weights.copy(), thresholds.copy()

    def run(self):
        try:
            self.ready.emit(json.dumps(enumerate_basins(self.weights, self.thresholds)))
        except Exception as exc:
            self.failed.emit(str(exc))


class SandboxBridge(QObject):
    changed = pyqtSignal()
    discreteLoaded = pyqtSignal(str, str, str)
    citiesLoaded = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.d_model = None
        self.t_model = None
        self.d_columns = 2
        self.demo_index = 0
        self._discrete = {}
        self._tsp = {}
        self._basins = []
        self._notice = '准备就绪。先载入示例，再单步或自动运行。'
        self._enumerating = False
        self.basin_worker = None
        self.d_timer = QTimer(self)
        self.d_timer.setInterval(300)
        self.d_timer.timeout.connect(self.stepDiscrete)
        self.t_timer = QTimer(self)
        self.t_timer.setInterval(40)
        self.t_timer.timeout.connect(self.tick_tsp)
        self.t_batch = 10
        self.exact = None
        self.loadDemo(0)
        self.loadCities(1)

    @pyqtProperty('QVariantMap', notify=changed)
    def discrete(self):
        return self._discrete

    @pyqtProperty('QVariantMap', notify=changed)
    def tsp(self):
        return self._tsp

    @pyqtProperty('QVariantList', notify=changed)
    def basins(self):
        return self._basins

    @pyqtProperty(str, notify=changed)
    def notice(self):
        return self._notice

    @pyqtProperty(bool, notify=changed)
    def enumerating(self):
        return self._enumerating

    def message(self, text):
        self._notice = text
        self.changed.emit()

    def publish_d(self):
        m = self.d_model
        match = '未命中存储图案'
        if m.n == 25:
            for name, pattern in zip(('A', 'X'), picture_patterns()):
                if np.array_equal(pattern, m.state):
                    match = '命中记忆 ' + name
                elif np.array_equal(-pattern, m.state):
                    match = '命中记忆 ' + name + ' 的反相图案'
        else:
            match = '4节点示例' if self.demo_index == 0 else '自定义网络'
        self._discrete = {'n': m.n, 'columns': self.d_columns, 'state': m.state.tolist(),
                          'energy': m.energy(), 'steps': m.steps, 'sweeps': m.sweeps,
                          'stable': m.stable, 'running': self.d_timer.isActive(),
                          'last': m.last_index, 'field': m.last_field,
                          'next': int(m.sequence[m.position]), 'match': match,
                          'history': sampled(m.history), 'order': m.order}
        self.changed.emit()

    @pyqtSlot()
    def emit_d_fields(self):
        m = self.d_model
        weights = '\n'.join(', '.join(f'{v:.6g}' for v in row) for row in m.weights)
        thresholds = ', '.join(f'{v:g}' for v in m.thresholds)
        state = ', '.join(str(v) for v in m.state)
        self.discreteLoaded.emit(weights, thresholds, state)

    @pyqtSlot(int)
    def loadDemo(self, index):
        self.d_timer.stop()
        self.demo_index = index
        if index == 0:
            weights, state = small_demo()
            self.d_columns = 2
        else:
            patterns = picture_patterns()
            weights, state = hebbian(patterns), patterns[index - 1].copy()
            self.d_columns = 5
        self.d_model = DiscreteHopfield(weights, state)
        self._basins = []
        self.publish_d()
        self.emit_d_fields()

    @pyqtSlot(str, str, str, int, str)
    def applyDiscrete(self, weights, thresholds, state, order, seed):
        try:
            w = parse_matrix(weights)
            s = parse_matrix(state).reshape(-1)
            th = parse_matrix(thresholds).reshape(-1) if thresholds.strip() else None
            m = DiscreteHopfield(w, s, th, 'fixed' if order == 0 else 'shuffle', int(seed))
            self.d_timer.stop()
            self.d_model = m
            self.d_columns = 5 if m.n == 25 else int(np.ceil(np.sqrt(m.n)))
            self._basins = []
            self.publish_d()
            self.message('已应用：净输入为0保持原状态；完整一轮无变化才确认稳定。')
        except Exception as exc:
            self.message('设置失败：' + str(exc))

    def replace_state(self, state):
        m = self.d_model
        self.d_timer.stop()
        self.d_model = DiscreteHopfield(m.weights, state, m.thresholds, m.order, m.seed)
        self.publish_d()
        self.emit_d_fields()

    @pyqtSlot(int)
    def flipCell(self, index):
        if 0 <= index < self.d_model.n and not self.d_timer.isActive():
            state = self.d_model.state.copy()
            state[index] *= -1
            self.replace_state(state)

    @pyqtSlot(str, str)
    def addNoise(self, percent, seed):
        try:
            rate, rng = float(percent) / 100, np.random.default_rng(int(seed))
            if not 0 <= rate <= 1:
                raise ValueError('噪声比例应为0～100')
            state = self.d_model.state.copy()
            count = int(round(rate * len(state)))
            state[rng.choice(len(state), count, replace=False)] *= -1
            self.replace_state(state)
            self.message(f'已翻转当前状态中的 {count} 个节点。噪声叠加于当前状态，可重新载入示例后再试。')
        except Exception as exc:
            self.message('噪声设置失败：' + str(exc))

    @pyqtSlot(str)
    def randomState(self, seed):
        try:
            self.replace_state(np.random.default_rng(int(seed)).choice([-1, 1], self.d_model.n))
        except Exception as exc:
            self.message(str(exc))

    @pyqtSlot(int)
    def setDiscreteDelay(self, ms):
        self.d_timer.setInterval(max(20, ms))

    @pyqtSlot()
    def stepDiscrete(self):
        m = self.d_model
        m.step()
        if m.stable or m.steps >= 20000:
            self.d_timer.stop()
        self.publish_d()
        if m.steps >= 20000 and not m.stable:
            self.message('达到20000次更新上限，请检查设置。')

    @pyqtSlot()
    def toggleDiscrete(self):
        if self.d_timer.isActive():
            self.d_timer.stop()
        elif not self.d_model.stable:
            self.d_timer.start()
        self.publish_d()

    @pyqtSlot()
    def enumerateBasins(self):
        if self._enumerating:
            return
        if self.d_model.n > 12:
            self.message('完整吸引域枚举只支持N≤12；25节点图案请演示单次恢复。')
            return
        self._enumerating = True
        self.basin_worker = BasinWorker(self.d_model.weights, self.d_model.thresholds)
        self.basin_worker.ready.connect(self.receive_basins)
        self.basin_worker.failed.connect(self.basin_error)
        self.basin_worker.finished.connect(self.basin_finished)
        self.basin_worker.start()
        self.message('正在后台枚举全部初态：固定按1→N更新，独立于当前随机更新设置。')

    @pyqtSlot(str)
    def receive_basins(self, data):
        self._basins = json.loads(data)
        self.message(f'枚举完成：{sum(r["count"] for r in self._basins)} 个初态，{len(self._basins)} 个吸引子；吸引域按固定顺序定义。')

    @pyqtSlot(str)
    def basin_error(self, error):
        self.message('枚举失败：' + error)

    @pyqtSlot()
    def basin_finished(self):
        self._enumerating = False
        self.changed.emit()

    @pyqtSlot()
    def emit_t_fields(self):
        self.citiesLoaded.emit('\n'.join(', '.join(f'{v:.5f}' for v in row) for row in self.t_model.cities))

    @pyqtSlot(int)
    def loadCities(self, index):
        cities = demo_cities(('square', 'eight', 'ten')[index])
        self.t_timer.stop()
        self.t_model = HopfieldTank(cities)
        self.exact = None
        self.publish_t()
        self.citiesLoaded.emit('\n'.join(', '.join(f'{v:.5f}' for v in row) for row in cities))

    @pyqtSlot(str, str, str, str, str, str, str, str)
    def prepareTsp(self, text, penalty, distance, temperature, step_size, iterations, restarts, seed):
        try:
            cfg = TankConfig(float(penalty), float(distance), float(temperature), float(step_size),
                             int(iterations), int(restarts), int(seed))
            cities = parse_matrix(text)
            model = HopfieldTank(cities, cfg)
            self.t_timer.stop()
            self.t_model, self.exact = model, None
            self.publish_t()
            self.message('TSP已初始化。当前候选为逐列最大值；仅阈值矩阵满足每行每列一个1时计入合法解。')
        except Exception as exc:
            self.message('TSP设置失败：' + str(exc))

    def publish_t(self):
        m = self.t_model
        valid, route = m.decode()
        binary = m.v > 0.5
        violations = int(np.sum(binary.sum(axis=0) != 1) + np.sum(binary.sum(axis=1) != 1))
        constraint, distance, binary_penalty, entropy = m.energy_parts(m.v)
        self._tsp = {'n': m.n, 'cities': m.cities.tolist(), 'values': m.v.reshape(-1).tolist(),
                     'route': route, 'valid': valid, 'violations': violations,
                     'bestRoute': m.best_route or [], 'bestLength': m.best_length if m.best_length is not None else -1,
                     'energy': m.energy(m.v), 'constraint': constraint, 'distance': distance,
                     'binaryPenalty': binary_penalty, 'entropy': entropy,
                     'restart': m.restart, 'restarts': m.config.restarts, 'iteration': m.iteration,
                     'iterations': m.config.iterations, 'finished': m.finished,
                     'validRestarts': len(m.valid_restarts), 'running': self.t_timer.isActive(),
                     'history': sampled(m.history), 'exactRoute': self.exact[0] if self.exact else [],
                     'exactLength': self.exact[1] if self.exact else -1,
                     'gap': (100 * (m.best_length / self.exact[1] - 1)) if self.exact and m.best_length is not None else -1}
        self.changed.emit()

    @pyqtSlot(int)
    def setTspSpeed(self, steps):
        self.t_batch = max(1, min(100, steps))

    def tick_tsp(self):
        for _ in range(self.t_batch):
            if not self.t_model.step():
                self.t_timer.stop()
                break
        self.publish_t()

    @pyqtSlot()
    def stepTsp(self):
        if not self.t_timer.isActive():
            self.t_model.step()
            self.publish_t()

    @pyqtSlot()
    def toggleTsp(self):
        if self.t_timer.isActive():
            self.t_timer.stop()
        elif not self.t_model.finished:
            self.t_timer.start()
        self.publish_t()

    @pyqtSlot()
    def exactTsp(self):
        try:
            self.exact = exact_tour(self.t_model.cities)
            self.publish_t()
            self.message('精确解仅作对照，未参与网络初始化、更新或路径修复。')
        except Exception as exc:
            self.message(str(exc))

    @pyqtSlot()
    def exportResults(self):
        try:
            folder = Path(__file__).parent / 'results'
            folder.mkdir(exist_ok=True)
            path = folder / 'last_session.json'
            data = {'discrete': self._discrete, 'weights': self.d_model.weights.tolist(),
                    'thresholds': self.d_model.thresholds.tolist(), 'basins': self._basins,
                    'tsp': self._tsp, 'tsp_config': vars(self.t_model.config),
                    'tsp_restart_results': self.t_model.records}
            path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')
            self.message('已导出：' + str(path))
        except Exception as exc:
            self.message('导出失败：' + str(exc))

    def shutdown(self):
        self.d_timer.stop()
        self.t_timer.stop()
        if self.basin_worker:
            self.basin_worker.wait()
