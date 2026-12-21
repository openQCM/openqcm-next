# -*- coding: utf-8 -*-
"""Automatic SET REF of a multiscan run (2026-12-21).

    cd software && PYTHONPATH=. python -m unittest tests.test_auto_reference -v

After the warm-up every overtone takes its first finite F and D as reference; a NaN
is never stored, so an overtone waits for its first valid sweep, and a manual
SET/UNSET REF cancels what is still pending.
"""
import os
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
import unittest

import numpy as np
from PyQt5 import QtWidgets

from openQCM.ui.mainWindow import MainWindow

_app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])

NAN = float("nan")


class _Worker(object):
    def __init__(self, f, d):
        self.f, self.d = f, d

    def get_F_values_buffer(self, idx):
        return np.array([self.f[idx]])

    def get_D_values_buffer(self, idx):
        return np.array([self.d[idx]])


class _Button(object):
    def __init__(self):
        self.text = "SET REF"

    def setText(self, text):
        self.text = text


class _Ui(object):
    def __init__(self):
        self.pButton_Reference = _Button()


class _Host(object):
    _auto_reference_step = MainWindow._auto_reference_step
    _update_reference_button = MainWindow._update_reference_button

    def __init__(self, f, d):
        self.worker = _Worker(f, d)
        self.ui = _Ui()
        self._overtones_number_all = len(f)
        self._ser_control = 9
        self._reference_flag = False
        self._auto_reference_pending = True
        self._auto_reference_done = set()
        self._reference_value_frequency_array = [0] * 5
        self._reference_value_dissipation_array = [0] * 5


class AutoReferenceTests(unittest.TestCase):

    def test_every_finite_overtone_is_referenced_at_once(self):
        host = _Host([5e6, 15e6, 25e6], [20.0, 5.0, 3.0])
        host._auto_reference_step()
        self.assertEqual(host._reference_value_frequency_array[:3], [5e6, 15e6, 25e6])
        self.assertEqual(host._reference_value_dissipation_array[:3], [20.0, 5.0, 3.0])
        self.assertFalse(host._auto_reference_pending)
        self.assertTrue(host._reference_flag)
        self.assertEqual(host.ui.pButton_Reference.text, "UNSET REF")

    def test_a_nan_is_never_stored_the_overtone_waits(self):
        host = _Host([5e6, NAN, 25e6], [20.0, 5.0, NAN])
        host._auto_reference_step()
        self.assertEqual(host._auto_reference_done, {0})
        self.assertEqual(host._reference_value_frequency_array[1], 0)
        self.assertEqual(host._reference_value_dissipation_array[2], 0)
        self.assertTrue(host._auto_reference_pending)
        # next sweep: both now valid
        host.worker.f[1], host.worker.d[2] = 15e6 + 3, 3.0
        host._auto_reference_step()
        self.assertEqual(host._reference_value_frequency_array[1], 15e6 + 3)
        self.assertEqual(host._reference_value_dissipation_array[2], 3.0)
        self.assertFalse(host._auto_reference_pending)

    def test_the_first_value_is_kept_not_the_latest(self):
        host = _Host([5e6], [20.0])
        host._auto_reference_step()
        host.worker.f[0] = 5e6 - 100
        host._auto_reference_step()
        self.assertEqual(host._reference_value_frequency_array[0], 5e6)

    def test_not_pending_does_nothing(self):
        host = _Host([5e6], [20.0])
        host._auto_reference_pending = False
        host._auto_reference_step()
        self.assertEqual(host._reference_value_frequency_array[0], 0)
        self.assertFalse(host._reference_flag)


if __name__ == "__main__":
    unittest.main()
