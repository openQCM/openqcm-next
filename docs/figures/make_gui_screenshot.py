"""
Regenerate screenshot_multiscan.png, the main window in README.md, from a RECORDED run.

No instrument and no serial port. The run of 2024-05-29 (5 MHz crystal, TEC at 25 degC,
board not recorded), from its start in air to 10 min after the change to water, is
replayed in the real Worker and MainWindow; the time axes show the last 20 min:

    datalog rows, raw sweeps -> queues -> Worker -> MainWindow

- F and D: the datalog of that day, rows as recorded. It holds the maximum of G and its half
  bandwidth Gamma, in MHz under the name "Dissipation", so the window is set to that method
  ("argmax"), not to the default phase-shifted Lorentzian; D = 2 Gamma / F. The version of
  2024 used an approximate formula for G and the left half only: in water its values are
  1.17 to 1.33 times the Gamma the program finds today on the same sweeps.
- Conductance, susceptance and admittance locus: the raw sweeps saved in water at 15:01,
  through the impedance chain of the program. Of the sweeps in a liquid in this repository,
  those of this run have the admittance locus closest to a circle.
- Amplitude curves: the same sweeps. The wide sweep of this run was not kept, so the baseline
  is the straight line through the two ends of the sweep in air of the same overtone.

Input: research/glucose-2024-05-29/data/, in this repository.

    cd software
    python ../docs/figures/make_gui_screenshot.py [output.png]

It works in a temporary folder: config.txt, the peak files, logged_data/ and the
saved preferences of the user are not touched. Run it on a normal desktop session
(the offscreen platform of Qt has no fonts); the window is not shown.
"""

import csv
import os
import queue
import shutil
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
SOFTWARE = os.path.normpath(os.path.join(HERE, "..", "..", "software"))
DATA = os.path.normpath(os.path.join(HERE, "..", "..", "research", "glucose-2024-05-29", "data"))
OUT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(HERE, "screenshot_multiscan.png")
sys.path.insert(0, SOFTWARE)

import numpy as np                                        # noqa: E402

DATALOG = "2024-May-29_14-21-38_multi_.csv"
RUN = "2024-05-29_14-21-38"      # START, local time
REFERENCE = "14:56:54"           # in air; the first row in water is 14:57:38
END = "15:07:38"                 # 10 min after it
VIEW_S = 20 * 60                 # time shown, up to the last row
AIR, WATER = "air_02", "water_00"
N = [1, 3, 5, 7, 9]


def load_run():
    """The rows up to END: clock time, epoch (s), temperature, F (Hz) and D (ppm) of the five overtones."""
    with open(os.path.join(DATA, DATALOG)) as handle:
        rows = [r for r in csv.DictReader(handle) if r["Time"] < END]
    first = time.mktime(time.strptime(rows[0]["Date"] + rows[0]["Time"], "%Y-%m-%d%H:%M:%S"))
    for r in rows:
        f = np.array([float(r["Frequency_%d" % i]) for i in range(5)])
        gamma = np.array([float(r["Dissipation_%d" % i]) for i in range(5)]) * 1e6
        epoch = first + float(r["Relative_time"]) - float(rows[0]["Relative_time"])
        yield r["Time"], epoch, float(r["Temperature"]), f, 2 * gamma / f * 1e6


def main():
    work = tempfile.mkdtemp(prefix="openqcm_screenshot_")
    os.makedirs(os.path.join(work, "openQCM"))
    os.makedirs(os.path.join(work, "logged_data"))
    shutil.copy(os.path.join(SOFTWARE, "openQCM", "config.txt"), os.path.join(work, "openQCM"))
    run = list(load_run())
    dumps = np.load(os.path.join(DATA, "sweep_raw_2024-05-29.npz"))
    peaks = np.round(run[0][3] / 500.) * 500.             # Peak Detection has a 500 Hz step
    for name in ("PeakFrequencies.txt", "PeakFrequenciesRT.txt"):
        np.savetxt(os.path.join(work, "openQCM", name), np.column_stack([peaks, peaks]))
    os.chdir(work)

    from PyQt5 import QtCore, QtWidgets
    QtWidgets.QApplication.setAttribute(QtCore.Qt.AA_EnableHighDpiScaling, True)
    app = QtWidgets.QApplication([])

    # the saved theme of the user is neither read nor written
    real_settings = QtCore.QSettings
    real_settings.setPath(real_settings.IniFormat, real_settings.UserScope, work)
    QtCore.QSettings = lambda *a: real_settings(real_settings.IniFormat, real_settings.UserScope, "openQCM", "screenshot")

    # no child process, no port, the clock of the run
    import multiprocessing
    multiprocessing.Process.start = lambda self: None
    multiprocessing.Process.is_alive = lambda self: True
    start = time.mktime(time.strptime(RUN, "%Y-%m-%d_%H-%M-%S"))
    clock = [start]
    import openQCM.core.worker as worker_module
    import openQCM.processors.Multiscan as multiscan_module
    import openQCM.ui.mainWindow as window_module
    from openQCM.core import resonance
    from openQCM.core.constants import Constants, SourceType
    worker_module.Queue = queue.Queue
    worker_module.time = lambda: clock[0]
    worker_module.localtime = lambda *a: time.localtime(*(a or (clock[0],)))
    multiscan_module.MultiscanProcess._is_port_available = lambda self, *a: True
    window_module.MainWindow.get_web_info = lambda self, *a: None

    win = window_module.MainWindow()
    app.setStyle("Fusion")                                # after the window, as in app.py
    win.setAttribute(QtCore.Qt.WA_DontShowOnScreen, True)
    win.resize(1600, 1000)
    win.show()

    # what Connect does to the window, without a board
    win._serial_lock = None
    win._serial_connected, win._connected_port = True, "Recorded data"
    win.ui.cBox_Source.setCurrentIndex(SourceType.multiscan.value)
    win.ui.cBox_Port.clear()
    win.ui.cBox_Port.addItem("Recorded data")
    win.ui.pButton_Connect.setText("Disconnect")
    win.ui.pButton_Connect.setProperty("connected", True)
    win.ui.pButton_Connect.style().unpolish(win.ui.pButton_Connect)
    win.ui.pButton_Connect.style().polish(win.ui.pButton_Connect)
    win.ui.cBox_Port.setEnabled(False)
    win.ui.pButton_Refresh.setEnabled(False)
    win.ui.pButton_Start.setEnabled(True)
    win.ui.pButton_Tswitch_ON.setEnabled(True)
    win._Temperature_Setting_isEnabled(True)
    win.ui.cBox_Estimator.setCurrentIndex(win.ui.cBox_Estimator.findData("argmax"))
    win.start()
    win._timer_plot.stop()                                # ticks are given by hand below

    process = win.worker._acquisition_process
    send = process._parser6

    def status(k):
        send.add6([0, 0, k, 0, len(N) - 1, Constants.STATUS_CONTROL_ACTIVE_HIGH, 0])
        win._update_plot()

    # warm-up: no averages yet
    empty = [np.nan] * len(N)
    for k in range(Constants.environment):
        clock[0] = start + (k + 1) * (run[0][1] - start) / (Constants.environment + 1)
        stamps = [int(clock[0] * 1e6)] * len(N)
        send.add_F_multi([stamps, empty])
        send.add_D_multi([stamps, empty])
        status(k)

    for i, n in enumerate(N):
        f, mag, phase = dumps["%s/%d" % (AIR, n)].T
        ends = np.r_[0:300, f.size - 300:f.size]
        baseline = np.polyfit(f[ends], mag[ends], 1)
        f, mag, phase = dumps["%s/%d" % (WATER, n)].T
        process.elaborate_ampli_phase_multi(i, baseline, f, mag, phase)
        # detector voltages, attenuator removed (README of the study)
        v_mag, v_phase = process._impedance_inputs(0.9 + 0.03 * mag - Constants.V_MAG_DECADE_OFFSET, 0.9 + 0.01 * phase,
                                                   Constants.SG_WINDOW_SIZE, f.size)
        band = resonance.analyze_sweep(f, mag - np.polyval(baseline, f), Constants.SG_WINDOW_SIZE, Constants.SG_order,
                                       Constants.SPLINE_FACTOR, f.size, Constants.THRESHOLD_DB)[2]
        print("sweep n = %d: f = %.0f Hz, Gamma = %.0f Hz" % ((n,) + process.impedance_sweep(i, f, v_mag, v_phase, band)))

    for row, (hour, epoch, temperature, f, d) in enumerate(run):
        clock[0] = epoch
        stamps = [int(epoch * 1e6)] * len(N)
        send.add_F_multi([stamps, list(f)])
        send.add_D_multi([stamps, list(d)])
        send.add5([stamps[-1], temperature, len(N) - 1, True, list(f), list(d)])
        status(Constants.environment + row)
        if hour == REFERENCE:
            win._toggle_reference()                       # drops the automatic one of the start
            win._toggle_reference()
    last = run[-1][1] * 1e6
    for plot in (win._plt2, win._pltD, win._plt4):
        plot.setXRange(last - VIEW_S * 1e6, last, padding=0.02)
    for _ in range(5):
        app.processEvents()

    image = win.grab().toImage()
    if image.width() != 1600:
        image = image.scaled(1600, 1000, QtCore.Qt.IgnoreAspectRatio, QtCore.Qt.SmoothTransformation)
    image.setDevicePixelRatio(1.)
    print("wrote", OUT, image.save(OUT))
    for i in range(len(N)):
        print("n = %d: %s" % (N[i], "  ".join("%.1f" % v for v in (
            win.worker.get_F_values_buffer(i)[0] - win._reference_value_frequency_array[i],
            win.worker.get_D_values_buffer(i)[0] - win._reference_value_dissipation_array[i]))))
    sys.stdout.flush()
    shutil.rmtree(work, ignore_errors=True)
    os._exit(0)                                           # no board to stop, no child to join


if __name__ == "__main__":
    main()
