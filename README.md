# openQCM NEXT

**Open-source software, firmware and data of the openQCM NEXT, a quartz crystal microbalance with dissipation monitoring (QCM-D).**

[![License: GPL v3](https://img.shields.io/badge/License-GPLv3-blue.svg)](https://www.gnu.org/licenses/gpl-3.0)
[![Python 3.9](https://img.shields.io/badge/Python-3.9-blue.svg)](https://www.python.org/)
[![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey.svg)]()

A quartz crystal microbalance follows what happens on the surface of a vibrating quartz crystal: a deposited mass lowers its resonance
frequency, a liquid or a soft layer also damps it. The openQCM NEXT measures both, frequency and dissipation, on the fundamental and on the
overtones 3, 5, 7 and 9, in real time and with the temperature of the sensor under control.

This branch, `impedance-analysis`, obtains them from the **electrical admittance of the crystal**, reconstructed from the two voltages of
a low-cost gain and phase detector.

<p align="center">
  <img src="docs/impedance-analysis/figures/method/conductance_measured_sweep.svg"
       alt="Measured conductance G(f) of the 5th overtone in air: the resonance frequency at the maximum of G and the full width 2Γ at half height; beside it the admittance locus B versus G, close to a circle"
       width="900">
</p>
<p align="center"><sub>Conductance of the 5th overtone in air and its admittance locus, from one sweep of the instrument.</sub></p>

## Start here

| You want to | Go to |
|---|---|
| **use the instrument** | [Install](#install), [Use](#use), [Output data](#output-data) |
| **understand or change the software** | [developer guide](docs/guide/development.md) |
| **flash or change the firmware** | [`firmware/README.md`](firmware/README.md) |
| **understand the measurement** | [measurement method](docs/impedance-analysis/METHOD.md), then the [algorithm reference](docs/impedance-analysis/ALGORITHM.md) |
| **study the data or reproduce the results** | [`research/README.md`](research/README.md) and the [manuscript](research/paper/README.md) |
| **cite this work** | [How to cite](#how-to-cite) |

All the documents: [`docs/README.md`](docs/README.md).

## Status

Version `1.0.0-rc.1`, a release candidate, with firmware `0.1.5e`. What is verified and what is open is in
[`docs/VERIFICATION_1.0.0.md`](docs/VERIFICATION_1.0.0.md). As of 23 December 2026:

- the software has been run on macOS; this version has not been tried on Windows or Linux yet;
- the default method has been tested in liquid offline, on recorded sweeps. A run in liquid with this version and firmware `0.1.5e` is
  still to be done.

| Branch | Content |
|---|---|
| `impedance-analysis` (this one) | frequency and dissipation from the conductance of the crystal; paper and research data |
| [`main`](https://github.com/openQCM/openqcm-next/tree/main) | frequency and dissipation from the amplitude of the sweep only |

The two branches write different quantities in the *Dissipation* column: do not compare their datalogs. The method of `main` is available here as
*Legacy (amplitude)*.

## Install

You need an openQCM NEXT on a USB port and [conda](https://docs.conda.io/). The versions are pinned because the interface needs PyQt 5.9.2.

```bash
git clone -b impedance-analysis https://github.com/openQCM/openqcm-next.git
cd openqcm-next/software
conda env create -f environment.yml
conda activate openqcm-next
python run.py
```

- **Apple silicon.** PyQt 5.9.2 has no arm64 build. Use the Intel packages, which run under Rosetta 2:
  `CONDA_SUBDIR=osx-64 conda env create -f environment.yml`.
- **pip.** `pip install -r requirements.txt` with Python 3.9; on recent systems pip may not find PyQt5 5.9.2.
- **Linux.** Give your user access to the serial port, then log out and in again: `sudo usermod -a -G dialout,uucp $USER`.
- **macOS 27.** The USB driver of the system sometimes holds back a sweep, about once every 600. The software releases it and writes
  `Serial stall: ... empty line sent` in the System Log. A few per hour are expected, and no data are lost.

Start the program from the `software/` folder: it reads and writes its files relative to it. It rewrites `openQCM/config.txt`, which is versioned; before a
`git pull`, put it aside with `git stash push openQCM/config.txt`, then `git stash pop`.

## Use

1. **Connect.** *Refresh* lists the serial ports, *Connect* opens the selected one. If the firmware is not the expected one, the software
   offers the update.
2. **Temperature.** Enter **T SET** and switch the control **ON**.
3. **Peak Detection.** Run it with the crystal mounted, and again after every change of crystal. It finds the resonances and recognises a 5 or
   10 MHz crystal. ⚠️ Do it before the first measurement: without it, START ends with an error.
4. **Measurement Setup.** Choose *Multiscan Measurement* (all the overtones in turn, about 8 s per cycle) or *Single Measurement* (one overtone, about
   2 s per sweep), and the **measurement method**. The default, *PS Lorentzian fit*, is the one of the manuscript.
5. **START.** The first 8 sweeps of each overtone fill the averaging buffer; the values start after them. **STOP** ends the run and
   switches the temperature control off.

<p align="center">
  <img src="docs/figures/screenshot_multiscan.png"
       alt="Main window during a multiscan run going from air to water: controls on the left; amplitude sweeps, temperature, frequency shifts and half bandwidth shifts of the five overtones in the middle, stepping when water replaces air; conductance, susceptance and admittance locus of the sweeps in water on the right"
       width="900">
</p>
<p align="center"><sub>Five overtones of a 5 MHz sensor, 20 min around the change from air to water, TEC at 25 °C: run of 2026-09-11 on board 1920,
replayed in the window. Shifts from air divided by n; method: maximum and half width of G, the one recorded that day, not the default.
Made with <a href="docs/figures/make_gui_screenshot.py"><code>make_gui_screenshot.py</code></a>.</sub></p>

The plots show frequency and dissipation of every overtone, the conductance and susceptance of the current sweeps and the temperature.
**SET REF** shows the shifts from the current values, **N-SCALE** divides them by the overtone order; a multiscan run turns both on by itself
after the first values. The dissipation panel shows either D or the half bandwidth Γ. These choices change the plots only, never the datalog.

*Tools* has the views of the raw sweep, of the admittance and of the live fit, the Peak Detection survey, the PID parameters and the current of the
temperature controller. *File → Open Log…* reads a saved datalog.

## Output data

Datalogs are CSV files in `software/logged_data/`, one per run, named by the start time and by the method:

| Method | How F and D are measured | Multiscan | Single |
|---|---|---|---|
| **PS Lorentzian fit** (default) | fit of a phase-shifted Lorentzian to the conductance | `<time>_multi.csv` | `<time>_F<n>.csv` |
| **Max / half width of G** | maximum and half width of the conductance | `<time>_multi_max.csv` | `<time>_F<n>_max.csv` |
| **Legacy (amplitude)** | maximum of the amplitude and its width at −0.3 dB | `<time>_multi_legacy.csv` | `<time>_F<n>_legacy.csv` |

`<n>` is the overtone: 1, 3, 5, 7 or 9. The columns are:

| Column | Unit | Content |
|---|---|---|
| `Date`, `Time` | local time | instant of the row |
| `Relative_time` | s | time from the first averaged values, about a minute after START |
| `Temperature` | °C | temperature read by the controller |
| `Frequency_0` … `Frequency_4`, or `Resonance_Frequency` | Hz | resonance frequency of the overtones 1, 3, 5, 7, 9 |
| `Dissipation_0` … `Dissipation_4`, or `Dissipation` | 10⁻⁶ | dissipation: D = 2Γ/f, or width / f with the *Legacy* method |

Every value is a trimmed mean of the last 8 sweeps. An overtone that Peak Detection discarded is `nan`; an overtone that was
never measured, as with a 10 MHz crystal, can be missing from the row, which is then shorter than the header. The three methods are not comparable with each other. ⚠️ Files written before 22 December 2026 have
other names, and older ones other units.

Full description, with an example in Python: [datalogs](software/docs/DATA_FORMAT_datalog.md), [raw sweeps](software/docs/DATA_FORMAT_sweep_data.md).

## How it works

The crystal is the upper arm of a voltage divider. A synthesiser drives it at 18 001 frequencies, 1 Hz apart, around each resonance, and an AD8302
detector returns the ratio of two voltages, in decibels, and the absolute value of their phase difference. The software then:

1. inverts the divider exactly, and obtains the conductance G and the susceptance B of the crystal at every frequency;
2. fits the conductance peak with a phase-shifted Lorentzian, which gives the resonance frequency f and the half bandwidth Γ;
3. computes the dissipation D = 2Γ/f, averages over 8 sweeps and writes the row.

On overtones 3–9 of two instruments, the shifts measured in water are within −1…+13 % (frequency) and −4…+9 % (bandwidth) of the Kanazawa–Gordon
relation. Equations and figures: [measurement method](docs/impedance-analysis/METHOD.md).

The acquisition runs in its own process, so the interface never delays a sweep:

<p align="center">
  <img src="docs/figures/software_blocks.svg"
       alt="The two processes of the software: the acquisition turns each sweep from the instrument into G, B, frequency, half bandwidth and dissipation and puts one message per overtone on a queue; the interface drains the queues into the plots and the datalog every 50 ms"
       width="820">
</p>

## Limits

- The absolute frequency follows the 125 MHz clock of the synthesiser, which is not calibrated. Differences within a run are not affected.
- The comparison with theory is a consistency check: no reference impedance analyser was used, and the temperature of the liquids was not measured.
- The motional resistance of the crystal is not a validated output.
- Crystals: 5 MHz (overtones 1, 3, 5, 7, 9) and 10 MHz (1, 3, 5) only.
- Data acquired with firmware up to `0.1.5d` carry small known effects: [`firmware/README.md`](firmware/README.md).

## Repository map

| Folder | Content |
|---|---|
| [`software/`](software/) | Python application, tests, format of the raw data |
| [`firmware/`](firmware/README.md) | Teensy 4.0 sketches |
| [`docs/`](docs/README.md) | method, developer guide, schematic, data sheets |
| [`research/`](research/README.md) | measurements, analyses and manuscript |
| [`archive/`](archive/README.md) | superseded material, kept for the history |
| [`CHANGELOG.md`](CHANGELOG.md), [`HANDOFF.md`](HANDOFF.md) | history of the versions, notes of the developers |

## Research and paper

The manuscript *QCM impedance analysis with a DDS and a gain–phase detector: admittance reconstruction, overtone frequency and dissipation tested
in Newtonian liquids* is a draft, not published yet: [PDF](research/paper/arxiv/main.pdf), [Supporting Information](research/paper/arxiv/si.pdf). The raw
sweeps in air, water, isopropanol and glucose solutions and the analysis code are in this repository, and one command regenerates the results:
[`research/paper/README.md`](research/paper/README.md).

## How to cite

Use [`CITATION.cff`](CITATION.cff), or the button *Cite this repository* on GitHub. There is no DOI yet: give also the commit or the version you used.

## Licences and contact

- Software, firmware and analysis scripts: [GNU GPL v3.0](LICENSE) or later.
- Measured data and documentation: [CC BY 4.0](LICENSES/CC-BY-4.0.txt).
- Electronic schematic: [CC BY-SA 4.0](LICENSES/CC-BY-SA-4.0.txt).

Details and third-party material: [`LICENSING.md`](LICENSING.md).

Developed by the [openQCM](https://openqcm.com/) team at Novaetech S.r.l. Contact: [info@openqcm.com](mailto:info@openqcm.com). Documentation and
repository history prepared with the help of [Claude Code](https://claude.com/claude-code).
