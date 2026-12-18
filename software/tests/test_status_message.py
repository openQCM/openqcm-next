# -*- coding: utf-8 -*-
"""The status message (queue6) has one layout for every process (2026-12-18).

    cd software && PYTHONPATH=. python -m unittest tests.test_status_message -v

Peak Detection used to post [flag, flag2, flag2, k, None, None]: the sweep counter sat in the
usb-error slot (the GUI unpacked it one place further on to compensate) and None in the TEC slot
was stored as the TEC state, which the GUI reads as "active" -- the ON/OFF toggle flipped during
every Peak Detection. The observable: get_ser_error() and get_TEC_status() after the message.
"""
import os
import unittest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from openQCM.core import worker as W
from openQCM.core.constants import Constants, SourceType


class StatusMessageTests(unittest.TestCase):

    def test_peak_detection_status_uses_the_common_layout(self):
        w = W.Worker(source=SourceType.calibration)
        w._TEC_status = Constants.STATUS_CONTROL_NOT_ACTIVE
        # what processors/Calibration.py posts after section k = 4
        w._queue_data6([0, 1, 4, 0, None, None])
        error1, error2, control_k, usb_error, overtone = w.get_ser_error()
        self.assertEqual((error1, error2, control_k, usb_error, overtone), (0, 1, 4, 0, None))
        # None = "not read by this process": the TEC state is left as it was
        self.assertEqual(w.get_TEC_status(), Constants.STATUS_CONTROL_NOT_ACTIVE)

    def test_a_real_tec_status_is_still_taken(self):
        w = W.Worker(source=SourceType.multiscan)
        w._queue_data6([0, 0, 9, 0, 2, Constants.STATUS_CONTROL_ACTIVE_HIGH, 0])
        self.assertEqual(w.get_TEC_status(), Constants.STATUS_CONTROL_ACTIVE_HIGH)


if __name__ == "__main__":
    unittest.main()
