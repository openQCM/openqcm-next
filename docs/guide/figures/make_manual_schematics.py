"""
Schematics of the software manual (docs/guide/manual.html): signal path.

Not measured data and not wiring diagrams. Drawn with Qt, in the two colours of the interface
(openQCM/ui/theme.py): blue for the structure, brown for the point that needs attention.

    cd software
    python ../docs/guide/figures/make_manual_schematics.py [output folder]
"""

import os
import sys

from PyQt5 import QtCore, QtGui, QtWidgets

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else HERE
BLUE, BROWN, TEXT = "#008EC0", "#DD8E6B", "#222222"
BLUE_TINT, BROWN_TINT = "#EBF6FA", "#FCF3EF"
SCALE = 2


class Drawing:
    """A white picture with boxes, labels and arrows, in points of a 1000-point wide page."""

    def __init__(self, width, height):
        self.image = QtGui.QImage(width * SCALE, height * SCALE, QtGui.QImage.Format_RGB32)
        self.image.fill(QtCore.Qt.white)
        self.painter = QtGui.QPainter(self.image)
        self.painter.setRenderHint(QtGui.QPainter.Antialiasing)
        self.painter.scale(SCALE, SCALE)

    def text(self, rect, text, size=17, bold=False, colour=TEXT, align=QtCore.Qt.AlignCenter):
        font = QtGui.QFont("Arial")
        font.setPixelSize(size)
        font.setBold(bold)
        self.painter.setFont(font)
        self.painter.setPen(QtGui.QColor(colour))
        self.painter.drawText(QtCore.QRectF(*rect), int(align), text)

    def box(self, x, y, w, h, text="", fill="#FFFFFF", edge=BLUE, size=17):
        self.painter.setPen(QtGui.QPen(QtGui.QColor(edge), 1.6))
        self.painter.setBrush(QtGui.QColor(fill))
        self.painter.drawRoundedRect(QtCore.QRectF(x, y, w, h), 7, 7)
        self.text((x, y, w, h), text, size)

    def arrow(self, *points, colour=BLUE):
        """A line through the points, with the head on the last one."""
        points = [QtCore.QPointF(*p) for p in points]
        self.painter.setPen(QtGui.QPen(QtGui.QColor(colour), 2))
        self.painter.setBrush(QtCore.Qt.NoBrush)
        self.painter.drawPolyline(QtGui.QPolygonF(points))
        end, line = points[-1], QtCore.QLineF(points[-1], points[-2])
        line.setLength(11)
        head = [end]
        for angle in (24, -24):
            side = QtCore.QLineF(line)
            side.setAngle(line.angle() + angle)
            head.append(side.p2())
        self.painter.setPen(QtCore.Qt.NoPen)
        self.painter.setBrush(QtGui.QColor(colour))
        self.painter.drawPolygon(QtGui.QPolygonF(head))

    def save(self, name):
        self.painter.end()
        print("wrote", name, self.image.save(os.path.join(OUT, name)))


def signal_path():
    d = Drawing(1000, 452)
    left = QtCore.Qt.AlignLeft | QtCore.Qt.AlignVCenter
    d.box(8, 8, 984, 232, fill=BLUE_TINT)
    d.text((26, 14, 400, 30), "INSTRUMENT", 16, True, BLUE, left)
    y, h = 50, 74
    d.box(26, y, 196, h, "Synthesiser AD9851\nfrequency sweep")
    d.box(272, y, 196, h, "Quartz crystal\nin a voltage divider")
    d.box(518, y, 196, h, "Detector AD8302\nmagnitude and phase")
    d.box(764, y, 210, h, "Teensy 4.0\ndigitisation, USB")
    for x in (222, 468, 714):
        d.arrow((x, y + h / 2), (x + 48, y + h / 2))
    d.box(272, 156, 196, 66, "Peltier element,\ntemperature sensor", BROWN_TINT, BROWN)
    d.box(518, 156, 196, 66, "Temperature\ncontroller MTD415T", BROWN_TINT, BROWN)
    d.arrow((518, 189), (470, 189), colour=BROWN)
    d.arrow((370, 156), (370, 126), colour=BROWN)
    d.arrow((764 + 40, y + h), (764 + 40, 189), (716, 189), colour=BROWN)

    d.box(8, 290, 984, 154, fill=BLUE_TINT)
    d.text((26, 296, 400, 30), "COMPUTER", 16, True, BLUE, left)
    y, h = 336, 90
    d.box(26, y, 210, h, "Baseline correction,\nfilter, smoothing")
    d.box(284, y, 196, h, "Maximum of the\namplitude, band 0.3 dB\nbelow it")
    d.box(528, y, 196, h, "Average of 8 sweeps\nfrequency f,\ndissipation D")
    d.box(772, y, 202, h, "Plots\nand CSV datalog")
    for x, end in ((236, 284), (480, 528), (724, 772)):
        d.arrow((x, y + h / 2), (end, y + h / 2))
    d.arrow((920, 124), (920, 266), (131, 266), (131, 336))
    d.text((400, 243, 400, 22), "one sweep: 18 001 points, 1 Hz apart", 15)
    d.save("signal_path.png")


if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv[:1])
    signal_path()
