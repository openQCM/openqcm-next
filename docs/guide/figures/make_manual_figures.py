"""
Screenshots of the software manual (docs/guide/manual.html), from SIMULATED data.

No instrument and no serial port. A quartz crystal of 5 MHz is simulated, first in air and
then in water, and its sweeps go through the real program:

    crystal (Butterworth-Van Dyke) -> divider and AD8302 -> ADC counts
        -> MultiscanProcess.elaborate_multi -> queues -> Worker -> MainWindow, datalog

- Half bandwidth in air: about that of the crystal measured on 2026-12-22. Water: the
  Kanazawa-Gordon shift, -714 Hz * sqrt(n) in frequency and the opposite in half bandwidth.
- Noise, drift, temperature and TEC current are invented. No number in these pictures is a
  measurement: they show the program, not the performance of the instrument.
- The wide sweep of Peak Detection is the same crystal with wider resonances, because the
  500 Hz step would miss them; the peaks are found by the code of the program.

    cd software
    python ../docs/guide/figures/make_manual_figures.py [output folder]

It works in a temporary folder: config.txt, the peak files, logged_data/ and the saved
preferences of the user are not touched. Run it on a normal desktop session (the offscreen
platform of Qt has no fonts); no window is shown. About one minute.

Marks and boxes on the pictures use the blue of the interface; the captions in the manual explain the numbers, so
the two must change together.
"""

import glob
import os
import queue
import shutil
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
SOFTWARE = os.path.normpath(os.path.join(HERE, "..", "..", "..", "software"))
OUT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else HERE
sys.path.insert(0, SOFTWARE)

for _name in ("OMP", "OPENBLAS", "MKL", "VECLIB_MAXIMUM"):  # more threads load the computer and save no time
    os.environ[("%s_THREADS" if "MAXIMUM" in _name else "%s_NUM_THREADS") % _name] = "1"
import numpy as np                                        # noqa: E402

PORT = "Simulated instrument"
START = "2026-12-23 10:00:00"    # local time of the simulated START
CYCLE_S = 8.0                    # one cycle of the five overtones
WATER_S = 6 * 60                 # the water arrives this long after START
END_S = 15 * 60
N = np.array([1, 3, 5, 7, 9])
F_AIR = np.array([5000550., 14979340., 24958966., 34937350., 44917144.])
GAMMA_AIR = np.array([25., 27., 50., 72., 111.])          # Hz
KANAZAWA = 714.                  # Hz at 5 MHz, water at 25 degC
L1 = 0.035                       # H, the same for every overtone
C0 = 14e-12                      # F, crystal and leads. Chosen so that in water the phase of n = 3 to 9 stays
                                 # clear of zero: near it the sign of B is ambiguous and the locus breaks
R17 = 52.3                       # ohm, series resistor of the divider
ADC = 3.3 / 4096
NOISE_COUNTS = 0.15              # rms of a point, after the average of the board
BLUE = "#008EC0"                 # accent of the interface, openQCM/ui/theme.py


def counts(f, f_res, gamma, rng, noise=NOISE_COUNTS):
    """ADC counts (magnitude, phase) of a crystal with one resonance, at the frequencies f."""
    from openQCM.core.constants import Constants
    r1 = 4 * np.pi * L1 * gamma
    motional = r1 + 1j * 2 * np.pi * L1 * (f - f_res ** 2 / f)
    total = R17 + 1. / (1. / motional + 2j * np.pi * f * C0)
    v_mag = 0.9 - 0.6 * np.log10(np.abs(total) / R17)
    v_phase = 1.8 - 0.01 * np.abs(np.degrees(np.angle(total)))
    mag = (v_mag + Constants.V_MAG_DECADE_OFFSET) * 2 / ADC
    phase = v_phase * 1.5 / ADC
    return mag + rng.normal(0, noise, f.size), phase + rng.normal(0, noise, f.size)


def state(t):
    """Resonance frequencies and half bandwidths (Hz) at t seconds from START, without noise."""
    wet = 0. if t < WATER_S else 1. - np.exp(-(t - WATER_S) / 20.)
    drift = 1.5 * (1 - np.exp(-t / 400.))
    shift = KANAZAWA * np.sqrt(N) * wet
    return F_AIR - drift * N - shift, GAMMA_AIR + shift


def in_db(mag, phase):
    """The dB and degrees that run() computes from the counts, for the amplitude curves."""
    return (mag * ADC / 2 - 0.9) / 0.03, (phase * ADC / 1.5 - 0.9) / 0.01


def main():
    work = tempfile.mkdtemp(prefix="openqcm_manual_")
    os.makedirs(os.path.join(work, "openQCM"))
    os.makedirs(os.path.join(work, "logged_data"))
    os.makedirs(OUT, exist_ok=True)
    np.savetxt(os.path.join(work, "openQCM", "config.txt"), [25000, 50, 500, 50, 300, 0, 0], fmt="%d")
    for name in ("PeakFrequencies.txt", "PeakFrequenciesRT.txt"):
        np.savetxt(os.path.join(work, "openQCM", name), np.column_stack([F_AIR, F_AIR]))
    os.chdir(work)
    rng = np.random.default_rng(1)

    from PyQt5 import QtCore, QtGui, QtWidgets
    QtWidgets.QApplication.setAttribute(QtCore.Qt.AA_EnableHighDpiScaling, True)
    app = QtWidgets.QApplication([])

    # the saved theme of the user is neither read nor written
    real_settings = QtCore.QSettings
    real_settings.setPath(real_settings.IniFormat, real_settings.UserScope, work)
    QtCore.QSettings = lambda *a: real_settings(real_settings.IniFormat, real_settings.UserScope, "openQCM", "manual")

    # no child process, no port, the clock of the simulated run
    import multiprocessing
    alive = [False]
    multiprocessing.Process.start = lambda self: alive.__setitem__(0, True)
    multiprocessing.Process.is_alive = lambda self: alive[0]
    multiprocessing.Process.terminate = lambda self: alive.__setitem__(0, False)
    multiprocessing.Process.join = lambda self, *a: None
    start = time.mktime(time.strptime(START, "%Y-%m-%d %H:%M:%S"))
    clock = [start]
    import openQCM.core.worker as worker_module
    import openQCM.processors.Calibration as calibration_module
    import openQCM.processors.Multiscan as multiscan_module
    import openQCM.ui.mainWindow as window_module
    from openQCM.common.fileStorage import FileStorage
    from openQCM.core.constants import Constants, SourceType
    from openQCM.ui import popUp
    worker_module.Queue = queue.Queue
    worker_module.time = lambda: clock[0]
    worker_module.localtime = lambda *a: time.localtime(*(a or (clock[0],)))
    multiscan_module.time = lambda: clock[0]
    for cls in (multiscan_module.MultiscanProcess, calibration_module.CalibrationProcess):
        cls.get_ports = staticmethod(lambda: [PORT])
    window_module.MainWindow.get_web_info = lambda self, *a: None
    window_module.MainWindow._reacquire_serial_lock = lambda self: None

    # every window is drawn, none reaches the screen
    def show_hidden(self):
        self.setAttribute(QtCore.Qt.WA_DontShowOnScreen, True)
        self.setVisible(True)

    def settle(n=6):
        for _ in range(n):
            app.processEvents()
            time.sleep(0.02)

    def write(picture, name):
        image = picture.toImage()
        image.setDevicePixelRatio(1.)
        print("wrote", name, image.width(), "x", image.height(), image.save(os.path.join(OUT, name)))

    def canvas(width, height):
        """An empty white picture at the resolution of the screenshots."""
        picture = QtGui.QPixmap(int(width * 2), int(height * 2))
        picture.setDevicePixelRatio(2.)
        picture.fill(QtCore.Qt.white)
        return picture

    def mark(picture, marks, frames=()):
        """Draw rounded frames, then numbered marks. A mark is (number, x of the centre, y)."""
        painter = QtGui.QPainter(picture)
        painter.setRenderHint(QtGui.QPainter.Antialiasing)
        font = QtGui.QFont("Arial")
        font.setPixelSize(15)
        font.setBold(True)
        painter.setFont(font)
        painter.setPen(QtGui.QPen(QtGui.QColor(BLUE), 2.5))
        for frame in frames:
            painter.drawRoundedRect(QtCore.QRectF(frame), 7, 7)
        painter.setBrush(QtCore.Qt.white)
        for number, x, y in marks:
            disc = QtCore.QRectF(x - 12, y - 12, 24, 24)
            painter.drawEllipse(disc)
            painter.drawText(disc, QtCore.Qt.AlignCenter, str(number))
        painter.end()
        return picture

    def save(widget, name, marks=()):
        settle()
        write(mark(widget.grab(), marks), name)

    def place(window, widget, item=None):
        """Rectangle of a widget, or of a plot inside a graphics view, in the coordinates of the window."""
        rect = widget.rect()
        if item is not None:
            rect = widget.mapFromScene(item.sceneBoundingRect()).boundingRect()
        return QtCore.QRect(widget.mapTo(window, rect.topLeft()), rect.size())

    def card(widget, rows):
        """A card of the sidebar with its marks in a white margin on the right, one per (number, widget)."""
        settle()
        picture = canvas(widget.width() + 38, widget.height())
        painter = QtGui.QPainter(picture)
        painter.drawPixmap(0, 0, widget.grab())
        painter.end()
        return mark(picture, [(number, widget.width() + 18, place(widget, child).center().y()) for number, child in rows])

    def side_by_side(pictures, titles, name, gap=22):
        """Pictures in one row, each under its title."""
        size = [(p.width() / p.devicePixelRatio(), p.height() / p.devicePixelRatio()) for p in pictures]
        out = canvas(sum(w for w, _ in size) + gap * (len(size) - 1) + 2, max(h for _, h in size) + 28)
        painter = QtGui.QPainter(out)
        font = QtGui.QFont("Arial")
        font.setPixelSize(14)
        font.setBold(True)
        painter.setFont(font)
        x = 0
        for picture, title, (w, _) in zip(pictures, titles, size):
            painter.drawText(QtCore.QPointF(x + 6, 17), title)
            painter.drawPixmap(QtCore.QPointF(x, 28), picture)
            x += w + gap
        painter.end()
        write(out, name)

    states = []

    def keep_state():
        """Keep the left part of the status bar, with the state and the message."""
        settle()
        states.append(ui.statusBarFrame.grab(QtCore.QRect(0, 0, 560, ui.statusBarFrame.height())))

    boxes = []

    def result_box(parent, title, message):
        box = QtWidgets.QMessageBox(parent)
        box.setIcon(QtWidgets.QMessageBox.Information)
        box.setTextFormat(QtCore.Qt.RichText)
        box.setText(message)
        box.setStandardButtons(QtWidgets.QMessageBox.Ok)
        show_hidden(box)
        boxes.append(box)
    popUp.PopUp.info_exec_rtf = staticmethod(result_box)

    win = window_module.MainWindow()
    app.setStyle("Fusion")                                # after the window, as in app.py
    win.resize(1600, 1000)
    show_hidden(win)
    ui = win.ui
    save(win, "main_window_start.png")
    group = ui.groupConnection
    picture = canvas(group.width() + 38, group.height() + 16)
    painter = QtGui.QPainter(picture)
    painter.drawPixmap(0, 0, group.grab())
    painter.end()
    write(mark(picture, [(1, group.width() + 18, place(group, ui.cBox_Port).center().y())]
               + [(n, place(group, button).center().x(), group.height() + 2)
                  for n, button in ((2, ui.pButton_Refresh), (3, ui.pButton_Connect))]), "serial_connection.png")
    menus = [ui.menuFile, ui.menuView, win._act_theme_light.associatedWidgets()[0], ui.menuTools, ui.menuHelp]
    for menu in menus:
        menu.ensurePolished()
        menu.resize(menu.sizeHint())
    side_by_side([menu.grab() for menu in menus], ["File", "View", "View > Theme", "Tools", "Help"], "menus.png")

    # what Connect does to the window, without a board
    def connect():
        win._serial_lock = None
        win._serial_connected, win._connected_port = True, PORT
        ui.pButton_Connect.setText("Disconnect")
        ui.pButton_Connect.setProperty("connected", True)
        ui.pButton_Connect.style().unpolish(ui.pButton_Connect)
        ui.pButton_Connect.style().polish(ui.pButton_Connect)
        ui.cBox_Port.setEnabled(False)
        ui.pButton_Refresh.setEnabled(False)
        ui.pButton_Start.setEnabled(True)
        ui.pButton_Tswitch_ON.setEnabled(True)
        win._set_status("standby", "Standby")
        win._set_message("connected to {} (exclusive)".format(PORT))
    connect()
    keep_state()

    # ------------------------------------------------------------- Peak Detection
    f_wide = Constants.calibration_readFREQ.astype(float)
    base_mag, base_phase = counts(f_wide, 1e3, 1e9, rng, 0.)
    mag, phase = base_mag.copy(), base_phase.copy()
    for f_res in F_AIR:
        near = np.abs(f_wide - f_res) < 4e5
        m, p = counts(f_wide[near], f_res, 900., rng, 0.)
        mag[near], phase[near] = m, p
    mag += rng.normal(0, 0.6, f_wide.size)
    phase += rng.normal(0, 0.6, f_wide.size)
    wide_mag, wide_phase = in_db(mag, phase)

    win.start()
    win._timer_plot.stop()                                # ticks are given by hand below
    process = win.worker._acquisition_process
    parser = process._parser1
    section = Constants.calib_samples - 1
    for k in range(6):
        parser.add1(wide_mag[:(k + 1) * section])
        parser.add2(wide_phase[:(k + 1) * section])
        parser.add6([0, 0, k, 0, None, None])
        win._update_plot()
    save(win, "peak_detection_running.png")
    keep_state()
    corrected_mag, corrected_phase = process.baseline_correction(f_wide, wide_mag, wide_phase)
    fundamental = process.peak_detection_qcm_fundamental(f_wide, corrected_mag, corrected_phase)
    overtones = process.peak_detection_qcm_overtones(f_wide, corrected_mag, corrected_phase, fundamental)
    peaks = np.concatenate([[fundamental], overtones])
    print("peaks found:", peaks)
    for name in ("PeakFrequencies.txt", "PeakFrequenciesRT.txt"):
        np.savetxt(os.path.join("openQCM", name), np.column_stack([peaks, peaks]))
    FileStorage.TXT_sweeps_save(Constants.csv_calibration_filename, Constants.csv_calibration_export_path,
                                f_wide, wide_mag, wide_phase)
    parser.add1(corrected_mag)
    parser.add2(corrected_phase)
    parser.add5([0, 0])
    win._update_plot()
    keep_state()
    alive[0] = False
    save(boxes[-1], "peak_detection_result.png")
    boxes[-1].close()

    from openQCM.ui import peakDataView, pidControlDialog, tecCurrentView, dataLogView
    from openQCM.ui import rawDataView, impedanceDataView, impedanceFitWindow
    for cls in (peakDataView.PeakDataViewDialog, pidControlDialog.PIDControlDialog, tecCurrentView.TecCurrentDialog,
                dataLogView.DataLogViewDialog, rawDataView.RawDataViewDialog,
                impedanceDataView.ImpedanceDataViewDialog, impedanceFitWindow.ImpedanceFitWindow):
        cls.show = show_hidden
    win._open_peak_data_view()
    win._peak_data_view.resize(1100, 720)
    save(win._peak_data_view, "peak_data_view.png", [(1, 852, 14), (2, 258, 137), (3, 438, 137), (4, 396, 548), (5, 396, 474)])
    win._peak_data_view.close()

    # ----------------------------------------------------------------- Multiscan
    cards = []
    for mode in (SourceType.calibration, SourceType.serial, SourceType.multiscan):
        ui.cBox_Source.setCurrentIndex(mode.value)
        settle()
        rows = [(1, ui.cBox_Source), (2, ui.cBox_Speed), (3, ui.overtoneBtn_F0), (4, ui.cBox_Estimator)]
        cards.append(card(ui.groupSetup, [row for row in rows if row[1].isVisible()]))
    side_by_side(cards, ["Peak Detection", "Single Measurement", "Multiscan Measurement"], "measurement_setup.png")
    ui.cBox_Port.setEnabled(False)
    win.Temperature_Control_ON()
    win.start()
    win._timer_plot.stop()
    process = win.worker._acquisition_process
    slots = process._init_overtone_slots(peaks)
    coeffs = process.baseline_coeffs()
    samples = Constants.argument_default_samples
    process._data_status = Constants.STATUS_CONTROL_ACTIVE_HIGH
    process._err1 = process._err2 = 0                     # set by run(), which is not called here
    began = time.time()

    cycles = int(END_S / CYCLE_S)
    wander = 0.                                           # slow common drift, Hz on the fundamental
    for k in range(cycles):
        wander += rng.normal(0, 0.15)
        windows = process.get_frequencies(samples) if k < Constants.environment else process.get_frequencies_RT(samples)
        for i in slots:
            t = k * CYCLE_S + (i + 1) * CYCLE_S / len(N)
            clock[0] = start + t
            f_res, gamma = state(t)
            axis = windows[3][i]
            mag, phase = counts(axis, f_res[i] + N[i] * wander + rng.normal(0, 0.8 * np.sqrt(N[i])),
                                gamma[i] + rng.normal(0, 0.8 * np.sqrt(N[i])), rng)
            process._current_tec = int(180 + 40 * np.exp(-t / 200.) + rng.normal(0, 4))
            process.elaborate_multi(k, i, coeffs, axis, samples, mag, phase, 25. + rng.normal(0, 0.02),
                                    windows[4][i], windows[6][i], windows[5][i], start)
            process.elaborate_ampli_phase_multi(i, coeffs, axis, *in_db(mag, phase))
            process.set_frequencies_RT(i, process.freq_res_current_array[i])
            process._parser6.add6([process._err1, process._err2, k, 0, i, process._data_status, 0])
            process._err1 = process._err2 = 0
            win._update_plot()
        if k == 3:
            keep_state()
    keep_state()
    print("simulated %d cycles in %.0f s" % (cycles, time.time() - began))
    for i in range(5):
        f = win.worker.get_F_values_buffer(i)
        d = win.worker.get_D_values_buffer(i)
        true_f, true_g = state(END_S)
        print("n=%d  f err %+.1f Hz   Gamma %.0f (true %.0f)" % (
            N[i], f[0] - true_f[i], d[0] * 1e-6 * f[0] / 2, true_g[i]))
    settle()
    frequency, second = [next(g for g in win.findChildren(QtWidgets.QGroupBox) if g.title().startswith(title))
                         for title in ("Frequency (Hz)", "Bandwidth")]
    frames = [place(win, w) for w in (ui.groupConnection, ui.groupSetup, ui.groupTempPID, ui.groupPlotControls)]
    frames += [place(win, ui.lblLogFile).united(place(win, ui.pButton_Start)), place(win, ui.centerTabs.tabBar()),
               place(win, ui.plt, win._plt0), place(win, ui.plt, win._plt4),
               place(win, frequency).united(place(win, ui.pltB)), place(win, second).united(place(win, ui.pltD)),
               place(win, ui.impedancePanel), place(win, ui.statusBarFrame)]
    marks = [(n, f.right() - 22, f.top() + 1) for n, f in enumerate(frames, 1)]
    marks[4] = (5, frames[4].right() - 22, place(win, ui.pButton_Start).center().y())
    marks[5] = (6, frames[5].right(), frames[5].center().y())
    marks[11] = (12, 800, frames[11].center().y())
    write(mark(win.grab(), marks, frames), "main_window.png")
    write(card(ui.groupTempPID, [(1, ui.label_Temperature_state), (2, ui.pButton_TEC_Reset),
                                  (3, ui.doubleSpinBox_Temperature), (4, ui.indicator_temperature)]),
          "temperature_card.png")

    menu = win._plot_menu.build_menu(win._plt2)
    menu.ensurePolished()
    menu.resize(menu.sizeHint())
    write(menu.grab(), "plot_context_menu.png")
    win._toggle_cursors_for(win._plt2, True)
    cursors = win._plot_cursors[win._plt2]
    origin = win.worker.get_time_values_buffer(0)
    origin = np.nanmin(origin[np.isfinite(origin) & (origin > 0)])
    cursors["c1"].setValue(origin + 200e6)
    cursors["c2"].setValue(origin + 680e6)
    save(ui.pltB, "cursors.png")
    win._toggle_cursors_for(win._plt2, False)
    height = states[0].height() / 2
    out = canvas(600, 5 * (height + 6))
    painter = QtGui.QPainter(out)
    for row, picture in enumerate(states):
        painter.drawPixmap(QtCore.QPointF(40, row * (height + 6)), picture)
    painter.end()
    write(mark(out, [(row + 1, 16, row * (height + 6) + height / 2) for row in range(5)]), "status_bar.png")

    win._open_raw_data_view()
    win._open_impedance_data_view()
    win._impedance_fit_plot()
    win._open_tec_current_view()
    win._open_pid_control()
    for dialog, tab in ((win._raw_data_view, 2), (win._impedance_data_view, 2), (win._window_fit, 2)):
        dialog._tabs.setCurrentIndex(tab)
    end = time.time() + 2.5                               # the live windows have their own timers
    while time.time() < end:
        app.processEvents()
        time.sleep(0.02)
    win._update_tec_current_view()
    save(win._raw_data_view, "raw_data_view.png", [(1, 548, 20), (2, 622, 47), (3, 300, 150), (4, 600, 156), (5, 687, 492)])
    save(win._impedance_data_view, "impedance_data_view.png", [(1, 548, 20), (2, 692, 46), (3, 527, 152), (4, 396, 180), (5, 640, 520)])
    save(win._window_fit, "impedance_fit.png",
         [(1, 88, 22), (2, 636, 122), (3, 640, 368), (4, 640, 508), (5, 1140, 122), (6, 34, 690)])
    save(win._tec_current_view, "tec_current.png")
    save(win._pid_control, "pid_control.png")

    log = sorted(glob.glob(os.path.join("logged_data", "*_multi.csv")))[-1]
    view = dataLogView.DataLogViewDialog(theme_name="light", parent=win)
    view.load(log)
    view.show()
    view.btn_analysis.setChecked(True)
    save(view, "datalog_view.png", [(1, 462, 38), (2, 24, 169), (3, 38, 197), (4, 575, 52), (5, 96, 268), (6, 126, 478),
                                    (7, 683, 478), (8, 916, 228)])
    with open(log) as handle:
        lines = handle.read().splitlines()
    print(os.path.basename(log), len(lines) - 1, "rows")
    print("\n".join(lines[:2]))

    sys.stdout.flush()
    shutil.rmtree(work, ignore_errors=True)
    os._exit(0)                                           # no board to stop, no child to join


if __name__ == "__main__":
    main()
