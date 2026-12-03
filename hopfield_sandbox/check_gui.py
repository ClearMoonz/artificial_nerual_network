"""Exercise real QML buttons, asynchronous basin enumeration, animation, resizing."""
import os
import sys
import traceback
from pathlib import Path
os.environ['QT_QPA_PLATFORM'] = 'windows' if sys.platform == 'win32' else 'offscreen'
os.environ['QT_QUICK_BACKEND'] = 'software'
if sys.platform != 'win32':
    os.environ['QT_QPA_FONTDIR'] = str(Path(os.environ.get('WINDIR', 'C:/Windows')) / 'Fonts')
from qt_runtime import configure
configure()
from PyQt5.QtCore import QObject, QUrl, QTimer, QMetaObject
from PyQt5.QtQuick import QQuickWindow
from PyQt5.QtWidgets import QApplication
from PyQt5.QtQml import QQmlApplicationEngine
from PyQt5 import sip
from bridge import SandboxBridge
from bm_bridge import BoltzmannBridge

ROOT = Path(__file__).parent
(ROOT / 'results').mkdir(exist_ok=True)
app = QApplication([])
app.setQuitOnLastWindowClosed(False)
engine = QQmlApplicationEngine()
bridge = SandboxBridge()
bm_bridge = BoltzmannBridge()
engine.rootContext().setContextProperty('lab', bridge)
engine.rootContext().setContextProperty('bmLab', bm_bridge)
engine.load(QUrl.fromLocalFile(str(ROOT / 'frontend/Main.qml')))
if not engine.rootObjects():
    raise SystemExit('QML load failed')
window = engine.rootObjects()[0]
window.setOpacity(0)
success = False
grab = None
phase = 'resize_review'
screenshots = []
review_sizes = [(1220, 850), (1700, 1150), (1900, 850), (1050, 740), (1100, 1200)]
review_cases = [(page, w, h) for page in (0, 1, 2) for w, h in review_sizes]
review_index = 0


def click(name):
    item = window.findChild(QObject, name)
    assert item is not None, name
    QMetaObject.invokeMethod(item, 'clicked')


def capture(filename, next_phase):
    global grab, phase
    phase = 'capturing'
    page = window.findChild(QObject, 'tabs').property('currentIndex')
    plot = window.findChild(QObject, ('discretePlot', 'tspPlot', 'bmEnergyPlot')[page])
    sidebar = window.findChild(QObject, ('discreteSettings', 'tspSettings', 'bmSettings')[page])
    card = window.findChild(QObject, 'stateCard')
    assert plot.height() <= (360 if page == 0 else 280) + 1
    assert abs(card.width() - card.height()) < 1
    assert 329 <= sidebar.width() <= 441
    print('Capturing', filename, flush=True)
    grab = window.contentItem().grabToImage()
    assert grab is not None
    def saved():
        global phase
        try:
            image = grab.image()
            assert not image.isNull()
            assert image.save(str(ROOT / 'results' / filename))
            screenshots.append(filename)
            print('Saved', filename, flush=True)
            phase = next_phase
        except Exception:
            traceback.print_exc(); app.quit()
    grab.ready.connect(saved)


def tick():
    global phase, success, review_index
    try:
        if phase in ('resize_review', 'resize_capture'):
            print('Layout phase', phase, review_index, flush=True)
        if phase == 'resize_review':
            if review_index < len(review_cases):
                page, w, h = review_cases[review_index]
                window.findChild(QObject, 'tabs').setProperty('currentIndex', page)
                window.setWidth(w); window.setHeight(h)
                phase = 'resize_capture'
            else:
                window.findChild(QObject, 'tabs').setProperty('currentIndex', 0)
                window.setWidth(1360); window.setHeight(940)
                phase = 'start'
        elif phase == 'resize_capture':
            page, w, h = review_cases[review_index]
            review_index += 1
            capture(f'layout-page{page+1}-{w}x{h}.png', 'resize_review')
        elif phase == 'start':
            click('discreteStep')
            assert bridge.d_model.steps == 1
            click('enumerateButton')
            phase = 'basins'
        elif phase == 'basins' and not bridge.enumerating:
            assert len(bridge.basins) == 4
            assert sum(r['count'] for r in bridge.basins) == 16
            while not bridge.d_model.stable:
                bridge.stepDiscrete()
            capture('discrete-1360x940.png', 'wide')
        elif phase == 'wide':
            window.setWidth(1600); window.setHeight(1000); phase = 'wide_wait'
        elif phase == 'wide_wait':
            capture('discrete-1600x1000.png', 'small')
        elif phase == 'small':
            window.setWidth(1050); window.setHeight(740); phase = 'small_wait'
        elif phase == 'small_wait':
            capture('discrete-1050x740.png', 'picture')
        elif phase == 'picture':
            window.setWidth(1360); window.setHeight(940)
            window.findChild(QObject, 'discreteDemo').setProperty('currentIndex', 1)
            bridge.loadDemo(1); bridge.addNoise('20', '42')
            bridge.d_model.settle(); bridge.publish_d()
            assert bridge.discrete['match'] == '命中记忆 A'
            phase = 'picture_wait'
        elif phase == 'picture_wait':
            capture('pattern-restoration.png', 'tsp')
        elif phase == 'tsp':
            window.findChild(QObject, 'tabs').setProperty('currentIndex', 1)
            bridge.loadCities(1)
            click('tspPrepare')
            bridge.setTspSpeed(100)
            click('tspRun')
            phase = 'tsp_wait'
        elif phase == 'tsp_wait' and bridge.t_model.finished:
            click('exactButton')
            assert bridge.tsp['bestLength'] > 0
            assert abs(bridge.tsp['gap']) < 1e-8
            capture('tsp-eight-cities.png', 'tsp_wide')
        elif phase == 'tsp_wide':
            window.setWidth(1600); window.setHeight(1000); phase = 'tsp_wide_wait'
        elif phase == 'tsp_wide_wait':
            capture('tsp-1600x1000.png', 'validation')
        elif phase == 'validation':
            old = bridge.t_model
            bridge.prepareTsp('0,0\n0,0\n1,1', '2', '1', '.02', '.1', '800', '8', '42')
            assert bridge.t_model is old and '不能重复' in bridge.notice
            window.setWidth(1360); window.setHeight(940)
            window.findChild(QObject, 'tabs').setProperty('currentIndex', 2)
            bm_bridge.loadPreset(0)
            click('bmStep')
            assert bm_bridge.model.steps == 1 and bm_bridge.model.last is not None
            click('bmPrepare')
            assert bm_bridge.model.steps == 0
            bm_bridge.setSpeed(200)
            click('bmRun')
            phase = 'bm_wait'
        elif phase == 'bm_wait' and bm_bridge.model.finished:
            assert bm_bridge.model.sample_count == 10000
            assert bm_bridge.model.law_distance < 1e-12
            assert bm_bridge.model.empirical_distance < 0.035
            assert bm_bridge.snapshot['most_probable_states'] == ['111']
            bm_bridge.exportResults()
            assert (ROOT / 'results/bm_session.json').exists()
            capture('bm-thermal-equilibrium.png', 'bm_wide')
        elif phase == 'bm_wide':
            window.setWidth(1700); window.setHeight(1150); phase = 'bm_wide_capture'
        elif phase == 'bm_wide_capture':
            capture('bm-thermal-1700x1150.png', 'bm_small')
        elif phase == 'bm_small':
            window.setWidth(1050); window.setHeight(740); phase = 'bm_small_capture'
        elif phase == 'bm_small_capture':
            capture('bm-thermal-1050x740.png', 'bm_validation')
        elif phase == 'bm_validation':
            import numpy as np
            bm_bridge.loadPreset(1)
            np.testing.assert_allclose(bm_bridge.model.equilibrium, 0.125)
            bm_bridge.loadPreset(2)
            assert bm_bridge.model.config.temperature == 0.3
            old = bm_bridge.model
            bm_bridge.prepare('0,1,0\n1,0,0\n0,0,0', '0,0,0', '0,0,0', '0', '12000', '2000', '42')
            assert bm_bridge.model is old and '温度' in bm_bridge.notice
            print('GUI OK: three pages, resizing, basin enumeration, recall, TSP, BM Gibbs sampling, exact equilibrium, export and input checks')
            print('Screenshots:', ', '.join(screenshots))
            success = True
            app.quit()
    except Exception:
        traceback.print_exc(); app.quit()


timer = QTimer()
timer.setInterval(200)
timer.timeout.connect(tick)
timer.start()
QTimer.singleShot(60000, app.quit)
app.aboutToQuit.connect(bridge.shutdown)
app.aboutToQuit.connect(bm_bridge.shutdown)
app.exec_()
sip.delete(engine)
raise SystemExit(0 if success else 1)
