# openQCM NEXT: datalog files (`logged_data/`)

The files with the measured frequency and dissipation, one per run, written in `software/logged_data/` while the run goes on. This page
describes the files of the branch `impedance-analysis`, version `1.0.0-rc.1`, and what older files hold. The raw sweeps behind them are in
[`DATA_FORMAT_sweep_data.md`](DATA_FORMAT_sweep_data.md); how the values are computed is in
[`METHOD.md`](../../docs/impedance-analysis/METHOD.md).

## File names

`<start>` is the local time of START, `YYYY-MM-DD_hh-mm-ss`. `<n>` is the overtone: 1, 3, 5, 7 or 9.

| Method | Multiscan | Single |
|---|---|---|
| PS Lorentzian fit (default) | `<start>_multi.csv` | `<start>_F<n>.csv` |
| Max / half width of G | `<start>_multi_max.csv` | `<start>_F<n>_max.csv` |
| Legacy (amplitude) | `<start>_multi_legacy.csv` | `<start>_F<n>_legacy.csv` |

⚠️ The method is written in the name only, not inside the file. Do not rename a file without keeping its suffix, and do not compare values of
different methods.

## Structure

Plain text, comma separated, decimal point, one header line, lines ended by CR LF. One row per cycle of the overtones in *Multiscan* (about 8 s
with five overtones), one row per sweep in *Single* (about 2 s).

| Column | Unit | Decimals | Content |
|---|---|---|---|
| `Date` | local date | | `YYYY-MM-DD` |
| `Time` | local time | | `hh:mm:ss`. *Multiscan*: end of the last sweep of the cycle. *Single*: when the row is written |
| `Relative_time` | s | 3 multiscan, 2 single | time from the **first averaged values of the run**, not from START |
| `Temperature` | °C | 2 | temperature read by the controller, not the temperature of the liquid |
| `Frequency_0` … `Frequency_4` | Hz | 2 | *Multiscan*: resonance frequency of the overtones 1, 3, 5, 7, 9 |
| `Dissipation_0` … `Dissipation_4` | 10⁻⁶; *Legacy*: MHz | all | *Multiscan*: dissipation of the same overtones |
| `Resonance_Frequency`, `Dissipation` | Hz, 10⁻⁶ (*Legacy*: MHz) | 2, all | *Single*: the same two quantities, of the overtone in the file name |

In *Multiscan* the two columns of an overtone are side by side: `Frequency_0, Dissipation_0, Frequency_1, Dissipation_1, …`. A real file:

```text
Date,Time,Relative_time,Temperature,Frequency_0,Dissipation_0,Frequency_1,Dissipation_1,…
2026-12-22,16:27:04,14.594,26.97,5000555.69,10.134905295264632,14979340.39,3.567204400437159,…
2026-12-22,16:27:12,22.889,26.98,5000555.79,10.101776256934583,14979340.27,3.5639842748558124,…
```

## What the values are

- **Every value is an average**: the trimmed mean of the last 8 sweeps of that overtone, the lowest and the highest left out. Two rows closer than 8
  sweeps share data, so they are not independent.
- **Dissipation** is D = 2Γ/f, with Γ the half bandwidth of the conductance peak in Hz. To go back to it: Γ = D · 10⁻⁶ · f / 2. With
  the *Legacy* method it is the width of the amplitude 0.3 dB below its maximum, in Hz, over a fixed 10⁶: it is not 1/Q, it is not divided by f, and the
  window shows it in Hz.
- **Values are absolute.** SET REF, N-SCALE and the choice between D and Γ change the plots, never the file.
- **Time zero.** The first 8 sweeps of each overtone fill the averages. `Relative_time` starts when the first values are ready, about a minute
  after START with five overtones. In *Multiscan* that cycle writes no row, so the first row is at about 14 s.

## Rows to handle with care

- **`nan`**: an overtone that Peak Detection discarded, or a value that could not be measured. The columns stay in their place.
- ⚠️ **Rows shorter than the header.** In *Multiscan* a value of exactly 0, an overtone never measured, is skipped and not written. With a 10 MHz
  crystal, which has three overtones, the rows have 10 fields under a header of 14. The missing values are at the end; the ones present are in order.

`pandas.read_csv` reads both cases, and fills the missing fields with NaN.

```python
import pandas as pd

d = pd.read_csv("2026-12-22_16-25-41_multi.csv")
t = d["Relative_time"]                                      # s
f3, D3 = d["Frequency_1"], d["Dissipation_1"]                # 3rd overtone: Hz, 1e-6
gamma3 = D3 * 1e-6 * f3 / 2                                  # half bandwidth, Hz
```

## Older files

The header is the same in all of them, so **the date of the file says what it holds**.

| Written | Difference |
|---|---|
| before 2026-08-28 | names with the month in English and a final underscore: `2024-May-29_14-21-38_multi_.csv` |
| before 2026-07-27, multiscan | the released software wrote the amplitude method, `Dissipation` as width at −0.3 dB in MHz. Files of this branch from 2026-07-15 on come from an approximate formula, now superseded |
| 2026-07-27 to 2026-09-02, multiscan | `Dissipation` is Γ of the conductance in MHz, not D. D = 2 · 10¹² · value / f, in 10⁻⁶ |
| up to 2026-09-17, multiscan | the same row can be repeated, up to five times per cycle, with gaps between: drop the duplicates |
| 2026-09-17 to 2026-11-06, multiscan | `Date` and `Time` are ahead by the offset of the time zone: 1 h in winter time and 2 h in summer time, in Italy. `Relative_time` and the file name are right |
| up to 2026-12-17, single | values of the amplitude method, `Dissipation` as width at −0.3 dB in MHz; the first rows are `nan`, with a `Relative_time` of about 1.8 · 10⁹ s |
| 2026-07-27 to 2026-12-22, multiscan | `_multi.csv` is the maximum of G and `_multi_lorentzian.csv` is today's default method |
| up to 2026-12-22, single | the fundamental is `F0`, not `F1` |
| 2026-12-17 to 2026-12-23, `_legacy` | `Dissipation` is the width over the frequency, in 10⁻⁶ |
| up to 2026-12-22, some runs | `_amplitude.csv` beside the datalog: the amplitude method on the same sweeps |

Files of the branch `main` always come from the amplitude method. Their `Dissipation` is the width at −0.3 dB in MHz; only from 2026-12-18 to
2026-12-23 it is the width over the frequency, in 10⁻⁶. Their name has no suffix, so ⚠️ a `_multi.csv` alone does not say which branch wrote it: note it with the
data.

*File → Open Log…* reads all of them. It recognises the unit of the dissipation from its size: a width in MHz is drawn in Hz, a value in 10⁻⁶ as it is.
