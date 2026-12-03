"""Qt animation and exact-equilibrium presentation for the three-neuron BM."""
import json
from pathlib import Path
import numpy as np
from PyQt5.QtCore import QObject, QTimer, pyqtProperty, pyqtSignal, pyqtSlot
from backend.discrete import parse_matrix
from backend.boltzmann import BMConfig, BoltzmannMachine, demo_bm


def curve(values, limit=1200):
    indices = np.unique(np.linspace(0, len(values) - 1, min(limit, len(values))).astype(int))
    return [[int(i), float(values[i])] for i in indices]


class BoltzmannBridge(QObject):
    changed = pyqtSignal()
    loaded = pyqtSignal(str, str, str, str, str, str, str)

    def __init__(self):
        super().__init__()
        self.timer = QTimer(self)
        self.timer.setInterval(40)
        self.timer.timeout.connect(self.tick)
        self.batch = 50
        self._notice = 'BM使用0/1状态；固定温度下，每次随机选择一个神经元更新。'
        self._snapshot = {}
        self.preset_index = 0
        self.model = None
        self.loadPreset(0)

    @pyqtProperty('QVariantMap', notify=changed)
    def snapshot(self):
        return self._snapshot

    @pyqtProperty(str, notify=changed)
    def notice(self):
        return self._notice

    def message(self, text):
        self._notice = text
        self.changed.emit()

    def publish(self):
        m = self.model
        r = m.report()
        self._snapshot = {**r, 'preset': self.preset_index, 'batch': self.batch, 'state': m.state.tolist(), 'running': self.timer.isActive(),
                          'finished': m.finished, 'lastNode': m.last_node,
                          'last': m.last or {}, 'temperature': m.config.temperature,
                          'totalSteps': m.config.total_steps, 'burnIn': m.config.burn_in,
                          'energyHistory': curve(m.energy_history), 'distanceHistory': curve(m.distance_history),
                          'equilibrated': m.law_distance <= m.config.equilibrium_tolerance,
                          'recent': list(reversed(m.recent)),
                          'rows': [{'label': r['state_labels'][i], 'energy': float(m.energies[i]),
                                    'exact': float(m.equilibrium[i]), 'empirical': float(m.empirical[i]),
                                    'law': float(m.law[i]), 'count': int(m.counts[i]),
                                    'most': r['state_labels'][i] in r['most_probable_states']}
                                   for i in range(8)]}
        self.changed.emit()

    @pyqtSlot()
    def fields(self):
        m = self.model
        w = '\n'.join(', '.join(f'{v:g}' for v in row) for row in m.weights)
        b = ', '.join(f'{v:g}' for v in m.biases)
        s = ', '.join(str(v) for v in m.initial)
        self.loaded.emit(w, b, s, str(m.config.temperature), str(m.config.total_steps),
                         str(m.config.burn_in), str(m.config.seed))

    @pyqtSlot(int)
    def loadPreset(self, index):
        self.timer.stop()
        self.preset_index = index
        self.model = BoltzmannMachine(*demo_bm(index))
        self.publish()
        self.fields()

    @pyqtSlot(str, str, str, str, str, str, str)
    def prepare(self, weights, biases, initial, temperature, steps, burn_in, seed):
        try:
            cfg = BMConfig(float(temperature), int(steps), int(burn_in), int(seed))
            model = BoltzmannMachine(parse_matrix(weights), parse_matrix(biases).reshape(-1),
                                     parse_matrix(initial).reshape(-1), cfg)
            self.timer.stop()
            self.model = model
            self.preset_index = -1
            self.publish()
            self.message('已计算8种状态的精确热平衡分布。点击“单步”观察随机更新，或开始采样。')
        except Exception as exc:
            self.message('BM设置失败：' + str(exc))

    @pyqtSlot()
    def step(self):
        if not self.timer.isActive():
            self.model.step()
            self.publish()

    @pyqtSlot()
    def toggle(self):
        if self.timer.isActive():
            self.timer.stop()
        elif not self.model.finished:
            self.timer.start()
        self.publish()

    @pyqtSlot(int)
    def setSpeed(self, updates):
        self.batch = max(1, min(200, updates))
        self.publish()

    def tick(self):
        for _ in range(self.batch):
            if not self.model.step():
                break
        if self.model.finished:
            self.timer.stop()
            self._notice = '采样完成。热平衡由8状态概率表确定；末次状态是其中一次随机取样。'
        self.publish()

    @pyqtSlot()
    def exportResults(self):
        try:
            path = Path(__file__).parent / 'results' / 'bm_session.json'
            path.parent.mkdir(exist_ok=True)
            result = self.model.report()
            result['energy_history'] = self.model.energy_history
            result['law_tv_history'] = self.model.distance_history
            result['last_update'] = self.model.last
            path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
            self.message('BM结果已导出：' + str(path))
        except Exception as exc:
            self.message('BM导出失败：' + str(exc))

    def shutdown(self):
        self.timer.stop()
