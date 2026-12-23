# Air, water and isopropanol on board 1920, 2026-09-11

**Question.** How well do the frequency and the half bandwidth of the conductance follow the Kanazawa–Gordon relation in a liquid, and which
estimator reads them best?

**Answer.** On overtones 3–9 the maximum of G overshoots the frequency shift by 19–30 %, while its half width is within −7…+6 % of the
theory. The phase-shifted Lorentzian brings the frequency to −1…+8 % and keeps the width within −4…+9 %. It is the default method of the software since
then.

**Status.** Valid. One page is superseded, see [Pages](#pages).
**In the manuscript.** Dataset DS-2, first instrument.

## Conditions

| | |
|---|---|
| Date | 2026-09-11, run `2026-09-11_12-14-42`, 12:15–13:30 |
| Instrument | openQCM NEXT, board 1920, DDS clock 125 MHz |
| Crystal | 5 MHz, the same of 2026-09-10 |
| Firmware | `0.1.5c` or earlier: it carries the two small known effects described in [`firmware/README.md`](../../firmware/README.md) |
| Software | branch `impedance-analysis`, *Multiscan*, overtones 1, 3, 5, 7, 9; the datalog holds the maximum of G |
| Media | air → water → isopropanol, poured in sequence, one acquisition |
| Temperature | control at 25 °C, logged 24.93–25.00 °C. Temperature of the liquids: not measured |
| Raw sweeps | three per medium, on the plateau: 45 sweeps of 18 001 points, 1 Hz apart |

## Files

| File | Content |
|---|---|
| `data/2026-09-11_12-14-42_multi.csv` | datalog, 486 rows: f = maximum of G [Hz], D = 2Γ/f [10⁻⁶]. [Format](../../software/docs/DATA_FORMAT_datalog.md) |
| `data/2026-09-11_12-14-42_multi_amplitude.csv` | same instants, amplitude method: f [Hz], full width at −0.3 dB [MHz] under the name `Dissipation` |
| `data/sweep_dumps_2026-09-11.npz` | the 45 raw sweeps, detector voltages. [Format](../../software/docs/DATA_FORMAT_sweep_data.md); `scripts/load_dumps.py` unpacks them |
| `figures/` | figures and tables made by the scripts, one folder per page |
| `scripts/` | analysis; `psl_lib.py` and `offline_fits_lib.py` are the shared parts. Two tests of the software read `psl_lib.py` and the sweeps |

## Results

Shifts from air, overtones 3–9, measured over Kanazawa–Gordon at 25 °C, mean of three sweeps:

| Liquid | Estimator | Frequency | Half bandwidth |
|---|---|---|---|
| water | maximum and half width of G | 1.19 – 1.30 | 0.93 – 1.06 |
| water | **phase-shifted Lorentzian** | **0.99 – 1.08** | **0.96 – 1.09** |
| isopropanol | maximum and half width of G | 1.22 – 1.27 | 0.93 – 1.02 |
| isopropanol | **phase-shifted Lorentzian** | **0.99 – 1.08** | **1.01 – 1.05** |

## Limits

- The bandwidth of the fundamental is 29–37 % above the theory with every estimator: it belongs to the crystal or its mounting.
- One board, one crystal, three sweeps per medium. It is a consistency check with a theory, not a comparison with a reference analyser.
- The 3rd overtone in water sits on the threshold of the fold decision and alternates between two values.
- 95 of the 486 rows of the datalog repeat the values of the previous one, a defect of the software of that day: the standard deviations that include them are too small.

## Pages

| Page | Content |
|---|---|
| [`synthesis-two-lorentzians.md`](synthesis-two-lorentzians.md) | **start here**: the two Lorentzians compared, with the figures |
| [`datalog-as-acquired.md`](datalog-as-acquired.md) | the datalog as it is, plateau by plateau, without conclusions |
| [`raw-sweeps.md`](raw-sweeps.md) | the two detector voltages as recorded |
| [`phase-shifted-lorentzian.md`](phase-shifted-lorentzian.md) | the model and its fits on every sweep |
| [`psl-validation.md`](psl-validation.md) | what the result depends on: smoothing, phase offset, model, synthetic sweeps |
| [`fold-hypothesis.md`](fold-hypothesis.md) | three rules to unfold the phase |
| [`handoff-tables.md`](handoff-tables.md) | seven tables of diagnostics: offset, saturation, dynamic range, baseline, phase of the board |
| [`fs-estimators-liquid.md`](fs-estimators-liquid.md) | **superseded** by `phase-shifted-lorentzian.md`: four estimators, none of which solved the excess |

## Reproduce

Environment: [`research/README.md`](../README.md#environment). From `software/`:

```bash
R=../research/air-ipa-water-1920-2026-09-11
PYTHONPATH=. python $R/scripts/synthesis_figures.py $R/data/sweep_dumps_2026-09-11.npz /tmp/synthesis
python $R/scripts/datalog_analysis.py $R/data /tmp/datalog
```

The other scripts give their command at the top. Those that ask for a `<data_root>` want the sweeps unpacked:
`python $R/scripts/load_dumps.py unpack $R/data/sweep_dumps_2026-09-11.npz /tmp/dumps`.
