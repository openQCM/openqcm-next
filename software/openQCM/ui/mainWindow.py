"""Main window of openQCM NEXT: the GUI process.

What lives here
---------------
* ``MainWindow`` -- the single application window. It owns the ``Worker``
  (core/worker.py), which spawns the acquisition process (processors/Serial.py
  for Single, processors/Multiscan.py for Multiscan, processors/Calibration.py
  for Peak Detection) and exposes its ring buffers.
* A ``QTimer`` (``_timer_plot``) calls ``_update_plot`` every
  ``Constants.plot_update_ms``: it reads the worker buffers and redraws the
  frequency, dissipation, temperature, amplitude-sweep and impedance plots.
* While NO acquisition runs, the GUI owns the serial port itself (explicit
  Connect button, port lock file) to query firmware version, board serial
  number, PID values and the TEC error register, and to drive the TEC.
  While an acquisition runs, the port belongs to the acquisition process and
  every GUI query is refused (``_can_query_device``).
* Secondary windows (Raw/Impedance/Peak Data View, Datalog View, PID Control,
  TEC Current, impedance fit) are opened from the menu bar and only READ the
  worker buffers; each has an ``_open_*`` / ``_forget_*`` / ``_close_*`` trio.

Widgets are built in code by ui/mainWindow_ui.py; colours and QSS come from
ui/theme.py; every tunable number lives in core/constants.py.
"""
from openQCM.ui.mainWindow_ui import Ui_MainWindow

import pyqtgraph as pg
from pyqtgraph.graphicsItems.LegendItem import ItemSample

# PyQt5 is the supported binding; PySide2 is a best-effort fallback.
try:
    from PyQt5 import QtCore, QtGui
except:
    from PySide2 import  QtCore, QtGui


from openQCM.core.worker import Worker
from openQCM.core.constants import Constants, SourceType, ElapsedTimeAxis, NonScientificAxis

from openQCM.ui.popUp import PopUp
# A diagnostic view must never stop the application from starting.
try:
    from openQCM.ui.impedanceFitWindow import ImpedanceFitWindow
except Exception as _e:
    ImpedanceFitWindow = None
    print("Warning: impedance fit window unavailable:", _e)
from openQCM.ui import theme
from openQCM.ui.plotMenu import PlotMenu
from openQCM.ui import admittanceCircle
from openQCM.ui.widgets import (_Chevroned, ChevronComboBox,
                                ChevronSpinBox, ChevronDoubleSpinBox)
from openQCM.common.logger import Logger as Log
from openQCM.common import sweepDump as SweepDump
from openQCM.common import runtimeFiles
from openQCM.common import fdLimit
from openQCM.common.tecStatus import decode_error_register
from openQCM.common.tecReset import reset_sequence

import numpy as np
import sys
import serial
import os
import tempfile
import re

import time
from types import SimpleNamespace
from numpy import loadtxt


from time import sleep

# The legacy "Raw Data (from sweep files)" viewer and its matplotlib window are
# imported inside _raw_data_plot(), the only place that uses them: a release
# build has no sweep_data/*.txt to read and must not depend on that package
# existing, nor pay matplotlib's import at start-up for a menu entry it hides.
# Nothing under sweep_data/ is imported at module level from code that ships.


class PairedSample(ItemSample):
    """Legend sample of MERGE F/D: the frequency line and its dissipation twin
    side by side, so one legend row names one overtone (Marco, 2026-12-21,
    layout B). ``item`` stays the frequency line, so code that finds or
    removes entries by item or by name keeps working."""

    def __init__(self, item, twin):
        """item: frequency PlotDataItem; twin: its dissipation twin."""
        ItemSample.__init__(self, item)
        self.twin = twin
        # ⚠️ the legend's grid sizes a column from the sample's size hint, not
        # from boundingRect: a plain ItemSample gets a 0-wide column and draws
        # into the 25 px spacing before the label. Forty pixels would cover the
        # label's first letters (bench screenshot, 2026-12-21), so say it.
        self.setMinimumWidth(40)
        self.setMaximumWidth(40)

    def boundingRect(self):
        """Twice the width of a plain sample: two short lines."""
        return QtCore.QRectF(0, 0, 40, 20)

    def paint(self, p, *args):
        """Frequency pen on the left half, dissipation pen on the right."""
        p.setPen(pg.mkPen(self.item.opts['pen']))
        p.drawLine(0, 11, 18, 11)
        p.setPen(pg.mkPen(self.twin.opts['pen']))
        p.drawLine(22, 11, 40, 11)


# the identification number as the board reports it: one compact
# integer, SSNN, no separator. Valid range 100-25599 (series 1-255, unit 00-99),
# so three to five digits and nothing else. The old dashed form is not accepted.
_BOARD_SERIAL_RE = re.compile(r'^\d{3,5}$')


def _first_reply_line(text):
    """The first non-empty line of a board reply, stripped.

    ⚠️ Not text.rstrip('\r\n'), which was the rule here and only strips the
    TRAILING terminator: a leading blank line, or a second line after the one
    that matters, survives it and then fails an exact comparison for a reason
    nothing on screen explains. Every query goes through this now -- firmware
    version and identification number both.
    """
    for line in (text or "").splitlines():
        line = line.strip()
        if line:
            return line
    return ""


def _firmware_is_current(version):
    """True when the board reports a firmware this software expects.

    Exact equality with Constants.FW_VERSION, plus -- while
    Constants.accept_test_firmware is on -- the same version carrying the
    '-TEST' suffix the no-TEC prototype firmware appends.

    ⚠️ One place, because the check appears four times in
    get_firmware_version, and a rule spelled out four times is a rule that
    drifts. The switch is a development one: a shipped instrument must not
    accept a prototype firmware without saying so.
    """
    if not version:
        return False
    if version == Constants.FW_VERSION:
        return True
    return (Constants.accept_test_firmware
            and version == Constants.FW_VERSION
                           + Constants.FW_VERSION_TEST_SUFFIX)

# _drain_serial outcomes. Three, not two: "the board never stopped talking" and
# "the handle raised" are opposite faults with opposite remedies -- wait, or
# reconnect -- and collapsing them into a single False is what reported a board
# that had just re-enumerated after a firmware update as a board still sweeping.
# The number that separates them is the elapsed time: a dead handle raises in
# ~0 ms, a busy board burns the whole 6 s timeout.
DRAIN_QUIET = "quiet"
DRAIN_BUSY = "busy"
DRAIN_LINK_LOST = "link-lost"

# Prefix of this module's console/log lines. Empty on purpose: the System Log
# already stamps every line with its time.
TAG = ""

class LogStream:
    """Mirror stdout/stderr into the System Log tab (timestamped) while still
    forwarding to the original stream. Adapted from openQCM Q-1 v3.0. Captures
    the main process's print() output; child-process prints and logging-module
    messages are not intercepted (they keep going to the terminal / log file).
    A line the acquisition process wants in here goes through
    ParserProcess.add_message(): the worker prints it in this process."""

    def __init__(self, text_widget, stream):
        self._text_widget = text_widget
        self._stream = stream

    def write(self, text):
        # keep the original stream working (terminal / redirected output)
        if self._stream is not None:
            self._stream.write(text)
            self._stream.flush()
        if not text:
            return
        line = text.rstrip()
        if line == "" or text == "\r":
            return
        stamp = time.strftime("[%H:%M:%S] ")
        # append is thread-safe via a queued cross-thread invocation
        QtCore.QMetaObject.invokeMethod(
            self._text_widget, "append", QtCore.Qt.QueuedConnection,
            QtCore.Q_ARG(str, stamp + line))

    def flush(self):
        if self._stream is not None:
            self._stream.flush()


class MainWindow(QtGui.QMainWindow):
    """The application window: UI state, plots, GUI-side serial link, TEC
    controls, and the Worker that runs the acquisition process."""

    def __init__(self, samples=Constants.argument_default_samples):
        """Build the UI, the plots, timers and signal connections, apply the
        saved theme and leave the window disconnected in Peak Detection mode.

        ``samples`` is accepted for compatibility with app.py and unused.
        """
        QtGui.QMainWindow.__init__(self)

        # Flag to track closing state in closeEvent method
        self._closing = False

        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)

        self.start_time = None

        # Plot items: _plt0 amplitude sweep, _plt2 frequency, _pltD dissipation,
        # _plt4 temperature. *_line is the single-mode curve, *_multiline the
        # five per-overtone curves (fundamental, 3rd, 5th, 7th, 9th).
        self._plt0 = None
        self._plt2 = None
        self._plt4 = None
        self._pltD = None
        self._plt0_line = None
        self._plt2_line = None
        self._plt4_line = None
        self._pltD_line = None
        self._plt2_multiline = [None, None, None, None, None]
        self._pltD_multiline = [None, None, None, None, None]
        self._plt0_multiline = [None, None, None, None, None]

        # Live impedance panel (exact formula): conductance spectrum and
        # admittance locus, one curve per overtone in each.
        # Live admittance-fit window, created on first use.
        self._window_fit = None
        self._pltG = None
        self._pltSus = None
        self._pltG_multiline = [None, None, None, None, None]
        self._pltSus_multiline = [None, None, None, None, None]
        # admittance locus B vs G under the susceptance: measured points per
        # overtone plus one circle each (admittanceCircle, display only)
        self._pltLocus = None
        self._pltLocus_multiline = [None, None, None, None, None]
        self._pltLocus_circle = [None, None, None, None, None]
        self._pltLocus_bounds = [None, None, None, None, None]
        self._pltLocus_framer = None
        self._numpy_empty = np.array([], dtype=float)
        # per-overtone revision of the spectra drawn in the impedance panel, so
        # a repaint tick with no new sweep costs nothing
        self._impedance_panel_seq = [None, None, None, None, None]

        # number of overtone lines/legend items; set per-run in start()
        # for serial/multiscan. Default 0 so stop()'s legend-removal loop is a
        # no-op in calibration/peak-detection mode (which never populates a legend)
        # — previously this attribute was undefined there and stop() (now reachable
        # via the Stop button during peak detection) raised AttributeError.
        self._overtones_number_all = 0

        # True while a single or multiscan run is expected to be alive: the plot
        # tick checks the acquisition process against it (2026-12-17)
        self._acquisition_watch = False

        self._timer_plot = None
        self._readFREQ = None
        self._ser_control = 0
        self._ser_error1 = 0
        self._ser_error2 = 0

        # TEC state as last read from the worker
        self._TEC_status = 0
        self._old_value = 0
        # the TEC controller's active errors as last reported (names), and the
        # moment until which a requested RESET is still considered in progress
        self._tec_errors = set()
        self._tec_reset_pending_until = 0.0
        # GUI: intended state of the single Temperature ON/OFF toggle
        self._tec_on = False

        self._internet_connected = False

        # Reference (zero) of the F/D plots, and plot display options
        self._reference_flag = False
        # automatic reference of a multiscan run: pending until every overtone
        # has taken its first finite F and D (_auto_reference_step)
        self._auto_reference_pending = False
        self._auto_reference_done = set()
        self._nscale = False        # Plot Controls > N-SCALE
        self._diss_mode = "D"       # dissipation panel: "D" or "G" (Gamma)
        # Plot Controls > MERGE F/D: copies of the dissipation curves on a
        # second ViewBox behind the frequency panel, read by its right axis
        self._merge_fd = False
        self._mergeD_vb = None
        self._mergeD_curves = {}    # overtone index -> PlotDataItem
        self._merge_prev_y = None   # frequency Y range before its last change
        # _update_plot redraws the curves only when the
        # worker's data revision or the view state moved. _plot_dirty forces the
        # next tick to redraw (START, clear()); _plot_drawn_key is what the last
        # complete redraw was made from, None when it did not complete.
        self._plot_dirty = True
        self._plot_drawn_key = None
        # the Y ranges the last redraw imposed, and the view range each plot
        # had right after, so a skipped tick can undo a mouse zoom as every
        # tick used to (_reassert_yranges)
        self._yrange_last = {}
        self._yrange_view = {}
        self._vector_1 = None
        self._vector_2 = None

        self.worker = Worker()

        self.ui.cBox_Source.addItems(Constants.app_sources)

        # Which of the five overtones are plotted (1 = shown). Must exist
        # before _configure_plot().
        self.scan_selector = [0, 0, 0, 0, 0]

        # Compact F0..F9 overtone quick-select buttons: they proxy the overtone
        # radios, which stay the source of truth for scan_selector.
        self._setup_overtone_buttons()
        self._configure_plot()
        # custom right-click menu, grid toggle, delta cursors (F / D)
        self._setup_plot_interactions()
        self._configure_timers()
        self._configure_signals()
        # dissipation panel at launch (the combo is built on D, index 0)
        if Constants.diss_panel_default == "G":
            self.ui.cBox_DissMode.setCurrentIndex(1)
        if Constants.plot_merge_freq_diss:
            self.ui.pButton_MergeFD.setChecked(True)

        # Populate the port/overtone combos, then start in Peak Detection mode
        self._source_changed()
        self.ui.cBox_Source.setCurrentIndex(SourceType.calibration.value)

        # Readout fields are styled by the theme QSS through their objectNames.
        # View > Theme menu, then the saved theme (light on first run).
        self._theme = "light"
        self._setup_theme_menu()
        _saved = QtCore.QSettings("openQCM", "NEXT").value("theme", "light")
        _saved = str(_saved) if _saved else "light"
        self._apply_theme(_saved if _saved in ("light", "dark") else "light")

        # Colour swatches next to the F and D readouts, one per overtone
        label_F = [self.ui.label_F0_col, self.ui.label_F3_col, self.ui.label_F5_col, self.ui.label_F7_col, self.ui.label_F9_col]
        label_D = [self.ui.label_D0_col, self.ui.label_D3_col, self.ui.label_D5_col, self.ui.label_D7_col, self.ui.label_D9_col]

        for color, label in zip(Constants.plot_color_multi, label_F):
            rgb_color = "rgb(%d, %d, %d)" % (color[0], color[1], color[2])
            label.setStyleSheet("background-color: %s;" % rgb_color)

        for color, label in zip(Constants.plot_color_multi_diss, label_D):
            rgb_color = "rgb(%d, %d, %d)" % (color[0], color[1], color[2])
            label.setStyleSheet("background-color: %s;" % rgb_color)

        self._enable_ui(True)
        self._Temperature_Setting_isEnabled(False)

        # silent check for a newer software release
        self.get_web_info(True)

        self.ui.label_Temperature_state.setStyleSheet(self._tec_state_pill("warn"))


        # set-point and flags to their defaults at init. ⚠️ Not the PID rows:
        # they are the operator's last Set PID and outlive a restart, so that
        # the controller is put back to them at the next connect.
        self._reset_temperature_config()

        # per-overtone Y-range limits of the multiscan F/D plots
        self._y_freq_max = [0, 0, 0, 0, 0]
        self._y_freq_min = [0, 0, 0, 0, 0]
        self._y_diss_max = [0, 0, 0, 0, 0]
        self._y_diss_min = [0, 0, 0, 0, 0]

        # menu bar actions
        self.ui.actionFirmware.triggered.connect(lambda: self.get_firmware_version(False))
        self.ui.actionSerialNumber.triggered.connect(
            lambda: self._query_serial_number(auto_mode=False))
        self.ui.actionSoftware.triggered.connect(lambda: self.get_web_info(False))
        # Help opens the website; About is added to the Help menu
        self.ui.actionHelp.triggered.connect(self._open_help_website)
        try:
            self.ui.menuHelp.addSeparator()
            self._act_about = QtGui.QAction("About openQCM NEXT", self)
            self._act_about.triggered.connect(self._show_about)
            self.ui.menuHelp.addAction(self._act_about)
        except Exception:
            pass

        # Tools menu: secondary windows
        self.ui.actionTEC_current.triggered.connect(self._open_tec_current_view)
        self.ui.actionRaw_Data.triggered.connect(self._raw_data_plot)
        # conductance / impedance fit window
        self.ui.actionImpedance_Fit.triggered.connect(self._impedance_fit_plot)
        self.ui.actionRawDataView.triggered.connect(self._open_raw_data_view)
        self.ui.actionImpedanceDataView.triggered.connect(
            self._open_impedance_data_view)
        self.ui.actionPeakDataView.triggered.connect(self._open_peak_data_view)
        self.ui.actionPIDControl.triggered.connect(self._open_pid_control)
        self.ui.actionOpenLog.triggered.connect(self._open_datalog_view)
        self._peak_data_view = None
        # the PID Control window, while it is open
        self._pid_control = None
        # the Tec Current window, while it is open
        self._tec_current_view = None
        self._datalog_views = []

        # The file-based viewer only has something to read when the sweep dump is
        # on, and the dump is a development tool that is off in release. Hide the
        # entry rather than leave it there to open an empty or stale window.
        self.ui.actionRaw_Data.setVisible(SweepDump.is_enabled())

        # the live Raw Data View, while it is open
        self._raw_data_view = None
        # and the live Impedance Data View, likewise
        self._impedance_data_view = None

        # all-NaN arrays used to blank a curve without destroying it
        self._numpy_nan_signal = np.empty(Constants.ring_buffer_samples, dtype=float)
        self._numpy_nan_signal.fill(np.nan)
        self._numpy_nan_sweep = np.empty(Constants.SAMPLES, dtype=float)
        self._numpy_nan_sweep.fill(np.nan)

        self._board_serial = None       # SSNN read from the board EEPROM
        self._setup_log_filename_label()
        self._install_system_log()

        # Nothing is connected yet, so the dot starts grey; _setup_serial_connection_ui
        # sets the message that says what to do about it.
        self._set_status("disconnected", "Standby")


    def _toggle_start_stop(self):
        """The single Start/Stop button: stop if running, start otherwise."""
        if self.worker.is_running():
            self.stop()
        else:
            self.start()

    def start(self):
        """START: validate the request, hand the serial port to the worker,
        start the acquisition process of the selected mode and set up the
        plots and legends for it. Returns early (with a pop-up) when the run
        cannot start."""
        print(TAG, 'Clicked START')
        Log.i(TAG, "Clicked START")

        # Single mode on an overtone Peak Detection discarded: its slot is NaN,
        # and the process would silently fall back to the fundamental.
        if (self._get_source() == SourceType.serial
                and self._selected_speed_is_discarded()):
            Log.w(TAG, "START refused: the selected overtone was discarded by Peak Detection")
            PopUp.warning(self, Constants.app_title,
                          "The selected overtone was discarded by the last Peak Detection.\n"
                          "Select another overtone, or repeat the Peak Detection.")
            return


        # Release the previous worker BEFORE building the new one: each holds
        # ~100 file descriptors (queues), and two at once took the process to
        # the edge of a 256 limit (bench, 2026-09-09: START failed twice in
        # Queue() with "Too many open files").
        if self.worker is not None:
            self.worker.close()
        print(TAG, "{} (before START)".format(fdLimit.describe()))
        Log.i(TAG, "{} (before START)".format(fdLimit.describe()))

        # a new run draws on its first tick, whatever the revisions say
        self._plot_dirty = True

        # A fresh Worker per run: it owns the queues and the process
        self.worker = Worker(port = self.ui.cBox_Port.currentText(),
                             speed = self.ui.cBox_Speed.currentText(),
                             samples = Constants.argument_default_samples,
                             source = self._get_source(),
                             export_enabled = False,
                             estimator = self._get_estimator())
        # say which method governs this run, in the System Log,
        # before the first sweep: the datalog's name will say it too
        if self._get_source() in (SourceType.multiscan, SourceType.serial):
            print("Measurement method for this run: %s"
                  % self._ESTIMATOR_DESCRIPTION.get(self._get_estimator(),
                                                    self._get_estimator()))

        # Hand the serial port over to the acquisition process: release the
        # persistent GUI handle so the child can open it exclusively.
        # (The level-1 lock file stays held by the GUI.)
        if self._serial_lock is not None and self._serial_lock.isOpen():
            self._serial_lock.close()
            # the port now belongs to the acquisition process
            self._enable_device_queries()

        if self.worker.start():
            # datalog filename on screen (empty in Peak Detection)
            self._show_log_filename(self.worker.get_csv_filename())

            # a new run starts without a reference
            self._reference_flag = False
            self._update_reference_button()   # keep the Set/Clear toggle label in sync
            self._reference_value_frequency = 0
            self._reference_value_dissipation = 0

            # per-overtone references (multiscan)
            self._reference_value_frequency_array = [0, 0, 0, 0, 0]
            self._reference_value_dissipation_array = [0, 0, 0, 0, 0]
            self._auto_reference_pending = (
                self._get_source() == SourceType.multiscan
                and Constants.multiscan_auto_reference)
            self._auto_reference_done = set()

            # warm-up progress bar and worker error flags
            self._completed = 0
            self._ser_control = 0
            self._ser_error1 = 0
            self._ser_error2 = 0


            # SINGLE: one overtone, chosen in cBox_Speed
            # -----------------------------------------------------------------
            if self._get_source() == SourceType.serial:
                # sweep frequency axis of the selected overtone
                self._readFREQ = self.worker.get_frequency_range()

                self._overtones_number_all = len(self.worker.get_source_speeds(SourceType.serial))

                self.clear()
                self._plt0.clear()

                # cBox_Speed lists the overtones in reverse order
                overtone_selected = self._overtones_number_all - self.ui.cBox_Speed.currentIndex() - 1

                # impedance panel in single mode: the process ships G/B for this overtone; x is the offset from its
                # calibration peak, as in multiscan
                self._single_overtone = overtone_selected
                try:
                    self._single_peaks = self.load_frequencies_file()
                except Exception:
                    self._single_peaks = [0.0] * self._overtones_number_all
                self._build_impedance_curves()

                # curves of this run (the clear() above removed the old ones)
                self._plt2_line = self._plt2.plot(pen = pg.mkPen(color = Constants.plot_color_multi[overtone_selected],
                                                                 width = Constants.plot_line_width))

                self._pltD_line = self._pltD.plot(pen = pg.mkPen(color = Constants.plot_color_multi_diss[overtone_selected],
                                                                 width = Constants.plot_line_width))
                self._plt0_line = self._plt0.plot(pen=self._curve_color())
                self._plt4_line = self._plt4.plot(pen=self._curve_color())

                self._legend_f.addItem(item = self._plt2_line, name = Constants.name_legend[overtone_selected])
                self._legend_D.addItem(item = self._pltD_line, name = Constants.name_legend[overtone_selected])

            # PEAK DETECTION (SourceType.calibration)
            # -----------------------------------------------------------------
            elif self._get_source() == SourceType.calibration:

                # peak detection populates no overtone legend; keep the
                # count at 0 so a Stop-triggered stop() removes no legend items.
                self._overtones_number_all = 0
                self.clear()

            # MULTISCAN: all calibrated overtones, one curve each
            # -----------------------------------------------------------------
            elif self._get_source() == SourceType.multiscan:
                # number of overtones found by the last Peak Detection
                self._overtones_number_all = len(self.worker.get_source_speeds(SourceType.serial))
                self._time_axis_new = np.full(self._overtones_number_all, np.nan)

                for idx in range(self._overtones_number_all):
                    self._plt2_multiline[idx] = self._plt2.plot(pen = pg.mkPen(color = Constants.plot_color_multi[idx],
                                                                               width = Constants.plot_line_width))
                    self._pltD_multiline[idx] = self._pltD.plot(pen = pg.mkPen(color = Constants.plot_color_multi_diss[idx],
                                                                               width = Constants.plot_line_width))

                # amplitude-sweep curves, one per overtone
                for idx in range(self._overtones_number_all):
                    self._plt0_multiline[idx] = self._plt0.plot(pen = Constants.plot_color_multi[idx])

                self._build_impedance_curves()
                self._plt4_line = self._plt4.plot(pen=self._curve_color())

                # every overtone shown at START
                self.ui.radioBtn_F0.setChecked(True)
                self.ui.radioBtn_F3.setChecked(True)
                self.ui.radioBtn_F5.setChecked(True)
                self.ui.radioBtn_F7.setChecked(True)
                self.ui.radioBtn_F9.setChecked(True)

                self._update_scan_selector()
                self._sync_overtone_buttons_from_radios()
                self.clear()

                # N-SCALE on by default in multiscan (its toggled slot relabels)
                if Constants.multiscan_auto_nscale:
                    self.ui.pButton_NScale.setChecked(True)

            # the elapsed-time axes latch their reference from the
            # first samples of this run: clear the previous one here, so a second
            # acquisition does not count from the first one's start.
            self.start_time = None
            self._xaxis.reset_start_time()
            self._xaxisD.reset_start_time()
            self._xaxisT.reset_start_time()

            # plot timer
            self._timer_plot.start(Constants.plot_update_ms)
            # peak detection ends its own process by design: not watched
            self._acquisition_watch = self._get_source() in (SourceType.serial,
                                                             SourceType.multiscan)

            # Disconnect before connecting: each START used to add one more
            # connection, and _update_plot then ran N times per timeout.
            try:
                self._timer_plot.timeout.disconnect(self._update_plot)
            except TypeError:
                # handles the case where the slot was not connected
                pass
            self._timer_plot.timeout.connect(self._update_plot)

            self._enable_ui(False)

            if self._get_source() == SourceType.calibration:
               self.ui.pButton_Clear.setEnabled(False)
               self.ui.pButton_Reference.setEnabled(False)
               self.ui.pButton_Reference_Not.setEnabled(False)

        else:
            print(TAG, "Warning: port is not available!")
            Log.i(TAG, "Warning: port is not available")
            # The GUI handle was closed above for the hand-over, and no process
            # took the port. Take it back -- or, if the port is gone, go to
            # Disconnected: the window used to stay "Connected" over a closed
            # handle, every TEC command and query failing silently (2026-12-17).
            self._reacquire_serial_lock()
            PopUp.warning(self, Constants.app_title, "Warning: Selected Port [{}] is not available!".format(self.ui.cBox_Port.currentText()))

    def stop(self):
        """STOP: end the acquisition process, take the serial port back for
        the GUI, switch the TEC off and return the window to Standby.

        Peak Detection normally ends on its own inside _update_plot; it only
        reaches stop() when the operator cancels it."""
        self._acquisition_watch = False
        self._show_log_filename("")
        self._reset_status_readings()
        # stop() re-acquires the port, so the dot goes back to connected-and-idle
        self._set_status("standby", "Standby")
        self._set_message("acquisition stopped")

        # peak detection is the only mode that reaches stop() while
        # still running via the Stop button — normal completion (and errors)
        # tear down inline in _update_plot, never through stop(). So a stop()
        # during calibration is always a user cancellation: reflect it.
        if self._get_source() == SourceType.calibration:
            self._set_status("warn", "Peak detection cancelled")
            self._set_message("cancelled by user")
            # clear the real-time amplitude sweep trace: the generic
            # clear() later in stop() is a no-op during calibration (its frequency
            # buffer is NaN), so the last partial sweep would otherwise linger on
            # the amplitude plot after a cancellation.
            self._plt0.clear()

        # Re-enable the temperature toggle after a run, but only if still
        # connected (it is gated on the serial connection).
        self.ui.pButton_Tswitch_ON.setEnabled(self._serial_connected)

        for idx in range(self._overtones_number_all):
            self._legend_f.removeItem(Constants.name_legend[idx])
            self._legend_D.removeItem(Constants.name_legend[idx])

        self._timer_plot.stop()
        self._enable_ui(True)
        self.worker.stop()
        print(TAG, "{} (after STOP)".format(fdLimit.describe()))
        Log.i(TAG, "{} (after STOP)".format(fdLimit.describe()))

        # give the child process time to close the port before the GUI reopens it
        time.sleep(1)

        # Re-acquire the serial port for the GUI (Standby) now that the child
        # acquisition process has released it, so the queries below can run.
        self._reacquire_serial_lock()

        # STOP always turns the TEC off
        self.Temperature_Control_OFF()
        time.sleep(0.5)
        # reset the temperature set-point to its default. ⚠️ The PID rows are
        # left alone: a STOP used to put them back to the default while the
        # controller kept what the acquisition had sent (measured: P800 in the
        # controller, 500 in the file), and the next START sent the default
        # again. Now file, window and controller stay the same across STOP.
        self._reset_temperature_config()

        self.ui.label_Temperature_state.setStyleSheet(self._tec_state_pill("off"))
        self.ui.label_Temperature_state.setText("Temperature Control")

        self.clear()
        self._remove_legend()

        # the overtone combo is a Single-mode control
        if (self._get_source() == SourceType.serial):
            self.ui.cBox_Speed.setEnabled(True)

        # the Tec Current window shows a running acquisition; none, no window
        self._close_tec_current_view()

        # STOP put the temperature card back to idle above; if the controller
        # was in error when the run ended it still is -- X0 clears nothing --
        # so the lock comes back on top: OFF/T SET disabled, RESET the only
        # live control, from Standby (bench, 2026-09-10: the card went idle
        # with RESET grey while the latch-up was still set).
        self._reapply_tec_error_lock()

        # the elapsed-time reference is cleared in start(), not here:
        # the finished run stays on screen after STOP and its ticks have to keep
        # meaning something.

    # -------------------------------------------------------------------------
    # Temperature control (TEC). Board commands: T<mK> set-point, X1 / X0 on/off.
    # config.txt rows (Constants.manual_frequencies_path), one integer each:
    #   0 set-point [m°C]   1-4 PID (cycling, P, I, D)   5 "send set-point" flag
    #   6 TEC on/off
    # The acquisition process re-reads the file at each sweep, so writing it is
    # how the GUI talks to the TEC while a run owns the serial port.
    # -------------------------------------------------------------------------
    def temperatureSet(self):
        """T SET: store the set-point in config.txt and send it to the board."""
        var = self._get_temperature()
        cmd = 'T' + str(int(var)) + '\n'

        print ("Set Temperature =  ", var/1000)

        # send the set-temperature command over the persistent connection
        self._serial_write(cmd.encode())

    def _get_temperature(self):
        """Read the set-point spin box, write it to config.txt row 0 with the
        'send it' flag raised, and return it in m°C."""
        _var = self.ui.doubleSpinBox_Temperature.value() * 1000
        _path = Constants.manual_frequencies_path

        # the flag that makes the acquisition send the set-point at its next sweep
        _var_bool = 1

        # ⚠️ Rows 1-4 (the PID) and 6 (TEC on/off) come from the file, not from
        # widgets. This used to copy the PID from the hidden sidebar spin boxes,
        # which nothing keeps up to date any more: every T SET silently put the
        # file's PID back to whatever they held, and the acquisition then sent
        # it (measured: P1000 I200 D100 after a T SET during a run).
        param = loadtxt(Constants.manual_frequencies_path)

        np.savetxt( _path,  np.row_stack( [_var, param[1], param[2], param[3], param[4], _var_bool, param[6]] ), fmt='%d'  )

        return _var

    def _toggle_temperature_control(self):
        """The single TEC ON/OFF button."""
        if self._tec_on:
            self.Temperature_Control_OFF()
        else:
            self.Temperature_Control_ON()

    def _update_tec_toggle(self):
        """Show on the toggle what a click will do: "ON" (accent) while the
        TEC is off, "OFF" (brown, QSS property tecOn) while it is on."""
        btn = self.ui.pButton_Tswitch_ON
        btn.setText("OFF" if self._tec_on else "ON")
        btn.setProperty("tecOn", self._tec_on)
        btn.style().unpolish(btn)
        btn.style().polish(btn)

    def Temperature_Control_ON(self):
        """TEC ON: send X1, record it in config.txt row 6, enable T SET."""
        self._tec_on = True
        self._update_tec_toggle()
        self.ui.label_Temperature_state.setStyleSheet(self._tec_state_pill("active"))

        print ("Temperature Control ON")
        var = 1
        cmd = 'X' + str(int(var)) + '\n'
        self._serial_write(cmd.encode())

        _path = Constants.manual_frequencies_path
        param = loadtxt(Constants.manual_frequencies_path)
        _ctrl_bool = 1
        np.savetxt( _path,  np.row_stack([param[0], param[1], param[2], param[3], param[4], param[5], _ctrl_bool]), fmt='%d' )

        self._Temperature_Setting_isEnabled(True)

    def Temperature_Control_OFF(self):
        """TEC OFF: send X0, then the GUI/config side (_tec_off_state)."""
        print ("Temperature Control OFF ")
        var = 0
        cmd = 'X' + str(int(var)) + '\n'
        self._serial_write(cmd.encode())
        self._tec_off_state()

    def _tec_off_state(self):
        """The GUI and config.txt side of TEC OFF, without the X0: OFF sends its
        own, and the Standby reset ends with the X0 of its sequence."""
        self._tec_on = False
        self._update_tec_toggle()
        self.ui.label_Temperature_state.setStyleSheet(self._tec_state_pill("warn"))
        # ⚠️ The set-point spin box is NOT reset here. Switching the TEC off
        # changes neither the set-point in config.txt nor the one the
        # controller holds, and a reset here used to put 25 on the indicator
        # while both still had 20: the next ON then looked like it was going
        # to the wrong temperature (bench, 2026-09-08).

        _path = Constants.manual_frequencies_path
        param = loadtxt(Constants.manual_frequencies_path)
        _ctrl_bool = 0
        np.savetxt( _path,  np.row_stack([param[0], param[1], param[2], param[3], param[4], param[5], _ctrl_bool]), fmt='%d' )

        self._Temperature_Setting_isEnabled(False)

    def _Temperature_Setting_isEnabled(self, my_bool):
        """T SET and its spin box follow the TEC switch; the PID has its own
        window (Tools > PID Control) and follows the connection instead."""
        self.ui.pButton_Temperature_Set.setEnabled(my_bool)
        self.ui.doubleSpinBox_Temperature.setEnabled(my_bool)

    def _setup_overtone_buttons(self):
        """Compact F0..F9 quick-select buttons (adapted from openQCM
        Q-1 v3.0). They proxy the legacy overtone radios, which stay the source
        of truth for scan_selector but are hidden. Multiscan: multi-select,
        purely-visual curve filter (all overtones are always acquired).
        Serial: exclusive selection driving cBox_Speed."""
        self._overtone_radios = [self.ui.radioBtn_F0, self.ui.radioBtn_F3,
                                 self.ui.radioBtn_F5, self.ui.radioBtn_F7,
                                 self.ui.radioBtn_F9]
        # the buttons are created (and the radios hidden) by the UI
        # builder -- here we only mirror the initial state and wire the signals.
        self._overtone_buttons = list(self.ui.overtone_buttons)
        for idx, btn in enumerate(self._overtone_buttons):
            btn.setChecked(self._overtone_radios[idx].isChecked())
            btn.clicked.connect(lambda checked, i=idx: self._on_overtone_button(i, checked))
        self.ui.cBox_Speed.currentIndexChanged.connect(self._sync_overtone_buttons_from_speed)

    def _on_overtone_button(self, idx, checked):
        """Quick-select click: serial → exclusive selection driving cBox_Speed;
        multiscan → mirrors the hidden radio and refreshes scan_selector."""
        if self._get_source() == SourceType.serial:
            # exclusive: one measured overtone; keep the radios (sweep-display
            # gating) aligned with it
            for i, r in enumerate(self._overtone_radios):
                r.setChecked(i == idx)
            self._update_scan_selector()
            # the combo lists the calibrated overtones in reverse order
            count = self.ui.cBox_Speed.count()
            combo_index = count - 1 - idx
            if 0 <= combo_index < count:
                self.ui.cBox_Speed.setCurrentIndex(combo_index)
            self._sync_overtone_buttons_from_speed()
        else:
            self._overtone_radios[idx].setChecked(checked)
            self._update_scan_selector()

    def _sync_overtone_buttons_from_speed(self, *args):
        """Serial mode: reflect the cBox_Speed selection on the button row."""
        if self._get_source() != SourceType.serial:
            return
        count = self.ui.cBox_Speed.count()
        sel = (count - 1 - self.ui.cBox_Speed.currentIndex()) if count else -1
        for i, b in enumerate(self._overtone_buttons):
            b.blockSignals(True)
            b.setChecked(i == sel)
            b.blockSignals(False)
        if self._overtone_buttons and self._overtone_buttons[0].isEnabled():
            self._apply_discarded_overtones()

    def _sync_overtone_buttons_from_radios(self):
        """Mirror the radios' checked state onto the quick-select buttons."""
        for i, b in enumerate(self._overtone_buttons):
            b.blockSignals(True)
            b.setChecked(self._overtone_radios[i].isChecked())
            b.blockSignals(False)
        self._apply_discarded_overtones()

    def _discarded_overtone_slots(self):
        """Slots of PeakFrequencies.txt that Peak Detection discarded (NaN).

        A discarded overtone keeps its slot (slot i is harmonic 2i+1) and is
        marked NaN instead of being removed (2026-12-17). Empty when the file
        cannot be read: the callers then behave as before.
        """
        try:
            peaks = np.asarray(self.load_frequencies_file(), dtype=float)
        except Exception:
            return []
        return [i for i in range(len(peaks)) if not np.isfinite(peaks[i])]

    def _selected_speed_is_discarded(self):
        """True when the overtone chosen in cBox_Speed is a discarded (NaN) slot."""
        try:
            return not np.isfinite(float(self.ui.cBox_Speed.currentText()))
        except (TypeError, ValueError):
            return False

    def _apply_discarded_overtones(self):
        """Uncheck and disable the quick-select buttons (and radios) of the
        overtones Peak Detection discarded: there is nothing to show or measure."""
        for idx in self._discarded_overtone_slots():
            if idx < len(self._overtone_radios):
                self._overtone_radios[idx].setChecked(False)
            buttons = getattr(self, "_overtone_buttons", [])
            if idx < len(buttons):
                buttons[idx].blockSignals(True)
                buttons[idx].setChecked(False)
                buttons[idx].setEnabled(False)
                buttons[idx].setToolTip("Discarded by the last Peak Detection")
                buttons[idx].blockSignals(False)

    def _Overtone_radioBtn_isEnabled(self, my_bool):
        """Enable the overtone radios and the quick-select buttons."""
        self.ui.radioBtn_F0.setEnabled(my_bool)
        self.ui.radioBtn_F3.setEnabled(my_bool)
        self.ui.radioBtn_F5.setEnabled(my_bool)
        self.ui.radioBtn_F7.setEnabled(my_bool)
        self.ui.radioBtn_F9.setEnabled(my_bool)
        # the quick-select buttons follow the mode gating (multiscan:
        # my_bool; serial: enabled while idle -- they drive cBox_Speed there)
        _serial_idle = (self._get_source() == SourceType.serial
                        and not self.worker.is_running())
        for b in getattr(self, "_overtone_buttons", []):
            b.setEnabled(my_bool or _serial_idle)
            b.setToolTip("")
        if my_bool or _serial_idle:
            self._apply_discarded_overtones()

    def _reset_temperature_config(self):
        """Set-point and the two flags back to their defaults; PID rows kept.

        Falls back to the full default file when config.txt is missing or
        unreadable, which is the only case in which the PID rows are written.
        """
        _path = Constants.manual_frequencies_path
        try:
            param = loadtxt(_path)
            cycling, p_share, i_share, d_share = (int(param[k]) for k in (1, 2, 3, 4))
        except Exception as e:
            print(TAG, "config.txt unreadable ({}): writing the full default".format(e))
            self._set_PID_T_default()
            return
        np.savetxt(_path, np.row_stack([Constants.Temperature_Set_Value * 1000,
                                        cycling, p_share, i_share, d_share,
                                        Constants.PID_boolean_default,
                                        Constants.CTRL_boolean_default]), fmt='%d')
        self.ui.doubleSpinBox_Temperature.setValue(Constants.Temperature_Set_Value)

    def _set_PID_T_default(self):
        """The whole config.txt back to the defaults. Only the fallback of
        `_reset_temperature_config` for a missing or unreadable file: nothing
        else may write the PID rows but Set PID (HANDOFF §3)."""
        _path = Constants.manual_frequencies_path
        np.savetxt( _path,  np.row_stack([Constants.Temperature_Set_Value * 1000,
                                          Constants.cycling_time_default,
                                          Constants.P_share_default,
                                          Constants.I_share_default,
                                          Constants.D_share_default,
                                          Constants.PID_boolean_default,
                                          Constants.CTRL_boolean_default]), fmt='%d'  )

        self.ui.doubleSpinBox_Temperature.setValue(Constants.Temperature_Set_Value)
        # the PID Control window, if open, must show the file and not the past
        self._sync_pid_control()

    # Measurement method -> the line printed in the System Log at START
    _ESTIMATOR_DESCRIPTION = {
        "lorentzian": "phase-shifted Lorentzian fit on G (fallback: maximum of G), "
                      "datalog *_multi_lorentzian.csv / *_F<n>.csv",
        "argmax": "maximum of G and half-height width, datalog *_multi.csv / *_F<n>_max.csv",
        "legacy": "LEGACY maximum of the amplitude and -0.3 dB band (D = band / F, ppm), "
                  "datalog *_multi_legacy.csv / *_F<n>_legacy.csv",
    }

    def _get_estimator(self):
        """The run's measurement method from the Measurement Setup drop-down:
        "lorentzian", "argmax" or "legacy" (the item's data)."""
        try:
            value = self.ui.cBox_Estimator.currentData()
        except AttributeError:
            value = None
        return value or Constants.IMPEDANCE_ESTIMATOR

    def get_firmware_version(self, autoMode):
        """Ask the board its firmware version ('F') and offer the updater
        when it is not Constants.FW_VERSION.

        autoMode True = silent check after Connect (pop-ups only when an
        update is needed); False = Help > Firmware (always answers). Refused
        while an acquisition owns the port. The auto and menu branches below
        are the same query; only the final "up to date" pop-up differs.
        """
        # no port, no question. Without this the query returns an
        # empty string and the branch below reads that as "no firmware
        # information", which answers a closed port with *Please update
        # firmware version* -- the wrong problem, and the one the operator then
        # goes looking for.
        if not self._can_query_device():
            if not autoMode:
                PopUp.warning(self, Constants.app_title,
                              "Serial port not available.\n"
                              "Connect to the device, and stop the acquisition "
                              "first.")
            print(TAG, "Firmware version query skipped: port not available")
            return

        read_serial = ""
        firmware_version_current = ""

        # AUTO MODE: silent check after Connect
        if ( (self.worker.is_running() == False) and (autoMode == True)):
            try:
                # query firmware version over the persistent connection
                read_serial += self._serial_query(b'F\n')

                # firmware version: first non-empty line of the reply
                firmware_version_current = _first_reply_line(read_serial)
                self._firmware_version = firmware_version_current
                # the raw reply, because the branches below that raise the
                # update warning print nothing, and then a wrong answer and no
                # answer at all look identical from the outside
                print (TAG, "Firmware version response: {} [{}]".format(
                    repr(read_serial), "auto" if autoMode else "menu"))
                Log.i(TAG, "Firmware version response: {}".format(
                    repr(read_serial)))

                # a dead handle is not a busy board, and it is
                # checked first: after a firmware update the device
                # re-enumerates and every read raises instead of answering
                if self._link_lost():
                    self._report_link_lost("Firmware version query", autoMode)
                    return

                # a board still finishing a sweep is not a board
                # with old firmware, and must not be reported as one
                if self._board_busy(firmware_version_current):
                    print (TAG, "Board still busy: firmware check skipped")
                    Log.w(TAG, "Board still busy: firmware check skipped")
                    if not autoMode:
                        PopUp.warning(self, Constants.app_title,
                                      "The board is still sending measurement "
                                      "data.\nWait a moment and try again.")
                    return

                # no version at all: offer the update (Yes), insist once (No)
                if (firmware_version_current == ""):
                    upgrade_firmware = PopUp.warning_exec(self, "FIRMWARE UPDATE", "Please update firmware version " + str(Constants.FW_VERSION) +
                                                          ". Press Yes button to continue the firmware update procedure")

                    if (upgrade_firmware == True):
                        self._run_firmware_updater()

                    elif (upgrade_firmware == False):
                        upgrade_firmware_critical = PopUp.critical_exec(self, "FIRMWARE UPDATE",
                                                                        "Failure to update the firmware may result in a software crash or malfunction." + "\n\r" +
                                                                        "Please update firmware version " + str(Constants.FW_VERSION) +
                                                                        ". Press Yes button to continue the firmware update procedure")
                        if (upgrade_firmware_critical == True):
                                self._run_firmware_updater()

                # wrong version: same two dialogs
                elif (not _firmware_is_current(firmware_version_current)):
                    upgrade_firmware = PopUp.warning_exec(self, "FIRMWARE UPDATE", "Please update firmware version " + str(Constants.FW_VERSION) +
                                                          ". Press Yes button to continue the firmware update procedure")
                    if (upgrade_firmware == True):
                        self._run_firmware_updater()

                    elif (upgrade_firmware == False):
                        upgrade_firmware_critical = PopUp.critical_exec(self, "FIRMWARE UPDATE",
                                                                        "Failure to update the firmware may result in a software crash or malfunction." + "\n\r" +
                                                                        "Please update firmware version " + str(Constants.FW_VERSION) +
                                                                        ". Press Yes button to continue the firmware update procedure")
                        # "Yes" here used to do nothing for an outdated firmware (only the
                        # empty-version branch ran the updater) -- 2026-12-17
                        if (upgrade_firmware_critical == True):
                            self._run_firmware_updater()

                # up to date
                elif (_firmware_is_current(firmware_version_current)):
                    # the reported string, not the expected one: on the
                    # prototype board they differ, and the operator has to see
                    # which firmware actually answered
                    print ("Firmware Version " + str(firmware_version_current))

            except:
                print ("Warning: Unable to open serial port. Please check device connection.")

        # MENU: Help > Firmware, only while no acquisition runs
        elif ((self.worker.is_running() == False) and (autoMode == False)):
            try:
                # query firmware version over the persistent connection
                read_serial += self._serial_query(b'F\n')

                # firmware version: first non-empty line of the reply
                firmware_version_current = _first_reply_line(read_serial)
                self._firmware_version = firmware_version_current
                # the raw reply, because the branches below that raise the
                # update warning print nothing, and then a wrong answer and no
                # answer at all look identical from the outside
                print (TAG, "Firmware version response: {} [{}]".format(
                    repr(read_serial), "auto" if autoMode else "menu"))
                Log.i(TAG, "Firmware version response: {}".format(
                    repr(read_serial)))

                # a dead handle is not a busy board, and it is
                # checked first: after a firmware update the device
                # re-enumerates and every read raises instead of answering
                if self._link_lost():
                    self._report_link_lost("Firmware version query", autoMode)
                    return

                # a board still finishing a sweep is not a board
                # with old firmware, and must not be reported as one
                if self._board_busy(firmware_version_current):
                    print (TAG, "Board still busy: firmware check skipped")
                    Log.w(TAG, "Board still busy: firmware check skipped")
                    if not autoMode:
                        PopUp.warning(self, Constants.app_title,
                                      "The board is still sending measurement "
                                      "data.\nWait a moment and try again.")
                    return

                # no version at all: offer the update (Yes), insist once (No)
                if (firmware_version_current == ""):
                    upgrade_firmware = PopUp.warning_exec(self, "FIRMWARE UPDATE", "Please update firmware version " + str(Constants.FW_VERSION) +
                                                          ". Press Yes button to continue the firmware update procedure")

                    if (upgrade_firmware == True):
                        self._run_firmware_updater()

                    elif (upgrade_firmware == False):
                        upgrade_firmware_critical = PopUp.critical_exec(self, "FIRMWARE UPDATE",
                                                                        "Failure to update the firmware may result in a software crash or malfunction." + "\n\r" +
                                                                        "Please update firmware version " + str(Constants.FW_VERSION) +
                                                                        ". Press Yes button to continue the firmware update procedure")
                        if (upgrade_firmware_critical == True):
                                self._run_firmware_updater()

                # wrong version: same two dialogs
                elif (not _firmware_is_current(firmware_version_current)):
                    upgrade_firmware = PopUp.warning_exec(self, "FIRMWARE UPDATE", "Please update firmware version " + str(Constants.FW_VERSION) +
                                                          ". Press Yes button to continue the firmware update procedure")
                    if (upgrade_firmware == True):
                        self._run_firmware_updater()

                    elif (upgrade_firmware == False):
                        upgrade_firmware_critical = PopUp.critical_exec(self, "FIRMWARE UPDATE",
                                                                        "Failure to update the firmware may result in a software crash or malfunction." + "\n\r" +
                                                                        "Please update firmware version " + str(Constants.FW_VERSION) +
                                                                        ". Press Yes button to continue the firmware update procedure")
                        # "Yes" here used to do nothing for an outdated firmware (only the
                        # empty-version branch ran the updater) -- 2026-12-17
                        if (upgrade_firmware_critical == True):
                            self._run_firmware_updater()

                # up to date: say so
                elif (_firmware_is_current(firmware_version_current)):
                    print ("Firmware Version " + str(firmware_version_current))
                    PopUp.info_not_blocking_rtf(self, "Firmware Information",
                    "Firmware Version " +  str(firmware_version_current) + "<br>" +
                    "openQCM Next installed the most recent firmware. " + "<br>"  +
                    "For more info please visit " + "<br>"  +
                    "<a href='https://openqcm.com/openqcm-next-software/'>openQCM NEXT Firmware webpage</a>"
                    )

            except:
                print ("Warning: Unable to open serial port. Please check device connection.")

        # MENU during an acquisition: the port is not ours
        elif ((self.worker.is_running() == True) and (autoMode == False)):
            PopUp.warning_not_blocking(self, "Firmware information","Warning: unable to get firmware information during a measurement session")

    def _firmware_image(self, directory):
        """The .hex this software wants on the board, right variant included.

        ⚠️ Derived from Constants.FW_VERSION, never spelled out. The image and
        the version the check demands are the same fact, and a hard-coded file
        name is how the folder ended up shipping `0.1.5` while the software
        asked for `0.1.5c` -- the operator updated, and was asked to update
        again by the same dialog.

        The variant follows what the board has just answered. A no-TEC
        prototype reports the '-TEST' suffix, and handing it the TEC image
        would flash a firmware for hardware it does not have. When the board
        answered nothing at all the production image is the safe guess, and the
        log says which one was chosen either way.

        Returns None when the image is not there, which is not fatal: the
        loader still opens, just empty, exactly as it always did.
        """
        reported = getattr(self, "_firmware_version", "") or ""
        variant = ("_TEST"
                   if reported.endswith(Constants.FW_VERSION_TEST_SUFFIX)
                   else "")
        name = "openQCM_Next_py_{}{}_teensy.ino.TEENSY40.hex".format(
            Constants.FW_VERSION, variant)
        path = directory + name
        if os.path.exists(path):
            print(TAG, "Firmware image: {} (board reported {})"
                  .format(name, repr(reported)))
            Log.i(TAG, "Firmware image: {}".format(name))
            return path
        print(TAG, "Firmware image {} not found in {} -- the loader will open "
              "with no file".format(name, directory))
        Log.w(TAG, "Firmware image {} not found".format(name))
        return None

    def _run_firmware_updater(self):
        """Launch the Teensy loader (TyUploader.exe on Windows, Teensy.app on
        macOS) with the expected .hex, then drop the GUI serial connection:
        flashing re-enumerates the USB device."""
        import os, sys, subprocess
        # ⚠️ Resolved from this module, not from os.getcwd(). The old path
        # only existed when the application happened to be started from
        # `software/`; from a launcher, a packaged build, or any other
        # directory the updater silently did not open at all. Same fix and
        # same reason as APP_ICON in mainWindow_ui.
        directory_firmware_update = os.path.normpath(
            os.path.join(os.path.dirname(os.path.abspath(__file__)),
                         "..", "firmware_update")) + os.sep

        exe_name = "TyUploader.exe"
        app_name = "Teensy.app"

        # ⚠️ The launch used to be silent whichever way it went. os.startfile
        # raises and `open` returns a non-zero code, and neither was looked
        # at, so a procedure that did nothing read exactly like one that
        # worked -- there was no line in the log either way.
        target = directory_firmware_update + (exe_name
                                              if sys.platform == "win32"
                                              else app_name)
        print(TAG, "Firmware updater: {} (present: {})"
              .format(target, os.path.exists(target)))
        Log.i(TAG, "Firmware updater: {}".format(target))
        # ⚠️ The loader used to open with no file, so the operator picked the
        # image by hand out of a folder whose only .hex was the wrong version
        # and, on a prototype, the wrong variant too. The software already knows
        # which one it wants -- it has just read the reported version, suffix
        # included -- so it hands it over. Teensy.app declares no document type
        # but does implement application:openFile:, which is what `open -a`
        # sends; verified on Teensy Loader 1.52.
        image = self._firmware_image(directory_firmware_update)
        try:
            if sys.platform == "win32":
                if image:
                    subprocess.Popen([target, image])
                else:
                    os.startfile(target)
            elif sys.platform == "darwin":
                argv = (["open", "-a", target, image] if image
                        else ["open", target])
                rc = subprocess.call(argv)
                if rc != 0 and image:
                    # passing the file is the improvement, not the requirement:
                    # fall back to the old behaviour rather than fail outright
                    print(TAG, "Firmware updater: open -a with the image "
                          "exited {}, retrying without it".format(rc))
                    Log.w(TAG, "Firmware updater: retrying without the image")
                    rc = subprocess.call(["open", target])
                if rc != 0:
                    raise OSError("open exited with code {}".format(rc))
            else:
                rc = subprocess.call(["xdg-open", target])
                if rc != 0:
                    raise OSError("xdg-open exited with code {}".format(rc))
        except Exception as e:
            print(TAG, "Firmware updater not launched: {}".format(str(e)))
            Log.e(TAG, "Firmware updater not launched: {}".format(str(e)))
            PopUp.warning(self, Constants.app_title,
                          "The firmware updater could not be launched.\n\n"
                          "{}".format(target))
            return

        # ⚠️ Reprogramming the board re-enumerates the USB device, so from
        # here the handle this window holds is dead -- not maybe, always.
        # And the launcher returns as soon as the loader is on screen, not
        # when the board has been flashed, so there is nothing to wait for
        # and nothing to detect: the connection is forfeit the moment the
        # operator starts. Saying so now is what stops the next query from
        # reading ENXIO off a stale handle and reporting it as a board
        # still sending measurement data.
        if self._serial_connected:
            self._disconnect_serial(
                "firmware update in progress -- reconnect when it is done")
            # ⚠️ The status bar already says it and the Connect button has
            # already flipped back, so this dialog is redundant by design --
            # and it is here anyway. The operator's attention is on the Teensy
            # Loader in another application at this moment, not on our status
            # bar, and coming back to a window that silently stopped being
            # connected is how the next query gets blamed on the board.
            # Non-blocking: the loader is what needs the hands right now.
            PopUp.info_not_blocking(
                self, "FIRMWARE UPDATE",
                "Disconnected from serial port.\n\n"
                "Firmware update in progress.\n"
                "Reconnect when it is done.")

    def closeEvent(self, evnt):
        """Window close: ask for confirmation, stop a running acquisition,
        close every secondary window and restore stdout/stderr."""
        # Check if we're already handling a close event
        if self._closing:
            evnt.accept()
            return

        # Set the closing flag
        self._closing = True

        # Show confirmation popup before closing
        res = PopUp.question(self, "Exit Application", "Are you sure you want to quit the application?")

        if res:
            # If user confirms, handle closing process as before
            if self.worker.is_running():
                print(TAG, 'Window closed without stopping the capture, application will stop...')
                Log.i(TAG, "Window closed without stopping the capture, application will stop...")
                self.stop()

            # take the auxiliary views down with the window
            self._close_raw_data_view()
            self._close_impedance_data_view()
            self._close_peak_data_view()
            self._close_pid_control()
            self._close_tec_current_view()
            self._close_datalog_views()

            # Restore stdout/stderr before the window is destroyed
            self._restore_system_log()
            # Accept the close event
            evnt.accept()
        else:
            # If user cancels, reset the closing flag and ignore the event
            self._closing = False
            evnt.ignore()

    def _board_busy(self, response):
        """True when the reply cannot be trusted because the board was talking.

        ⚠️ The distinction matters more than it looks. An unrecognised reply
        used to reach the "no firmware information" branch, which answers with
        *Please update firmware version* -- so a board mid-sweep was reported as
        a board with old firmware, and the operator went looking for the wrong
        problem. Two signs, either is enough: the drain timed out with the port
        still talking, or the answer carries a semicolon, which no version and
        no identification number does but every sweep sample line does.

        ⚠️ A handle that *raised* is not one of the two. It used to be, because
        the drain returned the same False for both, and that is how a board
        which had just re-enumerated after a firmware update was reported as a
        board still sweeping. See _link_lost().
        """
        if getattr(self, "_last_drain", DRAIN_QUIET) == DRAIN_BUSY:
            return True
        return ";" in (response or "")

    def _link_lost(self):
        """True when the last query found a dead handle, not a busy board.

        ⚠️ _can_query_device() cannot catch this: pyserial's isOpen()
        returns the is_open flag, which stays True after the device node
        underneath it has gone. Only an actual read finds out.
        """
        return getattr(self, "_last_drain", DRAIN_QUIET) == DRAIN_LINK_LOST

    def _report_link_lost(self, what, auto_mode, popup_text=None):
        """Say the link is gone, and make the GUI state match.

        ⚠️ Not "the board is still sending measurement data". That
        message tells the operator to wait, and waiting never revives a
        handle whose device node is gone -- which is what a firmware update
        leaves behind every single time, because reprogramming the Teensy
        re-enumerates the USB device. The remedy is a reconnect, so the
        window goes to Disconnected and says so.
        """
        print(TAG, "{}: serial link lost, the board re-enumerated or was "
              "unplugged".format(what))
        Log.w(TAG, "{}: serial link lost".format(what))
        self._disconnect_serial("connection to the board lost")
        if not auto_mode:
            # the default speaks of a firmware update because the query paths
            # that call this meet a lost link right after one; a caller that
            # knows the real cause passes its own text
            PopUp.warning(self, Constants.app_title, popup_text or (
                          "The connection to the board was lost.\n\n"
                          "This is expected right after a firmware update: "
                          "the board reappears as a new device. Press "
                          "Connect to reconnect."))

    def _on_acquisition_ended(self):
        """Close a single/multiscan run whose process is no longer alive.

        Same teardown as the Stop button. Then the reason decides the state:
        the port gone from the system → Disconnected, with the reconnect popup;
        the port still there → the process died, say so and stay connected.
        """
        self._acquisition_watch = False
        port = self._connected_port
        try:
            port_gone = port is not None and port not in self.worker.get_source_ports(SourceType.serial)
        except Exception:
            port_gone = False
        print(TAG, "Acquisition process ended by itself (port {}: {})".format(
            port, "gone" if port_gone else "still present"))
        Log.w(TAG, "Acquisition process ended by itself (port {}: {})".format(
            port, "gone" if port_gone else "still present"))
        self.stop()
        if port_gone:
            self._report_link_lost(
                "Acquisition", auto_mode=False,
                popup_text="The connection to the board was lost during the "
                           "acquisition: the USB cable was unplugged or the board "
                           "was reset.\n\nThe datalog is saved up to the last "
                           "complete cycle. Reconnect the board and press Connect.")
        else:
            self._set_status("warn", "Acquisition ended")
            self._set_message("the acquisition process ended unexpectedly")
            PopUp.warning(self, Constants.app_title,
                          "The acquisition ended unexpectedly.\n\n"
                          "The datalog is closed up to the last cycle. "
                          "See the System Log for the cause.")

    def _can_query_device(self):
        """True when the GUI itself can talk to the board right now.

        ⚠️ Not just `_serial_connected`: start() hands the port to the
        acquisition process by CLOSING the handle without dropping the
        reference, so `_serial_lock is not None` stays true while the child
        owns the port. Whether it is OPEN is what decides.

        The same predicate drives the menu state and the two query methods, so
        a greyed-out entry and a refused query can never disagree about what
        the instrument is doing.
        """
        if not self._serial_connected or self._serial_lock is None:
            return False
        try:
            if not self._serial_lock.isOpen():
                return False
        except Exception:
            return False
        return not (self.worker is not None and self.worker.is_running())

    def _enable_device_queries(self):
        """Grey out the two menu queries unless the board can actually answer.

        ⚠️ Both talk to the board over the persistent handle, so both need an
        open port and an idle acquisition -- while a measurement runs the child
        process owns the port. Disconnected, the query used to reach the
        firmware check anyway and come back empty, which that code reads as "no
        firmware information" and answers with *Please update firmware version*:
        a closed port reported as an out-of-date board.

        The runtime guards inside the two methods stay: a menu item can also be
        triggered by a shortcut, and the automatic query on connect does not go
        through the menu at all.
        """
        can_ask = self._can_query_device()
        for name in ("actionFirmware", "actionSerialNumber"):
            act = getattr(self.ui, name, None)
            if act is not None:
                act.setEnabled(can_ask)
        # PID Control is not a query: it has a path during an acquisition too,
        # so it follows the connection, not the idle port
        self._sync_pid_control()

    def _enable_estimator(self, enabled):
        """The measurement-method drop-down: editable only while idle, in multiscan
        and single mode (both measure with it since 2026-12-17); Peak Detection
        publishes nothing."""
        try:
            self.ui.cBox_Estimator.setEnabled(
                bool(enabled) and self._get_source() in (SourceType.multiscan,
                                                         SourceType.serial))
        except AttributeError:
            pass

    def _enable_ui(self, enabled):
        """Set the controls for idle (enabled=True) or running (False).

        Run-time controls (Stop, Clear, Reference, Autoscale, TEC reset) take
        the opposite state of the setup controls."""
        # the port combo stays locked while a connection is active
        self.ui.cBox_Port.setEnabled(enabled and not self._serial_connected)

        # both branches are identical (kept for the explicit mode split)
        if ( self._get_source() == SourceType.calibration):
            self.ui.cBox_Speed.setEnabled(not enabled)
        else:
            self.ui.cBox_Speed.setEnabled(not enabled)

        # serial quick-select buttons are idle-only (multiscan keeps
        # them live during acquisition as a purely-visual curve filter)
        if self._get_source() == SourceType.serial:
            for b in getattr(self, "_overtone_buttons", []):
                b.setEnabled(enabled)

        # pButton_Start is the Start/Stop toggle: usable while running (as
        # Stop), gated only on an active serial connection.
        self.ui.pButton_Start.setEnabled(self._serial_connected)
        # the two device queries follow the same rule as Start
        self._enable_device_queries()
        # reflect the running state on the toggle (enabled True == idle)
        _running = not enabled
        # minimalist outline glyphs: ▷ play (start), □ square (stop)
        self.ui.pButton_Start.setText("□  Stop" if _running else "▷  Start")
        self.ui.pButton_Start.setProperty("running", _running)
        self.ui.pButton_Start.style().unpolish(self.ui.pButton_Start)
        self.ui.pButton_Start.style().polish(self.ui.pButton_Start)

        self.ui.cBox_Source.setEnabled(enabled)
        # the method is chosen before START and locked while running:
        # the acquisition process received it once, at start
        self._enable_estimator(enabled)
        self.ui.pButton_Stop.setEnabled(not enabled)

        self.ui.pButton_Clear.setEnabled(not enabled)
        self.ui.pButton_Reference.setEnabled(not enabled)
        self.ui.pButton_Autoscale.setEnabled(not enabled)
        self.ui.pButton_Reference_Not.setEnabled(not enabled)

        self.ui.pButton_TEC_Reset.setEnabled(not enabled)

    # -------------------------------------------------------------------------
    # View menu, theme, status bar
    # -------------------------------------------------------------------------
    def _setup_theme_menu(self):
        """Fill the View menu: Sidebar, Status Bar, delta cursors, Grid, and a
        Theme submenu with an exclusive Light/Dark choice."""
        # the UI builder provides the View menu in the menu skeleton
        menu_view = getattr(self.ui, "menuView", None)
        if menu_view is None:
            menu_view = self.menuBar().addMenu("View")
        # Order taken from Q-1 v3.0: what the window shows first, what the plots
        # show next, then the theme last behind a separator. Same entries as
        # before -- only the order and the grouping move.
        # panel visibility toggles (Sidebar, Status bar)
        self._act_view_sidebar = QtGui.QAction("Sidebar", self)
        self._act_view_sidebar.setCheckable(True)
        self._act_view_sidebar.setChecked(True)
        self._act_view_sidebar.toggled.connect(self._toggle_sidebar)
        menu_view.addAction(self._act_view_sidebar)
        self._act_view_statusbar = QtGui.QAction("Status Bar", self)
        self._act_view_statusbar.setCheckable(True)
        self._act_view_statusbar.setChecked(True)
        self._act_view_statusbar.toggled.connect(self._toggle_statusbar)
        menu_view.addAction(self._act_view_statusbar)
        # delta cursors and Grid (frequency / dissipation panels).
        # Grid lives here because pyqtgraph's own right-click menu has no grid
        # entry, and the custom right-click menu that used to carry it is gone.
        # Q-1 has no Grid entry, so it sits beside the cursors, which is the
        # other plot-display toggle.
        self._act_cursors = QtGui.QAction("Δ Cursors (F / D)", self)
        self._act_cursors.setCheckable(True)
        self._act_cursors.toggled.connect(self._toggle_all_cursors)
        menu_view.addAction(self._act_cursors)
        self._act_grid = QtGui.QAction("Grid", self)
        self._act_grid.setCheckable(True)
        self._act_grid.toggled.connect(self._toggle_all_grids)
        menu_view.addAction(self._act_grid)

        menu_view.addSeparator()
        theme_menu = menu_view.addMenu("Theme")
        group = QtGui.QActionGroup(self)
        group.setExclusive(True)
        self._act_theme_light = QtGui.QAction("Light", self)
        self._act_theme_light.setCheckable(True)
        self._act_theme_dark = QtGui.QAction("Dark", self)
        self._act_theme_dark.setCheckable(True)
        group.addAction(self._act_theme_light)
        group.addAction(self._act_theme_dark)
        theme_menu.addAction(self._act_theme_light)
        theme_menu.addAction(self._act_theme_dark)
        self._act_theme_light.triggered.connect(lambda: self._apply_theme("light"))
        self._act_theme_dark.triggered.connect(lambda: self._apply_theme("dark"))
        # menu-bar corner quick toggle
        _btn = getattr(self.ui, "themeToggleButton", None)
        if _btn is not None:
            _btn.clicked.connect(lambda: self._apply_theme(
                "dark" if self._theme == "light" else "light"))

    def _open_help_website(self):
        """Open the openQCM NEXT software page in the default browser."""
        import webbrowser
        try:
            webbrowser.open("https://openqcm.com/openqcm-next-software/")
        except Exception as e:
            print(TAG, "Could not open help URL: {}".format(str(e)))

    def _show_about(self):
        """About dialog: name, version, one-line description, website link."""
        msg = ("<b>openQCM NEXT</b> &mdash; version {}<br><br>"
               "Real-time acquisition and analysis software for the openQCM NEXT "
               "Quartz Crystal Microbalance.<br><br>"
               "<a href='https://openqcm.com/openqcm-next-software/'>"
               "openQCM NEXT software webpage</a>").format(Constants.app_version)
        PopUp.info_not_blocking_rtf(self, "About openQCM NEXT", msg)

    def _toggle_sidebar(self, checked):
        """Show/hide the left sidebar (mainSplitter pane 0)."""
        # the pane wraps the scroll area AND the pinned Start/Stop button, so it
        # is the pane that has to be hidden
        pane = getattr(self.ui, "sidebarPane", None) \
            or getattr(self.ui, "sidebarScroll", None)
        if pane is not None:
            pane.setVisible(checked)

    def _toggle_statusbar(self, checked):
        """Show/hide the bottom status bar."""
        bar = getattr(self.ui, "statusBarFrame", None)
        if bar is not None:
            bar.setVisible(checked)

    # The machine state lives in the COLOUR OF ONE DOT, as in Q-1 v3.0. It used to
    # be a coloured pill behind the status text plus <font> tags inside the
    # message, which said the same thing twice and left the message itself harder
    # to read. Absolute colours, not palette ones: these are state semantics, and
    # they have to mean the same on both themes.
    _STATUS_DOT = {
        "disconnected": "#888888",   # serial not connected
        "standby": "#ffd700",        # connected, not acquiring
        "warn": "#ff9800",           # processing, or a recoverable warning
        "ok": "#4caf50",             # monitoring / success
        "err": "#f44336",            # error
    }

    def _status_dot(self, key):
        """Stylesheet for the state dot; remembers the key so a theme switch can
        re-apply it."""
        self._status_key = key
        return "color: {}; font-size: 14px;".format(
            self._STATUS_DOT.get(key, self._STATUS_DOT["standby"]))

    def _set_status(self, key, text=None):
        """Colour the state dot and, optionally, set the plain status text."""
        self.ui.statusIndicator.setStyleSheet(self._status_dot(key))
        if text is not None:
            self.ui.infostatus.setText(text)

    def _set_message(self, text):
        """The message beside the status: plain text, no colour of its own."""
        self.ui.infobar.setText(text)

    # TEC state banner colours (background, text). Keys: off (follows the
    # theme, see _tec_state_pill) / warn (reaching the set-point) / active / err.
    _TEC_PILL_BG = {"warn": ("#ffd54f", "#4a3f00"),
                    "active": ("rgba(0, 142, 192, 0.35)", None),
                    "err": ("#ef5350", "#ffffff")}

    def _tec_state_pill(self, key):
        """Stylesheet for label_Temperature_state; remembers the state so a
        theme switch can re-apply it."""
        self._tec_state_key = key
        if key == "off":
            p = getattr(self, "_theme_palette", theme.LIGHT)
            return ("background-color: {}; color: {}; border: 1px solid {}; "
                    "border-radius: 6px; padding: 3px 6px;").format(
                        p["field_bg"], p["text"], p["border"])
        bg, fg = self._TEC_PILL_BG[key]
        fg_css = "color: {};".format(fg) if fg else ""
        return ("background-color: {}; {} border: 1px solid transparent; "
                "border-radius: 6px; padding: 3px 6px;").format(bg, fg_css)

    def _set_indicator_temperature(self, value):
        """Sidebar temperature readout + its bottom-bar mirror."""
        self.ui.indicator_temperature.setText(str(value))
        self.ui.statusTempValue.setText("T: {}".format(value))

    def _reset_status_readings(self):
        """Reset the bottom-bar compact readings to placeholders."""
        for lbl, tag in ((self.ui.statusTempValue, "T"),
                         (self.ui.statusSampValue, "S")):
            lbl.setText("{}: --".format(tag))

    def _apply_theme(self, name):
        """Apply the light/dark theme: window QSS + pyqtgraph repaint + persist."""
        name = "dark" if name == "dark" else "light"
        self._theme = name
        self._theme_palette = theme.palette(name)
        # window-wide Qt Style Sheet
        self.setStyleSheet(theme.qss(self._theme_palette))
        # The combo chevron is painted, not styled, so a stylesheet cannot reach
        # it: hand it the palette here. Class attributes, so every combo in the
        # application follows in one step.
        _Chevroned.chevron_colour = self._theme_palette["muted"]
        _Chevroned.chevron_colour_disabled = self._theme_palette["disabled_text"]
        # the popup needs its own sheet, set on its own widgets: the window's
        # style sheet does not reach a top-level popup container
        ChevronComboBox.popup_qss = theme.popup_qss(self._theme_palette)
        ChevronComboBox.popup_background = self._theme_palette["panel"]
        # the three classes explicitly, rather than QtGui.QWidget: the widgets are
        # only reachable through QtGui here because pyqtgraph injects them, and
        # leaning on that is what broke File > Open Log
        for cls in (ChevronComboBox, ChevronSpinBox, ChevronDoubleSpinBox):
            for widget in self.findChildren(cls):
                if isinstance(widget, ChevronComboBox):
                    widget._style_popup()
                widget.update()
        # re-apply the status dot so it survives the new style sheet
        self.ui.statusIndicator.setStyleSheet(
            self._status_dot(getattr(self, "_status_key", "standby")))
        # the corner toggle shows the theme it switches to
        _btn = getattr(self.ui, "themeToggleButton", None)
        if _btn is not None:
            _btn.setText("☾ dark" if name == "light" else "☀ light")
        # re-apply the TEC state banner so 'off' follows the theme
        self.ui.label_Temperature_state.setStyleSheet(
            self._tec_state_pill(getattr(self, "_tec_state_key", "off")))
        # pyqtgraph plots (background / axes / titles)
        self._apply_plot_theme(theme.PLOT[name])
        # the open auxiliary views follow too: their canvases took the palette
        # at construction, and the QSS alone repaints only the frame around them
        views = [getattr(self, attr, None)
                 for attr in ("_tec_current_view", "_raw_data_view", "_peak_data_view")]
        views.extend(getattr(self, "_datalog_views", []))
        for view in views:
            if view is None or not hasattr(view, "apply_theme"):
                continue
            try:
                view.apply_theme(name)
            except RuntimeError:
                pass
        # keep the menu checkmarks in sync
        try:
            self._act_theme_light.setChecked(name == "light")
            self._act_theme_dark.setChecked(name == "dark")
        except Exception:
            pass
        # persist the choice for the next launch
        try:
            QtCore.QSettings("openQCM", "NEXT").setValue("theme", name)
        except Exception:
            pass

    def _apply_plot_theme(self, pt):
        """Repaint pyqtgraph backgrounds, axes and titles for the active theme."""
        # GraphicsLayoutWidget backgrounds
        for w in (getattr(self.ui, "plt", None),
                  getattr(self.ui, "pltB", None),
                  getattr(self.ui, "pltD", None),
                  getattr(self.ui, "pltG", None),
                  getattr(self.ui, "pltSus", None),
                  getattr(self.ui, "pltLocus", None)):
            if w is not None:
                try:
                    w.setBackground(pt["bg"])
                except Exception:
                    pass
        # per-plot axes + title (guarded: some refs are ViewBoxes or None)
        for plot in (self._plt0, self._plt2, self._pltD, self._plt4,
                     self._pltG, self._pltSus, self._pltLocus):
            if plot is None:
                continue
            for side in ("left", "bottom", "right", "top"):
                try:
                    ax = plot.getAxis(side)
                except Exception:
                    continue
                if ax is None:
                    continue
                try:
                    ax.setPen(pg.mkPen(color=pt["axis"]))
                except Exception:
                    pass
                try:
                    ax.setTextPen(pg.mkPen(color=pt["axis"]))
                except Exception:
                    pass
                if side in ("left", "bottom"):
                    try:
                        ax.setLabel(**{"color": pt["axis"]})
                    except Exception:
                        pass
            # recolor the plot title if it has one
            try:
                title_item = getattr(plot, "titleLabel", None)
                if title_item is not None and title_item.text:
                    plot.setTitle(title_item.text, color=pt["title"])
            except Exception:
                pass
        # recolor the theme-dependent single curves: the amplitude
        # sweep and the temperature used to be drawn white, and vanished on the
        # light theme's white plot background -- give them the theme foreground
        # curve color.
        curve = pt.get("curve", pt["axis"])
        for line in (getattr(self, "_plt0_line", None),
                     getattr(self, "_plt4_line", None)):
            if line is not None:
                try:
                    line.setPen(pg.mkPen(color=curve))
                except Exception:
                    pass

    def _curve_color(self):
        """Foreground curve color for the active theme (amplitude sweep and
        temperature; their hardcoded white pen is invisible on the light
        theme's white plot background)."""
        return theme.PLOT[self._theme].get("curve", "#333333")

    # -------------------------------------------------------------------------
    # System Log, window title, datalog filename, board number
    # -------------------------------------------------------------------------
    def _install_system_log(self):
        """Redirect stdout/stderr into the System Log tab, keeping the original
        streams (terminal / file logging unaffected). Reversed in closeEvent."""
        self.systemLog = self.ui.systemLog   # created by the UI builder
        self._stdout_orig = sys.stdout
        self._stderr_orig = sys.stderr
        sys.stdout = LogStream(self.systemLog, self._stdout_orig)
        sys.stderr = LogStream(self.systemLog, self._stderr_orig)
        print(TAG, "System Log ready.")

    def _restore_system_log(self):
        """Restore the original stdout/stderr (called when the window closes)."""
        if getattr(self, "_stdout_orig", None) is not None:
            sys.stdout = self._stdout_orig
        if getattr(self, "_stderr_orig", None) is not None:
            sys.stderr = self._stderr_orig

    def _setup_log_filename_label(self):
        """Bind the datalog-filename label (created by the UI builder in the
        sidebar status area, hidden while idle -- Peak Detection writes no log)."""
        self._window_title_base = self.windowTitle()
        self.lblLogFile = self.ui.lblLogFile

    def _window_title(self, filename=None):
        """Compose the window title: name, board number, datalog.

        One place, because the two suffixes arrive from unrelated events -- the
        board answers 'S' on connect, the filename appears on START -- and
        composing them where they arrive is how one erases the other.
        """
        title = self._window_title_base
        if self._board_serial:
            title = "{} [{}]".format(title, self._board_serial)
        if filename:
            title = "{} — {}".format(title, filename)
        return title

    def _first_valid_timestamp(self, values, times):
        """Timestamp of the OLDEST sample that actually carries a datum.

        ⚠️ RingBuffer.get_all() returns the **newest** sample at index 0 and
        pads the tail with NaN, so array order runs backwards in time. The
        warm-up samples -- real timestamps, NaN values, because no mean exists
        until the circular buffer has filled -- therefore sit at the HIGH
        indices, behind the valid ones. The oldest datum actually drawn is the
        last element of the leading run of non-NaN values, and that is the
        instant the relative axis should call zero.

        Returns None while nothing valid has arrived yet, so the caller can try
        again on the next tick instead of latching a reference to a sample the
        user will never see.
        """
        oldest = None
        for i in range(len(values)):
            if np.isnan(values[i]):
                break
            if not np.isnan(times[i]):
                oldest = times[i]
        return oldest

    def _show_log_filename(self, filename):
        """Show/clear the datalog filename in the sidebar and window title.

        ⚠️ The eliding is the label's own job now (ui/widgets.ElidedLabel) and
        must not come back here. This method runs while the label is still
        hidden, so the width it could measure is Qt's default 100 px, not the
        260-400 px the sidebar actually gives it -- the name was cut to 140 px
        with 244 available. And the sidebar is draggable, so even a correct
        width measured here would be stale as soon as the splitter moved.
        """
        if filename:
            self.lblLogFile.setText("Log: " + filename)
            self.lblLogFile.show()
        else:
            self.lblLogFile.clear()
            self.lblLogFile.setToolTip("")
            self.lblLogFile.hide()
        self._current_log_filename = filename
        self.setWindowTitle(self._window_title(filename))

    def _show_board_serial(self, serial_number):
        """Put the board number under the brand and into the window title."""
        self._board_serial = serial_number
        if serial_number:
            self.ui.lblSerialNumber.setText("S/N {}".format(serial_number))
            self.ui.lblSerialNumber.show()
        else:
            self.ui.lblSerialNumber.clear()
            self.ui.lblSerialNumber.hide()
        self.setWindowTitle(
            self._window_title(getattr(self, "_current_log_filename", None)))

    def _query_serial_number(self, auto_mode=False):
        """Ask the board for its identification number (serial command 'S').

        The firmware reads four bytes of EEPROM and answers SSNN -- 1920 -- or
        NO_SERIAL when the board has never been programmed. Three outcomes, and
        they mean different things: no valid answer at all is a firmware older
        than 0.1.5b, NO_SERIAL is a board whose EEPROM was never written, and
        anything else is the number.

        auto_mode runs it silently, which is how the connect path uses it: a
        popup on every connect would be noise.
        """
        if self.worker is not None and self.worker.is_running():
            if not auto_mode:
                PopUp.warning(self, Constants.app_title,
                              "Cannot read the board number during an "
                              "acquisition.\nStop it first.")
            return

        if not self._can_query_device():
            if not auto_mode:
                PopUp.warning(self, Constants.app_title,
                              "Serial port not available.\n"
                              "Connect to the device, and stop the acquisition "
                              "first.")
            print(TAG, "Board number query skipped: port not available")
            return

        try:
            reply = self._serial_query(b'S\n')
        except Exception as e:
            print(TAG, "Board number query failed: {}".format(e))
            Log.e(TAG, "Board number query failed: {}".format(e))
            if not auto_mode:
                PopUp.warning(self, Constants.app_title,
                              "Failed to communicate with the device."
                              "\n\nError: {}".format(e))
            return

        response = _first_reply_line(reply)
        print(TAG, "Board number response: '{}' (raw {}) [{}]".format(
            response, repr(reply), "auto" if auto_mode else "menu"))
        Log.i(TAG, "Board number response: '{}'".format(response))

        if self._link_lost():
            self._report_link_lost("Board number query", auto_mode)
            return

        if self._board_busy(response):
            print(TAG, "Board still busy: number query skipped")
            Log.w(TAG, "Board still busy: number query skipped")
            if not auto_mode:
                PopUp.warning(self, Constants.app_title,
                              "The board is still sending measurement data.\n"
                              "Wait a moment and try again.")
            return

        if response == "NO_SERIAL":
            # the board answers, the EEPROM was never written
            self._show_board_serial(None)
            self.ui.lblSerialNumber.setText("S/N not programmed")
            self.ui.lblSerialNumber.show()
            if not auto_mode:
                PopUp.warning(self, Constants.app_title,
                              "This board has no identification number.\n\n"
                              "Its EEPROM has never been written by the "
                              "SerialNumber programmer sketch.")
            else:
                Log.w(TAG, "Board EEPROM not programmed (NO_SERIAL)")

        elif not (_BOARD_SERIAL_RE.match(response)
                  and 100 <= int(response) <= 25599):
            # no answer, or sweep bytes from a firmware that does not know 'S'
            self._show_board_serial(None)
            if not auto_mode:
                PopUp.warning(self, Constants.app_title,
                              "The firmware did not answer the board number "
                              "request.\n\nThis needs firmware {} or later."
                              "\nUpdate it from Tools > Check Firmware "
                              "Version.".format(Constants.FW_VERSION))
            else:
                Log.w(TAG, "Firmware does not support the board number query")

        else:
            self._show_board_serial(response)
            print(TAG, "Board identification number: {}".format(response))
            Log.i(TAG, "Board identification number: {}".format(response))
            if not auto_mode:
                # info_not_blocking, not info: NEXT's PopUp has no info(). That
                # is a Q-1 method, and porting the call without checking is how
                # the success path raised AttributeError on the first click.
                PopUp.info_not_blocking(self, Constants.app_title,
                                        "Board identification number: {}"
                                        .format(response))

    # -------------------------------------------------------------------------
    # Plots, timers, serial connection
    # -------------------------------------------------------------------------
    def _configure_plot(self):
        """Create every PlotItem of the main window, once, at start-up.

        Layout widgets (built by mainWindow_ui): ui.plt = amplitude sweep
        (_plt0) + temperature (_plt4); ui.pltB = frequency (_plt2); ui.pltD =
        dissipation (_pltD); ui.pltG / pltSus / pltLocus = impedance panel.
        Curves are created per run in start(). Every plot has the pyqtgraph
        context menu and 'Export' disabled: setMenuEnabled(False) silences the
        PlotItem menu AND the ViewBox one (a `ctrlMenu = None` only removed the
        former); the custom menu comes from _setup_plot_interactions.
        """
        # backgrounds: temperature + sweep, frequency, dissipation, impedance
        self.ui.plt.setBackground(background=Constants.plot_background_color)
        self.ui.pltB.setBackground(background=Constants.plot_background_color)
        self.ui.pltD.setBackground(background=Constants.plot_background_color)
        self.ui.pltG.setBackground(background=Constants.plot_background_color)
        self.ui.pltSus.setBackground(background=Constants.plot_background_color)
        self.ui.pltLocus.setBackground(background=Constants.plot_background_color)

        title1 = "Real-Time Plot: Amplitude / Phase"
        title2 = "Real-Time Plot: Resonance Frequency "
        title3 = "Real-Time Plot: Temperature"

        self.ui.plt.setAntialiasing(True)
        self.ui.pltB.setAntialiasing(True)
        self.ui.pltD.setAntialiasing(True)

        self._xaxis_sweep =  NonScientificAxis(orientation='bottom')
        self._xaxis_sweep.enableAutoSIPrefix(False)

        # ---------------------------------------------------------------------
        # AMPLITUDE SWEEP (x = frequency, or offset from the peak in multiscan)
        # ---------------------------------------------------------------------
        self._plt0 = self.ui.plt.addPlot(row=0, col=0, title= title1, **{'font-size':'10pt'}, axisItems={"bottom":self._xaxis_sweep})
        self._plt0.setLabel('bottom', 'Frequency', units='Hz')
        self._plt0.setLabel('left', 'Amplitude', units='dB')

        # ---------------------------------------------------------------------
        # LIVE IMPEDANCE PANEL (exact complex-divider formula)
        # ---------------------------------------------------------------------
        # Two views, all overtones overlaid, same per-overtone colours as the
        # frequency/dissipation plots. Display only: these spectra never reach the
        # datalog, which still carries the approximate-formula values.
        self.ui.pltG.setAntialiasing(True)
        self.ui.pltSus.setAntialiasing(True)
        self.ui.pltLocus.setAntialiasing(True)

        self._xaxis_G = NonScientificAxis(orientation='bottom')
        self._xaxis_G.enableAutoSIPrefix(False)
        self._xaxis_B = NonScientificAxis(orientation='bottom')
        self._xaxis_B.enableAutoSIPrefix(False)

        # conductance spectrum G(f) — x is the offset from the detected peak,
        # like the amplitude sweep plot, so all overtones share one axis
        self._pltG = self.ui.pltG.addPlot(row=0, col=0,
                                          title="Conductance G (exact)",
                                          **{'font-size': '10pt'},
                                          axisItems={"bottom": self._xaxis_G})
        self._pltG.setLabel('bottom', 'Frequency offset', units='Hz')
        self._pltG.setLabel('left', 'G', units='mS')
        # same as the other plots: setMenuEnabled(False) silences the PlotItem
        # menu AND the ViewBox one, which is the one right-click actually raises
        self._pltG.setMenuEnabled(False)
        self._pltG.scene().contextMenu = None
        # ⚠️ Default offset, like _legend_f and _legend_D. A negative x anchors
        # to the right edge and the anchor is computed once, when the legend is
        # created and this panel is still its construction width -- measured at
        # 68.6 px against a 265 px viewbox, which is outside the panel as laid
        # out. The keys themselves are filled in by _build_impedance_curves.
        self._pltG.addLegend()

        # susceptance spectrum B(f) under G(f), same x axis (linked), so the two
        # channels of the same sweep are read together. Replaced the admittance
        # locus B vs G and its Taubin circle overlay on 2026-09-16 (Marco): the
        # locus was not what the process publishes, and B(f) is where a defect
        # of the phase channel shows first -- the plateau at the fold, a wrong
        # sign flip -- while G, even in the phase, hides it. B is drawn as the
        # chain computes it, no baseline removed (D1 of the plan).
        self._pltSus = self.ui.pltSus.addPlot(row=0, col=0,
                                          title="Susceptance B (exact)",
                                          **{'font-size': '10pt'},
                                          axisItems={"bottom": self._xaxis_B})
        self._pltSus.setLabel('bottom', 'Frequency offset', units='Hz')
        self._pltSus.setLabel('left', 'B', units='mS')
        self._pltSus.setXLink(self._pltG)
        self._pltSus.setMenuEnabled(False)
        self._pltSus.scene().contextMenu = None
        self._pltSus.addLegend()

        # admittance locus B vs G under B(f), restored 2026-09-16 (Marco). The
        # points are the shipped G and B of the same sweep, one cloud per
        # overtone; the dashed circle over each is the published fit's own in
        # an experimental run and one fitted in the view (display only) in a
        # standard run -- same rule as the live fit window, one module
        # (admittanceCircle). Aspect locked: a circle has to look like one; the
        # range is set over measurement AND circle (LocusFramer), not
        # auto-ranged, or the circle gets cut.
        self._pltLocus = self.ui.pltLocus.addPlot(row=0, col=0,
                                          title="Admittance locus B vs G (exact)",
                                          **{'font-size': '10pt'})
        self._pltLocus.setLabel('bottom', 'G', units='mS')
        self._pltLocus.setLabel('left', 'B', units='mS')
        self._pltLocus.setAspectLocked(True)
        self._pltLocus.setMenuEnabled(False)
        self._pltLocus.scene().contextMenu = None
        self._pltLocus.addLegend(offset=(8, 8))
        self._pltLocus_framer = admittanceCircle.LocusFramer(self._pltLocus)

        self._plt0.setMenuEnabled(False)
        self._plt0.scene().contextMenu = None

        # ---------------------------------------------------------------------
        # FREQUENCY and DISSIPATION (x = elapsed time, X-linked)
        # ---------------------------------------------------------------------
        self._yaxis = NonScientificAxis(orientation='left')
        self._yaxis.enableAutoSIPrefix(False)
        self._xaxis = ElapsedTimeAxis(orientation='bottom')

        self._yaxisD = NonScientificAxis(orientation='left')
        self._yaxisD.enableAutoSIPrefix(False)
        self._xaxisD = ElapsedTimeAxis(orientation='bottom')

        self._plt2 = self.ui.pltB.addPlot(row=0, col=2, title= title2, **{'font-size':'12pt'}, axisItems={"bottom":self._xaxis, 'left':self._yaxis})


        # set x axis as h:m:s and disable SI prefix
        self._xaxis.enableAutoSIPrefix(False)
        self._plt2.setLabel('bottom', 'Time (hh:mm:ss)')
        self._plt2.setLabel('left', 'Resonance Frequency', units='Hz')
        self._legend_f = self._plt2.addLegend()
        self._plt2.setMenuEnabled(False)
        self._plt2.scene().contextMenu = None

        self._pltD = self.ui.pltD.addPlot(row=0, col=1, title= "Real-Time Plot: Dissipation", **{'font-size':'12pt'}, axisItems={"bottom":self._xaxisD})
        self._xaxisD.enableAutoSIPrefix(False)
        self._pltD.setLabel('bottom', 'Time (hh:mm:ss)')
        self._pltD.setLabel('left', 'Dissipation', units='')
        self._legend_D = self._pltD.addLegend()
        self._pltD.setMenuEnabled(False)
        self._pltD.scene().contextMenu = None

        # frequency and dissipation share the time axis
        self._pltD.setXLink(self._plt2)

        # MERGE F/D: a second ViewBox over the frequency panel's area, read by
        # its right axis. Below the frequency ViewBox in Z, so the mouse always
        # reaches the frequency ViewBox; _merge_follow_y carries every manual
        # zoom or pan of its Y axis over to this one, X is linked.
        self._mergeD_vb = pg.ViewBox()
        self._mergeD_vb.setZValue(-100)
        self._mergeD_vb.setMouseEnabled(x=False, y=False)
        self._plt2.scene().addItem(self._mergeD_vb)
        self._plt2.getAxis('right').linkToView(self._mergeD_vb)
        self._mergeD_vb.setXLink(self._plt2)
        self._plt2.vb.sigResized.connect(self._merge_geometry)
        self._plt2.vb.sigYRangeChanged.connect(self._merge_follow_y)
        self._mergeD_vb.setVisible(False)

        # ---------------------------------------------------------------------
        # TEMPERATURE (x = elapsed time)
        # ---------------------------------------------------------------------
        self._xaxisT = ElapsedTimeAxis(orientation='bottom')
        self._xaxisT.enableAutoSIPrefix(False)
        self._plt4 = self.ui.plt.addPlot(row=0, col=1, title= title3, axisItems={'bottom': self._xaxisT})
        self._plt4.getAxis('bottom').enableAutoSIPrefix(False)
        self._plt4.setLabel('bottom', 'Time (hh:mm:ss)')
        self._plt4.setLabel('left', 'Temperature', units='°C')
        self._plt4.setMenuEnabled(False)
        self._plt4.scene().contextMenu = None

        self._plt0.enableAutoRange(enable=True)
        self._plt2.enableAutoRange(enable=True)
        self._pltD.enableAutoRange(enable=True)
        self._plt4.enableAutoRange(enable=True)

        self._update_legend()

    def _configure_timers(self):
        """Create the plot timer; start() starts it and connects _update_plot."""
        self._timer_plot = QtCore.QTimer(self)

    # Serial connection (Connect / Disconnect), independent of the mode.
    # Two locks protect the port: a lock FILE per port (another openQCM
    # instance, Unix only -- Windows COM ports are exclusive by themselves) and
    # the persistent exclusive pyserial handle _serial_lock, held by the GUI
    # while idle and closed (reference kept) while an acquisition owns the port.
    def _setup_serial_connection_ui(self):
        """Initial connection state and the Connect / Refresh signals."""
        self._serial_connected = False
        self._connected_port = None
        self._lock_file = None

        # Connect / Refresh are created by the UI builder inside the
        # connection card (bottom row); here we only wire their signals.
        self.ui.pButton_Refresh.clicked.connect(self._refresh_ports)
        self.ui.pButton_Connect.clicked.connect(self._toggle_serial_connection)

        # Initial connection status
        self.ui.label_COM_status.setText("Disconnected")
        self._set_status("disconnected", "Standby")
        self._set_message("select a port and click Connect")

    def _refresh_ports(self):
        """Rescan the serial ports and repopulate the port combo (idle only)."""
        if self._serial_connected:
            return
        source = self._get_source()
        ports = self.worker.get_source_ports(source)
        self.ui.cBox_Port.clear()
        if ports is not None:
            self.ui.cBox_Port.addItems(ports)
        n = len(ports) if ports is not None else 0
        self.ui.label_COM_status.setText("Disconnected - {} port(s) found".format(n))
        self._set_status("disconnected", "Standby")
        self._set_message("ready to connect" if n else "no serial port found")
        print(TAG, "Serial ports refreshed: {} found".format(n))
        Log.i(TAG, "Serial ports refreshed: {} found".format(n))

    def _get_lock_file_path(self, port):
        """<tmp>/openqcm_locks/<port name made filesystem-safe>.lock"""
        safe_port_name = re.sub(r'[^A-Za-z0-9_.-]', '_', port)
        lock_dir = os.path.join(tempfile.gettempdir(), 'openqcm_locks')
        os.makedirs(lock_dir, exist_ok=True)
        return os.path.join(lock_dir, safe_port_name + '.lock')

    def _acquire_port_lock(self, port):
        """Take the per-port lock file (flock, non-blocking). False when
        another instance holds it. Windows: always True (COM ports are
        exclusive natively)."""
        if sys.platform == 'win32':
            return True
        import fcntl
        lock_path = self._get_lock_file_path(port)
        try:
            self._lock_file = open(lock_path, 'w')
            fcntl.flock(self._lock_file.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            self._lock_file.write(str(os.getpid()))
            self._lock_file.flush()
            return True
        except (IOError, OSError):
            if self._lock_file:
                self._lock_file.close()
                self._lock_file = None
            return False

    def _release_port_lock(self):
        """Release and close the per-port lock file."""
        if sys.platform == 'win32':
            return
        if self._lock_file:
            try:
                import fcntl
                fcntl.flock(self._lock_file.fileno(), fcntl.LOCK_UN)
                self._lock_file.close()
            except Exception as e:
                print(TAG, "Warning: error releasing port lock: {}".format(str(e)))
            self._lock_file = None

    def _toggle_serial_connection(self):
        """Connect button. Connect = lock file + exclusive handle, then the
        silent queries: firmware version, board number, PID alignment, TEC
        error register. Disconnect = _disconnect_serial()."""
        if not self._serial_connected:
            # ---- CONNECT ----
            port = self.ui.cBox_Port.currentText()
            if not port:
                PopUp.warning(self, Constants.app_title, "No serial port selected!")
                return
            # multi-instance lock file
            if not self._acquire_port_lock(port):
                self._set_status("err")
                self._set_message("port locked by another instance")
                PopUp.warning(self, Constants.app_title,
                              "Port [{}] is already in use by another openQCM instance!".format(port))
                return
            # Open the persistent, exclusive serial handle (held in Standby)
            try:
                self._open_serial_lock(port)
            except Exception as e:
                self._release_port_lock()
                self._serial_lock = None
                self._set_status("err")
                self._set_message("port busy or unavailable")
                PopUp.warning(self, Constants.app_title,
                              "Unable to open port [{}]:\n{}".format(port, str(e)))
                print(TAG, "Connection failed: {}".format(str(e)))
                return
            self._serial_connected = True
            self._connected_port = port
            self.ui.pButton_Connect.setText("Disconnect")
            self.ui.pButton_Connect.setProperty("connected", True)
            self.ui.pButton_Connect.style().unpolish(self.ui.pButton_Connect)
            self.ui.pButton_Connect.style().polish(self.ui.pButton_Connect)
            self.ui.cBox_Port.setEnabled(False)
            self.ui.pButton_Refresh.setEnabled(False)
            self.ui.pButton_Start.setEnabled(True)
            self.ui.pButton_Tswitch_ON.setEnabled(True)
            self._enable_device_queries()
            self.ui.label_COM_status.setText("Connected: {}".format(port))
            self.ui.label_COM_status.setToolTip("Connected: {}".format(port))
            self._set_status("standby", "Standby")
            self._set_message("connected to {} (exclusive)".format(port))
            print(TAG, "Connected to serial port {}".format(port))
            Log.i(TAG, "Connected to serial port {}".format(port))
            # firmware version check
            self.get_firmware_version(True)
            # and the board's own identification number, silently:
            # it is printed on nothing else, so the GUI is where it becomes
            # visible at all.
            self._query_serial_number(auto_mode=True)
            # and the TEC controller's PID, which is volatile: after a power
            # cycle it holds the factory values whatever the file says
            self._align_pid_with_controller()
            # and the error register, so the temperature card starts locked if
            # the controller is in error, released if it is not
            self._refresh_tec_error_lock_from_device()
        else:
            # ---- DISCONNECT ----
            self._disconnect_serial()

    def _disconnect_serial(self, message="disconnected"):
        """Drop the persistent handle and put the window back in Disconnected.

        ⚠️ Lifted out of _toggle_serial_connection because the button is no
        longer the only thing that can end a connection: a firmware update
        re-enumerates the board and forfeits the handle without anyone
        pressing anything. Eleven widgets have to move together, and a
        second copy of that list is how a window ends up claiming Connected
        over a port that no longer exists.

        `message` reaches the status bar, so the reason survives to the
        operator instead of a bare "disconnected".
        """
        if self._serial_lock is not None:
            try:
                self._serial_lock.close()
            except Exception:
                pass
            self._serial_lock = None
        self._release_port_lock()
        self._serial_connected = False
        self._connected_port = None
        self.ui.pButton_Connect.setText("Connect")
        self.ui.pButton_Connect.setProperty("connected", False)
        self.ui.pButton_Connect.style().unpolish(self.ui.pButton_Connect)
        self.ui.pButton_Connect.style().polish(self.ui.pButton_Connect)
        self.ui.cBox_Port.setEnabled(True)
        self.ui.pButton_Refresh.setEnabled(True)
        self.ui.pButton_Start.setEnabled(False)
        self.ui.pButton_Tswitch_ON.setEnabled(False)
        self._enable_device_queries()
        self.ui.label_COM_status.setText("Disconnected")
        self._show_board_serial(None)
        self._set_status("disconnected", "Standby")
        self._set_message(message)
        print(TAG, "Disconnected from serial port ({})".format(message))
        Log.i(TAG, "Disconnected from serial port ({})".format(message))

    def _open_serial_lock(self, port):
        """Open the persistent, exclusive serial handle the GUI holds while
        connected and idle (Standby)."""
        self._serial_lock = serial.Serial()
        self._serial_lock.port = port
        self._serial_lock.baudrate = Constants.serial_default_speed
        self._serial_lock.stopbits = serial.STOPBITS_ONE
        self._serial_lock.bytesize = serial.EIGHTBITS
        self._serial_lock.timeout = Constants.serial_read_timeout_s
        self._serial_lock.write_timeout = Constants.serial_write_timeout_s
        try:
            self._serial_lock.exclusive = True
        except Exception:
            pass
        self._serial_lock.open()

    def _reacquire_serial_lock(self):
        """Re-open the persistent handle after the acquisition process
        released the port. No-op if not connected or already open; goes to
        Disconnected if the port cannot be reopened."""
        if not self._serial_connected:
            return
        if self._serial_lock is not None and self._serial_lock.isOpen():
            return
        try:
            self._open_serial_lock(self._connected_port)
            # firmware 0.1.5c ends the sweep in progress on 'Q'.
            # On an older firmware the letter has no branch, so it is only sent
            # when the reported version is one that knows it.
            #
            # ⚠️ Measured at the bench 2026-09-01, and it does NOT shorten the
            # tail after a Stop: 7172 bytes drained with 'Q' and 7172 without,
            # the same to the byte. The reason is this method's position in the
            # sequence, not the firmware -- the parent regains the port only
            # after the child releases it, and the child releases it once the
            # board has finished sweeping, so the letter always arrives to an
            # idle board and those bytes are backlog already in the OS buffer.
            # The drain below is what actually recovers the port; 'Q' is kept
            # because it is the right primitive and costs one write, not
            # because it is doing anything here. A timely 'Q' would have to be
            # sent by the child, and could save at most the ~146 ms of readout
            # -- the 250 ms quiet window is unconditional -- which is why the
            # stop path has not been restructured around it.
            try:
                if _firmware_is_current(getattr(self, "_firmware_version", "")):
                    self._serial_lock.write(Constants.serial_stop_sweep)
                    print(TAG, "Stop-sweep sent to firmware {}".format(
                        self._firmware_version))
            except Exception as e:
                print(TAG, "Warning: stop-sweep command failed: {}".format(e))
        except Exception as e:
            print(TAG, "Warning: could not re-acquire serial port: {}".format(str(e)))
            Log.w(TAG, "Could not re-acquire serial port: {}".format(str(e)))
            # the handle is closed and cannot be reopened: the window must not
            # keep claiming Connected over it (2026-12-17)
            self._disconnect_serial("could not re-open the serial port")
        finally:
            # ⚠️ Here, not in stop(): stop() calls _enable_ui BEFORE
            # worker.stop() and a second before the port comes back, so the
            # menu state it computes is a second out of date. Every path that
            # regains the port ends here -- Stop, a peak detection finishing,
            # an acquisition ending by itself -- so this is the one place that
            # sees the true state.
            self._enable_device_queries()

    def _serial_write(self, payload):
        """Write a command on the persistent handle. False (and nothing sent)
        when not connected or while an acquisition owns the port."""
        if not self._serial_connected or self._serial_lock is None:
            print(TAG, "Serial write skipped: not connected")
            return False
        if self.worker.is_running():
            print(TAG, "Serial write skipped: acquisition running")
            return False
        try:
            self._serial_lock.write(payload)
            return True
        except Exception as e:
            print(TAG, "Serial write error: {}".format(str(e)))
            Log.e(TAG, "Serial write error: {}".format(str(e)))
            return False

    def _drain_serial(self, quiet_ms=None, timeout_s=None):
        """Read and discard until the board stops talking.

        Returns DRAIN_QUIET, DRAIN_BUSY or DRAIN_LINK_LOST.

        ⚠️ reset_input_buffer() is not enough on its own. It empties what has
        arrived, not what is still coming, and the board keeps streaming the
        rest of its sweep after the host has stopped listening -- so a question
        asked right after a Stop comes back answered with amplitude;phase data,
        which the firmware check then reports as a version to update. This waits
        for a real silence instead.
        """
        if self._serial_lock is None:
            return DRAIN_LINK_LOST
        quiet = (Constants.serial_quiet_ms if quiet_ms is None else quiet_ms) / 1000.0
        limit = (Constants.serial_quiet_timeout_s if timeout_s is None else timeout_s)
        started = time.time()
        last_byte = time.time()
        dropped = 0
        while True:
            try:
                n = self._serial_lock.inWaiting()
            except Exception as e:
                return self._drain_link_lost(e, started)
            if n:
                try:
                    dropped += len(self._serial_lock.read(n))
                except Exception as e:
                    return self._drain_link_lost(e, started)
                last_byte = time.time()
            elif time.time() - last_byte >= quiet:
                if dropped:
                    # ⚠️ The elapsed time is what says where those bytes came
                    # from, and the count alone cannot. Backlog already sitting
                    # in the OS buffer reads out in a few ms and then the quiet
                    # window runs out the clock; a board still sweeping trickles
                    # bytes in for as long as it takes. Same count, opposite
                    # meaning -- and only the second case is one 'Q' can shorten.
                    print(TAG, "Drained {} bytes in {:.0f} ms ({:.0f} ms of it "
                          "waiting for silence) before the port went quiet"
                          .format(dropped, (time.time() - started) * 1000,
                                  (time.time() - last_byte) * 1000))
                return DRAIN_QUIET
            if time.time() - started > limit:
                print(TAG, "Port still busy after {:.0f} s ({} bytes drained)"
                      .format(limit, dropped))
                Log.w(TAG, "Port still busy after {:.0f} s".format(limit))
                return DRAIN_BUSY
            sleep(0.02)

    def _drain_link_lost(self, error, started):
        """The handle raised mid-drain: the device is gone, not busy.

        ⚠️ The elapsed time is the observable, and it is printed for that
        reason alone. A board still sweeping keeps the drain alive for the
        full 6 s timeout; a re-enumerated one raises on the first
        inWaiting(), in about a millisecond. Without the number in the log
        the two failures read the same, which is how one got reported as
        the other for a whole firmware update.
        """
        print(TAG, "Serial link lost after {:.0f} ms: {}"
              .format((time.time() - started) * 1000, str(error)))
        Log.w(TAG, "Serial link lost: {}".format(str(error)))
        return DRAIN_LINK_LOST

    def _serial_query(self, payload, wait=0.4):
        """Drain the port, write a command on the persistent handle and
        return the reply text ("" on any failure). The drain outcome is kept
        in self._last_drain for _board_busy / _link_lost."""
        if not self._serial_connected or self._serial_lock is None:
            return ""
        # nothing sensible can be read while the board is still mid-sweep
        self._last_drain = self._drain_serial()
        try:
            self._serial_lock.reset_input_buffer()
            self._serial_lock.write(payload)
            sleep(wait)
            n = self._serial_lock.inWaiting()
            data = self._serial_lock.read(n).decode(Constants.app_encoding)
            sleep(wait)
            return data
        except Exception as e:
            print(TAG, "Serial query error: {}".format(str(e)))
            Log.e(TAG, "Serial query error: {}".format(str(e)))
            return ""

    def _configure_signals(self):
        """Connect the sidebar widgets to their slots."""
        self._setup_serial_connection_ui()

        # single Start/Stop toggle: pButton_Start drives both; Stop hidden
        self.ui.pButton_Start.setStyleSheet("")   # drop inline style so theme QSS (#pButton_Start) applies
        self.ui.pButton_Start.clicked.connect(self._toggle_start_stop)
        self.ui.pButton_Stop.hide()
        self.ui.pButton_Clear.clicked.connect(self.clear)
        self.ui.pButton_Autoscale.clicked.connect(self.autoscale)
        self.ui.pButton_NScale.toggled.connect(self._set_nscale)
        self.ui.pButton_MergeFD.toggled.connect(self._set_merge_fd)
        # the dissipation panel's quantity, which also decides whether
        # N-SCALE divides that panel at all
        self.ui.cBox_DissMode.currentIndexChanged.connect(self._set_diss_mode)
        # single Set/Clear Reference toggle (pButton_Reference_Not is hidden)
        self.ui.pButton_Reference.clicked.connect(self._toggle_reference)
        self.ui.pButton_Reference_Not.clicked.connect(self.reference_not)

        self.ui.cBox_Source.currentIndexChanged.connect(self._source_changed)
        self.ui.pButton_Temperature_Set.clicked.connect(self.temperatureSet)


        # single TEC ON/OFF toggle: pButton_Tswitch_ON is the toggle, the
        # separate OFF button is hidden
        self.ui.pButton_Tswitch_ON.clicked.connect(self._toggle_temperature_control)
        self.ui.pButton_Tswitch_OFF.hide()
        self._update_tec_toggle()
        # gated on the serial connection: disabled/grey until connected
        self.ui.pButton_Tswitch_ON.setEnabled(self._serial_connected)

        self.ui.pButton_TEC_Reset.clicked.connect(self._TEC_Reset_button)

        # overtone radios (multiscan display filter)
        self.ui.radioBtn_F0.clicked.connect(self._update_scan_selector)
        self.ui.radioBtn_F3.clicked.connect(self._update_scan_selector)
        self.ui.radioBtn_F5.clicked.connect(self._update_scan_selector)
        self.ui.radioBtn_F7.clicked.connect(self._update_scan_selector)
        self.ui.radioBtn_F9.clicked.connect(self._update_scan_selector)

    # -------------------------------------------------------------------------
    # Secondary windows. Each one has _open_* (single instance: raise if open),
    # _forget_* (connected to `destroyed`: WA_DeleteOnClose deletes the C++
    # object, so the Python reference must go with it) and _close_* (called
    # from closeEvent; the dialog may already be gone -> RuntimeError ignored).
    # -------------------------------------------------------------------------
    def current_single_overtone(self):
        """Single-frequency mode: index of the overtone being interrogated
        (0 = fundamental, the slot the acquisition fills); None in multiscan.
        Same mapping as the F1..F9 chips: cBox_Speed lists the overtones
        highest first."""
        if self._get_source() != SourceType.serial:
            return None
        count = self.ui.cBox_Speed.count()
        if not count:
            return None
        return count - 1 - self.ui.cBox_Speed.currentIndex()

    def _open_raw_data_view(self):
        """Tools > Raw Data View: live amplitude/phase of the acquisition
        buffers, read in memory, never from a file."""
        from openQCM.ui.rawDataView import RawDataViewDialog

        # already open: raise it instead of stacking a second timer on the same
        # buffers
        if self._raw_data_view is not None:
            self._raw_data_view.raise_()
            self._raw_data_view.activateWindow()
            return

        dialog = RawDataViewDialog(self, theme_name=self._theme, parent=self)
        # WA_DeleteOnClose means the C++ object is gone after the close; drop our
        # reference with it, or closeEvent below would touch a dead object
        dialog.destroyed.connect(self._forget_raw_data_view)
        self._raw_data_view = dialog
        dialog.show()

    def _forget_raw_data_view(self, *_args):
        self._raw_data_view = None

    # Impedance Data View: the live G and B spectra, read from the same
    # acquisition buffers the impedance panel draws. Same pull model and same
    # single-instance handling as Raw Data View above; ⚠️ unlike that one it
    # computes nothing, so it cannot disagree with the instrument.
    def _open_impedance_data_view(self):
        from openQCM.ui.impedanceDataView import ImpedanceDataViewDialog

        if self._impedance_data_view is not None:
            self._impedance_data_view.raise_()
            self._impedance_data_view.activateWindow()
            return

        dialog = ImpedanceDataViewDialog(self, theme_name=self._theme,
                                         parent=self)
        # WA_DeleteOnClose means the C++ object is gone after the close; drop
        # our reference with it, or we would touch a dead object
        dialog.destroyed.connect(self._forget_impedance_data_view)
        self._impedance_data_view = dialog
        dialog.show()

    def _forget_impedance_data_view(self, *_args):
        self._impedance_data_view = None

    # Peak Data View: a snapshot of the last Peak Detection, read from the
    # calibration files. Not a live view -- Peak Detection runs once and writes
    # them -- so it is loaded on open and never polled.
    def _open_peak_data_view(self):
        from openQCM.ui.peakDataView import (PeakDataViewDialog,
                                             latest_calibration_path)

        if self._peak_data_view is not None:
            self._peak_data_view.raise_()
            self._peak_data_view.activateWindow()
            return

        calibration = latest_calibration_path()
        peaks = Constants.cvs_peakfrequencies_path
        if calibration is None or not os.path.exists(peaks):
            PopUp.warning(self, "Peak Data View",
                          "No calibration data found.\n"
                          "Run Peak Detection first.")
            return

        dialog = PeakDataViewDialog(theme_name=self._theme, parent=self)
        if not dialog.load(calibration, peaks):
            # the dialog says what went wrong in its own label; a window showing
            # only an error message is worse than none
            PopUp.warning(self, "Peak Data View", dialog.info.text())
            dialog.deleteLater()
            return
        dialog.destroyed.connect(self._forget_peak_data_view)
        self._peak_data_view = dialog
        dialog.show()

    def _forget_peak_data_view(self, *_args):
        self._peak_data_view = None

    # File > Open Log...: pick a datalog and plot it. Unlike the other views this
    # one is NOT a singleton -- comparing two runs side by side is the reason to
    # open a log at all -- so every invocation makes a new window and the list
    # only exists to close them with the application.
    def _open_datalog_view(self):
        # This module imports QtCore and QtGui only, never QtWidgets: the widgets
        # are reachable as QtGui.* solely because pyqtgraph's Qt.py copies them
        # there for Qt4 compatibility. Import the dialog explicitly rather than
        # leaning on that side effect -- which is what Q-1 does at the same spot.
        try:
            from PyQt5.QtWidgets import QFileDialog
        except ImportError:                       # pragma: no cover
            from PySide2.QtWidgets import QFileDialog
        from openQCM.ui.dataLogView import DataLogViewDialog

        path, _filter = QFileDialog.getOpenFileName(
            self, "Open datalog", Constants.csv_export_path,
            "openQCM datalog (*.csv);;All files (*)")
        if not path:
            return

        dialog = DataLogViewDialog(theme_name=self._theme, parent=self)
        if not dialog.load(path):
            PopUp.warning(self, "Open Log", dialog.info.text())
            dialog.deleteLater()
            return
        dialog.destroyed.connect(
            lambda *_a, d=dialog: self._forget_datalog_view(d))
        self._datalog_views.append(dialog)
        dialog.show()

    def _forget_datalog_view(self, dialog):
        self._datalog_views = [d for d in self._datalog_views if d is not dialog]

    def _close_datalog_views(self):
        views, self._datalog_views = self._datalog_views, []
        for dialog in views:
            try:
                dialog.close()
            except RuntimeError:
                pass

    def _close_peak_data_view(self):
        dialog = self._peak_data_view
        self._peak_data_view = None
        if dialog is None:
            return
        try:
            dialog.close()
        except RuntimeError:
            pass

    # ------------------------------------------------------------------
    # Tools > PID Control: the TEC controller's loop parameters
    # ------------------------------------------------------------------
    # Two paths to the controller, and a number that tells them apart.
    # Standby: the GUI holds the port, sends C/P/I/D itself and then asks the
    # controller C? P? I? D? -- the four values it reports are shown in the
    # window, so "set" means "read back", not "written". Acquisition running:
    # the child process owns the port; the values go into config.txt, which
    # `_Temperature_PID_control` re-reads at every sweep and forwards, and
    # each parameter it actually sends is printed by the process. Nothing here
    # touches the temperature set-point or the two flags in that file: the old
    # PID Set raised the flag that re-sends the temperature, for no reason.
    def _open_pid_control(self):
        from openQCM.ui.pidControlDialog import PIDControlDialog

        if self._pid_control is not None:
            self._pid_control.raise_()
            self._pid_control.activateWindow()
            return

        dialog = PIDControlDialog(self._read_pid_config(),
                                  theme_name=self._theme, parent=self)
        dialog.apply_requested.connect(self._apply_pid)
        dialog.read_requested.connect(self._read_pid)
        dialog.destroyed.connect(self._forget_pid_control)
        self._pid_control = dialog
        self._sync_pid_control()
        dialog.show()

    def _forget_pid_control(self, *_args):
        self._pid_control = None

    def _close_pid_control(self):
        dialog = self._pid_control
        self._pid_control = None
        if dialog is None:
            return
        try:
            dialog.close()
        except RuntimeError:
            pass

    def _sync_pid_control(self):
        """Values from config.txt, Set PID enabled iff a board is connected."""
        dialog = getattr(self, "_pid_control", None)
        if dialog is None:
            return
        try:
            dialog.set_values(*self._read_pid_config())
            dialog.set_device_state(self._serial_connected,
                                    self.worker is not None and self.worker.is_running())
        except RuntimeError:
            self._pid_control = None

    def _read_pid_config(self):
        """(C, P, I, D) as config.txt holds them; the defaults if it cannot be read."""
        try:
            param = loadtxt(Constants.manual_frequencies_path)
            return tuple(int(param[k]) for k in (1, 2, 3, 4))
        except Exception as e:
            print(TAG, "config.txt unreadable, showing the PID defaults: {}".format(e))
            return (Constants.cycling_time_default, Constants.P_share_default,
                    Constants.I_share_default, Constants.D_share_default)

    def _write_pid_config(self, cycling, p_share, i_share, d_share):
        """Rows 1-4 of config.txt; the set-point and the two flags stay as they are."""
        _path = Constants.manual_frequencies_path
        param = loadtxt(_path)
        np.savetxt(_path, np.row_stack([param[0], cycling, p_share, i_share,
                                        d_share, param[5], param[6]]), fmt='%d')

    # -- shared by Set PID and the connect-time alignment -----------------
    @staticmethod
    def _pid_text(values):
        """(C, P, I, D) -> 'C50 P500 I50 D300'; None prints as '?'."""
        return " ".join("{}{}".format(k, "?" if v is None else int(v))
                        for k, v in zip("CPID", values))

    def _query_pid(self):
        """Ask the controller C? P? I? D?; a value it did not answer is None.

        Returns None as a whole when the board is still streaming sweep data,
        because then nothing it says is an answer to these questions.
        """
        reported = []
        for key in "CPID":
            reply = _first_reply_line(self._serial_query(
                "{}?\n".format(key).encode(), wait=0.2))
            if self._board_busy(reply):
                return None
            try:
                reported.append(int(reply))
            except ValueError:
                reported.append(None)
        return tuple(reported)

    def _send_pid(self, values):
        """Write C/P/I/D on the idle port; the first failed write ends it."""
        for key, value in zip("CPID", values):
            sleep(0.1)
            if not self._serial_write("{}{}\n".format(key, int(value)).encode()):
                return False
        return True

    def _pid_dialog_status(self, text):
        dialog = self._pid_control
        if dialog is not None:
            try:
                dialog.show_status(text)
            except RuntimeError:
                pass

    def _apply_pid(self, cycling, p_share, i_share, d_share):
        """Set PID: write config.txt, then send and read back (Standby) or
        leave it to the acquisition process (running)."""
        wanted = (int(cycling), int(p_share), int(i_share), int(d_share))
        sent = self._pid_text(wanted)

        def status(text):
            print(TAG, "PID Control: {}".format(text))
            Log.i(TAG, "PID Control: {}".format(text))
            self._pid_dialog_status(text)

        try:
            self._write_pid_config(*wanted)
        except Exception as e:
            status("could not write config.txt ({}); nothing sent.".format(e))
            return

        if self.worker is not None and self.worker.is_running():
            status("{} saved. The acquisition owns the port: it sends every "
                   "changed parameter at its next sweep, and prints each one "
                   "in the console as 'PID sent to the controller'.".format(sent))
            return

        if not self._can_query_device():
            status("{} saved to config.txt only: the port is not available, "
                   "nothing was sent.".format(sent))
            return

        if not self._send_pid(wanted):
            status("{}: a write failed, see the console.".format(sent))
            return

        # read back: the observable that separates "written" from "accepted"
        reported = self._query_pid()
        if reported is None:
            status("Sent {}. The board is still sending measurement data, the "
                   "read-back was skipped.".format(sent))
            return
        shown = self._pid_text(reported)
        wrong = [k for k, w, r in zip("CPID", wanted, reported) if r != w]
        if not wrong:
            status("Sent {}. Controller reports {}: all four match.".format(sent, shown))
        elif all(r is None for r in reported):
            status("Sent {}. The controller did not answer the read-back "
                   "({}): is the TEC controller powered?".format(sent, shown))
        else:
            status("Sent {}. Controller reports {}: MISMATCH on {}.".format(
                sent, shown, ", ".join(wrong)))

    def _read_pid(self):
        """Read PID: show what the controller holds. Nothing is written.

        Standby: the GUI asks the port itself. Acquisition running: the child
        owns the port, so the request is raised on the parser and the process
        answers between two sweeps; the answer comes back through the worker
        and lands in _update_plot, which calls _show_pid_reported.
        """
        if self.worker is not None and self.worker.is_running():
            if self.worker.request_pid_read():
                self._pid_status("asked; the acquisition reads the controller at "
                                 "the end of the current sweep.")
            else:
                self._pid_status("cannot ask: the acquisition is not ready yet.")
            return
        if not self._can_query_device():
            self._pid_status("cannot read now: the port is not available to the GUI.")
            return
        reported = self._query_pid()
        if reported is None:
            self._pid_status("the board is still sending measurement data; try "
                             "again in a moment.")
            return
        self._show_pid_reported(reported, "read now")

    def _pid_status(self, text):
        """A PID Control message: console, log file and the dialog."""
        print(TAG, "PID Control: {}".format(text))
        Log.i(TAG, "PID Control: {}".format(text))
        self._pid_dialog_status(text)

    def _show_pid_reported(self, reported, via):
        """Put a controller answer in the window and say how it compares to the file."""
        if any(v is None for v in reported):
            self._pid_status("the controller did not answer ({}, {}). Is the TEC "
                             "controller powered?".format(self._pid_text(reported), via))
            return
        dialog = self._pid_control
        if dialog is not None:
            try:
                dialog.set_values(*reported)
            except RuntimeError:
                pass
        in_file = tuple(self._read_pid_config())
        if tuple(reported) == in_file:
            self._pid_status("Controller reports {} ({}): same as config.txt.".format(
                self._pid_text(reported), via))
        else:
            self._pid_status("Controller reports {} ({}), config.txt has {}. Shown, "
                             "not saved: Set PID makes these the file's values.".format(
                                 self._pid_text(reported), via, self._pid_text(in_file)))

    def _align_pid_with_controller(self):
        """On connect: make the controller hold what config.txt holds.

        The MTD415T is volatile -- after a power cycle it has its factory
        values whatever anyone set before -- so the file is the memory and the
        alignment goes software -> machine, the same direction START has
        always taken at its first sweep. What the controller had, what it was
        set to and what it reads back afterwards all go to the log: one line,
        with the numbers, is how this stays verifiable.
        """
        if not self._can_query_device():
            return

        def report(text):
            print(TAG, "PID on connect: {}".format(text))
            Log.i(TAG, "PID on connect: {}".format(text))
            self._pid_dialog_status(text)

        wanted = tuple(self._read_pid_config())
        had = self._query_pid()
        if self._link_lost():
            report("link lost while asking the controller; nothing sent.")
            return
        if had is None:
            report("the board is still sending measurement data; nothing sent.")
            return
        if all(v is None for v in had):
            report("the TEC controller did not answer ({}); nothing sent. Is it "
                   "powered?".format(self._pid_text(had)))
            return
        if had == wanted:
            report("aligned, controller reports {}.".format(self._pid_text(had)))
            return

        if not self._send_pid(wanted):
            report("controller had {}, write of {} failed, see the console.".format(
                self._pid_text(had), self._pid_text(wanted)))
            return
        back = self._query_pid()
        if back is None or all(v is None for v in back):
            report("controller had {}, set to {}, read back: no answer.".format(
                self._pid_text(had), self._pid_text(wanted)))
        elif back == wanted:
            report("controller had {}, set to {}, read back: match.".format(
                self._pid_text(had), self._pid_text(wanted)))
        else:
            report("controller had {}, set to {}, read back {}: MISMATCH.".format(
                self._pid_text(had), self._pid_text(wanted), self._pid_text(back)))

    def _close_raw_data_view(self):
        """Called from the main closeEvent; the dialog may already be gone."""
        dialog = self._raw_data_view
        self._raw_data_view = None
        if dialog is None:
            return
        try:
            dialog.close()
        except RuntimeError:
            # the underlying C++ object was already deleted
            pass

    def _close_impedance_data_view(self):
        """Called from the main closeEvent; the dialog may already be gone."""
        dialog = self._impedance_data_view
        self._impedance_data_view = None
        if dialog is None:
            return
        try:
            dialog.close()
        except RuntimeError:
            # the underlying C++ object was already deleted
            pass

    def _raw_data_plot(self):
        """Tools > Raw Data (development only): plot the sweep dump files.
        Errors are printed, never raised, so the GUI cannot freeze here."""
        # Development viewer, reading sweep_data/*.txt. Imported here, not at
        # module level, so that a production tree without that dump (and the
        # package that plots it) still starts; the menu entry that reaches
        # this method is hidden unless the sweep dump is enabled.
        from openQCM.sweep_data import plot_sweep_spline

        if  (self._get_source() == SourceType.multiscan):
            try:
                plot_sweep_spline.script()
            except Exception as e:
                print ("Warning: unable to plot raw data in multiscn mode.")
                print(f"error occurred: {e}")

        elif (self._get_source() == SourceType.serial):
            try:
                overtone_nn = self._overtones_number_all - self.ui.cBox_Speed.currentIndex() - 1
                plot_sweep_spline.script_single(overtone_nn)
            except Exception as e:
                print ("Warning: unable to plot raw data in single mode ")
                print(f"error occurred: {e}")

    def _impedance_fit_plot(self):
        """Show the live BVD-circle / Lorentzian fit window.

        Built on first use rather than at start-up, and rebuilt if the number of
        overtones changed: the Worker is recreated when an acquisition starts, so
        the count is not known when the main window is constructed. The current
        worker is re-attached on every activation for the same reason.
        """
        try:
            n = self._overtones_number_all or len(Constants.overtone_dummy)
            # rebuilt on a theme switch as well: the palette is read when the
            # plots are built, so a window kept from before the switch would
            # stay on the old background while every other panel moved
            if self._window_fit is not None and (
                    self._window_fit.overtones != n
                    or self._window_fit.theme != self._theme):
                self._window_fit.close()
                self._window_fit = None
            if ImpedanceFitWindow is None:
                print("Warning: the impedance fit window failed to import; "
                      "see the message at start-up")
                return
            if self._window_fit is None:
                self._window_fit = ImpedanceFitWindow(
                    self.worker, n, theme_name=self._theme, parent=self)
            self._window_fit.worker = self.worker
            self._window_fit.show()
            self._window_fit.raise_()
            self._window_fit.activateWindow()
        except Exception as e:
            print("Warning: unable to open the impedance fit window")
            print(f"error occurred: {e}")

    def _update_impedance_panel(self, peaks_mag, only=None):
        """Refresh the two right-panel views from the exact G/B spectra.

        Top: conductance G(f); bottom: susceptance B(f); both against the offset
        from the detected peak so every overtone shares one axis, one curve per
        overtone in the frequency/dissipation colours, honouring the scan
        selector. Nothing is computed here: the arrays are the ones the process
        shipped, the same it read the published frequency and half-bandwidth
        from. Wrapped in try/except -- a view must never take down the
        acquisition loop.

        only: single mode (2026-12-17) -- the one overtone the run measures,
        shown regardless of the multiscan selector, which is hidden there.
        """
        if self._pltG is None or self._pltSus is None or self._pltLocus is None:
            return
        try:
            reframe = False
            for idx in range(self._overtones_number_all):
                if self._pltG_multiline[idx] is None:
                    continue
                selected = (idx == only) if only is not None else bool(self.scan_selector[idx])

                # Nothing to do unless this overtone produced a new spectrum.
                # _update_plot runs every plot_update_ms (50 ms) while a sweep
                # takes seconds, so without this the panel redid the decimation
                # and the setData calls about twenty times for every single new
                # measurement. The selector state is part of the key so toggling
                # an overtone still repaints immediately.
                try:
                    seq = (self.worker.get_GB_seq(idx), selected)
                except Exception:
                    seq = None
                if seq is not None and seq == self._impedance_panel_seq[idx]:
                    continue
                self._impedance_panel_seq[idx] = seq

                g_axis = self.worker.get_G_exact_buffer(idx)
                b_axis = self.worker.get_B_exact_buffer(idx)
                f_axis = self.worker.get_F_G_values_buffer(idx)

                ok = (selected
                      and isinstance(g_axis, (list, np.ndarray))
                      and isinstance(b_axis, (list, np.ndarray))
                      and isinstance(f_axis, (list, np.ndarray))
                      and len(g_axis) > 1 and len(f_axis) == len(g_axis)
                      and len(b_axis) == len(g_axis))

                if not ok:
                    self._pltG_multiline[idx].setData(x = self._numpy_nan_sweep,
                                                      y = self._numpy_nan_sweep)
                    self._pltSus_multiline[idx].setData(x = self._numpy_nan_sweep,
                                                      y = self._numpy_nan_sweep)
                    # empty, not NaN: a scatter of NaN makes pyqtgraph warn on
                    # every bounds query
                    self._pltLocus_multiline[idx].setData(x = self._numpy_empty,
                                                          y = self._numpy_empty)
                    self._pltLocus_circle[idx].setData(x = self._numpy_empty,
                                                       y = self._numpy_empty)
                    if self._pltLocus_bounds[idx] is not None:
                        self._pltLocus_bounds[idx] = None
                        reframe = True
                    continue

                # already numpy, converted once by the worker on arrival
                f_np = f_axis - peaks_mag[idx]

                # Adaptive decimation. The producer already clips the spectrum
                # to a few Gamma around resonance, so the arrays are short in
                # air and shorter still in a liquid; a fixed stride would leave
                # too few points. Target ~250 samples per curve.
                step = max(1, len(g_axis) // 250)
                self._pltG_multiline[idx].setData(x = f_np[::step], y = g_axis[::step])
                self._pltSus_multiline[idx].setData(x = f_np[::step], y = b_axis[::step])

                # the locus of the same sweep, and its circle: the published fit's
                # own or one fitted in the view, per admittanceCircle. The fit dict
                # is what the process shipped.
                # ⚠️ The circle is anchored on the PUBLISHED f_res (get_fr_G_buffer),
                # not on peaks_mag: peaks_mag is the calibration centre of the
                # sweep, the origin of the x axis above, and in the 2026-09-16
                # bench run it sat ~900 Hz from the resonance. Centring the ±Γ
                # core there took the tail of the locus and fitted a circle twice
                # the size of the fit window's for the same sweep (Marco's
                # screenshot). Same anchor as the fit window now: same circle.
                self._pltLocus_multiline[idx].setData(x = g_axis[::step], y = b_axis[::step])
                try:
                    fit = self.worker.get_fit_G_buffer(idx)
                except Exception:
                    fit = None
                try:
                    f_pub = float(self.worker.get_fr_G_buffer(idx))
                except Exception:
                    f_pub = float("nan")
                if not np.isfinite(f_pub):
                    f_pub = float(f_axis[int(np.argmax(g_axis))])
                c = admittanceCircle.circle_for(fit, f_axis, g_axis, b_axis, f_pub)
                if c is None:
                    self._pltLocus_circle[idx].setData(x = self._numpy_empty,
                                                       y = self._numpy_empty)
                    bounds = admittanceCircle.union_bounds((g_axis, b_axis))
                else:
                    self._pltLocus_circle[idx].setData(x = c["x"], y = c["y"])
                    bounds = admittanceCircle.union_bounds((g_axis, b_axis), (c["x"], c["y"]))
                self._pltLocus_bounds[idx] = bounds
                reframe = True

            # one frame over every overtone shown, points and circles together
            if reframe and self._pltLocus_framer is not None:
                shown = [b for b in self._pltLocus_bounds if b is not None]
                if shown:
                    self._pltLocus_framer.frame(min(b[0] for b in shown),
                                                max(b[1] for b in shown),
                                                min(b[2] for b in shown),
                                                max(b[3] for b in shown))
        except Exception as e:
            print("Warning: unable to update the impedance panel")
            print(f"error occurred: {e}")

    def _update_sample_size(self):
        """Reset the worker buffers. Not connected to any widget any more
        (the sample-size spin box was removed); kept as an API entry point."""
        if self.worker is not None:
            self.worker.reset_buffers(Constants.argument_default_samples)

    def _update_plot(self):
        """Plot-timer tick (every Constants.plot_update_ms): the heart of the GUI.

        1. Drain every worker queue into the worker's ring buffers (the
           datalog row is written by the worker inside consume_queue5).
        2. Detect an acquisition process that died on its own.
        3. Per mode (Single / Peak Detection / Multiscan): status bar,
           progress bar during warm-up (Constants.environment sweeps), TEC
           state, and in Peak Detection the end-of-procedure teardown.
        4. Skip the redraw when neither the data revision nor the view state
           changed (only re-assert the Y ranges); otherwise redraw the curves,
           with or without the reference subtracted.
        """
        # every queue, in the worker's order (F and D before the temperature
        # message that writes the datalog row)
        self.worker.consume_all()
        # a Read PID the acquisition process was asked to make
        reported = self.worker.pop_pid_reported()
        if reported is not None:
            self._show_pid_reported(reported, "read by the acquisition between sweeps")
        # single mode ships the exact G/B spectra too since 2026-12-17, for its
        # one overtone; the
        # multiscan branches below refresh the panel themselves
        if (self._get_source() == SourceType.serial
                and getattr(self, "_single_overtone", None) is not None):
            self._update_impedance_panel(self._single_peaks, only=self._single_overtone)

        # The run's process ended on its own -- the board was unplugged, or the
        # process died. Checked after the drains, so its last rows and its last
        # System Log line are in. Without this the window stayed in "running"
        # for ever, and the next press of the Start/Stop button STARTED a new
        # run instead of stopping this one (2026-12-17).
        if self._acquisition_watch and not self.worker.is_running():
            self._on_acquisition_ended()
            return

        # ⚠️ Two different quantities under two different labels, and they used
        # to be one. get_time_elapsed() is the sampling INTERVAL -- seconds
        # between datalog writes -- which is exactly what the status bar's "S:"
        # means, and never what the sidebar's "Time elapsed" promised. The
        # sidebar now reads the run's own clock.
        sampling_value = float("{0:.1f}".format(self.worker.get_time_elapsed()))
        elapsed_value = float("{0:.1f}".format(self.worker.get_run_elapsed()))
        self.ui.time_indicator.setText(str(elapsed_value))
        # bottom-bar sampling-interval mirror
        self.ui.statusSampValue.setText("S: {} s".format(sampling_value))

        # SINGLE: status and warm-up progress
        # --------------------------------------------------------------------
        if  self._get_source() == SourceType.serial:
            vector1 = self.worker.get_d1_buffer()
            vector2 = self.worker.get_d2_buffer()

            self._ser_error1, self._ser_error2, self._ser_control, _, self._overtone_number = self.worker.get_ser_error()

            self._TEC_status = self.worker.get_TEC_status()
            self._update_TEC_status(self._TEC_status)
            self._update_tec_error_lock(self.worker.get_TEC_error_register())

            if vector1.any:
               # warm-up progress
               if self._ser_control<=Constants.environment:
                   self._completed = self._ser_control * 100 / Constants.environment

               # the axis origin is the first DISPLAYED datum, in
               # epoch microseconds -- the unit the axes plot in.
               #
               # ⚠️ This replaces np.nanmin(t1_buffer), which was the oldest
               # timestamp in the buffer and therefore sweep 0. Serial.elaborate
               # pushes a timestamp on EVERY sweep but a NaN value until
               # `_k >= environment`, so the oldest timestamp belongs to a
               # sample that is never drawn, and the first point that IS drawn
               # landed at `environment x sweep_period` on the axis: measured at
               # 4-6 s with environment = 3, and 15-20 s with 10.
               #
               # ⚠️ nanmin was a deliberate choice, recorded in HANDOFF S3, on
               # the reading that zero means "acquisition started". It is
               # reversed on purpose: zero now means "first measurement shown",
               # which is what multiscan has always done a few hundred lines
               # below -- it takes buffer[0], the newest sample, at exactly the
               # moment the warm-up ends. The two modes agreed on the wording
               # and disagreed on the instant.
               #
               # Retried every tick until a datum exists, rather than fired once
               # on `_ser_control == environment`: the counter and the data
               # arrive on different queues, so the tick that sees the counter
               # need not be the tick that sees the sample.
               if self.start_time is None:
                   origin = self._first_valid_timestamp(
                       vector1, self.worker.get_t1_buffer())
                   if origin is not None:
                       self.start_time = origin
                       self._xaxis.set_start_time(origin)
                       self._xaxisD.set_start_time(origin)
                       self._xaxisT.set_start_time(origin)

               if str(vector1[0])=='nan' and not self._ser_error1 and not self._ser_error2:
                  labelstatus = 'Processing'
                  self.ui.statusIndicator.setStyleSheet(self._status_dot("warn"))

                  labelbar = 'processing early data...'

               elif (str(vector1[0])=='nan' and (self._ser_error1 or self._ser_error2)):
                      if self._ser_error1 and self._ser_error2:
                        labelstatus = 'Warning'
                        labelbar = 'Warning: -3dB frequencies not found'
                        self.ui.statusIndicator.setStyleSheet(self._status_dot("err"))

                      elif self._ser_error1:
                        labelstatus = 'Warning'
                        labelbar = 'Warning: lower -3dB frequency not found'
                      elif self._ser_error2:
                        labelstatus = 'Warning'
                        labelbar = 'Warning: upper -3dB frequency not found'
                        self.ui.statusIndicator.setStyleSheet(self._status_dot("err"))
               else:
                  if not self._ser_error1 and not self._ser_error2:
                      labelstatus = 'Monitoring'
                      labelbar = 'Monitoring!'
                      self.ui.statusIndicator.setStyleSheet(self._status_dot("ok"))

                  else:
                      if self._ser_error1 and self._ser_error2:
                        labelstatus = 'Warning'
                        labelbar = 'Warning: -3dB frequencies not found'
                        self.ui.statusIndicator.setStyleSheet(self._status_dot("err"))

                      elif self._ser_error1:
                        labelstatus = 'Warning'
                        labelbar = 'Warning: lower -3dB frequency not found'
                        self.ui.statusIndicator.setStyleSheet(self._status_dot("err"))

                      elif self._ser_error2:
                        labelstatus = 'Warning'
                        labelbar = 'Warning: upper -3dB frequency not found'
                        self.ui.statusIndicator.setStyleSheet(self._status_dot("err"))

               self.ui.infostatus.setText(labelstatus)
               self.ui.infobar.setText(labelbar)
               self.ui.progressBar.setValue(self._completed)

            # current sweep range for the amplitude x axis; on a read error the
            # previous one is kept
            try:
                self._readFREQ = self.worker.get_frequency_range()
            except Exception:
                pass

        # PEAK DETECTION: progress, outcome, and the end of the procedure
        # ---------------------------------------------------------------------
        elif self._get_source() == SourceType.calibration:
            # flag for terminating calibration
            stop_flag = 0

            # user cancellation (ported from openQCM Q-1 v3.0): if the
            # user pressed Stop mid-sweep, CalibrationProcess emitted the -1
            # sentinel and the worker latched it -- tear down cleanly, once.
            # The Stop button is intentionally left ENABLED during peak detection
            # (it used to be disabled here) so the procedure can be cancelled.
            if self.worker.is_calibration_cancelled():
                if self._timer_plot.isActive():   # guard: run the teardown once
                    self.stop()
                return

            # In this mode the buffers carry flags, not data:
            # vector2[0] = 1 signal acquisition error, vector3[0] = 1 peak not
            # found; both 0 = success.
            vector1 = self.worker.get_value1_buffer()
            vector2 = self.worker.get_t3_buffer()
            vector3 = self.worker.get_d3_buffer().round(decimals = 1)

            labelstatus = 'Peak Detection Processing'
            labelbar = 'please wait...'

            self.ui.statusIndicator.setStyleSheet(self._status_dot("warn"))

            # error1 = 1: a section could not be read; _ser_control = sections done
            error1, error2, self._ser_control, _, self._overtone_number = self.worker.get_ser_error()

            self._TEC_status = self.worker.get_TEC_status()
            self._update_TEC_status(self._TEC_status)
            self._update_tec_error_lock(self.worker.get_TEC_error_register())

            # progress: _ser_control counts the calibration sections done
            if self._ser_control < (Constants.calib_sections):
                      self._completed = (self._ser_control/(Constants.calib_sections))*100

            # CHECK THE STATUS ERROR
            # -----------------------------------------------------------------
            # EXCEPTION: Calibration buffer empty
            if error1 == 1 and vector3[0] == 1:
              labelstatus = 'Calibration Warning'
              self.ui.statusIndicator.setStyleSheet(self._status_dot("err"))
              labelbar = 'empty buffer - reconnect the device and retry'
              stop_flag = 1

            # EXCEPTION: Calibration buffer empty and ValueError from the serial port
            elif error1 == 1 and vector2[0] == 1:
              labelstatus = 'Calibration Warning'
              self.ui.statusIndicator.setStyleSheet(self._status_dot("err"))
              labelbar = 'empty buffer / value error - reconnect the device and retry'
              stop_flag=1

            # NOT EXCEPTION: Calibration buffer not empty
            elif error1 == 0:

              labelstatus = 'Peak Detection Processing'
              labelbar = 'please wait...'

              # CALIBRATION SUCCESS
              # ---------------------------------------------------------------
              if vector2[0] == 0 and vector3[0] == 0:
                 labelstatus = 'Calibration Success'
                 self.ui.statusIndicator.setStyleSheet(self._status_dot("ok"))
                 labelbar = 'peak detection completed - ready for baseline correction'

                 stop_flag = 1

              elif vector2[0] == 1 or vector3[0] == 1:
                 labelstatus = 'Calibration Warning'
                 self.ui.statusIndicator.setStyleSheet(self._status_dot("err"))

                 if vector2[0]== 1:
                   labelbar = 'signal acquisition error - retry'
                   stop_flag=1
                 elif vector3[0]== 1:

                   PopUp.warning_not_blocking(self, "Peak Detection", "WARNING: unable to identify fundamental peak. Please, repeat the calibration")

                   labelbar = 'peak not found - retry'
                   stop_flag=1

            self.ui.infostatus.setText(labelstatus)
            self.ui.infobar.setText(labelbar)

            self.ui.progressBar.setValue(self._completed + 10)

            # end of the procedure: result pop-up, then the same teardown as
            # stop() minus the TEC/config handling
            if stop_flag == 1:
               sleep(1.0)
               if vector2[0]== 0 and vector3[0]== 0:
                   data  = loadtxt(Constants.cvs_peakfrequencies_path)
                   peaks_mag = data[:,0]
                   # NaN slots are overtones the detection discarded (2026-12-17)
                   _kept = [i for i in range(len(peaks_mag)) if np.isfinite(peaks_mag[i])]
                   _discarded = [Constants.name_legend[i] if i < len(Constants.name_legend)
                                 else "slot {}".format(i)
                                 for i in range(len(peaks_mag)) if i not in _kept]
                   # nominal crystal from the fundamental (5 or 10 MHz only;
                   # any other value leaves `label` undefined -> NameError)
                   if ((peaks_mag[0]>4e+06 and peaks_mag[0]<6e+06)):
                       label = "5 MHz"
                   elif ((peaks_mag[0]>9e+06 and peaks_mag[0]<11e+06)):
                       label = "10 MHz"

                   PopUp.info_exec_rtf(self, "Peak Detection", "Fundamental Frequency = " +  label + "<br>" +
                                               "Number of overtones detected = " + str(len(_kept)) + "<br>" +
                                               ("Discarded = " + ", ".join(_discarded) + "<br>" if _discarded else "") +
                                               "Frequency detected = " + str(peaks_mag))

               if vector3[0] == 1:
                 PopUp.warning_blocking(self, "Peak Detection", "WARNING: unable to identify fundamental peak. Please, repeat the calibration")

               self._timer_plot.stop()
               self._enable_ui(True)
               # a peak detection ends here, not through stop(), so
               # this is the only place that can give the port back to the GUI.
               # Without it the two device queries stay greyed out until the
               # user disconnects and reconnects.
               self._reacquire_serial_lock()
               self.worker.stop()

               time.sleep(1)
               stop_flag = 0

        # MULTISCAN: status, warm-up progress, time-axis origin
        # ---------------------------------------------------------------------
        elif self._get_source() == SourceType.multiscan:
            vector1 = self.worker.get_d1_buffer()
            # _overtone_number: the overtone the last bandwidth error refers to
            self._ser_error1, self._ser_error2, self._ser_control, _, self._overtone_number = self.worker.get_ser_error()

            self._TEC_status = self.worker.get_TEC_status()
            self._update_TEC_status(self._TEC_status)
            self._update_tec_error_lock(self.worker.get_TEC_error_register())

            if vector1.any:
               # warm-up: _ser_control counts sweeps up to Constants.environment
               if self._ser_control <= Constants.environment:
                  self._completed = self._ser_control * 100 / Constants.environment
                  labelstatus = 'Processing'
                  labelbar = 'processing early data...'
                  self._set_status("warn", labelstatus)
                  self._set_message(labelbar)

               self.ui.progressBar.setValue(self._completed)

            # end of the warm-up: the time axis starts at the oldest of the
            # per-overtone first samples
            if self._ser_control == Constants.environment:
                for idx in range(self._overtones_number_all):
                    buffer = self.worker.get_time_values_buffer(idx)
                    if buffer.size > 0 and not np.isnan(buffer[0]):
                        self._time_axis_new[idx] = buffer[0]
                self.start_time = np.nanmin(self._time_axis_new)

                # drop the warm-up samples, then set the origin (clear() resets it)
                self.clear()
                self._xaxis.set_start_time(self.start_time)
                self._xaxisD.set_start_time(self.start_time)
                self._xaxisT.set_start_time(self.start_time)

                labelstatus = 'Monitoring'
                labelbar = 'Monitoring!'
                self._set_status("ok", labelstatus)
                self._set_message(labelbar)

            # after the warm-up: report a bandwidth that could not be measured
            if self._ser_control > Constants.environment:

                if (self._ser_error1 or self._ser_error2):
                  labelstatus = 'Warning'
                  labelbar = f'Warning: bandwidth not measurable on F{2*self._overtone_number + 1}'
                  self._set_status("warn", labelstatus)
                  self._set_message(labelbar)

                else:
                    labelstatus = 'Monitoring'
                    labelbar = 'Monitoring!'
                    self._set_status("ok", labelstatus)
                    self._set_message(labelbar)

        # automatic SET REF of a multiscan run, before the redraw so that the
        # first sample after the warm-up is already drawn relative to it
        if (self._get_source() == SourceType.multiscan
                and self._ser_control > Constants.environment):
            self._auto_reference_step()

        # Kept on every tick, where it always ran; it must keep N-SCALE's "/ n"
        if not self._reference_flag:
            self._plt2.setLabel('left', 'Resonance Frequency / n' if self._nscale
                                else 'Resonance Frequency', units='Hz')

        # Everything below draws from the worker's buffers and the view
        # state, so it is skipped when neither moved since the last complete
        # redraw. On the board (B0, 2026-10-23) 96.5 % of the ticks brought
        # nothing new and still cost 16.3 ms each.
        plot_key = (self.worker.get_data_revision(), self._plot_view_key())
        if not self._plot_dirty and plot_key == self._plot_drawn_key:
            self._reassert_yranges()
            return
        self._plot_dirty = False
        self._plot_drawn_key = None     # set again only if the redraw completes
        self._yrange_last = {}          # refilled by this redraw's _set_yrange_forced

        # =====================================================================
        # REDRAW WITH REFERENCE SET: F and D are plotted relative to it
        # =====================================================================
        if self._reference_flag:

            # SINGLE, reference set
            # -----------------------------------------------------------------
            if self._get_source() == SourceType.serial:
                # amplitude sweep, decimated by FREQ_STEP_PLOT
                x_sweep_reduced = self._readFREQ[1:Constants.SAMPLES:Constants.FREQ_STEP_PLOT]
                y_sweep = self.worker.get_value1_buffer()
                y_sweep_reduced = y_sweep[1:Constants.SAMPLES:Constants.FREQ_STEP_PLOT]
                self._plt0_line.setData(x = x_sweep_reduced, y = y_sweep_reduced, pen=self._curve_color())

                # Curves are updated in place with setData, never cleared and
                # re-plotted: re-plotting slows the GUI down as points pile up.
                overtone_selected = self._overtones_number_all - self.ui.cBox_Speed.currentIndex() - 1

                # FREQUENCY and DISSIPATION
                # -------------------------------------------------------------
                self._vector_1 = self._nscaled(
                    overtone_selected,
                    np.array(self.worker.get_d1_buffer()) - self._reference_value_frequency)
                self._vector_2 = self._dissipation_series(
                    overtone_selected,
                    self.worker.get_d2_buffer(), self.worker.get_d1_buffer(),
                    self._reference_value_dissipation,
                    self._reference_value_frequency)

                time_x = self.worker.get_t1_buffer()
                self._plt2_line.setData(x = time_x, y = self._vector_1)
                self._pltD_line.setData(x = time_x, y = self._vector_2)

                # Y ranges: data span padded by 50 Hz (F) and 5e-4 (D)
                y_freq_single_max = np.nanmax(self._vector_1)
                y_freq_single_min = np.nanmin(self._vector_1)
                y_diss_single_max = np.nanmax(self._vector_2)
                y_diss_single_min = np.nanmin(self._vector_2)
                if all(not np.isnan(val) for val in [y_freq_single_max, y_freq_single_min, y_diss_single_max, y_diss_single_min]):
                    y_f_range = 50
                    y_d_range = y_f_range * 10e-6
                    y_f_max = y_freq_single_max + y_f_range
                    y_f_min = y_freq_single_min - y_f_range
                    y_d_max = y_diss_single_max + y_d_range
                    y_d_min = y_diss_single_min - y_d_range
                    self._yrange_freq_diss(y_f_min, y_f_max, y_d_min, y_d_max)

                self._update_indicator_F_single (overtone_selected, self._vector_1)
                self._update_indicator_D_single (overtone_selected, self._vector_2)

                # TEMPERATURE (0.1 °C resolution, Y range = span +/- 1 °C)
                # -------------------------------------------------------------
                y_temperature = self.worker.get_d3_buffer().round(decimals = 1)
                self._plt4_line.setData(x = time_x, y = y_temperature)

                y_temperature_max = np.nanmax(y_temperature)
                y_temperature_min = np.nanmin(y_temperature)
                if all(not np.isnan(val) for val in [y_temperature_min, y_temperature_max]):
                    y_t_range = 1
                    y_t_min = y_temperature_min - y_t_range
                    y_t_max = y_temperature_max + y_t_range
                    self._set_yrange_forced(self._plt4, y_t_min, y_t_max)

                label_indicator_temperature = float("{0:.1f}".format(y_temperature[0]))
                self._set_indicator_temperature(label_indicator_temperature)

                self._update_tec_current_view()

            # MULTISCAN, reference set
            # -----------------------------------------------------------------
            elif self._get_source() == SourceType.multiscan:
                # calibration peaks: the amplitude x axis is the offset from them
                peaks_mag = self.load_frequencies_file()

                # AMPLITUDE: after the warm-up, one decimated sweep per overtone;
                # an overtone hidden by the selector is blanked with NaN
                # -------------------------------------------------------------
                if self._ser_control > Constants.environment:
                    for idx in range(self._overtones_number_all):
                        x_sweep_axis = self.worker.get_F_Sweep_values_buffer(idx) - peaks_mag[idx]
                        y_sweep_axis = self.worker.get_A_values_buffer(idx)

                        if isinstance(x_sweep_axis, np.ndarray):
                            x_sweep_axis_reduced = x_sweep_axis[1:Constants.SAMPLES:Constants.FREQ_STEP_PLOT]
                            y_sweep_axis_reduced = y_sweep_axis[1:Constants.SAMPLES:Constants.FREQ_STEP_PLOT]

                        if self.scan_selector[idx] == True and isinstance(x_sweep_axis, np.ndarray):
                            self._plt0_multiline[idx].setData(x = x_sweep_axis_reduced,
                                                              y = y_sweep_axis_reduced,
                                                              pen = pg.mkPen(color = Constants.plot_color_multi[idx], width = Constants.plot_line_width))

                        else:
                            self._plt0_multiline[idx].setData(x = self._numpy_nan_sweep, y = self._numpy_nan_sweep)

                    self._update_impedance_panel(peaks_mag)

                # FREQUENCY and DISSIPATION, relative to the per-overtone reference
                # ------------------------------------------------------------
                for idx in range(self._overtones_number_all):
                    if self.scan_selector[idx] == True:
                        time_axis_new = self.worker.get_time_values_buffer(idx)
                        y_freq = self._nscaled(
                            idx,
                            np.array( self.worker.get_F_values_buffer(idx) ) - self._reference_value_frequency_array[idx])
                        y_diss = self._dissipation_series(
                            idx,
                            self.worker.get_D_values_buffer(idx),
                            self.worker.get_F_values_buffer(idx),
                            self._reference_value_dissipation_array[idx],
                            self._reference_value_frequency_array[idx])

                        self._plt2_multiline[idx].setData(x = time_axis_new, y = y_freq,
                                                          pen = pg.mkPen(color = Constants.plot_color_multi[idx], width = Constants.plot_line_width))
                        self._pltD_multiline[idx].setData(x = time_axis_new, y = y_diss,
                                                          pen = pg.mkPen(color = Constants.plot_color_multi_diss[idx], width = Constants.plot_line_width))

                        self._update_indicator_F (idx, y_freq)
                        self._update_indicator_D (idx, y_diss)

                        # common Y range over the shown overtones, padded
                        # by 50 Hz (F) and 5e-4 (D)
                        self._y_freq_max[idx] = np.nanmax(y_freq)
                        self._y_freq_min[idx] = np.nanmin(y_freq)
                        self._y_diss_max[idx] = np.nanmax(y_diss)
                        self._y_diss_min[idx] = np.nanmin(y_diss)
                        y_freq_max = max(self._y_freq_max)
                        y_freq_min = min(self._y_freq_min)
                        y_diss_max = max(self._y_diss_max)
                        y_diss_min = min(self._y_diss_min)
                        if all(not np.isnan(val) for val in [y_freq_max, y_freq_min, y_diss_max, y_diss_min]):
                            y_f_range = 50
                            y_d_range = y_f_range * 10e-6
                            y_f_max = y_freq_max + y_f_range
                            y_f_min = y_freq_min - y_f_range
                            y_d_max = y_diss_max + y_d_range
                            y_d_min = y_diss_min - y_d_range
                            self._yrange_freq_diss(y_f_min, y_f_max,
                                                   y_d_min, y_d_max)

                    else:
                        # hidden overtone: zero readout, no legend, NaN curves
                        dummy = [0]
                        self._update_indicator_F (idx, dummy)
                        self._update_indicator_D (idx, dummy)

                        self._legend_f.removeItem(Constants.name_legend[idx])
                        self._plt2_multiline[idx].setData(x = self._numpy_nan_signal, y = self._numpy_nan_signal)
                        self._pltD_multiline[idx].setData(x = self._numpy_nan_signal, y = self._numpy_nan_signal)

                        # a hidden overtone must not widen the common Y range
                        self._y_freq_max[idx] = 0
                        self._y_freq_min[idx] = 0
                        self._y_diss_max[idx] = 0
                        self._y_diss_min[idx] = 0

                # TEMPERATURE (0.1 °C resolution, Y range = span +/- 1 °C)
                # ------------------------------------------------------------
                y_temperature = self.worker.get_d3_buffer().round(decimals = 1)
                self._plt4_line.setData(x = self.worker.get_t3_buffer(), y = y_temperature)

                label_indicator_temperature = float("{0:.1f}".format(y_temperature[0]))
                self._set_indicator_temperature(label_indicator_temperature)

                y_temperature_max = np.nanmax(y_temperature)
                y_temperature_min = np.nanmin(y_temperature)
                if all(not np.isnan(val) for val in [y_temperature_min, y_temperature_max]):
                    y_t_range = 1
                    y_t_min = y_temperature_min - y_t_range
                    y_t_max = y_temperature_max + y_t_range
                    self._set_yrange_forced(self._plt4, y_t_min, y_t_max)

                self._update_tec_current_view()

        # =====================================================================
        # REDRAW WITHOUT REFERENCE: absolute F and D
        # (the 'Resonance Frequency' axis label is set before the skip gate)
        # =====================================================================
        else:
            # PEAK DETECTION: the coarse calibration sweep, re-plotted whole
            # (one curve, few ticks: no setData optimisation needed)
            # -----------------------------------------------------------------
            if self._get_source() == SourceType.calibration:
               self._plt0.clear()
               calibration_readFREQ  = np.arange(len(self.worker.get_value1_buffer())) * (Constants.calib_fStep) + Constants.calibration_frequency_start
               self._plt0.plot(x=calibration_readFREQ, y=self.worker.get_value1_buffer(), pen=self._curve_color())

            # SINGLE, no reference
            # -----------------------------------------------------------------
            elif self._get_source() == SourceType.serial:
               # amplitude sweep, decimated by FREQ_STEP_PLOT
               x_sweep_reduced = self._readFREQ[1:Constants.SAMPLES:Constants.FREQ_STEP_PLOT]
               y_sweep = self.worker.get_value1_buffer()
               y_sweep_reduced = y_sweep[1:Constants.SAMPLES:Constants.FREQ_STEP_PLOT]
               self._plt0_line.setData(x = x_sweep_reduced, y = y_sweep_reduced, pen=self._curve_color())

               overtone_selected = self._overtones_number_all - self.ui.cBox_Speed.currentIndex() - 1

               y_freq = self._nscaled(overtone_selected,
                                      self.worker.get_d1_buffer())
               y_diss = self._dissipation_series(
                   overtone_selected,
                   self.worker.get_d2_buffer(), self.worker.get_d1_buffer())

               # FREQUENCY and DISSIPATION (curves updated in place, never re-plotted)
               # --------------------------------------------------------------
               time_x = self.worker.get_t1_buffer()
               time_x_D = self.worker.get_t3_buffer()
               self._plt2_line.setData(x = time_x, y = y_freq)
               self._pltD_line.setData(x = time_x_D, y = y_diss)

               # Y ranges: data span padded by 50 Hz (F) and 5e-4 (D)
               y_freq_single_max = np.nanmax(y_freq)
               y_freq_single_min = np.nanmin(y_freq)
               y_diss_single_max = np.nanmax(y_diss)
               y_diss_single_min = np.nanmin(y_diss)
               if all(not np.isnan(val) for val in [y_freq_single_max, y_freq_single_min, y_diss_single_max, y_diss_single_min]):
                   y_f_range = 50
                   y_d_range = y_f_range * 10e-6
                   y_f_max = y_freq_single_max + y_f_range
                   y_f_min = y_freq_single_min - y_f_range
                   y_d_max = y_diss_single_max + y_d_range
                   y_d_min = y_diss_single_min - y_d_range
                   self._yrange_freq_diss(y_f_min, y_f_max, y_d_min, y_d_max)

               self._update_indicator_F_single (overtone_selected, y_freq)
               self._update_indicator_D_single (overtone_selected, y_diss)

               # TEMPERATURE (0.1 °C resolution, Y range = span +/- 1 °C)
               # -----------------------------------------------------------------
               y_temperature = self.worker.get_d3_buffer().round(decimals = 1)
               self._plt4_line.setData(x = time_x, y = y_temperature)

               y_temperature_max = np.nanmax(y_temperature)
               y_temperature_min = np.nanmin(y_temperature)
               if all(not np.isnan(val) for val in [y_temperature_min, y_temperature_max]):
                   y_t_range = 1
                   y_t_min = y_temperature_min - y_t_range
                   y_t_max = y_temperature_max + y_t_range
                   self._set_yrange_forced(self._plt4, y_t_min, y_t_max)

               label_indicator_temperature = float("{0:.1f}".format(y_temperature[0]))
               self._set_indicator_temperature(label_indicator_temperature)

               self._update_tec_current_view()

            # MULTISCAN, no reference
            # -----------------------------------------------------------------
            elif self._get_source() == SourceType.multiscan:
               # calibration peaks: the amplitude x axis is the offset from them
               peaks_mag = self.load_frequencies_file()

               # AMPLITUDE: after the warm-up, one decimated sweep per overtone
               # -------------------------------------------------------------
               if self._ser_control > Constants.environment:
                    for idx in range(self._overtones_number_all):
                        x_sweep_axis = self.worker.get_F_Sweep_values_buffer(idx) - peaks_mag[idx]
                        y_sweep_axis = self.worker.get_A_values_buffer(idx)

                        if isinstance(x_sweep_axis, np.ndarray):
                            x_sweep_axis_reduced = x_sweep_axis[1:Constants.SAMPLES:Constants.FREQ_STEP_PLOT]
                            y_sweep_axis_reduced = y_sweep_axis[1:Constants.SAMPLES:Constants.FREQ_STEP_PLOT]

                        if self.scan_selector[idx] == True and isinstance(x_sweep_axis, np.ndarray):
                            self._plt0_multiline[idx].setData(x = x_sweep_axis_reduced,
                                                              y = y_sweep_axis_reduced,
                                                              pen = pg.mkPen(color = Constants.plot_color_multi[idx], width = Constants.plot_line_width))

                        else:
                           self._plt0_multiline[idx].setData(x = self._numpy_nan_sweep, y = self._numpy_nan_sweep)

                    self._update_impedance_panel(peaks_mag)

               # FREQUENCY and DISSIPATION (Y left on autorange here)
               # --------------------------------------------------------------
               for idx in range(self._overtones_number_all):
                   if self.scan_selector[idx] == True:
                       time_axis_new = self.worker.get_time_values_buffer(idx)
                       y_freq = self._nscaled(
                           idx, self.worker.get_F_values_buffer(idx))
                       y_diss = self._dissipation_series(
                           idx,
                           self.worker.get_D_values_buffer(idx),
                           self.worker.get_F_values_buffer(idx))

                       self._plt2_multiline[idx].setData(x = time_axis_new, y = y_freq,
                                                         pen = pg.mkPen(color = Constants.plot_color_multi[idx], width = Constants.plot_line_width))
                       self._pltD_multiline[idx].setData(x = time_axis_new, y = y_diss,
                                                         pen = pg.mkPen(color = Constants.plot_color_multi_diss[idx], width = Constants.plot_line_width))

                       self._update_indicator_F (idx, y_freq)
                       self._update_indicator_D (idx, y_diss)

                   else:
                       # hidden overtone: zero readout, no legend, NaN curves
                       dummy = [0]
                       self._update_indicator_F (idx, dummy)
                       self._update_indicator_D (idx, dummy)
                       self._legend_f.removeItem(Constants.name_legend[idx])
                       self._plt2_multiline[idx].setData(x = self._numpy_nan_signal, y = self._numpy_nan_signal)
                       self._pltD_multiline[idx].setData(x = self._numpy_nan_signal, y = self._numpy_nan_signal)

               # TEMPERATURE (0.1 °C resolution, Y range = span +/- 1 °C)
               # --------------------------------------------------------------
               y_temperature = self.worker.get_d3_buffer().round(decimals = 1)
               self._plt4_line.setData(x = self.worker.get_t3_buffer(), y = y_temperature)

               y_temperature_max = np.nanmax(y_temperature)
               y_temperature_min = np.nanmin(y_temperature)
               if all(not np.isnan(val) for val in [y_temperature_min, y_temperature_max]):
                   y_t_range = 1
                   y_t_min = y_temperature_min - y_t_range
                   y_t_max = y_temperature_max + y_t_range
                   self._set_yrange_forced(self._plt4, y_t_min, y_t_max)

               label_indicator_temperature = float("{0:.1f}".format(y_temperature[0]))
               self._set_indicator_temperature(label_indicator_temperature)

               self._update_tec_current_view()

        # MERGE F/D: the copies follow the dissipation curves just drawn
        self._sync_merged_diss()

        # the redraw completed; an exception above leaves None, so the
        # next tick tries again, as every tick did before
        self._plot_drawn_key = plot_key
        self._yrange_view = {plot: list(plot.viewRange()[1])
                             for plot in self._yrange_last}

    def _reassert_yranges(self):
        """On a skipped tick, undo a mouse zoom in Y the way the redraw would.

        Before the skip existed every tick re-imposed the Y range (autorange, or the padded
        forced range), so a zoom lasted at most one tick. This keeps that, at
        almost no cost: only the plots the last redraw ranged, and only when
        the user has actually moved them -- autorange switched off by the zoom,
        or a forced range that is no longer the one imposed."""
        for plot, (y_min, y_max) in self._yrange_last.items():
            if Constants.plot_force_yrange:
                if list(plot.viewRange()[1]) != self._yrange_view.get(plot):
                    plot.setYRange(y_min, y_max)
                    self._yrange_view[plot] = list(plot.viewRange()[1])
            elif not plot.getViewBox().autoRangeEnabled()[1]:
                plot.enableAutoRange(axis='y', enable=True)

    def _plot_view_key(self):
        """Everything besides the worker's buffers that changes what
        _update_plot draws. A change here redraws on the next tick, even
        with no new data: SET/UNSET REF, N-SCALE, D/Gamma, the overtone chips,
        the single-mode overtone, the theme, the Tec Current window, the time axis
        origin.

        ⚠️ Returned as its repr, not as the tuple: a reference taken during the
        warm-up is NaN, and NaN != NaN would make every tick look changed -- the
        skip would silently do nothing for the whole run, and the plots would still
        be right, so nothing would show it."""
        return repr((self._reference_flag,
                self._reference_value_frequency,
                self._reference_value_dissipation,
                tuple(self._reference_value_frequency_array),
                tuple(self._reference_value_dissipation_array),
                tuple(self.scan_selector),
                self._nscale,
                self._diss_mode,          # branch: D or Gamma in the dissipation panel
                self._merge_fd,
                self.ui.cBox_Speed.currentIndex(),
                self._overtones_number_all,
                self._theme,
                id(self._tec_current_view),
                self.start_time))

    def _update_TEC_status(self, value):
        """Temperature card from the TEC state the process reports
        (Constants.STATUS_*): text, pill colour, RESET availability and the
        ON/OFF toggle. A pop-up appears once when the error state is entered."""
        # active, out of range, zero current: controller in error
        if value == Constants.STATUS_CONTROL_ACTIVE_LOW_CURRENT_NULL:
            self.ui.label_Temperature_state.setStyleSheet(self._tec_state_pill("err"))
            self.ui.label_Temperature_state.setText("Error, please reset the TEC controller ")
            self.ui.pButton_TEC_Reset.setEnabled(True)

            if value != self._old_value:
                # non-blocking: the plot timer keeps running
                PopUp.warning_not_blocking(self,
                                           "TEC Status Error",
                                           "TEC status error: please press reset TEC controller button to start the temperature control again. If heatsink over heating occured, please wait for heat dissipation before starting the temperature control again" )


        # temperature control NOT active
        if value == Constants.STATUS_CONTROL_NOT_ACTIVE:
            self.ui.label_Temperature_state.setStyleSheet(self._tec_state_pill("off"))
            self.ui.label_Temperature_state.setText("Temperature Control: Not active ")
            self.ui.pButton_TEC_Reset.setEnabled(False)

        # active, out of range, current flowing: reaching the set-point
        if value == Constants.STATUS_CONTROL_ACTIVE_LOW_CURRENT_NOT_NULL:
            self.ui.label_Temperature_state.setStyleSheet(self._tec_state_pill("warn"))
            self.ui.label_Temperature_state.setText("Temperature Control: Active getting setpoint ")
            self.ui.pButton_TEC_Reset.setEnabled(False)

        # temperature control active and temperature in range
        if value == Constants.STATUS_CONTROL_ACTIVE_HIGH:
            self.ui.label_Temperature_state.setStyleSheet(self._tec_state_pill("active"))
            self.ui.label_Temperature_state.setText("Temperature Control: Status in range ")
            self.ui.pButton_TEC_Reset.setEnabled(False)

        # GUI: keep the single toggle in sync with the firmware-reported state
        # (any active state = will turn OFF/brown; not-active = will turn ON).
        _active = (value != Constants.STATUS_CONTROL_NOT_ACTIVE)
        if _active != self._tec_on:
            self._tec_on = _active
            self._update_tec_toggle()

        self._old_value = value

    # ------------------------------------------------------------------
    # The TEC controller's error register drives the temperature buttons
    # ------------------------------------------------------------------
    # While the controller reports an error nothing can be asked of it but a
    # reset (data sheet 6.3), so ON/OFF and T SET are locked and RESET is the
    # only live control. The lock follows the REGISTER, not the end of the
    # reset sequence: a reset that did not clear the error leaves the buttons
    # locked and RESET available to try again. During a measurement the
    # register rides with every temperature sample; in Standby nobody samples
    # it, so _TEC_Reset_button asks E? itself after its sequence.
    def _update_tec_error_lock(self, register):
        """Lock/release the temperature controls from the MTD415T error
        register (decoded by common/tecStatus); logs every change."""
        names = decode_error_register(register)
        locked = bool(names)
        now = time.time()
        pending = now < self._tec_reset_pending_until

        if names != self._tec_errors:
            if locked:
                text = "TEC controls locked: {} -- press RESET".format(", ".join(sorted(names)))
            else:
                text = "TEC controls released: error register clear"
                self._tec_reset_pending_until = 0.0
                pending = False
            print(TAG, text)
            Log.i(TAG, text)
            if not locked:
                # release: the toggle follows the connection, T SET the TEC switch,
                # and the pill goes back to the TEC state (the next temperature
                # sample repaints it anyway during a measurement; after a reset
                # from Standby nothing else would)
                self.ui.pButton_Tswitch_ON.setEnabled(self._serial_connected)
                self._Temperature_Setting_isEnabled(self._tec_on)
                if self._tec_on:
                    self.ui.label_Temperature_state.setStyleSheet(self._tec_state_pill("warn"))
                    self.ui.label_Temperature_state.setText("Temperature Control: Active getting setpoint ")
                else:
                    self.ui.label_Temperature_state.setStyleSheet(self._tec_state_pill("off"))
                    self.ui.label_Temperature_state.setText("Temperature Control: Not active ")
            self._tec_errors = set(names)

        if locked:
            self.ui.pButton_Tswitch_ON.setEnabled(False)
            self._Temperature_Setting_isEnabled(False)
            self.ui.label_Temperature_state.setStyleSheet(self._tec_state_pill("err"))
            self.ui.label_Temperature_state.setText(
                "Error: {} -- press RESET".format(", ".join(sorted(names))))
            self.ui.pButton_TEC_Reset.setEnabled(not pending)

    def _reapply_tec_error_lock(self):
        """Put the lock back after something redrew the card (STOP does)."""
        if not self._tec_errors:
            return
        self._update_tec_error_lock(
            self.worker.get_TEC_error_register() if self.worker is not None else 0)
        # RESET must be reachable from Standby while the error stands
        self.ui.pButton_TEC_Reset.setEnabled(time.time() >= self._tec_reset_pending_until)

    def _refresh_tec_error_lock_from_device(self):
        """Standby: ask E? once and set the lock from the answer."""
        register = self._read_tec_error_register()
        if register is None:
            return
        names = decode_error_register(register)
        print(TAG, "TEC error register on connect: {} ({})".format(
            register, ", ".join(sorted(names)) if names else "clear"))
        Log.i(TAG, "TEC error register on connect: {}".format(register))
        self._update_tec_error_lock(register)
        if names:
            self.ui.pButton_TEC_Reset.setEnabled(True)

    def _tec_reset_started(self):
        """RESET pressed: no second sequence until the register has been seen again."""
        self._tec_reset_pending_until = time.time() + 10.0
        self.ui.pButton_TEC_Reset.setEnabled(False)

    def _read_tec_error_register(self):
        """Standby only: ask the controller E? through the firmware.

        Returns the register as an int, or None when nothing usable came back.
        """
        if not self._can_query_device():
            return None
        reply = _first_reply_line(self._serial_query(b"E\n", wait=0.3))
        try:
            return int(reply)
        except ValueError:
            print(TAG, "E? answered '{}', not a register value".format(reply))
            return None

    def _TEC_Reset_button(self):
        """Clear the TEC controller's error register.

        MTD415T data sheet, 6.3: the error register is reset by the "c" command
        or by setting the Enable pin Off and On again. This is the second way,
        X0 / X1 / X0 through the firmware. The controller is NOT powered down --
        its supply pin stays high from the firmware's setup() -- so set-point,
        PID and every other parameter it holds survive the reset.

        ⚠️ Therefore nothing is written to config.txt here beyond the TEC flag
        that ON and OFF already write. Until 2026-09-09 this ended with
        `_set_PID_T_default()`, which put set-point and PID back to their
        defaults in the file and on the indicator while the controller kept
        what it had: the same divergence T SET (7a7f1b3) and TEC OFF (53487f7)
        had, and the last place from which an old PID could reach the file.
        """
        if self.worker is not None and self.worker.is_running():
            # The acquisition owns the port: the GUI's X writes would be skipped
            # and the reset would depend on the config flag being sampled at
            # the right moments (it was not, bench 2026-09-09). The process runs
            # the sequence itself between two sweeps and reports it in the log.
            # The GUI goes to OFF now, which is where the sequence ends.
            self.Temperature_Control_OFF()
            if self.worker.request_tec_reset():
                self._tec_reset_started()
                text = ("TEC reset requested: the acquisition runs X0 / X1 / X0 at "
                        "the end of the current sweep and reports it here.")
            else:
                text = "TEC reset not requested: the acquisition is not ready yet."
            print(TAG, text)
            Log.i(TAG, text)
            return

        # RESET PROCEDURE: Enable pin Off, On, Off -- common/tecReset, the very
        # sequence (X0, 2 s, X1, 2 s, X0, 0.5 s) the acquisition process runs
        # when it owns the port; here it goes out through _serial_write
        self._tec_reset_started()
        reset_sequence(SimpleNamespace(write=self._serial_write))
        # the sequence leaves the TEC not active: GUI and config.txt follow
        self._tec_off_state()

        # Standby: nobody samples the register, so ask for it now. This is what
        # makes a reset from Standby verifiable, and what releases the buttons.
        register = self._read_tec_error_register()
        if register is None:
            text = "TEC reset done (X0, X1, X0); the error register could not be read back."
            self._tec_reset_pending_until = 0.0
            self.ui.pButton_TEC_Reset.setEnabled(bool(self._tec_errors))
        else:
            names = decode_error_register(register)
            text = "TEC reset done (X0, X1, X0); error register now {} ({}).".format(
                register, ", ".join(sorted(names)) if names else "clear")
            self._tec_reset_pending_until = 0.0
            self._update_tec_error_lock(register)
        print(TAG, text)
        Log.i(TAG, text)

    # -------------------------------------------------------------------------
    # N-SCALE and the dissipation panel (D or Gamma): display-only transforms
    # -------------------------------------------------------------------------
    def _nscale_div(self, index, channel="F"):
        """The divisor for overtone ``index``: 1, 3, 5, 7, 9 -- or 1 when off.

        ``channel`` is "F" for frequency and "D" for the dissipation panel.

        ⚠️ DISPLAY ONLY. The buffers, the datalog and the status bar carry the
        measured values; this divides what is drawn. The readout cards follow
        only because they are handed the same arrays as the curves, which is the
        point -- a card that disagrees with the line above it is the defect this
        codebase keeps producing.

        ⚠️ ON THIS BRANCH IT DIVIDES DISSIPATION TOO; `main` scales frequency
        only. The difference is deliberate and was specified that way, and it
        must not be reconciled by a cherry-pick in either direction. The reason
        is metrological -- what the dissipation panel holds is not the same
        quantity on the two branches -- and it is the user's call, not this
        file's; do not "fix" one side to match the other.

        ⚠️ SETTLED on 2026-09-02, and the answer depends on what the panel is
        showing -- which is why `channel` exists:

            frequency  ->  / n     always
            Gamma      ->  / n     Johannsmann Eq. (12), dGamma/n = (f0/2)*dD
            D          ->  / 1     never

        D_n = 2*Gamma_n/(n*f0) already carries the overtone scaling through the
        resonance frequency, so dividing it again would give 2*Gamma/(n^2*f0),
        which nobody reports. The rule is written out in
        research/qcm_overtone_normalization_note.md.
        """
        if not self._nscale:
            return 1.0
        if channel == "D" and self._diss_mode == "D":
            # ⚠️ D is NOT divided by n, and this is the whole point of the
            # selector. D_n = 2*Gamma_n/(n*f0) already carries the overtone
            # scaling through the resonance frequency, so dividing again gives
            # 2*Gamma/(n^2*f0), a quantity nobody reports. Gamma IS divided:
            # Johannsmann Eq. (12), dGamma/n = (f0/2)*dD. Frequency always is.
            # research/qcm_overtone_normalization_note.md states the rule.
            return 1.0
        return float(2 * int(index) + 1)

    def _nscaled(self, index, values, channel="F"):
        """``values`` divided by the harmonic order, or untouched when off.

        Returned unchanged -- same object, same type -- while N-SCALE is off, so
        the ordinary path is exactly what it was before this control existed.
        """
        div = self._nscale_div(index, channel)
        if div == 1.0:
            return values
        return np.asarray(values, dtype=float) / div

    def _dissipation_series(self, index, d_values, f_values,
                            d_reference=0.0, f_reference=0.0):
        """The dissipation curve as it must be drawn: D in ppm, or Gamma in Hz.

        The buffers always carry **D in units of 1e-6** -- that is what the
        datalog records, and the selector never changes it. Gamma is recovered
        here, exactly, from D and the resonance frequency measured in the same
        sweep:

            Gamma[Hz] = D[ppm] * 1e-6 * f_res / 2

        ⚠️ **Convert first, subtract the reference after.** With SET REF active
        the caller used to hand over `D - D_ref`; converting that scales a
        difference by f_res and is wrong by exactly `D_ref*(f - f_ref)/2`. So
        the reference is converted on its own terms, from the D and f
        references stored together when the button was pressed.

        Measured, so nobody has to guess whether it matters: with D_ref =
        25.1 ppm and a 100 Hz shift the two orders differ by **0.0013 Hz**;
        with D_ref = 387 ppm (a liquid reference) and a 5 kHz shift, by
        **0.97 Hz** against a Gamma of order a kilohertz. Small, never zero,
        and free to get right.

        ⚠️ The n-scaling is applied here and asks for channel "D", because
        whether it divides at all depends on which quantity is on screen.
        """
        d = np.asarray(d_values, dtype=float)
        if self._diss_mode == "G":
            f = np.asarray(f_values, dtype=float)
            values = d * 1e-6 * f / 2.0
            ref = (float(d_reference) * 1e-6 * float(f_reference) / 2.0
                   if f_reference else 0.0)
        else:
            values = d
            ref = float(d_reference)
        if ref:
            values = values - ref
        return self._nscaled(index, values, channel="D")

    def _diss_axis_label(self):
        """The dissipation axis caption, for the quantity and the scaling."""
        base = "Bandwidth \u0393" if self._diss_mode == "G" else "Dissipation"
        return ("%s / n" % base) if self._nscale_div(1, "D") != 1.0 else base

    def _diss_axis_units(self):
        """Units of the dissipation axis: Hz for Gamma, none for D (ppm)."""
        return "Hz" if self._diss_mode == "G" else ""

    def _refresh_diss_labels(self):
        """Axis and card caption follow the selector, together."""
        self._pltD.setLabel("left", self._diss_axis_label(),
                            units=self._diss_axis_units())
        card = getattr(self.ui, "groupDissReadout", None)
        if card is not None:
            card.setTitle("Bandwidth \u0393 (Hz)" if self._diss_mode == "G"
                          else "Dissipation (ppm)")
        if self._merge_fd:
            self._plt2.setLabel("right", self._diss_axis_label(),
                                units=self._diss_axis_units())

    # MERGE F/D: dissipation on the frequency panel's right axis
    # -------------------------------------------------------------------------
    def _merge_geometry(self):
        """Keep the merged ViewBox on the frequency ViewBox's area."""
        self._mergeD_vb.setGeometry(self._plt2.vb.sceneBoundingRect())
        self._mergeD_vb.linkedViewChanged(self._plt2.vb, self._mergeD_vb.XAxis)

    def _set_merge_fd(self, on):
        """Plot Controls > MERGE F/D: show the dissipation on the frequency
        panel's right axis and hide the dissipation canvas, or undo it.
        Display only; the dissipation readout card stays."""
        self._merge_fd = bool(on)
        self.ui.pltD.setVisible(not self._merge_fd)
        self._plt2.showAxis('right', self._merge_fd)
        self._mergeD_vb.setVisible(self._merge_fd)
        # ⚠️ ONE X authority while merged: the frequency ViewBox. Linked views
        # push their range to each other, aligned by screen geometry, and every
        # push switches the receiver's X autorange off. Measured on the board
        # (2026-12-21): with the twin ViewBox autoranging X and the hidden
        # dissipation plot still linked (its range ~2 s off, other geometry),
        # AUTO left the frequency X autorange OFF -- the axis moved only because
        # the twin pushed it. So the twin autoranges Y only, and the hidden plot
        # is unlinked until the merge is released.
        self._pltD.setXLink(None if self._merge_fd else self._plt2)
        if self._merge_fd:
            self._merge_geometry()
            self._mergeD_vb.enableAutoRange(axis=pg.ViewBox.XAxis, enable=False)
            self._mergeD_vb.enableAutoRange(axis=pg.ViewBox.YAxis, enable=True)
            self._merge_prev_y = tuple(self._plt2.vb.viewRange()[1])
        self._refresh_diss_labels()
        self._sync_merged_diss()
        print(TAG, "Frequency and dissipation {}".format(
            "merged in one plot" if self._merge_fd else "in two plots"))

    def _merge_follow_y(self, viewbox, y_range):
        """A manual zoom or pan of the frequency Y axis, applied to the merged
        dissipation axis too (Marco, 2026-12-21: the mouse moved the frequency
        curves only).

        The same affine change, not the same range: the frequency range
        old -> new maps the dissipation range proportionally, so a wheel zoom
        about the mouse keeps that point fixed on both axes and a pan moves both
        by the same fraction of the plot. Automatic framing (autorange on) is
        not followed: there each axis frames its own data. AUTO re-enables both.
        """
        prev = self._merge_prev_y
        self._merge_prev_y = (float(y_range[0]), float(y_range[1]))
        if not self._merge_fd or prev is None:
            return
        if self._plt2.vb.state['autoRange'][1]:
            return
        span = prev[1] - prev[0]
        if span == 0:
            return
        lo, hi = self._mergeD_vb.viewRange()[1]
        k = (hi - lo) / span
        self._mergeD_vb.setYRange(lo + (y_range[0] - prev[0]) * k,
                                  lo + (y_range[1] - prev[0]) * k, padding=0)

    def _sync_merged_diss(self):
        """Copy every visible dissipation curve (data and pen) to its twin on
        the merged ViewBox, and keep the frequency legend in step.
        The copies hold exactly what the dissipation panel was handed --
        reference, N-SCALE and D/Gamma already applied -- so the two views
        cannot disagree. With MERGE F/D off the twins are hidden."""
        if self._mergeD_vb is None:
            return
        lines = {}      # overtone index -> (frequency line, dissipation line)
        if self._merge_fd:
            if self._get_source() == SourceType.multiscan:
                for idx, line in enumerate(self._pltD_multiline):
                    if (line is not None and self.scan_selector[idx]
                            and self._plt2_multiline[idx] is not None):
                        lines[idx] = (self._plt2_multiline[idx], line)
            elif (self._get_source() == SourceType.serial
                  and self._pltD_line is not None and self._plt2_line is not None):
                idx = self._overtones_number_all - self.ui.cBox_Speed.currentIndex() - 1
                if 0 <= idx < len(Constants.name_legend):
                    lines[idx] = (self._plt2_line, self._pltD_line)
        for idx in range(len(Constants.name_legend)):
            twin = self._mergeD_curves.get(idx)
            if idx not in lines:
                if twin is not None:
                    twin.setVisible(False)
                continue
            if twin is None:
                twin = pg.PlotDataItem()
                self._mergeD_vb.addItem(twin)
                self._mergeD_curves[idx] = twin
            x, y = lines[idx][1].getData()
            if x is None or y is None:
                x, y = [], []
            twin.setData(x=x, y=y, pen=pg.mkPen(lines[idx][1].opts['pen']))
            twin.setVisible(True)
        self._sync_merged_legend(lines)

    def _sync_merged_legend(self, lines):
        """Frequency legend, layout B: with MERGE F/D on, one row per overtone
        whose sample is the frequency line beside its dissipation twin
        (PairedSample), on a semi-opaque background; off, the plain samples.

        The other legend code (_update_legend, START, Clear) adds and removes
        plain entries by name at any time, so this compares what the legend
        holds with what it should hold and rebuilds it in overtone order
        only when they differ."""
        legend = self._legend_f
        wanted = []
        for sample, label in legend.items:
            idx = (Constants.name_legend.index(label.text)
                   if label.text in Constants.name_legend else None)
            if idx in lines:
                wanted.append((idx, label.text, lines[idx][0], self._mergeD_curves[idx]))
            else:
                wanted.append((idx, label.text, sample.item, None))
        # with MERGE on, every merged overtone is listed even if nothing else added it
        listed = {w[0] for w in wanted}
        for idx in sorted(lines):
            if idx not in listed:
                wanted.append((idx, Constants.name_legend[idx], lines[idx][0],
                               self._mergeD_curves[idx]))
        wanted.sort(key=lambda w: (w[0] is None, w[0]))
        have = [(label.text, sample.item, getattr(sample, "twin", None))
                for sample, label in legend.items]
        if have != [(w[1], w[2], w[3]) for w in wanted]:
            for name in [label.text for _, label in legend.items]:
                legend.removeItem(name)
            for _, name, item, twin in wanted:
                legend.addItem(PairedSample(item, twin) if twin is not None else item, name)
        if self._merge_fd:
            bg = self.ui.pltB.backgroundBrush().color()
            bg.setAlpha(210)
            legend.opts['brush'] = pg.mkBrush(bg)
        else:
            legend.opts['brush'] = pg.mkBrush(None)
        legend.update()

    def _set_diss_mode(self, index):
        """Switch the dissipation panel between D and Gamma (display only)."""
        self._diss_mode = "G" if int(index) == 1 else "D"
        self._refresh_diss_labels()
        print(TAG, "Dissipation panel shows {}".format(
            "Gamma [Hz]" if self._diss_mode == "G" else "D [ppm]"))
        timer = getattr(self, "_timer_plot", None)
        if self.worker is not None and (timer is None or not timer.isActive()):
            try:
                self._update_plot()
            except Exception:
                pass          # nothing acquired yet: the labels are enough

    def _set_nscale(self, on):
        """Plot Controls > N-SCALE toggle: relabel, then redraw if idle."""
        self._nscale = bool(on)
        # the axis label has to say what it now holds
        self._plt2.setLabel(
            "left", "Resonance Frequency / n" if self._nscale
            else "Resonance Frequency", units="Hz")
        # ⚠️ branch behaviour: dissipation is scaled here and not on main --
        # and only when the panel shows Gamma. _diss_axis_label knows both.
        self._refresh_diss_labels()
        # the curves are redrawn by the plot timer; when it is not running the
        # panel would keep the old scale until the next acquisition
        timer = getattr(self, "_timer_plot", None)
        if self.worker is not None and (timer is None or not timer.isActive()):
            try:
                self._update_plot()
            except Exception:
                pass          # nothing acquired yet: the label is enough

    # -------------------------------------------------------------------------
    # Readout cards (F0..F9, D0..D9). `value` is the array the curve is drawn
    # from; value[0] is the newest sample. Multiscan: a hidden overtone shows
    # "nan". Single: only the measured overtone has a number.
    # -------------------------------------------------------------------------
    def _update_indicator_F (self, index, value):
        """Multiscan frequency card of overtone `index`."""
        label = float("{0:.1f}".format(value[0]))

        if (index == 0):
            if (self.scan_selector[index] == True):
                self.ui.F0.setText(str(label))
            else:
                self.ui.F0.setText("nan")
        elif (index == 1):
            if (self.scan_selector[index] == True):
                self.ui.F3.setText(str(label))
            else:
                 self.ui.F3.setText("nan")
        elif (index == 2):
            if (self.scan_selector[index] == True):
                self.ui.F5.setText(str(label))
            else:
                self.ui.F5.setText("nan")
        elif (index == 3):
            if (self.scan_selector[index] == True):
                self.ui.F7.setText(str(label))
            else:
                self.ui.F7.setText("nan")
        elif (index == 4):
            if (self.scan_selector[index] == True):
                self.ui.F9.setText(str(label))
            else:
                self.ui.F9.setText("nan")

    def _update_indicator_F_single (self, index, value):
        """Single-mode frequency cards: `index` gets the value, others "nan"."""
        label = float("{0:.1f}".format(value[0]))

        if (index == 0):
            self.ui.F0.setText(str(label))
        else:
            self.ui.F0.setText("nan")

        if (index == 1):
            self.ui.F3.setText(str(label))
        else:
            self.ui.F3.setText("nan")

        if (index == 2):
            self.ui.F5.setText(str(label))
        else:
            self.ui.F5.setText("nan")

        if (index == 3):
            self.ui.F7.setText(str(label))
        else:
            self.ui.F7.setText("nan")

        if (index == 4):
            self.ui.F9.setText(str(label))
        else:
            self.ui.F9.setText("nan")

    def _diss_indicator_text(self, value):
        """Format one dissipation readout, in the unit the panel is drawing.

        ⚠️ No factor of 1e6 here any more, and it must not come back. It was
        right only while the buffers held Gamma in MHz: multiplying by 1e6 gave
        Hz. Since the pipeline publishes D in units of 1e-6 the same
        multiplication turned 26.2 ppm into 26173228.8 on the card while the
        curve above it drew 26.2 -- the card and its own plot disagreeing by
        six orders of magnitude, which is exactly the defect this file keeps
        producing.

        The value handed in is the SAME array the curve is drawn from, already
        converted and already n-scaled, so the card cannot drift from the line.
        """
        try:
            v = float(value[0])
        except (TypeError, IndexError, ValueError):
            return "nan"
        if v != v:                       # NaN
            return "nan"
        # Gamma is tens to thousands of Hz, D is single to hundreds of ppm:
        # one decimal reads well for the first, two for the second.
        return "{0:.1f}".format(v) if self._diss_mode == "G" else "{0:.2f}".format(v)

    def _update_indicator_D (self, index, value):
        """Multiscan dissipation card of overtone `index`."""
        label = self._diss_indicator_text(value)

        if (index == 0):
            if (self.scan_selector[index] == True):
                self.ui.D0.setText(str(label))
            else:
                self.ui.D0.setText("nan")
        elif (index == 1):
            if (self.scan_selector[index] == True):
                self.ui.D3.setText(str(label))
            else:
                self.ui.D3.setText("nan")
        elif (index == 2):
            if (self.scan_selector[index] == True):
                self.ui.D5.setText(str(label))
            else:
                self.ui.D5.setText("nan")
        elif (index == 3):
            if (self.scan_selector[index] == True):
                self.ui.D7.setText(str(label))
            else:
                self.ui.D7.setText("nan")
        elif (index == 4):
            if (self.scan_selector[index] == True):
                self.ui.D9.setText(str(label))
            else:
                self.ui.D9.setText("nan")

    def _update_indicator_D_single (self, index, value):
        """Single-mode dissipation cards: `index` gets the value, others "nan"."""
        label = self._diss_indicator_text(value)

        if (index == 0):
            self.ui.D0.setText(str(label))
        else:
            self.ui.D0.setText("nan")

        if (index == 1):
            self.ui.D3.setText(str(label))
        else:
            self.ui.D3.setText("nan")
        if (index == 2):
            self.ui.D5.setText(str(label))
        else:
            self.ui.D5.setText("nan")

        if (index == 3):
            self.ui.D7.setText(str(label))
        else:
            self.ui.D7.setText("nan")

        if (index == 4):
            self.ui.D9.setText(str(label))
        else:
            self.ui.D9.setText("nan")

    def _update_scan_selector(self):
        """scan_selector <- overtone radios (discarded slots forced off),
        then refresh the multiscan legend."""
        self.scan_selector[0] = self.ui.radioBtn_F0.isChecked()
        self.scan_selector[1] = self.ui.radioBtn_F3.isChecked()
        self.scan_selector[2] = self.ui.radioBtn_F5.isChecked()
        self.scan_selector[3] = self.ui.radioBtn_F7.isChecked()
        self.scan_selector[4] = self.ui.radioBtn_F9.isChecked()
        # a slot Peak Detection discarded has no data: never selected
        for idx in self._discarded_overtone_slots():
            if idx < len(self.scan_selector):
                self.scan_selector[idx] = False
        self._update_legend()

    def _update_legend(self):
        """Multiscan F/D legends: one entry per selected overtone."""
        # ⚠️ Multiscan only. In single mode the overtone buttons reach this
        # through _update_scan_selector, and it added the MULTISCAN lines to the
        # legend: None when no multiscan run had happened yet, so pyqtgraph's
        # ItemSample.paint raised "'NoneType' object has no attribute 'opts'" on
        # every repaint (2026-12-17). Single mode's legend is set by START and
        # Clear (_update_legend_single).
        if self._get_source() != SourceType.multiscan:
            return

        # one slot per overtone in the peak file
        pks = self.load_frequencies_file()
        for idx in range (len(pks)):
            if  self.scan_selector[idx] == True:
                try:
                    self._legend_f.removeItem(Constants.name_legend[idx])
                except:
                    print ("DEBUG: unable to remove legend item")
                    pass
                try:
                    self._legend_D.removeItem(Constants.name_legend[idx])
                except:
                    print ("DEBUG: unable to remove legend item")
                    pass
                # a line that does not exist yet has no style to show
                if self._plt2_multiline[idx] is None or self._pltD_multiline[idx] is None:
                    continue
                try:
                    self._legend_f.addItem(item = self._plt2_multiline[idx], name = Constants.name_legend[idx])
                    self._legend_D.addItem(item = self._pltD_multiline[idx], name = Constants.name_legend[idx])
                except:
                    print ("DEBUG: unable to add itme to legend")
                    pass
            else:
                try:
                    self._legend_f.removeItem(Constants.name_legend[idx])
                    self._legend_D.removeItem(Constants.name_legend[idx])
                except:
                    print ("DEBUG: unable to remove legend item")
                    pass

    def _update_legend_single(self):
        """Single-mode legend: the one measured overtone."""
        overtone_selected = self._overtones_number_all - self.ui.cBox_Speed.currentIndex() - 1
        self._legend_f.addItem(item = self._plt2_line, name = Constants.name_legend[overtone_selected])
        self._legend_D.addItem(item = self._pltD_line, name = Constants.name_legend[overtone_selected])

    def _remove_legend(self):
        """Remove all five overtone entries from the F and D legends."""
        for idx in range (5):
            self._legend_f.removeItem(Constants.name_legend[idx])
            self._legend_D.removeItem(Constants.name_legend[idx])

    def autoscale(self):
        """Plot Controls > Autoscale: re-enable X+Y autorange on all plots."""
        self._autoscale_plot_all(True)

    def _autoscale_plot_all (self, boolean):
       """Autorange on/off for amplitude, frequency, dissipation, temperature."""
       self._plt0.enableAutoRange(enable=boolean)
       self._plt2.enableAutoRange(enable=boolean)
       self._pltD.enableAutoRange(enable=boolean)
       self._plt4.enableAutoRange(enable=boolean)
       if self._mergeD_vb is not None:
           # Y only: X follows the frequency ViewBox (see _set_merge_fd)
           self._mergeD_vb.enableAutoRange(axis=pg.ViewBox.YAxis, enable=boolean)

    # ------------------------------------------------------------------
    # Plot interactions: custom right-click menu, grid toggle, delta
    # cursors on the frequency and dissipation panels. Adapted from
    # openQCM Q-1 v3.0; NEXT keeps F and D in two separate panels.
    # ------------------------------------------------------------------
    def _setup_plot_interactions(self):
        """Attach the shared right-click menu (ui/plotMenu.py) to every plot
        and create the two delta cursors on the F and D panels."""
        # The menu is ui/plotMenu.py's, not a copy: this window used to carry its
        # own, which is how one scene-scoping defect came to exist twice. The two
        # things only this window needs are the hooks the shared module already
        # provides -- the delta cursors as an extra item, and the phase twin's
        # grid following the amplitude plot's.
        #
        # the two impedance views join the same set, so View > Grid and
        # the right-click menu apply to them as well. They are also why this
        # branch felt the defect hardest: six targets over FIVE scenes.
        self._plot_menu_targets = [self._plt0, self._plt4, self._plt2, self._pltD,
                                   self._pltG, self._pltSus, self._pltLocus]
        self._plot_menu = PlotMenu(self, extra_actions=self._plot_menu_extras,
                                   apply_grid=self._apply_grid)
        self._plot_menu.attach(self._plot_menu_targets)
        # Δ cursors: two movable time cursors + delta readout per panel. The
        # items are parented to the ViewBox (ignoreBounds) so they survive
        # PlotItem.clear() and never drive the autorange.
        self._plot_cursors = {}
        for plot, kind in ((self._plt2, "F"), (self._pltD, "D")):
            c1 = pg.InfiniteLine(angle=90, movable=True,
                                 pen=pg.mkPen("#f4b400", width=2))
            c2 = pg.InfiniteLine(angle=90, movable=True,
                                 pen=pg.mkPen("#2e9e5b", width=2))
            txt = pg.TextItem("", anchor=(0, 0), color="#888888")
            vb = plot.getViewBox()
            for item in (c1, c2, txt):
                item.setVisible(False)
                vb.addItem(item, ignoreBounds=True)
            c1.sigPositionChanged.connect(
                lambda _l, p=plot: self._update_cursor_delta(p))
            c2.sigPositionChanged.connect(
                lambda _l, p=plot: self._update_cursor_delta(p))
            self._plot_cursors[plot] = {"c1": c1, "c2": c2,
                                        "text": txt, "kind": kind}

    def _plot_menu_extras(self, menu, plot):
        """The Δ-cursor item, added to the two panels that carry cursors."""
        if plot in self._plot_cursors:
            visible = self._plot_cursors[plot]["c1"].isVisible()
            menu.addAction("Hide Δ cursors" if visible else "Show Δ cursors",
                           lambda: self._toggle_cursors_for(plot))

    def _apply_grid(self, plot, on):
        """Grid callback for PlotMenu."""
        plot.showGrid(x=on, y=on, alpha=0.3)

    def _toggle_all_grids(self, on):
        """View > Grid: same state on every plot panel."""
        menu = getattr(self, "_plot_menu", None)
        if menu is not None:
            menu.set_grid_all(bool(on))

    def _toggle_cursors_for(self, plot, on=None):
        """Show/hide (on=None: toggle) the two cursors of `plot`, placed at
        30 % and 70 % of the visible X range."""
        info = self._plot_cursors[plot]
        show = (not info["c1"].isVisible()) if on is None else on
        if show:
            x0, x1 = plot.getViewBox().viewRange()[0]
            info["c1"].setValue(x0 + 0.30 * (x1 - x0))
            info["c2"].setValue(x0 + 0.70 * (x1 - x0))
        for item in (info["c1"], info["c2"], info["text"]):
            item.setVisible(show)
        if show:
            self._update_cursor_delta(plot)
        # keep the View > Δ Cursors checkbox in sync (checked = any visible)
        act = getattr(self, "_act_cursors", None)
        if act is not None:
            any_on = any(i["c1"].isVisible()
                         for i in self._plot_cursors.values())
            act.blockSignals(True)
            act.setChecked(any_on)
            act.blockSignals(False)

    def _toggle_all_cursors(self, checked):
        """View > delta Cursors: same state on the F and D panels."""
        for plot in self._plot_cursors:
            self._toggle_cursors_for(plot, on=checked)

    def _cursor_series(self, kind):
        """(t, y) behind the cursor readout of panel `kind` ("F" or "D"):
        multiscan -> the fundamental (same convention as the status bar);
        single -> the measured overtone."""
        if self._get_source() == SourceType.multiscan:
            index = 0
            t = self.worker.get_time_values_buffer(0)
            y = (self.worker.get_F_values_buffer(0) if kind == "F"
                 else self.worker.get_D_values_buffer(0))
            f_series = self.worker.get_F_values_buffer(0)
        else:
            index = (self._overtones_number_all
                     - self.ui.cBox_Speed.currentIndex() - 1)
            t = (self.worker.get_t1_buffer() if kind == "F"
                 else self.worker.get_t2_buffer())
            y = (self.worker.get_d1_buffer() if kind == "F"
                 else self.worker.get_d2_buffer())
            f_series = self.worker.get_d1_buffer()
        # the cursors read the buffers directly, so the panel's own treatment
        # has to be repeated here or the readout would print one quantity under
        # a curve drawing another. ⚠️ BOTH channels on this branch: main scales
        # frequency only, and here the dissipation channel also has to honour
        # the D/Gamma selector.
        if kind == "F":
            y = self._nscaled(index, y, channel="F")
        else:
            y = self._dissipation_series(index, y, f_series)
        return np.asarray(t, dtype=float), np.asarray(y, dtype=float)

    def _update_cursor_delta(self, plot):
        """Readout of the cursors of `plot`: delta t, and delta F or delta
        D / delta Gamma between the samples nearest to the two cursors."""
        info = self._plot_cursors.get(plot)
        if info is None or not info["c1"].isVisible():
            return
        x1, x2 = sorted((info["c1"].value(), info["c2"].value()))
        # the time axis carries epoch microseconds (see Constants.ElapsedTimeAxis)
        text = "Δt: {:.1f} s".format((x2 - x1) / 1e6)
        try:
            t, y = self._cursor_series(info["kind"])
            ok = np.isfinite(t) & np.isfinite(y)
            t, y = t[ok], y[ok]
            if t.size:
                y1 = y[np.argmin(np.abs(t - x1))]
                y2 = y[np.argmin(np.abs(t - x2))]
                if info["kind"] == "F":
                    text += "   ΔF: {:+.1f} Hz".format(y2 - y1)
                else:
                    # ⚠️ BRANCH-ONLY, and deliberately different from `main`.
                    # Here the dissipation curve already carries D = 2*Gamma/f_res
                    # in units of 1e-6, so the difference IS in ppm and must not
                    # be scaled again. `main` plots a bandwidth in MHz and its
                    # x1e6 turns that into Hz -- a different quantity, under the
                    # same label. Do not reconcile the two lines by cherry-pick;
                    # see _nscale_div for the other half of this divergence.
                    if self._diss_mode == "G":
                        text += "   ΔΓ: {:+.1f} Hz".format(y2 - y1)
                    else:
                        text += "   ΔD: {:+.2f} ppm".format(y2 - y1)
        except Exception:
            pass
        xr, yr = plot.getViewBox().viewRange()
        info["text"].setPos(xr[0] + 0.02 * (xr[1] - xr[0]), yr[1])
        info["text"].setText(text)

    def _build_impedance_curves(self):
        """(Re)create everything drawn in the two impedance panels.

        ⚠️ The ONE place that builds them. There used to be two identical
        copies, in start() and in clear(), and start() calls clear() right
        after its own copy has run -- so the clear() version silently won,
        every time, and an edit to the other one had no visible effect at all.

        Conductance is a line: no fit is drawn over it, so nothing has to be
        told apart. The locus is samples with the fitted circle dashed on top,
        which is the whole reason that panel is worth looking at.

        ⚠️ The legend keys are re-added here because PlotItem.clear() takes
        them away: removeItem() calls legend.removeItem() on everything it
        removes, so the legend survives as an empty, invisible box. Measured:
        two entries before clear(), zero after. Starting from clear() every
        time is also what keeps the count at exactly one and two -- adding the
        keys anywhere else would append a duplicate pair per acquisition.
        """
        if self._pltG is None or self._pltSus is None or self._pltLocus is None:
            return

        self._pltG.clear()
        self._pltSus.clear()
        self._pltLocus.clear()

        colour = Constants.plot_color_multi[0]
        self._pltG.plot(pen = pg.mkPen(color = colour,
                                       width = Constants.plot_line_width),
                        name = "measured")
        self._pltSus.plot(pen = pg.mkPen(color = colour,
                                       width = Constants.plot_line_width),
                        name = "measured")
        self._pltLocus.plot(pen = None, symbol = 'o', symbolSize = 3,
                            symbolPen = None, symbolBrush = colour,
                            name = "measured")
        self._pltLocus.plot(pen = pg.mkPen(color = admittanceCircle.FIT_COLOUR,
                                           width = 1, style = QtCore.Qt.DashLine),
                            name = "circle")

        for idx in range(self._overtones_number_all):
            self._pltG_multiline[idx] = self._pltG.plot(
                pen = pg.mkPen(color = Constants.plot_color_multi[idx],
                               width = Constants.plot_line_width))
            self._pltSus_multiline[idx] = self._pltSus.plot(
                pen = pg.mkPen(color = Constants.plot_color_multi[idx],
                               width = Constants.plot_line_width))
            self._pltLocus_multiline[idx] = self._pltLocus.plot(
                pen = None, symbol = 'o', symbolSize = 3, symbolPen = None,
                symbolBrush = Constants.plot_color_multi[idx])
            self._pltLocus_circle[idx] = self._pltLocus.plot(
                pen = pg.mkPen(color = admittanceCircle.FIT_COLOUR, width = 1,
                               style = QtCore.Qt.DashLine))
            self._pltLocus_bounds[idx] = None
            # force a repaint on the next tick: the curves are new
            self._impedance_panel_seq[idx] = None
        if self._pltLocus_framer is not None:
            self._pltLocus_framer.reset()

    def _yrange_freq_diss(self, y_f_min, y_f_max, y_d_min, y_d_max):
        """The vertical axis of the frequency and dissipation panels.

        ⚠️ Off while Constants.plot_reassert_yrange_freq_diss is False, which it
        temporarily is. Reasserting the range on every sweep -- even as plain
        autorange -- undid a manual vertical zoom one sweep after it was made.
        Skipping the call leaves pyqtgraph's own autorange on until the user
        drags, at which point it switches itself off and the zoom stays; AUTO in
        Plot Controls re-enables it on all four panels.
        """
        if not Constants.plot_reassert_yrange_freq_diss:
            return
        self._set_yrange_forced(self._plt2, y_f_min, y_f_max)
        self._set_yrange_forced(self._pltD, y_d_min, y_d_max)

    def _set_yrange_forced(self, plot, y_min, y_max):
        """Apply the padded Y range when Constants.plot_force_yrange is on,
        else autorange. The range is remembered for _reassert_yranges."""
        self._yrange_last[plot] = (y_min, y_max)
        if Constants.plot_force_yrange:
            plot.setYRange(y_min, y_max)
        else:
            plot.enableAutoRange(axis='y', enable=True)

    # -------------------------------------------------------------------------
    # Mode (source) selection, Clear, reference, web check
    # -------------------------------------------------------------------------
    def _source_changed(self):
        """Mode combo changed (Peak Detection / Single / Multiscan): set the
        mode-specific widgets and repopulate the port and overtone combos."""
        # the source can only change while idle
        self._enable_estimator(True)

        # single frequency measurement
        # SINGLE: the overtone combo is the selector
        if self._get_source() == SourceType.serial:
           print(TAG, "Operation mode: {}".format(Constants.app_sources[1]))
           Log.i(TAG, "Operation mode: {}".format(Constants.app_sources[1]))
           self._Overtone_radioBtn_isEnabled(False)
           self.ui.cBox_Speed.setEnabled(True)
           self.ui.cBox_Speed.setVisible(True)
           self._sync_overtone_buttons_from_speed()

        # PEAK DETECTION: no overtone selection, no datalog
        elif self._get_source() == SourceType.calibration:
           print(TAG, "Operation mode:  {}".format(Constants.app_sources[0]))
           Log.i(TAG, "Operation mode:  {}".format(Constants.app_sources[0]))
           self._Overtone_radioBtn_isEnabled(False)
           self.ui.cBox_Speed.setEnabled(False)
           self.ui.cBox_Speed.setVisible(False)

        # MULTISCAN: every overtone shown
        elif self._get_source() == SourceType.multiscan:
            print(TAG, "Operation mode:  {}".format(Constants.app_sources[2]))
            Log.i(TAG, "Operation mode:  {}".format(Constants.app_sources[2]))
            self._Overtone_radioBtn_isEnabled(True)

            self.ui.radioBtn_F0.setChecked(True)
            self.ui.radioBtn_F3.setChecked(True)
            self.ui.radioBtn_F5.setChecked(True)
            self.ui.radioBtn_F7.setChecked(True)
            self.ui.radioBtn_F9.setChecked(True)
            self._sync_overtone_buttons_from_radios()
            self.ui.cBox_Speed.setEnabled(False)
            self.ui.cBox_Speed.setVisible(False)

        self.ui.cBox_Port.clear()
        self.ui.cBox_Speed.clear()

        source = self._get_source()
        ports = self.worker.get_source_ports(source)
        speeds = self.worker.get_source_speeds(source)

        if ports is not None:
            self.ui.cBox_Port.addItems(ports)

        # the overtone combo (calibrated frequencies) exists in Single only;
        # the last item, the fundamental, is selected
        if self._get_source() == SourceType.serial:
            self.ui.cBox_Speed.addItems(speeds)
            self.ui.cBox_Speed.setCurrentIndex(len(speeds) - 1)

    def _get_source(self):
        """The selected mode: SourceType.calibration (Peak Detection),
        .serial (Single) or .multiscan; the combo index is the enum value."""
        return SourceType(self.ui.cBox_Source.currentIndex())

    # PeakFrequencies.txt reader (one implementation, common/runtimeFiles.py)
    load_frequencies_file = staticmethod(runtimeFiles.load_frequencies_file)

    def clear(self):
        """Clear: empty the worker buffers and recreate every curve and
        legend of the current mode. No-op until the first valid sample."""
        # new line objects, or a wiped panel: the next tick redraws
        self._plot_dirty = True
        support = self.worker.get_d1_buffer()
        if support.any:
            if str(support[0])!='nan':
                print(TAG, "All Plots Cleared!", end='\r')
                self._update_sample_size()
                self._plt2.clear()
                self._pltD.clear()
                self._plt4.clear()
                self._plt0.clear()

                # PlotItem.clear() deleted the curves: create them again
                if self._get_source() == SourceType.serial:
                    overtone_selected = self._overtones_number_all - self.ui.cBox_Speed.currentIndex() - 1
                    self._plt2_line = self._plt2.plot(pen = pg.mkPen(color = Constants.plot_color_multi[overtone_selected],
                                                                     width = Constants.plot_line_width))
                    self._pltD_line = self._pltD.plot(pen = pg.mkPen(color = Constants.plot_color_multi_diss[overtone_selected],
                                                                     width = Constants.plot_line_width))
                    self._plt0_line = self._plt0.plot(pen=self._curve_color(), width = Constants.plot_line_width)

                elif self._get_source() == SourceType.multiscan:
                    for idx in range(self._overtones_number_all):
                        self._plt2_multiline[idx] = self._plt2.plot(pen = pg.mkPen(color = Constants.plot_color_multi[idx],
                                                                                   width = Constants.plot_line_width))
                        self._pltD_multiline[idx] = self._pltD.plot(pen = pg.mkPen(color = Constants.plot_color_multi_diss[idx],
                                                                                   width = Constants.plot_line_width))
                        self._plt0_multiline[idx] = self._plt0.plot(pen = Constants.plot_color_multi[idx])

                    # impedance panel: cleared and rebuilt with the
                    # others, so Clear leaves the whole GUI in one consistent
                    # state instead of freezing the right panel on the last sweep
                    self._build_impedance_curves()

                self._plt4_line = self._plt4.plot(pen=self._curve_color())
                self._autoscale_plot_all(boolean = True)

                if (self._get_source() == SourceType.multiscan):
                    self._update_legend()
                elif (self._get_source() == SourceType.serial):
                    self._update_legend_single()

    def _toggle_reference(self):
        """SET REF / UNSET REF button. reference() may decline to set (no
        valid data yet), so the label follows the actual _reference_flag."""
        if self._reference_flag:
            self.reference_not()
        else:
            self.reference()
        self._update_reference_button()

    def _update_reference_button(self):
        """Reference button label from _reference_flag."""
        self.ui.pButton_Reference.setText(
            "UNSET REF" if self._reference_flag else "SET REF")

    def reference(self):
        """SET REF: store the newest F and D (per overtone in multiscan) as
        the reference subtracted from the curves. Nothing is cleared."""
        import numpy as np

        # a manual reference replaces the automatic one still pending
        self._auto_reference_pending = False

        # SINGLE: the newest valid sample
        # ---------------------------------------------------------------------
        if self._get_source() == SourceType.serial:
            support = self.worker.get_d1_buffer()
            if support.any:
                if str(support[0])!='nan':
                    ref_vector1 = [c for c in self.worker.get_d1_buffer() if ~np.isnan(c)]
                    ref_vector2 = [c for c in self.worker.get_d2_buffer() if ~np.isnan(c)]
                    self._reference_value_frequency = ref_vector1[0]
                    self._reference_value_dissipation = ref_vector2[0]
                    self._reference_flag = True
                    print(TAG, "Reference set!     ", end='\r')

        # MULTISCAN: buffer[0] (the newest sample) of every overtone
        # ---------------------------------------------------------------------
        elif self._get_source() == SourceType.multiscan:
            print(TAG, "Reference set!     ", end='\r')
            self._reference_flag = True

            for idx in range(self._overtones_number_all):
                frequency_reference = self.worker.get_F_values_buffer(idx)
                self._reference_value_frequency_array[idx] = frequency_reference[0]
            for idx in range(self._overtones_number_all):
                dissipation_reference = self.worker.get_D_values_buffer(idx)
                self._reference_value_dissipation_array[idx] = dissipation_reference[0]

    def _auto_reference_step(self):
        """Automatic SET REF of a multiscan run (Constants.multiscan_auto_reference).

        Called on every drawing tick after the warm-up while pending: each
        overtone not yet referenced takes its newest F and D (buffer[0], the
        same sample reference() takes) as soon as both are finite. A NaN is
        never stored -- it would blank that overtone's curve for the whole run
        -- so an overtone discarded by Peak Detection, or with no measurable
        band on its first sweep, simply waits. Pending ends when every overtone
        has one; SET REF or UNSET REF pressed meanwhile cancels it.
        Observable: one System Log line per overtone referenced.
        """
        if not self._auto_reference_pending:
            return
        for idx in range(self._overtones_number_all):
            if idx in self._auto_reference_done:
                continue
            f_buf = self.worker.get_F_values_buffer(idx)
            d_buf = self.worker.get_D_values_buffer(idx)
            if len(f_buf) == 0 or len(d_buf) == 0:
                continue
            f_ref, d_ref = float(f_buf[0]), float(d_buf[0])
            if not (np.isfinite(f_ref) and np.isfinite(d_ref)):
                continue
            self._reference_value_frequency_array[idx] = f_ref
            self._reference_value_dissipation_array[idx] = d_ref
            self._auto_reference_done.add(idx)
            self._reference_flag = True
            message = ("Reference set automatically on {} at sweep {}: "
                       "F = {:.1f} Hz, D = {:.3f} ppm".format(
                           Constants.name_legend[idx], self._ser_control, f_ref, d_ref))
            print(TAG, message)
            Log.i(TAG, message)
        if len(self._auto_reference_done) >= self._overtones_number_all:
            self._auto_reference_pending = False
        self._update_reference_button()

    def reference_not (self):
        """Unset the reference: the curves go back to absolute values.

        ⚠️ **It used to call clear(), and that was hiding a defect rather than
        undoing anything.** The four `_reference_value_*` holders were never
        reset here, and all four draw sites subtract them **unconditionally** --
        none of them tests `_reference_flag`. So unsetting lowered the flag,
        wiped the panels, and redrew exactly the same offset curves from the
        same buffers. What looked like a reset was the wipe.

        ⚠️ And clearing is not what the operator asked for: the run is still
        going and the history on screen is the measurement. `reference()` does
        not clear either; the pair is symmetric.
        """
        print(TAG, "Reference reset!   ", end='\r')
        self._reference_flag = False
        self._auto_reference_pending = False

        # what actually unsets the reference. Same values and same shapes as
        # start() uses, so a run that never had a reference and one that had it
        # removed are in the same state.
        self._reference_value_frequency = 0
        self._reference_value_dissipation = 0
        self._reference_value_frequency_array = [0, 0, 0, 0, 0]
        self._reference_value_dissipation_array = [0, 0, 0, 0, 0]

    def internet_on(self):
       """True when https://openqcm.com/ answers within 2 s."""
       from urllib.request import urlopen
       try:
           url = "https://openqcm.com/"
           urlopen(url, timeout = 2)
           return True
       except:
           return False

    def get_web_info(self, autoMode):
        """Compare Constants.app_version with the version published on the
        openQCM website (an HTML table read with pandas) and say when a newer
        one exists. autoMode True = start-up check, pop-up only for an update;
        False = Help > Software, always answers. Silent when offline."""
        html_address_next_version = 'https://openqcm.com/shared/next/openqcm_next_software_version.html'

        import pandas as pd
        self._internet_connected = self.internet_on()

        if self._internet_connected:

            labelweb2 = 'ONLINE'
            print (TAG,'Checking your internet connection {} '.format(labelweb2))

            # row 1 of the table: software version, firmware version
            data_frame_table = pd.read_html(html_address_next_version)
            software_version = data_frame_table[0].iloc[1][0]
            firmware_version = data_frame_table[0].iloc[1][1]

            if (software_version != Constants.app_version):

                print ("SOFTWARE UPDATE")
                PopUp.info_not_blocking_rtf(self, "UPDATE SOFTWARE",
                                            "Update Software new version " + str(software_version) + "<br>" + "<br>" +
                                            "Please visit the openQCM Webpage and download the latest version of the opeQCM python software" + "<br>" + "<br>" +
                                            "<a href='https://openqcm.com/openqcm-next-software/'>openQCM NEXT Software webpage</a>")

            elif (software_version == Constants.app_version):
                if (autoMode == True):
                    print ("openQCM Next python software version " + str(Constants.app_version))
                else:
                    print ("openQCM Next python software version " + str(Constants.app_version))
                    PopUp.info_not_blocking_rtf(self, "Software Information",
                                                "Software Version " +  str(Constants.app_version) + "<br>"
                                                "openQCM Next most recent software. " + "<br>"  + "<br>"
                                                "For more info please visit " + "<br>"
                                                "<a href='https://openqcm.com/openqcm-next-software/'>openQCM NEXT Software webpage</a>"
                                                )

        else:
            labelweb2 = 'OFFLINE'
            print (TAG,'Checking your internet connection {} '.format(labelweb2))

    def _open_tec_current_view(self):
        """Tools > Tec Current: the TEC drive current, live (ui/tecCurrentView.py)."""
        from openQCM.ui.tecCurrentView import TecCurrentDialog

        if self._tec_current_view is not None:
            self._tec_current_view.raise_()
            self._tec_current_view.activateWindow()
            return
        dialog = TecCurrentDialog(theme_name=self._theme, parent=self)
        dialog.destroyed.connect(self._forget_tec_current_view)
        self._tec_current_view = dialog
        dialog.show()

    def _forget_tec_current_view(self, *_args):
        self._tec_current_view = None

    def _close_tec_current_view(self):
        dialog = self._tec_current_view
        self._tec_current_view = None
        if dialog is None:
            return
        try:
            dialog.close()
        except RuntimeError:
            pass

    def _update_tec_current_view(self):
        """Hand the window the TEC-current buffers; called from _update_plot."""
        dialog = self._tec_current_view
        if dialog is None:
            return
        try:
            dialog.update_plot(self.worker.get_t3_buffer(),
                               self.worker.get_data_current_tec_buffer(),
                               start_time=self.start_time)
        except (AttributeError, RuntimeError) as e:
            Log.d(TAG, "Tec Current view not updated: {}".format(e))