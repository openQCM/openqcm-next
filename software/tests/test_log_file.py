# -*- coding: utf-8 -*-
"""The program log rolls over instead of growing without limit (2026-12-22).

    cd software && PYTHONPATH=. python -m unittest tests.test_log_file -v

RotatingFileHandler never rolls over when backupCount is 0, and it was 0: log_max_bytes had no effect.
"""
import contextlib
import io
import logging
import os
import tempfile
import unittest
from unittest import mock

from openQCM.common.logger import Logger, LoggerLevel
from openQCM.core.constants import Constants


class LogFileTests(unittest.TestCase):

    def test_the_log_rolls_over_and_keeps_the_last_files(self):
        root = logging.getLogger()
        saved, level = root.handlers[:], root.level
        root.handlers = []
        try:
            with tempfile.TemporaryDirectory() as folder, \
                    mock.patch.object(Constants, "log_export_path", folder), \
                    mock.patch.object(Constants, "log_max_bytes", 2000), \
                    contextlib.redirect_stdout(io.StringIO()):
                Logger(LoggerLevel.INFO, enable_console=False)
                for i in range(400):
                    Logger.i("", "line %d" % i)
                names = sorted(os.listdir(folder))
                sizes = [os.path.getsize(os.path.join(folder, n)) for n in names]
                for handler in root.handlers:
                    handler.close()
        finally:
            root.handlers = saved
            root.setLevel(level)
        self.assertEqual(names, [Constants.log_filename] + [
            "%s.%d" % (Constants.log_filename, i + 1) for i in range(Constants.log_backup_count)])
        self.assertLessEqual(max(sizes), 2000)


if __name__ == "__main__":
    unittest.main()
