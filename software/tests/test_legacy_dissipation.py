# -*- coding: utf-8 -*-
"""D of a "legacy" run: main's amplitude band / 1e6, shown in Hz (Marco, 2026-12-23).

    cd software && PYTHONPATH=. python -m unittest tests.test_legacy_dissipation -v

The other two methods keep D = 2*Gamma/f_res in units of 1e-6. The window must show the
unit of the run, not the one of the D / Gamma selector.
"""
import os
import unittest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import numpy as np
import pyqtgraph as pg
from PyQt5 import QtWidgets

from openQCM.core import resonance
from openQCM.core.worker import Worker
from openQCM.processors.Multiscan import MultiscanProcess
from openQCM.processors.Serial import SerialProcess
from openQCM.ui.mainWindow import MainWindow

_app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])

F9, BAND = 44939265.0, 3833.2


def _band():
    return resonance.Band(0, 0.0, F9, 0, 0, F9 - BAND / 2, F9 + BAND / 2, BAND, 0, 0)


class PublishedDissipationTests(unittest.TestCase):

    def test_legacy_is_the_band_over_a_million_in_both_modes(self):
        for process in (MultiscanProcess(None), SerialProcess(None)):
            process.set_estimator("legacy")
            self.assertAlmostEqual(process.published_dissipation(F9, 0.5 * BAND, _band()), 3833.2e-6, places=12)

    def test_the_other_methods_stay_in_ppm(self):
        process = MultiscanProcess(None)
        for mode in ("lorentzian", "argmax", None):
            process.set_estimator(mode)
            self.assertAlmostEqual(process.published_dissipation(F9, 1000.0, _band()), 2e9 / F9)
            self.assertTrue(np.isnan(process.published_dissipation(float("nan"), 1000.0, _band())))


class _Panel(object):
    """What the dissipation panel of MainWindow touches."""
    for _name in ("_diss_shown", "_diss_quantity", "_diss_axis_label", "_diss_axis_units", "_refresh_diss_labels",
                  "_dissipation_series", "_diss_indicator_text", "_nscale_div", "_nscaled"):
        locals()[_name] = getattr(MainWindow, _name)

    def __init__(self, method, selector):
        self.worker = Worker(estimator=method)
        self._diss_mode, self._nscale = selector, True
        self.canvas = pg.GraphicsLayoutWidget()
        self._pltD = self.canvas.addPlot(title="Dissipation")
        self.ui = type("Ui", (), {})()
        self.ui.groupDissReadout = QtWidgets.QGroupBox()
        self.ui.cBox_DissMode = QtWidgets.QComboBox(self.ui.groupDissReadout)
        self._refresh_diss_labels()


class PanelTests(unittest.TestCase):

    def test_a_legacy_run_shows_the_band_in_hz_whatever_the_selector_says(self):
        for selector in ("D", "G"):
            panel = _Panel("legacy", selector)
            self.assertEqual(panel.ui.groupDissReadout.title(), "Dissipation (Hz)")
            self.assertTrue(panel.ui.cBox_DissMode.isHidden())
            # N-SCALE is on: the band is not divided by n, as on main
            y = panel._dissipation_series(4, [3833.2e-6], [F9], 123.1e-6, F9 + 3800.0)
            self.assertAlmostEqual(y[0], 3710.1, places=6)
            self.assertEqual(panel._diss_indicator_text(y), "3710.1")

    def test_the_other_methods_follow_the_selector(self):
        panel = _Panel("lorentzian", "D")
        self.assertEqual(panel.ui.groupDissReadout.title(), "Dissipation (ppm)")
        self.assertFalse(panel.ui.cBox_DissMode.isHidden())
        self.assertAlmostEqual(panel._dissipation_series(4, [100.0], [F9])[0], 100.0)
        panel = _Panel("argmax", "G")
        self.assertEqual(panel.ui.groupDissReadout.title(), "Bandwidth \u0393 (Hz)")
        self.assertAlmostEqual(panel._dissipation_series(4, [100.0], [F9])[0], 100e-6 * F9 / 2 / 9)


if __name__ == "__main__":
    unittest.main()
