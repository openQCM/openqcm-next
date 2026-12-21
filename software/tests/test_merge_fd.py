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
from openQCM.ui.mainWindow import MainWindow

_app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])


class _Host(object):
    _sync_merged_diss = MainWindow._sync_merged_diss

    def __init__(self):
        self._plt2 = pg.PlotItem()
        self._pltD = pg.PlotItem()
        self._legend_f = self._plt2.addLegend()
        self._mergeD_vb = pg.ViewBox()
        self._mergeD_curves = {}
        self._mergeD_legend = {}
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


def _names(legend):
    return [label.text for _, label in legend.items]


class MergeTests(unittest.TestCase):

    def test_twins_copy_data_pen_and_legend(self):
        host = _Host()
        host._sync_merged_diss()
        self.assertEqual(sorted(host._mergeD_curves), [0, 1])
        for idx in (0, 1):
            src_x, src_y = host._pltD_multiline[idx].getData()
            x, y = host._mergeD_curves[idx].getData()
            np.testing.assert_array_equal(x, src_x)
            np.testing.assert_array_equal(y, src_y)
        self.assertEqual(pg.mkPen(host._mergeD_curves[0].opts["pen"]).color().name(), "#ff0000")
        self.assertEqual(_names(host._legend_f), ["\u0393 1st", "\u0393 3rd"])

    def test_selection_mode_and_off(self):
        host = _Host()
        host._sync_merged_diss()
        host.scan_selector[1] = False
        host._diss_mode = "D"
        host._sync_merged_diss()
        self.assertFalse(host._mergeD_curves[1].isVisible())
        self.assertEqual(_names(host._legend_f), ["D 1st"])
        host._merge_fd = False
        host._sync_merged_diss()
        self.assertFalse(host._mergeD_curves[0].isVisible())
        self.assertEqual(_names(host._legend_f), [])


if __name__ == "__main__":
    unittest.main()
