# -*- coding: utf-8 -*-
"""resonance.amplitude_dissipation: D = amplitude band (Hz) / 1e6, for every overtone (2026-12-23).

    cd software && PYTHONPATH=. python -m unittest tests.test_amplitude_dissipation -v

The definition of the original NEXT software (Qfac_fit/1000000, Qfac = bandwidth), back after
D = band / frequency in ppm (2026-12-18 to 2026-12-23).
"""
import os
import unittest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from openQCM.core import resonance


def _band(f, bw):
    return resonance.Band(0, 0.0, f, 0, 0, f - bw / 2, f + bw / 2, bw, 0, 0)


class AmplitudeDissipationTests(unittest.TestCase):

    def test_band_over_a_fixed_million(self):
        self.assertAlmostEqual(resonance.amplitude_dissipation(_band(5000563.0, 47.7469)), 47.7469e-6, places=15)

    def test_the_frequency_does_not_enter(self):
        values = {resonance.amplitude_dissipation(_band(n * 5e6, 468.2)) for n in (1, 3, 5, 7, 9)}
        self.assertEqual(values, {468.2 / 1000000})


if __name__ == "__main__":
    unittest.main()
