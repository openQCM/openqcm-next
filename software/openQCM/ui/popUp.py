"""Message-box helpers of the GUI process (QMessageBox wrappers).

Naming: ``*_not_blocking`` shows the box with show() and returns at once (the
caller keeps running, see https://stackoverflow.com/a/8463769/4030282);
``*_blocking`` / ``*_exec`` run exec_() and return when the user closes it.
``*_rtf`` boxes render the message as rich text (HTML).
"""
# PyQt5 is the supported binding; PySide2 is a best-effort fallback.
try:
    from PyQt5 import QtGui
except:
    from PySide2 import QtGui

TAG = "[PopUp]"


class PopUp:
    """Static helpers; every method takes the parent window, a title and a message."""

    @staticmethod
    def warning(parent, title, message):
        """Modal warning with an Ok button.

        :param parent: Parent window for the dialog.
        :param title: Title of the dialog :type title: str.
        :param message: Message to be shown in the dialog :type message: str.
        """
        QtGui.QMessageBox.warning(parent, title, message, QtGui.QMessageBox.Ok)

    @staticmethod
    def warning_not_blocking(parent, title, message):
        """Warning with an Ok button, non-blocking (show()).

        :param parent: Parent window for the dialog.
        :param title: Title of the dialog :type title: str.
        :param message: Message to be shown in the dialog :type message: str.
        """
        msg = QtGui.QMessageBox(parent)
        msg.setIcon(QtGui.QMessageBox.Warning)
        msg.setWindowTitle(title)
        msg.setText(message)
        msg.setStandardButtons(QtGui.QMessageBox.Ok)
        msg.show()

    @staticmethod
    def warning_blocking(parent, title, message):
        """Warning with an Ok button, blocking (exec_()).

        :param parent: Parent window for the dialog.
        :param title: Title of the dialog :type title: str.
        :param message: Message to be shown in the dialog :type message: str.
        """
        msg = QtGui.QMessageBox(parent)
        msg.setIcon(QtGui.QMessageBox.Warning)
        msg.setWindowTitle(title)
        msg.setText(message)
        msg.setStandardButtons(QtGui.QMessageBox.Ok)
        msg.exec_()

    @staticmethod
    def question(parent, title, message):
        """Modal question with Yes / No buttons.

        :param parent: Parent window for the dialog.
        :param title: Title of the dialog :type title: str.
        :param message: Message to be shown in the dialog :type message: str.
        :return: True if Yes button was pressed :rtype: bool.
        """
        ans = QtGui.QMessageBox.question(parent, title, message, QtGui.QMessageBox.Yes, QtGui.QMessageBox.No)

        if ans == QtGui.QMessageBox.Yes:
            return True
        else:
            return False

    @staticmethod
    def warning_exec(parent, title, message):
        """Warning with Yes (default) / No buttons, blocking.

        :param parent: Parent window for the dialog.
        :param title: Title of the dialog :type title: str.
        :param message: Message to be shown in the dialog :type message: str.
        :return: True for Yes, False for No, None if closed otherwise.
        """
        msg = QtGui.QMessageBox(parent)
        msg.setIcon(QtGui.QMessageBox.Warning)
        msg.setWindowTitle(title)
        msg.setText(message)
        msg.addButton(QtGui.QMessageBox.Yes)
        msg.addButton(QtGui.QMessageBox.No)
        msg.setDefaultButton(QtGui.QMessageBox.Yes)

        yes_button = msg.button(QtGui.QMessageBox.Yes)
        no_button = msg.button(QtGui.QMessageBox.No)

        msg.exec_()

        if msg.clickedButton() == yes_button:
            return True
        elif msg.clickedButton() == no_button:
            return False

    @staticmethod
    def critical_exec(parent, title, message):
        """Critical box with Yes (default) / No buttons, blocking.

        :param parent: Parent window for the dialog.
        :param title: Title of the dialog :type title: str.
        :param message: Message to be shown in the dialog :type message: str.
        :return: True for Yes, False for No, None if closed otherwise.
        """
        msg = QtGui.QMessageBox(parent)
        msg.setIcon(QtGui.QMessageBox.Critical)
        msg.setWindowTitle(title)
        msg.setText(message)
        msg.addButton(QtGui.QMessageBox.Yes)
        msg.addButton(QtGui.QMessageBox.No)
        msg.setDefaultButton(QtGui.QMessageBox.Yes)

        yes_button = msg.button(QtGui.QMessageBox.Yes)
        no_button = msg.button(QtGui.QMessageBox.No)

        msg.exec_()

        if msg.clickedButton() == yes_button:
            return True
        elif msg.clickedButton() == no_button:
            return False

    @staticmethod
    def info_not_blocking(parent, title, message):
        """Information box with an Ok button, non-blocking.

        :param parent: Parent window for the dialog.
        :param title: Title of the dialog :type title: str.
        :param message: Message to be shown in the dialog :type message: str.
        """
        msg = QtGui.QMessageBox(parent)
        msg.setIcon(QtGui.QMessageBox.Information)
        msg.setWindowTitle(title)
        msg.setText(message)
        msg.setStandardButtons(QtGui.QMessageBox.Ok)
        msg.show()

    @staticmethod
    def info_not_blocking_rtf(parent, title, message):
        """Information box, rich-text message, Ok button, non-blocking."""
        msg = QtGui.QMessageBox(parent)
        msg.setIcon(QtGui.QMessageBox.Information)
        msg.setWindowTitle(title)
        # 1 = Qt.RichText
        msg.setTextFormat(1)
        msg.setText(message)
        msg.setStandardButtons(QtGui.QMessageBox.Ok)
        msg.show()

    @staticmethod
    def info_exec_rtf(parent, title, message):
        """Information box, rich-text message, Ok button, blocking."""
        msg = QtGui.QMessageBox(parent)
        msg.setIcon(QtGui.QMessageBox.Information)
        msg.setWindowTitle(title)
        msg.setTextFormat(1)
        msg.setText(message)
        msg.setStandardButtons(QtGui.QMessageBox.Ok)
        msg.exec_()
