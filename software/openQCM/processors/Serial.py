"""Single-overtone acquisition process ("Single" measurement mode).

Runs in its OWN process (multiprocessing.Process), spawned by core/worker.py
when the user presses START in Single mode. While it runs it owns the serial
port: the GUI process does not talk to the board.

Loop (``run``), one iteration per sweep of the selected overtone:
  1. send ``start;stop;step`` to the firmware, read ``samples`` lines of
     ``mag_bits;phase_bits`` plus one ``temperature;TEC_status;error_register``
     line terminated by an ``s``;
  2. ``elaborate``: baseline correction (polynomial fit of the calibration
     sweep), Savitzky-Golay filter, spline fit, peak + bandwidth
     (core/resonance.py); then the impedance chain (processors/impedanceChain.py,
     mixed in as a base class) gives the published f_res / Gamma pair of the
     run's measurement method; robust trimmed mean over a ring buffer of
     ``Constants.environment`` sweeps;
  3. between sweeps: read the TEC current (``A``), answer GUI requests
     (PID read, TEC reset) and forward temperature/PID/TEC-switch changes the
     GUI wrote into ``Constants.manual_frequencies_path``.

Output goes to the GUI only through the shared ParserProcess queues:
add1/add2 sweep amplitude/phase, add_A_multi/add_P_multi raw-data view,
add3 frequency, add4 dissipation, add5 temperature, addCurrentTec TEC current,
add6 status/error flags, add_message System Log lines, G/B message of the
impedance chain. The sweep window follows the resonance through
PeakFrequenciesRT.txt (``set_frequencies_RT``), reset by ``stop``.
"""
import multiprocessing
from openQCM.core.ringBuffer import RingBuffer
from openQCM.core.constants import Constants
from openQCM.core import resonance
from openQCM.common import sweepDump as SweepDump
from openQCM.common import runtimeFiles
from openQCM.common.pidQuery import read_pid
from openQCM.common.tecReset import reset_sequence
from openQCM.common.serialLink import StallGuard, drain_until_quiet, read_reply_line
from openQCM.common.tecStatus import decode_error_register, report_error_changes
from openQCM.common.logger import Logger as Log
from openQCM.common.switcher import Overtone_Switcher_5MHz, Overtone_Switcher_10MHz
from time import time
import serial
from serial.tools import list_ports
import numpy as np
from numpy import loadtxt
from openQCM.core.averaging import robust_mean
from openQCM.processors.impedanceChain import ImpedanceChain
from time import sleep

# Prefix of console/log lines; empty on purpose (the System Log stamps time).
TAG = ""


class SerialProcess(ImpedanceChain, multiprocessing.Process):
    """Acquisition child process for Single mode: one overtone, swept
    repeatedly; see the module docstring for the loop and the queues."""

    # ---- baseline correction ----
    def baseline_correction(self,x,y,poly_order):
        """Least-squares polynomial fit of y(x) of order ``poly_order``.
        Returns (fitted values at x, coefficients)."""
        coeffs = np.polyfit(x,y,poly_order)
        # Evaluate a polynomial at specific values
        poly_fitted = np.polyval(coeffs,x)
        return poly_fitted,coeffs

    def baseline_coeffs(self):
        """Fit the baseline polynomial (``Constants.BASELINE_POLY_ORDER``) to
        the amplitude of the full calibration sweep (Calibration_5MHz/10MHz
        file) and return its coefficients, evaluated per sweep in elaborate()."""
        self.polyfitted_all = None
        self.coeffs_all = None

        # loads Calibration (baseline correction) from file
        (self.freq_all,self.mag_all,self.phase_all) = self.load_calibration_file()

        # Baseline correction: input signal Amplitude (sweep all frequencies)
        (self.polyfitted_all,self.coeffs_all)=self.baseline_correction(self.freq_all,self.mag_all,Constants.BASELINE_POLY_ORDER)
        return self.coeffs_all

    # ---- per-sweep processing ----
    def elaborate(self, k, coeffs_all, readFREQ, samples,
                  Xm, Xp, temperature, SG_window_size, Spline_points, Spline_factor, timestamp,
                  bits_mag=None, bits_ph=None):
        """Process one sweep and push the results to the parser queues.

        k: sweep counter; readFREQ: sweep frequency axis (Hz); Xm/Xp: amplitude
        (dB) and phase (deg) converted from ADC counts; temperature in degC;
        bits_mag/bits_ph: the raw ADC counts, input of the impedance chain.
        ``timestamp`` is unused (the queue stamp is taken from time()).
        Side effects: ring buffers, ``freq_res_current`` (sweep window
        tracking), ``_err1``/``_err2`` (band edge not found).
        """
        points = Spline_points
        # sweep counter
        self._k= k
        # evaluated polynomial coefficients
        self._coeffs_all = coeffs_all
        # frequency range, samples number
        self._readFREQ = readFREQ
        self._samples = samples
        # support vectors
        self._Xm = Xm
        self._Xp = Xp
        # save current data
        mag   = self._Xm
        phase = self._Xp
        self._Xm = np.linspace(0,0,self._samples)
        self._Xp = np.linspace(0,0,self._samples)

        # Evaluate a polynomial at specific values based on the coefficients and frequency range
        self._polyfitted = np.polyval(self._coeffs_all,self._readFREQ)

        # BASELINE CORRECTION ROI (raw data)
        mag_beseline_corrected = mag-self._polyfitted

        # FILTERING - Savitzky-Golay
        filtered_mag = resonance.savitzky_golay(mag_beseline_corrected, window_size = SG_window_size, order = Constants.SG_order)


        # FITTING/INTERPOLATING - SPLINE
        freq_range, mag_result_fit = resonance.spline_fit(self._readFREQ, filtered_mag, Spline_factor, points)

        # PARAMETERS FINDER: peak and band at THRESHOLD_DB below the peak.
        # Shared with MultiscanProcess and with the viewers: see core/resonance.py.
        band = resonance.find_peak_and_band(freq_range, mag_result_fit, Constants.THRESHOLD_DB)
        index_peak_fit = band.peak_index
        frequency_resonance = band.peak_frequency
        # Qfac is an alias for the bandwidth (historic name); the
        # dissipation below is the bandwidth in MHz, not the inverse of a Q.
        Qfac_fit = band.bandwidth

        # Sticky until run() has pushed them to parser6.
        if band.err_left:
            print(TAG, 'WARNING: Left value not found')
            self._err1 = 1
        if band.err_right:
            print(TAG, 'WARNING: Right value not found')
            self._err2 = 1


        # THE MEASUREMENT METHOD in single mode too (2026-12-17, Marco):
        # the same impedance chain as multiscan (processors/impedanceChain.py), on
        # the raw ADC counts of this sweep. It ships the G/B message in this
        # overtone's slot and returns the pair of the run's method --
        # "lorentzian", "argmax" or "legacy" (the amplitude `band` above) -- with
        # D = 2*Gamma/f_res in ppm, as multiscan logs it. Until 2026-12-17 single
        # mode logged the amplitude peak and main's band: that pair is still
        # computed and goes to the _amplitude comparison datalog.
        if bits_mag is not None and bits_ph is not None:
            Vmag_fit, Vphase_fit = self._impedance_inputs(
                self._Vmag_bit_mag(np.asarray(bits_mag, dtype=float)),
                self._Vphase_bit_phase(np.asarray(bits_ph, dtype=float)),
                SG_window_size, points)
            pub_fres, pub_gamma = self.impedance_sweep(
                self._overtone_int, freq_range, Vmag_fit, Vphase_fit, band)
        else:
            # no raw counts (a caller from before 2026-12-17): the legacy pair
            pub_fres, pub_gamma = float(frequency_resonance), 0.5 * float(Qfac_fit)
        if pub_fres and np.isfinite(pub_fres) and pub_fres > 0:
            dissipation_ppm = 2.0 * pub_gamma / pub_fres * 1e6
        else:
            dissipation_ppm = float("nan")
        self._frequency_buffer.append(pub_fres)
        self._dissipation_buffer.append(dissipation_ppm)
        # main's pair of the same sweep, for the _amplitude comparison datalog:
        # D = band / F in ppm, as main publishes it since 2026-12-18 (it was
        # band/1e6, main's old unit)
        self._frequency_buffer_a.append(frequency_resonance)
        self._dissipation_buffer_a.append(resonance.dissipation_ppm(band))

        self._temperature_buffer.append(temperature)

        # No mean exists until the circular buffer has filled. NaN is what the
        # ring buffers themselves use for "no datum yet", and the GUI keys its
        # warm-up state off exactly that: a NaN newest frequency is what puts
        # the status on "processing..." instead of drawing a point. Assigning
        # them here is what keeps add3/add4/add5 below from reading unbound
        # locals for every sweep before `environment`.
        freq_range_mean = np.nan
        diss_mean = np.nan
        temperature_mean = np.nan
        freq_range_mean_a = np.nan
        diss_mean_a = np.nan

        if self._k>=self._environment:
           # robust trimmed-mean on the raw circular buffer (same
           # scheme as Multiscan.py): replaces Savitzky-Golay + np.average,
           # a linear filter with no outlier rejection. See core/averaging.py for
           # why it is not scipy's trim_mean.
           freq_range_mean = robust_mean(self._frequency_buffer.get_all(), Constants.trim_mean_proportiontocut)
           diss_mean = robust_mean(self._dissipation_buffer.get_all(), Constants.trim_mean_proportiontocut)
           freq_range_mean_a = robust_mean(self._frequency_buffer_a.get_all(), Constants.trim_mean_proportiontocut)
           diss_mean_a = robust_mean(self._dissipation_buffer_a.get_all(), Constants.trim_mean_proportiontocut)
           temperature_mean = robust_mean(self._temperature_buffer.get_all(), Constants.trim_mean_proportiontocut)


        # Centre of the next sweep window (freq_res_current, written to
        # PeakFrequenciesRT.txt by run()): raw value during warm-up, mean after.
        # ⚠️ The published frequency of the run's method, and only a finite one
        # (as multiscan since 2026-12-17): a NaN keeps the previous window.
        if self._k <= self._environment:
            _track = pub_fres
        else:
            _track = freq_range_mean
        if _track is not None and np.isfinite(_track):
            self.freq_res_current = _track if self._k <= self._environment else int(_track)


        # true Unix epoch in microseconds: time(), not "naive local now() -
        # naive 1970-01-01", which is local wall-clock seconds posing as an
        # epoch (see Multiscan.elaborate_multi). Only differences of these
        # stamps are used in single mode, so nothing displayed moves; the
        # clock is the same as multiscan's so the two can never be mixed wrong.
        ts_mult=1e6
        w = int(time() * ts_mult)
        # sweep plot: filtered amplitude and raw phase
        self._parser1.add1(filtered_mag)
        self._parser2.add2(phase)
        # The same sweep multiscan ships for the Raw Data View -- baseline-
        # corrected amplitude and raw phase over the sweep's own axis -- in the
        # slot of the one overtone this mode interrogates. The view reads the
        # slots by overtone index in both modes, so it needs no second path.
        _slots = len(Constants.overtone_dummy)
        _freq_list, _amp_list, _phase_list = [0] * _slots, [0] * _slots, [0] * _slots
        _freq_list[self._overtone_int] = np.asarray(self._readFREQ).tolist()
        _amp_list[self._overtone_int] = np.asarray(mag_beseline_corrected).tolist()
        _phase_list[self._overtone_int] = np.asarray(phase).tolist()
        self._parser1.add_A_multi([_freq_list, _amp_list])
        self._parser2.add_P_multi([_freq_list, _phase_list])
        # Adds new calculated data (resonance frequency and dissipation) to internal queues
        # field 2: main's pair of the same sweeps, for the _amplitude datalog
        self._parser3.add3([w, freq_range_mean, freq_range_mean_a])
        self._parser4.add4([w, diss_mean, diss_mean_a])
        self._parser5.add5([w,temperature_mean])
        # TEC current (mA) as read between sweeps by run()
        self._parser_current_tec.addCurrentTec([w, self._current_tec])


    # ---- construction and port setup (GUI process, before start()) ----
    def __init__(self, parser_process):
        """
        :param parser_process: the Worker's ParserProcess (queues to the GUI).
        :type parser_process: ParserProcess.
        """
        multiprocessing.Process.__init__(self)
        # set by stop() (or on link loss) to end the acquisition loop
        self._exit = multiprocessing.Event()

        # One ParserProcess serves every channel; the aliases name the channel
        self._parser1 = parser_process
        self._parser2 = parser_process
        self._parser3 = parser_process
        self._parser4 = parser_process
        self._parser5 = parser_process
        self._parser6 = parser_process
        # the G/B message of the impedance chain (2026-12-17)
        self._parser_GB_multi = parser_process
        # the run's measurement method, set by the Worker through
        # set_estimator() BEFORE start(); None = Constants.IMPEDANCE_ESTIMATOR
        self._estimator = None

        self._parser_current_tec = parser_process

        self._serial = serial.Serial()

        # Last temperature / PID values sent to the board: _Temperature_PID_control
        # sends a command only when the GUI file holds a different value.
        self.temperature_set_old = 0
        self.cycling_time_set_old = 0
        self.P_share_set_old = 0
        self.I_share_set_old = 0
        self.D_share_set_old = 0

        # last TEC enable state sent (X0/X1)
        self.ctrl_bool_pre = 0
        # TEC status and MTD415T error register, from the sweep's last line
        self._data_status = 0
        self._error_register_bit = 0
        # tracked resonance frequency (Hz), centre of the next sweep window
        self.freq_res_current = None
        # sweep counter used to switch from PeakFrequencies.txt to the RT file
        self._just_another_counter = 0
        # TEC current in mA (< 0 heating, > 0 cooling)
        self._current_tec = 0
        # last readable PeakFrequenciesRT.txt content, fallback of a bad read
        self._last_valid_rt_frequencies = None

    def open(self, port,
                   speed = Constants.serial_default_overtone,
                   timeout = Constants.serial_read_timeout_s,
                   writeTimeout = Constants.serial_write_timeout_s):
        """
        :param port: Serial port name :type port: str.
        :param speed: Overtone selected for the analysis (its frequency in Hz,
            as listed by get_speeds()) :type speed: str.
        :param timeout: Sets current read timeout :type timeout: float (seconds).
        :param writeTimeout: Sets current write timeout :type writeTimeout: float (seconds).
        :return: True if the port is available :rtype: bool.

        Configures the port (not opened here: run() opens it in the child
        process) and resolves the overtone index ``_overtone_int``, falling
        back to the fundamental on an unknown value.
        """
        self._serial.port = port
        self._serial.baudrate = Constants.serial_default_speed #115200
        self._serial.stopbits = serial.STOPBITS_ONE
        self._serial.bytesize = serial.EIGHTBITS
        self._serial.timeout = timeout
        self._serial.write_timeout = writeTimeout

        peaks_mag = self.load_frequencies_file()

        try:
           self._overtone = float(speed)
        except:
           print(TAG, "Warning: wrong frequency selection, set default to {} Hz Fundamental".format(peaks_mag[0]))
           self._overtone = peaks_mag[0]

        self._overtone_int = None
        for i in range(len(peaks_mag)):
            if self._overtone == peaks_mag[i]:
               self._overtone_int = i
        if self._overtone_int == None:
           print(TAG, "Warning: wrong frequency selection, set default to {} Hz Fundamental".format(peaks_mag[0]))
           self._overtone_int = 0

        print(self._is_port_available(self._serial.port))

        return self._is_port_available(self._serial.port)

    # ---- acquisition loop (child process) ----
    def run(self):
        """Acquisition loop of the child process, until ``_exit`` is set.

        Each iteration: sweep command, read the sweep lines, convert them,
        TEC current read, pending GUI requests (PID read, TEC reset),
        temperature/PID forwarding, elaborate(), status to parser6. A sweep
        that cannot be read or parsed sets ``_flag_error_usb`` and is skipped.
        """
        # per-sweep error flags: _err1/_err2 band edge not found (left/right),
        # _flag_error_usb serial write/read/parse failure
        self._flag_error_usb = 0
        self._err1 = 0
        self._err2 = 0

        coeffs_all = self.baseline_coeffs()

        if self._is_port_available(self._serial.port):

            samples = Constants.argument_default_samples

            if not self._serial.isOpen():
                self._serial.open()
                # sweep counter
                k = 0
                print(TAG,' Buffering and processing early raw data...')

                timestamp = time()
                # ring buffers of the running means (environment sweeps); the
                # *_a pair holds main's amplitude estimate for the _amplitude log
                self._environment = Constants.environment
                self._frequency_buffer   = RingBuffer(self._environment)
                self._dissipation_buffer = RingBuffer(self._environment)
                self._temperature_buffer = RingBuffer(self._environment)
                self._frequency_buffer_a   = RingBuffer(self._environment)
                self._dissipation_buffer_a = RingBuffer(self._environment)


                while not self._exit.is_set():

                    self._just_another_counter =  self._just_another_counter + 1

                    # Sweep window: around the calibrated peak (PeakFrequencies.txt)
                    # during warm-up, then around the tracked one (PeakFrequenciesRT.txt).
                    if (self._just_another_counter < Constants.environment):
                        (overone_name, overtone_value,
                         fStep, readFREQ, SG_window_size,
                         Spline_points, Spline_factor) = self.get_frequencies(samples)
                    else:
                        (overone_name, overtone_value,
                         fStep, readFREQ, SG_window_size,
                         Spline_points, Spline_factor) = self.get_frequencies_RT(samples, self._overtone_int)

                    # per-sweep arrays: amplitude (dB), phase (deg), raw ADC counts
                    # (input of the impedance chain), frequency axis (sweep dump only)
                    data_mag = np.linspace(0,0,samples)
                    data_ph  = np.linspace(0,0,samples)
                    bits_mag = np.zeros(samples)
                    bits_ph  = np.zeros(samples)
                    data_f = np.linspace(0,0,samples)

                    try:
                        # ADC counts -> dB / deg: 12-bit ADC at 3.3 V; VCP is the
                        # 0.9 V centre of the gain/phase detector outputs, slopes
                        # 30 mV/dB and 10 mV/deg after the /2 and /1.5 dividers
                        vmax = 3.3
                        bitmax = 4096
                        ADCtoVolt = vmax / bitmax
                        VCP = 0.9

                        # start of the sweep, for the read timeout
                        timeStart = time()

                        # ---- sweep command ----
                        if (self.freq_res_current is not None):
                            pass

                        cmd = str(self._startFreq) + ';' + str(self._stopFreq) + ';' + str(int(fStep)) + '\n'
                        # nothing should be waiting here; anything that is would be
                        # read as the head of this sweep -- discard it, board quiet
                        if self._serial.inWaiting():
                            self._resync_serial("bytes waiting before the sweep command")
                        self._serial.write(cmd.encode())

                        sleep(Constants.WRITE_SERIAL_WAIT)
                        # releases a sweep the host driver holds (macOS 27, see serialLink)
                        _guard = StallGuard(self._serial, self._on_serial_kick)

                        buffer = ''
                        strs = ["" for x in range(samples + 2)]
                        self._error_register_bit = 0

                    except:
                        print(TAG, "Info: exception at serial write fail", end='\n')
                        Log.i(TAG, "Info: exception at serial write fail")
                        self._flag_error_usb = 1

                    if self._flag_error_usb == 0:
                        try:

                            # ---- read the sweep until the end-of-sweep 's' ----
                            while 1:
                                 self.byte_at_port = self._serial.inWaiting()
                                 # Nothing waiting: yield for a millisecond. read(0)
                                 # returns at once, so without this the loop turned
                                 # ~350 000 times per sweep at 100 % of a core.
                                 if self.byte_at_port == 0:
                                     sleep(0.001)
                                 chunk = self._serial.read(self.byte_at_port).decode(Constants.app_encoding)
                                 buffer += chunk
                                 if chunk:
                                     _guard.data()
                                 else:
                                     _guard.idle()

                                 _time_elapsed = time() - timeStart

                                 # check for EOM character: only the end-of-sweep
                                 # line carries an 's', so the chunk just read is
                                 # where it appears -- no need to rescan the buffer
                                 if 's' in chunk:
                                     sleep(Constants.SLEEP_EOM_SINGLE)
                                     break

                                 # a sweep that never ends must not freeze the loop
                                 if  _time_elapsed > Constants.TIME_ELAPSED_TIMEOUT:
                                     print(TAG, "Info: timeout on serial read", end='\n')
                                     self._flag_error_usb = 1
                                     # flush only once the board is quiet (see serialLink)
                                     self._resync_serial("sweep timeout")
                                     break

                            # ---- parse the sweep ----
                            if ( self._flag_error_usb == 0 ):
                                data_raw = buffer.split('\n')
                                length = len(data_raw)

                                # a complete sweep is samples + 1 lines: more means it overran
                                if length > Constants.argument_default_samples + 2:
                                    print (TAG, "Info: exceed read buffer length = ", length, end='\n')
                                    self._flag_error_usb = 1
                                    data_mag = np.linspace(0,0,samples)
                                    data_ph  = np.linspace(0,0,samples)
                                    data_raw = ""
                                    buffer = ""
                                    # resync with the board quiet (see serialLink)
                                    self._resync_serial("sweep longer than expected")
                                    self._flag_error_usb = 1

                                elif length != Constants.argument_default_samples + 1:
                                    # ⚠️ A complete sweep is `samples` data lines plus the
                                    # temperature line. A shorter one used to be parsed with
                                    # a tail of zeros, and one line over parsed nothing
                                    # (2026-12-17). Not a sweep: reported by the except below.
                                    raise ValueError("sweep of {} lines, expected {}".format(
                                        length - 1, Constants.argument_default_samples))
                                else:
                                    for i in range (length):
                                        strs[i] = data_raw[i].split(';')

                                    # ADC counts -> amplitude (dB) and phase (deg)
                                    for i in range (length - 1):
                                        bits_mag[i] = float(strs[i][0])
                                        bits_ph[i] = float(strs[i][1])
                                        data_mag[i] = float(strs[i][0]) * ADCtoVolt / 2
                                        data_mag[i] = (data_mag[i]-VCP) / 0.03
                                        data_ph[i] = float(strs[i][1]) * ADCtoVolt / 1.5
                                        data_ph[i] = (data_ph[i]-VCP) / 0.01

                                    # raw sweep dump, single-overtone mode.
                                    # Development tool, off by default and confined to
                                    # common/sweepDump.py. Nothing else reads these files.
                                    if SweepDump.is_enabled():
                                        for i in range (length - 1):
                                            data_f[i] =  self._startFreq + i * fStep

                                        SweepDump.save_sweep(self._overtone_int, data_f,
                                                             data_mag, data_ph)
                                        # the raw divider voltages, as multiscan writes them
                                        # (g<n>.txt, docs/DATA_FORMAT_sweep_data.md)
                                        SweepDump.save_sweep(self._overtone_int, data_f,
                                                             bits_mag * ADCtoVolt / 2 - Constants.V_MAG_DECADE_OFFSET,
                                                             bits_ph * ADCtoVolt / 1.5, prefix="g")

                                    # last line: temperature (degC); TEC status; MTD415T error register
                                    data_temp = float((strs[length -1][0]))
                                    self._data_status = int((strs[length -1][1]))
                                    self._error_register_bit = int((strs[length -1][2]))

                                    # decode the register and report the CHANGES to the GUI
                                    # (System Log): one line when an error appears, one when it
                                    # clears. It used to print every bit on every sweep, to
                                    # the console only. See common/tecStatus.py.
                                    self._tec_errors_pre = report_error_changes(
                                        decode_error_register(self._error_register_bit),
                                        getattr(self, "_tec_errors_pre", None),
                                        self._parser6.add_message)

                        except Exception as e:
                                print(TAG, "Info: exception at serial port read process: "
                                      "{}: {}".format(type(e).__name__, e), end='\n')
                                Log.i(TAG, "Info: exception at serial port read process: "
                                      "{}: {}".format(type(e).__name__, e))
                                data_mag = np.linspace(0,0,samples)
                                data_ph  = np.linspace(0,0,samples)
                                data_raw = ""
                                buffer = ""
                                self._flag_error_usb = 1

                        # ---- TEC current ----
                        # Command "A"; reply: actual TEC current in mA, one line,
                        # x < 0 heating, x > 0 cooling.
                        try:
                            sleep(0.1)
                            self._serial.reset_input_buffer()
                            self._serial.reset_output_buffer()
                            in_message = 'A' + '\n'
                            self._serial.write(in_message.encode())
                            # one line within a deadline (see serialLink)
                            out_message = read_reply_line(self._serial)
                            self._current_tec = float(out_message)

                        except:
                            print ("Warning: Unable to read TEC current ")
                            # TODO: a failed read keeps the previous value; NaN would be more honest

                        # Read PID asked from the window while this process owns the
                        # port: answered here, between sweeps, the only moment the
                        # board is listening. Costs ~0.8 s once, on request only.
                        try:
                            if self._parser6.take_pid_read_request():
                                self._parser6.add_pid(read_pid(self._serial))
                        except Exception as e:
                            print(TAG, "Warning: PID read failed: {}".format(e))

                        # TEC Reset asked while this process owns the port: X0 / X1 / X0
                        # with the standard pauses, run here between two sweeps. Through
                        # the config flag alone the 0 / 1 / 0 could reach the controller as
                        # a single X0 (bench, 2026-09-09). Costs ~4.5 s once, on request.
                        try:
                            if self._parser6.take_tec_reset_request():
                                _sent = reset_sequence(self._serial)
                                # the sequence ends with the TEC off, as the flag the GUI wrote
                                self.ctrl_bool_pre = 0
                                self._parser6.add_message("TEC reset done by the acquisition: {} "
                                                          "(Enable pin Off/On/Off, error register cleared)".format(", ".join(_sent)))
                        except Exception as e:
                            print(TAG, "Warning: TEC reset failed: {}".format(e))

                        try:
                            self._Temperature_PID_control()
                        except:
                            print(TAG, "Info: exception set temperature control failed", end='\n')
                            self._flag_error_usb = 1

                    # ---- processing (only a sweep read without errors) ----
                    if self._flag_error_usb == 0:
                        # move the sweep window to the tracked resonance
                        if (self.freq_res_current is not None):
                            self.set_frequencies_RT(self._overtone_int , self.freq_res_current)

                        try:
                            self.elaborate(k, coeffs_all, readFREQ, samples,data_mag, data_ph, data_temp, SG_window_size, Spline_points, Spline_factor, timestamp,
                                           bits_mag=bits_mag, bits_ph=bits_ph)

                        except ValueError:
                            print(TAG, "Info: exception value error elaborate data", end=('\n'))
                            Log.i(TAG, "Info: exception value error elaborate data")
                        except:
                            if (k > Constants.environment):
                                print(TAG, "Info: exception general error elaborate data", end=('\n'))
                                Log.i(TAG, "Info: exception general error elaborate data")


                    # status: band-edge errors, sweep counter, serial error, TEC status
                    # and error register
                    self._parser6.add6([self._err1, self._err2, k, self._flag_error_usb, None, self._data_status,
                                        self._error_register_bit])  # the GUI locks the TEC buttons on it
                    # the board is gone (unplugged, re-enumerated): no write or read will ever
                    # succeed again, so end the run instead of looping on errors for ever; the
                    # GUI sees the process end and goes to Disconnected (2026-12-17)
                    if self._link_lost():
                        break

                    self._err1 = 0
                    self._err2 = 0
                    self._flag_error_usb = 0
                    k += 1

                try:
                    self._serial.close()
                except Exception:
                    pass            # a device node that is gone cannot be closed cleanly

    def _link_lost(self):
        """True, once said, when this sweep failed AND the port is gone.

        ⚠️ _flag_error_usb alone is not "unplugged": a sweep timeout, a corrupt
        line or a failed TEC command raise it too, and those pass. The observable
        that tells the two apart is the device node: a board that was unplugged
        or re-enumerated is no longer listed by get_ports().
        """
        if not self._flag_error_usb:
            return False
        try:
            if self._is_port_available(self._serial.port):
                return False
        except Exception:
            return False
        text = ("Serial link lost: {} is gone (board unplugged or re-enumerated); "
                "acquisition ended".format(self._serial.port))
        print(TAG, text)
        Log.w(TAG, text)
        self._parser6.add_message(text)
        self._exit.set()
        return True

    def _Temperature_PID_control(self):
        """Forward to the board what the GUI wrote into
        ``Constants.manual_frequencies_path``: temperature setpoint (T),
        PID cycling time / P / I / D (C, P, I, D) and the TEC enable (X0/X1),
        each only when it changed since the last call. Row 5 is a one-shot
        "send the setpoint again" flag, cleared here after use.
        """
        param = loadtxt(Constants.manual_frequencies_path)

        temperature_set = param[0]
        cycling_time_set = param[1]
        P_share_set= param[2]
        I_share_set = param[3]
        D_share_set = param[4]
        _var_bool = param[5]
        _ctrl_bool = param[6]

        if temperature_set != self.temperature_set_old:
            temperature_msg = 'T' + str(int(temperature_set)) + '\n'
            self._serial.write(temperature_msg.encode())
            self.temperature_set_old = temperature_set

        if cycling_time_set != self.cycling_time_set_old:
            cycling_time_msg = 'C' + str(int(cycling_time_set)) + '\n'
            # pause before and after each write to let the board complete it
            sleep(0.2)
            self._serial.write(cycling_time_msg.encode())
            sleep(0.2)
            self.cycling_time_set_old = cycling_time_set
            # the only trace that a PID parameter really left this process;
            # routed to the GUI so that the System Log shows it too
            self._parser6.add_message("PID sent to the controller: {}".format(cycling_time_msg.strip()))

        if P_share_set != self.P_share_set_old:
            P_Share_msg = 'P' + str(int(P_share_set)) + '\n'
            sleep(0.2)
            self._serial.write(P_Share_msg.encode())
            sleep(0.2)
            self.P_share_set_old = P_share_set
            # the only trace that a PID parameter really left this process;
            # routed to the GUI so that the System Log shows it too
            self._parser6.add_message("PID sent to the controller: {}".format(P_Share_msg.strip()))

        if I_share_set != self.I_share_set_old:
            I_Share_msg = 'I' + str(int(I_share_set)) + '\n'
            sleep(0.2)
            self._serial.write(I_Share_msg.encode())
            sleep(0.2)
            self.I_share_set_old = I_share_set
            # the only trace that a PID parameter really left this process;
            # routed to the GUI so that the System Log shows it too
            self._parser6.add_message("PID sent to the controller: {}".format(I_Share_msg.strip()))

        if D_share_set != self.D_share_set_old:
            D_Share_msg = 'D' + str(int(D_share_set)) + '\n'
            sleep(0.2)
            self._serial.write(D_Share_msg.encode())
            sleep(0.2)
            self.D_share_set_old = D_share_set
            # the only trace that a PID parameter really left this process;
            # routed to the GUI so that the System Log shows it too
            self._parser6.add_message("PID sent to the controller: {}".format(D_Share_msg.strip()))

        # TEC enable switch changed
        if (_ctrl_bool != self.ctrl_bool_pre):
            cmd = 'X' + str(int(_ctrl_bool)) + '\n'
            sleep(0.5)
            self._serial.write(cmd.encode())
            sleep(0.5)
            self.ctrl_bool_pre = _ctrl_bool
            # the only trace that the switch really left this process
            self._parser6.add_message("TEC switched by the acquisition: {}".format(cmd.strip()))

        # one-shot setpoint resend, then clear the flag in the file
        if  (_var_bool) == 1.0:
            temperature_msg = 'T' + str(int(temperature_set)) + '\n'
            sleep(0.5)
            self._serial.write(temperature_msg.encode())
            sleep(0.5)
            _path = Constants.manual_frequencies_path
            np.savetxt( _path,  np.row_stack( [param[0], param[1], param[2], param[3],param[4], 0.0, param[6]] ), fmt='%d' )

    # ---- serial link (2026-12-11, see common/serialLink.py) ----
    def _on_serial_kick(self, silence):
        """A sweep went silent and got an empty line: count it and say so (System Log rate-limited)."""
        self._serial_kicks = getattr(self, "_serial_kicks", 0) + 1
        text = ("Serial stall: no data for {:.1f} s in the sweep, empty line sent to release it "
                "(host USB serial driver, macOS 27) -- #{}").format(silence, self._serial_kicks)
        print(TAG, text)
        Log.i(TAG, text)
        if self._serial_kicks <= 3 or self._serial_kicks % 50 == 0:
            self._parser6.add_message(text)

    def _resync_serial(self, why):
        """Discard what the board is still sending, then flush, with the port quiet."""
        dropped = drain_until_quiet(self._serial)
        self._serial.reset_output_buffer()
        text = "Serial resync ({}): {} bytes discarded".format(why, dropped)
        print(TAG, text)
        Log.i(TAG, text)

    # ---- stop ----
    def stop(self):
        """Close the port, set ``_exit`` to end the loop, and reset
        PeakFrequenciesRT.txt to the calibrated peaks so the next run starts
        from them."""
        try:
            self._serial.close()
            print ("serial COM port is closed")
        except:
            print ("WARNING: unable to close COM port ")

        try:
            self._exit.set()
            print ("exit acquisition loop ")
        except:
            print ("WARNING: unable exit acquisition loop")

        frequency_calibration_array = self.load_frequencies_file()
        path_RT = Constants.cvs_peakfrequencies_RT_path
        np.savetxt(path_RT, np.column_stack([frequency_calibration_array,
                                             frequency_calibration_array]))

    # ---- ports, overtones and sweep windows ----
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

            for port in ports_avaiable:
                # port[2] is the hwid; Teensy 4.0 is USB VID:PID=16C0:0483
                if port[2].startswith("USB VID:PID=16C0:0483"):
                    found = True
                    port_connected.append(port[0])
            if found:
               found_ports = port_connected
            return found_ports


    @staticmethod
    def get_speeds():
        """Overtone frequencies of PeakFrequencies.txt as strings, highest
        first (the order of the GUI overtone combo)."""
        data  = loadtxt(Constants.cvs_peakfrequencies_path)
        peaks_mag = data[:,0]
        reversed_peaks_mag = peaks_mag[::-1]
        return [str(v) for v in reversed_peaks_mag]

    def _is_port_available(self, port):
        """
        :param port: Port name to be verified.
        :return: True if the port is connected to the host :rtype: bool.
        """
        for p in self.get_ports():
            if p == port:
                return True
        return False

    def get_frequencies(self, samples):
        """Sweep window of the selected overtone around the CALIBRATED peak
        (PeakFrequencies.txt); sets ``_startFreq``/``_stopFreq`` (Hz).

        :param samples: Number of samples :type samples: int.
        :return: overtone :rtype: float.
        :return: fStep, frequency step  :rtype: float.
        :return: readFREQ, frequency range :rtype: float list.
        Also returns the overtone name/value, SG window, spline points and factor.
        """
        peaks_mag = self.load_frequencies_file()
        # called for its side effect: creates the RT file if missing/unreadable
        self.load_frequencies_file_RT()

        # 5 or 10 MHz crystal, told apart by the fundamental. TODO: a
        # fundamental outside both bands leaves the window variables unbound.
        if (peaks_mag[0] >4e+06 and peaks_mag[0]<6e+06):
            switch = Overtone_Switcher_5MHz(peak_frequencies = peaks_mag)
            # 0=fundamental, 1=3th overtone and so on
            (overtone_name,overtone_value, self._startFreq, self._stopFreq, SG_window_size,spline_factor) = switch.overtone5MHz_to_freq_range(self._overtone_int)
        elif (peaks_mag[0] >9e+06 and peaks_mag[0]<11e+06):
            switch = Overtone_Switcher_10MHz(peak_frequencies = peaks_mag)
            (overtone_name, overtone_value, self._startFreq, self._stopFreq, SG_window_size,spline_factor) = switch.overtone10MHz_to_freq_range(self._overtone_int)

        # Sets the frequency step
        fStep = (self._stopFreq-self._startFreq)/(samples-1)

        # Sets spline points for fitting
        spline_points = int((self._stopFreq-self._startFreq))+1

        # Sets the frequency range for the corresponding overtone
        readFREQ = np.arange(samples) * (fStep) + self._startFreq
        return overtone_name, overtone_value, fStep, readFREQ, SG_window_size, spline_points, spline_factor

    def get_frequencies_RT(self, samples, overtone_RT):
        """As get_frequencies(), but the window is centred on the TRACKED
        peaks of PeakFrequenciesRT.txt, for overtone index ``overtone_RT``."""
        peaks_mag_current = self.load_frequencies_file_RT()

        # 5 MHz
        if (peaks_mag_current[0] >4e+06 and peaks_mag_current[0]<6e+06):
            switch = Overtone_Switcher_5MHz(peak_frequencies = peaks_mag_current)
            # 0=fundamental, 1=3th overtone and so on
            (overtone_name,
             overtone_value,
             self._startFreq,
             self._stopFreq,
             SG_window_size,spline_factor) = switch.overtone5MHz_to_freq_range(overtone_RT)

        # 10 MHz
        elif (peaks_mag_current[0] >9e+06 and peaks_mag_current[0]<11e+06):
            switch = Overtone_Switcher_10MHz(peak_frequencies = peaks_mag_current)
            (overtone_name,
             overtone_value,
             self._startFreq,
             self._stopFreq,
             SG_window_size,
             spline_factor) = switch.overtone10MHz_to_freq_range(overtone_RT)


        # Sets the frequency step
        fStep = (self._stopFreq-self._startFreq)/(samples-1)

        # Sets spline points for fitting
        spline_points = int((self._stopFreq-self._startFreq))+1

        # Sets the frequency range for the corresponding overtone
        readFREQ = np.arange(samples) * (fStep) + self._startFreq
        return overtone_name, overtone_value, fStep, readFREQ, SG_window_size, spline_points, spline_factor


    def get_freq_range_RT(self):
        """Frequency axis (Hz) of the current sweep window of the selected
        overtone, from PeakFrequenciesRT.txt (x axis of the amplitude plot)."""
        peaks_mag_current = self.load_frequencies_file_RT()
        samples = Constants.argument_default_samples

        # 5 MHz
        if (peaks_mag_current[0] >4e+06 and peaks_mag_current[0]<6e+06):
            switch = Overtone_Switcher_5MHz(peak_frequencies = peaks_mag_current)
            # 0=fundamental, 1=3th overtone and so on
            (overtone_name,
             overtone_value,
             self._startFreq,
             self._stopFreq,
             SG_window_size,spline_factor) = switch.overtone5MHz_to_freq_range(self._overtone_int)

        # 10 MHz
        elif (peaks_mag_current[0] >9e+06 and peaks_mag_current[0]<11e+06):
            switch = Overtone_Switcher_10MHz(peak_frequencies = peaks_mag_current)
            (overtone_name,
             overtone_value,
             self._startFreq,
             self._stopFreq,
             SG_window_size,
             spline_factor) = switch.overtone10MHz_to_freq_range(self._overtone_int)


        # Sets the frequency step
        fStep = (self._stopFreq-self._startFreq)/(samples-1)

        # Sets the frequency range for the corresponding overtone
        freq_range_RT = np.arange(samples) * (fStep) + self._startFreq
        return freq_range_RT

    def set_frequencies_RT(self, overtone_RT, frequency_RT):
        """Write ``frequency_RT`` (Hz) as the tracked peak of overtone index
        ``overtone_RT`` in PeakFrequenciesRT.txt (both columns)."""
        frequency_array_RT = self.load_frequencies_file_RT()

        frequency_array_RT[overtone_RT] = frequency_RT
        path_RT = Constants.cvs_peakfrequencies_RT_path
        np.savetxt(path_RT, np.column_stack([frequency_array_RT, frequency_array_RT]))

    # ---- runtime files ----
    # calibrated peaks of PeakFrequencies.txt (common/runtimeFiles.py)
    load_frequencies_file = staticmethod(runtimeFiles.load_frequencies_file)

    def load_frequencies_file_RT(self):
        """
        Loads the current values of resonance frequencies from RT file.
        Falls back to last valid frequencies if file is empty or corrupted.

        Returns:
            numpy.ndarray: Array of peak frequencies
        """
        try:
            # Try to load the RT frequencies file
            data = loadtxt(Constants.cvs_peakfrequencies_RT_path)
            if data.size > 0:  # Check if file contains data
                peaks_mag_RT = data[:,0]
                # Store the valid frequencies for future fallback
                self._last_valid_rt_frequencies = peaks_mag_RT.copy()
                return peaks_mag_RT
            else:
                if self._last_valid_rt_frequencies is not None:
                    return self._last_valid_rt_frequencies

                # nothing valid yet: re-seed the RT file from the calibrated peaks
                else:
                    print(TAG, "Warning: No last valid frequencies available, initializing from base frequencies")
                    base_freqs = self.load_frequencies_file()
                    self._last_valid_rt_frequencies = base_freqs.copy()
                    path_RT = Constants.cvs_peakfrequencies_RT_path
                    np.savetxt(path_RT, np.column_stack([base_freqs, base_freqs]))
                    return base_freqs

        except (IOError, ValueError):
            if self._last_valid_rt_frequencies is not None:
                return self._last_valid_rt_frequencies

            # nothing valid yet: re-seed the RT file from the calibrated peaks
            else:
                print(TAG, "Warning: No last valid frequencies available, initializing from base frequencies")
                base_freqs = self.load_frequencies_file()
                self._last_valid_rt_frequencies = base_freqs.copy()
                path_RT = Constants.cvs_peakfrequencies_RT_path
                np.savetxt(path_RT, np.column_stack([base_freqs, base_freqs]))
                return base_freqs


    def load_calibration_file(self):
        """Full calibration sweep (Calibration_5MHz or _10MHz file, chosen by
        the fundamental): returns (frequency Hz, amplitude dB, phase deg)."""
        peaks_mag = self.load_frequencies_file()

        # TODO: a fundamental outside both bands leaves `filename` unbound
        if (peaks_mag[0] >4e+06 and peaks_mag[0]<6e+06):
           filename = Constants.csv_calibration_path
        elif (peaks_mag[0] >9e+06 and peaks_mag[0]<11e+06):
           filename = Constants.csv_calibration_path10

        data  = loadtxt(filename)
        freq_all  = data[:,0]
        mag_all   = data[:,1]
        phase_all = data[:,2]
        return freq_all, mag_all, phase_all
