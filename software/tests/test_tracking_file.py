# -*- coding: utf-8 -*-
"""The tracking file (PeakFrequenciesRT.txt) never receives None or NaN (2026-12-17).

    cd software && PYTHONPATH=. python -m unittest tests.test_tracking_file -v

set_frequencies_RT ran before the first elaborate_multi with None, which numpy wrote as nan;
an overtone that never produced a value would then have been swept as "nan;nan;1".
"""
import os
import unittest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import numpy as np

from openQCM.processors import Multiscan as MS


class TrackingFileTests(unittest.TestCase):

    def setUp(self):
        self.written = []
        self._savetxt = MS.np.savetxt
        MS.np.savetxt = lambda path, arr, *a, **k: self.written.append(np.array(arr))
        self.proc = MS.MultiscanProcess(None)
        self.proc.load_frequencies_file_RT = lambda: np.array([5e6, 15e6, 25e6, 35e6, 45e6])

    def tearDown(self):
        MS.np.savetxt = self._savetxt

    def test_none_and_nan_leave_the_file_alone(self):
        self.proc.set_frequencies_RT(1, None)
        self.proc.set_frequencies_RT(1, float("nan"))
        self.assertEqual(self.written, [])

    def test_a_finite_value_is_written_in_its_slot(self):
        self.proc.set_frequencies_RT(1, 14.99e6)
        self.assertEqual(len(self.written), 1)
        self.assertEqual(self.written[0][1, 0], 14.99e6)
        self.assertEqual(self.written[0][2, 0], 25e6)


if __name__ == "__main__":
    unittest.main()
