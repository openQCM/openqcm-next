# -*- coding: utf-8 -*-
"""The F/D legends never hold an entry without a line behind it (2026-12-17).

    cd software && PYTHONPATH=. python -m unittest tests.test_legend -v

In single mode the overtone buttons reach _update_legend through
_update_scan_selector, which added the multiscan lines to the legend -- None before
any multiscan run -- and pyqtgraph's ItemSample.paint raised on every repaint.
"""
import os
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
import unittest

import pyqtgraph as pg
from PyQt5 import QtWidgets

from openQCM.core.constants import SourceType
from openQCM.ui.mainWindow import MainWindow

_app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])


class _Host(object):
    def __init__(self, source):
        self._source = source
        self._plt2 = pg.PlotItem()
        self._pltD = pg.PlotItem()
        self._legend_f = self._plt2.addLegend()
        self._legend_D = self._pltD.addLegend()
        self._plt2_multiline = [None] * 5
        self._pltD_multiline = [None] * 5
        self.scan_selector = [True] * 5

    def _get_source(self):
        return self._source

    def load_frequencies_file(self):
        return [5.0e6, 15.0e6, 25.0e6, 35.0e6, 45.0e6]


def _entries(legend):
    return [(label.text, sample.item is None) for sample, label in legend.items]


class LegendTests(unittest.TestCase):

    def test_single_mode_leaves_the_multiscan_legend_alone(self):
        host = _Host(SourceType.serial)
        MainWindow._update_legend(host)
        self.assertEqual(_entries(host._legend_f), [])
        self.assertEqual(_entries(host._legend_D), [])

    def test_multiscan_lists_only_lines_that_exist(self):
        host = _Host(SourceType.multiscan)
        host._plt2_multiline[1] = host._plt2.plot()
        host._pltD_multiline[1] = host._pltD.plot()
        MainWindow._update_legend(host)
        self.assertEqual([none for _, none in _entries(host._legend_f)], [False])
        self.assertEqual([none for _, none in _entries(host._legend_D)], [False])


if __name__ == "__main__":
    unittest.main()
