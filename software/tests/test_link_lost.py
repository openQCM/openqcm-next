# -*- coding: utf-8 -*-
"""A board unplugged during a run ends the run and the connection (2026-12-17).

    cd software && PYTHONPATH=. python -m unittest tests.test_link_lost -v

Before: every write failed, the process raised _flag_error_usb and looped for ever; the GUI
unpacked that flag into `_` and never checked whether the process was alive, so the plots froze,
the window stayed "running", and the next press of Start/Stop STARTED a new run. A failed
re-open of the port after STOP also left the window claiming Connected.
"""
import os
import unittest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PyQt5 import QtWidgets

from openQCM.processors.Multiscan import MultiscanProcess
from openQCM.processors.Serial import SerialProcess
from openQCM.ui import mainWindow as MW
from openQCM.ui.mainWindow import MainWindow

PORT = "/dev/tty.usbmodemTEST"


class _Port(object):
    port = PORT


class _Parser(object):
    def __init__(self):
        self.messages = []

    def add_message(self, text):
        self.messages.append(text)


def _process(cls, present):
    proc = cls(None)
    proc._serial = _Port()
    proc._parser6 = _Parser()
    proc._is_port_available = lambda port: present
    return proc


class ProcessLinkLostTests(unittest.TestCase):
    """MultiscanProcess(None) reads openQCM/config.txt relatively: run from software/."""

    def _check(self, cls):
        gone = _process(cls, present=False)
        gone._flag_error_usb = 1
        self.assertTrue(gone._link_lost())
        self.assertTrue(gone._exit.is_set())
        self.assertEqual(len(gone._parser6.messages), 1)
        self.assertIn("Serial link lost", gone._parser6.messages[0])

        transient = _process(cls, present=True)          # a timeout, a corrupt line...
        transient._flag_error_usb = 1
        self.assertFalse(transient._link_lost())
        self.assertFalse(transient._exit.is_set())

        clean = _process(cls, present=False)              # no error this sweep: not asked
        clean._flag_error_usb = 0
        self.assertFalse(clean._link_lost())

    def test_multiscan(self):
        self._check(MultiscanProcess)

    def test_single(self):
        self._check(SerialProcess)


class _Worker(object):
    def __init__(self, ports):
        self._ports = ports

    def get_source_ports(self, source):
        return self._ports


class _Host(object):
    _on_acquisition_ended = MainWindow._on_acquisition_ended
    _reacquire_serial_lock = MainWindow._reacquire_serial_lock

    def __init__(self, ports):
        self.calls = []
        self.worker = _Worker(ports)
        self._connected_port = PORT
        self._acquisition_watch = True
        self._serial_connected = True
        self._serial_lock = None

    def stop(self):
        self.calls.append("stop")

    def _report_link_lost(self, what, auto_mode, popup_text=None):
        self.calls.append("link_lost")
        self.popup_text = popup_text

    def _set_status(self, *a):
        self.calls.append("status")

    def _set_message(self, *a):
        pass

    def _open_serial_lock(self, port):
        raise OSError("[Errno 2] No such file or directory: '{}'".format(port))

    def _disconnect_serial(self, message="disconnected"):
        self.calls.append("disconnect")

    def _enable_device_queries(self):
        pass


class WindowTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])

    def setUp(self):
        self.popups = []
        self._warning = MW.PopUp.warning
        MW.PopUp.warning = staticmethod(lambda *a, **k: self.popups.append(a))

    def tearDown(self):
        MW.PopUp.warning = self._warning

    def test_port_gone_stops_then_disconnects(self):
        host = _Host(ports=[])
        host._on_acquisition_ended()
        self.assertEqual(host.calls, ["stop", "link_lost"])
        self.assertIn("during the acquisition", host.popup_text)
        self.assertNotIn("firmware", host.popup_text)
        self.assertFalse(host._acquisition_watch)

    def test_process_died_with_port_present_stops_and_warns(self):
        host = _Host(ports=[PORT])
        host._on_acquisition_ended()
        self.assertEqual(host.calls, ["stop", "status"])
        self.assertEqual(len(self.popups), 1)

    def test_failed_reopen_after_stop_disconnects(self):
        host = _Host(ports=[])
        host._reacquire_serial_lock()
        self.assertEqual(host.calls, ["disconnect"])


if __name__ == "__main__":
    unittest.main()
