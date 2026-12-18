# -*- coding: utf-8 -*-
"""resonance.dissipation_ppm: D = amplitude band / peak frequency, in ppm (2026-12-18).

    cd software && PYTHONPATH=. python -m unittest tests.test_dissipation_ppm -v

main publishes this D since 2026-12-18 (it published the band in MHz before), and it is the
"legacy" method of impedance-analysis. Numbers from a real main datalog of that day
(2026-12-18_12-34-57_multi.csv): fundamental band 47.75 Hz at 5000563 Hz -> 9.55 ppm.
"""
import os
import unittest

import numpy as np

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from openQCM.core import resonance


def _band(f, bw):
    return resonance.Band(0, 0.0, f, 0, 0, f - bw / 2, f + bw / 2, bw, 0, 0)


class DissipationPpmTests(unittest.TestCase):

    def test_band_over_frequency_in_ppm(self):
        self.assertAlmostEqual(resonance.dissipation_ppm(_band(5000563.0, 47.7469)), 9.5483, places=3)

    def test_same_number_as_the_branch_legacy_formula(self):
        # impedanceChain "legacy": 2 * (0.5 * bandwidth) / f * 1e6
        f, bw = 44917160.5, 3.5818
        self.assertAlmostEqual(resonance.dissipation_ppm(_band(f, bw)), 2.0 * (0.5 * bw) / f * 1e6)

    def test_no_frequency_no_number(self):
        for f in (0.0, -1.0, float("nan")):
            self.assertTrue(np.isnan(resonance.dissipation_ppm(_band(f, 10.0))))


if __name__ == "__main__":
    unittest.main()
