# -*- coding: utf-8 -*-
"""The software-update check: what it reads, what it calls newer, and that it never stops the launch.

    cd software && PYTHONPATH=. python -m unittest tests.test_update_check -v

Until 2026-12-22 any difference was announced as an update, older versions included, and a missing page
raised out of MainWindow.__init__. No test here uses the network.
"""
import contextlib
import io
import os
import unittest
from http.client import RemoteDisconnected
from unittest import mock
from urllib.error import HTTPError, URLError

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from openQCM.common import updateCheck
from openQCM.core.constants import Constants
from openQCM.ui import mainWindow

# the page as published on 2026-12-22
PAGE = """<table>
<tbody>
<tr>
<td>SOFTWARE</td>
<td>FIRMWARE</td>
</tr>
<tr>
<td>%s</td>
<td>0.1.5e</td>
</tr>
</tbody>
</table>"""


def _page(text):
    return mock.patch.object(updateCheck, "urlopen", lambda url, timeout: io.BytesIO(text.encode()))


def _fails(error):
    def urlopen(url, timeout):
        raise error
    return mock.patch.object(updateCheck, "urlopen", urlopen)


class VersionTests(unittest.TestCase):

    def test_order(self):
        versions = ["0.1.5", "0.1.6", "0.2.0", "0.10.0", "1.0.0-rc.1", "1.0.0-rc.2", "1.0.0-rc.10", "1.0.0", "1.0.1"]
        keys = [updateCheck.version_key(v) for v in versions]
        self.assertEqual(keys, sorted(keys))
        self.assertEqual(len(set(keys)), len(keys))
        self.assertEqual(updateCheck.version_key("1.0"), updateCheck.version_key("1.0.0"))

    def test_this_version_is_a_version(self):
        updateCheck.version_key(Constants.app_version)

    def test_the_page(self):
        with _page(PAGE % "1.2.3"):
            self.assertEqual(updateCheck.published_version(), "1.2.3")
        for text in ("", "<html><body>Not found</body></html>", PAGE % "", PAGE % "soon"):
            with _page(text), self.assertRaises(ValueError):
                updateCheck.published_version()


class CheckTests(unittest.TestCase):

    def _check(self, website, auto):
        """The pop-ups shown, as texts."""
        shown = []
        with website, mock.patch.object(Constants, "app_version", "1.0.0-rc.1"), \
                mock.patch.object(mainWindow.PopUp, "info_not_blocking_rtf",
                                  lambda parent, title, text: shown.append(text)), \
                contextlib.redirect_stdout(io.StringIO()):
            mainWindow.MainWindow.get_web_info(object(), auto)
        return shown

    def test_only_a_newer_version_is_announced_at_start_up(self):
        for published, expected in (("0.1.5", 0), ("1.0.0-rc.1", 0), ("1.0.0-rc.2", 1), ("1.0.0", 1)):
            shown = self._check(_page(PAGE % published), True)
            self.assertEqual(len(shown), expected, published)
            if shown:
                self.assertIn("Version %s is available" % published, shown[0])

    def test_no_page_never_raises_and_is_silent_at_start_up(self):
        for error in (URLError("offline"), HTTPError("u", 404, "Not Found", None, None),
                      TimeoutError(), RemoteDisconnected("closed")):
            self.assertEqual(self._check(_fails(error), True), [], error)
        self.assertEqual(self._check(_page("<p>moved</p>"), True), [])

    def test_the_menu_always_answers(self):
        self.assertIn("up to date", self._check(_page(PAGE % "0.1.5"), False)[0])
        self.assertIn("is available", self._check(_page(PAGE % "1.0.0"), False)[0])
        self.assertIn("could not be checked", self._check(_fails(URLError("offline")), False)[0])


if __name__ == "__main__":
    unittest.main()
