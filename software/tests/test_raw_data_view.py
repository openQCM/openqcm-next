# -*- coding: utf-8 -*-
"""Headless test of the Raw Data View: both plots on autoscale, no -0.3 dB band. Built and fed, not
shown (offscreen segfault of HANDOFF §6)."""
import os
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
import unittest

import numpy as np
import pyqtgraph as pg
from PyQt5 import QtWidgets

from openQCM.ui import rawDataView as V

_app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])


class SweepWorker(object):
    """One overtone's sweep, held as plain lists like the real worker does."""

    def ship(self, centre, height=20.0):
        f = np.arange(centre - 12000.0, centre + 6001.0, 1.0)
        a = height / (1.0 + ((f - centre) / 200.0) ** 2)
        self.f, self.a, self.p = f.tolist(), a.tolist(), (-a).tolist()

    def get_F_Sweep_values_buffer(self, idx): return self.f
    def get_A_values_buffer(self, idx): return self.a
    def get_P_values_buffer(self, idx): return self.p


class Host(object):
    def __init__(self, worker): self.worker = worker


class RawDataViewTests(unittest.TestCase):

    def setUp(self):
        self.w = SweepWorker()
        self.view = V.RawDataViewDialog(Host(self.w))
        self.pane = self.view._panes[0]

    def tearDown(self):
        self.view.close()

    def _draw(self, centre, height=20.0):
        self.w.ship(centre, height)
        self.view._update_pane(self.w, 0)
        for plot in self.pane.plots():
            plot.getViewBox().updateAutoRange()

    def _holds(self, plot, x, y):
        (x0, x1), (y0, y1) = plot.getViewBox().viewRange()
        return x0 <= min(x) and x1 >= max(x) and y0 <= min(y) and y1 >= max(y)

    def test_the_axes_follow_every_sweep(self):
        for centre, height in ((5.0e6, 20.0), (4.99e6, 3.0), (5.02e6, 40.0)):
            self._draw(centre, height)
            x = self.w.f[::V.Constants.FREQ_STEP_PLOT]
            self.assertTrue(self._holds(self.pane.plt_amp, x, self.w.a[::V.Constants.FREQ_STEP_PLOT]))
            self.assertTrue(self._holds(self.pane.plt_phase, x, self.w.p[::V.Constants.FREQ_STEP_PLOT]))
            (x0, x1), _ = self.pane.plt_amp.getViewBox().viewRange()
            self.assertLess(x1 - x0, 1.3 * 18000.0)              # and no wider than the sweep needs

    def test_a_zoom_made_by_hand_survives_the_next_sweep(self):
        self._draw(5.0e6)
        self.pane.plt_amp.setRange(xRange=(4.9999e6, 5.0001e6), yRange=(0.0, 5.0), padding=0)
        zoomed = self.pane.plt_amp.getViewBox().viewRange()
        self._draw(5.001e6)
        self.assertEqual(self.pane.plt_amp.getViewBox().viewRange(), zoomed)

    def test_the_peak_is_shown_and_the_band_is_not(self):
        self._draw(5.0e6)
        self.assertAlmostEqual(self.pane.peak.getData()[0][0], 5.0e6, delta=2.0)
        self.assertRegex(self.pane.info.text(), r"^amplitude peak [0-9.]+ Hz$")
        kinds = [type(i) for i in self.pane.plt_amp.items]
        self.assertNotIn(pg.LinearRegionItem, kinds)
        self.assertNotIn(pg.InfiniteLine, kinds)


if __name__ == "__main__":
    unittest.main()
