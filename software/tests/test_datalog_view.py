# -*- coding: utf-8 -*-
"""Datalog View draws dissipation in ppm whatever unit the file holds (2026-12-17).

    cd software && PYTHONPATH=. python -m unittest tests.test_datalog_view -v

The viewer multiplied every dissipation column by 1e6. That is right for the legacy unit
(main's multiscan files, this branch's *_amplitude files, the single-mode files, and this
branch's multiscan files written before D was published in ppm) and wrong by six orders of
magnitude for this branch's current *_multi.csv, which already holds ppm: 26.07 ppm was shown
as 26 093 556 ppm. The scale is now read from the values themselves.
"""
import os
import shutil
import tempfile
import unittest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PyQt5 import QtWidgets

from openQCM.ui import dataLogView as V

HEADER = ("Date,Time,Relative_time,Temperature,Frequency_0,Dissipation_0,Frequency_1,"
          "Dissipation_1,Frequency_2,Dissipation_2,Frequency_3,Dissipation_3,"
          "Frequency_4,Dissipation_4\n")

# first rows of real files: branch 2026-12-16_10-03-56_multi.csv (ppm) and
# main 2026-11-26_15-38-29_multi.csv (legacy, bandwidth in MHz)
PPM_ROW = ("2026-12-16,10:05:20,{t},22.22,5001410.5,26.07190794479649,14986510.83,"
           "6.928788267328219,24971331.5,4.971322636895755,34954586.17,5.514576974816555,"
           "44938920.67,6.119933581480679\n")
LEGACY_ROW = ("2026-11-26,15:39:53,{t},25.01,5002709.83,6.279978456068785e-05,14985039.67,"
              "5.6047646921748925e-05,24968287.33,7.19985497308274e-05,34950487.67,"
              "7.3608727324754e-05,44934290.17,9.066350887591639e-05\n")


class DatalogDissipationScaleTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])

    def setUp(self):
        self.tmp = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def _write(self, name, row, n=8):
        path = os.path.join(self.tmp, name)
        with open(path, "w") as handle:
            handle.write(HEADER)
            for i in range(n):
                handle.write(row.format(t=14.674 + 8.0 * i))
        return path

    def test_ppm_file_is_not_scaled_again(self):
        log = V.read_log(self._write("ppm_multi.csv", PPM_ROW))
        self.assertEqual(log.dissipation_scale, 1.0)

    def test_legacy_file_keeps_the_1e6_scale(self):
        log = V.read_log(self._write("legacy_multi.csv", LEGACY_ROW))
        self.assertEqual(log.dissipation_scale, 1e6)

    def test_no_usable_value_keeps_the_legacy_scale(self):
        self.assertEqual(V.dissipation_scale([]), 1e6)

    def test_the_view_shows_26_ppm_for_a_ppm_file(self):
        dialog = V.DataLogViewDialog()
        dialog.load(self._write("ppm_multi.csv", PPM_ROW))
        _freq_label, diss_label = dialog._value_labels[0]
        self.assertEqual(diss_label.text(), "26.07 ppm")

    def test_the_view_shows_the_legacy_file_as_before(self):
        dialog = V.DataLogViewDialog()
        dialog.load(self._write("legacy_multi.csv", LEGACY_ROW))
        _freq_label, diss_label = dialog._value_labels[0]
        self.assertEqual(diss_label.text(), "62.80 ppm")


if __name__ == "__main__":
    unittest.main()
