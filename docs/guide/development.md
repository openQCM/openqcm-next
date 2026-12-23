# Developer guide

How the software is built and how to change it. Installation and first start: [`README.md`](../../README.md). The measurement
itself: [`METHOD.md`](../impedance-analysis/METHOD.md), then [`ALGORITHM.md`](../impedance-analysis/ALGORITHM.md).

## Processes and data flow

<p align="center">
  <img src="../figures/software_architecture.svg"
       alt="Software architecture: the openQCM NEXT board streams each sweep over USB serial to an acquisition process (MultiscanProcess, SerialProcess or CalibrationProcess), which reads, smooths, inverts and estimates, then publishes through multiprocessing queues held by ParserProcess; in the GUI process a 50 ms QTimer makes the Worker drain the queues into ring buffers and write the datalog, and MainWindow redraws the plots; TEC and PID commands go back over the same serial port"
       width="900">
</p>

- **Acquisition process** — a `multiprocessing.Process` started at every START: `MultiscanProcess`
  (multi-overtone), `SerialProcess` (single overtone) or `CalibrationProcess` (peak detection). It drives the
  sweep over USB serial and processes each one: ADC counts to volts, Savitzky–Golay and spline on a 1 Hz
  grid, the exact inversion to G(f) and B(f), and the estimator (f_res, Γ, D). Results go out through
  `parser.add_*()`, one message per overtone and then the temperature.
- **Queues** — `ParserProcess` only holds the `multiprocessing.Queue` objects (frequency, dissipation, G/B
  spectra, amplitude/phase, temperature, TEC/PID, status, System Log); it has no `run()` of its own and is not
  started as a process.
- **Worker** — lives in the GUI process. It creates the queues, starts the acquisition process (handing it
  the estimator chosen before START), drains every queue into ring buffers, writes the datalog (one row
  per cycle, clocked by the temperature message) and sends TEC/PID commands to the board.
- **MainWindow** — a Qt timer (`Constants.plot_update_ms`, 50 ms) calls `_update_plot()`, which drains the
  queues through the Worker and redraws the plots with PyQtGraph `setData()`.

## Files

Every module starts with a docstring that says what it does, in which process it runs and who calls it. *Runtime* files are rewritten by
the application.

```text
software/
├── run.py                                 # entry point (thin launcher)
├── environment.yml · requirements.txt     # conda / pip dependencies
├── openQCM/                               # main package
│   ├── __main__.py · app.py               # `python -m openQCM`, OPENQCM bootstrap
│   ├── core/
│   │   ├── worker.py                      # queues, processes, ring buffers, datalog writer
│   │   ├── constants.py                   # configuration parameters and tunables
│   │   ├── resonance.py                   # peak detection, dissipation band, filtering chain
│   │   ├── lorentzian.py                  # phase-shifted Lorentzian on G (the default method)
│   │   ├── averaging.py                   # robust averaging of the ring buffers
│   │   ├── logAnalysis.py                 # two-window statistics over a logged run
│   │   └── ringBuffer.py                  # circular buffer for time series
│   ├── processors/
│   │   ├── Multiscan.py                   # multi-overtone acquisition
│   │   ├── Serial.py                      # single-overtone acquisition
│   │   ├── impedanceChain.py              # from the detector voltages to G(f), B(f), f_res, Γ, D
│   │   ├── Calibration.py                 # peak detection
│   │   └── Parser.py                      # holds the multiprocessing queues
│   ├── common/
│   │   ├── fileStorage.py                 # CSV datalog
│   │   ├── tecStatus.py · tecReset.py · pidQuery.py   # TEC controller (MTD415T) over serial
│   │   ├── sweepDump.py                   # raw sweep dump (development only)
│   │   └── architecture.py · arguments.py · fdLimit.py · fileManager.py · logger.py
│   │       runtimeFiles.py · serialLink.py · switcher.py · updateCheck.py
│   ├── ui/
│   │   ├── mainWindow.py · mainWindow_ui.py   # main window: controller and programmatic layout
│   │   ├── impedanceFitWindow.py · impedanceDataView.py · admittanceCircle.py   # impedance views
│   │   ├── rawDataView.py · peakDataView.py · dataLogView.py                    # data views
│   │   ├── pidControlDialog.py · tecCurrentView.py                              # TEC windows
│   │   └── theme.py · widgets.py · plotMenu.py · popUp.py
│   ├── sweep_data/                        # offline analysis scripts; sweep files are runtime
│   │   └── fit_admittance.py · plot_sweep_spline.py
│   ├── res/ · icon/                       # icons and images
│   ├── firmware_update/                   # Teensy loaders (macOS, Windows) and the 0.1.5e images
│   ├── config.txt                         # temperature set point, PID, control flags (per machine)
│   ├── PeakFrequencies.txt · PeakFrequenciesRT.txt   # detected peaks (runtime, versioned)
│   └── Calibration_5MHz.txt · Calibration_10MHz.txt  # peak-detection sweeps (runtime)
├── tests/                                 # unittest suite
├── *.ino.hex                              # older firmware release images
└── docs/                                  # sweep file format, license (GPL)
```

The two `PeakFrequencies` files and `config.txt` are versioned on purpose: the application reads them at start-up and does not run without them.

## Where to change what

| To change | Look at |
|---|---|
| a parameter: sweep window, filters, averaging, thresholds | `core/constants.py`, never a literal at the call site |
| the chain from the voltages to G, B, f_res, Γ, D | `processors/impedanceChain.py`, used by both acquisition processes; the fit is in `core/lorentzian.py` |
| the amplitude method (*Legacy*) | `core/resonance.py` |
| the datalog | `core/worker.py` (when a row is written), `common/fileStorage.py` (columns and format) |
| the window | `ui/mainWindow_ui.py` (layout), `ui/mainWindow.py` (behaviour), `ui/theme.py` (colours) |
| the serial commands | the firmware, [`firmware/README.md`](../../firmware/README.md), and the two acquisition processes |

Rules:

- The published value and every view of it come from the same function. Do not copy a calculation into a view.
- A new way to measure is added beside the existing ones, chosen before START, with its own datalog name.
- The parameters of a run reach the acquisition process through the `Worker`. Changing `Constants` in the GUI has no effect on it.
- The acquisition processes are started with `spawn` on macOS and Windows: `run.py` imports the application only under `__main__`,
  so that they do not load the GUI.

## Tests

No instrument is needed.

```bash
cd software
QT_QPA_PLATFORM=offscreen python -m unittest discover -s tests
```

On Windows set the variable first, `set QT_QPA_PLATFORM=offscreen`. The tests that repeat the calculation on recorded
sweeps read them from `research/air-ipa-water-1920-2026-09-11/` and are skipped without that folder.

## Raw sweeps

`OPENQCM_SWEEP_DUMP=1 python run.py` writes the last sweep of every overtone to `openQCM/sweep_data/`, overwritten at every sweep: copy the files
to keep them. Format: [`DATA_FORMAT_sweep_data.md`](../../software/docs/DATA_FORMAT_sweep_data.md).

## Contributing

- Classic `QtGui` widget namespace of PyQt5 5.9.2; new code imports the widgets from `QtWidgets`.
- `main` and `impedance-analysis` exchange changes one commit at a time, by cherry-pick, never by merge. The reason and the procedure are in
  [`HANDOFF.md`](../../HANDOFF.md), "Working with `main`".
- One commit, one topic. Code, comments and documents in English.
- State of the work, conventions and open points: [`HANDOFF.md`](../../HANDOFF.md). History: [`CHANGELOG.md`](../../CHANGELOG.md).
