<img src="figures/openqcm_icon.png" alt="openQCM icon" width="132">

# openQCM NEXT

Software user manual

Quartz Crystal Microbalance  
with impedance analysis and dissipation monitoring

VERSION 1.0.0-rc.1

Installation • Peak Detection • Multi-overtone acquisition • Data review

A practical operating reference for researchers  
and technically experienced laboratory users.

Software branch impedance-analysis  
Expected firmware 0.1.5e

Edition 1.0  
23 December 2026

Software by openQCM / Novaetech S.r.l.

## Contents

Choose a procedure below or use the document bookmarks.

- [About this manual](#about)
- [Introduction to the NEXT](#intro1)
- [Using the NEXT as a QCM](#intro2)
- [1 Before you begin](#s1)
- [2 Install and start the software](#s2)
- [3 Connect and identify the instrument](#s3)
- [4 Complete your first measurement](#s4)
- [5 Navigate the main window](#s5)
- [6 Use the menus](#s6)
- [7 Control the temperature](#s7)
- [8 Run Peak Detection](#s8)
- [9 Inspect the detected resonances](#s9)
- [10 Choose mode and measurement method](#s10)
- [11 Acquire a measurement](#s11)
- [12 Set a reference and control the plots](#s12)
- [13 Read the live plots](#s13)
- [14 Inspect a sweep and its fit](#s14)
- [15 Review a datalog](#s15)
- [16 Locate and preserve your data](#s16)
- [17 Understand the datalog format](#s17)
- [18 Maintain software and firmware](#s18)
- [19 Troubleshoot start and connection](#s19)
- [20 Troubleshoot measurements](#s20)
- [21 Record a reproducible experiment](#s21)
- [22 Glossary](#s22)
- [23 References and document control](#s23)

<a id="about"></a>

## About this manual

This manual explains how to install and operate the software of the **openQCM NEXT**, how to obtain and inspect a measurement, how to preserve its data and how to solve common problems. It is for researchers and laboratory users who know their experiment but are new to this program.

### Software and document scope

| Item | Scope |
|---|---|
| Software | openQCM NEXT version 1.0.0-rc.1, a release candidate |
| Source | branch `impedance-analysis` of the repository, reviewed 23 December 2026 |
| Expected firmware | 0.1.5e |
| Manual edition | 1.0 • 23 December 2026 • English |
| Publisher of the software | openQCM / Novaetech S.r.l. |

The software of the branch `main` is a different program: it measures with the amplitude method only. This manual does not describe it.

> **State of the checks.** This version has been run on macOS. It has not been tried on Windows or Linux yet. The default method has been tested in liquid on recorded sweeps; a run in liquid with this version is still to be done. The full list is in [R2].

### How to use the guide

For a first run, follow chapters 1–4 in order. Chapters 7–12 describe each operation in detail. Chapters 15–17 are about the data files. Chapters 19 and 20 help when something goes wrong.

**Conventions.** Bold text is a visible control or a menu command. An arrow separates a menu from its item: **Tools → PID Control**. `Monospaced text` is a file name, a command or a message of the program.

**Figures.** The screenshots come from the real program fed with **simulated data**: a 5 MHz crystal in air and then in water. The numbers in them are not measurements and say nothing about the performance of the instrument. The numbers in blue circles are explained in each caption.

*Source reference [R1–R3, R12]*

<a id="intro1"></a>

## Introduction to the NEXT

The openQCM NEXT is a quartz crystal microbalance. It sweeps the frequency around the resonances of a quartz crystal, on the fundamental and on the odd overtones, and measures how the crystal responds. The program on the computer turns every sweep into a resonance frequency and a dissipation, draws them in real time and saves them. The instrument also controls the temperature of the sensor.

### The quartz crystal as a sensor

Quartz is piezoelectric: an alternating voltage makes it vibrate. Near a resonance the response depends on the crystal and on what touches its surface.

- The **resonance frequency** goes down when a mass is deposited or when a liquid touches the crystal.
- The **half bandwidth Γ** and the **dissipation D** go up when a liquid or a soft layer damps the vibration.

The two quantities complete each other. A frequency shift alone does not identify a mass or a molecule: in liquid, or with soft films, the medium and the viscosity also contribute.

### How the NEXT interrogates the sensor

![Signal path: in the instrument, synthesiser, crystal in a voltage divider, detector, Teensy and temperature controller; in the computer, conductance, fit, average, plots and datalog](figures/signal_path.png)

**Figure 1.** Functional measurement path. Blue: measurement; brown: temperature control. Logical schematic, not a wiring diagram. [R4, R5]

A synthesiser sends a voltage at a precise frequency through the crystal. A detector compares the signal with a reference and gives its magnitude and its phase. The board repeats this at every frequency of the sweep and sends the readings over USB.

The program knows the circuit around the crystal, so it can calculate the electrical admittance of the crystal from magnitude and phase. The admittance has two parts, the **conductance G** and the **susceptance B**. G has a peak at the resonance: its position gives the frequency, its width gives Γ. This is called **impedance analysis**.

*Source reference [R4, R5]*

<a id="intro2"></a>

## Using the NEXT as a QCM

### From the sensor response to a result

A QCM experiment observes a change from a known state. Mount the crystal, find its resonances, wait for a stable baseline, then apply the change: a liquid, a sample, a rinse.

| Stage | What you have | What to remember |
|---|---|---|
| Sweep | magnitude and phase against frequency | It is the input of the analysis, not a result. |
| Analysis of the sweep | G, B, resonance frequency, Γ and D | The values depend on the measurement method you choose: chapter 10. |
| Datalog | averaged frequency, dissipation and temperature against time | It is the record of the measurement. Commands on the plots do not change it. |
| Interpretation | mass, thickness, viscosity | You do it after the run, with a model that fits your sample. The program does not calculate a mass. |

### A practical experimental sequence

1. Write down the crystal, the medium, the versions of software and firmware.
2. Set the temperature and wait until it is reached.
3. Run **Peak Detection** and look at the resonances found.
4. Start a run and wait for a stable baseline.
5. Apply the change. Write down the time.
6. Stop, open the datalog again and archive it with your notes.

### Limits that matter

- Crystals of **5 MHz** (overtones 1, 3, 5, 7, 9) and **10 MHz** (overtones 1, 3, 5) only.
- The absolute frequency depends on a clock that is not calibrated. Use the *differences* within a run.
- The overtones are measured one after the other, not at the same instant.
- The temperature is the one read by the controller, not that of the liquid on the crystal.
- Values obtained with different measurement methods cannot be compared.

*Source reference [R2, R4, R7]*

<a id="s1"></a>

## 1 Before you begin

### What the software reports

| Quantity | Meaning | Unit |
|---|---|---|
| Resonance frequency | position of the peak of G | Hz |
| Half bandwidth Γ | half of the width of the peak of G, at half of its height | Hz |
| Dissipation D | 2Γ divided by the frequency | 10⁻⁶, written `ppm` |
| Temperature | value read by the controller | °C |

Γ and D say the same thing in two ways: Γ is a width, D is a ratio.

### Prepare the instrument and the computer

- An openQCM NEXT, powered and connected with a USB data cable.
- A 5 MHz or a 10 MHz crystal, mounted as the instructions of the instrument say.
- A folder with write permission and enough free space.
- A computer that does not go to sleep during the run.
- No other program on the serial port of the instrument: close serial monitors and firmware loaders.

### Names of the overtones

**F1** is the fundamental. **F3**, **F5**, **F7** and **F9** are the 3rd, 5th, 7th and 9th overtones. A button that is disabled after Peak Detection means that the overtone was not found or was discarded; it does not mean that the instrument is disconnected.

*Source reference [R3, R8]*

<a id="s2"></a>

## 2 Install and start the software

A standalone application is not available yet. The program runs from its Python source. You need [conda](https://docs.conda.io/) and git.

### Create the environment

```bash
git clone -b impedance-analysis https://github.com/openQCM/openqcm-next.git
cd openqcm-next/software
conda env create -f environment.yml
conda activate openqcm-next
python run.py
```

The versions of the libraries are fixed. Do not update them: the interface needs PyQt 5.9.2.

| System | What changes |
|---|---|
| Mac with Apple silicon | use `CONDA_SUBDIR=osx-64 conda env create -f environment.yml` as third command. The program runs under Rosetta 2 |
| Linux | give your user access to the serial port with `sudo usermod -a -G dialout,uucp $USER`, then log out and in again |
| Without conda | `pip install -r requirements.txt` with Python 3.9. On recent systems pip may not find PyQt5 5.9.2 |

### Start the program

From the second time two commands are enough, in the `software` folder:

```bash
conda activate openqcm-next
python run.py
```

Always start from the `software` folder: the program reads and writes its files there.

![Main window after the start, disconnected](figures/main_window_start.png)

**Figure 2.** The window after the start. There is no connection yet, so START and the temperature commands are disabled. The mode is Peak Detection, the first thing to do with a new crystal. [R9]

*Source reference [R1, R3]*

<a id="s3"></a>

## 3 Connect and identify the instrument

### Connect

<img src="figures/serial_connection.png" alt="Serial Connection card: list of ports, Refresh and Connect" width="264">

**Figure 3.** Serial Connection: (1) list of the ports; (2) Refresh; (3) Connect, which becomes Disconnect. [R9]

1. Plug in the instrument. If its port is not in the list, press **Refresh**.
2. Choose the port.
3. Press **Connect**.

The program takes the port for itself, checks the firmware, reads the serial number and sends the PID parameters to the temperature controller. The status bar then says `connected to … (exclusive)`.

### What to check before continuing

- The dot in the status bar is yellow.
- No firmware update is offered. If it is, see chapter 18.
- **Tools → Check Board Serial Number** gives the number of your instrument, if you have more than one.

### End the connection

Press **Disconnect** when no run is in progress, or simply close the program. While the program is connected, no other program can use the port.

*Source reference [R9, R10]*

<a id="s4"></a>

## 4 Complete your first measurement

![Six steps: connect, set the temperature, Peak Detection, choose mode and method, start and measure, stop and keep the data](figures/workflow.png)

**Figure 4.** Operating sequence for a first measurement.

1. **Connect.** Choose the port and press **Connect**. Chapter 3.
2. **Set the temperature.** Press **ON**, choose the value, press **T SET**. Wait for `Status in range`. Chapter 7.
3. **Find the resonances.** In *Measurement Setup* choose **Peak Detection** and press **Start**. Read the result. Chapter 8.
4. **Choose what to measure.** Select **Multiscan Measurement** and leave the method on **PS Lorentzian fit**. Chapter 10.
5. **Start and measure.** Press **Start**. After about a minute the status bar says `Monitoring!`. Wait for a stable baseline, then begin your experiment. Chapter 11.
6. **Stop and keep the data.** Press **Stop**. Open the file with **File → Open Log…** and make a copy. Chapters 15 and 16.

> **Peak Detection comes first.** Repeat it after every change of crystal, and do it before the first measurement ever. In this version nothing stops you from starting without it: the run ends at once with *The acquisition ended unexpectedly*.

### What success looks like

- The dot in the status bar is green and the message is `Monitoring!`.
- Every overtone has a value above the plots, and the curves grow from left to right.
- The name of the datalog is written above the button **Stop**.
- In the **Impedance** panel every overtone has one clean peak of G.

### Two things to know about Stop

> **Stop also switches the temperature control off** and takes the set point back to 25 °C. To go on at another temperature, press **ON** and **T SET** again.

Stop clears the plots. The datalog is complete and stays on the disk.

*Source reference [R8, R9]*

<a id="s5"></a>

## 5 Navigate the main window

![Main window during a multiscan run, with numbered parts](figures/main_window.png)

**Figure 5.** Main window during a multiscan run, air and then water: (1) Serial Connection; (2) Measurement Setup; (3) Temperature; (4) Plot Controls; (5) name of the datalog and Start / Stop; (6) Plots and System Log tabs; (7) amplitude of the sweeps; (8) temperature; (9) frequency; (10) Γ or D; (11) Impedance panel; (12) status bar. Simulated data. [R9]

| Part | What it is for |
|---|---|
| **1 Serial Connection** | choose the port, connect, disconnect. Chapter 3 |
| **2 Measurement Setup** | mode, overtones, measurement method, time elapsed. Chapter 10 |
| **3 Temperature** | temperature control. Chapter 7 |
| **4 Plot Controls** | AUTO, CLEAR, SET REF / UNSET REF, N-SCALE. Chapter 12 |
| **5 Start / Stop** | one button. The name of the file being written is above it |
| **6 Tabs** | the plots, or the list of the events of the session |
| **7–10 Plots** | sweeps, temperature, frequency, Γ or D. The newest values are above the curves. Chapter 13 |
| **11 Impedance** | G, B and admittance locus of the sweeps in progress. Chapter 13 |
| **12 Status bar** | state, message, temperature `T`, time between two samples `S`, progress |

Drag the bars between the panels to enlarge a plot or to close a panel.

### Read the status bar

<img src="figures/status_bar.png" alt="Five states of the status bar" width="420">

**Figure 6.** Status bar: (1) connected, nothing running; (2) Peak Detection in progress; (3) Peak Detection finished; (4) first sweeps of a run, the averages are filling; (5) the run is being plotted and saved. [R9]

| Dot | State |
|---|---|
| grey | disconnected |
| yellow | connected, nothing running |
| orange | processing, or a warning |
| green | measuring, or finished with success |
| red | error |

*Source reference [R9]*

<a id="s6"></a>

## 6 Use the menus

![Items of the menus File, View, View Theme, Tools and Help](figures/menus.png)

**Figure 7.** Menus, with no instrument connected. The two *Check* commands of Tools are active only when the instrument is connected and not measuring. [R9]

| Command | What it does |
|---|---|
| **File → Open Log…** | opens a saved datalog, also during a run. Ctrl+O, ⌘O on a Mac. Chapter 15 |
| **View → Sidebar, Status Bar** | shows or hides the two parts |
| **View → Δ Cursors (F / D)** | two cursors on the frequency plot and on the Γ / D plot. Chapter 12 |
| **View → Grid** | grid on all the plots |
| **View → Theme** | light or dark. The button at the top right of the window does the same |
| **Tools → Raw Data View** | amplitude and phase of the current sweeps. Chapter 14 |
| **Tools → Impedance Data View** | G and B of the current sweeps. Chapter 14 |
| **Tools → Peak Data View** | the last Peak Detection. Chapter 9 |
| **Tools → PID Control** | parameters of the temperature controller. Chapter 7 |
| **Tools → Impedance Fit (live)** | the fit and its quality. Chapter 14 |
| **Tools → Tec Current** | current of the Peltier element. Chapter 7 |
| **Tools → Check Firmware Version** | reads the firmware of the board. Chapter 18 |
| **Tools → Check Board Serial Number** | reads the number of the board. Chapter 18 |
| **Help** | web site, e-mail to the support, check for updates, version of the program |

The windows of **Tools** can stay open during a run.

*Source reference [R9]*

<a id="s7"></a>

## 7 Control the temperature

<img src="figures/temperature_card.png" alt="Temperature card with the control active and in range" width="290">

**Figure 8.** Temperature: (1) state of the controller; (2) ON / OFF and RESET; (3) T SET and its value; (4) temperature read. Simulated data. [R9]

### Set a temperature

1. Press **ON**. The value and **T SET** become available only now.
2. Choose the temperature, 5 to 45 °C in whole degrees.
3. Press **T SET**.
4. Wait for `Status in range` before you measure.

The commands work before and during a run; during a run they leave at the next sweep. You can also measure without temperature control: leave it off.

| The coloured band says | Meaning |
|---|---|
| `Temperature Control: Not active` | off |
| `Active getting setpoint` | on, the temperature is moving to the set point |
| `Status in range` | on, the set point is reached |
| `Error: … -- press RESET` | the controller has stopped |

### After an error

**ON** and **T SET** are locked until you clear the error.

1. If the heat sink is hot, wait until it cools down.
2. Press **RESET**. The control stays off; the set point and the PID parameters are kept.
3. Press **ON**.

The errors are listed in chapter 20.

### PID parameters

<img src="figures/pid_control.png" alt="PID Control window: preset, cycling time, P, I and D shares" width="300">

**Figure 9.** PID Control. [R9]

**Tools → PID Control** changes how the controller reaches the set point. Change the values only if the temperature oscillates or is too slow. A preset takes you back to known ones.

- **Preset**: *Default #0 (Factory)*, *Default #1* or *Custom*. A new installation starts from *Default #1*.
- **Set PID** saves the values, sends them and reads them back. They are kept at the next start and sent again at every **Connect**.
- **Read PID** shows what the controller holds, without saving it.

### Current of the Peltier element

<img src="figures/tec_current.png" alt="Current of the Peltier element against time" width="470">

**Figure 10.** Tec Current, during a run. Simulated data. [R9]

A current that stays at its limit usually means that the element cannot reach the set point: choose a temperature closer to that of the room.

*Source reference [R9, R10]*

<a id="s8"></a>

## 8 Run Peak Detection

Peak Detection looks for the resonances of the crystal over the whole range. The measurement starts from the frequencies it finds. Repeat it after every change of crystal, and when a run no longer finds the resonances.

### Procedure

1. Connect the instrument. Check that the crystal is mounted.
2. In *Measurement Setup* choose **Peak Detection**.
3. Press **Start**. **Stop** cancels the search.
4. Read the message at the end.
5. Look at the peaks with **Tools → Peak Data View**: chapter 9.

![Peak Detection in progress](figures/peak_detection_running.png)

**Figure 11.** Peak Detection in progress: the resonances are the spikes in the amplitude plot. Simulated data. [R8, R9]

The instrument sweeps from **1 to 51 MHz** in ten sections, with a step of 500 Hz. It recognises a 5 MHz or a 10 MHz crystal from the fundamental.

### Read the result

<img src="figures/peak_detection_result.png" alt="Result of Peak Detection: fundamental frequency, number of overtones and their frequencies" width="390">

**Figure 12.** Result of Peak Detection. Simulated data. [R8]

- **All the overtones found**: you can measure.
- **Some overtones discarded**: the message lists them. Their buttons are disabled, and in the datalog their values are `nan`. You can measure the others.
- **No fundamental**: there is nothing to measure. Check the crystal and the contacts, then repeat.

### What is saved

The frequencies found and the complete sweep go into the folder `software/openQCM`. The next Peak Detection overwrites them. Copy `PeakFrequencies.txt` and `Calibration_5MHz.txt`, or `Calibration_10MHz.txt`, if you want to keep them with the experiment.

*Source reference [R8]*

<a id="s9"></a>

## 9 Inspect the detected resonances

**Tools → Peak Data View** draws the last Peak Detection. It works also without the instrument.

![Peak Data View with numbered parts](figures/peak_data_view.png)

**Figure 13.** Peak Data View: (1) crystal, number of peaks and file; (2) raw sweep, baseline and sweep without the baseline; (3) peak found in the amplitude; (4) phase at the frequency of that peak; (5) maximum of the phase. Simulated data. [R8, R9]

### How a peak is accepted

The program removes the slow background of the sweep, looks for the fundamental, then looks for a peak near each odd multiple. An overtone is discarded in two cases:

- the maxima of amplitude and phase are more than **12.5 kHz** apart;
- the phase at its maximum is **10°** or less.

### Before using an overtone

- Its spike is alone and stands out from the background, in both plots.
- Its frequency is close to an odd multiple of the fundamental.
- During a run, its peak of G is clean: chapter 14.

A frequency on the screen is not a proof of a good resonance. If a peak is weak, or if there are several near it, clean the crystal, mount it again and repeat.

*Source reference [R8]*

<a id="s10"></a>

## 10 Choose mode and measurement method

![Measurement Setup in the three modes](figures/measurement_setup.png)

**Figure 14.** Measurement Setup in the three modes: (1) mode; (2) frequency, in Single only; (3) overtone buttons; (4) measurement method. Mode and method are locked during a run. [R9]

### Multiscan or Single

| | Multiscan Measurement | Single Measurement |
|---|---|---|
| Overtones | all those found, in turn | one |
| Time between two values | about 8 s with five overtones | about 2 s |
| Buttons **F1** … **F9** | show or hide the curves. Every overtone is measured and saved anyway | choose the overtone to measure |
| When the values start | N-SCALE is on, and the first values become the reference | absolute values |

### The three methods

| Method | How it finds the resonance | Use it for |
|---|---|---|
| **PS Lorentzian fit** (default) | fits a phase-shifted Lorentzian to the peak of G | normal work |
| **Max / half width of G** | maximum of G and its half width, without a fit | comparison with the fit |
| **Legacy (amplitude)** | maximum of the amplitude and its width 0.3 dB below | continuity with the original software of the NEXT |

On this instrument the peak of G is not symmetric: it is rotated by an angle that grows with the frequency. The default method includes this angle. Without it, the frequency would be wrong by a few hertz in air and by up to several hundred hertz in liquid.

If a fit is not good enough, the program uses the maximum of G for that sweep. The System Log says `WARNING: F<n>, Lorentzian fit rejected`.

> **Do not compare values from different methods.** With *Legacy* the second quantity is a width in Hz, not a dissipation in ppm. The method is written only in the name of the datalog: chapter 17.

*Source reference [R4, R5, R7]*

<a id="s11"></a>

## 11 Acquire a measurement

### Start a run

1. Check that Peak Detection was made with this crystal.
2. Choose mode and method: chapter 10.
3. Press **Start**. The status bar says `processing early data...`: the first 8 sweeps of each overtone fill the averages.
4. When the dot is green and the message is `Monitoring!`, the values are plotted and saved. In multiscan this takes about a minute.
5. Wait for a stable baseline, then begin your experiment.

### During the run

- Look at the peaks of G in the **Impedance** panel, not only at the curves against time.
- Write down the time of every change you make. The program does not record notes.
- You can change the plots, open the windows of **Tools** and open other datalogs. The measurement goes on.
- Do not unplug the instrument, and do not let the computer sleep.

### Averages and time response

Each value is the average of the last **8 sweeps**, with the lowest and the highest left out. A single bad sweep has almost no effect. The price is a slower response:

- a sudden change needs 8 sweeps to appear in full, about a minute in multiscan;
- neighbouring points share data, so they are not independent.

The sweep is 18 001 points wide, 1 Hz apart. Its centre follows the last average, so the resonance stays in the window while it drifts.

### Stop

Press **Stop**. The run ends, the datalog is complete, the plots are cleared.

> **The temperature control is now off** and the set point is 25 °C again: chapter 7.

If the program or the computer fails during a run, the datalog holds everything up to the last complete cycle.

*Source reference [R5, R7–R9, R11]*

<a id="s12"></a>

## 12 Set a reference and control the plots

**Nothing in this chapter changes the datalog**, which always holds the absolute values.

| Command | Effect |
|---|---|
| **SET REF** | the newest values become zero: the plots show the shifts from now on |
| **UNSET REF** | goes back to the absolute values |
| **N-SCALE** | divides frequency and Γ by the overtone order n, to compare the overtones. D is never divided. Blue when it is on, brown when it is off |
| **AUTO** | automatic scale again, after a zoom |
| **CLEAR** | empties the plots |

### Reference in multiscan

A multiscan run sets the reference and N-SCALE by itself at the first values. The System Log says `Reference set automatically on …`, one line per overtone. To take the shifts from another moment, for example from a stable baseline in liquid, press **UNSET REF** and then **SET REF**.

### Mouse and right click

<img src="figures/plot_context_menu.png" alt="Menu of the right button on a plot" width="190">

**Figure 15.** Menu of the right button on a plot. [R9]

- Drag to move the plot. The wheel changes the scale.
- **Mouse: select/zoom mode**: drag a rectangle to enlarge it. *Pan mode* goes back.
- **Export…** saves the plot as a picture or as data.

### Δ cursors

![Two cursors on the frequency plot with the time and frequency difference between them](figures/cursors.png)

**Figure 16.** Δ cursors on the frequency plot. The label at the top left gives the time and the change between the two lines. Simulated data. [R9]

Turn them on with the right button or with **View → Δ Cursors (F / D)**, then drag the two lines.

> **In multiscan the cursors read the fundamental only**, whatever curves are shown. For the other overtones use the two-window analysis of chapter 15.

*Source reference [R9]*

<a id="s13"></a>

## 13 Read the live plots

| Plot | What it shows | What to look for |
|---|---|---|
| **Amplitude** | magnitude of the sweeps in progress | the curves are present and smooth |
| **Temperature** | temperature of the controller against time | flat at the set point |
| **Frequency** | resonance frequency of every overtone against time | flat before the experiment |
| **Bandwidth Γ** or **Dissipation D** | second quantity; the list on the right chooses which one | flat before the experiment |
| **Conductance G** | peak of each overtone | one clean peak each |
| **Susceptance B** | the other part of the admittance | smooth, without jumps |
| **Admittance locus** | B against G | close to a circle |

In multiscan the horizontal axis of the sweeps is *Frequency, overtones at f/n*: every curve is moved near the fundamental, to see them together.

### What to expect from air to water

Theory predicts, for every overtone, a frequency that goes down and a Γ that goes up by the same number of hertz. For a 5 MHz crystal at 25 °C this is about 700 Hz on the fundamental, and it grows with the square root of n. This is the step in Figure 5, where N-SCALE divides the values by n.

### Use the Impedance panel as a check

- **The peak of G is distorted**: check the contacts, look for a bubble, inspect the crystal.
- **The locus is broken but G is a clean peak**: only B is affected. Frequency, Γ and D come from G.
- **The peak is wider than the window**: the crystal is too damped, or the overtone is too weak.

*Source reference [R4, R5, R9, R13]*

<a id="s14"></a>

## 14 Inspect a sweep and its fit

Three windows of the menu **Tools** show the current sweeps, one tab per overtone.

### Raw Data View

![Raw Data View with numbered parts](figures/raw_data_view.png)

**Figure 17.** Raw Data View: (1) overtones; (2) frequency of the maximum of the amplitude; (3) samples and filtered curve; (4) maximum of the amplitude; (5) phase. Simulated data. [R9]

This is what the detector sees, before any calculation of the conductance. The maximum of the amplitude is **not** the resonance frequency of the default method.

### Impedance Data View

![Impedance Data View with numbered parts](figures/impedance_data_view.png)

**Figure 18.** Impedance Data View: (1) overtones; (2) resonance frequency, Γ and D; (3) resonance on the peak of G; (4) band from −Γ to +Γ; (5) susceptance. Simulated data. [R9]

### Impedance Fit

![Impedance Fit window with numbered parts](figures/impedance_fit.png)

**Figure 19.** Impedance Fit (live): (1) freeze; (2) G and its fit; (3) distance between data and fit; (4) susceptance; (5) admittance locus; (6) one row per overtone. Simulated data. [R7, R9]

**freeze** stops the picture, not the measurement. The columns of the table are:

| Column | Meaning |
|---|---|
| `f_res`, `Γ`, `D` | values of the last sweep, not averaged |
| `φ` | rotation of the peak. Small when the peak is symmetric |
| `rms` | distance between data and fit, in % of the height of the peak. Above 5 % the fit is rejected |
| `source` | `fit`, or the maximum of G when the fit was rejected |

### Decide if an overtone is good

1. The peak of G is whole inside the window.
2. `source` is `fit` almost always.
3. `rms` is well below 5 % and does not grow during the run.

An overtone that fails these checks should not enter your analysis, even if its curve against time looks smooth.

*Source reference [R4, R5, R7]*

<a id="s15"></a>

## 15 Review a datalog

**File → Open Log…** opens a saved file, also during a run. You can open several windows to compare files.

![Datalog View with the two-window analysis and numbered parts](figures/datalog_view.png)

**Figure 20.** Datalog View: (1) absolute values at the reference; (2) buttons of the overtones; (3) opens the two-window analysis; (4) temperature; (5) red dashed line, the zero of the shifts; (6) initial window; (7) final window; (8) results. Simulated data. [R9]

### Read the shifts

The curves are shifts from the red dashed line. Drag the line to move the zero. The box *Reference* gives the absolute values there. The buttons **F1** … **F9** show or hide the overtones.

### Two-window analysis

1. Press **Two-window analysis**.
2. Drag the green band on the initial state, for example the baseline.
3. Drag the amber band on the final state.
4. Read the shifts, the means, the standard deviations and the noise of every overtone.

The noise is a *Hadamard deviation*, which ignores a constant drift, divided by the overtone order. **The shifts are not divided** by the overtone order.

*Source reference [R9, R11]*

<a id="s16"></a>

## 16 Locate and preserve your data

### Where the files are

Every run writes its datalog by itself in `software/logged_data`. There is no save command.

| File | Content |
|---|---|
| `<start>_multi.csv` | datalog of a multiscan run |
| `<start>_F<n>.csv` | datalog of a single run |
| the same with `_max` or `_legacy` before `.csv` | the same, with the other two methods |
| `openqcm-next.log` | events of the program. Send it with a request for help |

`<start>` is the date and the time of START, `<n>` is the overtone.

### Confirm that a run is being saved

The name of the file is above the button **Stop**. The file grows by one row per cycle.

### Working files are not an archive

The folder `software/openQCM` holds the settings and the last Peak Detection: `config.txt`, `PeakFrequencies.txt`, `PeakFrequenciesRT.txt`, `Calibration_5MHz.txt`, `Calibration_10MHz.txt`. The program overwrites them. Do not edit them by hand.

### After an important run

1. Press **Stop**.
2. Open the datalog with **File → Open Log…** and check that it is complete.
3. Copy it, with its original name, to a safe folder outside the program.
4. Add your notes and, if you need them, the files of Peak Detection.
5. Work on a copy, never on the original.

*Source reference [R6, R11]*

<a id="s17"></a>

## 17 Understand the datalog format

The file is plain text: values separated by commas, decimal point, one header line. There is one row per cycle in multiscan and one row per sweep in single.

| Column | Unit | Content |
|---|---|---|
| `Date`, `Time` | | local date and time of the row |
| `Relative_time` | s | time from the first averaged values, about a minute after START in multiscan |
| `Temperature` | °C | read by the controller |
| `Frequency_0` … `Frequency_4` | Hz | multiscan: overtones 1, 3, 5, 7, 9 |
| `Dissipation_0` … `Dissipation_4` | 10⁻⁶ | multiscan: the same overtones |
| `Resonance_Frequency`, `Dissipation` | Hz, 10⁻⁶ | single |

> **The number in the column is a position, not the overtone.** `Frequency_1` is the 3rd overtone.

### Rules for the analysis

- The values are absolute. SET REF, N-SCALE and the choice between Γ and D do not change the file.
- To obtain Γ in Hz: `Dissipation × 10⁻⁶ × Frequency / 2`.
- With *Legacy*, `Dissipation` is a width in MHz, not a ratio.
- `nan` is an overtone discarded by Peak Detection, or a value that could not be measured.
- With a 10 MHz crystal the rows are shorter than the header: only three overtones exist.

### The method is in the file name only

| Method | Multiscan | Single |
|---|---|---|
| PS Lorentzian fit | `<start>_multi.csv` | `<start>_F<n>.csv` |
| Max / half width of G | `<start>_multi_max.csv` | `<start>_F<n>_max.csv` |
| Legacy (amplitude) | `<start>_multi_legacy.csv` | `<start>_F<n>_legacy.csv` |

Do not remove the suffix when you rename a file. The files of the branch `main` have no suffix either, but they hold the amplitude method: write down the program that made them.

### Read a file with Python

```python
import pandas as pd

d = pd.read_csv("2026-12-22_16-25-41_multi.csv")
t = d["Relative_time"]                         # s
f3, D3 = d["Frequency_1"], d["Dissipation_1"]  # 3rd overtone: Hz, 1e-6
gamma3 = D3 * 1e-6 * f3 / 2                    # half bandwidth, Hz
```

The complete description, with the older formats, is in [R6].

*Source reference [R6, R11]*

<a id="s18"></a>

## 18 Maintain software and firmware

### Software

**Help → Check for Updates…** asks the web for the current version. **Help → About openQCM NEXT** shows the version you are using.

To update a copy made with git, from the `software` folder, first put aside the file of the settings:

```bash
git stash push openQCM/config.txt
git pull
git stash pop
```

### Firmware

The software expects firmware **0.1.5e** and checks it at every **Connect**. You can ask for it with **Tools → Check Firmware Version**, when connected and not measuring. If the version is another one, the program offers the update.

![Five steps: stop and save the data, check the version, accept, load the firmware, connect and verify](figures/firmware_workflow.png)

**Figure 21.** Firmware update. Brown: the step made with an external program. [R10]

1. Stop the run and copy your data.
2. Press **Connect**, or use **Tools → Check Firmware Version**.
3. Press **Yes** when the update is offered. The program disconnects and opens the loader with the right file: Teensy Loader on macOS, TyUploader on Windows.
4. Load the firmware with the loader and wait for the end. Do not unplug the instrument. The loaders have their own instructions: [R14, R15].
5. Go back to the program, press **Refresh** if the port has changed, then **Connect**. Check the version, run Peak Detection and make a short run.

> **Not tried yet.** The update from the program has not been tried with this version, neither on macOS nor on Windows. On Linux there is no loader in the package: follow [R10].

If the update fails, do not try other files: write to the support with the message of the loader.

### Serial number

**Tools → Check Board Serial Number** reads the number of the board: four digits, series and unit, for example `1920`. `S/N not programmed` means that it was never written; the instrument works anyway.

*Source reference [R1, R9, R10]*

<a id="s19"></a>

## 19 Troubleshoot start and connection

Look at the status bar first, then at the **System Log** tab.

### The program does not start

- Check that the environment is active: `conda activate openqcm-next`.
- Check that you are in the `software` folder.
- On a Mac with Apple silicon, check that the environment was created with `CONDA_SUBDIR=osx-64`.

### The instrument does not connect

| Message or symptom | Cause | What to do |
|---|---|---|
| `no serial port found`, or `No serial port selected!` | the instrument is not seen | check cable and power, then **Refresh** |
| `Port … is already in use by another openQCM instance!` | the program is open twice | close the other window |
| `Unable to open port …` | another program holds the port, or you have no permission | close serial monitors and loaders; on Linux see chapter 2 |
| *The board is still sending measurement data* | the instrument is finishing a sweep | wait a moment and try again |

### The connection stops during a run

| Message | Cause | What to do |
|---|---|---|
| *The connection to the board was lost during the acquisition* | cable unplugged, or board reset | plug it in and press **Connect**. The file is saved up to the last complete cycle |
| `Serial stall: … empty line sent` in the System Log | known behaviour of macOS 27 | nothing: a few per hour are expected and no data are lost |

*Source reference [R1, R9]*

<a id="s20"></a>

## 20 Troubleshoot measurements

### Peak Detection

| Message | Cause | What to do |
|---|---|---|
| `empty buffer - reconnect the device and retry` | no data from the board | disconnect, unplug, plug in, connect, repeat |
| `signal acquisition error - retry` | incomplete data | repeat |
| `peak not found - retry`, or *unable to identify fundamental peak* | no resonance: crystal missing, badly mounted or broken | check crystal and contacts, repeat |
| some overtones discarded | weak or distorted peaks | look at Peak Data View; clean the crystal and mount it again |

### Measurement

| Message or symptom | Cause | What to do |
|---|---|---|
| *The acquisition ended unexpectedly* right after START | most often, Peak Detection was never made | run Peak Detection, then START |
| the same message during a run | an error of the program | restart, and send `openqcm-next.log` to the support |
| *The selected overtone was discarded by the last Peak Detection* | that overtone has no valid peak | choose another one, or repeat Peak Detection |
| `Warning: bandwidth not measurable on F<n>` | the peak is wider than the sweep, or too weak | look at Impedance Data View; check for bubbles and contacts |
| `Warning: lower -3dB frequency not found`, or `upper` | the same, in single mode | the same |
| `Lorentzian fit rejected` now and then | a disturbed sweep | nothing: that sweep used the maximum of G |
| `Lorentzian fit rejected` all the time | distorted peak | look at Impedance Fit (live) |
| values that do not start | the averages are filling | wait about a minute in multiscan |
| frequency that drifts slowly | temperature or mounting not stable yet | wait for `Status in range` and for a flat baseline |

### Temperature

| Error | What to do |
|---|---|
| *Internal temperature too high* | let the heat sink cool down, then **RESET** and **ON** |
| *Thermal Latch-Up* | the Peltier element worked at its limit without reaching the set point. Let it cool down, **RESET**, **ON**, and choose a temperature closer to that of the room |
| *No Sensor detected*, *No TEC detected*, *TEC mispoled* | hardware fault: write to the support |
| *Cycling time too small*, *Value out of range* | load a preset in PID Control, then **RESET** |

### What to send to the support

Write to [info@openqcm.com](mailto:info@openqcm.com) with:

- the version of the program, from **Help → About openQCM NEXT**, and of the firmware;
- the operating system;
- the datalog and `openqcm-next.log`;
- what you did, and the exact text of the message.

*Source reference [R8–R11]*

<a id="s21"></a>

## 21 Record a reproducible experiment

The datalog holds the numbers, not the conditions. Keep this record with it. It is a suggestion for the laboratory, not a form of the program.

| Record | What to keep |
|---|---|
| Software | version, branch, operating system |
| Instrument | serial number, firmware version |
| Crystal | nominal frequency, batch, mounting, coating |
| Peak Detection | date, overtones found and discarded, copy of the files |
| Measurement | name of the datalog, mode, measurement method |
| Temperature | set point, PID parameters if changed |
| Events | time of every liquid, sample and rinse; warnings in the System Log |
| Analysis | reference interval, overtones left out and why, model used |

### Keep observation and interpretation apart

Write what the program recorded before you give it a cause. When you compare overtones, say if the shifts are divided by n. When you compare instruments, say how the dissipation is defined: here D = 2Γ / f.

### After a change

After a change of software, firmware or setup: connect, run Peak Detection, make a short run, look at the peaks of G and open the datalog again.

*Source reference [R4, R6]*

<a id="s22"></a>

## 22 Glossary

| Term | Meaning in this guide |
|---|---|
| Admittance locus | B drawn against G. A circle, for an ideal resonance |
| Baseline | the stable stretch before the experiment, from which the shifts are taken |
| Conductance G, susceptance B | the two parts of the electrical admittance of the crystal. G has a peak at the resonance |
| Cycle | one sweep of every overtone, in multiscan |
| Datalog | the CSV file of a run |
| Dissipation D | 2Γ / f, in 10⁻⁶ (ppm) |
| Fundamental, overtone | the lowest resonance of the crystal, and its odd multiples |
| Half bandwidth Γ | half of the width of the peak of G at half of its height, in Hz |
| Multiscan | mode that measures all the overtones in turn |
| n | overtone order: 1, 3, 5, 7, 9 |
| Peak Detection | search of the resonances from 1 to 51 MHz. It is not a metrological calibration |
| PID | the rule of the temperature controller: proportional, integral and derivative shares |
| PS Lorentzian | Lorentzian peak with a phase shift, the shape fitted by the default method |
| Reference | the values taken as zero in the plots. It does not change the datalog |
| Sweep | one scan of the frequencies around a resonance: 18 001 points, 1 Hz apart |
| TEC | thermoelectric cooler, the Peltier element that heats and cools the sensor |

*Source reference [R4–R6]*

<a id="s23"></a>

## 23 References and document control

The links to the repository point to the revision reviewed for this edition, commit `a7a2e4c` of 23 December 2026.

### Software and method

- **[R1]** [Project overview and installation notes](https://github.com/openQCM/openqcm-next/blob/a7a2e4c/README.md). README.md
- **[R2]** [Verification of version 1.0.0](https://github.com/openQCM/openqcm-next/blob/a7a2e4c/docs/VERIFICATION_1.0.0.md). What has been checked and what is still open
- **[R3]** [Environment of the software](https://github.com/openQCM/openqcm-next/blob/a7a2e4c/software/environment.yml) and [constants](https://github.com/openQCM/openqcm-next/blob/a7a2e4c/software/openQCM/core/constants.py)
- **[R4]** [Measurement method](https://github.com/openQCM/openqcm-next/blob/a7a2e4c/docs/impedance-analysis/METHOD.md). Circuit, equations and the three methods
- **[R5]** [Algorithm](https://github.com/openQCM/openqcm-next/blob/a7a2e4c/docs/impedance-analysis/ALGORITHM.md). From the detector voltages to frequency, Γ and D
- **[R6]** [Datalog format](https://github.com/openQCM/openqcm-next/blob/a7a2e4c/software/docs/DATA_FORMAT_datalog.md). Columns, special rows and older files
- **[R7]** [Analysis of the sweeps](https://github.com/openQCM/openqcm-next/blob/a7a2e4c/software/openQCM/processors/impedanceChain.py)
- **[R8]** [Peak Detection](https://github.com/openQCM/openqcm-next/blob/a7a2e4c/software/openQCM/processors/Calibration.py)
- **[R9]** [Main window](https://github.com/openQCM/openqcm-next/blob/a7a2e4c/software/openQCM/ui/mainWindow.py) and [the other windows](https://github.com/openQCM/openqcm-next/tree/a7a2e4c/software/openQCM/ui)
- **[R10]** [Firmware: versions and installation](https://github.com/openQCM/openqcm-next/blob/a7a2e4c/firmware/README.md)
- **[R11]** [Average of the sweeps](https://github.com/openQCM/openqcm-next/blob/a7a2e4c/software/openQCM/core/averaging.py) and [datalog writing](https://github.com/openQCM/openqcm-next/blob/a7a2e4c/software/openQCM/core/worker.py)
- **[R12]** [Scripts of the figures](https://github.com/openQCM/openqcm-next/tree/impedance-analysis/docs/guide/figures). Screenshots from simulated data, and schematics

### Literature and external tools

- **[R13]** K. K. Kanazawa, J. G. Gordon, *Frequency of a quartz microbalance in contact with liquid*, Anal. Chem. 57 (1985) 1770–1771, [doi 10.1021/ac00285a062](https://doi.org/10.1021/ac00285a062). For the shape of the peak: D. Johannsmann, A. Langhoff, C. Leppin, *Studying Soft Interfaces with Shear Waves*, Sensors 21 (2021) 3490, [doi 10.3390/s21103490](https://doi.org/10.3390/s21103490)
- **[R14]** [Teensy Loader for macOS](https://www.pjrc.com/teensy/loader_mac.html), PJRC
- **[R15]** [TyTools and TyUploader](https://koromix.dev/tytools), Koromix

### Document revision

| Edition | Date | Description |
|---|---|---|
| 1.0 | 23 December 2026 | First edition, for version 1.0.0-rc.1 with firmware 0.1.5e |

### Support and citation

For questions about the software: [info@openqcm.com](mailto:info@openqcm.com) or the [issue tracker](https://github.com/openQCM/openqcm-next/issues) of the project. To cite the software use [CITATION.cff](https://github.com/openQCM/openqcm-next/blob/a7a2e4c/CITATION.cff) and add the version you used. The software is published by openQCM / Novaetech S.r.l. under the licence GPL-3.0-or-later.
