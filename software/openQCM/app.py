from multiprocessing import freeze_support
import sys
import os #add

# VER 0.1.2
# importing from PyQt5 or PySide2 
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

TAG = ""#"[Application]"

# the folder that holds the openQCM package, run.py and the runtime files
SOFTWARE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


###############################################################################
# Main Application
###############################################################################
class OPENQCM:
    
    ###########################################################################
    # Initializing values for application
    ###########################################################################
    def __init__(self, argv=sys.argv):
          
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
        ##
        if Architecture.get_os() is OSType.windows:
          '''
          # Python console position and dimensions
          import win32gui
          xpos = 10
          ypos = 10
          width = 980
          length = 510
          def enumHandler(hwnd, lParam):
             if win32gui.IsWindowVisible(hwnd):
                win32gui.MoveWindow(hwnd, xpos, ypos, width, length, True)   
          win32gui.EnumWindows(enumHandler, None)
          '''
          # Set python console title 
          import ctypes
          ctypes.windll.kernel32.SetConsoleTitleW("Real-Time openQCM GUI - command line")
          
          # icon do the magin in windos OS solution here https://stackoverflow.com/a/12522799/4030282
          myappid = "openqcm.arbitrary.string"
          ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(myappid)
          
    
    ###########################################################################
    # Runs the application
    ###########################################################################
    def run(self):
        if Architecture.is_python_version(MinimalPython.major, minor=MinimalPython.minor):
            print(TAG,"Path:",os.path.dirname(__file__)) #add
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
            
            # VER 0.1.2
            # set style 
            # remove set style 
            
            # VER 0.1.6: Set style in Fusion mode for compatibility with operating system
            self._app.setStyle('Fusion')
            
            # the show must go on
            win.show()
            
            # VER 0.1.2
            # execute the application in PyQt or PySide style 
            if 'PyQt5' in sys.modules:
                # VER 0.1.6b firmware check moved to the serial connection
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

    ###########################################################################
    # Closes application
    ###########################################################################
    def close(self):
        self._app.exit()
        Log.close()
        sys.exit()
               
    ###########################################################################
    # Initializing logger
    ###########################################################################
    @staticmethod
    def _init_logger():
        args = Arguments()
        args.create()
        args.set_user_log_level()
        return args
    
    ###########################################################################
    # Specifies the minimal Python version required
    ###########################################################################
    @staticmethod
    def _fail():
        txt = str("Application requires Python {}.{} to run".format(MinimalPython.major, MinimalPython.minor))
        print(TAG, txt)
        Log.e(TAG, txt)


if __name__ == '__main__':
    OPENQCM().run()
