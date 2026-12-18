"""Application entry point of openQCM NEXT (GUI process).

``OPENQCM`` moves the cwd to the software folder (runtime files are read by
relative path), sets up logging and the file-descriptor limit, creates the
QApplication and the MainWindow (ui/mainWindow.py) and runs the Qt event loop.
Started by software/run.py. freeze_support() makes the multiprocessing
children of a frozen (PyInstaller) build work.
"""
from multiprocessing import freeze_support
import sys
import os

# PyQt5 is the supported binding; PySide2 is a best-effort fallback.
try:
    from PyQt5 import QtGui
except:
    from PySide2 import QtGui

from openQCM.common.architecture import Architecture,OSType
from openQCM.common.arguments import Arguments
from openQCM.common import fdLimit
from openQCM.common.logger import Logger as Log
from openQCM.core.constants import MinimalPython
from openQCM.ui import mainWindow

# Prefix of console/log lines; empty on purpose (the System Log stamps time).
TAG = ""

# the folder that holds the openQCM package, run.py and the runtime files
SOFTWARE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class OPENQCM:
    """The application: process setup, QApplication, main window."""

    def __init__(self, argv=sys.argv):
        """Prepare the process (cwd, logger, fd limit) and the QApplication;
        on Windows also the console title and the taskbar app id."""

        freeze_support()
        # ⚠️ Every runtime file is read and written by a path RELATIVE to the
        # software folder (openQCM/config.txt, the peak and calibration files,
        # logged_data/), so the application only worked when started from
        # there: `python software/run.py` from the repository root crashed in
        # MainWindow.__init__ on openQCM/config.txt (2026-12-17). Move there
        # first, before the logger creates logged_data/. The acquisition
        # processes are spawned with this cwd and inherit it. A frozen build
        # keeps its own layout and is left alone.
        if not getattr(sys, "frozen", False):
            os.chdir(SOFTWARE_DIR)
        self._args = self._init_logger()
        # One Worker costs ~100 file descriptors and START briefly holds two;
        # a terminal's default limit of 256 made START fail (2026-09-09). Lift
        # it here so the application does not depend on the shell it came from.
        before, after = fdLimit.raise_soft_limit()
        if before is not None:
            print(TAG, "file descriptor limit: {} -> {}; {}".format(
                before, after, fdLimit.describe()))
            Log.i(TAG, "file descriptor limit: {} -> {}".format(before, after))
        self._app = QtGui.QApplication(argv)
        if Architecture.get_os() is OSType.windows:
          # Set python console title
          import ctypes
          ctypes.windll.kernel32.SetConsoleTitleW("Real-Time openQCM GUI - command line")

          # own taskbar icon on Windows: https://stackoverflow.com/a/12522799/4030282
          myappid = "openqcm.arbitrary.string"
          ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(myappid)

    def run(self):
        """Check the Python version, build and show the main window, run the
        event loop until the window closes, then close() (sys.exit)."""
        if Architecture.is_python_version(MinimalPython.major, minor=MinimalPython.minor):
            print(TAG,"Path:",os.path.dirname(__file__))
            print('')
            print(TAG,"Application started")
            Log.i(TAG, "Application started")
            win = mainWindow.MainWindow(samples=self._args.get_user_samples())

            # set application icon (dock / taskbar + default for all windows).
            # Absolute, module-relative path (the old '\\icon\\favicon.ico' was
            # a broken Windows path that never resolved on macOS/Linux).
            _app_icon = os.path.join(os.path.dirname(__file__),
                                     "res", "icon", "favicon.png")
            if os.path.exists(_app_icon):
                self._app.setWindowIcon(QtGui.QIcon(_app_icon))

            # Fusion: the same widget style on every operating system
            self._app.setStyle('Fusion')

            win.show()

            # exec() in PyQt5, exec_() in PySide2
            if 'PyQt5' in sys.modules:
                # firmware check moved to the serial connection
                # (see MainWindow._toggle_serial_connection)
                self._app.exec()
            else:
                self._app.exec_()

            print(TAG, "Finishing Application...")
            print(TAG, "Application closed")
            Log.i(TAG, "Finishing Application...\n")
            Log.i(TAG, "Application closed\n")
            win.close()
        else:
            self._fail()
        self.close()

    def close(self):
        """Leave the event loop, close the log and exit the interpreter."""
        self._app.exit()
        Log.close()
        sys.exit()

    @staticmethod
    def _init_logger():
        """Parse the command-line arguments and set the log level; returns them."""
        args = Arguments()
        args.create()
        args.set_user_log_level()
        return args

    @staticmethod
    def _fail():
        """Report that the Python version is below MinimalPython."""
        txt = str("Application requires Python {}.{} to run".format(MinimalPython.major, MinimalPython.minor))
        print(TAG, txt)
        Log.e(TAG, txt)


if __name__ == '__main__':
    OPENQCM().run()
