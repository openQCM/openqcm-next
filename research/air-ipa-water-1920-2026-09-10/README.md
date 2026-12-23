# Air, isopropanol and water on board 1920, 2026-09-10

**Question.** On the same sweeps in liquid, how do the impedance method and the amplitude method of `main` compare with Kanazawa–Gordon?

**Answer.** The width of the conductance agrees with the theory within ±8 % on overtones 3–9. The maximum of G overshoots the frequency shift by
22–31 %, the maximum of the amplitude by 51–103 %. The excess on G is what the study of [2026-09-11](../air-ipa-water-1920-2026-09-11/README.md)
explained the day after.

**Status.** Valid for the two datalogs. The raw sweeps are lost: the addendum on the estimators in air cannot be recomputed, and one of its
conclusions is corrected in the page itself.
**In the manuscript.** Read by the pipeline as a repetition of DS-2.

## Conditions

| | |
|---|---|
| Date | 2026-09-10, run `2026-09-10_17-10-06`, 23 minutes |
| Instrument | openQCM NEXT, board 1920, DDS clock 125 MHz |
| Crystal | 5 MHz, the same of 2026-09-11 |
| Firmware | `0.1.5c` or earlier: it carries the two small known effects described in [`firmware/README.md`](../../firmware/README.md) |
| Software | branch `impedance-analysis`, *Multiscan*, overtones 1, 3, 5, 7, 9; the datalog holds the maximum of G |
| Media | air (20–716 s) → isopropanol (796–1070 s) → water (1237–1406 s), poured in sequence |
| Temperature | control at 25 °C, restarted from 33 °C shortly before. Temperature of the liquids: not measured |
| Raw sweeps | none |

## Files

| File | Content |
|---|---|
| `data/2026-09-10_17-10-06_multi.csv` | datalog, 175 rows: f = maximum of G [Hz], D = 2Γ/f [10⁻⁶]. [Format](../../software/docs/DATA_FORMAT_datalog.md) |
| `data/2026-09-10_17-10-06_multi_amplitude.csv` | same instants, amplitude method: f [Hz], full width at −0.3 dB [MHz] under the name `Dissipation` |
| `Test_Report_NEXT_ID-1920_*.md`, `.png` | standard test report of the instrument, one per datalog |
| `kg_tables.md`, `KG_comparison.png`, `summary.json` | comparison with Kanazawa–Gordon |
| `scripts/` | the scripts of that day |

## Results

Shifts from air, overtones 3–9, measured over Kanazawa–Gordon at 25 °C:

| Liquid | Frequency, maximum of G | Frequency, maximum of the amplitude | Dissipation, half width of G |
|---|---|---|---|
| water | 1.26 – 1.31 | 1.51 – 2.03 | 0.93 – 1.08 |
| isopropanol | 1.22 – 1.29 | 1.52 – 1.92 | 0.92 – 0.99 |

## Limits

- Short plateaus, 12 points each, and an air baseline still drifting by about −20 mHz/s.
- 36 of the 175 rows repeat the values of the previous one (the page counts 34), so the uncertainties printed as ± 0 are not real.

## Pages

| Page | Content |
|---|---|
| [`impedance-vs-amplitude.md`](impedance-vs-amplitude.md) | the whole analysis, with the tables, the figures and the addendum |
| [impedance](Test_Report_NEXT_ID-1920_impedance_2026-09-10.md) and [amplitude](Test_Report_NEXT_ID-1920_amplitude_2026-09-10.md) test reports | output of the standard report |

## Reproduce

The scripts of this folder do not run from the repository alone: they need the program of the test report and, for `fs_estimators.py`, the lost sweeps. The
shifts of the two datalogs are computed again by the pipeline of the manuscript, [`paper/`](../paper/README.md), in
`results/v2/asis/datalog_shifts.csv`.
