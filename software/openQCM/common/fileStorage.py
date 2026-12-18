"""Datalog and sweep-file writers.

CSVsave / CSVsave_Multi append one row per call to the single-mode and
multiscan datalogs (called from core/worker.py in the GUI process);
CSV_sweeps_save / TXT_sweeps_save write a whole sweep as three columns
(frequency, amplitude, phase). TXT_sweeps_save is also called by Peak
Detection (processors/Calibration.py, acquisition child process) for the
calibration sweep, and by common/sweepDump.py.
"""
import csv
from openQCM.common.fileManager import FileManager
from openQCM.core.constants import Constants
from openQCM.common.logger import Logger as Log
from time import strftime, localtime
import numpy as np
import os

# Prefix of console/log lines; empty on purpose.
TAG = ""


class FileStorage:
    """Static writers of datalogs (append) and sweep files (overwrite)."""

    # ---- datalogs ----
    @staticmethod
    def CSVsave(filename, path, data_save0, data_save1, data_save2, data_save3):
        """Append one single-mode row: Date, Time, relative time, temperature,
        resonance frequency, dissipation. The header is written when the
        file is new.

        :param filename: Name for the file :type filename: str.
        :param path: Path for the file     :type path: str.
        :param data_save0: relative time :type float.
        :param data_save1: temperature :type float.
        :param data_save2: data to store (resonance frequency) :type float.
        :param data_save3: data to store (dissipation)         :type float.
        """
        full_path = FileManager.create_full_path(filename, extension=Constants.csv_extension, path=path)
        if not FileManager.file_exists(full_path):
            print("\n")
            print(TAG, "Exporting data to CSV file...")
            print(TAG, "Storing in: {}".format(full_path))
            Log.i(TAG, "Storing in: {}".format(full_path))

        if os.path.exists(full_path):
           header_exists = True
        else:
           header_exists = False

        with open(full_path,'a', newline='') as tempFile:
         tempFileWriter = csv.writer(tempFile)
         if not header_exists:
            tempFileWriter.writerow(["Date","Time","Relative_time","Temperature", "Resonance_Frequency", "Dissipation"])
         fix1= "%Y-%m-%d"
         fix2= "%H:%M:%S"
         csv_time_prefix1 = (strftime(fix1, localtime()))
         csv_time_prefix2 = (strftime(fix2, localtime()))
         d0=float("{0:.2f}".format(data_save0))
         d1=float("{0:.2f}".format(data_save1))
         d2=float("{0:.2f}".format(data_save2))
         tempFileWriter.writerow([csv_time_prefix1,csv_time_prefix2, d0, d1, d2, data_save3])
        tempFile.close()

    @staticmethod
    def CSVsave_Multi(filename, path, time_relative, temperature, frequency_array, dissipation_array,
                      when_s=None):
        """Append one multiscan row: Date, Time, relative time (s),
        temperature, then Frequency_i, Dissipation_i for each overtone. The
        header is written when the file is new."""
        # when_s: the instant the row describes, seconds since the epoch, for the
        # Date/Time columns. None stamps the wall clock at the time of writing,
        # which is what the columns held before 2026-09-17; the multiscan worker
        # passes the acquisition process's own time of the cycle, so a row
        # written late (a GUI stall) is still stamped when it was measured.

        full_path = FileManager.create_full_path(filename, extension=Constants.csv_extension, path=path)

        if not FileManager.file_exists(full_path):
            print("\n")
            print(TAG, "Exporting data to CSV file...")
            print(TAG, "Storing in: {}".format(full_path))
            Log.i(TAG, "Storing in: {}".format(full_path))

        if os.path.exists(full_path):
           header_exists = True
        else:
           header_exists = False

        with open(full_path,'a', newline='') as tempFile:

             tempFileWriter = csv.writer(tempFile)

             if not header_exists:
                 tempFileWriter.writerow(["Date", "Time", "Relative_time", "Temperature",
                                          "Frequency_0", "Dissipation_0",
                                          "Frequency_1", "Dissipation_1",
                                          "Frequency_2", "Dissipation_2",
                                          "Frequency_3", "Dissipation_3",
                                          "Frequency_4", "Dissipation_4"])

             fix1= "%Y-%m-%d"
             fix2= "%H:%M:%S"
             stamp = localtime() if when_s is None else localtime(when_s)
             csv_time_prefix1 = (strftime(fix1, stamp))
             csv_time_prefix2 = (strftime(fix2, stamp))

             time_relative_data = float("{0:.3f}".format(time_relative))
             temperature_data = float("{0:.2f}".format(temperature))

             _my_array = []
             _my_array.append(csv_time_prefix1)
             _my_array.append(csv_time_prefix2)
             _my_array.append(time_relative_data)
             _my_array.append(temperature_data)

             # ⚠️ A value of exactly 0 (overtone not measured) is skipped, not
             # written: such a row has fewer columns than the 14-column header
             # (e.g. a 10 MHz sensor). Known format trap, parsed defensively by
             # ui/dataLogView.py. A discarded overtone is NaN, not 0, and is written.
             for i in range(len(frequency_array)):
                 if frequency_array[i] != 0:
                     f_temp = float ("{0:.2f}".format(frequency_array[i]))
                     _my_array.append(f_temp)

                 if dissipation_array[i] != 0:
                     d_temp = dissipation_array[i]
                     _my_array.append(d_temp)

             tempFileWriter.writerow(_my_array)

        tempFile.close()

    # ---- whole sweeps ----
    @staticmethod
    def CSV_sweeps_save(filename, path, data_save1, data_save2, data_save3):
        """Write a sweep as comma-separated columns (overwrites), creating the
        directory if needed.

        :param filename: Name for the file :type filename: str.
        :param path: Path for the file     :type path: str.
        :param data_save1: data to store (frequency) :type float.
        :param data_save2: data to store (Amplitude) :type float.
        :param data_save3: data to store (Phase)     :type float.
        """
        FileManager.create_dir(path)
        full_path = FileManager.create_full_path(filename, extension=Constants.csv_extension, path=path)
        np.savetxt(full_path, np.column_stack([data_save1, data_save2, data_save3]), delimiter=',')

    @staticmethod
    def TXT_sweeps_save(filename, path, data_save1, data_save2, data_save3):
        """Write a sweep as whitespace-separated columns (overwrites), creating
        the directory if needed.

        :param filename: Name for the file :type filename: str.
        :param path: Path for the file     :type path: str.
        :param data_save1: data to store (frequency) :type float.
        :param data_save2: data to store (Amplitude) :type float.
        :param data_save3: data to store (Phase)     :type float.
        """
        FileManager.create_dir(path)
        full_path = FileManager.create_full_path(filename, extension=Constants.txt_extension, path=path)
        np.savetxt(full_path, np.column_stack([data_save1, data_save2, data_save3]))
