# Research

Measurements and analyses behind the impedance method of the openQCM NEXT, and the manuscript that uses them.

**To study the method**, start from the [algorithm](../docs/impedance-analysis/ALGORITHM.md), then read the
[manuscript](paper/arxiv/main.pdf) and its [Supporting Information](paper/arxiv/si.pdf).
**To reproduce the results**, go to [`paper/`](paper/README.md): one command regenerates the results, the
numerical tables and every figure except Fig. 1, which is drawn by hand, from the raw data.

## Studies

| Study | Question | Status | In the manuscript |
|---|---|---|---|
| [`air-ipa-water-1920-2026-09-11/`](air-ipa-water-1920-2026-09-11/README.md) | how well frequency and half-bandwidth of G follow Kanazawa–Gordon in water and isopropanol, and which estimator reads them best | **valid**. Its page `fs-estimators-liquid.md` is superseded by `phase-shifted-lorentzian.md` | dataset DS-2, first instrument |
| [`glucose-2024-05-29/`](glucose-2024-05-29/README.md) | the same on a second instrument, in water and glucose solutions | **valid**. Board and crystal not recorded | dataset DS-3, second instrument |
| [`air-ipa-water-1920-2026-09-10/`](air-ipa-water-1920-2026-09-10/README.md) | first liquid run: impedance method against the amplitude method of `main` | **valid** for the two datalogs. Its raw sweeps are lost: the addendum on the estimators in air cannot be recomputed | read by the pipeline as a repetition of DS-2 |
| [`osl-125MHz-2026-09-03/`](osl-125MHz-2026-09-03/README.md) | what the front end reads on open, short and 50 Ω | **valid as a characterisation**, not a calibration | phase delay of the board, SI S6 |
| [`board-125MHz-air-2026-09-03/`](board-125MHz-air-2026-09-03/README.md) | when the phase reading is folded at resonance | **valid** | rotation angle in air, SI Table S10 |
| [`admittance-circle-fit/`](admittance-circle-fit/admittance-circle-fit.md) | why two circle fits of the same locus differ | **superseded**: the software draws the circle in another way since 2026-12-22. Its sweep is not in the repository | not used |
| [`peak-detection/`](peak-detection/) | prototypes of the Peak Detection | **superseded** by `software/openQCM/processors/Calibration.py`. The input files are not in the repository | not used |

*Valid*: acquired within the hardware specification, with the raw data in the repository unless the row says otherwise.

The folder names give the media and the date. In the run of 2026-09-11 the order was air, water, isopropanol.

## Conditions common to the five valid studies

- **Instrument.** openQCM NEXT, DDS clock 125 MHz, 5 MHz crystals.
- **Board and crystal.** The measurements of 2026-09-03, 2026-09-10 and 2026-09-11 are of board 1920. Those of
  2026-09-10 and 2026-09-11 are of the same crystal. Whether the crystal of 2026-09-03 was that one is **not known**: it
  was either another crystal or the same one regenerated (Marco, 2026-12-23). Its fundamental in air was 4.9989 MHz, against
  5.0046 MHz on the later days.
- **Firmware.** All were acquired with `0.1.5c` or earlier and carry two small known effects, described in
  [`firmware/README.md`](../firmware/README.md).
- **Liquid temperature.** Never measured. The logged temperature is the one of the temperature control.

## Data formats

| Files | Content | Description |
|---|---|---|
| `g<n>.txt`, and `g<n>` inside the `.npz` | raw sweep of overtone *n*: frequency [Hz], V_MAG [V], V_PHS [V] | [sweep format](../software/docs/DATA_FORMAT_sweep_data.md) |
| `<n>.txt`, and `<n>` inside the `.npz` | raw sweep in the units of the detector, attenuator not removed | same document |
| `cal_*.txt` | raw survey sweep, 1–51 MHz | [README of the study](osl-125MHz-2026-09-03/README.md) |
| `*_multi.csv` | datalog of 2026-09-10 and 2026-09-11: frequency of the maximum of G [Hz], D = 2Γ/f [10⁻⁶] | [what the datalogs record](../docs/impedance-analysis/datalog-quantities-2026-09-10.md) |
| `*_multi_amplitude.csv` | same instants, amplitude method: frequency [Hz], full width at −0.3 dB [MHz], under the name `Dissipation` | same document |
| `*_multi_2_extract.csv` | part of the datalog of 2024-05-29, amplitude method, same quantities | [README of the study](glucose-2024-05-29/README.md) |

`Frequency_0` … `Frequency_4` are the overtones 1, 3, 5, 7, 9. The files in `data/` and the `.txt` sweeps are raw and are never
edited; tables, figures and `results/` are computed from them.

## Environment

The conda environment of the software ([`environment.yml`](../software/environment.yml)) plus `pandas` 1.4.2. The scripts of
2026-09-11 run from `software/` with `PYTHONPATH=.`; each script gives its own command at the top.

## Cite and reuse

How to cite: [`CITATION.cff`](../CITATION.cff). Data and texts are CC BY 4.0, scripts GPL-3.0-or-later:
[`LICENSING.md`](../LICENSING.md).

[`files_johannsmann_sensors-21-03490/`](files_johannsmann_sensors-21-03490/johannsmann2021_section2.md) is a section of a
published article (Johannsmann, Langhoff and Leppin, 2021), and
[`qcm_overtone_normalization_note.md`](qcm_overtone_normalization_note.md) is a note on dividing by the overtone order.
