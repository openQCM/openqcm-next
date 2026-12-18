"""Peak Detection (calibration) acquisition process.

Runs in its OWN process (multiprocessing.Process), spawned by core/worker.py
when the user starts Peak Detection; while it runs it owns the serial port.

What it does, once per run:
  1. sweeps 1-51 MHz in ``Constants.calib_sections`` sections of
     ``calib_fRange`` Hz at ``calib_fStep`` Hz (command ``start;stop;step``,
     reply ``mag_bits;phase_bits`` lines ending with an ``s``), and
     concatenates them into one amplitude (dB) and one phase (deg) array;
  2. removes a polynomial baseline from both (``baseline_correction``);
  3. finds the fundamental between 1 and 12 MHz and the 3rd..9th overtones
     around n * fundamental (``peak_detection_qcm_*``);
  4. classifies the crystal as 5 or 10 MHz from the fundamental and writes
     PeakFrequencies.txt, PeakFrequenciesRT.txt and the full calibration sweep
     (Calibration_5MHz/10MHz file) used as baseline by the measurement modes.

Queues (ParserProcess): add1/add2 the growing amplitude/phase sweep, then the
baseline-corrected one; add6 per-section progress and error flags; add5 the
final result [flag, flag2] (0, 0 = success), or [-1, 0] when the user stopped
the run (the GUI keys the cancellation off that sentinel).
"""
import multiprocessing
import time
from openQCM.core.constants import Constants
from openQCM.common.fileStorage import FileStorage
from openQCM.common import sweepDump as SweepDump

import serial
from serial.tools import list_ports
import numpy as np
import scipy.signal


# Prefix of console/log lines; empty on purpose (the System Log stamps time).
TAG = ""


# ---- peak detection parameters (sweep step 500 Hz) ----
# window searched for the fundamental: 1-12 MHz
freq_sweep_min = 1000000
freq_sweep_max = 12000000

# argrelextrema order for the fundamental: a maximum must dominate 6000 points
# on each side, 6000 x 500 Hz = 3 MHz
points = 6000

# half-width of the window searched around each n * fundamental: 250 kHz
freq_range_half = 250000

# argrelextrema order for the overtones: 100 x 500 Hz = 50 kHz on each side.
# TODO: find the best range for the overtone peak detection.
points_overtone = 100

# overtones above this frequency (Hz, end of the sweep) are not searched
maximum_freq_limit = 51000000


class CalibrationProcess(multiprocessing.Process):
    """Peak Detection child process: wide sweep, baseline, peak search,
    calibration files. See the module docstring."""

    # ---- baseline ----
    def baseline_estimation(self,x,y,poly_order):
        """Least-squares polynomial fit of y(x): returns (fitted values, coefficients)."""
        coeffs = np.polyfit(x,y,poly_order)
        poly_fitted = np.polyval(coeffs,x)
        return poly_fitted,coeffs

    def baseline_correction(self,readFREQ,data_mag,data_ph):
        """Subtract a ``Constants.BASELINE_POLY_ORDER`` polynomial baseline from
        amplitude and phase; returns (amplitude, phase) baseline-corrected."""
        (self._polyfitted_all,self._coeffs_all) = self.baseline_estimation(readFREQ,data_mag,Constants.BASELINE_POLY_ORDER)
        self._mag_beseline_corrected_all = data_mag-self._polyfitted_all

        (self._polyfitted_all_phase,self._coeffs_all_phase) = self.baseline_estimation(readFREQ,data_ph,Constants.BASELINE_POLY_ORDER)
        self._phase_beseline_corrected_all = data_ph - self._polyfitted_all_phase
        return self._mag_beseline_corrected_all, self._phase_beseline_corrected_all


    # ---- peak detection ----
    def peak_detection_qcm_fundamental (self, freq, mag, phase):
        """Fundamental frequency (Hz): the highest relative maximum of the
        amplitude between freq_sweep_min and freq_sweep_max. None when there is
        no amplitude maximum or no phase maximum in that window."""
        freq_arr = np.array(freq)
        mag_arr = np.array(mag)
        phase_arr = np.array(phase)

        idx_min = np.where(freq_arr == freq_sweep_min)[0][0]
        idx_max = np.where(freq_arr == freq_sweep_max)[0][0]

        freq_arr_sub = freq_arr[idx_min : idx_max : 1]
        mag_arr_sub = mag_arr[idx_min : idx_max : 1]
        phase_arr_sub = phase_arr[idx_min : idx_max : 1]

        # relative maxima (scipy.signal.argrelextrema)
        # ⚠️ [0]: argrelextrema returns a TUPLE of index arrays, so len() of the
        # bare result is 1 even when no maximum exists, and argmax of the empty
        # selection raised -- outside the try of run(), which killed the process
        # and left the window on "please wait..." for ever (2026-12-17).
        idx_mag_max_arr = scipy.signal.argrelextrema( data = mag_arr_sub, comparator = np.greater, order = points)[0]
        idx_phase_max_arr = scipy.signal.argrelextrema( data = phase_arr_sub, comparator = np.greater, order = points)[0]

        # No amplitude maximum, or no phase maximum, is no fundamental: None,
        # and run() reports a failed calibration. The phase maximum is not used
        # otherwise, but requiring it keeps what the code always did -- a sweep
        # with no phase maximum stopped Peak Detection.
        if idx_mag_max_arr.size == 0 or idx_phase_max_arr.size == 0:
            return None

        idx_mag_max = np.argmax(mag_arr_sub[idx_mag_max_arr])
        f_mag_max = freq_arr_sub[idx_mag_max_arr][idx_mag_max]
        return f_mag_max

    def peak_detection_qcm_overtones (self, freq, mag, phase, freq_fundamental):
        """Overtone frequencies (Hz) for n = 3, 5, 7, 9 (those below
        maximum_freq_limit): the highest amplitude maximum within
        +-freq_range_half of n * fundamental. A slot is NaN (kept in place, see
        below) when there is no amplitude maximum, when the amplitude and phase
        maxima are further apart than calib_fStep * points_overtone / 4, or when
        the phase maximum does not exceed 10 deg.

        TODO: improve the overtone check, to verify that what is found really
        is a resonance.
        """
        overtones_n = [3, 5, 7, 9]
        np.asarray(overtones_n)
        overtones_f = np.array(overtones_n) * freq_fundamental

        # drop the overtones above the end of the sweep
        overtones_f = np.delete(overtones_f, np.argwhere(overtones_f > maximum_freq_limit))

        freq_arr = np.array(freq)
        mag_arr = np.array(mag)
        phase_arr = np.array(phase)

        frequency_overtones = np.zeros(len(overtones_f))
        # |f(amplitude max) - f(phase max)| per overtone
        freq_diff_arr = np.zeros(len(overtones_f))
        # phase maximum (deg) per overtone
        phase_max_arr = np. zeros(len(overtones_f))

        for i in range (len(overtones_f)):

            # window of +-freq_range_half around n * fundamental
            idx_min = np.abs(freq_arr - (overtones_f[i] - freq_range_half)).argmin()
            idx_max = np.abs(freq_arr - (overtones_f[i] + freq_range_half)).argmin()

            freq_arr_sub = freq_arr[ idx_min : idx_max : 1]
            mag_arr_sub = mag_arr[ idx_min : idx_max : 1]
            phase_arr_sub = phase_arr[ idx_min : idx_max : 1]

            # local maxima of amplitude and phase
            # [0]: the index array, not the tuple (see peak_detection_qcm_fundamental)
            idx_mag_max_arr = scipy.signal.argrelextrema( data = mag_arr_sub, comparator = np.greater, order = points_overtone)[0]
            idx_phase_max_arr = scipy.signal.argrelextrema(data=phase_arr_sub, comparator=np.greater, order=points_overtone)[0]

            # highest amplitude maximum and highest phase maximum
            if len(idx_mag_max_arr) > 0:
                idx_mag_max = np.argmax(mag_arr_sub[idx_mag_max_arr])
                f_mag_max = freq_arr_sub[idx_mag_max_arr][idx_mag_max]
            else:
                f_mag_max = None

            if len(idx_phase_max_arr) > 0:
                idx_phase_max = np.argmax(phase_arr_sub[idx_phase_max_arr])
                f_phase_max = freq_arr_sub[idx_phase_max_arr][idx_phase_max]
                idx_phase_max_global = idx_phase_max_arr[idx_phase_max]
                phase_max_arr[i] = phase_arr_sub[idx_phase_max_global]

            else:
                f_phase_max = None

            # Store the frequency of maximum amplitude; no amplitude maximum
            # is no overtone, and is discarded below like a failed check
            if f_mag_max is not None:
                frequency_overtones[i] = f_mag_max
            else:
                frequency_overtones[i] = np.nan

            # amplitude-vs-phase maximum distance, when both exist
            if f_mag_max is not None and f_phase_max is not None:
                freq_diff_arr[i] = np.abs(f_mag_max - f_phase_max)
            else:
                freq_diff_arr[i] = None  # stored as NaN (float array)

        # maximum amplitude-vs-phase maximum distance (Hz): 12.5 kHz
        diff_threshold = (Constants.calib_fStep * points_overtone)/4

        # minimum phase maximum (deg). TODO: move to Constants.
        phase_threshold = 10

        indices_to_discard = []

        for i, diff in enumerate(freq_diff_arr):
            if diff is not None and diff > diff_threshold:
                print(f"Frequency difference at overtone {i} exceeds threshold ({diff_threshold}): {diff}. It will be discarded.")
                indices_to_discard.append(i)

        for i, phase_max in enumerate(phase_max_arr):
            if phase_max <= phase_threshold:
                print(f"Phase maximum at overtone {i} does not exceed threshold ({phase_threshold} degrees): {phase_max}. It will be discarded.")
                if i not in indices_to_discard:  # Avoid duplicates
                    indices_to_discard.append(i)

        # Discard the corresponding frequencies by marking them NaN, IN PLACE.
        # ⚠️ Not np.delete: that compacted the array, and every consumer reads
        # slot i as harmonic 2i+1 -- with the 5th discarded, the 7th was swept
        # with the 5th's constants, shown and logged as the 5th (2026-12-17).
        # A NaN slot is skipped by the acquisition and logged as nan, so the
        # columns of the datalog stay where they are.
        frequency_overtones_filtered = np.array(frequency_overtones, dtype=float)
        for i in range(len(frequency_overtones_filtered)):
            if np.isnan(frequency_overtones_filtered[i]) and i not in indices_to_discard:
                print(f"No amplitude maximum at overtone {i}. It will be discarded.")
                indices_to_discard.append(i)
        frequency_overtones_filtered[indices_to_discard] = np.nan
        return (frequency_overtones_filtered)

    # ---- construction and port setup (GUI process, before start()) ----
    def __init__(self, parser_process):
        """
        :param parser_process: the Worker's ParserProcess (queues to the GUI).
        :type parser_process: ParserProcess.
        """
        multiprocessing.Process.__init__(self)
        # set by stop() (Stop button, end of run, error) to end the sweep loop
        self._exit = multiprocessing.Event()

        # One ParserProcess serves every channel; the aliases name the channel
        self._parser1 = parser_process
        self._parser2 = parser_process
        self._parser5 = parser_process
        self._parser6 = parser_process
        self._serial = serial.Serial()

    def open(self, port,
                   speed = Constants.serial_default_QCS,
                   timeout = Constants.serial_timeout_ms,
                   writeTimeout = Constants.serial_writetimeout_ms):
        """
        :param port: Serial port name :type port: str.
        :param speed: crystal type label ('@5MHz_QCM' / '@10MHz_QCM', see
            get_speeds()); only printed, the type is re-detected from the peaks.
        :param timeout: Sets current read timeout :type timeout: float (seconds).
        :param writetTimeout: Sets current write timeout :type writeTimeout: float (seconds).
        :return: True if the port is available :rtype: bool.

        Configures the port; run() opens it in the child process.
        """
        self._serial.port = port
        self._serial.baudrate = Constants.serial_default_speed #115200
        self._serial.stopbits = serial.STOPBITS_ONE
        self._serial.bytesize = serial.EIGHTBITS
        self._serial.timeout = timeout
        self._serial.writetimeout = writeTimeout
        self._QCStype = speed

        print(TAG, "Selected Quartz Crystal Sensor:",self._QCStype)
        return self._is_port_available(self._serial.port)

    # ---- the run (child process) ----
    def run(self):
        """Acquire the calib_sections sweep sections, then run baseline
        correction and peak detection and write the calibration files.

        _flag = 1: a section could not be read/parsed (the run stops);
        _flag2 = 1: no usable fundamental / peak detection failed.
        Both travel on parser5 as the final result.
        """
        self._polyfitted_all = None
        self._coeffs_all = None
        self._polyfitted_all_phase = None
        self._coeffs_all_phase = None
        self._mag_beseline_corrected_all = None
        self._phase_beseline_corrected_all = None
        self._flag = 0
        self._flag2 = 0

        if self._is_port_available(self._serial.port):

            # frequency axis of the whole concatenated sweep (Hz)
            readFREQ  = Constants.calibration_readFREQ
            if not self._serial.isOpen():
                self._serial.open()
                # responsive cancellation (ported from openQCM Q-1 v3.0):
                # use a short read timeout so the sweep-read loop can poll
                # self._exit instead of blocking for serial_timeout_ms (4 s).
                self._serial.timeout = 0.1
                self._serial.flushInput()
                self._serial.flushOutput()
                # drain any bytes left over from a previously
                # interrupted peak detection so a fresh run starts clean: a
                # mid-sweep Stop can leave the Teensy mid-transmission.
                drain_deadline = time.time() + 5.0
                while time.time() < drain_deadline:
                    stale = self._serial.read(self._serial.inWaiting())
                    if not stale:
                        time.sleep(0.1)
                        stale = self._serial.read(self._serial.inWaiting())
                        if not stale:
                            break
                self._serial.flushInput()
                self._serial.flushOutput()
                # section counter
                k=0
                print(TAG,'Peak Detection Started')
                print(TAG,'The operation might take just a while to complete. Please wait.')

                # ---- sweep loop: one iteration per section ----
                # temp1/temp2: amplitude (dB) / phase (deg) of the whole span so far
                temp1=[]
                temp2=[]
                while not self._exit.is_set():
                    self._flag = 0
                    self._flag2 = 0
                    fStep = Constants.calib_fStep

                    # section k: [start + k*fRange, start + (k+1)*fRange]
                    startFreq = Constants.calibration_frequency_start + k * Constants.calib_fRange
                    stopFreq  = startFreq + Constants.calib_fRange

                    samples   = Constants.calib_samples
                    data_mag = np.linspace(0,0,samples)
                    data_ph  = np.linspace(0,0,samples)

                    try:
                        # ADC counts -> dB / deg (same conversion as processors/Serial.py)
                        vmax = 3.3
                        bitmax = 4096
                        ADCtoVolt = vmax / bitmax
                        VCP = 0.9

                        cmd = str(startFreq) + ';' + str(stopFreq) + ';' + str(int(fStep)) + '\n'
                        self._serial.write(cmd.encode())

                        buffer = ''
                        strs = ["" for x in range(samples + 2)]

                        # read until the end-of-sweep 's'; poll self._exit so a Stop pressed mid-sweep
                        # breaks out promptly (responsive cancellation, Q-1 v3.0).
                        while not self._exit.is_set():
                            waiting = self._serial.inWaiting()
                            # Nothing waiting: yield for a millisecond. read(0)
                            # returns at once, so without this the loop held a
                            # core at 100 % for the whole of the peak detection.
                            if waiting == 0:
                                time.sleep(0.001)
                                continue
                            chunk = self._serial.read(waiting).decode()
                            buffer += chunk
                            # only the end-of-sweep line carries an 's': test the
                            # chunk just read, not the whole growing buffer
                            if 's' in chunk:
                                 break
                        # If cancelled before the end-of-message marker arrived,
                        # abandon this section and let the outer sweep loop exit.
                        if self._exit.is_set() and 's' not in buffer:
                            print(TAG, "Peak Detection interrupted by user")
                            break

                        # lines of "mag_bits;phase_bits"
                        data_raw = buffer.split('\n')
                        length = len(data_raw)
                        for i in range (length):
                            strs[i] = data_raw[i].split(';')

                        for i in range (length - 1):
                            data_mag[i] = float(strs[i][0]) * ADCtoVolt / 2
                            data_mag[i] = (data_mag[i]-VCP) / 0.03
                            data_ph[i] = float(strs[i][1]) * ADCtoVolt  / 1.5
                            data_ph[i] = (data_ph[i]-VCP) / 0.01

                        # append the section; from the second one on, drop its first
                        # sample, which repeats the last of the previous section
                        if k>0:
                            data_mag=data_mag[1:]
                            data_ph=data_ph[1:]
                        temp1=np.append(temp1,data_mag)
                        temp2=np.append(temp2,data_ph)
                        print(TAG,"signal section #{}/{} acquired successfully\n".format(k+1,Constants.calib_sections), end='\r')

                    # a section that cannot be read ends the run: flush, close, stop
                    except ValueError:
                        print(TAG, "WARNING: ValueError during signal acquisition")
                        print(TAG, "Please, repeat the calibration")
                        self._flag = 1
                        self._serial.flushInput()
                        self._serial.flushOutput()
                        self._serial.close()
                        self.stop()

                    except:
                        print(TAG, "WARNING: generic error during signal acquisition")
                        print(TAG, "Please, repeat the calibration")
                        self._flag = 1
                        self._serial.flushInput()
                        self._serial.flushOutput()
                        self._serial.close()
                        self.stop()

                    # the span acquired so far, for the live sweep plot
                    self._parser1.add1(temp1)
                    self._parser2.add2(temp2)

                    # the status layout every process uses (Worker._queue_data6):
                    # [error1, error2, sweep counter, usb error, overtone, TEC status].
                    # Peak Detection has no overtone and does not read the TEC: None,
                    # which the worker takes as "unchanged".
                    self._parser6.add6([self._flag, self._flag2, k, 0, None, None])

                    k+=1
                    if k==Constants.calib_sections:
                        self.stop()
                        break

                # user cancellation (ported from openQCM Q-1 v3.0):
                # the sweep loop exited early because Stop set self._exit while
                # still mid-run (k < calib_sections) and no acquisition error
                # occurred (_flag == 0). Normal completion calls self.stop() too,
                # but only once k == calib_sections, so it is excluded here.
                # Signal the cancellation on parser5 (-1 sentinel) and skip the
                # peak-detection / file-storage stage entirely.
                if self._exit.is_set() and k < Constants.calib_sections and self._flag == 0:
                    print(TAG, "Peak Detection interrupted by user at section {}/{}".format(
                        k, Constants.calib_sections))
                    self._parser5.add5([-1, 0])
                    if self._serial.isOpen():
                        self._serial.close()
                    return

                # ---- baseline, peak detection, calibration files ----
                if self._flag == 0:
                   # Dev-only: the raw 1-51 MHz sweep, before any
                   # peak logic has judged it.
                   #
                   # ⚠️ Calibration_5MHz.txt is written only when the first
                   # peak looks like a 5 MHz fundamental. Right for the
                   # instrument, useless for characterising the electronics:
                   # an open, a short and a 50 ohm load have no resonance by
                   # construction, so they produce no file at all. Enabled by
                   # OPENQCM_CAL_DUMP=<label>, which also names the file so
                   # three runs cannot overwrite one another.
                   _cal = SweepDump.save_calibration_sweep(readFREQ, temp1, temp2)
                   if _cal:
                       print(TAG, "Calibration sweep dumped as {}.txt "
                             "({} points)".format(_cal, len(readFREQ)))

                   print(TAG,"Baseline Correction Process Started")
                   (data_mag_baseline, data_ph_baseline) = self.baseline_correction(readFREQ,temp1,temp2)
                   # the baseline-corrected sweep replaces the raw one in the plot
                   self._parser1.add1(data_mag_baseline)
                   self._parser2.add2(data_ph_baseline)
                   print(TAG,"Baseline Correction Process Completed")
                   print(TAG,"Peak Detection Process Started")
                   print(TAG, "Finding peaks in acquired signals...")

                   try:
                       # Inside the try (2026-12-17): an exception here used to
                       # escape run(), so add5 below was never sent and the window
                       # waited for ever. Now it is a failed calibration, reported.
                       fundamental_baseline_corr = self.peak_detection_qcm_fundamental(readFREQ, data_mag_baseline, data_ph_baseline)
                       if fundamental_baseline_corr is None:
                           raise ValueError("no fundamental peak in the sweep")

                       # overtone frequencies (NaN in a discarded slot)
                       overtones_baseline_corr = self.peak_detection_qcm_overtones(readFREQ, data_mag_baseline, data_ph_baseline, fundamental_baseline_corr)

                       # [fundamental, 3rd, 5th, 7th, 9th]
                       max_freq_mag =  np.zeros(len(overtones_baseline_corr) + 1)

                       for i in range( len(overtones_baseline_corr) + 1) :
                           if (i == 0):
                               max_freq_mag[i] = fundamental_baseline_corr
                           else:
                               max_freq_mag[i] = overtones_baseline_corr[i - 1]

                       print(TAG, "{} peaks were found at frequencies: {} Hz\n".format(len(max_freq_mag),max_freq_mag))

                       # Crystal type from the fundamental; then write PeakFrequencies.txt,
                       # PeakFrequenciesRT.txt (both columns = the peaks) and the full sweep
                       # as the calibration (baseline) file of the measurement modes.
                       if ((max_freq_mag[0]>4e+06 and max_freq_mag[0]<6e+06)):

                          self._QCStype = '@5MHz_QCM'
                          path = Constants.cvs_peakfrequencies_path
                          path_calib = Constants.csv_calibration_path
                          filename_calib = Constants.csv_calibration_filename

                          # SAVES independently of the state of the export box
                          print(TAG,"Saving data in file...")
                          np.savetxt(path, np.column_stack([max_freq_mag, max_freq_mag]))
                          path_RT = Constants.cvs_peakfrequencies_RT_path
                          np.savetxt(path_RT, np.column_stack([max_freq_mag, max_freq_mag]))

                          print(TAG, "Peak frequencies for {} saved in: {}".format(self._QCStype,path))
                          FileStorage.TXT_sweeps_save(filename_calib, Constants.csv_calibration_export_path, readFREQ, temp1, temp2)
                          print(TAG, "Peak frequencies for {} saved in: {}".format(self._QCStype,path_calib))


                       elif (max_freq_mag[0]>9e+06 and max_freq_mag[0]<11e+06):
                          self._QCStype = '@10MHz_QCM'
                          path = Constants.cvs_peakfrequencies_path
                          path_calib = Constants.csv_calibration_path10
                          filename_calib = Constants.csv_calibration_filename10

                          # SAVES independently of the state of the export box
                          print(TAG,"Saving data in file...")
                          np.savetxt(path, np.column_stack([max_freq_mag, max_freq_mag]))
                          path_RT = Constants.cvs_peakfrequencies_RT_path
                          np.savetxt(path_RT, np.column_stack([max_freq_mag, max_freq_mag]))

                          print(TAG, "Peak frequencies for {} saved in: {}".format(self._QCStype,path))
                          FileStorage.TXT_sweeps_save(filename_calib, Constants.csv_calibration_export_path, readFREQ, temp1, temp2)
                          print(TAG, "Calibration for {} saved in: {}".format(self._QCStype,path_calib))


                       else:
                           print(TAG, "WARNING: unable to identify fundamental peak")
                           print(TAG, "Please, repeat the calibration!")
                           self._flag2 = 1

                   except Exception as e:
                     print(TAG, "WARNING: unable to apply peak detection algorithm ({}: {})".format(type(e).__name__, e))
                     print(TAG, "Please, repeat the calibration!")
                     self._flag2 = 1

                if self._flag == 0 and self._flag2 == 0:
                     print(TAG, 'Peak detection completed')
                # final result for the GUI: [0, 0] = success
                self._parser5.add5([self._flag,self._flag2])

                self._serial.close()

    # ---- stop, ports, crystal types ----
    def stop(self):
        """Set ``_exit``: the sweep loop ends at its next check."""
        self._exit.set()

    @staticmethod
    def get_ports():
        """Candidate board ports: /dev/tty.usbmodem* on macOS, /dev/ttyACM*
        on Linux, on Windows the COM ports with the Teensy USB VID:PID 16C0:0483."""
        from openQCM.common.architecture import Architecture,OSType
        if Architecture.get_os() is OSType.macosx:
            import glob
            return glob.glob("/dev/tty.usbmodem*")
        elif Architecture.get_os() is OSType.linux:
            import glob
            return glob.glob("/dev/ttyACM*")
        else:
            found_ports = []
            port_connected = []
            found = False
            ports_avaiable = list(list_ports.comports())

            # port[2] is the hwid; Teensy 4.0 is USB VID:PID=16C0:0483
            for port in ports_avaiable:
                if port[2].startswith("USB VID:PID=16C0:0483"):
                    found = True
                    port_connected.append(port[0])
            if found:
               found_ports = port_connected
            return found_ports

    @staticmethod
    def get_speeds():
        """Crystal type labels for the GUI combo in Peak Detection mode."""
        return [str(v) for v in ['@5MHz_QCM', '@10MHz_QCM']]

    def _is_port_available(self, port):
        """
        :param port: Port name to be verified.
        :return: True if the port is connected to the host :rtype: bool.
        """
        for p in self.get_ports():
            if p == port:
                return True
        return False
