"""
Regenerate screenshot_multiscan.png, the main window in README.md, with SIMULATED data.

No instrument and no serial port. The sweeps of a 5 MHz crystal going from air to
water are computed from a model and handed to the real processing and the real window:

    model sweep -> MultiscanProcess.elaborate_multi() -> queues -> Worker -> MainWindow

so the curves, the averages and the readouts are what the software makes of those
sweeps. Only the acquisition loop is not run, and the clock is simulated.

The model: a Butterworth-Van Dyke crystal (C0, C1 and L of the constants below) in
series with R17, read as 20 log10 |V_A / V_in|. From air to water every overtone
moves by the Kanazawa-Gordon shift, -df = d(Gamma) = 674 Hz * sqrt(n), 25 degC.

    cd software
    python ../docs/figures/make_gui_screenshot.py [output.png]

It works in a temporary folder: config.txt, the peak files, logged_data/ and the
saved preferences of the user are not touched. Run it on a normal desktop session
(the offscreen platform of Qt has no fonts); the window is not shown.
"""

import os
import queue
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SOFTWARE = os.path.normpath(os.path.join(HERE, "..", "..", "software"))
OUT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(HERE, "screenshot_multiscan.png")
sys.path.insert(0, SOFTWARE)

import numpy as np                                        # noqa: E402

# ---- the model ----
N = np.array([1, 3, 5, 7, 9])
F_AIR = np.array([5003200., 14983900., 24966400., 34947700., 44930900.])   # Hz
GAMMA_AIR = np.array([65., 78., 108., 159., 204.])                         # Hz
KG_WATER = 674.                 # Hz, times sqrt(n)
C0, L1 = 8e-12, 30.7e-3         # F, H (the same L on every overtone)
R17 = 52.3                      # ohm
NOISE_DB = 0.02
CYCLE_S = 3.3                   # five overtones
AIR_S, TOTAL_S, REFERENCE_S = 180., 540., 60.
WARM_UP = 8                     # Constants.environment


def loading(t):
    """0 in air, 1 in water: the filling takes seconds, then a small settling."""
    dt = t - AIR_S
    return 0. if dt < 0 else (1. - np.exp(-dt / 5.)) * (1. + 0.02 * np.exp(-dt / 60.))


def divider(f, i, t):
    """Complex V_A / V_in of overtone index i at time t; i None = C0 alone."""
    w = 2 * np.pi * f
    y = 1j * w * C0
    if i is not None:
        shift = KG_WATER * np.sqrt(N[i]) * loading(t)
        f0 = F_AIR[i] - shift - 0.15 * N[i] * t / 60.
        y = y + 1. / (4 * np.pi * L1 * ((GAMMA_AIR[i] + shift) + 1j * (f - f0)))
    return R17 / (1. / y + R17)


def main():
    work = tempfile.mkdtemp(prefix="openqcm_screenshot_")
    os.makedirs(os.path.join(work, "openQCM"))
    os.makedirs(os.path.join(work, "logged_data"))
    shutil.copy(os.path.join(SOFTWARE, "openQCM", "config.txt"), os.path.join(work, "openQCM"))
    peaks = np.round(F_AIR / 500.) * 500.                 # Peak Detection has a 500 Hz step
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

    # no child process, no port, simulated clock
    import multiprocessing
    multiprocessing.Process.start = lambda self: None
    multiprocessing.Process.is_alive = lambda self: True
    from time import time as real_time
    clock = [real_time()]
    import openQCM.core.worker as worker_module
    import openQCM.processors.Multiscan as multiscan_module
    import openQCM.ui.mainWindow as window_module
    from openQCM.core.constants import Constants, SourceType
    worker_module.Queue = queue.Queue
    worker_module.time = multiscan_module.time = lambda: clock[0]
    multiscan_module.MultiscanProcess._is_port_available = lambda self, *a: True
    window_module.MainWindow.get_web_info = lambda self, *a: None
    assert Constants.environment == WARM_UP

    win = window_module.MainWindow()
    app.setStyle("Fusion")                                # after the window, as in app.py
    win.setAttribute(QtCore.Qt.WA_DontShowOnScreen, True)
    win.resize(1600, 1000)
    win.show()

    # what Connect does to the window, without a board
    win._serial_lock = None
    win._serial_connected, win._connected_port = True, "Simulated data"
    win.ui.cBox_Source.setCurrentIndex(SourceType.multiscan.value)
    win.ui.cBox_Port.clear()
    win.ui.cBox_Port.addItem("Simulated data")
    win.ui.pButton_Connect.setText("Disconnect")
    win.ui.pButton_Connect.setProperty("connected", True)
    win.ui.pButton_Connect.style().unpolish(win.ui.pButton_Connect)
    win.ui.pButton_Connect.style().polish(win.ui.pButton_Connect)
    win.ui.cBox_Port.setEnabled(False)
    win.ui.pButton_Refresh.setEnabled(False)
    win.ui.pButton_Start.setEnabled(True)
    win.ui.pButton_Tswitch_ON.setEnabled(True)
    win._Temperature_Setting_isEnabled(True)
    win.start()
    win._timer_plot.stop()                                # ticks are given by hand below

    process = win.worker._acquisition_process
    process._last_overtone_in_cycle = len(N) - 1
    process._err1 = process._err2 = 0
    rng = np.random.default_rng(1)
    center = list(F_AIR)
    t0, k = clock[0], 0
    referenced = False
    while k * CYCLE_S < TOTAL_S:
        for i in range(len(N)):
            t = k * CYCLE_S + (i + 1) * CYCLE_S / len(N)
            clock[0] = t0 + t
            start = int(center[i]) - Constants.LEFT
            f = np.arange(start, start + Constants.LEFT + Constants.RIGHT + 1, dtype=float)
            h = divider(f, i, t)
            mag = 20 * np.log10(np.abs(h)) + rng.normal(0, NOISE_DB, f.size)
            ends = 20 * np.log10(np.abs(divider(f[[0, -1]], None, t)))      # C0 alone, a straight line here
            slope = (ends[1] - ends[0]) / (f[-1] - f[0])
            baseline = [slope, ends[0] - slope * f[0]]
            phase = np.abs(np.degrees(np.angle(h)))
            process.elaborate_multi(k, i, baseline, f, f.size, mag, phase, rng.normal(25., 0.004),
                                    Constants.SG_WINDOW_SIZE, f.size, Constants.SPLINE_FACTOR, t)
            process.elaborate_ampli_phase_multi(i, baseline, f, mag, phase)
            process._parser6.add6([process._err1, process._err2, k, 0, i, Constants.STATUS_CONTROL_ACTIVE_HIGH, 0])
            process._err1 = process._err2 = 0
            center[i] = process.freq_res_current_array[i]
        win._update_plot()
        if not referenced and k * CYCLE_S > REFERENCE_S:
            win._toggle_reference()
            win._set_nscale(True)
            referenced = True
        k += 1
    win._update_plot()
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
