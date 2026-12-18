# -*- coding: utf-8 -*-
"""Worker.stop() drains the TEC-current queue like every other queue (2026-12-18).

    cd software && PYTHONPATH=. python -m unittest tests.test_worker_stop -v

stop() used to drain every queue but the TEC-current one: the last current samples of a run never
reached the buffer (and the Tec Current window), and the queue was left non-empty behind a process
that was about to be terminated. The observable is the queue itself and the buffer's newest value.
"""
import contextlib
import io
import os
import time
import unittest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from openQCM.core import worker as W
from openQCM.core.constants import Constants, SourceType


class WorkerStopTests(unittest.TestCase):

    def test_stop_drains_the_tec_current_queue(self):
        w = W.Worker(source=SourceType.multiscan, sampling_time=-1)
        with contextlib.redirect_stdout(io.StringIO()):
            w.reset_buffers(Constants.argument_default_samples)
        # start() would have built the (never started) parser; stop() only calls its stop()
        w._parser_process = type("Parser", (), {"stop": lambda self: None})()
        w._queueCurrentTec.put([time.time() * 1e6, 0.42])
        time.sleep(0.05)                   # the feeder thread has to land the message
        with contextlib.redirect_stdout(io.StringIO()):
            w.stop()                       # no process: only the drain runs
        self.assertTrue(w._queueCurrentTec.empty())
        self.assertAlmostEqual(w.get_data_current_tec_buffer()[0], 0.42)


if __name__ == "__main__":
    unittest.main()
