# -*- coding: utf-8 -*-
"""MERGE F/D: the dissipation twins on the frequency panel (2026-12-21).

    cd software && PYTHONPATH=. python -m unittest tests.test_merge_fd -v

The twins must hold exactly what the dissipation panel was handed, follow the
overtone selection, carry one legend entry each and disappear when the toggle is off.
"""
import os
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
import unittest

import numpy as np
import pyqtgraph as pg
from PyQt5 import QtWidgets

from openQCM.core.constants import SourceType
from openQCM.ui.mainWindow import MainWindow, PairedSample

_app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])


class _Host(object):
    _sync_merged_diss = MainWindow._sync_merged_diss
    _sync_merged_legend = MainWindow._sync_merged_legend

    def __init__(self):
        self._plt2 = pg.PlotItem()
        self._pltD = pg.PlotItem()
        self._legend_f = self._plt2.addLegend()
        self._mergeD_vb = pg.ViewBox()
        self._mergeD_curves = {}
        self.ui = type("Ui", (), {"pltB": pg.GraphicsLayoutWidget()})()
        self._plt2_line = None
        self._plt2_multiline = [self._plt2.plot(pen=pg.mkPen("#0000ff")),
                                self._plt2.plot(pen=pg.mkPen("#0080ff")), None, None, None]
        self._merge_fd = True
        self._diss_mode = "G"
        self._pltD_line = None
        self.scan_selector = [True, True, False, False, False]
        self._pltD_multiline = [self._pltD.plot(pen=pg.mkPen("#ff0000", width=2)),
                                self._pltD.plot(pen=pg.mkPen("#00ff00", width=2)),
                                self._pltD.plot(), None, None]
        x = np.arange(5.0)
        self._pltD_multiline[0].setData(x=x, y=x * 2)
        self._pltD_multiline[1].setData(x=x, y=[1.0, np.nan, 3.0, 4.0, 5.0])

    def _get_source(self):
        return SourceType.multiscan


def _entries(legend):
    return [(label.text, isinstance(sample, PairedSample)) for sample, label in legend.items]


class MergeTests(unittest.TestCase):

    def test_twins_copy_data_and_pen(self):
        host = _Host()
        host._sync_merged_diss()
        self.assertEqual(sorted(host._mergeD_curves), [0, 1])
        for idx in (0, 1):
            src_x, src_y = host._pltD_multiline[idx].getData()
            x, y = host._mergeD_curves[idx].getData()
            np.testing.assert_array_equal(x, src_x)
            np.testing.assert_array_equal(y, src_y)
        self.assertEqual(pg.mkPen(host._mergeD_curves[0].opts["pen"]).color().name(), "#ff0000")

    def test_legend_one_paired_row_per_overtone(self):
        host = _Host()
        host._legend_f.addItem(host._plt2_multiline[1], "3rd")   # as _update_legend does
        host._sync_merged_diss()
        self.assertEqual(_entries(host._legend_f), [("1st", True), ("3rd", True)])
        sample = host._legend_f.items[0][0]
        self.assertIs(sample.item, host._plt2_multiline[0])
        self.assertIs(sample.twin, host._mergeD_curves[0])
        self.assertEqual(sample.minimumWidth(), 40)   # its own column, not over the label
        # a second sync with nothing changed leaves the same objects in place
        host._sync_merged_diss()
        self.assertIs(host._legend_f.items[0][0], sample)

    def test_off_restores_plain_entries_and_hides_twins(self):
        host = _Host()
        host._sync_merged_diss()
        host._merge_fd = False
        host._sync_merged_diss()
        self.assertFalse(host._mergeD_curves[0].isVisible())
        self.assertEqual(_entries(host._legend_f), [("1st", False), ("3rd", False)])
        self.assertIs(host._legend_f.items[0][0].item, host._plt2_multiline[0])


class _FollowHost(object):
    _merge_follow_y = MainWindow._merge_follow_y

    def __init__(self):
        self._plt2 = pg.PlotItem()
        self._mergeD_vb = pg.ViewBox()
        self._plt2.vb.setYRange(0.0, 10.0, padding=0)
        self._mergeD_vb.setYRange(100.0, 200.0, padding=0)
        self._merge_fd = True
        self._merge_prev_y = (0.0, 10.0)
        self._plt2.vb.sigYRangeChanged.connect(self._merge_follow_y)


class FollowYTests(unittest.TestCase):

    def test_pan_moves_both_axes_by_the_same_fraction(self):
        host = _FollowHost()
        host._plt2.vb.setYRange(2.0, 12.0, padding=0)       # manual: autorange off
        np.testing.assert_allclose(host._mergeD_vb.viewRange()[1], [120.0, 220.0])

    def test_zoom_scales_both_axes(self):
        host = _FollowHost()
        host._plt2.vb.setYRange(0.0, 5.0, padding=0)
        np.testing.assert_allclose(host._mergeD_vb.viewRange()[1], [100.0, 150.0])

    def test_autorange_is_not_followed(self):
        host = _FollowHost()
        host._plt2.vb.enableAutoRange(axis="y", enable=True)
        host._plt2.plot([0, 1], [50.0, 60.0])
        host._plt2.vb.updateAutoRange()
        np.testing.assert_allclose(host._mergeD_vb.viewRange()[1], [100.0, 200.0])

    def test_merge_off_is_not_followed(self):
        host = _FollowHost()
        host._merge_fd = False
        host._plt2.vb.setYRange(2.0, 12.0, padding=0)
        np.testing.assert_allclose(host._mergeD_vb.viewRange()[1], [100.0, 200.0])


if __name__ == "__main__":
    unittest.main()
