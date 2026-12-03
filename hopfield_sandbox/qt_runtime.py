"""Project interpreter bootstrap, including direct Anaconda launches on Windows."""
import os
import sys
from pathlib import Path
from importlib.util import find_spec


def configure():
    conda_bin = Path(sys.prefix) / 'Library' / 'bin'
    if conda_bin.is_dir():
        os.environ['PATH'] = str(conda_bin) + os.pathsep + os.environ.get('PATH', '')
    spec = find_spec('PyQt5')
    if spec and spec.submodule_search_locations:
        qt = Path(next(iter(spec.submodule_search_locations))) / 'Qt5'
        if (qt / 'plugins').is_dir():
            # Wheel qt.conf paths can lose Chinese characters on Windows.
            os.environ['QT_PLUGIN_PATH'] = str(qt / 'plugins')
            os.environ['QT_QPA_PLATFORM_PLUGIN_PATH'] = str(qt / 'plugins' / 'platforms')
            os.environ['QML2_IMPORT_PATH'] = str(qt / 'qml')
    os.environ.setdefault('QT_QUICK_CONTROLS_STYLE', 'Fusion')
    # The dashboards use 2D Canvas; software rendering avoids GPU-driver startup failures.
    os.environ.setdefault('QT_QUICK_BACKEND', 'software')
    os.environ.setdefault('QV4_FORCE_INTERPRETER', '1')
    os.environ.setdefault('QML_DISABLE_DISK_CACHE', '1')
