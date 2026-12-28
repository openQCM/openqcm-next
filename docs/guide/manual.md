<!-- Made by build_manual.py from manual.html: do not edit. -->

<img src="figures/openqcm_icon.png" alt="openQCM" width="140">

# openQCM NEXT – Software Manual

Quartz crystal microbalance with dissipation monitoring

|  |  |
| --- | --- |
| Software version | 0.1.6, branch `main` |
| Firmware version | 0.1.5e |
| Date | 28 December 2026 |
| Publisher | openQCM / Novaetech S.r.l. |

This manual is also available as a [PDF](openQCM_NEXT_Software_Manual_v0.1.6.pdf).

## Contents

- [1 Scope and conventions](#scope)
  - [1.1 Scope](#s-scope)
  - [1.2 Typographic conventions](#s-conventions)
  - [1.3 Terms, symbols and units](#s-terms)
- [2 Principle of measurement](#principle)
  - [2.1 Measurement chain](#s-chain)
  - [2.2 Measured quantities](#s-quantities)
  - [2.3 From the sweep to the published value](#s-average)
  - [2.4 Interpretation of the shifts](#s-shifts)
- [3 Installation and connection](#install)
  - [3.1 Requirements](#s-requirements)
  - [3.2 Installation](#s-installation)
  - [3.3 Starting the program](#s-start)
  - [3.4 Connecting the instrument](#s-connect)
  - [3.5 Disconnecting and closing](#s-disconnect)
- [4 User interface](#interface)
  - [4.1 Main window](#s-main)
  - [4.2 Measurement Setup](#s-setup)
  - [4.3 Temperature](#s-tempcard)
  - [4.4 Plot Controls](#s-plotcontrols)
  - [4.5 System Log](#s-log)
  - [4.6 Status bar](#s-status)
  - [4.7 Menus](#s-menus)
  - [4.8 Availability of the controls](#s-availability)
- [5 Measurement procedure](#procedure)
  - [5.1 Sequence of operations](#s-sequence)
  - [5.2 Setting the temperature](#s-temp)
  - [5.3 Peak Detection](#s-peak)
  - [5.4 Verification of the detected peaks](#s-peakview)
  - [5.5 Selection of the mode](#s-method)
  - [5.6 Starting the run](#s-run)
  - [5.7 Operations during the run](#s-during)
  - [5.8 Stopping the run](#s-stop)
- [6 Verification of the sweeps](#verification)
  - [6.1 Amplitude plot](#s-amplitude)
  - [6.2 Raw Data View](#s-raw)
  - [6.3 Acceptance criteria](#s-criteria)
  - [6.4 Truncated band](#s-truncated)
- [7 Real-time plots](#realtime)
  - [7.1 Plotted quantities](#s-plots)
  - [7.2 Reference](#s-reference)
  - [7.3 Normalisation by the overtone order](#s-nscale)
  - [7.4 Cursors](#s-cursors)
  - [7.5 Scale, grid and export](#s-zoom)
  - [7.6 Response time](#s-response)
- [8 Datalog](#datalog)
  - [8.1 Files and names](#s-files)
  - [8.2 Format](#s-format)
  - [8.3 Datalog View](#s-view)
  - [8.4 Two-window analysis](#s-two)
  - [8.5 Reading the datalog with Python](#s-python)
  - [8.6 Archiving](#s-archive)
- [9 Temperature controller and firmware](#controller)
  - [9.1 States of the temperature controller](#s-tecstate)
  - [9.2 Reset after an error](#s-tecerror)
  - [9.3 PID parameters](#s-pid)
  - [9.4 Current of the TEC](#s-tec)
  - [9.5 Firmware update](#s-firmware)
  - [9.6 Serial number](#s-serialnumber)
  - [9.7 Software update](#s-update)
- [10 Messages and troubleshooting](#messages)
  - [10.1 Connection](#s-m-connection)
  - [10.2 Peak Detection](#s-m-peak)
  - [10.3 Measurement](#s-m-measure)
  - [10.4 Temperature controller](#s-m-tec)
  - [10.5 Support](#s-support)
- [A Equations and measurement method](#equations)
  - [A.1 Amplitude](#s-divider)
  - [A.2 Processing of a sweep](#s-processing)
  - [A.3 Meaning of the dissipation](#s-dissipation)
  - [A.4 Comparison with the theory in liquids](#s-verification)
- [B Specifications and limitations](#specs)
  - [B.1 Specifications](#s-specs)
  - [B.2 Limitations](#s-limits)
  - [B.3 Functions not yet verified](#s-open)
- [C References](#references)

<a id="scope"></a>

## 1 Scope and conventions

<a id="s-scope"></a>

### 1.1 Scope

This manual describes the installation and the operation of the software of the openQCM NEXT, a quartz crystal microbalance (QCM) that measures the frequency and the width of the resonances of a quartz crystal, on the fundamental and on the odd overtones, from the amplitude of a frequency sweep. It covers the connection of the instrument, the detection of the resonances, the acquisition, the verification of the acquired data and the format of the files.

The reader is expected to know the basic principles of the QCM technique. [Chapter 2](#principle) gives the definitions that are necessary to use the program. The equations of the method are in [Appendix A](#equations).

The manual applies only to the versions listed in [Table 1](#t-versions). The software of the branch `impedance-analysis` uses a different measurement method and has its own manual.

<a id="t-versions"></a>

**Table 1.** Versions and supported configurations.

| Item | Value |
| --- | --- |
| Software | 0.1.6, as shown in the title bar of the window and by **Help → About openQCM NEXT** |
| Firmware | 0.1.5e |
| Crystals | 5 MHz, overtones 1, 3, 5, 7, 9; 10 MHz, overtones 1, 3, 5 |
| Operating system | macOS. Installation instructions are given also for Windows and Linux, where this version has not been tested |

<a id="s-conventions"></a>

### 1.2 Typographic conventions

- **Bold**: a control or a menu command of the program. The arrow separates the menu from the command, as in **Tools → PID Control**.
- `Monospaced`: a file name, a command to type, or a text shown by the program.
- Text in a quotation block: a condition that affects the validity of the data or the state of the instrument.

Screenshots were obtained from the program with **simulated data** of a 5 MHz crystal, in air and then in water. The values in the screenshots are not measurements. Graphs based on measured or calculated data are identified in the caption.

<a id="s-terms"></a>

### 1.3 Terms, symbols and units

<a id="t-terms"></a>

**Table 2.** Terms.

| Term | Definition |
| --- | --- |
| Overtone, n | Resonance of odd order n of the crystal. The program names the overtones F1 (fundamental), F3, F5, F7 and F9 |
| Sweep | One scan of the frequency across one resonance: 18 001 points, 1 Hz apart |
| Cycle | One sweep of every available overtone, in multiscan mode |
| Run | Acquisition between **Start** and **Stop**. Each run produces one datalog |
| Datalog | CSV file with the frequency, the dissipation and the temperature against time |
| Published value | Averaged value of frequency or dissipation, which is plotted and written to the datalog |
| Reference | Values subtracted from the plotted curves to show the shifts |
| TEC | Thermoelectric cooler (Peltier element) that controls the temperature of the sensor |

<a id="t-symbols"></a>

**Table 3.** Symbols and units.

| Symbol | Quantity | Unit in the program |
| --- | --- | --- |
| f | Resonance frequency: frequency of the maximum of the amplitude | Hz |
| W | Band: width of the amplitude peak 0.3 dB below its maximum | Hz |
| D | Dissipation, D = W / 10<sup>6</sup> | plots: W in Hz; datalog: D |
| Δf, ΔW, ΔD | Shifts from a reference | as the quantity |

<a id="principle"></a>

## 2 Principle of measurement

<a id="s-chain"></a>

### 2.1 Measurement chain

The instrument applies a sinusoidal voltage of known frequency to a divider formed by the crystal and a resistor. A gain and phase detector compares the voltage across the resistor with the applied voltage. The microcontroller digitises the two outputs of the detector at each frequency of the sweep and transmits them to the computer. All the subsequent calculations are performed by the program ([Figure 1](#f-chain)).

<a id="f-chain"></a>

<img src="figures/signal_path.png" alt="Block diagram of the measurement chain" width="766">

**Figure 1.** Measurement chain. Blue: measurement. Brown: temperature control.

<a id="s-quantities"></a>

### 2.2 Measured quantities

The amplitude is the ratio between the two voltages compared by the detector, in dB. At the resonance the impedance of the crystal is minimum and the amplitude has a maximum. [Figure 2](#f-sweep) shows the processing of one sweep: the program subtracts the baseline, which is the response of the circuit without the resonance, and smooths the curve.

<a id="f-sweep"></a>

<img src="figures/path.svg" alt="Amplitude received, baseline and corrected amplitude of one sweep" width="885">

**Figure 2.** Processing of one sweep: 5th overtone in water, measured data. (a) Amplitude received from the instrument and baseline. (b) Amplitude after the subtraction of the baseline: samples (grey) and smoothed curve (blue), with the resonance frequency f and the band W.

Two quantities are read from the smoothed curve of each overtone:

- the **resonance frequency** f, the frequency of the maximum;
- the **band** W, the width of the peak 0.3 dB below the maximum.

The **dissipation** is the band divided by a constant, the same for every overtone:

<a id="e-d"></a>

```math
D = \frac{W}{10^6} \qquad (1)
```

The plots show the dissipation as W, in Hz. The datalog contains D.

> D is an index of the damping of the crystal. It is not the dissipation factor 1/Q and it is not a value in ppm. It is not normalised by the frequency: compare values of the same overtone only. See [Section A.3](#s-dissipation).

The phase is not used for f and D. It is used by Peak Detection to validate the peaks ([Section 5.4](#s-peakview)).

<a id="s-average"></a>

### 2.3 From the sweep to the published value

Each published value is the mean of the last 8 sweeps of the overtone, after the lowest and the highest values have been discarded. Consequently:

- the first published values are available after 8 sweeps of each overtone, about one minute after **Start** in multiscan mode with five overtones;
- consecutive published values are not statistically independent;
- the response to a step is delayed, as quantified in [Section 7.6](#s-response).

The centre of each sweep is set from the last averaged frequency, so that the sweep window follows the resonance during the run.

<a id="s-shifts"></a>

### 2.4 Interpretation of the shifts

A QCM experiment is based on the shifts of f and D from a reference state. The program reports the shifts but does not calculate mass, thickness or viscosity. [Table 4](#t-shifts) lists the behaviour expected in two reference cases [1, 2].

<a id="t-shifts"></a>

**Table 4.** Expected shifts in two reference cases.

| Load on the crystal | Frequency | Band | Dependence on n |
| --- | --- | --- | --- |
| Thin rigid layer (Sauerbrey) | Δf &lt; 0 | almost unchanged | Δf / n constant |
| Newtonian liquid (Kanazawa–Gordon) | Δf &lt; 0 | ΔW > 0 | Theory: Δf proportional to √n. The measured shift is greater ([Section A.4](#s-verification)) |

> When the damping changes, as in the transition from air to a liquid, the maximum of the amplitude moves with respect to the series resonance of the crystal. The shift Δf then exceeds the one predicted by the theory, by 17–19 % on the fundamental and by up to 91 % on the 9th overtone in the data of [Section A.4](#s-verification). Do not calculate the properties of a liquid directly from Δf and ΔW.

If the damping is constant, for example with a thin rigid layer in a given medium, this effect is constant and is eliminated by the subtraction of the reference.

<a id="install"></a>

## 3 Installation and connection

<a id="s-requirements"></a>

### 3.1 Requirements

- openQCM NEXT with firmware 0.1.5e, power supply and USB data cable.
- Computer with [conda](https://docs.conda.io/) and git. A standalone application is not available in this version.
- Write permission in the folder of the program and sufficient disk space for the datalogs.
- Automatic sleep of the computer disabled during the acquisition.

<a id="s-installation"></a>

### 3.2 Installation

**Purpose.** Create the Python environment with the library versions required by the program.

**Procedure.** Execute the following commands in a terminal:

```bash
git clone https://github.com/openQCM/openqcm-next.git
cd openqcm-next/software
conda env create -f environment.yml
```

**Expected result.** An environment named `openqcm-next` is available in conda.

<a id="t-os"></a>

**Table 5.** Variations of the installation.

| System | Variation |
| --- | --- |
| macOS, Apple silicon | Replace the last command with<br>`CONDA_SUBDIR=osx-64 conda env create -f environment.yml`<br>The program is executed through Rosetta 2 |
| Linux | Enable the access to the serial port with<br>`sudo usermod -a -G dialout,uucp $USER`<br>then log out and log in again |
| Without conda | `pip install -r requirements.txt` with Python 3.9. PyQt5 5.9.2 may not be available through pip on recent systems |

> The library versions are fixed. The interface requires PyQt 5.9.2: do not update the packages of the environment.

<a id="s-start"></a>

### 3.3 Starting the program

**Procedure.** From the folder `openqcm-next/software`, execute:

```bash
conda activate openqcm-next
python run.py
```

**Expected result.** The main window opens in the disconnected state. **Start** and the temperature commands are disabled.

The program must be started from the folder `software`, because the paths of its files are relative to that folder.

<a id="s-connect"></a>

### 3.4 Connecting the instrument

<a id="f-serial"></a>

<img src="figures/serial_connection.png" alt="Serial Connection panel" width="356">

**Figure 3.** Panel *Serial Connection*: (1) list of the serial ports; (2) **Refresh**; (3) **Connect** / **Disconnect**.

**Prerequisites.** The instrument is powered and connected by USB. No other program is using the serial port.

**Procedure.**

1. Select the port in the list ([Figure 3](#f-serial)). If the port is not listed, press **Refresh**.
2. Press **Connect**.

**Expected result.** The status bar shows `connected to <port> (exclusive)` and its indicator is yellow. The program has opened the port in exclusive mode, checked the firmware version, read the serial number and sent the stored PID parameters to the temperature controller.

If the firmware version is not the expected one, the program proposes the update described in [Section 9.5](#s-firmware).

<a id="s-disconnect"></a>

### 3.5 Disconnecting and closing

Press **Disconnect** when no run is in progress, or close the program with **File → Quit**. The program asks for confirmation before closing. If a run is in progress, it is stopped and its datalog is closed.

<a id="interface"></a>

## 4 User interface

<a id="s-main"></a>

### 4.1 Main window

<a id="f-main"></a>

<img src="figures/main_window.png" alt="Main window with numbered parts" width="885">

**Figure 4.** Main window during a multiscan run, after **SET REF** (simulated data). The numbers refer to [Table 6](#t-main).

<a id="t-main"></a>

**Table 6.** Parts of the main window.

| No. | Part | Function | See |
| --- | --- | --- | --- |
| 1 | Serial Connection | Selection of the port, connection, disconnection | [Section 3.4](#s-connect) |
| 2 | Measurement Setup | Operating mode, overtones, elapsed time | [Section 4.2](#s-setup) |
| 3 | Temperature | Commands and state of the temperature controller | [Section 4.3](#s-tempcard) |
| 4 | Plot Controls | Scale, reference and normalisation of the plots | [Section 4.4](#s-plotcontrols) |
| 5 | Start / Stop | Start and end of the run. The name of the datalog is shown above the button | [Section 5.6](#s-run) |
| 6 | Plots, System Log | Tabs of the central area | [Section 4.5](#s-log) |
| 7 | Amplitude | Amplitude of the current sweeps | [Section 7.1](#s-plots) |
| 8 | Temperature | Temperature read by the controller, against time | [Section 7.1](#s-plots) |
| 9 | Frequency | Published resonance frequency, against time | [Section 7.1](#s-plots) |
| 10 | Dissipation | Published dissipation, shown as the band W in Hz, against time | [Section 7.1](#s-plots) |
| 11 | Status bar | State, message, temperature, sampling time, progress | [Section 4.6](#s-status) |

The separators between the panels can be dragged to change their size.

<a id="s-setup"></a>

### 4.2 Measurement Setup

<a id="f-setup"></a>

<img src="figures/measurement_setup.png" alt="Measurement Setup in the three modes" width="810">

**Figure 5.** Panel *Measurement Setup* in the three operating modes: (1) mode; (2) frequency, in single mode; (3) overtone buttons.

<a id="t-setup"></a>

**Table 7.** Controls of *Measurement Setup*.

| Control | Values and function |
| --- | --- |
| Operating mode | **Peak Detection**: search of the resonances. **Multiscan Measurement**: acquisition of all the detected overtones in sequence. **Single Measurement**: acquisition of one overtone |
| F1, F3, F5, F7, F9 | In multiscan mode they show or hide the curves; all the overtones are acquired and recorded in any case. In single mode they select the overtone to acquire. A button is disabled if Peak Detection discarded the overtone |
| Time elapsed (sec) | Duration of the run |

The operating mode can be changed only when no run is in progress.

<a id="s-tempcard"></a>

### 4.3 Temperature

<a id="f-temp"></a>

<img src="figures/temperature_card.png" alt="Temperature panel" width="388">

**Figure 6.** Panel *Temperature*: (1) state of the controller; (2) **ON** / **OFF** and **RESET**; (3) **T SET** and set point; (4) temperature read.

<a id="t-temp"></a>

**Table 8.** Controls of *Temperature*.

| Control | Function |
| --- | --- |
| **ON** / **OFF** | Enables or disables the temperature control |
| Set point | 5 to 45 °C, in steps of 1 °C. Available when the control is enabled |
| **T SET** | Sends the set point to the controller |
| **RESET** | Clears an error of the controller. See [Section 9.2](#s-tecerror) |

<a id="s-plotcontrols"></a>

### 4.4 Plot Controls

<a id="t-plotcontrols"></a>

**Table 9.** Controls of *Plot Controls*. They are active during a run and do not modify the datalog.

| Control | Function |
| --- | --- |
| **AUTO** | Restores the automatic scale of the plots |
| **CLEAR** | Deletes the curves from the plots |
| **SET REF** / **UNSET REF** | Sets the newest values as reference, or removes the reference. See [Section 7.2](#s-reference) |
| **N-SCALE** | Divides the frequency by n. See [Section 7.3](#s-nscale) |

<a id="s-log"></a>

### 4.5 System Log

The tab **System Log** lists the events of the session: connection, messages of the acquisition, errors of the temperature controller. The main events are also recorded in the file `openQCM Next Python SW.log`, in the folder `software/logged_data`.

<a id="s-status"></a>

### 4.6 Status bar

<a id="f-status"></a>

<img src="figures/status_bar.png" alt="Five states of the status bar" width="604">

**Figure 7.** Status bar: (1) connected, no run in progress; (2) Peak Detection in progress; (3) Peak Detection completed; (4) start of a run, average not yet complete; (5) acquisition in progress.

<a id="t-status"></a>

**Table 10.** Indicator of the status bar.

| Colour | State |
| --- | --- |
| Grey | Disconnected |
| Yellow | Connected, no run in progress |
| Orange | Processing in progress, or warning |
| Green | Acquisition in progress, or Peak Detection completed |
| Red | Error |

The field `T` shows the temperature read by the controller. The field `S` shows the time between two published values.

<a id="s-menus"></a>

### 4.7 Menus

<a id="t-menus"></a>

**Table 11.** Menu commands.

| Command | Function |
| --- | --- |
| **File → Open Log…** | Opens a datalog ([Section 8.3](#s-view)). Shortcut: Ctrl+O, ⌘O on macOS. Available also during a run |
| **File → Quit** | Closes the program |
| **View → Sidebar**, **Status Bar** | Show or hide the corresponding part of the window |
| **View → Δ Cursors (F / D)** | Shows two cursors on the frequency and on the dissipation plots ([Section 7.4](#s-cursors)) |
| **View → Grid** | Shows or hides the grid on all the plots |
| **View → Theme** | Light or dark theme |
| **Tools → Raw Data View** | Amplitude and phase of the current sweeps ([Section 6.2](#s-raw)) |
| **Tools → Peak Data View** | Result of the last Peak Detection ([Section 5.4](#s-peakview)) |
| **Tools → PID Control** | Parameters of the temperature controller ([Section 9.3](#s-pid)) |
| **Tools → Tec Current** | Current of the TEC against time ([Section 9.4](#s-tec)) |
| **Tools → Check Firmware Version** | Reads the firmware version ([Section 9.5](#s-firmware)). Connected, no run in progress |
| **Tools → Check Board Serial Number** | Reads the serial number of the board ([Section 9.6](#s-serialnumber)). Connected, no run in progress |
| **Help → Website**, **Email Support** | Opens the web page of the software, or a message to the support |
| **Help → Check for Updates…** | Reports whether a newer version of the program has been published. The same check is made at the start of the program |
| **Help → About openQCM NEXT** | Version of the program |

<a id="s-availability"></a>

### 4.8 Availability of the controls

<a id="t-availability"></a>

**Table 12.** Availability of the main controls in the three states of the program.

| Control | Disconnected | Connected, idle | Run in progress |
| --- | --- | --- | --- |
| List of the ports, **Refresh** | yes | no | no |
| **Start** / **Stop** | no | yes (**Start**) | yes (**Stop**) |
| Operating mode | yes | yes | no |
| Temperature **ON** / **OFF** | no | yes | yes |
| **AUTO**, **CLEAR**, **SET REF** | no | no | yes |
| **File → Open Log…**, **Tools → Peak Data View** | yes | yes | yes |

<a id="procedure"></a>

## 5 Measurement procedure

<a id="s-sequence"></a>

### 5.1 Sequence of operations

<a id="t-sequence"></a>

**Table 13.** Sequence of operations for a measurement.

| Step | Operation | Condition to proceed | See |
| --- | --- | --- | --- |
| 1 | Connect the instrument | Yellow indicator, firmware 0.1.5e | [Section 3.4](#s-connect) |
| 2 | Set the temperature (optional) | `Status in range` | [Section 5.2](#s-temp) |
| 3 | Execute Peak Detection | Fundamental and required overtones detected | [Section 5.3](#s-peak) |
| 4 | Select the acquisition mode | – | [Section 5.5](#s-method) |
| 5 | Start the run | `Monitoring!`, green indicator | [Section 5.6](#s-run) |
| 6 | Verify the sweeps | Acceptance criteria satisfied | [Section 6.3](#s-criteria) |
| 7 | Set the reference, record the initial state, then perform the experiment | Frequency and dissipation stable | [Section 5.7](#s-during) |
| 8 | Stop the run and archive the datalog | – | [Section 5.8](#s-stop) |

<a id="s-temp"></a>

### 5.2 Setting the temperature

**Prerequisites.** Instrument connected. No error of the temperature controller.

**Procedure.**

1. Press **ON**.
2. Enter the set point, from 5 to 45 °C.
3. Press **T SET**.

**Expected result.** The state changes from `Active getting setpoint` to `Status in range` when the set point is reached.

The commands can be used before and during a run; during a run they are transmitted at the next sweep. The displayed temperature is that read by the controller, not that of the liquid in contact with the crystal. After the introduction of a liquid, wait for thermal equilibrium.

<a id="s-peak"></a>

### 5.3 Peak Detection

Peak Detection searches the resonances of the crystal between 1 and 51 MHz, with a step of 500 Hz. It identifies the nominal frequency of the crystal (5 or 10 MHz) from the fundamental and stores the frequencies of the overtones, which are the initial frequencies of the measurement.

> Peak Detection must be executed before the first measurement and after each replacement of the crystal. The program does not prevent a run without it: in this case the run ends immediately with the message *The acquisition ended unexpectedly*.

**Prerequisites.** Instrument connected, crystal mounted, no run in progress.

**Procedure.**

1. In *Measurement Setup* select **Peak Detection**.
2. Press **Start**. **Stop** cancels the operation.
3. At the end, read the message with the frequencies detected ([Figure 8](#f-peakresult)).
4. Verify the peaks in **Tools → Peak Data View** ([Section 5.4](#s-peakview)).

**Expected result.** The status bar shows `Calibration Success`. The fundamental and the overtones required by the experiment are listed.

<a id="f-peakresult"></a>

<img src="figures/peak_detection_result.png" alt="Message with the result of Peak Detection" width="464">

**Figure 8.** Result of Peak Detection (simulated data).

<a id="t-peakresult"></a>

**Table 14.** Outcome of Peak Detection.

| Outcome | Consequence |
| --- | --- |
| All the overtones detected | The measurement can start |
| One or more overtones discarded | The message lists them. Their buttons are disabled and their values in the datalog are `nan`. The other overtones can be measured |
| Fundamental not identified | The measurement is not possible. Check the crystal and the contacts, then repeat |

The results are stored in the folder `software/openQCM`, in `PeakFrequencies.txt` and in `Calibration_5MHz.txt` or `Calibration_10MHz.txt`. The next Peak Detection overwrites them.

<a id="s-peakview"></a>

### 5.4 Verification of the detected peaks

**Tools → Peak Data View** shows the data of the last Peak Detection. The connection with the instrument is not required.

<a id="f-peakview"></a>

<img src="figures/peak_data_view.png" alt="Peak Data View with numbered parts" width="583">

**Figure 9.** *Peak Data View* (simulated data): (1) crystal, number of peaks and source file; (2) raw sweep, baseline and baseline-corrected sweep; (3) peak of the amplitude; (4) phase at the frequency of the amplitude peak; (5) maximum of the phase.

An overtone is discarded by the program if at least one of the following conditions occurs:

- the distance between the maxima of amplitude and phase is greater than 12.5 kHz;
- the maximum of the phase is not greater than 10°.

Verify in addition that each peak is isolated and that its frequency is close to an odd multiple of the fundamental.

<a id="s-method"></a>

### 5.5 Selection of the mode

<a id="t-modes"></a>

**Table 15.** Acquisition modes.

|  | Multiscan Measurement | Single Measurement |
| --- | --- | --- |
| Overtones acquired | all those detected, in sequence | one |
| Time between published values | about 8 s with five overtones | about 2 s |

Use multiscan mode when the comparison between overtones is required for the interpretation. Use single mode when a shorter sampling time is required and one overtone is sufficient.

<a id="s-run"></a>

### 5.6 Starting the run

**Prerequisites.** Peak Detection executed with the crystal in use. Mode selected.

**Procedure.** Press **Start**.

**Expected result.**

1. The name of the datalog appears above the button, which becomes **Stop**.
2. The status bar shows `processing early data...` while the averages are being filled: about one minute in multiscan mode.
3. The status bar shows `Monitoring!` with a green indicator. The published values are plotted and recorded.
4. The curves represent the absolute values. Press **SET REF** to display the shifts ([Section 7.2](#s-reference)).

<a id="s-during"></a>

### 5.7 Operations during the run

- Before the experiment, verify the acceptance criteria of [Section 6.3](#s-criteria) on every overtone, and repeat the verification after each change of the medium.
- Wait until the frequency and the dissipation are stable before applying the change to be measured.
- Record the time of each operation on the sample separately. The program has no function for annotations.
- The plots, the windows of the menu **Tools** and other datalogs can be used without effect on the acquisition.
- Do not disconnect the instrument.

<a id="s-stop"></a>

### 5.8 Stopping the run

Press **Stop**. The run ends, the datalog is closed and the plots are cleared. After a failure of the connection or of the computer, the datalog contains the data up to the last complete cycle.

> **Stop** also disables the temperature control and restores the set point of 25 °C. To continue at another temperature, repeat the procedure of [Section 5.2](#s-temp).

<a id="verification"></a>

## 6 Verification of the sweeps

The published values are meaningful only if each overtone has a single and complete amplitude peak. This condition cannot be verified on the plots against time. The program provides two views of the current sweeps; the acceptance criteria are in [Section 6.3](#s-criteria).

<a id="s-amplitude"></a>

### 6.1 Amplitude plot

The plot *Amplitude* of the main window ([Figure 4](#f-main), part 7) shows the current sweep of all the overtones acquired. In multiscan mode the horizontal axis is the distance from the frequency found by Peak Detection, so that all the overtones are visible on the same axis. A curve that is flat, interrupted, or without a maximum identifies an overtone to be examined in *Raw Data View*.

<a id="s-raw"></a>

### 6.2 Raw Data View

**Tools → Raw Data View** shows the current sweep of one overtone at a time, with the result of the same calculation that is used for the published values.

<a id="f-raw"></a>

<img src="figures/raw_data_view.png" alt="Raw Data View with numbered parts" width="712">

**Figure 10.** *Raw Data View* (simulated data): (1) overtones; (2) values of the current sweep; (3) samples and smoothed curve; (4) maximum of the amplitude; (5) band W; (6) level 0.3 dB below the maximum; (7) phase.

<a id="t-raw"></a>

**Table 16.** Text at the top of *Raw Data View*.

| Text | Content |
| --- | --- |
| `peak` | Resonance frequency f of the current sweep, not averaged |
| `band … @ peak - 0.3 dB` | Band W of the current sweep, not averaged |
| `D` | Dissipation, [Equation (1)](#e-d) |
| `samples` | Number of points of the sweep, 18001 |
| `BAND TRUNCATED (left)`, `(right)` | The amplitude does not decrease by 0.3 dB on that side inside the sweep window ([Section 6.4](#s-truncated)) |

The horizontal scale is set once, on the first sweep displayed. Use the mouse to change it ([Section 7.5](#s-zoom)). In liquid the maximum of the phase does not coincide with the maximum of the amplitude; this is normal.

<a id="s-criteria"></a>

### 6.3 Acceptance criteria

An overtone is suitable for the analysis if it satisfies all the criteria of [Table 17](#t-criteria). All of them are verified in *Raw Data View*.

<a id="t-criteria"></a>

**Table 17.** Acceptance criteria of an overtone.

| No. | Criterion | If not satisfied |
| --- | --- | --- |
| 1 | The amplitude has one maximum, without shoulders or secondary maxima | Check mounting, contacts and bubbles; repeat Peak Detection |
| 2 | Both limits of the band are inside the sweep: the text `BAND TRUNCATED` is absent | Exclude the overtone: the damping is too high for the window |
| 3 | The height of the peak is much greater than 0.3 dB | Exclude the overtone: the band is not defined with sufficient accuracy |
| 4 | In stable conditions, frequency and band are repeatable from one sweep to the next | Verify criteria 1–3, temperature and mounting |

For comparison, the difference between the maximum and the minimum of the amplitude in 45 sweeps measured in air, water and isopropanol [4] was 16–32 dB in air and 1.6–14 dB in the liquids. The lowest values are those of the 9th overtone.

<a id="f-gallery"></a>

<img src="figures/gallery.svg" alt="Amplitude in four cases" width="885">

**Figure 11.** Amplitude in four cases, calculated with the equivalent circuit of the crystal; each panel has its own scale. Grey: band measured by the program. (a), (b) Single peak, criteria satisfied. (c) Second resonance near the main one: criterion 1 not satisfied. (d) Very high damping: criteria 2 and 3 not satisfied.

<a id="s-truncated"></a>

### 6.4 Truncated band

If the amplitude does not decrease by 0.3 dB on one side of the maximum, the program extrapolates the limit of the band from the first or the last two points of the sweep. The status bar shows `Warning: bandwidth not measurable on F<n>`.

> The extrapolated value is averaged and written to the datalog like the others, and can be greater than the width of the sweep. The datalog does not contain the warning. Do not use the dissipation of an overtone for which the warning is frequent.

<a id="realtime"></a>

## 7 Real-time plots

The commands described in this chapter modify only the plots. The datalog always contains the absolute values.

<a id="s-plots"></a>

### 7.1 Plotted quantities

<a id="t-plots"></a>

**Table 18.** Plots of the central area.

| Plot | Quantity | Data |
| --- | --- | --- |
| Amplitude | Amplitude after the subtraction of the baseline, dB | Current sweeps |
| Temperature | Temperature read by the controller, °C | Against time |
| Resonance Frequency | f, Hz | Published values against time |
| Dissipation | Band W, Hz | Published values against time |

The numerical values above the curves are the newest published values, with the reference and the normalisation in use.

<a id="s-reference"></a>

### 7.2 Reference

**SET REF** stores the newest published values of each overtone and subtracts them from the curves, which then represent the shifts. The button becomes **UNSET REF**, which restores the absolute values. To move the reference to another instant, for example to a stable state in liquid, press **UNSET REF** and then **SET REF**.

Each run starts without a reference. In multiscan mode the absolute frequencies extend from 5 to 45 MHz on the same axis and the shifts are not visible: set the reference as soon as the status bar shows `Monitoring!`.

<a id="s-nscale"></a>

### 7.3 Normalisation by the overtone order

When **N-SCALE** is active (blue button), the frequency and its shift are divided by n, in the curves and in the numerical values. The dissipation is not divided. The normalisation is not active when the program starts.

With a thin rigid layer the normalised frequency shifts of all the overtones coincide.

> The label of the frequency axis can remain *Resonance Frequency* also when the values are divided by n. The colour of the button indicates the state.

<a id="s-cursors"></a>

### 7.4 Cursors

**View → Δ Cursors (F / D)** shows two vertical cursors on the frequency and on the dissipation plots. Drag the cursors to the two instants to be compared. The label shows the time interval Δt and the difference between the values nearest to the cursors.

<a id="f-cursors"></a>

<img src="figures/cursors.png" alt="Two cursors on the frequency plot" width="756">

**Figure 12.** Cursors on the frequency plot (simulated data).

> In multiscan mode the cursors read only the fundamental, regardless of the curves shown. For the other overtones use the two-window analysis ([Section 8.4](#s-two)).

<a id="s-zoom"></a>

### 7.5 Scale, grid and export

Drag to move the plot and use the wheel to change the scale. The right button opens the menu of [Table 19](#t-context).

<a id="t-context"></a>

**Table 19.** Context menu of the plots.

| Command | Function |
| --- | --- |
| **Auto-scale** | Enables the automatic scale of the plot |
| **Reset zoom** | Shows all the data once |
| **Mouse: select/zoom mode** / **pan mode** | Enlarges the rectangle selected with the mouse, or moves the plot |
| **Show grid** / **Hide grid** | Grid of the plot |
| **Show Δ cursors** / **Hide Δ cursors** | Cursors, on the frequency and dissipation plots |
| **Export…** | Saves the plot as an image or as data |

<a id="s-response"></a>

### 7.6 Response time

Because of the average of [Section 2.3](#s-average), a step of the measured quantity appears in the published values from the 2nd sweep and is complete at the 7th sweep after the change ([Figure 13](#f-average)). In multiscan mode with five overtones this corresponds to about 56 s. Faster kinetics cannot be resolved in this mode.

<a id="f-average"></a>

<img src="figures/average.svg" alt="Response of the average to a step" width="604">

**Figure 13.** Response of the published value to a step (grey), calculated with the average used by the program.

<a id="datalog"></a>

## 8 Datalog

<a id="s-files"></a>

### 8.1 Files and names

Each run creates one datalog in the folder `software/logged_data`. The data are written during the acquisition; no save command is required. The name contains the date and time of the start (`<start>`), the mode and, in single mode, the overtone ([Table 20](#t-names)).

<a id="t-names"></a>

**Table 20.** Names of the datalogs.

| Mode | Name |
| --- | --- |
| Multiscan | `<start>_multi.csv` |
| Single, fundamental | `<start>_F0.csv` |
| Single, overtone n | `<start>_F3.csv`, `_F5.csv`, `_F7.csv`, `_F9.csv` |

> The name and the content of the file do not indicate the measurement method. The software of the branch `impedance-analysis` uses the same names for data obtained with a different method: the two sets of values are not comparable.

<a id="s-format"></a>

### 8.2 Format

The file is a comma-separated text with decimal point and one header line. It contains one row per cycle in multiscan mode and one row per sweep in single mode.

<a id="t-format"></a>

**Table 21.** Columns of the datalog.

| Column | Unit | Content |
| --- | --- | --- |
| `Date`, `Time` | – | Local date and time |
| `Relative_time` | s | Time from the first published values, not from **Start** |
| `Temperature` | °C | Temperature read by the controller |
| `Frequency_0` … `Frequency_4` | Hz | Multiscan: f of the overtones 1, 3, 5, 7, 9 |
| `Dissipation_0` … `Dissipation_4` | MHz | Multiscan: D = W / 10<sup>6</sup> of the overtones 1, 3, 5, 7, 9 |
| `Resonance_Frequency`, `Dissipation` | Hz, MHz | Single: f and D of the selected overtone |

- The index of the column is a position, not the overtone order: `Frequency_1` is the 3rd overtone.
- The band in Hz, as shown in the plots, is W = `Dissipation` · 10<sup>6</sup>.
- `nan` identifies an overtone discarded by Peak Detection.
- With a 10 MHz crystal the rows contain three overtones and are shorter than the header.

> The datalogs written by the branch `main` from 18 to 23 December 2026 contain W / f, in ppm, instead of W / 10<sup>6</sup>. *Datalog View* recognises the unit from the values and shows it on the axis, *Hz* or *ppm*.

<a id="s-view"></a>

### 8.3 Datalog View

**File → Open Log…** opens a datalog in a separate window. Several windows can be open at the same time.

<a id="f-view"></a>

<img src="figures/datalog_view.png" alt="Datalog View with numbered parts" width="810">

**Figure 14.** *Datalog View* with the two-window analysis (simulated data): (1) absolute values at the reference; (2) overtone buttons; (3) command of the two-window analysis; (4) temperature; (5) reference line; (6) initial window; (7) final window; (8) results.

The curves are shifts from the reference line, which can be dragged along the time axis. The reference value is the mean of 5 consecutive samples. The buttons **F1** … **F9** show or hide the overtones.

<a id="s-two"></a>

### 8.4 Two-window analysis

**Purpose.** Calculate the shift between two intervals of the run, for every overtone.

**Procedure.**

1. Open the datalog and press **Two-window analysis**.
2. Drag the green band to the initial state, for example the state before the experiment.
3. Drag the amber band to the final state. Both intervals must be stable in frequency, dissipation and temperature.
4. Read the results in the panel at the right.

<a id="t-two"></a>

**Table 22.** Results of the two-window analysis.

| Result | Definition |
| --- | --- |
| Frequency shift, Dissipation shift | Mean of the final window minus mean of the initial window. Not divided by n |
| Frequency std, Dissipation std | Standard deviation in each window |
| Frequency noise (Hadamard / order) | Hadamard deviation in each window, [Equation (2)](#e-hadamard), divided by n |

<a id="e-hadamard"></a>

```math
\sigma_H = \sqrt{\frac{1}{6N} \sum_{k=1}^{N} (f_{k+1} - 2 f_k + f_{k-1})^2} \qquad (2)
```

where f<sub>k</sub> are the published frequencies in the window and N is the number of terms. This estimate is not affected by a constant drift. Since the published values are averages of overlapping sets of sweeps, it does not represent the noise of a single sweep.

<a id="s-python"></a>

### 8.5 Reading the datalog with Python

The following example calculates Δf and ΔW between two time intervals for the five overtones of a multiscan datalog. It requires the package `pandas`, which is not included in the environment of the program.

```python
import pandas as pd

d = pd.read_csv("2026-12-22_16-25-41_multi.csv")
t = d["Relative_time"]                                      # s
initial, final = t.between(0, 120), t.between(600, 720)

for k, n in enumerate((1, 3, 5, 7, 9)):
    f = d[f"Frequency_{k}"]                                 # Hz
    band = d[f"Dissipation_{k}"] * 1e6                      # Hz
    delta_f = f[final].mean() - f[initial].mean()
    delta_band = band[final].mean() - band[initial].mean()
    print(f"n = {n}: {delta_f:9.1f} Hz {delta_band:9.1f} Hz")
```

<a id="s-archive"></a>

### 8.6 Archiving

Copy the datalog, with its original name, to a folder outside the program. Record with it the information that the file does not contain:

- version and branch of the software, version of the firmware and serial number of the instrument;
- nominal frequency, coating and mounting of the crystal;
- result of Peak Detection and overtones excluded from the analysis;
- temperature set point and PID parameters, if modified;
- time of each operation on the sample.

<a id="controller"></a>

## 9 Temperature controller and firmware

<a id="s-tecstate"></a>

### 9.1 States of the temperature controller

<a id="t-tecstate"></a>

**Table 23.** States shown in the panel *Temperature*.

| Text | State |
| --- | --- |
| `Temperature Control: Not active`, or `Temperature Control` after **Stop** | Control disabled |
| `Temperature Control: Active getting setpoint` | Control enabled, set point not yet reached |
| `Temperature Control: Status in range` | Control enabled, set point reached |
| `Error: <name> -- press RESET` | Control stopped by an error |

<a id="s-tecerror"></a>

### 9.2 Reset after an error

**Procedure.**

1. Identify the error in the panel and apply the action of [Table 28](#t-tecerrors).
2. If the heat sink is hot, wait until it has cooled down.
3. Press **RESET**.
4. Press **ON** and verify the set point.

**Expected result.** The System Log reports `TEC controls released: error register clear`. The set point and the PID parameters are preserved.

**ON** and **T SET** remain disabled until the error has been cleared.

<a id="s-pid"></a>

### 9.3 PID parameters

**Tools → PID Control** sets the parameters of the control loop. The default values are suitable for normal operation. Modify them only if the temperature oscillates or reaches the set point too slowly.

<a id="f-pid"></a>

<img src="figures/pid_control.png" alt="PID Control window" width="388">

**Figure 15.** Window *PID Control*.

<a id="t-pid"></a>

**Table 24.** PID parameters, ranges and presets.

| Parameter | Unit | Range | Default #0 (Factory) | Default #1 |
| --- | --- | --- | --- | --- |
| Cycling time | ms | 1–1000 | 50 | 50 |
| P share | mA/K | 0–100 000 | 1000 | 500 |
| I share | mA/(K·s) | 0–100 000 | 200 | 50 |
| D share | (mA·s)/K | 0–100 000 | 100 | 300 |

- **Set PID** stores the values, sends them to the controller and reads them back. The stored values are sent again at each connection.
- **Read PID** reads the values held by the controller, without storing them.
- A new installation uses *Default #1*.

<a id="s-tec"></a>

### 9.4 Current of the TEC

**Tools → Tec Current** shows the current of the TEC during a run, in mA. A current that remains at its limit indicates that the set point cannot be reached: select a set point closer to the ambient temperature.

<a id="s-firmware"></a>

### 9.5 Firmware update

The program checks the firmware version at each connection. If the version is not 0.1.5e, it proposes the update. The check can be repeated with **Tools → Check Firmware Version**.

**Prerequisites.** No run in progress. Datalogs archived.

**Procedure.**

1. Accept the update with **Yes**. The program disconnects and opens the loader with the firmware file: Teensy Loader on macOS, TyUploader on Windows.
2. Load the firmware with the loader [5, 6]. Do not disconnect the instrument before the end.
3. In the program, press **Refresh** if the port has changed, then **Connect**.
4. Verify the version, execute Peak Detection and perform a short run.

> The update from the program has not yet been tested with this version. On Linux the loader is not included: follow the instructions of `firmware/README.md`.

<a id="s-serialnumber"></a>

### 9.6 Serial number

**Tools → Check Board Serial Number** reads the serial number stored in the board. The message `S/N not programmed` indicates that the number has not been written; it does not affect the operation of the instrument.

<a id="s-update"></a>

### 9.7 Software update

From the folder `software` of a copy obtained with git:

```bash
git stash push openQCM/config.txt
git pull
git stash pop
```

The first and the last command preserve the local settings.

<a id="messages"></a>

## 10 Messages and troubleshooting

For each problem, read first the status bar and then the tab **System Log**.

<a id="s-m-connection"></a>

### 10.1 Connection

<a id="t-m-connection"></a>

**Table 25.** Connection messages.

| Message | Cause | Action |
| --- | --- | --- |
| `no serial port found`, `No serial port selected!` | Instrument not detected | Check cable and power supply, press **Refresh** |
| `Port … is already in use by another openQCM instance!` | Program open twice | Close the other instance |
| `Unable to open port …` | Port used by another program, or missing permission | Close serial monitors and loaders. On Linux see [Table 5](#t-os) |
| *The board is still sending measurement data* | Sweep not yet completed | Wait and repeat |
| *The connection to the board was lost during the acquisition* | Cable disconnected or board reset | Restore the connection, press **Connect**. The datalog is saved up to the last complete cycle |
| `Serial stall: … empty line sent` | Behaviour of the USB driver of macOS 27 | None. No data are lost |

<a id="s-m-peak"></a>

### 10.2 Peak Detection

<a id="t-m-peak"></a>

**Table 26.** Peak Detection messages.

| Message | Cause | Action |
| --- | --- | --- |
| `empty buffer - reconnect the device and retry` | No data received | Disconnect and reconnect the instrument, repeat |
| `signal acquisition error - retry` | Incomplete data | Repeat |
| `peak not found - retry`, *unable to identify fundamental peak* | Crystal missing, damaged or incorrectly mounted | Check crystal and contacts, repeat |
| Overtones discarded | Weak or distorted peaks | Examine *Peak Data View*; clean and mount the crystal again |

<a id="s-m-measure"></a>

### 10.3 Measurement

<a id="t-m-measure"></a>

**Table 27.** Messages and symptoms during the measurement.

| Message or symptom | Cause | Action |
| --- | --- | --- |
| *The acquisition ended unexpectedly*, at the start | Peak Detection never executed (most frequent) | Execute Peak Detection ([Section 5.3](#s-peak)) |
| The same message, during a run | Error of the program | Restart the program; send the log file ([Section 4.5](#s-log)) to the support |
| *The selected overtone was discarded by the last Peak Detection* | No valid peak for the overtone | Select another overtone or repeat Peak Detection |
| `Warning: bandwidth not measurable on F<n>` | Peak wider than the window, or too weak | See [Section 6.4](#s-truncated) |
| `Warning: lower -3dB frequency not found`, or `upper` | The same, in single mode. The threshold is 0.3 dB, not the 3 dB of the text | See [Section 6.4](#s-truncated) |
| No published values after **Start** | Average not yet complete | Wait about one minute in multiscan mode |
| Flat curves in the frequency plot | Absolute values of several overtones on one axis | Press **SET REF** ([Section 7.2](#s-reference)) |
| Slow drift of the frequency | Temperature or mounting not stable | Wait for `Status in range` and for a stable baseline |
| Simultaneous steps of frequency and dissipation | Possible bubble or change of the mounting | Examine the amplitude peak ([Section 6.2](#s-raw)) |

<a id="s-m-tec"></a>

### 10.4 Temperature controller

<a id="t-tecerrors"></a>

**Table 28.** Errors of the temperature controller. After the action, execute the reset of [Section 9.2](#s-tecerror).

| Error | Cause | Action |
| --- | --- | --- |
| *Internal temperature too high* | Controller overheated | Let the heat sink cool down |
| *Thermal Latch-Up* | TEC at its current limit without reaching the set point | Let the heat sink cool down; select a set point closer to the ambient temperature |
| *Cycling time too small*, *Value out of range* | Invalid parameters | Select a preset in **PID Control** |
| *No Sensor detected*, *No TEC detected*, *TEC mispoled* | Hardware fault | Contact the support |

<a id="s-support"></a>

### 10.5 Support

Write to [info@openqcm.com](mailto:info@openqcm.com) and include: version of the software and of the firmware, operating system, datalog, log file ([Section 4.5](#s-log)), operations performed and exact text of the message.

<a id="equations"></a>

## A Equations and measurement method

<a id="s-divider"></a>

### A.1 Amplitude

The crystal, of impedance Z<sub>q</sub>, is in series with a resistor R = 52.3 Ω. The transfer function of the divider is

<a id="e-h"></a>

```math
H = \frac{R}{Z_q + R} \qquad (3)
```

The detector compares the voltage across the resistor with the applied voltage, which is attenuated by a constant factor K, and gives the voltage V<sub>MAG</sub> with a slope of 30 mV/dB. The amplitude A is

<a id="e-a"></a>

```math
A = \frac{V_{\mathrm{MAG}} - 0.9\,\mathrm{V}}{0.030\,\mathrm{V/dB}} = 20 \log_{10} (K |H|) \qquad (4)
```

The constant K shifts the whole curve and has no effect on f and W.

<a id="s-processing"></a>

### A.2 Processing of a sweep

<a id="t-processing"></a>

**Table 29.** Operations applied to each sweep.

| No. | Operation | Definition |
| --- | --- | --- |
| 1 | Baseline correction | Subtraction of the polynomial of order 8 fitted to the sweep from 1 to 51 MHz of the last Peak Detection |
| 2 | Filter | Savitzky–Golay, 51 points, order 3 |
| 3 | Smoothing | Smoothing spline, evaluated every 1 Hz |
| 4 | Resonance frequency | Frequency f of the maximum of the curve |
| 5 | Band | [Equation (5)](#e-w), with linear interpolation between the points |
| 6 | Average | Mean of the last 8 sweeps without the lowest and the highest value, separately for f and D |

The band is the distance between the two frequencies f<sub>1</sub> &lt; f &lt; f<sub>2</sub>, the nearest to the maximum, at which the amplitude has decreased by 0.3 dB:

<a id="e-w"></a>

```math
W = f_2 - f_1, \qquad A(f_1) = A(f_2) = A(f) - 0.3\,\mathrm{dB} \qquad (5)
```

The resolution of the frequency is 1 Hz for a single sweep and 1/6 Hz for the published value, which is the mean of six sweeps.

<a id="s-dissipation"></a>

### A.3 Meaning of the dissipation

The dissipation factor of a resonance is 1/Q = 2Γ / f<sub>s</sub>, with f<sub>s</sub> the series resonance frequency and Γ the half bandwidth of the conductance of the crystal. D differs from it in three respects:

- the width is measured on the amplitude in dB, which depends also on the resistor R and on the parallel capacitance of the crystal;
- the level is 0.3 dB below the maximum, not half of the height;
- the divisor is 10<sup>6</sup>, not the resonance frequency.

D is suitable to follow the damping of one overtone during a run. It cannot be compared with the dissipation given by other instruments, nor with that of the branch `impedance-analysis`, except for its method *Legacy (amplitude)*.

<a id="s-verification"></a>

### A.4 Comparison with the theory in liquids

[Figure 16](#f-shifts) compares the shifts measured in water and isopropanol with the frequency shift of the Kanazawa–Gordon relation for a Newtonian liquid [1].

<a id="f-shifts"></a>

<img src="figures/shifts.svg" alt="Shifts in water and isopropanol against overtone order" width="810">

**Figure 16.** Shifts of f and W from air at 25 °C, measured data, mean of three sweeps for each point.

<a id="t-measured"></a>

**Table 30.** Measured shift Δf divided by the theoretical one, data of [Figure 16](#f-shifts).

| Liquid | n = 1 | n = 3 | n = 5 | n = 7 | n = 9 |
| --- | --- | --- | --- | --- | --- |
| Water | 1.17 | 1.52 | 1.70 | 1.77 | 1.89 |
| Isopropanol | 1.19 | 1.56 | 1.74 | 1.85 | 1.91 |

The theory gives the shift of the series resonance. The maximum of the amplitude is at a lower frequency, because the parallel capacitance of the crystal adds a current that does not depend on the resonance, and the distance increases with the damping. In the equivalent circuit of the crystal, with a parallel capacitance of 14 pF and the damping of water, the distance is 0.1 kHz on the fundamental and 2.6 kHz on the 9th overtone; without the parallel capacitance it is zero. The data were obtained with one instrument and one crystal.

<a id="specs"></a>

## B Specifications and limitations

<a id="s-specs"></a>

### B.1 Specifications

<a id="t-specs"></a>

**Table 31.** Parameters of the acquisition.

| Parameter | Value |
| --- | --- |
| Sweep window | 18 kHz: 12 kHz below and 6 kHz above the centre frequency |
| Points of a sweep, step | 18 001, 1 Hz |
| Sampling time, multiscan with five overtones | about 8 s |
| Sampling time, single | about 2 s |
| Level of the band | 0.3 dB below the maximum |
| Average | 8 sweeps, lowest and highest excluded |
| Peak Detection | 1–51 MHz, step 500 Hz |
| Temperature set point | 5–45 °C, step 1 °C |

<a id="s-limits"></a>

### B.2 Limitations

- Only 5 MHz and 10 MHz crystals are supported.
- With 10 MHz crystals the overtones above 50 MHz are not acquired.
- The clock of the synthesiser is not calibrated: the absolute frequency is affected by a systematic error. Use the shifts within one run.
- The frequency is that of the maximum of the amplitude: in liquid its shift is not that of the series resonance ([Section A.4](#s-verification)).
- The dissipation is a width index, not the dissipation factor ([Section A.3](#s-dissipation)).
- The overtones are acquired in sequence, not simultaneously.
- The temperature is that of the controller, not that of the sample.

<a id="s-open"></a>

### B.3 Functions not yet verified

At the date of this manual the following verifications are open: firmware 0.1.5e on an instrument; firmware update from the program; operation on Windows and Linux. The measured data of this manual are sweeps recorded on 11 September 2026 with an earlier firmware and analysed with the functions of this version. The procedures were checked against the source code and with simulated data, not on an instrument.

<a id="references"></a>

## C References

**[1]** K. K. Kanazawa, J. G. Gordon, *Frequency of a quartz microbalance in contact with liquid*, Anal. Chem. 57 (1985) 1770–1771. [doi 10.1021/ac00285a062](https://doi.org/10.1021/ac00285a062)

**[2]** R. Battaglia, *Mastering Quartz Crystal Microbalance: An Essential Guide to QCM Technology* (2023), §2.4.3, §2.4.6, §3.3.4, Appendix B.

**[3]** Documents in the repository: `README.md` (measurement chain, software architecture, parameters), `software/docs/DATA_FORMAT_sweep_data.md` (format of the raw sweeps).

**[4]** Measured data, in the branch `impedance-analysis` of the repository: `research/air-ipa-water-1920-2026-09-11`, sweeps in air, water and isopropanol, 11 September 2026.

**[5]** PJRC, *Teensy Loader*. [pjrc.com/teensy/loader_mac.html](https://www.pjrc.com/teensy/loader_mac.html)

**[6]** Koromix, *TyTools and TyUploader*. [koromix.dev/tytools](https://koromix.dev/tytools)

The software is distributed under the licence GPL-3.0-or-later.
