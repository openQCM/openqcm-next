# -*- coding: utf-8 -*-
"""Single mode: no datalog row before the first valid temperature (2026-12-17).

    cd software && PYTHONPATH=. python -m unittest tests.test_datalog_single -v

The warm-up messages carry NaN, and the run has no time origin until the first valid
temperature: rows written then held nan stamped with the Unix epoch as Relative_time.
(On impedance-analysis the same test lives in tests/test_datalog_rows.py.)
"""
import contextlib
import datetime
import io
import os
import unittest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from openQCM.core import worker as W
from openQCM.core.constants import Constants, SourceType


def _now_us():
    return int((datetime.datetime.now() - datetime.datetime(1970, 1, 1)).total_seconds() * 1e6)


class SingleModeWarmupTests(unittest.TestCase):

    def test_warmup_writes_no_row_and_the_first_row_starts_at_zero(self):
        w = W.Worker(source=SourceType.serial, sampling_time=-1)
        with contextlib.redirect_stdout(io.StringIO()):
            w.reset_buffers(Constants.argument_default_samples)
        w._csv_filename = "datalog_single_test"
        w._overtone_name = "F0"
        rows = []
        saved = W.FileStorage.CSVsave
        W.FileStorage.CSVsave = staticmethod(lambda fn, path, t, T, F, D: rows.append((t, T, F, D)))
        try:
            nan = float("nan")
            for _ in range(3):                         # warm-up: NaN temperature
                w._queue_data5([_now_us(), nan])
            self.assertEqual(rows, [])
            w._d1_store, w._d2_store = 5000550.0, 6.2e-05
            w._queue_data5([_now_us(), 25.0])          # first valid temperature
            w._queue_data5([_now_us(), 25.1])
            self.assertEqual(len(rows), 2)
            self.assertLess(rows[0][0], 1.0)           # seconds since the run's origin, not the epoch
            self.assertEqual(rows[0][1], 25.0)
        finally:
            W.FileStorage.CSVsave = saved


if __name__ == "__main__":
    unittest.main()
