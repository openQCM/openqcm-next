"""Software-update check: the version published on the openQCM website.

Runs in the GUI process. Called by ``MainWindow.get_web_info``, at start-up and
from Help > Check for Updates. Standard library only: the page is one small table,
SOFTWARE and FIRMWARE over their version numbers.
"""
import re
from html.parser import HTMLParser
from urllib.request import urlopen

VERSION_PAGE = "https://openqcm.com/shared/next/openqcm_next_software_version.html"


class _TableRows(HTMLParser):
    """The text of every table cell, row by row."""

    def __init__(self):
        super(_TableRows, self).__init__()
        self.rows = []
        self._in_cell = False

    def handle_starttag(self, tag, attrs):
        if tag == "tr":
            self.rows.append([])
        elif tag in ("td", "th") and self.rows:
            self.rows[-1].append("")
            self._in_cell = True

    def handle_endtag(self, tag):
        if tag in ("td", "th", "tr"):
            self._in_cell = False

    def handle_data(self, data):
        if self._in_cell:
            self.rows[-1][-1] += data.strip()


def version_key(version):
    """Sorting key of "1.0.0" or "1.0.0-rc.1": a release candidate comes before
    its release. ValueError when the text is not a version."""
    match = re.match(r"^(\d+(?:\.\d+)*)(?:-rc\.(\d+))?$", version.strip())
    if match is None:
        raise ValueError("not a version: {!r}".format(version[:40]))
    numbers = [int(n) for n in match.group(1).split(".")]
    while numbers and numbers[-1] == 0:          # 1.0 is 1.0.0
        numbers.pop()
    candidate = match.group(2)
    return tuple(numbers), (1, 0) if candidate is None else (0, int(candidate))


def published_version(timeout_s=2):
    """The software version on the website. OSError when the page cannot be
    read, ValueError when it does not hold a version."""
    with urlopen(VERSION_PAGE, timeout=timeout_s) as answer:
        page = answer.read(65536).decode("utf-8", "replace")
    parser = _TableRows()
    parser.feed(page)
    rows = [row for row in parser.rows if row]
    if len(rows) < 2 or "SOFTWARE" not in rows[0]:
        raise ValueError("no version table in the page")
    column = rows[0].index("SOFTWARE")
    version = rows[1][column] if column < len(rows[1]) else ""
    version_key(version)
    return version
