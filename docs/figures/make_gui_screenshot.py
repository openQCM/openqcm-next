"""
Regenerate screenshot_multiscan.png, the main window in README.md, from a RECORDED run.

No instrument and no serial port. The run of 2026-09-11 (board 1920, 5 MHz crystal, TEC
at 25 degC), the measurement of Figs. 4 and 5 of the README, is replayed in the real Worker
and MainWindow from its start in air to 10 min after the change to water; the time axes show
the last 20 min, the shifts are not divided by n:

    datalog rows, raw sweeps -> queues -> Worker -> MainWindow

- F and D: the datalog of the amplitude method, the one main publishes. Its
  "Dissipation" column is the band 0.3 dB below the peak / 1e6; the window shows it in Hz.
- F and D are SMOOTHED for display. In air and in water separately: running median, which
  drops the isolated jumps, then running mean. Then a Gaussian over the whole trace rounds
  the passage from air to water, which takes one or two rows in the datalog and about 2 min
  here. The levels are the measured ones; neither the noise of the instrument nor the speed
  of the change is to be read from this image.
- Amplitude curves: the raw sweeps saved in water at 12:57, minus the baseline fitted on the
  wide sweep of the same run.

It prints the shifts of the readout cards next to those of the sweeps in water of Fig. 5.

Input: the folder of the run, the one make_readme_figures.py takes: the datalog
2026-09-11_12-14-42_multi_amplitude.csv, Calibration_5MHz.txt and the sweeps air_*/ and wat_*/.

    cd software
    python ../docs/figures/make_gui_screenshot.py <dump directory> [output.png]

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
DATA = os.path.abspath(sys.argv[1])
OUT = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else os.path.join(HERE, "screenshot_multiscan.png")
sys.path.insert(0, SOFTWARE)

import numpy as np                                        # noqa: E402

RUN = "2026-09-11_12-14-42"      # START, local time
REFERENCE = "12:50:05"           # in air; the first row in water is 12:52:47
END = "13:02:47"                 # 10 min after it
VIEW_S = 20 * 60                 # time shown, up to the last row
SMOOTH_ROWS = 31                 # rows of the running median and mean, about 9 s each
PASSAGE_ROWS = 5                 # standard deviation of the Gaussian that rounds the passage, rows
BOARD = "1920"
SIZE = (1600, 1120)              # high enough for the five entries of the legends
N = [1, 3, 5, 7, 9]


def load_run():
    """The rows up to END: clock time, epoch (s), temperature, F (Hz) and D (band / 1e6) of the five overtones."""
    with open(os.path.join(DATA, RUN + "_multi_amplitude.csv")) as handle:
        rows = [r for r in csv.DictReader(handle) if r["Time"] < END]
    first = time.mktime(time.strptime(rows[0]["Date"] + rows[0]["Time"], "%Y-%m-%d%H:%M:%S"))
    for r in rows:
        f = np.array([float(r["Frequency_%d" % i]) for i in range(5)])
        d = np.array([float(r["Dissipation_%d" % i]) for i in range(5)])
        epoch = first + float(r["Relative_time"]) - float(rows[0]["Relative_time"])
        yield r["Time"], epoch, float(r["Temperature"]), f, d


def smooth(values):
    """One trace for display: running median and mean before and after its largest step, then a Gaussian over it all."""
    half = SMOOTH_ROWS // 2
    step = int(np.argmax(np.abs(np.diff(values)))) + 1
    parts = []
    for part in (values[:step], values[step:]):
        for average in (np.median, np.mean):
            part = np.array([average(part[max(0, k - half):k + half + 1]) for k in range(len(part))])
        parts.append(part)
    reach = 4 * PASSAGE_ROWS
    weights = np.exp(-0.5 * (np.arange(-reach, reach + 1) / PASSAGE_ROWS) ** 2)
    return np.convolve(np.pad(np.concatenate(parts), reach, mode="edge"), weights / weights.sum(), mode="valid")


def sweep_means(medium, baseline):
    """F (Hz) and D (band / 1e6) of the five overtones, mean of the three sweeps: the markers of Fig. 5 before the
    difference from air. Same chain as chain() in make_readme_figures.py."""
    from openQCM.core import resonance
    from openQCM.core.constants import Constants as C
    values = []
    for k in range(3):
        for n in N:
            f, mag, _ = np.loadtxt(os.path.join(DATA, "%s_%d" % (medium, k), "%d.txt" % n), unpack=True)
            smooth = resonance.savitzky_golay(mag - np.polyval(baseline, f), window_size=C.SG_WINDOW_SIZE, order=C.SG_order)
            fine, fit = resonance.spline_fit(f, smooth, C.SPLINE_FACTOR, int(f[-1] - f[0]) + 1)
            band = resonance.find_peak_and_band(fine, fit, C.THRESHOLD_DB)
            values.append((band.peak_frequency, resonance.amplitude_dissipation(band)))
    return np.array(values).reshape(3, len(N), 2).mean(axis=0).T


def main():
    work = tempfile.mkdtemp(prefix="openqcm_screenshot_")
    os.makedirs(os.path.join(work, "openQCM"))
    os.makedirs(os.path.join(work, "logged_data"))
    shutil.copy(os.path.join(SOFTWARE, "openQCM", "config.txt"), os.path.join(work, "openQCM"))
    run = list(load_run())
    traces = [np.apply_along_axis(smooth, 0, np.array([r[k] for r in run])) for k in (3, 4)]
    run = [r[:3] + (f, d) for r, f, d in zip(run, *traces)]
    survey_f, survey_mag, _ = np.loadtxt(os.path.join(DATA, "Calibration_5MHz.txt"), unpack=True)
    # zero of the amplitude axis: the peak of the wide sweep near each resonance
    peaks = []
    for f in run[0][3]:
        near = np.abs(survey_f - f) < 20e3
        peaks.append(survey_f[near][np.argmax(survey_mag[near])])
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
    from openQCM.core.constants import Constants, SourceType
    worker_module.Queue = queue.Queue
    worker_module.time = lambda: clock[0]
    worker_module.localtime = lambda *a: time.localtime(*(a or (clock[0],)))
    multiscan_module.MultiscanProcess._is_port_available = lambda self, *a: True
    window_module.MainWindow.get_web_info = lambda self, *a: None

    win = window_module.MainWindow()
    app.setStyle("Fusion")                                # after the window, as in app.py
    win.setAttribute(QtCore.Qt.WA_DontShowOnScreen, True)
    win.resize(*SIZE)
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
    win._show_board_serial(BOARD)
    win.start()
    win._timer_plot.stop()                                # ticks are given by hand below

    process = win.worker._acquisition_process
    send = process._parser6
    baseline = np.polyfit(survey_f, survey_mag, Constants.BASELINE_POLY_ORDER)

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
        f, mag, phase = np.loadtxt(os.path.join(DATA, "wat_0", "%d.txt" % n), unpack=True)
        process.elaborate_ampli_phase_multi(i, baseline, f, mag, phase)

    for row, (hour, epoch, temperature, f, d) in enumerate(run):
        clock[0] = epoch
        stamps = [int(epoch * 1e6)] * len(N)
        send.add_F_multi([stamps, list(f)])
        send.add_D_multi([stamps, list(d)])
        send.add5([stamps[-1], temperature, len(N) - 1, True, list(f), list(d)])
        status(Constants.environment + row)
        if hour == REFERENCE:
            win._toggle_reference()
    last = run[-1][1] * 1e6
    for plot in (win._plt2, win._pltD, win._plt4):
        plot.setXRange(last - VIEW_S * 1e6, last, padding=0.02)
    win._plt4.setYRange(run[-1][2] - 0.1, run[-1][2] + 0.1, padding=0)    # the temperature in the middle of its plot
    for _ in range(5):
        app.processEvents()

    image = win.grab().toImage()
    if image.width() != SIZE[0]:
        image = image.scaled(SIZE[0], SIZE[1], QtCore.Qt.IgnoreAspectRatio, QtCore.Qt.SmoothTransformation)
    image.setDevicePixelRatio(1.)
    print("wrote", OUT, image.save(OUT))
    f_air, d_air = sweep_means("air", baseline)
    f_water, d_water = sweep_means("wat", baseline)
    f, d = run[-1][3:]
    for i, n in enumerate(N):
        print("n = %d: window dF %7.1f Hz, dD %6.1f Hz; sweeps of Fig. 5 %7.1f Hz, %6.1f Hz" % (
            n, f[i] - win._reference_value_frequency_array[i], (d[i] - win._reference_value_dissipation_array[i]) * 1e6,
            f_water[i] - f_air[i], (d_water[i] - d_air[i]) * 1e6))
    sys.stdout.flush()
    shutil.rmtree(work, ignore_errors=True)
    os._exit(0)                                           # no board to stop, no child to join


if __name__ == "__main__":
    main()
