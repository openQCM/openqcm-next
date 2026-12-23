# Documentation

| You want to | Read |
|---|---|
| install and start the software | [`README.md`](../README.md), sections "Install" and "Use" |
| use the software, step by step | the software manual, in [markdown](guide/manual.md) or [PDF](guide/openQCM_NEXT_Software_Manual_v1.0.0-rc.1.pdf), both made from [`guide/manual.html`](guide/manual.html) by [`guide/build_manual.py`](guide/build_manual.py) |
| understand or change the code | [`guide/development.md`](guide/development.md) |
| flash or change the firmware | [`firmware/README.md`](../firmware/README.md) |
| understand the measurement | [`impedance-analysis/METHOD.md`](impedance-analysis/METHOD.md), then [`ALGORITHM.md`](impedance-analysis/ALGORITHM.md) |
| study the data and the manuscript | [`research/README.md`](../research/README.md) |
| cite the project | [`CITATION.cff`](../CITATION.cff) |

## Measurement method

| Document | Content |
|---|---|
| [`METHOD.md`](impedance-analysis/METHOD.md) | **the summary**: the circuit, the equations, the three methods and their datalogs |
| [`ALGORITHM.md`](impedance-analysis/ALGORITHM.md) | **the reference**: from the two detector voltages to frequency, half-bandwidth and dissipation, with constants, units and a worked example |
| [`reference-sweep/`](impedance-analysis/reference-sweep/README.md) | the sweep of the worked example: an implementation can be checked against it |
| [`datalog-quantities-2026-09-10.md`](impedance-analysis/datalog-quantities-2026-09-10.md) | the amplitude method and the maximum of G compared on one sweep in air, 2026-09-10 |
| [`qcm_overtone_normalization_note.md`](impedance-analysis/qcm_overtone_normalization_note.md) | which quantities are divided by the overtone order, and why |
| [`literature/johannsmann2021/`](impedance-analysis/literature/johannsmann2021/johannsmann2021_section2.md) | the section of a published article (Johannsmann, Langhoff and Leppin, 2021) that defines Γ and D |

Earlier descriptions of the method are in [`archive/method/`](../archive/README.md).

## Data formats

- [Raw sweep files](../software/docs/DATA_FORMAT_sweep_data.md): columns, units, conversions, known effects of old firmware.
- [Datalogs](../software/docs/DATA_FORMAT_datalog.md): file names, columns, units, how to read them, what older files hold.

## Hardware

- [`schematic/`](schematic/README.md): schematic of the board as built, KiCad project and netlist.
- [`datasheet/`](datasheet/): AD8302 detector, AD9851 synthesiser, AD5251/5252 potentiometer, MTD415T temperature controller,
  Teensy 4.0 pin card.

## Figures

[`figures/`](figures/) holds the architecture diagrams of the README and of the developer guide; those of the method are in
[`impedance-analysis/figures/`](impedance-analysis/figures/). The figures of the software manual are in [`guide/figures/`](guide/figures/), with the script that
makes them from simulated data.

## Internal notes

Written for the people who develop the project. Not needed to use the software or to study the method.

- [`HANDOFF.md`](../HANDOFF.md): state of the work, conventions, how the two branches exchange changes.
- [`VERIFICATION_1.0.0.md`](VERIFICATION_1.0.0.md): what is checked and what is open before version 1.0.0.
- [`internal/PLAN_signal_chain_noise.md`](internal/PLAN_signal_chain_noise.md): plan of an analysis of the noise, from the ADC to the
  logged values. Open.
- [`archive/`](../archive/README.md): superseded firmware, documents and prototypes.
