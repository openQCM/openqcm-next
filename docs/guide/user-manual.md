# openQCM NEXT: software user manual

For the people who use the instrument. It describes the software of the branch `impedance-analysis`, version `1.0.0-rc.1`, with firmware `0.1.5e`.

The screenshots come from the real program fed with **simulated data**: a 5 MHz crystal in air and then in water. The numbers in them are not measurements
and say nothing about the performance of the instrument.

**Contents**

1. [Before you start](#1-before-you-start)
2. [Installation and first start](#2-installation-and-first-start)
3. [The main window](#3-the-main-window)
4. [First measurement, step by step](#4-first-measurement-step-by-step)
5. [Modes and measurement methods](#5-modes-and-measurement-methods)
6. [Temperature control](#6-temperature-control)
7. [Reading the plots](#7-reading-the-plots)
8. [The other windows](#8-the-other-windows)
9. [Files](#9-files)
10. [Firmware and serial number](#10-firmware-and-serial-number)
11. [Troubleshooting](#11-troubleshooting)
12. [Glossary](#12-glossary)

---

## 1. Before you start

The openQCM NEXT follows the resonance of a quartz crystal. For the fundamental and for each overtone it gives two quantities:

- the **resonance frequency**, which goes down when a mass is deposited or a liquid touches the crystal;
- the **dissipation D**, or the **half bandwidth Γ** of the resonance, which go up when the crystal is damped by a liquid or by a soft layer.

The software drives the instrument over USB, shows the two quantities in real time and saves them in a CSV file.

**Limits to know**

- Crystals of **5 MHz** (overtones 1, 3, 5, 7, 9) and **10 MHz** (1, 3, 5) only.
- The absolute frequency depends on a clock that is not calibrated. Use the *differences* within a run.
- The temperature shown is the one read by the controller, not that of the liquid on the crystal.
- This version is a release candidate. It has been run on macOS; it has not been tried on Windows or Linux yet. The default method has been tested in liquid on
  recorded sweeps; a run in liquid with this version is still to be done.

The full state of the checks is in [`VERIFICATION_1.0.0.md`](../VERIFICATION_1.0.0.md).

## 2. Installation and first start

You need [conda](https://docs.conda.io/) and an openQCM NEXT on a USB port.

```bash
git clone -b impedance-analysis https://github.com/openQCM/openqcm-next.git
cd openqcm-next/software
conda env create -f environment.yml
conda activate openqcm-next
python run.py
```

On a Mac with Apple silicon, replace the third command with `CONDA_SUBDIR=osx-64 conda env create -f environment.yml`. The notes for Linux, for `pip` and for macOS 27 are
in the [README](../../README.md#install).

The next times two commands are enough, from the `software/` folder:

```bash
conda activate openqcm-next
python run.py
```

The window opens disconnected and in *Peak Detection* mode, which is the first thing to do with a new crystal.

![Main window after the start, disconnected](figures/main_window_start.png)
*The window after the start: no connection yet, so START and the temperature commands are disabled.*

## 3. The main window

![Main window during a multiscan run, with numbered parts](figures/main_window.png)
*A multiscan run: air, then water after about 12 minutes. Simulated data.*

| | Part | What it is for |
|---|---|---|
| 1 | **Menus** | *File*, *View*, *Tools*, *Help*: see below |
| 2 | **Serial Connection** | list of the serial ports, *Refresh*, *Connect* / *Disconnect* |
| 3 | **Measurement Setup** | mode, overtones, measurement method, time elapsed |
| 4 | **Temperature** | state of the controller, *ON* / *OFF*, *RESET*, *T SET* with its value, temperature read |
| 5 | **Plot Controls** | *AUTO*, *CLEAR*, *SET REF* / *UNSET REF*, *N-SCALE* |
| 6 | **Start / Stop** | one button. The name of the file being written is above it |
| 7 | **Plots** and **System Log** | the plots, or the list of the events of the session |
| 8 | **Amplitude** and **Temperature** | amplitude of the sweeps in progress; temperature against time |
| 9 | **Frequency** | newest value of every overtone, and its history |
| 10 | **Bandwidth Γ** or **Dissipation D** | the same for the second quantity; the list on the right chooses which one |
| 11 | **Impedance** | conductance G, susceptance B and admittance locus of the sweeps in progress |
| 12 | **Status bar** | state and message, temperature `T`, time between two samples `S`, progress |

The bars between the panels can be dragged, to enlarge a plot or to close a panel.

**Colour of the dot in the status bar**

| Colour | State |
|---|---|
| grey | disconnected |
| yellow | connected, nothing running |
| orange | processing, or a warning |
| green | measuring |
| red | error |

**Menus**

| Menu | Items |
|---|---|
| **File** | *Open Log…* (Ctrl+O, ⌘O on a Mac): opens a saved datalog. *Quit* |
| **View** | shows or hides the *Sidebar*, the *Status Bar*, the *Δ Cursors* and the *Grid*; *Theme*, light or dark. The button at the top right changes the theme too |
| **Tools** | *Raw Data View*, *Impedance Data View*, *Peak Data View*, *PID Control*, *Impedance Fit (live)*, *Tec Current*, *Check Firmware Version*, *Check Board Serial Number* |
| **Help** | *Website*, *Email Support*, *Check for Updates…*, *About openQCM NEXT* |

## 4. First measurement, step by step

### 4.1 Connect

1. Plug in the instrument. If its port is not in the list, press **Refresh**.
2. Choose the port and press **Connect**.

The software takes the port for itself, checks the firmware, reads the serial number and sends the PID parameters to the temperature controller. The status bar then
says `connected to … (exclusive)`. If a firmware update is offered, see [chapter 10](#10-firmware-and-serial-number).

### 4.2 Set the temperature

1. Press **ON**. The value and *T SET* become available only now.
2. Choose the temperature, 5 to 45 °C in whole degrees.
3. Press **T SET**.

Wait for `Status in range` before you measure. You can also measure without temperature control: leave it off.

### 4.3 Find the resonances: Peak Detection

1. In *Measurement Setup* choose **Peak Detection**.
2. Press **Start**.

The instrument sweeps from 1 to 51 MHz, looks for the fundamental and for the overtones, and recognises a 5 or a 10 MHz crystal.

![Peak Detection in progress](figures/peak_detection_running.png)
*Peak Detection in progress: the resonances appear as spikes in the amplitude plot. Simulated data.*

At the end a message gives the result.

<img src="figures/peak_detection_result.png" alt="Result of Peak Detection: fundamental frequency, number of overtones and their frequencies" width="420">

- **Discarded** overtones, if any, are listed in the message. Their button is disabled and in the datalog their values are `nan`.
- To look at the peaks one by one: *Tools → Peak Data View*.
- **Stop** cancels a Peak Detection in progress.

⚠️ **Repeat Peak Detection after every change of crystal, and do it before the first measurement ever.** In this version nothing stops you from starting without it: the run
ends at once with *The acquisition ended unexpectedly*.

### 4.4 Choose what to measure

<img src="figures/measurement_setup.png" alt="Measurement Setup: mode, overtone buttons, measurement method" width="264">

1. Mode: **Multiscan Measurement** for all the overtones, **Single Measurement** for one.
2. **Measurement method**: leave **PS Lorentzian fit**, unless you have a reason to change it ([chapter 5](#5-modes-and-measurement-methods)).

Mode and method cannot be changed during a run.

### 4.5 Start and stop

1. Press **Start**. The first 8 sweeps of each overtone fill the averages, and the status bar says `processing early data...`. In multiscan the first values
   arrive about a minute after START.
2. When the dot is green and the message is `Monitoring!`, the values are being plotted and saved. The name of the file is above the button.
3. Wait for a stable baseline, then start your experiment: liquid, sample, rinse.
4. Press **Stop** to finish.

⚠️ **Stop also switches the temperature control off and takes the set point back to 25 °C.** To go on at another temperature, press *ON* and *T SET* again. The plots are
cleared; the file is complete and you can open it with *File → Open Log…*.

## 5. Modes and measurement methods

### Multiscan or Single

| | Multiscan Measurement | Single Measurement |
|---|---|---|
| Overtones | all those found, in turn | one |
| Time between two values | about 8 s with five overtones | about 2 s |
| Buttons **F1** … **F9** | show or hide the curves. Every overtone is measured and saved anyway | choose the overtone to measure |
| When the values start | N-SCALE is on, and the first values become the reference | absolute values |

Each value, in both modes, is an average of the last 8 sweeps with the lowest and the highest left out. A sudden change therefore needs 8 sweeps to appear in full, about a minute in
multiscan, and neighbouring points are not independent.

### The three methods

| Method | How it finds the resonance | Use it for |
|---|---|---|
| **PS Lorentzian fit** (default) | fits a peak, a Lorentzian with a phase shift, to the conductance | normal work |
| **Max / half width of G** | maximum of the conductance and its half width, without a fit | comparison with the fit |
| **Legacy (amplitude)** | maximum of the amplitude and its width 0.3 dB below | continuity with the original software of the NEXT |

- If a fit is not good enough, the program uses the maximum of G for that sweep and says so in the System Log: `WARNING: F<n>, Lorentzian fit rejected`.
- ⚠️ **Do not compare values from different methods**, nor these files with those of the software of the branch `main`.
- With *Legacy* the second quantity is a width in Hz, not a dissipation in ppm.

The equations are in [`METHOD.md`](../impedance-analysis/METHOD.md).

## 6. Temperature control

<img src="figures/temperature_card.png" alt="Temperature card with the control active and in range" width="264">

| Command | Effect |
|---|---|
| **ON** / **OFF** | switches the controller on or off. It works before and during a run; during a run the command leaves at the next sweep |
| value + **T SET** | sets the temperature, 5 to 45 °C. Available only when the control is ON |
| **RESET** | clears an error of the controller. Available only when there is one |

| The coloured band says | Meaning |
|---|---|
| `Temperature Control: Not active` | off |
| `Active getting setpoint` | on, the temperature is moving to the set point |
| `Status in range` | on, the set point is reached |
| `Error: … -- press RESET` | the controller has stopped |

**After an error** *ON* and *T SET* are locked.

1. If the heat sink is hot, wait until it cools down.
2. Press **RESET**. The control stays off; set point and PID parameters are kept.
3. Press **ON**.

### PID parameters

*Tools → PID Control* changes how the controller reaches the set point. A new installation starts from *Default #1*. Change the values only if the temperature oscillates or is too
slow; a preset takes you back to known ones.

<img src="figures/pid_control.png" alt="PID Control window: preset, cycling time, P, I and D shares" width="360">

- **Preset**: *Default #0 (Factory)*, *Default #1* or *Custom*.
- **Set PID** saves the values, sends them and reads them back. They are kept at the next start and sent again at every *Connect*.
- **Read PID** shows what the controller holds, without saving it.

*Tools → Tec Current* draws the current of the Peltier element during a run.

<img src="figures/tec_current.png" alt="Current of the Peltier element against time" width="560">

*Current of the Peltier element. Simulated data.*

## 7. Reading the plots

**Nothing in this chapter changes the datalog**, which always holds the absolute values.

| Command | Effect |
|---|---|
| **SET REF** | the newest values become zero: from now on the plots show the shifts. **UNSET REF** goes back to the absolute values |
| **N-SCALE** | divides frequency and Γ by the overtone order n, to compare the overtones. D is never divided. Blue when it is on, brown when it is off |
| **AUTO** | gives back the automatic scale after a zoom |
| **CLEAR** | empties the plots |
| list *Bandwidth Γ (Hz)* / *Dissipation D (ppm)* | chooses the second quantity |

A multiscan run sets the reference and N-SCALE by itself at the first values, one line per overtone in the System Log: `Reference set automatically on …`. If you want the
shifts from another moment, for example from a stable baseline in liquid, press *UNSET REF* and then *SET REF*.

**Γ or D?** They say the same thing in two ways: D = 2Γ / f. Γ is a width in Hz; D is a ratio, in parts per million.

**What to expect.** When a crystal goes from air to water, theory predicts for every overtone a frequency that goes down and a Γ that goes up by the same number of hertz. For a 5 MHz crystal at
25 °C this is about 700 Hz on the fundamental. This is the step in the picture of [chapter 3](#3-the-main-window).

**Mouse and right click**

- Drag to move the plot; the wheel changes the scale.
- The right button opens a menu: *Auto-scale*, *Reset zoom*, *Mouse: select/zoom mode* (drag a rectangle to enlarge it; *pan mode* goes back), grid, *Δ cursors*, *Export…*.
- **Δ cursors**, on the plots of frequency and of Γ / D: two lines to drag; the label gives the time and the change between them. ⚠️ In multiscan they read the
  fundamental only.

**The Impedance panel** is a quick check of the measurement. G should be a clean peak and the locus of B against G close to a circle. If the peak of G is distorted, check
the contacts, look for a bubble and inspect the crystal. A locus that is broken while G is a clean peak concerns B only: frequency, Γ and D come from G.

In multiscan the horizontal axis of the sweeps is *Frequency, overtones at f/n*: every curve is moved near the fundamental, to see them together.

## 8. The other windows

They are in *Tools*, and can stay open during a run.

### Raw Data View

![Raw Data View](figures/raw_data_view.png)
*Amplitude and phase of the sweep in progress, one tab per overtone. Simulated data.*

What the detector sees, before any calculation of the conductance: samples, filtered curve and its maximum. The maximum of the amplitude is **not** the resonance frequency of
the default method.

### Impedance Data View

![Impedance Data View](figures/impedance_data_view.png)
*Conductance and susceptance, with the resonance frequency and the band ± Γ. Simulated data.*

### Impedance Fit (live)

![Impedance Fit window](figures/impedance_fit.png)
*Conductance and fit, residual, susceptance, admittance locus, and one row per overtone. Simulated data.*

It shows how good the fit is. In the table:

| Column | Meaning |
|---|---|
| `f_res`, `Γ`, `D` | values of the last sweep, not averaged |
| `φ` | phase shift of the peak. Small when the peak is symmetric |
| `rms` | distance between data and fit, in % of the height of the peak. Above 5 % the fit is rejected |
| `source` | `fit`, or the maximum of G when the fit was rejected |

**freeze** stops the picture, not the measurement.

### Peak Data View

![Peak Data View](figures/peak_data_view.png)
*The last Peak Detection: sweep from 1 to 51 MHz, baseline and peaks found. Simulated data.*

### Datalog View

*File → Open Log…* opens a saved file, also during a run. You can open several windows to compare files.

![Datalog View with the two-window analysis](figures/datalog_view.png)
*A saved file with the two-window analysis open. Simulated data.*

- The curves are **shifts from the red dashed line**. Drag it to move the zero; the box *Reference* gives the absolute values there.
- The buttons **F1** … **F9** show or hide the overtones.
- **Two-window analysis** compares two stretches of the run. Drag the **green** band on the initial state and the **amber** band on the final one: the box gives shifts,
  means, standard deviations and noise.
- The noise is a *Hadamard deviation*, which ignores a constant drift, divided by the overtone order. The shifts are not divided.

## 9. Files

The program writes in `software/logged_data/`:

| File | Content |
|---|---|
| `<start>_multi.csv`, `<start>_F<n>.csv` | datalog of a multiscan or of a single run |
| the same with `_max` or `_legacy` before `.csv` | the same, with the other two methods |
| `openqcm-next.log` | events of the program. Send it with a request for help |

`<start>` is the date and time of START, `<n>` the overtone.

**Columns of a datalog**

| Column | Unit | Content |
|---|---|---|
| `Date`, `Time` | | local date and time of the row |
| `Relative_time` | s | time from the first averaged values, about a minute after START in multiscan |
| `Temperature` | °C | read by the controller |
| `Frequency_0` … `Frequency_4` | Hz | multiscan: overtones 1, 3, 5, 7, 9 |
| `Dissipation_0` … `Dissipation_4` | 10⁻⁶ (ppm) | multiscan: the same overtones |
| `Resonance_Frequency`, `Dissipation` | Hz, 10⁻⁶ | single |

⚠️ The number in the column is a position, not the overtone: `Frequency_1` is the **3rd** overtone.

- To obtain Γ in Hz: `Dissipation × 10⁻⁶ × Frequency / 2`.
- With *Legacy*, `Dissipation` is a width in MHz.
- `nan` is an overtone discarded by Peak Detection, or a value that could not be measured.
- ⚠️ The method is written in the file name only. Do not remove the suffix when you rename a file.
- The file is written during the run. If the run ends badly, it holds everything up to the last complete cycle.

Rows with missing fields, an example in Python and the older formats: [`DATA_FORMAT_datalog.md`](../../software/docs/DATA_FORMAT_datalog.md).

The program also keeps its settings and the last Peak Detection in `software/openQCM/` (`config.txt`, `PeakFrequencies.txt`, `PeakFrequenciesRT.txt`, `Calibration_*.txt`). Do not edit
them by hand.

## 10. Firmware and serial number

The software expects firmware **`0.1.5e`** and checks it at every *Connect*. You can ask for it with *Tools → Check Firmware Version*, when connected and not measuring.

If the version is another one, the program offers the update:

1. Press **Yes**. The program disconnects and opens the loader with the right file: Teensy Loader on macOS, TyUploader on Windows.
2. Load the firmware with the loader, and wait for the end.
3. Press **Connect** again.

⚠️ The update from this window has not been tried yet with this version, neither on macOS nor on Windows. On Linux there is no loader in the package: follow
[`firmware/README.md`](../../firmware/README.md).

*Tools → Check Board Serial Number* reads the number of the board: four digits, series and unit, for example `1920`. `S/N not programmed` means that the number was never
written: the instrument works anyway.

## 11. Troubleshooting

Look at the status bar first, then at the **System Log** tab.

**Connection**

| Message or symptom | Cause | What to do |
|---|---|---|
| `no serial port found`, or `No serial port selected!` | the instrument is not seen | check cable and power, then *Refresh* |
| `Port … is already in use by another openQCM instance!` | the program is open twice | close the other window |
| `Unable to open port …` | another program holds the port, or you have no permission | close serial monitors and loaders; on Linux see the [README](../../README.md#install) |
| *The board is still sending measurement data* | the instrument is finishing a sweep | wait a moment and try again |
| *The connection to the board was lost during the acquisition* | cable unplugged, or board reset | plug it in and press *Connect*. The file is saved up to the last complete cycle |
| `Serial stall: … empty line sent` in the System Log | known behaviour of macOS 27 | nothing: no data are lost |

**Peak Detection**

| Message | Cause | What to do |
|---|---|---|
| `empty buffer - reconnect the device and retry` | no data from the board | disconnect, unplug, plug in, connect, repeat |
| `signal acquisition error - retry` | incomplete data | repeat |
| `peak not found - retry`, or *unable to identify fundamental peak* | no resonance: crystal missing, badly mounted or broken | check crystal and contacts, repeat |
| some overtones discarded | weak or distorted peaks | look at *Peak Data View*; clean the crystal and mount it again |

**Measurement**

| Message or symptom | Cause | What to do |
|---|---|---|
| *The acquisition ended unexpectedly* right after START | most often: Peak Detection was never made | run Peak Detection, then START |
| the same message during a run | an error of the program | restart, and send `openqcm-next.log` to the support |
| *The selected overtone was discarded by the last Peak Detection* | that overtone has no valid peak | choose another one, or repeat Peak Detection |
| `Warning: bandwidth not measurable on F<n>` | the peak is wider than the sweep, or too weak | look at *Impedance Data View*; check for bubbles and contacts |
| `Warning: lower -3dB frequency not found`, or `upper` | the same, in single mode | the same |
| `Lorentzian fit rejected` now and then | a disturbed sweep | nothing: that sweep used the maximum of G |
| `Lorentzian fit rejected` all the time | distorted peak | look at *Impedance Fit (live)* |
| values that do not start | the averages are filling | wait about a minute in multiscan |
| frequency that drifts slowly | temperature or mounting not stable yet | wait for `Status in range` and for a flat baseline |

**Temperature**

| Error | What to do |
|---|---|
| *Internal temperature too high* | let the heat sink cool down, then *RESET* and *ON* |
| *Thermal Latch-Up* | the Peltier element worked at its limit without reaching the set point. Let it cool down, *RESET*, *ON*, and choose a temperature closer to the ambient |
| *No Sensor detected*, *No TEC detected*, *TEC mispoled* | hardware fault: contact the support |
| *Cycling time too small*, *Value out of range* | load a preset in *PID Control*, then *RESET* |

Support: [info@openqcm.com](mailto:info@openqcm.com). Send the version (*Help → About openQCM NEXT*), the datalog and `openqcm-next.log`.

## 12. Glossary

| Term | Meaning |
|---|---|
| **Fundamental, overtone** | the lowest resonance of the crystal, and its odd multiples. F1 is the fundamental, F3 the 3rd overtone, and so on |
| **n** | overtone order: 1, 3, 5, 7, 9 |
| **Sweep** | one scan of the frequencies around a resonance: 18 001 points, 1 Hz apart |
| **Cycle** | one sweep of every overtone, in multiscan |
| **Conductance G, susceptance B** | the two parts of the electrical admittance of the crystal. G has a peak at the resonance |
| **Admittance locus** | B drawn against G. A circle, for an ideal resonance |
| **Γ** | half bandwidth: half of the width of the peak of G at half of its height, in Hz |
| **D** | dissipation, 2Γ / f, in 10⁻⁶ (ppm) |
| **Baseline** | the stable stretch before the experiment, from which the shifts are taken |
| **TEC** | thermoelectric cooler, the Peltier element that heats and cools the sensor |
| **PID** | the rule of the temperature controller: proportional, integral and derivative shares |
