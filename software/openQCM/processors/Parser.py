"""Queue holder between the acquisition process and the GUI.

ParserProcess is created by core/worker.py in the GUI process and handed,
UNSTARTED, to the acquisition process (processors/Serial.py, Multiscan.py,
Calibration.py), which pickles it along. It has no run() of its own: it only
wraps the multiprocessing queues the acquisition writes (add*) and the Worker
drains, plus two Events through which the GUI asks the acquisition process for
a PID read or a TEC reset while that process owns the serial port.

Channels: 1 sweep amplitude, 2 sweep phase, 3 frequency, 4 dissipation,
5 temperature (Peak Detection: final result flags), CurrentTec TEC current,
6 status/error flags, F/D/A/P_multi multiscan frequency, dissipation, raw
amplitude and phase, GB_multi impedance-chain message, message System Log
text, pid Read PID answers.
"""
import multiprocessing


# Prefix of console/log lines; empty on purpose.
TAG = ""


class ParserProcess(multiprocessing.Process):
    """Container of the output queues and request Events; never started."""

    def __init__(self, data_queue1,
                       data_queue2,
                       data_queue3,
                       data_queue4,
                       data_queue5,
                       data_queueCurrentTec,
                       data_queue6,
                       data_queue_F_multi,
                       data_queue_D_multi,
                       data_queue_A_multi,
                       data_queue_P_multi,
                       data_queue_GB_multi = None,
                       data_queue_message=None,
                       data_queue_pid=None,
                       ):
        """
        :param data_queue{i}: References to queue where processed data will be put.
        :type data_queue{i}: multiprocessing Queue.
        """
        multiprocessing.Process.__init__(self)
        # kept for stop(); nothing waits on it since there is no run()
        self._exit = multiprocessing.Event()

        self._out_queue1 = data_queue1
        self._out_queue2 = data_queue2
        self._out_queue3 = data_queue3
        self._out_queue4 = data_queue4
        self._out_queue5 = data_queue5

        self._out_queueCurrentTec =  data_queueCurrentTec

        self._out_queue6 = data_queue6

        # frequency out queue
        self._out_queue_F_multi = data_queue_F_multi
        # dissipation out queue
        self._out_queue_D_multi = data_queue_D_multi
        # raw amplitude out queue (Raw Data View)
        self._out_queue_A_multi = data_queue_A_multi
        # phase out queue
        self._out_queue_P_multi = data_queue_P_multi
        # exact conductance / susceptance out queue (impedance panel)
        self._out_queue_GB_multi = data_queue_GB_multi
        # text for the operator, printed by the GUI process: the System Log
        # only sees what the main process prints, never what this one does
        self._out_queue_message = data_queue_message
        # the answer to a Read PID asked while the acquisition owns the port
        self._out_queue_pid = data_queue_pid
        # ...and the request itself, raised by the GUI, taken by the process
        # between two sweeps, the only moment the board is listening
        self.pid_read_request = multiprocessing.Event()
        # ...and a TEC error-register reset asked while the process owns the
        # port: X0 / X1 / X0 run by the process between two sweeps
        self.tec_reset_request = multiprocessing.Event()

    # ---- producers: called by the acquisition process ----
    def add1(self, data):
        """
        Adds new raw data to internal queue1 (serial data: amplitude).
        :param data: Raw data coming from acquisition process.
        :type data: float.
        """
        self._out_queue1.put(data)

    def add2(self, data):
        """
        Adds new raw data to internal queue2 (serial data: phase).
        :param data: Raw data coming from acquisition process.
        :type float: float.
        """
        self._out_queue2.put(data)

    def add3(self, data):
        """
        Adds new processed data to internal queue3 (Resonance frequency).
        :param data: Calculated data.
        :type data: float.
        """
        self._out_queue3.put(data)

    def add4(self, data):
        """
        Adds new processed data to internal queue4 (dissipation).
        :param data: Calculated data.
        :type data: float.
        """
        self._out_queue4.put(data)

    def add5(self, data):
        """
        Adds new processed data to internal queue5 (temperature; in Peak
        Detection the final [flag, flag2] result, [-1, 0] on user stop).
        :param data: Calculated data.
        :type data: float.
        """
        self._out_queue5.put(data)

    def addCurrentTec(self, data):
        """[timestamp, TEC current in mA] to the TEC current queue."""
        self._out_queueCurrentTec.put(data)

    def add6(self, data):
        """
        Adds status/error flags to internal queue6 (band-edge errors, sweep
        counter, serial error, TEC status and error register; the layout is
        the producing process's).
        :param data: list of flags.
        """
        self._out_queue6.put(data)

    def add_F_multi(self, data):
        """Multiscan resonance frequencies to the F_multi queue."""
        self._out_queue_F_multi.put(data)

    def add_D_multi(self, data):
        """Multiscan dissipations to the D_multi queue."""
        self._out_queue_D_multi.put(data)

    def add_A_multi (self, data):
        """[freq_lists, amplitude_lists], one slot per overtone (Raw Data View)."""
        self._out_queue_A_multi.put(data)

    def add_P_multi (self, data):
        """[freq_lists, phase_lists], one slot per overtone (Raw Data View)."""
        self._out_queue_P_multi.put(data)

    def add_GB_multi (self, data):
        """Impedance-chain message of ONE overtone: [overtone, freq, G, B,
        f_res, Gamma, ...]; field layout in ImpedanceChain.impedance_sweep.
        Feeds the live impedance panel and the impedance views."""
        if self._out_queue_GB_multi is not None:
            self._out_queue_GB_multi.put(data)

    def add_message(self, text):
        """One line for the operator. The GUI prints it, so it reaches the
        console, the System Log tab and the log file from a single place; a
        print() here would reach the console only."""
        if self._out_queue_message is None:
            print(text)
            return
        self._out_queue_message.put(str(text))

    # ---- requests from the GUI while the acquisition owns the port ----
    def request_pid_read(self):
        """GUI side: ask the acquisition process for a PID read."""
        self.pid_read_request.set()

    def take_pid_read_request(self):
        """True once per request: the process that answers also clears it."""
        if self.pid_read_request.is_set():
            self.pid_read_request.clear()
            return True
        return False

    def request_tec_reset(self):
        """GUI side: ask the acquisition process for a TEC reset (X0/X1/X0)."""
        self.tec_reset_request.set()

    def take_tec_reset_request(self):
        """True once per request: the process that runs it also clears it."""
        if self.tec_reset_request.is_set():
            self.tec_reset_request.clear()
            return True
        return False

    def add_pid(self, values):
        """(C, P, I, D) as the controller answered, None where it did not."""
        if self._out_queue_pid is not None:
            self._out_queue_pid.put(tuple(values))

    def stop(self):
        """Set the exit Event (called by Worker.stop)."""
        self._exit.set()
