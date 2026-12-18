# -*- coding: utf-8 -*-
"""Worker queue draining: stop() empties the TEC-current queue, and the one drain order (2026-12-18).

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

    def test_one_drain_order_f_and_d_before_the_temperature_message(self):
        """_update_plot and stop() both drain through consume_all(); F and D go first.

        The temperature message (queue5) writes the multiscan datalog row and is
        posted after that overtone's F and D; _update_plot used to drain it
        before them, the opposite of stop().
        """
        w = W.Worker(source=SourceType.multiscan, sampling_time=-1)
        calls = []
        for name in dir(w):
            if name.startswith("consume_queue"):
                setattr(w, name, (lambda n: lambda: calls.append(n))(name))
        w.consume_all()
        self.assertLess(calls.index("consume_queue_F_multi"), calls.index("consume_queue5"))
        self.assertLess(calls.index("consume_queue_D_multi"), calls.index("consume_queue5"))
        self.assertIn("consume_queueCurrentTec", calls)
        # every consume_queue* method of the worker is part of the drain
        self.assertEqual(sorted(calls), sorted(n for n in dir(W.Worker) if n.startswith("consume_queue")))


if __name__ == "__main__":
    unittest.main()
