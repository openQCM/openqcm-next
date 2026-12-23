# Open, short and 50 Ω in place of the crystal, 2026-09-03

**Question.** What does the front end of the instrument read on three known terminations?

**Answer.** On the short and on the 50 Ω the phase error is a pure delay, 0.76 and 1.10 ns, within about 0.6° from 3 to 51 MHz. The magnitude reads
|Z + R17| 6–11 % low. A linear calibration cannot make the admittance locus rounder.

**Status.** Valid as a characterisation, not a calibration: the terminations have no specifications of their own.
**In the manuscript.** Phase delay of the board, SI S6.

## Conditions

| | |
|---|---|
| Date | 2026-09-03 |
| Instrument | openQCM NEXT, board 1920, DDS clock 125 MHz |
| Terminations | open circuit, short, 50 Ω resistor, in place of the sensor. Type and tolerance: not recorded |
| Firmware | `0.1.5c` or earlier: it carries the two small known effects described in [`firmware/README.md`](../../firmware/README.md) |
| Software | branch `impedance-analysis`, *Peak Detection* with `OPENQCM_CAL_DUMP=<label>` |
| Temperature | not recorded |
| Raw sweeps | three, 1–51 MHz, 100 001 points, 500 Hz apart |

## Files

| File | Content |
|---|---|
| `cal_open.txt`, `cal_short.txt`, `cal_load50.txt` | the three sweeps: frequency [Hz], magnitude and phase in the units of the detector, **attenuator not removed**. How to convert them: [`characterisation.md`](characterisation.md), §1–§4 |
| `_before-sensor/` | the calibration files of the software with the crystal mounted, before the terminations |

## Results

Fit of the phase against the frequency, 3–51 MHz:

| Termination | Slope | Delay | Residual, rms |
|---|---|---|---|
| short | 0.2722 °/MHz | 0.76 ns | 0.57° |
| 50 Ω | 0.3972 °/MHz | 1.10 ns | 0.52° |

The 50 Ω resistor is reconstructed as 41–43 Ω, with a reactance that reaches −23 Ω at 45 MHz.

## Limits

- The delays of the board and of the terminations cannot be separated: the two disagree by 46 %.
- ⚠️ `cal_*.txt` and `g<n>.txt` are not on the same scale: only the second have the attenuator already removed.
- The first points, near 1 MHz, and those above 50 MHz are not reliable.

## Pages

| Page | Content |
|---|---|
| [`characterisation.md`](characterisation.md) | the whole analysis: conversions, reconstruction, what the three standards can and cannot do |

## Reproduce

The delays are computed again by `run_bias_theory.py`, in the pipeline of the manuscript: [`paper/`](../paper/README.md).
