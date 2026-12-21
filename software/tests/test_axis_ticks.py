# -*- coding: utf-8 -*-
"""NonScientificAxis labels sub-unit ticks with decimals (2026-12-21).

    cd software && PYTHONPATH=. python -m unittest tests.test_axis_ticks -v

It truncated every tick to int, so frequency shifts below 1 Hz (reference set)
read "0" on every tick.
"""
import os
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
import unittest

import pyqtgraph as pg  # noqa: F401  (before the QApplication)
from PyQt5 import QtWidgets

from openQCM.core.constants import NonScientificAxis

_app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])


class TickTests(unittest.TestCase):

    def setUp(self):
        self.axis = NonScientificAxis(orientation="left")

    def test_sub_hertz_ticks_are_distinct(self):
        self.assertEqual(self.axis.tickStrings([-0.6, -0.4, -0.2, 0.0, 0.2], 1, 0.2),
                         ["-0.6", "-0.4", "-0.2", "0.0", "0.2"])
        self.assertEqual(self.axis.tickStrings([-0.05, 0.0, 0.05], 1, 0.05),
                         ["-0.05", "0.00", "0.05"])

    def test_absolute_frequencies_stay_integers(self):
        self.assertEqual(self.axis.tickStrings([5000550, 5000555], 1, 5),
                         ["5000550", "5000555"])

    def test_no_negative_zero(self):
        self.assertEqual(self.axis.tickStrings([-1e-12], 1, 0.1), ["0.0"])


if __name__ == "__main__":
    unittest.main()
