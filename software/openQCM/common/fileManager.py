"""File-system helpers (directory creation, full paths, existence checks),
used by the logger and the data-storage code in the GUI process."""
import os
from openQCM.common.architecture import Architecture,OSType


class FileManager:
    """Static file-system helpers."""

    @staticmethod
    def create_dir(path=None):
        """
        Creates the directory (and its parents) if it does not exist.
        :param path: Directory name or full path        :type path: str.
        :return: True if the specified directory exists :rtype: bool.
        """
        if path is not None:
            if not os.path.isdir(path):
                os.makedirs(path)
        return os.path.isdir(path)

    @staticmethod
    def create_full_path(filename, extension="txt", path=None):
        """
        Builds ``path/filename.extension`` with the OS separator.
        :param filename: Name for the file        :type filename: str.
        :param extension: Extension for the file  :type extension: str.
        :param path: Path for the file, if needed :type path: str.
        :return: Full path for the specified file :rtype: str.
        """
        # "/" on macOS and Linux (Linux used to get a backslash), backslash on Windows
        if Architecture.get_os() in{OSType.macosx, OSType.linux}:
            slash="/"
        else:
            slash="\\"

        if path is None:
            full_path = str("{}.{}".format(filename, extension))
        else:
            full_path = str("{}{}{}.{}".format(path,slash, filename, extension))
        return full_path

    @staticmethod
    def file_exists(filename):
        """
        :param filename: Name of the file, including path :type filename: str.
        :return: True if file exists :rtype: bool.
        """
        if filename is not None:
            return os.path.isfile(filename)
