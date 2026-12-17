# -*- coding: utf-8 -*-
"""Peak Detection keeps every overtone in its slot, and fails cleanly (2026-12-17).

    cd software && PYTHONPATH=. python -m unittest tests.test_peak_slots -v

Two defects, one change:
- B. `argrelextrema` returns a tuple, so `len()` of it was 1 even with no maximum and
  `argmax` of the empty selection raised -- outside the try of `run()`, which killed the
  process and left the window on "please wait..." for ever.
- C. A discarded overtone was removed with `np.delete`, so every later overtone slid down
  one slot: with the 5th discarded, the 7th was swept with the 5th's constants, shown and
  logged as the 5th. It is now NaN in its own slot, never swept, logged as nan.
"""
import os
import shutil
import tempfile
import unittest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import numpy as np
from PyQt5 import QtWidgets

from openQCM.core.constants import Constants
from openQCM.processors import Calibration as C
from openQCM.processors.Calibration import CalibrationProcess
from openQCM.processors.Multiscan import MultiscanProcess
from openQCM.ui import dataLogView as V
from openQCM.ui.mainWindow import MainWindow

F0 = 5.0e6
FREQ = np.arange(C.freq_sweep_min, C.maximum_freq_limit, Constants.calib_fStep, dtype=float)


def _lorentz(f, centre, width, height):
    return height / (1.0 + ((f - centre) / width) ** 2)


def _sweep(harmonics):
    """Baseline-corrected magnitude and phase with a resonance at each n*F0 listed."""
    mag = np.zeros_like(FREQ)
    phase = np.zeros_like(FREQ)
    for n in harmonics:
        mag += _lorentz(FREQ, n * F0, 2e3, 5.0)
        phase += _lorentz(FREQ, n * F0, 2e3, 40.0)
    return mag, phase


def _calibration():
    # the detection methods use no instance state: no process, no queues
    return CalibrationProcess.__new__(CalibrationProcess)


class PeakDetectionTests(unittest.TestCase):

    def test_fundamental_found(self):
        mag, phase = _sweep([1, 3, 5, 7, 9])
        f = _calibration().peak_detection_qcm_fundamental(FREQ, mag, phase)
        self.assertAlmostEqual(f, F0, delta=Constants.calib_fStep)

    def test_no_maximum_is_no_fundamental_not_an_exception(self):
        flat = np.linspace(0.0, 1.0, FREQ.size)          # monotonic: no local maximum
        self.assertIsNone(_calibration().peak_detection_qcm_fundamental(FREQ, flat, flat))

    def test_all_overtones_found(self):
        mag, phase = _sweep([1, 3, 5, 7, 9])
        out = _calibration().peak_detection_qcm_overtones(FREQ, mag, phase, F0)
        np.testing.assert_allclose(out, [3 * F0, 5 * F0, 7 * F0, 9 * F0], atol=Constants.calib_fStep)

    def test_a_discarded_overtone_keeps_its_slot(self):
        mag, phase = _sweep([1, 3, 7, 9])                # no 5th
        out = _calibration().peak_detection_qcm_overtones(FREQ, mag, phase, F0)
        self.assertEqual(len(out), 4)
        self.assertTrue(np.isnan(out[1]))
        np.testing.assert_allclose(out[[0, 2, 3]], [3 * F0, 7 * F0, 9 * F0], atol=Constants.calib_fStep)

    def test_an_overtone_with_no_maximum_at_all_is_discarded(self):
        mag, phase = _sweep([1, 3, 5, 7])                # nothing near the 9th
        out = _calibration().peak_detection_qcm_overtones(FREQ, mag, phase, F0)
        self.assertTrue(np.isnan(out[3]))
        self.assertTrue(np.all(np.isfinite(out[:3])))


class MultiscanSlotTests(unittest.TestCase):
    """MultiscanProcess(None) reads openQCM/config.txt relatively: run from software/."""

    def test_last_slot_discarded_cycle_closes_on_the_7th(self):
        proc = MultiscanProcess(None)
        active = proc._init_overtone_slots(np.array([F0, 3 * F0, 5 * F0, 7 * F0, np.nan]))
        self.assertEqual(active, [0, 1, 2, 3])
        self.assertEqual(proc._last_overtone_in_cycle, 3)
        self.assertTrue(np.isnan(proc._freq_range_mean[4]))
        self.assertTrue(np.isnan(proc._diss_mean[4]))

    def test_middle_slot_discarded_is_published_as_nan_not_zero(self):
        proc = MultiscanProcess(None)
        active = proc._init_overtone_slots(np.array([F0, 3 * F0, np.nan, 7 * F0, 9 * F0]))
        self.assertEqual(active, [0, 1, 3, 4])
        self.assertEqual(proc._last_overtone_in_cycle, 4)
        self.assertTrue(np.isnan(proc._freq_range_mean[2]))
        self.assertEqual(proc._freq_range_mean[3], 0)    # swept slots untouched

    def test_sweep_parameters_survive_a_nan_slot(self):
        proc = MultiscanProcess(None)
        peaks = np.array([F0, 3 * F0, np.nan, 7 * F0, 9 * F0])
        proc.load_frequencies_file = lambda: peaks
        start, stop, step, read, sg, sp, points = proc.get_frequencies(Constants.argument_default_samples)
        self.assertEqual(len(start), 5)
        self.assertEqual(points[2], 0)
        self.assertTrue(points[3] > 0)
        self.assertAlmostEqual(start[3], 7 * F0 - Constants.L5_7th_overtone)


class DatalogNanSlotTests(unittest.TestCase):

    def test_a_nan_column_keeps_its_harmonic(self):
        tmp = tempfile.mkdtemp()
        try:
            path = os.path.join(tmp, "x_multi.csv")
            with open(path, "w") as h:
                h.write("Date,Time,Relative_time,Temperature,Frequency_0,Dissipation_0,"
                        "Frequency_1,Dissipation_1,Frequency_2,Dissipation_2,Frequency_3,"
                        "Dissipation_3,Frequency_4,Dissipation_4\n")
                for i in range(6):
                    h.write("2026-12-17,12:00:0{},{},22.0,5001410.5,26.0,14986510.8,6.9,"
                            "nan,nan,34954586.2,5.5,44938920.7,6.1\n".format(i, 8.0 * i))
            log = V.read_log(path)
            self.assertEqual([o for o, _f, _d in log.series], [1, 3, 5, 7, 9])
            self.assertEqual(log.dissipation_scale, 1.0)
        finally:
            shutil.rmtree(tmp)


class _Host(object):
    """Just what the overtone-slot helpers of MainWindow touch."""
    def __init__(self, peaks):
        self._peaks = peaks
        self.load_frequencies_file = lambda: self._peaks
        self._overtone_radios = [QtWidgets.QRadioButton() for _ in range(5)]
        for r in self._overtone_radios:
            r.setAutoExclusive(False)
            r.setChecked(True)
        self._overtone_buttons = [QtWidgets.QPushButton() for _ in range(5)]
        for b in self._overtone_buttons:
            b.setCheckable(True)
            b.setChecked(True)
    _discarded_overtone_slots = MainWindow._discarded_overtone_slots
    _apply_discarded_overtones = MainWindow._apply_discarded_overtones


class MainWindowSlotTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])

    def test_discarded_button_is_unchecked_and_disabled(self):
        host = _Host(np.array([F0, 3 * F0, np.nan, 7 * F0, 9 * F0]))
        self.assertEqual(host._discarded_overtone_slots(), [2])
        host._apply_discarded_overtones()
        self.assertFalse(host._overtone_buttons[2].isEnabled())
        self.assertFalse(host._overtone_buttons[2].isChecked())
        self.assertFalse(host._overtone_radios[2].isChecked())
        self.assertTrue(all(host._overtone_buttons[i].isEnabled() for i in (0, 1, 3, 4)))

    def test_unreadable_file_discards_nothing(self):
        host = _Host(None)
        host.load_frequencies_file = lambda: (_ for _ in ()).throw(OSError("missing"))
        self.assertEqual(host._discarded_overtone_slots(), [])


if __name__ == "__main__":
    unittest.main()
