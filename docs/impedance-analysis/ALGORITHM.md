# Algorithm reference: from the AD8302 voltages to frequency and dissipation

> The chain of equations, constants and choices that turns two voltages into a measurement, with the reasons behind the choices that
> look arbitrary and the errors already made. For a first reading take [`METHOD.md`](METHOD.md); this page is for whoever changes the code or
> writes another implementation.
>
> Written on 2026-07-28, aligned with the code on 2026-12-23 (version `1.0.0-rc.1`). Functions are named without line numbers.

Where the code is:

| File in `software/openQCM/` | What it holds |
|---|---|
| `processors/impedanceChain.py` | class `ImpedanceChain`: §2–§8 and the message to the views, §10. Used by both acquisition processes |
| `core/lorentzian.py` | the fit of the default method, its gate and its fallback, §7.1 |
| `processors/Multiscan.py`, `processors/Serial.py` | the sweep, the amplitude path, D and the averaging, §9 |
| `core/resonance.py` | Savitzky–Golay filter, spline, maximum and band of the amplitude |
| `core/averaging.py` | the trimmed mean, §9 |
| `core/constants.py` | every parameter named `Constants.…` below |

---

## 0. What this branch changes with respect to `main`

`main` measures the resonance frequency and the dissipation **from the magnitude channel alone**: it removes the calibration baseline,
smooths, and takes the frequency of the maximum and the width `Constants.THRESHOLD_DB` = 0.3 dB below it (`resonance.find_peak_and_band`).
The phase is shown and never enters a logged number.

This branch measures them **from the complex admittance**, reconstructed from magnitude *and* phase. The sweep, the firmware and the amplitude
path are the same, and the amplitude path still runs on every sweep: it serves the two error flags and the *Legacy* method.

| | `main` | this branch, default method |
|---|---|---|
| logged frequency | maximum of the amplitude | f_res of the phase-shifted Lorentzian fitted to G (§7.1) |
| logged dissipation | width at −0.3 dB of the amplitude / frequency, 10⁻⁶ | D = 2Γ/f_res, 10⁻⁶ (§9) |
| centre of the next sweep | the logged frequency | the logged frequency |

The last row is a feedback path: here the sweep window follows the conductance peak and not the magnitude peak.

Two differences are not in the measurement:

1. **Convention of the displayed phase.** `main` shows `(V_PHS − 0.9)/0.01 = 90 − |φ|`, this branch `(1.8 − V_PHS)/0.01 = |φ|`, in degrees.
2. **The raw sweep dump** (`OPENQCM_SWEEP_DUMP=1`) also writes `g<n>.txt` here: frequency, `V_MAG`, `V_PHS`, the input of the offline analyses.

---

## 1. The measurement circuit, and what the two voltages mean

The crystal sits in a voltage divider against a series resistor to ground, and an **AD8302
gain/phase detector** compares the two nodes:

```
V_in ──┬── Z_q ──┬── R17 ──┬── GND
       │         │         │
     INPB      INPA       GND
```

- `Z_q` — the quartz impedance, complex, unknown. This is what we want.
- `R17 = 52.3 Ω` — `ImpedanceChain.R17_EXACT`, a class attribute, not in `Constants`.
- The divider transfer function is `H = V_A/V_in = R17/(Z_q + R17)`. INPA reads `V_A`; INPB reads
  `V_in/K` through the attenuator below, `K = (R11 + R19)/R19`.

The AD8302 puts out two DC voltages:

- **`V_MAG`** — the magnitude ratio, **30 mV/dB**, centred on `V_CP = 0.9 V`
  (`ImpedanceChain.V_CP_EXACT`):
  `V_MAG = 0.030·20·log10(V_INPA/V_INPB) + V_CP` — AD8302 datasheet rev. B, eq. 8a
  (`docs/datasheet/ad8302.pdf`). ⚠️ Until 2026-09-29 this line had the ratio inverted; §5 and the code
  always used the datasheet's sign.
- **`V_PHS`** — the phase difference, **10 mV/deg**, also centred on `V_CP`, and it is a
  **magnitude**: the device cannot tell the sign of the phase difference.
  `V_PHS = −0.010·(|Δφ| − 90°) + V_CP`.

⚠️ **The INPB input is attenuated** by the R11/R19 divider added to the board
(`Constants.R11_ATT = 47.0`, `Constants.R19_ATT = 4.99`). Undoing it is step 1 and it is where a
4 % error hid for months — see §2.

---

## 2. Step 1 — ADC bits to volts

`elaborate_multi()` (multiscan) and `elaborate()` (single) receive the **raw ADC counts** of both channels. They convert
them to dB and degrees for the amplitude path and the plots, and to volts for this chain, which is what follows.

⚠️ **The counts themselves were 0.2 % high up to firmware 0.1.5c.** Each point is the mean of 500
readings, and the firmware never reset the two sums between points: printed `v_i = m_i + v_(i−1)/500`.
Fixed in `0.1.5d` (2026-10-02). From the conversions below, on the range of the 2026-09-11 sweeps:
V_MAG 0.8–2.8 mV high, hence `M` 0.3–1.1 % low; the phase reading 0.18–0.37° low — not measured, and
not negligible for §5, where `R_q = M·cos φ − R17` is a difference of close numbers. Every dataset
acquired before 0.1.5d carries it (`HANDOFF.md` §3, "Firmware 0.1.5d").

⚠️ **The frequency of each count was not exactly the commanded one up to firmware 0.1.5d.** The DDS tuning word
was kept in a `float`, so the output sat on a grid of 0.47 Hz (n = 1), 0.93 Hz (n = 3), 1.86 Hz (n = 5) and
3.73 Hz (n = 7, 9), while `readFREQ` holds the commanded frequencies, 1 Hz apart. Fixed in `0.1.5e`
(2026-12-22): ≤ 0.015 Hz. On the 45 sweeps of 2026-09-11 the full correction moves the maximum of G by ≤ 1 Hz, the
fit of §7.1 by ≤ 0.16 Hz on f_res and ≤ 0.61 Hz on Γ (`HANDOFF.md` §3, "Firmware 0.1.5e").

### 2.1 `V_MAG` — `_Vmag_bit_mag()`

```python
vmax, bitmax = 3.3, 4096
ADCtoVolt = vmax / bitmax
Vmag = bit_mag * ADCtoVolt / 2          # /2: the op-amp in front of the ADC
Vmag = Vmag - Constants.V_MAG_DECADE_OFFSET
```

- `/2` is the buffer gain ahead of the ADC on the magnitude channel. Not a fudge factor.
- **`Constants.V_MAG_DECADE_OFFSET = 0.61069 V`**, and this number is the whole point:

  ```python
  K_ATT = (R11_ATT + R19_ATT) / R19_ATT               # = 10.418838
  V_MAG_DECADE_OFFSET = 20.0 * np.log10(K_ATT) * 0.030   # = 0.610692 V
  ```

  The attenuator is **20.3564 dB, not 20 dB**. At 30 mV/dB that is 0.61069 V, not 0.600. The
  hardcoded 0.600 that stood here until 2026-07-28 left a residue of 0.3564 dB, which understates
  `M = |Z_q + R17|` by **4.02 %** — and §4 shows that error is amplified by `(1 + R17/R_m)`, so it
  reached **−22 % on `R_m`** at the fundamental in air. Verified against a synthetic THRU
  (`Z_q = 0.001 Ω`): `M` reads 50.199 Ω with 0.600 and 52.301 Ω with 0.61069, against a true
  52.30 Ω.
- ⚠️ **Do not baseline-correct this channel.** The inversion of §5 needs the **absolute** divider level. Subtracting the
  calibration polynomial scales `M` by `10^(V_baseline/0.6)` — 0.55× at the fundamental on real data — which drives `M(res)` below
  `R17`, makes `R_q` negative over the whole sweep and produces circles of negative conductance. That was the bug of 2026-07-23.
  The array that goes into §5 is **`Vmag_raw_result_fit`**.

### 2.2 `V_PHS` — `_Vphase_bit_phase()`

```python
Vphase = bit_phase * ADCtoVolt / 1.5    # /1.5: op-amp gain on the phase channel
```

No offset, no baseline correction, ever. The off-resonance phase is the DUT's physics, not a board
artifact.

---

## 3. Step 2 — smoothing and resampling

`_impedance_inputs()` gives both channels the same treatment, a filter and then a smoothing spline on a 1 Hz grid:

```python
filt = resonance.savitzky_golay(V, window_size = SG_window_size, order = Constants.SG_order)
s    = UnivariateSpline(range(len(V)), filt, s = Constants.SPLINE_FACTOR_G)
V_result_fit = s(np.linspace(0, len(V) - 1, points))
```

- `SG_window_size` is `Constants.SG_WINDOW_SIZE = 51` samples for every overtone.
- `Constants.SG_order = 3`.
- `Constants.SPLINE_FACTOR_G = 0.001` — note this is **not** the `SPLINE_FACTOR = 1` of the amplitude
  path. The impedance path is smoothed far less, deliberately: the conductance peak
  in air is a few tens of hertz wide.
- `points = Spline_points = int(stopF − startF) + 1`, so the output grid is **1 Hz** (the commanded one, see the note in §2) and has 18 001
  points for the standard −12 kHz/+6 kHz window. `freq_range` is built on exactly the same grid,
  `np.linspace(readFREQ[0], readFREQ[-1], points)`.

The arrays that leave this step:

| variable | contents |
|---|---|
| `mag_result_fit` | baseline-corrected magnitude in dB, from `resonance.spline_fit` — the amplitude path (*Legacy*) |
| `Vmag_raw_result_fit` | **absolute** `V_MAG` in volts, smoothed — feeds §5 |
| `Vphase_result_fit` | `V_PHS` in volts, smoothed — feeds §4 |

---

## 4. Step 3 — the phase channel: fold, offset, sign

This is the subtlest part of the algorithm and it has been got wrong three times. Read all of it before changing a line.

### 4.1 The reading

`_phase_raw_V_phase()`:

```python
phase = (1.8 - Vph_var) / 0.01
```

which is `(V_CP − V_PHS)/0.010 + 90` — i.e. the **magnitude of the phase in degrees**, as the
detector reports it. Call it `r(f)`.

### 4.2 The model of the reading

The detector emits `|Δφ|`, and the board adds a phase of its own, and the channel has a voltage
offset. The reading is therefore

```
r(f) = | φ(f) + φ_b | − δ
```

- `φ(f)` is the phase we want: `−∠(Z_q + R17)`, the quantity §5 needs.
- `φ_b` is a board/cable phase, **inside** the absolute value. Measured on board 1920 in air on
  2026-09-11 at −7.6° (n = 1) to −22.1° (n = 7), the same to 0.4° across three replicas, and
  identifiable only where the phase crosses zero ([`handoff-tables.md`](../../research/air-ipa-water-1920-2026-09-11/handoff-tables.md), Table 7) — but **not corrected today**,
  see §9.
- `δ` is a voltage offset of the channel, **outside** the absolute value.

Two consequences that are not obvious:

- Where the argument crosses zero — air, low damping — the reading reaches its minimum, and there
  `min(r) = −δ` **exactly**. On this instrument `min(r)` comes out **negative** (as low as −6.9° in
  air on board 1920, 2026-09-11, [`handoff-tables.md`](../../research/air-ipa-water-1920-2026-09-11/handoff-tables.md) Table 1a), which looks impossible for a magnitude detector
  and is in fact the signature of `δ`.
- **So `δ` is measured, not fitted.** A fold determines it; there is no freedom left.

### 4.3 `δ` and the fold

Two questions, answered separately: how large the offset is, and whether the phase crosses zero at all.

**How large.** At the vertex `min(r) = −δ`, so `δ = −min(r)`, of either sign. It is applied only when there is a fold: without one the
minimum says nothing about `δ`, and the reading is used as it is, with `δ = 0`.

**Whether it folds: `_phase_fold_decision()`.** The detector maps **1.8 V to 0°** and **0.9 V to 90°**; off resonance the `C0` branch holds
the reading near 90°, and the sign of the phase flips where the reading reaches **zero** — the peak of `V_PHS`, *not* 90°. So the test is
whether the peak gets there, relative to the excursion of the same sweep:

```
baseline = median of the first and last 200 samples of r
depth    = (baseline − min r) / baseline
fold     ⇔ depth ≥ PHASE_FOLD_DEPTH_MIN = 0.88   and   |f(min r) − f_Gmax| ≤ PHASE_FOLD_PEAK_MAX_GAMMA·Γ = 5 Γ
```

The depth is one when the phase reaches 0° exactly, more when it overshoots (`δ > 0`). `f_Gmax` and `Γ` are those of §7–§8 on the G computed
from the uncorrected reading. If the decision cannot be made (no usable baseline, no measurable band) the older rule stands:
`_phase_offset_fold()`, fold when `min(r) < FOLD_THRESHOLD_DEG_G = 5°`. `Constants.PHASE_FOLD_BY_PEAK_DEPTH = False` restores that rule
everywhere.

⚠️ **Why not a threshold in degrees.** It was the rule until 2026-09-03. `min(r)` reports the offset, not whether the argument
crossed zero, and the two coincide only while `δ` is near zero. It is neither near zero nor constant: in air on one in-specification
board the baseline falls from **86.2° at the fundamental to 57.8° at the 9th** while `δ` ranges from **−0.90° to +6.67°**.

| | baseline | δ | depth | circle rms |
|---|---|---|---|---|
| air n=1 | 86.2° | +4.23° | **1.049** | 2.8 % |
| air n=3 | 81.7° | +3.75° | **1.046** | 3.4 % |
| air n=5 | 69.6° | +6.67° | **1.096** | 1.5 % |
| air n=7 | 63.7° | +6.53° | **1.102** | 1.8 % |
| air n=9 | 57.8° | −0.90° | **0.984** | 6.0 % |
| water, old board | 83.4° | −1.26° | **0.985** | 4.1 % |

Sweeps in [`research/board-125MHz-air-2026-09-03/`](../../research/board-125MHz-air-2026-09-03/).
The isopropanol minima of 12–44° documented in July 2026 project to **0.48–0.86**. `PHASE_FOLD_DEPTH_MIN = 0.88` was put
between the two groups, nearer to the second. ⚠️ **The number is a choice, not a measurement**, and it matters: the 3rd overtone in water sits
exactly on it and alternates between the two branches (2026-09-11). Whether to replace it is open.

⚠️ **The peak must be the resonance.** A sweep can carry a spur that a bare `argmax` would latch onto; measured, the real peak sits 0.14–0.42 Γ from the
conductance resonance, and a synthetic spike 154 Γ away is rejected.

⚠️ **Roundness is not the judge.** An estimator that was allowed to buy roundness broke the trajectory (§4.4). The circle residual and the
largest step in B are computed for the log only, when `Constants.LOG_PHASE_DIAGNOSTICS` is on.

`_fold_latched()` requires two consecutive sweeps of an overtone to agree before its decision changes, so that a sweep on the boundary does
not make B, and the locus, flicker.

On that board the threshold in degrees and this criterion give the same answer on all five overtones in air. The damped-load branch, "no
fold", was exercised on 2026-09-11 in water and isopropanol ([`raw-sweeps.md`](../../research/air-ipa-water-1920-2026-09-11/raw-sweeps.md)): on
n ≥ 3 the phase reading never reaches zero and its minimum is smooth, not a fold, as the BVD model with the fitted R1 and C0 predicts.

⚠️ **A note on hardware, because it bears on any measurement filed here.** The AD9851 is supplied at
**5 V** (schematic Rev. 3.0, pins 6, 11, 18, 23), where it is specified to **180 MHz of system clock**
(125 MHz at 3.3 V, 100 MHz at 2.7 V). The boards run 125 MHz direct with the 6× multiplier off, well
inside. The multiplier does not raise the limit: the maximum REFCLK is 30 MHz at 5 V, the same
180 MHz. A board clocked above the limit of its supply is outside the guaranteed range whatever it
appears to do, and its phase channel is not a reference for anything. Check the clock and the supply
before filing a sweep as evidence.

### 4.4 Two different phases for two different quantities

```python
# G: from phase_corr, WITHOUT the sign flip
R_q_G, X_q_G = self._RX_exact(Vmag_raw_result_fit, phase_corr)
G_exact_S    = self._G_exact(R_q_G, X_q_G)

# B: from phase_corr WITH the sign flip, and only if there is a fold
phase_signed = np.array(phase_corr, dtype=float, copy=True)
if has_fold:
    i_flip = int(np.nanargmin(np.abs(phase_corr)))
    phase_signed[i_flip:] = -phase_signed[i_flip:]
R_q, X_q  = self._RX_exact(Vmag_raw_result_fit, phase_signed)
B_exact_S = self._B_exact(R_q, X_q)
```

Why the asymmetry: **`G` is even in the sign of the phase, `B` is odd.** `R_q = M·cos φ − R17` and
`cos` is even, so flipping the sign leaves `R_q` and therefore `G` untouched; `X_q = −M·sin φ` is
odd, so `B` changes sign. The flip is needed to give `B` the sign the unfolded branch should have,
and it cannot affect the published frequency and bandwidth, which come from `G` alone.

⚠️ **`G` is even in the sign but not in the offset.** `δ` matters to `G`. A change on 2026-07-28
dropped the offset correction on the grounds that "G is even in φ"; the locus lost its roundness.
Reverted.

⚠️ **The flip must be applied only where a fold exists.** Flipping on a damped load makes `B` jump
by **28–84 %** of its own range in water and **43–89 %** in isopropanol at the flip point (n ≥ 3)
and breaks the locus into two disconnected arcs (2026-09-11, [`fold-hypothesis.md`](../../research/air-ipa-water-1920-2026-09-11/fold-hypothesis.md), rule H1).

⚠️ **Do not estimate `δ` by making the locus round.** It was tried
(`_phase_offset_deg()`, removed from `impedanceChain.py` on 2026-12-18 as never called; the git history
has it, and `sweep_data/fit_admittance.py` keeps a copy behind `--offset circle`). The objective is
computed on the point *cloud* and the sign flip happens *inside* it, so the search buys roundness by
pushing `δ` until the flip lands on the antipode of the circle. On the 45 sweeps of 2026-09-11
([`handoff-tables.md`](../../research/air-ipa-water-1920-2026-09-11/handoff-tables.md), Table 1) `δ` comes out 3.7–20.5° above `−min(r)` wherever the search is accepted, `B` jumps
by 25–63 % of its range inside the ±3Γ window (the fold rule: at most 3.8 %), and the *cloud* looks
rounder (1.1–3.0 % against 2.7–6.5 %) while the trajectory is broken. The same metric prefers two
disconnected arcs: flipping on a damped load gives a circle residual of 2.3–10 % against 4.8–18 %
for the continuous locus ([`fold-hypothesis.md`](../../research/air-ipa-water-1920-2026-09-11/fold-hypothesis.md)), because a circle through two arcs can have a small radial residual
and no physical meaning. **A continuous trajectory is not negotiable;
roundness is a diagnostic, never an objective.**

---

## 5. Step 4 — the exact complex-divider inversion

`_RX_exact()`:

```python
M   = self.R17_EXACT * np.power(10.0, (self.V_CP_EXACT - V_mag) / 0.6)
phi = np.deg2rad(phase_signed_deg)
R_q = M * np.cos(phi) - self.R17_EXACT
X_q = -M * np.sin(phi)
```

Derivation, so it can be rebuilt from nothing:

1. The detector's law is `V_MAG = V_CP + 0.6·log10|V_INPA/V_INPB|`, and `|V_INPA/V_INPB| = K·|H|`. With
   `K` removed in §2.1, `V_MAG = V_CP + 0.6·log10|H|` and `1/|H| = |Z_q + R17|/R17`, so
   `20·log10(|Z_q+R17|/R17) = (V_CP − V_MAG)/0.030`, hence

   ```
   M ≡ |Z_q + R17| = R17 · 10^((V_CP − V_MAG)/0.6)
   ```

   The `0.6` is `20 × 0.030` — the AD8302's own decade. **It is not the attenuator**; the attenuator
   was already removed in §2.1. Mixing the two up is an easy mistake: `g<n>.txt` stores `V_MAG`
   already compensated, so an offline script must use `0.6` here and nothing else.
2. The transfer function phase is `∠H = −∠(Z_q + R17)`, and the reconstruction convention is
   `Z_q + R17 = M·e^{−jφ}`. Therefore

   ```
   R_q = M·cos φ − R17
   X_q = −M·sin φ
   ```

⚠️ **This is where the sensitivity lives.** At resonance `X_q → 0` and `M → R_m + R17`, so
`R_q = M·cos φ − R17` is a **difference of two close numbers**. With `R_m = 12 Ω` and `R17 = 52.3 Ω`,
a 1 mV error on `V_MAG` moves `R_m` by about **2 %**. Two corollaries:

- the attenuator constant of §2.1 is not a detail;
- **the diameter of the fitted admittance circle is a more robust estimator of `R_m` than the peak
  of `G(f)`**, because it averages a well-conditioned arc instead of trusting the single
  worst-conditioned sample.

---

## 6. Step 5 — admittance

`_G_exact()` and `_B_exact()`:

```python
den = np.maximum(R_q**2 + X_q**2, 1e-12)
G   =  R_q / den
B   = -X_q / den
```

`Y_q = 1/Z_q = (R_q − jX_q)/(R_q² + X_q²)`, so `G = R_q/|Z_q|²` and `B = −X_q/|Z_q|²`. The floor at
`1e-12` guards the division only; it never binds on real data.

Units: `G` and `B` in siemens. Everything downstream that says mS has been multiplied by 1000
explicitly.

**Why the conductance and not the magnitude.** For a Butterworth–Van Dyke resonator the motional
branch is `Y_m = 1/(R1 + j(ωL1 − 1/ωC1))`, whose **real part is an exact Lorentzian in the
normalised detuning** and whose locus in the complex plane is an exact **circle** that the parallel
`C0` only translates. Neither is true of `|Z|` or of the raw magnitude channel: the peak of the
magnitude sits between the series and parallel resonances and moves with `C0`.

---

## 7. Step 6 — resonance frequency

The run has one of three methods, chosen in the Measurement Setup before START and locked until STOP:

| Method in the window | Name in the code | Frequency | Width |
|---|---|---|---|
| PS Lorentzian fit, the default (`Constants.IMPEDANCE_ESTIMATOR`) | `lorentzian` | f_res of the fit, §7.1 | Γ of the fit, §7.1 |
| Max / half width of G | `argmax` | maximum of G, below | half width at half height of G, §8 |
| Legacy (amplitude) | `legacy` | maximum of the amplitude | width at −0.3 dB of the amplitude |

In every method G, B, the maximum of G and its half width are computed: they feed the views, and they are the seed of the fit. In a
*Legacy* run the logged F and D do not come from them.

**Maximum of G** — `_Freq_G()`, called through `parameters_finder_impedance_exact()`:

```python
idx_max     = np.nanargmax(G_conductance)
f_resonance = F_sweep[idx_max]
```

on the 1 Hz grid of §3, with no interpolation. For an ideal resonator it is the series resonance frequency, the one of Sauerbrey and
Kanazawa–Gordon. On this instrument the peak is skewed, and its maximum is off the resonance by the amount that §7.1 corrects.

### 7.1 The default method — the phase-shifted Lorentzian on G

The measured conductance peak is a complex Lorentzian rotated by an angle φ, and its maximum sits at `f_res + Γ·tan(φ/2)`. On the two
instruments measured φ goes from about −8° at 5 MHz to about −28° at 45 MHz: a few hertz off in air, up to several hundred in
liquid ([`synthesis-two-lorentzians.md`](../../research/air-ipa-water-1920-2026-09-11/synthesis-two-lorentzians.md)). It is not a constant: every
sweep fits its own.

**The model** (`rotated_lorentzian()`) is the real part of Johannsmann's rotated Lorentzian (*Sensors* 2021, 21, 3490, eq. 3), with five free
parameters:

```
G(f) = G_max·Γ·(Γ·cos φ − Δ·sin φ)/(Δ² + Γ²) + G_off ,   Δ = f_res − f
```

**The fit** (`fit_phase_shifted_lorentzian()`):

- seed: the maximum of G and its half width, with φ = 0;
- window: ±`PSL_BAND_GAMMA` = 3 seed-Γ around the maximum of G, thinned evenly to at most `PSL_MAX_POINTS` = 300 samples. On 120 sweeps that
  moves f_res and Γ by less than 0.6 Hz against the full 1 Hz grid;
- solver: Levenberg–Marquardt, in kHz from the seed and in mS. In hertz and siemens the columns of the Jacobian differ by twenty orders of
  magnitude and the solver does not move;
- of the equivalent solutions, the one with G_max > 0, Γ > 0 and φ in (−180°, 180°].

**The gate** (`accept()`). The fit is published only if all of these hold:

| Check | Limit |
|---|---|
| samples in the window | ≥ 8 |
| solver converged, every result finite | — |
| f_res | inside the fit window |
| Γ of the fit / half width of G (`PSL_GAMMA_RATIO`) | 0.3 … 3.0 |
| \|φ\| (`PSL_PHI_MAX_DEG`) | ≤ 60° |
| rms residual / range of G in the window (`PSL_RMS_MAX`) | ≤ 5 % |

The limits were set from the 45 sweeps of 2026-09-11 at about ten times the measured values: they stop a broken sweep, not a marginal one.

**The fallback.** A sweep that fails publishes the maximum of G and its half width, in the same column of the same datalog. ⚠️ It is never silent:
`_publish_resonance()` counts, per overtone, the sweeps published by the fit and by the fallback, writes a line in the System Log with the
reason when an overtone starts to fall back, and the live fit window shows which of the two was published. Without that, a broken fit would hide
behind a plausible number.

Validation on recorded sweeps: [`psl-validation.md`](../../research/air-ipa-water-1920-2026-09-11/psl-validation.md). Tests:
`software/tests/test_lorentzian.py`, `test_publish_process.py`.

---

## 8. Step 7 — the half width at half height

`_half_bandwidth_G_exact()`: the width of the method *Max / half width of G*, and the seed and fallback of the default one.

```python
n_base = min(100, len(G_conductance))
G = np.asarray(G_conductance, dtype=float) - np.average(G_conductance[:n_base])
F = np.asarray(F_sweep, dtype=float)
idx_max = int(np.nanargmax(G))
half = G[idx_max] / 2.0
if not np.isfinite(half) or half <= 0:
    return GBand(0.0, None, None, None)
```

1. **A baseline is removed first**: the mean of the first 100 samples of the sweep, taken as an
   off-resonance level. Necessary because `G` sits on the `C0`/stray pedestal, and half of a peak
   measured from the wrong zero is the wrong half.
2. **Half height of the peak**, on that baseline.

```python
def _cross(i_lo, i_hi):
    g0, g1 = G[i_lo], G[i_hi]
    if g1 == g0:
        return F[i_lo]
    return F[i_lo] + (half - g0) * (F[i_hi] - F[i_lo]) / (g1 - g0)
```

3. **Linear interpolation of the crossing between the two straddling samples.** Snapping to the
   nearest grid point instead quantises `D` by a few percent: at the fundamental in air the half
   width is a few tens of hertz on a 1 Hz grid.

```python
below = np.where(G[:idx_max] < half)[0]
if len(below):
    i = int(below[-1]);            f_left  = _cross(i, min(i + 1, idx_max))
below = np.where(G[idx_max:] < half)[0]
if len(below):
    j = idx_max + int(below[0]);   f_right = _cross(j, max(j - 1, idx_max))
```

4. The crossings are found as the **last sample below half on the left** and the **first below half
   on the right** — searching outwards from the peak, so a noisy shoulder cannot be mistaken for the
   crossing.

```python
if f_left is not None and f_right is not None:
    return GBand((f_right - f_left) / 2.0, f_left, f_right, half_level)
if f_left is not None:
    return GBand(f_res - f_left, f_left, None, half_level)
if f_right is not None:
    return GBand(f_right - f_res, None, f_right, half_level)
return GBand(0.0, None, None, half_level)
```

5. **Two-sided, and it returns the half width** `(f_right − f_left)/2`, with the two crossings and the half height for the views. The
   predecessor measured `f_res − f_left`, which is right only for a symmetric peak. Going two-sided removed a consistent **~20 %** bias on both air and liquid data.
6. **Fallbacks**, in order: two-sided, then whichever single side exists. A single side is returned
   when the sweep window does not contain the other crossing — which happens on damped loads, where
   the half width reaches kilohertz against a window sized for air.

⚠️ **In liquid the baseline of point 1 is taken on the resonance.** The sweep window is −12/+6 kHz (`Constants.LEFT`, `RIGHT`), sized for air,
while the half width in liquid is 0.9–2.7 kHz. The first 100 samples then sit on the skirt, and the "baseline" is **11–18 % of the peak on
the 3rd overtone in water and 67 % on the 9th** (74 % in isopropanol). Against a Lorentzian with a free background the width comes out low
by **2 to 4 %** in water on n = 3–9 and by **3 to 16 %** in isopropanol, growing with the overtone (2026-09-11,
[`handoff-tables.md`](../../research/air-ipa-water-1920-2026-09-11/handoff-tables.md), Table 6). The default method does not suffer from it: its
`G_off` is free.

---

## 9. Step 8 — what is published, and in which units

`impedance_sweep()` returns the pair of the sweep, `(f_res, Γ)`, of the run's method: the fit, the seed, or for *Legacy* the maximum of the
amplitude and **half** of its −0.3 dB width. `published_dissipation()` then gives

```python
D = 2.0 * pub_gamma / pub_fres * 1e6      # NaN when f_res is not a positive finite number
D = band.bandwidth / 1e6                  # Legacy: the number main logs, resonance.amplitude_dissipation()
```

**Averaging.** Each overtone has a ring buffer of the last `Constants.environment` = 8 sweeps, for f_res and for D. What is logged is their
trimmed mean, `averaging.robust_mean()`: with 8 values it drops the lowest and the highest and averages the other 6. Nothing is logged until the
buffers are full. The same mean, rounded down to 1 Hz, is the centre of the next sweep of that overtone; during the warm-up it is the value of the
last sweep. A NaN leaves the window where it is.

The definition is the one of Johannsmann, Langhoff & Leppin, *Sensors* **2021**, 21, 3490, §2 (notes on the
section in [`literature/johannsmann2021/`](literature/johannsmann2021/johannsmann2021_section2.md)):

```
Gamma = half bandwidth at half height          (the paper's Eq. 8, f~_res = f_res + i*Gamma)
w     = 2*Gamma                                 full bandwidth
Q     = f_res / (2*Gamma)
D     = Q^-1 = 2*Gamma / f_res                  the dissipation factor
```

logged as `D * 1e6`, the 10⁻⁶ unit of the paper's Eq. (12). Columns, file names and what older files hold:
[`DATA_FORMAT_datalog.md`](../../software/docs/DATA_FORMAT_datalog.md).

⚠️ **Until 2026-09-02 the column held `half_bandwidth/1e6`: Γ itself, a *half width*, dimensional,
in MHz — under a name and a label that both said dissipation.** Γ was never wrong; it is exactly the
paper's "half bandwidth at half height". It simply is not D. The factor between the two is
`2e12/f_res`, so it depends on the overtone: ×400 000 at the fundamental, ×44 444 at the 9th. **No
single constant rescales an old datalog into a new one.**

Cross-check on the paper's own conversion, Eq. (12) — `ΔΓ/n = (f₀/2)·ΔD`, i.e. 1×10⁻⁶ of D is 2.5 Hz
of ΔΓ/n at f₀ = 5 MHz: raising Γ by 2.5·n Hz on overtone n moves the published D by +0.995 ppm on
n = 1, 3 and 9 alike, measured with the half width of §8, whose baseline bias is the missing 0.5 %.

⚠️ **The dissipation of `main`, and of *Legacy*, is not this D.** It is the width of the amplitude at −0.3 dB in Hz over a fixed 10⁶, the same
for every overtone: another curve, another threshold and no frequency, so it is not 1/Q and no constant converts one into the other. Two datalogs compare only if they were written by the same
method.

**The dissipation panel has a selector, and N-SCALE follows it** (2026-09-02). The buffers and the
datalog always carry D; in a *Legacy* run the panel shows the amplitude band in Hz and the selector is hidden. With the other methods the panel can draw either quantity, Γ being recovered exactly as
`Γ[Hz] = D[ppm]·1e-6·f_res/2` from the resonance frequency measured in the same sweep:

| shown | N-SCALE off | N-SCALE on |
|---|---|---|
| frequency | ÷1 | **÷n** |
| Γ (Hz) | ÷1 | **÷n** |
| D (10⁻⁶) | ÷1 | **÷1, never** |

`D_n = 2Γ_n/(n f₀)` already carries the overtone scaling through the resonance frequency, so
dividing it again gives `2Γ/(n²f₀)`, which nobody reports; `ΔΓ/n = (f₀/2)ΔD` is Eq. (12). The rule
is written out in [`qcm_overtone_normalization_note.md`](qcm_overtone_normalization_note.md).

⚠️ **With SET REF active the reference is converted on its own terms, then subtracted** — converting
`D − D_ref` instead scales a difference by `f_res` and is wrong by `D_ref·(f − f_ref)/2`. Measured:
0.0013 Hz for `D_ref` = 25.1 ppm over a 100 Hz shift, 0.97 Hz for a liquid reference of 387 ppm over
5 kHz. Small, never zero.

⚠️ **The selector is display-only.** `Dissipation_n` in the CSV is D whatever the screen shows.

### Known limits

- **The board phase `φ_b` of §4.2 is not corrected.** With `δ` taken from the fold the locus is
  still 1.2–6.5 % out of round in air. Fitting a BVD forward model to both channels gives `φ_b` =
  −7.6…−22.1°, the same to 0.4° across three replicas 4–25 minutes apart, and lowers the residual
  1.4–5.5× on V_MAG and 1.8–6.0× on V_PHS in air, still leaving 1.3–1.9° rms on the phase ([`handoff-tables.md`](../../research/air-ipa-water-1920-2026-09-11/handoff-tables.md),
  Table 7). Whether `φ_b` applied as a correction recovers roundness has not been measured.
  Reference-load (RLC standard) calibration is the only way to settle whether the two-parameter
  model is right or merely better.
- **Dynamic range.** `R17 = 52.3 Ω` against a liquid load of 0.7–4.4 kΩ puts the *whole* sweep at
  −22.2 to −36.6 dB of divider ratio, against the AD8302's specified ±30 dB, with a resonance
  contrast of 1.6–14.3 dB ([`handoff-tables.md`](../../research/air-ipa-water-1920-2026-09-11/handoff-tables.md), Table 5). A saturation mask exists (`Constants.RATIO_DB_FLOOR =
  −28.0`, `IMPEDANCE_PANEL_MASK_SATURATED`); it acts on the views only and **ships disabled**: at that floor it removes 37–58 %
  of the ±3Γ window in water and 32–76 % in isopropanol (Table 4), which is too much to be a
  default. The real fix is a larger or switchable reference
  resistor.

---

## 10. Step 9 — what goes to the screen (and why it is not the same arrays)

The last part of `impedance_sweep()`. The panel and the live fit window receive a **processed copy**, never the
published arrays:

1. `G` and `B` are converted to mS.
2. A constant baseline is removed from **G** (mean of the first 100 samples): the half-height marker
   of the Data View is defined on that curve. **B is shipped as computed** since 2026-09-16 (the edge
   value that used to be subtracted sits 73–140 µS above the circle centre in liquid). The panel shows
   B(f) under G(f) and, since 2026-09-16, the admittance locus as a third pane, with its circle drawn by `ui/admittanceCircle.py`.
3. The spectrum is clipped to `Constants.IMPEDANCE_PANEL_BAND_GAMMA = 3.0` half widths around the
   peak, floored at 5 % and capped at 100 % of the sweep span. Off-resonance samples carry no shape
   information — they collapse onto one point of the locus — and on a damped load they are the ones
   measured deepest in the dynamic-range corner.
4. Optionally the saturation mask (disabled today, §9).
5. One overtone per queue message, 25 fields counted from 0, `[idx, freq, G, B, f_r, Γ, δ, masked_%, f_left, f_right,
   half_level, f_argmax, Γ_hh, fit f_res, fit Γ, fit φ, fit rms, fit G_max (mS), fit G_off (shipped
   frame), fit cost, source (1 = fit), sweeps published by the fit, by the fallback, reason, mode]` — fields 4–5 are the published pair (§7.1), or the
   maximum of G and its half width with the other two methods; field 24 the run's method ("lorentzian", the default, "argmax" or "legacy") —
   converted to numpy on the consumer side once per sweep. The live fit window and the Data View
   draw these numbers and compute nothing.

---

## 11. A worked example, end to end

From [`reference-sweep/g1.txt`](reference-sweep/g1.txt), a **frozen** copy of one acquisition of the fundamental in water (2026-07-28 17:58), kept in
the repository so that this example stays reproducible. The file holds `V_MAG` and `V_PHS` as they enter §3, the attenuator already removed.

⚠️ **Two columns, for two checks.** *Without smoothing* applies §4–§8 directly to the samples of the file: it checks the equations. *As the
instrument does* passes the two voltages through §3 first: it checks the whole chain, and it is what this sweep would publish.

| quantity | without smoothing | as the instrument does |
|---|---|---|
| `min(r)` over the sweep | +1.2597° | +1.3880° |
| baseline of the reading | 83.379° | 86.060° |
| depth → fold (≥ 0.88) | 0.9849 | 0.9839 |
| `δ = −min(r)` | −1.2597° | −1.3880° |
| **sample where `G` is maximum**, of 18 001, from 0 | 12 011 | 12 001 |
| frequency | 4 998 012 Hz | 4 998 002 Hz |
| `V_MAG` | 0.194775 V | 0.194440 V |
| `V_PHS` | 1.769985 V | 1.767668 V |
| reading `r = (1.8 − V_PHS)/0.01` | +3.0015° | +3.2332° |
| corrected phase `φ` | +1.7418° | +1.8452° |
| `M = R17·10^((0.9 − V_MAG)/0.6)` | 783.2069 Ω | 784.2161 Ω |
| `R_q = M·cos φ − R17` | 730.5450 Ω | 731.5094 Ω |
| `X_q = −M·sin φ` | −23.8066 Ω | −25.2512 Ω |
| `G = R_q/(R_q²+X_q²)` | 1.367389 mS | 1.365409 mS |
| baseline of G (mean of the first 100) | 6.4194 µS | 6.9948 µS |
| left crossing, interpolated | 4 997 108.558 Hz | 4 997 108.230 Hz |
| right crossing, interpolated | 4 999 014.806 Hz | 4 999 018.336 Hz |
| **half width at half height** | **953.124 Hz** | **955.053 Hz** |
| D of *Max / half width of G* | 381.40 · 10⁻⁶ | 382.17 · 10⁻⁶ |
| fit: **f_res** | 4 998 022.99 Hz | **4 998 023.32 Hz** |
| fit: **Γ** | 977.87 Hz | **979.25 Hz** |
| fit: φ | +2.20° | +2.16° |
| fit: rms residual / range of G | 1.45 % | 1.46 % |
| **D of the default method** | 391.30 · 10⁻⁶ | **391.86 · 10⁻⁶** |

`δ` is *negative* here: the reading comes down to +1.26° without reaching zero, so the offset that brings the vertex to zero is negative.
Legitimate, and a good test case for another implementation. The angle of the fit is positive, against about −8° in air: the sweep is from another
day than the measurements of §7.1, and its conditions are not documented beyond the medium.

A datalog row is not one sweep: it is the trimmed mean of 8 (§9).

---

## 12. Independent cross-check

`sweep_data/fit_admittance.py` reads the same `g<n>.txt` and fits the same physics **two ways that
share nothing**:

- **FIT 1** — Butterworth–Van Dyke circle on the complex admittance, with `f_s` and `Γ` read off the
  arc geometry by linear least squares (`ψ = −2·arctan x`, `x = (f²−f_s²)/(f·Γ)`, linear in
  `(Γ, f_s²)`), plus a fitted rotation and weights `w = 1/(1+x²)²` derived from the angular
  uncertainty.
- **FIT 2** — Levenberg–Marquardt Lorentzian on `G(f)` with a free linear background.

Their **disagreement is the honest error bar**, and it is the metric to trust when a residual looks
good: on 2026-09-11 in air they agree to 1.2–2.6 ppm on `f_s` and within 2.5 % on `Γ` on n = 1–7,
and FIT 1 is 13 % low on n = 9; in liquid the `f_s` split is 3–18 ppm (92 ppm on the isopropanol
fundamental) and the `Γ` split 0.2–18.5 % ([`handoff-tables.md`](../../research/air-ipa-water-1920-2026-09-11/handoff-tables.md), Table 3). When they diverge by 20 % something is
wrong with the data, not with the fits. The software does not use this script: the live fit window (Tools → Impedance Fit) draws the numbers of the
acquisition process and fits nothing of its own, apart from the guide circle on the locus.

A second, independent implementation of the whole chain is [`qcmchain.py`](../../research/paper/analysis/qcmchain.py), written from the equations
for the manuscript. It reproduces the results of `core/lorentzian.py` on the 45 sweeps of 2026-09-11.

Conventions differ by design and this trips everyone: **this script reports `Γ` as FWHM, the pipeline
reports the HALF width.** `D = FWHM/f_s = 2·HWHM/f_s` is the same number in both.

---

## 13. Superseded, and where to find it

Nothing below is in the code any more. The commits are kept because the reasons still apply.

| What | Why it went |
|---|---|
| `parameters_finder_impedance()`, `_Zabs_Vmag()`, `_G_calc()`, `_B_calc()` | the *approximate* formula, `abs(Z) ≈ R17(10^x − 1)` with the phase read as the phase of `Z_q`. Superseded by the exact inversion, removed in `be89ac3` |
| `_half_bandwidth_G()` | the one-sided width, §8 point 5. Removed in `be89ac3` |
| `_phase_offset_deg()` | the `δ` that makes the locus round, §4.4. Removed on 2026-12-18; `sweep_data/fit_admittance.py` keeps a copy behind `--offset circle` |
| the second, baseline-corrected `V_MAG` | nothing read it, and it must never reach §5 (§2.1). Removed in `9440312` |

---

## 14. If you have to rebuild this from scratch

The order that matters:

1. Undo the attenuator on `V_MAG` (§2.1) with the **derived** constant, never a literal.
2. Keep the absolute `V_MAG`, never the baseline-corrected one (§2.1). Smooth both channels (§3).
3. Convert `V_PHS` to the reading `r`, in degrees, as `(1.8 − V)/0.01` (§4.1).
4. Decide the fold from the depth of the reading, held over two sweeps; with a fold `δ = −min(r)`, without one `δ = 0` (§4.3).
5. Compute `G` from the offset-corrected phase **without** the sign flip; `B` from it **with** the
   flip, and only where a fold exists (§4.4).
6. Invert the divider exactly: `M = R17·10^((V_CP−V_MAG)/0.6)`, `Z_q = M·e^{−jφ} − R17` (§5).
7. Seed: the maximum of `G` (§7) and its two-sided half width, baseline removed, crossings interpolated (§8).
8. Default method: fit the phase-shifted Lorentzian to `G` on ±3 seed-Γ; publish its `f_res` and `Γ` if the gate passes, the seed otherwise;
   count and log the fallback (§7.1).
9. `D = 2Γ/f_res·10⁶`, then the trimmed mean over 8 sweeps (§9).
10. Check both columns of §11, then compare with `fit_admittance.py` on other sweeps (§12).
