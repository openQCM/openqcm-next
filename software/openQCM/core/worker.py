"""GUI-side Worker of openQCM NEXT: the bridge between the GUI and the
acquisition process.

Runs in the GUI process. ``MainWindow`` (ui/mainWindow.py) builds a fresh
``Worker`` for every START, calls ``start()``, then on every plot-timer tick
calls the ``consume_queue*`` methods and reads the ``get_*`` accessors to draw.

Processes
---------
* ``start()`` builds a ``ParserProcess`` (processors/Parser.py) that only HOLDS
  the multiprocessing queues and the request Events -- it is never started --
  and hands it to the acquisition process chosen by the source:
  ``SerialProcess`` (Single), ``MultiscanProcess`` (Multiscan) or
  ``CalibrationProcess`` (Peak Detection). That child process owns the serial
  port and puts its results on the queues.
* ``stop()`` drains every queue and stops the child; ``close()`` joins it and
  releases the queues' pipes and semaphores before the next Worker is built.

Data flow
---------
child process --(Parser.addX)--> Queue --(consume_queueX, GUI tick)-->
``_queue_dataX`` handler --> ring buffer / latest-value slot --> ``get_*``.
Every drain that brought something ``_update_plot`` draws bumps
``_data_revision``; the window redraws only when it moved.

Datalog
-------
The datalog CSV is written HERE, in the GUI process, by ``store_data()``,
which runs on every temperature message (``_queue_data5``). Single mode writes
one row per sweep; Multiscan one row per closed cycle of overtones (or one
averaged row per user sampling interval). Files go to
``Constants.csv_export_path`` via common/fileStorage.py; the name carries the
START timestamp and the measurement method (see ``get_csv_filename``).

Time stamps carried by the queues are Unix epoch in MICROSECONDS (``time()``
* 1e6, stamped by the child process). Per-overtone lists are indexed by
overtone slot 0..4 (fundamental, 3rd, 5th, 7th, 9th), ``Constants.overtone_dummy``.
"""
from multiprocessing import Queue

from openQCM.core.constants import Constants, SourceType
from openQCM.processors.Parser import ParserProcess
from openQCM.processors.Serial import SerialProcess
from openQCM.processors.Calibration import CalibrationProcess
from openQCM.processors.Multiscan import MultiscanProcess
from openQCM.common.fileStorage import FileStorage
from openQCM.common import runtimeFiles
from openQCM.common.logger import Logger as Log
from openQCM.core.ringBuffer import RingBuffer
import numpy as np
from time import time

from time import strftime, localtime

from time import sleep


# Prefix of this module's console/log lines. Empty on purpose: the System Log
# already stamps every line with its time.
TAG = ""

class Worker:
    """One acquisition run: the queues, the child process, the GUI-side
    buffers the plots read, and the datalog writer."""

    def __init__(self,QCS_on = None,
                      port = None,
                      speed = Constants.serial_default_overtone,
                      samples = Constants.argument_default_samples,
                      source = SourceType.serial,
                      export_enabled = False,
                      sampling_time = None,
                      estimator = None):
        """Create the queues and empty buffer slots; nothing is started here.

        :param QCS_on: unused, kept for call compatibility.
        :param port: serial port the acquisition process opens on start (str).
        :param speed: overtone selection (Single) or source-specific setting,
            passed unchanged to the process's ``open()`` (str).
        :param samples: points per sweep; overwritten per source in start().
        :param source: SourceType: serial (Single), multiscan, calibration
            (Peak Detection).
        :param export_enabled: Single mode only: also save every raw sweep as
            a TXT file beside the datalog.
        :param sampling_time: Multiscan datalog interval in seconds; -1 = one
            row per cycle (see store_data).
        :param estimator: the run's measurement method, "lorentzian",
            "argmax" or "legacy"; None = Constants.IMPEDANCE_ESTIMATOR.
        """
        # ---- queues filled by the acquisition process (via ParserProcess) ----
        self._queue1 = Queue()       # last sweep amplitude
        self._queue2 = Queue()       # last sweep phase
        self._queue3 = Queue()       # [time, frequency(, main's frequency)]
        self._queue4 = Queue()       # [time, dissipation(, main's band/1e6)]
        self._queue5 = Queue()       # temperature: the datalog clock

        self._queueCurrentTec = Queue()  # [time, TEC current]

        self._queue6 = Queue()       # status: error flags, overtone, TEC status

        self._queue_F_multi = Queue()    # Multiscan: per-overtone frequency
        self._queue_D_multi = Queue()    # Multiscan: per-overtone dissipation

        self._queue_A_multi = Queue()    # per-overtone amplitude sweep (Raw Data View)
        self._queue_P_multi = Queue()    # per-overtone phase sweep
        # exact conductance / susceptance spectra (impedance panel)
        self._queue_GB_multi = Queue()
        # lines the acquisition process wants the operator to read
        self._queue_message = Queue()
        # the controller's PID as read by the acquisition process on request
        self._queue_pid = Queue()
        self._pid_reported = None
        # bumped once per consume call that took at least one message feeding
        # something _update_plot draws. The window redraws only when this
        # moved (or its own view state changed).
        self._data_revision = 0

        # ---- buffers; the real objects are built by reset_buffers() ----
        # latest sweep per overtone (replaced, not appended)
        self._A_multi_buffer = None
        self._P_multi_buffer = None
        self._F_Sweep_multi_buffer = None

        # latest exact G/B spectrum per overtone (impedance panel)
        self._G_exact_buffer = None
        self._B_exact_buffer = None
        self._F_G_multi_buffer = None
        self._fr_G_buffer = None
        self._gam_G_buffer = None
        self._delta_G_buffer = None
        # the two half-height crossings Gamma was measured from, and that
        # height in raw G units: [f_left, f_right, half_level] per overtone
        self._band_G_buffer = None
        self._GB_seq = None
        self._fit_G_buffer = None

        # Single / Peak Detection buffers
        self._data1_buffer = None # last sweep amplitude
        self._data2_buffer = None # last sweep phase
        self._d1_buffer = None  # Frequency     type RingBuffer
        self._d2_buffer = None  # Dissipation   type RingBuffer
        self._d3_buffer = None  # Temperature   type RingBuffer

        self._data_current_tec_buffer = None # TEC current  type RingBuffer

        self._t1_buffer = None  # time (frequency) type RingBuffer
        self._t2_buffer = None  # time (dissipation) type RingBuffer
        self._t3_buffer = None  # time (temperature) type RingBuffer
        # status fields from queue6 (see _queue_data6)
        self._ser_error1 = 0
        self._ser_error2 = 0
        self._ser_err_usb= 0
        self._control_k = 0

        # Multiscan: history ring buffer per overtone
        self._F_multi_buffer = None
        self._D_multi_buffer = None

        # Multiscan: latest value per overtone, read by the datalog
        self._F_store = None
        self._D_store = None
        # main's pair for the comparison datalog (branch, DATALOG_AMPLITUDE_TOO)
        self._F_store_a = None
        self._D_store_a = None
        self._F_store_buffer_a = None
        self._D_store_buffer_a = None
        self._F_store_buffer_averaging_a = None
        self._D_store_buffer_averaging_a = None
        self._time_buffer = None
        self._time_store = None

        # overtone index last reported by the status queue (queue6)
        self._overtone_number = 0
        # the datalog clock (multiscan): which overtone the last temperature
        # message belonged to, and whether it closed a cycle -- read from THAT
        # message, never from another queue (see _queue_data5, store_data)
        self._cycle_overtone = 0
        self._cycle_end = False
        self._cycle_F = None
        self._cycle_D = None
        self._cycle_F_a = None
        self._cycle_D_a = None

        # TEC status as last reported by the status queue
        self._TEC_status = 0
        # the MTD415T error register as the last temperature sample carried it
        self._TEC_error_register = 0

        # the child process and the (never started) parser holding the queues
        self._acquisition_process = None
        self._parser_process = None

        # peak-detection (calibration) user-cancellation flag, latched
        # from the -1 sentinel that CalibrationProcess emits on parser5 when the
        # user presses Stop mid-sweep. Read by the GUI via is_calibration_cancelled().
        self._calibration_cancelled = False

        # run configuration
        self._port = port     # serial port
        # overtone (str) in Single mode; passed to the process's open()
        self._speed = speed
        self._samples = samples
        self._source = source
        self._export = export_enabled

        # latest Single-mode frequency / dissipation, written to the datalog
        self._d1_store = None
        self._d2_store = None

        # Single mode, filled by get_frequencies() in start()
        self._readFREQ = None # sweep frequency axis
        self._fStep    = None # sweep step
        self._overtone_name  = None # fundamental/overtones name (str)
        self._overtone_value = None # fundamental/overtones value(float)

        self._count = 0 # Single mode: sweep counter (raw-sweep export file names)
        # True until the first valid temperature fixes the datalog time origin
        self._flag = True
        self._timestart = 0

        # datalog file name stem, "<timestamp>", set at START
        self._csv_filename = ""

        self._sampling_time = sampling_time
        # the run's estimator, chosen in the Measurement Setup before
        # START: "lorentzian", "argmax" or "legacy"; None = default
        self._estimator = estimator
        # the datalog SAMPLING INTERVAL in seconds (see get_time_elapsed)
        self.time_elapsed = 0

        # wall-clock start of the run, in SECONDS.
        # ⚠️ Deliberately not _timestart, which is seconds in single mode and
        # epoch microseconds in multiscan -- the same unit split HANDOFF warns
        # about for start_time. A readout that must work in both modes cannot
        # be built on a value whose unit depends on the mode, and unifying
        # _timestart would move the datalog's relative-time column in both
        # processors. One private, unambiguous reference instead.
        self._run_started = None

        # when the previous datalog row was written, in SECONDS, for
        # the single-mode sampling interval. Multiscan keeps its own time_pre
        # in epoch microseconds; the two are not interchangeable.
        self._last_datalog_write = None
        # length of the Multiscan averaging ring buffers (set in reset_buffers)
        self.ring_buffer_len =  1

        # Multiscan time-controlled datalog: per-overtone ring buffers of the
        # last values, and their averages written as one row
        self._F_store_buffer = None
        self._D_store_buffer = None
        self._T_store_buffer = None

        self._F_store_buffer_averaging = None
        self._D_store_buffer_averaging = None
        self._T_store_buffer_averaging = None

    # ---- run control ----

    def start(self):
        """Reset the buffers, build the parser and the acquisition process for
        the configured source, open the port and start the child process.

        Also fixes the datalog file-name timestamp and the run's elapsed-time
        origin. Returns True when the process started, False when the port
        could not be opened.
        """
        # points per sweep, by source
        if self._source == SourceType.serial:
           self._samples = Constants.argument_default_samples
        elif self._source == SourceType.calibration:
           self._samples = Constants.calibration_default_samples
           self._readFREQ = Constants.calibration_readFREQ
        elif self._source == SourceType.multiscan:
            self._samples = Constants.argument_default_samples

        self.reset_buffers(self._samples)

        # clear any stale peak-detection cancellation flag before a new run
        self._calibration_cancelled = False

        self._parser_process = ParserProcess(self._queue1, self._queue2, self._queue3, self._queue4, self._queue5, self._queueCurrentTec, self._queue6,
                                             self._queue_F_multi, self._queue_D_multi, self._queue_A_multi, self._queue_P_multi,
                                             self._queue_GB_multi,
                                             self._queue_message, self._queue_pid)

        # the acquisition process for the source
        if self._source == SourceType.serial:
            self._acquisition_process = SerialProcess(self._parser_process)
            # single mode measures with the run's method too (2026-12-17)
            self._acquisition_process.set_estimator(self._estimator)
        elif self._source == SourceType.calibration:
            self._acquisition_process = CalibrationProcess(self._parser_process)
        elif self._source == SourceType.multiscan:
            self._acquisition_process = MultiscanProcess(self._parser_process)
            # the estimator has to be on the object BEFORE start(): the child
            # process is a pickled copy, the GUI's Constants never reach it
            self._acquisition_process.set_estimator(self._estimator)

        if self._acquisition_process.open(port=self._port, speed=self._speed):

            # Single: the sweep axis and the overtone come from the process
            if self._source == SourceType.serial:
               (self._overtone_name,
                self._overtone_value,
                self._fStep,
                self._readFREQ,
                SG_window_size,
                spline_points,
                spline_factor) = self._acquisition_process.get_frequencies(self._samples)

            elif self._source == SourceType.calibration:

                # printed as "Peak Detection" (the user-facing name), though
                # the source and the Constants are still called calibration
                print("")
                print(TAG, "Peak Detection Parameters")
                print(TAG, "Peak Detection frequency start:  {}Hz".format(Constants.calibration_frequency_start))
                print(TAG, "Peak Detection frequency stop:  {}Hz".format(Constants.calibration_frequency_stop))
                print(TAG, "Frequency range: {}Hz".format(Constants.calibration_frequency_stop-Constants.calibration_frequency_start))
                print(TAG, "Number of samples: {}".format(Constants.calibration_default_samples-1))
                print(TAG, "Sample rate: {}Hz".format(Constants.calibration_fStep))

            # The parser is NOT started: ParserProcess has no run() of its own,
            # it only holds the queues and the request Events, and the
            # acquisition process already received it unstarted (pickled by the
            # start() above). Starting it spawned an interpreter that imported
            # the application and exited at once: 1.3 s of CPU and 94 MB per
            # START, measured, for nothing.
            self._acquisition_process.start()

            # format the log data file: one fresh timestamp per START press.
            # The format lives in Constants; a local copy of it here is how the
            # two drift apart without anything on screen saying so.
            self._csv_filename = strftime(Constants.csv_default_prefix, localtime())

            # and one fresh elapsed-time origin with it. Measured
            # from START, not from the first datum: the warm-up is 3 sweeps in
            # development and 10 in production, and a readout frozen at 0 for
            # the first 15-20 s of a run looks broken rather than warming up.
            self._run_started = time()
            self._last_datalog_write = None

            return True

        else:
            print(TAG, 'Warning: port is not available')
            Log.i(TAG, "Warning: Port is not available")
            return False


    def stop(self):
        """Drain every queue (the last data still reach the buffers and the
        datalog), then stop the acquisition process: graceful join for Peak
        Detection, terminate() for Single / Multiscan."""
        # every queue, so the last data still reach the buffers and the datalog
        # (the TEC-current one included: its last samples used to be lost)
        self.consume_all()

        if self._acquisition_process is not None and self._acquisition_process.is_alive():
            # Signal the process to stop (sets its _exit event).
            self._acquisition_process.stop()

            if self._source == SourceType.calibration:
                # graceful shutdown for peak detection (ported from
                # openQCM Q-1 v3.0): the responsive sweep loop returns within
                # ~0.1 s of _exit being set, releasing the serial port cleanly.
                # Wait for it to exit on its own and only force terminate() as a
                # fallback, so a mid-sweep Stop does not hard-kill the process
                # and leave the serial port in a bad state.
                self._acquisition_process.join(3.0)
                if self._acquisition_process.is_alive():
                    print(TAG, "Peak detection process did not exit, forcing terminate...")
                    Log.w(TAG, "Peak detection process did not exit, forcing terminate...")
                    self._acquisition_process.terminate()
                    self._acquisition_process.join(2.0)
            else:
                # Measurement modes (serial / multiscan): terminate directly,
                # their read loops are not exit-polled.
                # https://docs.python.org/3/library/multiprocessing.html#multiprocessing.Process.terminate
                self._acquisition_process.terminate()
                sleep(1)

        # the parser is never started (see start()); stop() only sets its Event
        self._parser_process.stop()

        print(TAG, 'Running processes stopped...')
        print(TAG, 'Processes finished')
        Log.i(TAG, "Running processes stopped...")
        Log.i(TAG, "Processes finished")


    def consume_all(self):
        """Drain every queue, in the one order that is correct.

        Called by MainWindow._update_plot on every plot tick and by stop().
        ⚠️ One method for both, because the order matters and two copies of it
        had drifted apart: _update_plot drained the temperature queue (which
        writes the datalog row) BEFORE F and D, the opposite of what stop() and
        the comment below require.
        """
        self.consume_queue1()
        self.consume_queue2()
        self.consume_queue3()
        self.consume_queue4()
        # ⚠️ F and D BEFORE the temperature queue: the temperature message of an
        # overtone is posted after its F and D and is what triggers the datalog
        # row (store_data), so the row must find this overtone's values already
        # in the stores. Queue order is the only ordering there is between
        # separate multiprocessing queues.
        self.consume_queue_F_multi()
        self.consume_queue_D_multi()
        self.consume_queue5()
        self.consume_queue6()
        self.consume_queueCurrentTec()
        self.consume_queue_A_multi()
        self.consume_queue_GB_multi()
        self.consume_queue_P_multi()
        # lines for the System Log, and a Read PID answer
        self.consume_queue_message()
        self.consume_queue_pid()

    # ---- queue draining: Single / Peak Detection channels ----
    # Called through consume_all(), never one by one.
    # Each empties one queue into its _queue_dataX handler (below).

    def consume_queue1(self):
        """queue1: last sweep amplitude (all three processes) -> _data1_buffer."""
        self._drain(self._queue1, self._queue_data1)

    def consume_queue2(self):
        """queue2: last sweep phase -> _data2_buffer. Does not bump the data
        revision (no plot draws it)."""
        while not self._queue2.empty():
            self._queue_data2(self._queue2.get(False))

    def consume_queue3(self):
        """queue3: [time us, resonance frequency] (Serial; Multiscan sends a
        placeholder 0) -> _d1_buffer / _t1_buffer."""
        self._drain(self._queue3, self._queue_data3)

    def consume_queue4(self):
        """queue4: [time us, dissipation] (Serial; Multiscan sends 0) ->
        _d2_buffer / _t2_buffer."""
        self._drain(self._queue4, self._queue_data4)

    def consume_queue5(self):
        """queue5: temperature, the datalog clock (all three processes).
        Each message may write a datalog row (store_data)."""
        self._drain(self._queue5, self._queue_data5)

    def consume_queueCurrentTec(self):
        """TEC-current queue: [time us, current] (Serial, Multiscan) ->
        _data_current_tec_buffer."""
        self._drain(self._queueCurrentTec, self._queue_data_CurrentTec)

    def consume_queue6(self):
        """queue6: status fields (error flags, overtone index, TEC status and
        error register) -> latest values (see _queue_data6)."""
        self._drain(self._queue6, self._queue_data6)

    def _drain(self, queue, handler):
        """Empty ``queue`` into ``handler``; one revision step if anything came."""
        took = False
        while not queue.empty():
            handler(queue.get(False))
            took = True
        if took:
            self._data_revision += 1

    def get_data_revision(self):
        """Moves whenever a consume call brought data _update_plot draws."""
        return self._data_revision

    # ---- PID / TEC requests and process messages ----

    def consume_queue_pid(self):
        """PID queue: the answer to a Read PID the acquisition process was
        asked to make; kept until pop_pid_reported()."""
        while not self._queue_pid.empty():
            self._pid_reported = tuple(self._queue_pid.get(False))

    def pop_pid_reported(self):
        """The last answer, once; None until the process has answered."""
        reported, self._pid_reported = self._pid_reported, None
        return reported

    def request_pid_read(self):
        """Ask the running acquisition to read the PID between two sweeps."""
        parser = getattr(self, "_parser_process", None)
        if parser is None:
            return False
        parser.request_pid_read()
        return True

    def request_tec_reset(self):
        """Ask the running acquisition to reset the TEC error register
        (X0 / X1 / X0) between two sweeps, on the port it owns."""
        parser = getattr(self, "_parser_process", None)
        if parser is None:
            return False
        parser.request_tec_reset()
        return True

    def consume_queue_message(self):
        """Message queue: text from the acquisition process, printed HERE, in
        the GUI process: that is what puts it in the System Log tab and not
        only in the console."""
        while not self._queue_message.empty():
            text = self._queue_message.get(False)
            print(text)
            Log.i(TAG, text)

    # ---- queue draining: Multiscan frequency / dissipation ----

    def consume_queue_F_multi(self):
        """F_multi queue (Multiscan): [times us per overtone, frequencies per
        overtone(, main's frequencies)] -> _F_multi_buffer, _time_buffer,
        _F_store (and _F_store_a)."""
        self._drain(self._queue_F_multi, self._queue_data_F_multi)

    def consume_queue_D_multi(self):
        """D_multi queue (Multiscan): [times, dissipations per overtone(,
        main's band/1e6)] -> _D_multi_buffer, _D_store (and _D_store_a)."""
        self._drain(self._queue_D_multi, self._queue_data_D_multi)

    def _queue_data_F_multi(self, data):
        """Append one F_multi message to the per-overtone history and stores."""
        self._store_signal_values(data[1])
        self._store_signal_values_time (data[0])
        # third element: main's frequency, for the comparison datalog
        if len(data) > 2 and data[2] is not None and self._F_store_a is not None:
            for idx, value in enumerate(data[2]):
                self._F_store_a[idx] = value

    def _store_signal_values(self, values):
        """Append each overtone's frequency to its ring buffer and keep it as
        the latest value (_F_store) for the datalog."""
        size = len(values)
        for idx in range(size):
            self._F_multi_buffer[idx].append(values[idx])
            self._F_store[idx] = values[idx]

    def get_F_values_buffer(self, idx=0):
        """Frequency history of overtone ``idx`` (RingBuffer.get_all(),
        fixed length Constants.ring_buffer_samples, NaN where empty)."""
        return self._F_multi_buffer[idx].get_all()

    def _store_signal_values_time (self, values):
        """Append each overtone's time stamp (epoch us) to its ring buffer and
        keep it as the latest value (_time_store)."""
        size = len(values)
        for idx in range(size):
            self._time_buffer[idx].append(values[idx])
            self._time_store[idx] = values[idx]

    def get_time_values_buffer(self, idx = 0):
        """Time-stamp history (epoch us) of overtone ``idx``, aligned with
        get_F_values_buffer / get_D_values_buffer."""
        return self._time_buffer[idx].get_all()

    def _queue_data_D_multi(self, data):
        """Append one D_multi message to the per-overtone history and stores."""
        self._store_signal_values_D(data[1])
        # third element: main's width at -0.3 dB / 1e6, for the comparison datalog
        if len(data) > 2 and data[2] is not None and self._D_store_a is not None:
            for idx, value in enumerate(data[2]):
                self._D_store_a[idx] = value

    def _store_signal_values_D(self, values):
        """Append each overtone's dissipation to its ring buffer and keep it
        as the latest value (_D_store) for the datalog."""
        size = len(values)
        for idx in range(size):
            self._D_multi_buffer[idx].append(values[idx])
            self._D_store[idx] = values[idx]

    def get_D_values_buffer(self, idx=0):
        """Dissipation history of overtone ``idx`` (RingBuffer.get_all())."""
        return self._D_multi_buffer[idx].get_all()

    # ---- queue draining: amplitude / phase sweeps (Raw Data View) ----
    # Both Multiscan and Serial fill these; Serial puts its one sweep in the
    # slot of the overtone it interrogates and 0 in the others. Each message
    # REPLACES the stored sweep (latest sweep only, no history).

    def consume_queue_A_multi(self):
        """A_multi queue: [freq axes, amplitude sweeps] per overtone ->
        _F_Sweep_multi_buffer, _A_multi_buffer."""
        self._drain(self._queue_A_multi, self._queue_data_A_multi)

    # The phase sweep travels on its own queue. Until this existed the queue was
    # filled by MultiscanProcess on every sweep and drained by nobody, so it
    # grew without bound for the whole life of the process.
    def consume_queue_P_multi(self):
        """P_multi queue: [freq axes, phase sweeps] -> _P_multi_buffer. Does not
        bump the data revision."""
        while not self._queue_P_multi.empty():
            self._queue_data_P_multi(self._queue_P_multi.get(False))

    def _queue_data_A_multi(self, data):
        """Store the amplitude sweeps and their frequency axes."""
        self._store_signal_values_A (data[1])
        self._store_signal_values_F_sweep (data[0])

    def _queue_data_P_multi(self, data):
        """Store the phase sweeps."""
        # data[0] is the same frequency axis the amplitude queue carries, so it
        # is not stored a second time
        self._store_signal_values_P (data[1])

    def _store_signal_values_A (self, values):
        """Replace the amplitude sweep of every overtone slot."""
        size = len(values)
        for idx in range(size):
            self._A_multi_buffer[idx] = values[idx]

    def _store_signal_values_P (self, values):
        """Replace the phase sweep of every overtone slot."""
        size = len(values)
        for idx in range(size):
            self._P_multi_buffer[idx] = values[idx]

    def _store_signal_values_F_sweep (self, values):
        """Replace the sweep frequency axis (Hz) of every overtone slot."""
        size = len(values)
        for idx in range(size):
            self._F_Sweep_multi_buffer[idx] = values[idx]

    def get_A_values_buffer(self, idx=0):
        """Latest amplitude sweep of overtone ``idx`` (list; 0 if none yet)."""
        return self._A_multi_buffer[idx]

    def get_P_values_buffer(self, idx=0):
        """Latest phase sweep of overtone ``idx`` (list; 0 if none yet)."""
        return self._P_multi_buffer[idx]

    def get_F_Sweep_values_buffer(self, idx = 0):
        """Frequency axis (Hz) of the latest sweep of overtone ``idx``."""
        return self._F_Sweep_multi_buffer[idx]

    # ---- queue draining: exact G/B spectra (impedance panel) ----
    # Filled by processors/impedanceChain.py (called from Multiscan and, since
    # 2026-12-17, Serial). Each message carries ONE overtone and replaces its
    # stored spectrum. The spectra are display values computed with the exact
    # complex-divider inversion; the logged frequency/dissipation come from
    # the F_multi / D_multi channels.

    def consume_queue_GB_multi(self):
        """GB_multi queue -> the per-overtone G/B buffers (see _queue_data_GB_multi)."""
        # the live impedance panel draws these: a new spectrum is new data
        self._drain(self._queue_GB_multi, self._queue_data_GB_multi)

    def _queue_data_GB_multi(self, data):
        """Store one overtone's exact spectrum and published estimate, and
        bump that overtone's revision counter (_GB_seq)."""
        # One overtone per message:
        # [idx, freq, G, B, f_r, Gamma, delta, masked_percent, f_left, f_right,
        #  half_level, f_argmax, Gamma_hh, fit fres, fit Gamma, fit phi, fit rms,
        #  fit gmax (mS), fit G_off (mS, shipped frame), fit cost ms, source,
        #  used, fallback, reason]. Fields 4-5 are the PUBLISHED pair.
        # Convert to numpy HERE, once per new sweep, instead of in the GUI
        # repaint: the panel is refreshed every plot_update_ms (50 ms) but the
        # spectra only change once per sweep, so converting on the consumer side
        # took the cost from ~20 times a second down to once.
        idx = int(data[0])
        if not 0 <= idx < len(self._G_exact_buffer):
            return
        self._F_G_multi_buffer[idx] = np.asarray(data[1], dtype=float)
        self._G_exact_buffer[idx] = np.asarray(data[2], dtype=float)
        self._B_exact_buffer[idx] = np.asarray(data[3], dtype=float)
        self._fr_G_buffer[idx] = float(data[4])
        self._gam_G_buffer[idx] = float(data[5])
        # the trailing fields are optional: len() guards so an older producer
        # still works
        if len(data) > 6:
            self._delta_G_buffer[idx] = float(data[6])
        if len(data) > 10:
            # f_left, f_right, half-height level; any of them NaN when the
            # window held no crossing on that side
            self._band_G_buffer[idx] = (float(data[8]), float(data[9]),
                                        float(data[10]))
        if len(data) > 23:
            # the estimator that produced fields 4-5, with the seed
            # (= the fallback) and the fit, so the live window draws what the
            # process used and nothing it computed itself
            self._fit_G_buffer[idx] = dict(
                f_argmax=float(data[11]), gamma_hh=float(data[12]),
                fres=float(data[13]), gamma=float(data[14]),
                phi_deg=float(data[15]), rms_rel=float(data[16]),
                gmax_mS=float(data[17]), g_off_mS=float(data[18]),
                cost_ms=float(data[19]),
                source="fit" if float(data[20]) >= 0.5 else "fallback",
                used=int(float(data[21])), fallback=int(float(data[22])),
                reason=str(data[23]),
                # 24: the run's estimator mode; a producer without it was
                # necessarily running the fit
                mode=str(data[24]) if len(data) > 24 else "lorentzian")
        # bump the per-overtone revision so the GUI can skip untouched curves
        self._GB_seq[idx] += 1

    def get_fr_G_buffer(self, idx = 0):
        """Published resonance frequency f_r of overtone ``idx`` (field 4)."""
        return self._fr_G_buffer[idx]

    def get_gamma_G_buffer(self, idx = 0):
        """Published half-width Gamma of overtone ``idx`` (field 5)."""
        return self._gam_G_buffer[idx]

    def get_delta_G_buffer(self, idx = 0):
        """Global phase offset measured on the last sweep of this overtone
        [deg]; 0.0 means no fold was present (damped load), so no correction
        applies."""
        return self._delta_G_buffer[idx]

    def get_band_G_buffer(self, idx = 0):
        """(f_left, f_right, half_level) of the last sweep of this overtone:
        the two frequencies where the conductance crosses half height and that
        height in raw G units. NaN where the sweep window held no crossing.

        ⚠️ These are what Gamma was MEASURED from, and they are not symmetric
        about f_r -- the peak is skewed by the residual C0 branch. Gamma is
        published as their half-difference, so drawing f_r ± Gamma instead
        shows an interval that was never measured.
        """
        return self._band_G_buffer[idx]

    def get_fit_G_buffer(self, idx = 0):
        """The published estimator of the last sweep of this overtone, as a
        dict: f_argmax / gamma_hh (the seed and the fallback), fres / gamma /
        phi_deg / rms_rel / gmax_mS / g_off_mS / cost_ms (the fit, NaN if
        none), source ("fit" or "fallback"), used / fallback (counts so far),
        reason, mode. None until the producer has shipped a message with these
        fields."""
        return self._fit_G_buffer[idx]

    def get_GB_seq(self, idx = 0):
        """Revision counter of the exact G/B spectrum of one overtone; the
        panel redraws only when it moves."""
        return self._GB_seq[idx]

    def get_G_exact_buffer(self, idx = 0):
        """Latest conductance spectrum G of overtone ``idx`` (numpy array)."""
        return self._G_exact_buffer[idx]

    def get_B_exact_buffer(self, idx = 0):
        """Latest susceptance spectrum B of overtone ``idx`` (numpy array)."""
        return self._B_exact_buffer[idx]

    def get_F_G_values_buffer(self, idx = 0):
        """Frequency axis (Hz) of the G/B spectra of overtone ``idx``."""
        return self._F_G_multi_buffer[idx]


    # ---- queue handlers: Single / Peak Detection channels ----

    def _queue_data1(self,data):
        """Keep the latest amplitude sweep (array, one value per sweep point)."""
        self._data1_buffer = data

    def _queue_data2(self,data):
        """Keep the latest phase sweep."""
        self._data2_buffer = data

    def _queue_data3(self,data):
        """Resonance frequency message [time us, F(, main's F)]: latest value
        for the datalog, appended to the F / time ring buffers."""
        self._d1_store = data[1] # data
        # single mode, field 2: main's frequency of the same sweeps (_amplitude datalog)
        self._d1_store_a = data[2] if len(data) > 2 else float("nan")
        self._t1_buffer.append(data[0])
        self._d1_buffer.append(data[1])

    def _queue_data4(self,data):
        """Dissipation message [time us, D(, main's band/1e6)]: latest value for
        the datalog, appended to the D / time ring buffers."""
        self._d2_store = data[1] # data
        # single mode, field 2: main's band/1e6 of the same sweeps (_amplitude datalog)
        self._d2_store_a = data[2] if len(data) > 2 else float("nan")
        self._t2_buffer.append(data[0])
        self._d2_buffer.append(data[1])

    def _queue_data5(self,data):
        """Temperature message: the datalog clock.

        Layout: [time us, temperature (degC)] from Serial; Multiscan adds
        [overtone, cycle_end, F list, D list(, main's F, main's D)]; Calibration
        sends [-1, 0] on cancel and [flag, flag2] (error flags) at the end
        of the procedure. Stores the values,
        appends to the temperature ring buffers, fixes the datalog time origin
        on the first valid temperature, then calls store_data().
        """
        # a -1 on the time field is the peak-detection cancellation
        # sentinel emitted by CalibrationProcess when the user presses Stop.
        if data[0] == -1:
            self._calibration_cancelled = True
        self._t3_store = data[0] # time; Multiscan stamps its datalog rows with it
        self._d3_store = data[1] # data
        # multiscan since 2026-09-17: fields 2-3 are the overtone this message
        # belongs to and the end-of-cycle flag (Multiscan.elaborate_multi). A
        # two-element message (Serial, Calibration, an older process) flags no
        # cycle end and therefore writes no multiscan row.
        self._cycle_overtone = int(data[2]) if len(data) > 2 else self._overtone_number
        self._cycle_end = bool(data[3]) if len(data) > 3 else False
        # fields 4-5: the cycle's own F and D, so a row drained behind a backlog
        # carries its cycle's values; without them the stores are used
        self._cycle_F = list(data[4]) if len(data) > 5 else None
        self._cycle_D = list(data[5]) if len(data) > 5 else None
        # fields 6-7 (this branch only): main's pair for the comparison datalog
        self._cycle_F_a = list(data[6]) if len(data) > 7 else None
        self._cycle_D_a = list(data[7]) if len(data) > 7 else None

        self._t3_buffer.append(data[0])
        self._d3_buffer.append(data[1])

        # datalog time origin: set once, on the first non-NaN temperature
        if  self._flag and ~np.isnan(self._d3_store):
            # Single: GUI wall clock, seconds
            if self._source == SourceType.serial:
                self._timestart = time()

            # Multiscan: epoch microseconds
            elif self._source == SourceType.multiscan:
                ts_mult=1e6
                # the PROCESS's clock, from the message itself: the same clock the
                # rows are stamped with below (a GUI clock read here sat a few ms
                # after the first message and could put the first row before zero).
                # The fallback is the same true epoch the process stamps with,
                # time() in microseconds (see Multiscan.elaborate_multi).
                self._timestart = int(data[0]) if data[0] and data[0] > 0 else \
                    int(time() * ts_mult)

                self.time_pre =  self._timestart

            self._flag = False

        self.store_data()

    def _queue_data_CurrentTec(self, data):
        """Append the TEC current (field 1) to its ring buffer."""
        self._data_current_tec_buffer.append(data[1])

    def _queue_data6(self,data):
        """Status message: [error1, error2, control_k, usb error, overtone index,
        TEC status(, TEC error register)]. Keeps the latest values."""
        self._ser_error1 = data[0]
        self._ser_error2 = data[1]
        self._control_k = data[2]
        self._ser_err_usb = data[3]
        self._overtone_number = data[4]

        self._TEC_status = data[5]
        # the error register rides along since 2026-09-10 (Multiscan, Serial;
        # Calibration sends no such field)
        if len(data) > 6 and data[6] is not None:
            self._TEC_error_register = data[6]

    # ---- accessors: Single / Peak Detection buffers and status ----

    def get_value1_buffer(self):
        """Latest amplitude sweep (array)."""
        return self._data1_buffer

    def get_value2_buffer(self):
        """Latest phase sweep (array)."""
        return self._data2_buffer

    def get_d1_buffer(self):
        """Single-mode resonance-frequency history (RingBuffer.get_all())."""
        return self._d1_buffer.get_all()

    def get_t1_buffer(self):
        """Time stamps (epoch us) aligned with get_d1_buffer()."""
        return self._t1_buffer.get_all()

    def get_d2_buffer(self):
        """Single-mode dissipation history."""
        return self._d2_buffer.get_all()

    def get_t2_buffer(self):
        """Time stamps (epoch us) aligned with get_d2_buffer()."""
        return self._t2_buffer.get_all()

    def get_d3_buffer(self):
        """Temperature history (degC), all modes."""
        return self._d3_buffer.get_all()

    def get_data_current_tec_buffer(self):
        """TEC current history."""
        return self._data_current_tec_buffer.get_all()

    def get_t3_buffer(self):
        """Time stamps (epoch us) aligned with get_d3_buffer()."""
        return self._t3_buffer.get_all()

    def get_ser_error(self):
        """Latest status fields: (error1, error2, control_k, usb error,
        overtone index)."""
        return self._ser_error1, self._ser_error2, self._control_k, self._ser_err_usb, self._overtone_number

    def get_TEC_status(self):
        """Latest TEC status as reported by the status queue."""
        return self._TEC_status

    def get_TEC_error_register(self):
        """Latest MTD415T error register (0 until one was reported)."""
        return self._TEC_error_register


    # ---- datalog ----

    def store_data(self):
        """Write the datalog row(s) for the temperature message just stored.

        Single: one row per call, <ts>_F<n><suffix>.csv (relative time s,
        temperature, F, D), plus the _amplitude comparison row and, with
        export enabled, the raw sweep as TXT. Multiscan: one row per closed
        cycle (sampling_time == -1) or one row of per-overtone averages per
        sampling interval, in <ts>_<multi suffix>.csv (+ _amplitude file).
        Peak Detection writes nothing.
        """
        # SINGLE
        if self._source == SourceType.serial:
          # Warm-up: no valid temperature has arrived yet, so the run has no
          # time origin (_timestart is still 0) and F, D and T are NaN. Writing
          # here put rows of nan stamped with the Unix epoch as Relative_time
          # (1.79e9 s) at the head of every single-mode datalog, and the Datalog
          # View read them as a run of -20740 days (2026-12-17).
          if self._flag:
              return

          # the datalog file in single mode: <ts>_F<n><suffix>.csv, the
          # suffix naming the measurement method (Marco, 2026-12-17)
          filenameCSV = "{}_{}{}".format(self._csv_filename, self._overtone_name,
                                         self._single_suffix())

          # the sampling interval, which this branch never computed.
          # ⚠️ Only the multiscan branch below touched time_elapsed, so the
          # readout -- the status bar's "S:" -- sat at 0 for the whole of every
          # single-frequency run, and looked like a broken field rather than an
          # unimplemented one. In this mode a row is written on every call (the
          # time-controlled sampling of multiscan is still a TODO here), so the
          # interval is just the time since the previous write. The first write
          # has no predecessor and leaves the value alone.
          _now = time()
          if self._last_datalog_write is not None:
              self.time_elapsed = _now - self._last_datalog_write
          self._last_datalog_write = _now

          FileStorage.CSVsave(filenameCSV, Constants.csv_export_path, time() - self._timestart, self._d3_store, self._d1_store, self._d2_store)
          # the comparison row: main's pair (amplitude peak, band/1e6), same sweeps
          if self._amplitude_datalog_on():
              FileStorage.CSVsave(filenameCSV + "_amplitude", Constants.csv_export_path,
                                  time() - self._timestart, self._d3_store,
                                  getattr(self, "_d1_store_a", float("nan")),
                                  getattr(self, "_d2_store_a", float("nan")))

          if self._export:
              # raw sweep export: one TXT per sweep in <export path>/<ts>_<overtone>
              filename = "{}_{}_{}".format(Constants.csv_sweeps_filename, self._overtone_name,self._count)
              # the run's own timestamp, not the one the module was imported at
              sweep_export_path = "{}{}{}".format(Constants.csv_export_path,
                                                  Constants.slash, self._csv_filename)
              path = "{}_{}".format(sweep_export_path, self._overtone_name)
              FileStorage.TXT_sweeps_save(filename, path, self._readFREQ, self._data1_buffer, self._data2_buffer)
          self._count+=1

        # MULTI
        elif  self._source == SourceType.multiscan:

            # the datalog file in multi mode: <ts>_<multi suffix>.csv
            filenameCSV = "{}_{}".format(self._csv_filename, self._multi_suffix())

            index_store = 0
            # microseconds per second (the name is historical)
            _millisec = 1e6

            # seconds; -1 = one row per cycle
            SAMPLING_TIME_INTERVAL = self._sampling_time

            # write only once the fundamental's time stamp is past the origin
            if  ( (self._time_store[index_store] - self._timestart)/_millisec > 0 ):

                ts_mult=1e6
                # ⚠️ The row's instant is the PROCESS's time of the cycle, carried by
                # the clock message (field 0, the time of the overtone that closed
                # the cycle), not the GUI's clock at drain time. Measured on
                # 2026-09-17 (main, first bench run of the one-row-per-cycle fix):
                # 93 consecutive steps of 7.84-8.07 s once the GUI was idle, but in
                # the first three minutes three pairs of rows 0.00 s apart after
                # 13-18 s gaps -- two cycle ends drained in one tick and both stamped
                # "now". The cycles were regular; the stamps were not.
                if self._t3_store and self._t3_store > 0:
                    time_current = int(self._t3_store)
                else:
                    # same true epoch as the process's stamps (time() in µs):
                    # when_s below goes through localtime(), which adds the
                    # UTC offset itself
                    time_current = int(time() * ts_mult)

                # ⚠️ Not int(): the GUI formats this with "{0:.1f}", which is
                # only meaningful for a float, and truncating a 1.8 s interval
                # to 1 misreports it by 45%. Display-only value -- the datalog's
                # own relative-time column is computed separately below.
                self.time_elapsed = (time_current - self.time_pre)/_millisec

                # default: one row per cycle
                if (SAMPLING_TIME_INTERVAL == -1):
                    # one row per cycle, on the temperature message that closed
                    # it. The old gate compared the STATUS queue's overtone
                    # number, consumed after this queue, so every temperature
                    # message pending in one drain was judged against a stale
                    # value: 0, 1 or 5 identical rows per cycle (measured
                    # 2026-09-17: 96 duplicate rows in 486, 19 s gaps).
                    if self._cycle_end:
                        FileStorage.CSVsave_Multi(filenameCSV, Constants.csv_export_path,
                                                  int((time_current - self._timestart))/_millisec,
                                                  self._d3_store,
                                                  self._F_store if self._cycle_F is None else self._cycle_F,
                                                  self._D_store if self._cycle_D is None else self._cycle_D,
                                                  when_s=time_current/_millisec)
                        # the comparison row: main's pair, same instant, same temperature --
                        # from the same clock message (fields 6-7, this branch), so the two
                        # files describe the same cycle even behind a backlog
                        if self._amplitude_datalog_on():
                            FileStorage.CSVsave_Multi(self._amplitude_datalog_name(), Constants.csv_export_path,
                                                      int((time_current - self._timestart))/_millisec,
                                                      self._d3_store,
                                                      self._F_store_a if self._cycle_F_a is None else self._cycle_F_a,
                                                      self._D_store_a if self._cycle_D_a is None else self._cycle_D_a,
                                                      when_s=time_current/_millisec)
                        # store the current time for the next row
                        self.time_pre = time_current

                # time-controlled sampling: average over the interval
                else:

                    # push this message's values into the averaging ring buffers
                    # (length ring_buffer_len, see reset_buffers) of the overtone
                    # THIS message belongs to, not the status queue's
                    self._F_store_buffer[self._cycle_overtone].append(self._F_store[self._cycle_overtone])
                    self._D_store_buffer[self._cycle_overtone].append(self._D_store[self._cycle_overtone])
                    self._T_store_buffer[self._cycle_overtone].append(self._d3_store)
                    self._F_store_buffer_a[self._cycle_overtone].append(self._F_store_a[self._cycle_overtone])
                    self._D_store_buffer_a[self._cycle_overtone].append(self._D_store_a[self._cycle_overtone])

                    # per-overtone averages
                    for idx in range(len(Constants.overtone_dummy)):
                        self._F_store_buffer_averaging[idx] = np.average( self._F_store_buffer[idx].get_all())
                        self._D_store_buffer_averaging[idx] = np.average( self._D_store_buffer[idx].get_all() )
                        self._T_store_buffer_averaging[idx] = np.average( self._T_store_buffer[idx].get_all() )
                        self._F_store_buffer_averaging_a[idx] = np.average( self._F_store_buffer_a[idx].get_all())
                        self._D_store_buffer_averaging_a[idx] = np.average( self._D_store_buffer_a[idx].get_all())

                    # a whole cycle in every row here too: the interval is checked
                    # only when a cycle has just closed
                    if self._cycle_end and ( ((time_current - self.time_pre)/_millisec) >  SAMPLING_TIME_INTERVAL ):
                        FileStorage.CSVsave_Multi(filenameCSV, Constants.csv_export_path,
                                                  int((time_current - self._timestart)/_millisec),
                                                  self._d3_store, self._F_store_buffer_averaging, self._D_store_buffer_averaging,
                                                  when_s=time_current/_millisec)
                        # the comparison row, averaged over the same sampling window
                        if self._amplitude_datalog_on():
                            FileStorage.CSVsave_Multi(self._amplitude_datalog_name(), Constants.csv_export_path,
                                                      int((time_current - self._timestart)/_millisec),
                                                      self._d3_store, self._F_store_buffer_averaging_a, self._D_store_buffer_averaging_a,
                                                      when_s=time_current/_millisec)

                        # store the current time for the next row
                        self.time_pre = time_current

                # Development switch, off: would print the fundamental's raw
                # amplitude sweep on every row. Multiscan has no raw-sweep
                # file export (Single has, via export_enabled).
                RAWDATA = False
                if (RAWDATA):
                    print (" save single sweep raw data here: TODO" )
                    print (self.get_A_values_buffer(0))


    # ---- run time readouts ----

    def get_time_elapsed (self):
        """The datalog SAMPLING INTERVAL in seconds (see warning)."""
        # ⚠️ This is the SAMPLING INTERVAL -- seconds between two datalog
        # writes -- and not how long the run has been going. The name is
        # historical; the status bar's "S:" is the honest label for it. For the
        # run's elapsed time use get_run_elapsed() below.
        return (self.time_elapsed)

    def get_run_elapsed(self):
        """Seconds since START, or 0.0 before a run has begun.

        Kept apart from get_time_elapsed() on purpose. The sidebar says "Time
        elapsed" and was showing the sampling interval, which in single mode is
        never computed at all -- so that readout sat at 0 for the whole run.
        """
        if self._run_started is None:
            return 0.0
        return time() - self._run_started


    # ---- measurement method and datalog file names ----

    def get_estimator(self):
        """The run's measurement method: "lorentzian" (phase-shifted Lorentzian on G),
        "argmax" (maximum and half-height width of G) or "legacy" (main's amplitude
        peak and -0.3 dB band)."""
        return self._estimator or Constants.IMPEDANCE_ESTIMATOR

    # a datalog says by its name which method wrote it (Marco, D7): the three
    # are not comparable with each other
    _MULTI_SUFFIX = {"lorentzian": "multi_lorentzian", "argmax": "multi",
                     "legacy": "multi_legacy"}

    def _multi_suffix(self):
        """`multi_lorentzian`, `multi` (maximum of G) or `multi_legacy`."""
        return self._MULTI_SUFFIX.get(self.get_estimator(), "multi")

    # single mode (Marco, 2026-12-17): the default method keeps the plain name
    _SINGLE_SUFFIX = {"lorentzian": "", "argmax": "_max", "legacy": "_legacy"}

    def _single_suffix(self):
        """`` (PS Lorentzian), `_max` or `_legacy`, after `<ts>_F<n>`."""
        return self._SINGLE_SUFFIX.get(self.get_estimator(), "")

    def _amplitude_datalog_on(self):
        """The `_amplitude` comparison file is written beside the datalog unless the run
        is legacy: there its frequency IS the datalog's, and its D is main's band/1e6
        of the same sweep, so the pair adds nothing a second file should hold."""
        return Constants.DATALOG_AMPLITUDE_TOO and self.get_estimator() != "legacy"

    def _amplitude_datalog_name(self):
        """`<ts>_multi_amplitude` (or `<ts>_multi_lorentzian_amplitude`): main's quantities,
        beside this branch's datalog."""
        return "{}_{}".format(self._csv_filename, self._multi_suffix() + "_amplitude")

    def get_csv_filename(self):
        """File name of the current run's datalog, with extension; "" before
        START and in Peak Detection."""
        # mirrors the names composed in store_data
        # (serial: "<ts>_F<n><suffix>", multiscan: "<ts>_<multi suffix>");
        # calibration writes no datalog, so it reports an empty string.
        if not self._csv_filename:
            return ""
        if self._source == SourceType.serial and self._overtone_name is not None:
            return "{}_{}{}.{}".format(self._csv_filename, self._overtone_name,
                                       self._single_suffix(), Constants.csv_extension)
        if self._source == SourceType.multiscan:
            return "{}_{}.{}".format(self._csv_filename, self._multi_suffix(),
                                     Constants.csv_extension)
        return ""

    # ---- process state and teardown ----

    def is_running(self):
        """True while the acquisition process is alive."""
        return self._acquisition_process is not None and self._acquisition_process.is_alive()

    def close(self, join_timeout=3.0):
        """Release what this worker holds: the two processes, the queues' pipes
        and semaphores, and the process objects. ~100 file descriptors per
        worker (lsof: 65 PSXSEM + 35 PIPE). Called by the GUI before a new
        worker is built, so that two never coexist. Idempotent. Returns the
        number of queues closed.

        ⚠️ The processes must be JOINED first. stop() signals the parser and
        terminates the acquisition without waiting; until they are seen to have
        exited, multiprocessing keeps their Process objects in its children
        list, and those hold the parser, which holds every queue, which holds
        the semaphores. Measured (2026-09-10): closing the queues alone left 75
        of 93 descriptors and one child kept; join + close + active_children()
        + gc.collect() left 6, the process's base.
        """
        import gc
        import multiprocessing
        from multiprocessing.queues import Queue as _MPQueue

        for proc in (self._acquisition_process, self._parser_process):
            if proc is None:
                continue
            try:
                if proc.is_alive():
                    proc.join(join_timeout)
                    if proc.is_alive():
                        proc.terminate()
                        proc.join(1.0)
            except (OSError, ValueError, AssertionError):
                pass

        names = [name for name, value in vars(self).items()
                 if isinstance(value, _MPQueue)]
        for name in names:
            q = getattr(self, name)
            try:
                # never wait for a feeder thread nobody is reading from
                q.cancel_join_thread()
                q.close()
            except (OSError, ValueError):
                pass
            setattr(self, name, None)
        # the process objects hold the parser, and the parser the queues too
        self._acquisition_process = None
        self._parser_process = None
        # forget the exited children and collect what only they still held
        try:
            multiprocessing.active_children()
        except Exception:
            pass
        gc.collect()
        return len(names)

    def is_calibration_cancelled(self):
        """True if the running Peak Detection was cancelled by the user."""
        # latched from the -1 sentinel in _queue_data5; the GUI polls
        # this in the calibration branch of _update_plot to tear down cleanly.
        return self._calibration_cancelled


    # ---- ports and speeds per source ----

    @staticmethod
    def get_source_ports(source):
        """Serial ports available for ``source`` (list of str), None for an
        unknown source."""
        if source == SourceType.serial:
            print(TAG,'Port connected:',SerialProcess.get_ports())
            return SerialProcess.get_ports()
        elif source == SourceType.calibration:
            print(TAG,'Port connected:',CalibrationProcess.get_ports())
            return CalibrationProcess.get_ports()
        elif source == SourceType.multiscan:
            print(TAG,'Port connected:',MultiscanProcess.get_ports())
            return MultiscanProcess.get_ports()
        else:
            print(TAG,'Warning: unknown source selected')
            Log.w(TAG,"Unknown source selected")
            return None


    @staticmethod
    def get_source_speeds(source):
        """Values of the overtone combo box for ``source`` (see each process's
        get_speeds()), None for an unknown source."""
        if source == SourceType.serial:
            return SerialProcess.get_speeds()

        elif source == SourceType.calibration:
            return CalibrationProcess.get_speeds()

        elif source == SourceType.multiscan:
            return MultiscanProcess.get_speeds()
        else:
            print(TAG,'Unknown source selected')
            Log.w(TAG, "Unknown source selected")
            return None


    # ---- buffer setup ----

    def reset_buffers(self, samples):
        """Build every buffer empty for a new run (called by start(), and by
        MainWindow._update_sample_size).

        ``samples`` sizes the last-sweep arrays; the history ring buffers have
        Constants.ring_buffer_samples slots; per-overtone lists have
        len(Constants.overtone_dummy) slots. Also re-reads PeakFrequencies.txt
        so that a missing/invalid file stops START, and sizes the Multiscan
        averaging buffers from the sampling time.
        """
        # new buffers are new data for the window
        self._data_revision = getattr(self, "_data_revision", 0) + 1

        # last sweep
        self._data1_buffer = np.zeros(samples) # amplitude
        self._data2_buffer = np.zeros(samples) # phase

        # latest values
        self._d1_store = 0
        self._d2_store = 0
        self._d1_store_a = float("nan")
        self._d2_store_a = float("nan")
        self._d3_store = 0

        self._t3_store = 0
        self._ser_error1 = 0
        self._ser_error2 = 0
        self._ser_err_usb= 0

        # Single / temperature / TEC histories
        self._d1_buffer = RingBuffer(Constants.ring_buffer_samples)  # Resonance frequency
        self._d2_buffer = RingBuffer(Constants.ring_buffer_samples)  # Dissipation
        self._d3_buffer = RingBuffer(Constants.ring_buffer_samples)  # temperature

        self._data_current_tec_buffer = RingBuffer(Constants.ring_buffer_samples) # current TEC

        self._t1_buffer = RingBuffer(Constants.ring_buffer_samples)  # time (Resonance frequency)
        self._t2_buffer = RingBuffer(Constants.ring_buffer_samples)  # time (Dissipation)
        self._t3_buffer = RingBuffer(Constants.ring_buffer_samples)  # time (temperature)

        # Multiscan per-overtone histories
        self._F_multi_buffer = []
        self._D_multi_buffer = []
        self._time_buffer = []

        self._A_multi_buffer = []
        self._P_multi_buffer = []
        self._F_Sweep_multi_buffer = []

        # Kept for its failure, not its value: on a missing or one-row PeakFrequencies.txt
        # this raises (data[:,0]) and so stops START early, in every mode, as it always has.
        self._load_frequencies_file()

        for tmp in Constants.overtone_dummy:
            self._F_multi_buffer.append(RingBuffer(Constants.ring_buffer_samples))
            self._D_multi_buffer.append(RingBuffer(Constants.ring_buffer_samples))
            self._time_buffer.append(RingBuffer(Constants.ring_buffer_samples))

        # latest sweep per overtone slot (0 = none yet)
        self._A_multi_buffer = self._zerolistmaker(len(Constants.overtone_dummy))
        self._P_multi_buffer = self._zerolistmaker(len(Constants.overtone_dummy))
        self._F_Sweep_multi_buffer = self._zerolistmaker(len(Constants.overtone_dummy))

        # impedance panel spectra
        self._G_exact_buffer = self._zerolistmaker(len(Constants.overtone_dummy))
        self._B_exact_buffer = self._zerolistmaker(len(Constants.overtone_dummy))
        self._F_G_multi_buffer = self._zerolistmaker(len(Constants.overtone_dummy))
        self._fr_G_buffer = self._zerolistmaker(len(Constants.overtone_dummy))
        self._gam_G_buffer = self._zerolistmaker(len(Constants.overtone_dummy))
        self._delta_G_buffer = self._zerolistmaker(len(Constants.overtone_dummy))
        self._band_G_buffer = [(float('nan'), float('nan'), float('nan'))
                               for _ in Constants.overtone_dummy]
        self._GB_seq = self._zerolistmaker(len(Constants.overtone_dummy))
        # the published estimator of the last sweep, per overtone (see
        # get_fit_G_buffer); None until the producer has shipped one
        self._fit_G_buffer = [None for _ in Constants.overtone_dummy]

        # latest F / D / time per overtone, read by the datalog
        self._F_store = self._zerolistmaker(len(Constants.overtone_dummy))
        self._D_store = self._zerolistmaker(len(Constants.overtone_dummy))
        self._F_store_a = self._zerolistmaker(len(Constants.overtone_dummy))
        self._D_store_a = self._zerolistmaker(len(Constants.overtone_dummy))
        self._time_store = self._zerolistmaker(len(Constants.overtone_dummy))

        # Multiscan time-controlled datalog: the averaging window holds
        # sampling_time / 7 values per overtone (7 s taken as the nominal
        # cycle); with sampling_time -1 this is 0 and the buffers are unused
        SAMPLING_TIME_DEFAULT = 7
        self.ring_buffer_len =  int(self._sampling_time/SAMPLING_TIME_DEFAULT)

        self._F_store_buffer_averaging = self._zerolistmaker(len(Constants.overtone_dummy))
        self._D_store_buffer_averaging = self._zerolistmaker(len(Constants.overtone_dummy))
        self._F_store_buffer_averaging_a = self._zerolistmaker(len(Constants.overtone_dummy))
        self._D_store_buffer_averaging_a = self._zerolistmaker(len(Constants.overtone_dummy))
        self._T_store_buffer_averaging = self._zerolistmaker(len(Constants.overtone_dummy))

        self._F_store_buffer = []
        self._D_store_buffer = []
        self._T_store_buffer = []
        self._F_store_buffer_a = []
        self._D_store_buffer_a = []
        for tmp in Constants.overtone_dummy:
            self._F_store_buffer.append(RingBuffer(self.ring_buffer_len))
            self._D_store_buffer.append(RingBuffer(self.ring_buffer_len))
            self._T_store_buffer.append(RingBuffer(self.ring_buffer_len))
            self._F_store_buffer_a.append(RingBuffer(self.ring_buffer_len))
            self._D_store_buffer_a.append(RingBuffer(self.ring_buffer_len))

    def get_frequency_range(self):
        """Sweep frequency axis: Single asks the running process for its
        current (real-time tracked) range; Multiscan returns _readFREQ.
        Returns None for Peak Detection."""
        if self._source == SourceType.serial:
            freq_range_RT = self._acquisition_process.get_freq_range_RT()
            return freq_range_RT


        elif self._source == SourceType.multiscan:
            return self._readFREQ

    # reads PeakFrequencies.txt (common/runtimeFiles.py)
    _load_frequencies_file = staticmethod(runtimeFiles.load_frequencies_file)

    def _zerolistmaker(self, n):
        """A list of ``n`` zeros (one slot per overtone)."""
        listofzeros = [0] * n
        return listofzeros
