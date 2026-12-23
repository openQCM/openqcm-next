# Documentation

| You want to | Read |
|---|---|
| install and start the software | [`README.md`](../README.md), sections "Installation" and "Quick Start" |
| understand the code | [`README.md`](../README.md), section "Architecture" |
| flash or change the firmware | [`firmware/README.md`](../firmware/README.md) |
| understand the measurement | [`impedance-analysis/ALGORITHM.md`](impedance-analysis/ALGORITHM.md) |
| study the data and the manuscript | [`research/README.md`](../research/README.md) |
| cite the project | [`CITATION.cff`](../CITATION.cff) |

## Measurement method

| Document | Content |
|---|---|
| [`ALGORITHM.md`](impedance-analysis/ALGORITHM.md) | **the reference**: from the two detector voltages to frequency, half-bandwidth and dissipation, with constants, units and a worked example |
| [`reference-sweep/`](impedance-analysis/reference-sweep/README.md) | the sweep of the worked example: an implementation can be checked against it |
| [`datalog-quantities-2026-09-10.md`](impedance-analysis/datalog-quantities-2026-09-10.md) | what the datalogs of the impedance method and of the amplitude method record |
| [`conductance-calculation.md`](impedance-analysis/conductance-calculation.md), [`openQCM_Next_G_Impedance_Analysis.md`](impedance-analysis/openQCM_Next_G_Impedance_Analysis.md), [`sources/`](impedance-analysis/sources/) | earlier descriptions, superseded by `ALGORITHM.md` |

## Data formats

- [Raw sweep files](../software/docs/DATA_FORMAT_sweep_data.md): columns, units, conversions, known effects of old firmware.
- Datalogs: file names in [`README.md`](../README.md), section "Measurement method".

## Hardware

- [`schematic/`](schematic/README.md): schematic, as-built version, KiCad project and netlist.
- [`datasheet/`](datasheet/): AD8302 detector, AD9851 synthesiser, AD5251/5252 potentiometer, MTD415T temperature controller,
  Teensy 4.0 pin card.

## Figures

[`figures/`](figures/) holds the architecture diagrams of the README; those of the method are in
[`impedance-analysis/figures/`](impedance-analysis/figures/).

## Internal notes

Written for the people who develop the project. Not needed to use the software or to study the method; some are in Italian.

- [`HANDOFF.md`](../HANDOFF.md): state of the work, conventions, how the two branches exchange changes.
- [`VERIFICATION_1.0.0.md`](VERIFICATION_1.0.0.md): what is checked and what is open before version 1.0.0.
- [`SESSION_PROMPT.md`](SESSION_PROMPT.md) and the `SESSION_PROMPT_*` and `PLAN_*` files in `impedance-analysis/`: working notes.
