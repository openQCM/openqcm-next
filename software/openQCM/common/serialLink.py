"""
Serial-link helpers that keep the acquisition in step with the board.

Why this module exists (bench, 2026-12-11, macOS 27.2 on the M5 Pro Mac mini)
-----------------------------------------------------------------------------
On macOS 27 the USB CDC serial driver (AppleUSBACMData) passes the incoming
data up to the application at most 1020 bytes at a time, while it keeps
everything else of a sweep (~300 KB on the impedance branch) in its own
buffers. Rarely, about once every 600 sweeps with the real acquisition, it
stops handing the data over even though the whole sweep has already crossed
the bus. The data is held, not lost, until the host sends something to the
board. Neither a DTR toggle nor tcflush releases it; one written byte does, and
the rest of the sweep arrives within milliseconds. macOS 13 and 14 machines
with the same board never showed it.

Before this module the acquisition waited 4 s, gave up the sweep, flushed and
went on writing commands while the held data was still coming. From then on
every reply was read in place of the next one, and the run never recovered.

What it provides
----------------
- `StallGuard`: when a sweep has gone `Constants.SERIAL_STALL_KICK_S` without
  a byte, write one empty line. The firmware ignores an empty line (its parser
  finds no field and starts nothing, and nothing is answered), so the kick is
  harmless on every OS and every firmware from 0.1.5 on.
- `drain_until_quiet`: discard what the board is still sending until the port
  stays silent, kicking once so that held data cannot masquerade as silence.
  It replaces the fixed sleep/flush/sleep resyncs that flushed while the board
  was still streaming.
- `read_reply_line`: one reply line within a deadline, instead of a fixed
  0.1 s wait and "whatever is there". A late reply used to end up at the head
  of the next sweep.
"""

from time import sleep, time

from openQCM.core.constants import Constants

KICK = b"\n"


class StallGuard:
    """Releases a sweep held by the host serial driver (see the module note).

    Usage inside a read loop:
        guard = StallGuard(port, on_kick)   # once per sweep, after the command
        ... on every read: guard.data() if bytes arrived else guard.idle()
    `on_kick(silence_s)` is called after each kick, for the log.
    """

    def __init__(self, port, on_kick=None, kick_after_s=None):
        self._port = port
        self._on_kick = on_kick
        self._after = Constants.SERIAL_STALL_KICK_S if kick_after_s is None else kick_after_s
        self._last = time()
        self.kicks = 0

    def data(self):
        self._last = time()

    def idle(self):
        silence = time() - self._last
        if silence > self._after:
            self._port.write(KICK)
            self.kicks += 1
            # the next kick, if any, only after another full interval
            self._last = time()
            if self._on_kick is not None:
                self._on_kick(silence)
            return True
        return False


def drain_until_quiet(port, quiet_s=None, cap_s=None):
    """Read and discard until nothing has arrived for `quiet_s`; return the byte count.

    The first silence is checked once more after a kick, because on macOS 27 a
    silent port may only mean the driver is holding data. Gives up after
    `cap_s` (a board that keeps streaming is not something to wait on forever).
    """
    quiet_s = Constants.SERIAL_QUIET_S if quiet_s is None else quiet_s
    cap_s = Constants.SERIAL_DRAIN_CAP_S if cap_s is None else cap_s
    t0 = last = time()
    dropped = 0
    kicked = False
    while time() - t0 < cap_s:
        n = port.inWaiting()
        if n:
            dropped += len(port.read(n))
            last = time()
            continue
        if time() - last >= quiet_s:
            if kicked:
                break
            port.write(KICK)
            kicked = True
            last = time()
            continue
        sleep(0.005)
    port.reset_input_buffer()
    return dropped


def read_reply_line(port, timeout_s=None, encoding=None):
    """The first complete line the board sends within `timeout_s`, stripped; '' if none.

    Anything that came after that line in the same read is discarded: after a
    one-line question nothing else is expected.
    """
    timeout_s = Constants.SERIAL_REPLY_TIMEOUT_S if timeout_s is None else timeout_s
    encoding = Constants.app_encoding if encoding is None else encoding
    deadline = time() + timeout_s
    got = b""
    while time() < deadline:
        n = port.inWaiting()
        if n:
            got += port.read(n)
            if b"\n" in got:
                break
        else:
            sleep(0.002)
    if b"\n" not in got:
        return ""
    return got.split(b"\n", 1)[0].decode(encoding, errors="replace").strip()
