"""common/serialLink.py against a fake port that behaves like the macOS 27 stall.

The fake holds its data until something is written to it -- the behaviour
measured on 2026-12-11 (the host driver keeps a sweep until the host sends a
byte; DTR and tcflush do not release it).
"""
import time
import unittest

from openQCM.common.serialLink import StallGuard, drain_until_quiet, read_reply_line


class HeldPort:
    """Delivers `data` only after the first write (or at once if not `held`)."""

    def __init__(self, data=b"", held=True, trickle=None):
        self._data = bytearray(data)
        self._released = not held
        self._trickle = trickle   # (bytes per poll) to emulate a board still streaming
        self.writes = []
        self.flushed = 0

    def write(self, b):
        self.writes.append(bytes(b))
        self._released = True
        return len(b)

    def inWaiting(self):
        if not self._released:
            return 0
        if self._trickle:
            return min(self._trickle, len(self._data))
        return len(self._data)

    def read(self, n):
        out = bytes(self._data[:n])
        del self._data[:n]
        return out

    def reset_input_buffer(self):
        self.flushed += 1
        self._data.clear()


class StallGuardTest(unittest.TestCase):

    def test_kicks_once_after_silence_and_releases(self):
        port = HeldPort(b"1;2\r\n3;4\r\n5;6;0;s", held=True)
        kicks = []
        guard = StallGuard(port, kicks.append, kick_after_s=0.05)
        buf = b""
        t0 = time.time()
        while b"s" not in buf and time.time() - t0 < 2:
            n = port.inWaiting()
            chunk = port.read(n) if n else b""
            if chunk:
                guard.data(); buf += chunk
            else:
                guard.idle(); time.sleep(0.005)
        self.assertIn(b"s", buf)
        self.assertEqual(port.writes, [b"\n"])
        self.assertEqual(guard.kicks, 1)
        self.assertEqual(len(kicks), 1)
        self.assertGreaterEqual(kicks[0], 0.05)

    def test_no_kick_while_data_flows(self):
        port = HeldPort(b"x" * 100, held=False, trickle=1)
        guard = StallGuard(port, kick_after_s=0.05)
        while port.inWaiting():
            port.read(1); guard.data()
            self.assertFalse(guard.idle())
        self.assertEqual(port.writes, [])


class DrainTest(unittest.TestCase):

    def test_drain_kicks_held_data_out_before_declaring_quiet(self):
        port = HeldPort(b"a" * 5000, held=True)
        dropped = drain_until_quiet(port, quiet_s=0.03, cap_s=2)
        self.assertEqual(dropped, 5000)
        self.assertEqual(port.writes, [b"\n"])
        self.assertEqual(port.flushed, 1)

    def test_drain_on_a_quiet_port_is_short(self):
        port = HeldPort(b"", held=False)
        t0 = time.time()
        self.assertEqual(drain_until_quiet(port, quiet_s=0.03, cap_s=2), 0)
        self.assertLess(time.time() - t0, 0.5)


class ReplyLineTest(unittest.TestCase):

    def test_reply_line(self):
        port = HeldPort(b"-12\r\n", held=False)
        self.assertEqual(read_reply_line(port, timeout_s=0.2, encoding="utf-8"), "-12")

    def test_no_reply_within_deadline(self):
        port = HeldPort(b"-12", held=False)   # no newline: incomplete
        self.assertEqual(read_reply_line(port, timeout_s=0.05, encoding="utf-8"), "")


if __name__ == "__main__":
    unittest.main()
