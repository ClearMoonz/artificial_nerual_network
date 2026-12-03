import sys
import logging
import faulthandler
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LOG_PATH = ROOT / 'results' / 'startup.log'
LOG_PATH.parent.mkdir(exist_ok=True)
log = logging.getLogger('hopfield.startup')
log.setLevel(logging.INFO)
log_file = logging.FileHandler(LOG_PATH, mode='w', encoding='utf-8')
log_file.setFormatter(logging.Formatter('%(asctime)s %(levelname)s %(message)s'))
log.addHandler(log_file)
fault_file = (ROOT / 'results' / 'native_fault.log').open('w', encoding='utf-8')
faulthandler.enable(file=fault_file)


def main():
    log.info('Python: %s; version: %s; argv: %r', sys.executable, sys.version, sys.argv)
    from qt_runtime import configure
    configure()
    import os
    log.info('Qt renderer: %s; working directory: %s', os.environ.get('QT_QUICK_BACKEND'), Path.cwd())
    from PyQt5.QtCore import QObject, QUrl, QTimer, qInstallMessageHandler, QtCriticalMsg, QtFatalMsg
    from PyQt5.QtWidgets import QApplication
    from PyQt5.QtQml import QQmlApplicationEngine
    from PyQt5.QtQuick import QQuickWindow
    from PyQt5 import sip
    from bridge import SandboxBridge
    from bm_bridge import BoltzmannBridge

    def qt_message(kind, context, message):
        log.warning('Qt: %s', message)
        if kind in (QtCriticalMsg, QtFatalMsg):
            print(message, file=sys.stderr, flush=True)

    qInstallMessageHandler(qt_message)
    app = QApplication(sys.argv)
    app.setApplicationName('Hopfield 神经网络沙箱')
    engine = QQmlApplicationEngine()
    bridge = SandboxBridge()
    bm_bridge = BoltzmannBridge()
    engine.rootContext().setContextProperty('lab', bridge)
    engine.rootContext().setContextProperty('bmLab', bm_bridge)
    qml_path = ROOT / 'frontend' / 'Main.qml'
    log.info('Loading QML: %s', qml_path)
    engine.load(QUrl.fromLocalFile(str(qml_path)))
    if not engine.rootObjects():
        log.error('No QML root window was created')
        print('Window creation failed. See: ' + str(LOG_PATH), file=sys.stderr, flush=True)
        return 1
    window = engine.rootObjects()[0]
    if '--bm' in sys.argv:
        window.findChild(QObject, 'tabs').setProperty('currentIndex', 2)
    window.show()
    window.raise_()
    window.requestActivate()
    log.info('Window ready: %sx%s', window.width(), window.height())
    app.aboutToQuit.connect(bridge.shutdown)
    app.aboutToQuit.connect(bm_bridge.shutdown)
    if '--smoke-test' in sys.argv:
        QTimer.singleShot(1500, app.quit)
    result = app.exec_()
    log.info('Event loop exited: %s', result)
    sip.delete(engine)
    return result


if __name__ == '__main__':
    try:
        exit_code = main()
    except Exception:
        log.exception('Startup failed')
        print('Startup failed. See: ' + str(LOG_PATH), file=sys.stderr, flush=True)
        exit_code = 1
    raise SystemExit(exit_code)
