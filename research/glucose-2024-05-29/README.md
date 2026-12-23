# Air, water and glucose solutions on a second instrument, 2024-05-29

**Question.** Does the result obtained on board 1920 hold on another instrument with another crystal, and do the shifts follow √(ρη) in solutions of
increasing concentration?

**Answer.** In water, overtones 3–9, the maximum of G overshoots the frequency shift by 20–36 %; the phase-shifted Lorentzian brings it to
+6…+13 %, with the bandwidth within ±5 %. For the glucose solutions, the ratio of the frequency shift to that of water
is 2–5 % below the tabulated √(ρη), and the mean deficit grows with the concentration.

**Status.** Valid. The board and the crystal are not recorded.
**In the manuscript.** Dataset DS-3, second instrument.

## Conditions

| | |
|---|---|
| Date | 2024-05-29, 14:22–16:01 |
| Instrument | openQCM NEXT, **board not recorded**. DDS clock 125 MHz, from the rounding of the frequencies in the raw sweeps (`run_frequency_grid.py`) |
| Crystal | 5 MHz, **not recorded** |
| Firmware | `0.1.5`: it carries the two small known effects described in [`firmware/README.md`](../../firmware/README.md), the first one checked by Marco in the sketch |
| Software | an experimental version of 0.1.5, maximum and half bandwidth of G, *Multiscan*, overtones 1, 3, 5, 7, 9 |
| Media | air → deionised water → glucose 5 % → 7.5 % → 10 % w/v, poured in sequence, one acquisition |
| Glucose | 5 % and 10 % w/v: commercial solutions for infusion; 7.5 %: their 1:1 mixture by volume (Marco, 2026-12-18). The 5 % is Galenica Senese, AIC 029863065: 55 g/L of D-glucose monohydrate, equal to 50 g/L anhydrous, in water for injections, 277 mOsm/L, pH 3.5–6.5 |
| Temperature | control at 25 °C, logged 24.95–25.02 °C. Temperature of the liquids: not measured |
| Raw sweeps | three per medium: 75 sweeps of 18 001 points, 1 Hz apart |

## Files

| File | Content |
|---|---|
| `data/sweep_raw_2024-05-29.npz` | the 75 raw sweeps as written by the software, in the units of the detector, **attenuator not removed**. [Format](../../software/docs/DATA_FORMAT_sweep_data.md); keys `<phase>_<rr>/<n>`, phase `air`, `water`, `gluc05`, `gluc075`, `gluc10`, rr `00`–`02`; `…/mtime` is the time of the file |
| `data/2024-May-29_14-21-38_multi_.csv` | the whole datalog, 541 rows, f = maximum of G [Hz], half bandwidth Γ [MHz] under the name `Dissipation`, see [Notes](#notes-on-the-data). [Format](../../software/docs/DATA_FORMAT_datalog.md) |
| `data/2024-May-29_14-21-38_multi_2_extract.csv` | part of the same datalog, 15:00:32–16:00:57, 386 rows, as it was supplied. Every row is in the whole file |

`research/paper/data/glucose-2024-05-29/` holds a copy of the sweeps and of the extract, used by the scripts if this folder is missing.

## Results

Water, shifts from air, overtones 3–9, measured over Kanazawa–Gordon at 25 °C:

| Estimator | Frequency | Half bandwidth |
|---|---|---|
| maximum and half width of G | 1.20 – 1.36 | 0.96 – 1.00 |
| **phase-shifted Lorentzian** | **1.06 – 1.13** | **0.96 – 1.05** |

Glucose: tables in [`glucose_tables_asis.md`](../paper/analysis/results/glucose_tables_asis.md), discussion in the
[Supporting Information](../paper/arxiv/si.pdf), S9.

## Limits

- No return to water between the solutions, and one series only: a drift cannot be told from a real departure from the line.
- No sweep of this board on known terminations.
- 75 rows of the datalog repeat the values of the previous one: drop them before computing a standard deviation.

## Notes on the data

**Conversion.** The two channels in volts, attenuator removed, are `V_MAG = 0.9 + 0.03·col2 − 0.610692` and `V_PHS = 0.9 + 0.01·col3`
(`glucose_0529()` in [`data.py`](../paper/analysis/data.py)).

**What the datalog holds.** Until 2026-12-23 this page said *amplitude method, width at −0.3 dB*. It is not: the sweeps, processed again with the
first impedance code of this repository (`7cf7726`: G ≈ cos φ / |Z|, attenuator 0.600 V, left half width at half height), give the logged frequency within
1 Hz in air and 0–43 Hz in water, and the logged width within 10 % in air and 3 % in water. The amplitude peak is 250–1350 Hz below the logged frequency
in water on overtones 3–9. In water this Γ is 1.17–1.33 times the one of the exact formula.

**Files `g<n>.txt` of the original archive.** Not kept: software 0.1.5 wrote in them the same two channels with a wrong constant of the attenuator, 0.600 V. They
add nothing to `<n>.txt`, checked on all the 75 pairs.

**Time of the sweeps against the datalog.** **File mtimes are UTC; the datalog clock is local CEST (UTC+2).** The archive stores both for every file (DOS local time
14:49:34 and UTC 12:49:34 in the 0x5455 extra field, confirmed by Marco, 2026-10-07); the datalog writes the local time as
text without a time zone. With the +2 h every replica falls inside its phase of the datalog, and the last sweep of each
phase precedes the first frequency step of the next pour by the margin below (resolution ≈ 9 s, the datalog row spacing):

| phase | replica write times, local (UTC+2) | first datalog row of the next phase | margin [s] (±9) |
|---|---|---|---|
| air | 14:49:34, 14:54:17, 14:57:05 | 14:57:38 | 33 |
| water | 15:01:52, 15:11:44, 15:14:44 | 15:15:28 | 44 |
| glucose 5 % | 15:17:35, 15:25:32, 15:29:02 | 15:29:23 | 21 |
| glucose 7.5 % | 15:31:57, 15:39:37, 15:41:20 | 15:41:57 | 37 |
| glucose 10 % | 15:48:03, 15:52:11, 15:58:10 | (end of log 16:00:57) | — |

Write times are those of the last file of each replica set (`1.txt` … `9.txt` are written within 2 s of each other).

**Source.** Archive supplied by Marco on 2026-10-07 (`glucose_2024-05-29_part1.zip`, `_part2.zip`); the whole datalog was added on 2026-12-23. A file of the same archive, `README_WATER_GLUCOSE_2024-05-27`, holds shifts of another day and of
another chain: it is not a reference for these data and is not kept.

## Reproduce

`run_glucose.py`, in the pipeline of the manuscript: [`paper/`](../paper/README.md). `pack_glucose.py unpack` writes the sweeps back as text files.
