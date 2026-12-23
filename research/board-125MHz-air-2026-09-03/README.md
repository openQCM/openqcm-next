# Five overtones in air on board 1920, 2026-09-03

**Question.** When the phase reading of the detector reaches zero at the resonance and folds, what tells the fold from a minimum that is not one?

**Answer.** Not a threshold in degrees: on one board the off-resonance reading falls from 86° at the fundamental to 58° at the 9th overtone. How
close the reading comes to zero, relative to that level, does: 0.98–1.10 on all five overtones. It is the rule of the software,
[`ALGORITHM.md`](../../docs/impedance-analysis/ALGORITHM.md) §4.3.

**Status.** Valid.
**In the manuscript.** Rotation angle in air, SI Table S10.

## Conditions

| | |
|---|---|
| Date | 2026-09-03 |
| Instrument | openQCM NEXT, board 1920, DDS clock 125 MHz, inside the specification of the AD9851 at 5 V (180 MHz) |
| Crystal | 5 MHz. ⚠️ Whether it is the crystal of 2026-09-10 and 2026-09-11 is not known: either another one, or the same regenerated |
| Firmware | `0.1.5c` or earlier: it carries the two small known effects described in [`firmware/README.md`](../../firmware/README.md) |
| Software | branch `impedance-analysis`, with `OPENQCM_SWEEP_DUMP=1` |
| Media | air |
| Temperature | not recorded |
| Raw sweeps | one per overtone, 18 001 points, 1 Hz apart |

## Files

| File | Content |
|---|---|
| `g1.txt`, `g3.txt`, `g5.txt`, `g7.txt`, `g9.txt` | raw sweeps: frequency [Hz], V_MAG [V], V_PHS [V]. [Format](../../software/docs/DATA_FORMAT_sweep_data.md) |

## Results

| file | overtone | f_r [MHz] | Γ [Hz] | baseline [deg] | δ [deg] | depth | circle rms |
|---|---|---|---|---|---|---|---|
| `g1.txt` | fundamental | 4.998907 | 67.2 | 86.2 | +4.23 | 1.049 | 2.79 % |
| `g3.txt` | 3rd | 14.974427 | 40.5 | 81.7 | +3.75 | 1.046 | 3.44 % |
| `g5.txt` | 5th | 24.950740 | 71.4 | 69.6 | +6.67 | 1.096 | 1.47 % |
| `g7.txt` | 7th | 34.925931 | 99.7 | 63.7 | +6.53 | 1.102 | 1.78 % |
| `g9.txt` | 9th | 44.902583 | 147.0 | 57.8 | −0.90 | 0.984 | 5.97 % |

*baseline*: phase reading off resonance. *δ*: offset of the phase channel, minus the minimum of the reading. *depth*: (baseline − minimum) / baseline.
*circle rms*: distance of the admittance locus from a circle, over its radius.

## Limits

- Every sweep folds, so these data say nothing about the opposite case. The sweeps in water and isopropanol of
  [2026-09-11](../air-ipa-water-1920-2026-09-11/README.md) cover it.
- One sweep per overtone. Another run on the same board agreed within about 0.3° on δ and 0.5 points on the depth; its files are not here.

## Reproduce

The functions are those of the software, `ImpedanceChain._phase_fold_decision()` and `_fold_diagnostics()`. The rotation angles of the manuscript come from its
pipeline: [`paper/`](../paper/README.md).
