# Measurement method

How the software of the branch `impedance-analysis` goes from the two voltages of the AD8302 to the logged frequency and
dissipation. This page is the summary; the reference, with every constant, guard and validation, is [`ALGORITHM.md`](ALGORITHM.md).

The resonance frequency and the dissipation come from the **electrical admittance** of the crystal. The firmware, the sweep and the
serial protocol are the same as on `main`: the difference is in the software only.

## The measuring divider

The crystal impedance $Z_q$ and the resistor $R_{17} = 52.3\ \Omega$ to ground form the measuring
divider, shown in blue in the figure. The AD8302 compares the two ends of the divider, each through a
1 nF DC-blocking capacitor:

- **INPA** reads the node $V_A$ between the crystal and $R_{17}$.
- **INPB** reads the drive voltage $V_{in}$ through the $R_{11}/R_{19}$ attenuator, so it sees
  $V_{in}/K$ with $K = (R_{11}+R_{19})/R_{19} = 10.42$ (20.36 dB).

<p align="center">
  <img src="figures/method/measurement_circuit.svg"
       alt="Measurement circuit after the openQCM NEXT schematic: the DDS drive reaches QCM_IN through R7, C7 and R37; the quartz sensor on connector J2 returns through R38 and R12 to the node V_A, loaded by R17 = 52.3 Ω to ground; the AD8302 reads V_A on INPA through C11 and QCM_IN on INPB through the R11/R19 attenuator and C19; its V_MAG and V_PHS outputs reach the Teensy 4.0 pins A9 and A3 through two LM7301 stages of gain 2 and 1.5"
       width="900">
</p>

The circuit is drawn after [`docs/schematic/openQCM_NEXT_A4.pdf`](../schematic/openQCM_NEXT_A4.pdf)
(rev. 3.0). The board of the measurements differs only in the DDS clock, 125 MHz: as-built sheet, KiCad project and
netlist in [`docs/schematic/`](../schematic/README.md).

## AD8302 output characteristics

The AD8302 works in measurement mode: VMAG is tied to MSET and VPHS to PSET. Its two outputs are then
(Analog Devices, *AD8302 LF–2.7 GHz RF/IF Gain and Phase Detector*, rev. B, eq. 8a and 9;
[`docs/datasheet/ad8302.pdf`](../datasheet/ad8302.pdf)):

$$
V_{MAG} = 30\ \text{mV/dB} \cdot 20\log_{10}\left(\frac{V_{INPA}}{V_{INPB}}\right) + V_{CP}
$$

$$
V_{PHS} = -10\ \text{mV/deg} \cdot \left(|\phi_{meas}| - 90^\circ\right) + V_{CP}
$$

Here $V_{CP} = 0.9\ \text{V}$ is the centre point, and $\phi_{meas}$ is the phase difference between the
two inputs. The phase output gives only its **absolute value**.

The two outputs reach the 12-bit ADC of the Teensy 4.0 (3.3 V) through two non-inverting stages: ×2 on
V_MAG (pin A9) and ×1.5 on V_PHS (pin A3). The firmware averages 500 readings per channel at each
frequency point (since `0.1.5d` the two sums restart from zero at every point; up to `0.1.5c` each
point carried 1/500 of the previous one, +0.2 % on the counts). The sweep advances in 1 Hz steps, which the
DDS follows within 0.015 Hz since `0.1.5e`; up to `0.1.5d` a rounding in the firmware made the real step
uneven, up to 3.73 Hz on the 7th and 9th overtones. The software converts the counts back
to the detector's voltages and removes the attenuator from V_MAG:

$$
V_{MAG} = \frac{3.3}{4096}\,\frac{N_{MAG}}{2} - 0.6\log_{10}K,
\qquad
V_{PHS} = \frac{3.3}{4096}\,\frac{N_{PHS}}{1.5}
$$

The attenuator term is $0.6\log_{10}K = 0.61069\ \text{V}$. Both channels are then smoothed with a
Savitzky–Golay filter (51 points, order 3) and resampled on a 1 Hz grid.

## Transfer function

The divider's transfer function is

$$
H = \frac{V_A}{V_{in}} = \frac{R_{17}}{Z_q + R_{17}}
$$

Once V_MAG is corrected for the attenuator, the AD8302 measures:

- $|H|^{-1} = |Z_q + R_{17}|\,/\,R_{17}$
- $\angle H = -\angle(Z_q + R_{17})$, as an absolute value

## Exact calculation procedure

**Step 1: extract $|Z_q + R_{17}|$ from V_MAG.** From the magnitude law, $V_{MAG} = V_{CP} + 0.6\log_{10}|H|$,
so

$$
M = |Z_q + R_{17}| = R_{17} \cdot 10^{\frac{V_{CP} - V_{MAG}}{0.6}}
$$

The 0.6 is 20 × 30 mV/dB, the detector's volts per decade. It is not the attenuator.

**Step 2: extract the phase from V_PHS.** The reading is

$$
\phi_{meas} = \frac{V_{CP} - V_{PHS}}{0.01} + 90^\circ \quad \text{[degrees]}
$$

This is the magnitude of the phase of $H$, read with an offset of the channel:
$\phi_{meas} = |\phi| - \delta$. The phase $\phi$ is rebuilt in two steps:

- **Offset.** In air the phase crosses zero at resonance, and the reading folds into a V. At the vertex
  $\phi_{meas} = -\delta$, so the offset is measured on every sweep, $\delta = -\min\phi_{meas}$, and
  $|\phi| = \phi_{meas} + \delta$.
- **Sign.** The sign of $\phi$ is inverted beyond the vertex.

A fold is accepted only when the reading comes down at least 88 % of the way from its off-resonance
baseline to zero, close to the resonance. On a damped load (liquid, higher overtones) the phase never crosses
zero, and the reading is used as it is. $G$ is even in the sign of $\phi$, so only the offset matters to it. The
sign matters only to $B$.

**Step 3: reconstruct $Z_q$.** Since $Z_q + R_{17} = M\,e^{-j\phi}$:

$$
R_q = M\cos\phi - R_{17}, \qquad X_q = -M\sin\phi
$$

Here $R_q$ is the resistance (real part of $Z_q$) and $X_q$ the reactance (imaginary part).

**Step 4: calculate the conductance.** $Y_q = 1/Z_q = G + jB$, with

$$
G = \frac{R_q}{R_q^2 + X_q^2}, \qquad B = \frac{-X_q}{R_q^2 + X_q^2}
$$

**Compact formula:**

$$
\boxed{G = \frac{M\cos\phi - R_{17}}{(M\cos\phi - R_{17})^2 + (M\sin\phi)^2}}
$$

where:

- $M = 52.3 \cdot 10^{(0.9 - V_{MAG})/0.6}$, with V_MAG corrected for the attenuator;
- $\phi = (0.9 - V_{PHS})/0.01 + 90^\circ + \delta$, converted to radians.

The conductance is the quantity of interest. In the Butterworth–Van Dyke model, the real part of the
motional admittance is a Lorentzian centred on the series resonance, and the locus of $Y$ is a circle
that the parallel capacitance $C_0$ only translates. Neither property holds for the magnitude channel.
Its peak lies between the series and parallel resonances and moves with $C_0$.

## Maximum and half width of the conductance

These are the values of the method *Max / half width of G*, and the starting point and fallback of the default method.

The terms and the definition of D follow Johannsmann, Langhoff and Leppin, *Sensors* **2021**, 21,
3490, §2. The paper writes the complex resonance frequency as $\tilde f = f_{res} + i\Gamma$.

- **Resonance frequency** $f_{res}$ is the frequency of the maximum of $G(f)$. The grid is 1 Hz,
  after Savitzky–Golay smoothing.
- **Half bandwidth** $\Gamma$ is the half width at half height of $G(f)$. It is measured two-sided,
  $\Gamma = (f_{right} - f_{left})/2$, above an off-resonance baseline, with both crossings
  interpolated between samples.
- **Dissipation** is the dissipation factor $D = Q^{-1} = 2\Gamma / f_{res}$, logged in units of
  $10^{-6}$. It is not the −0.3 dB magnitude width that `main` logs, so the Dissipation columns of the
  two branches are not comparable.

<p align="center">
  <img src="figures/method/conductance_measured_sweep.svg"
       alt="Measured conductance G(f) of the 5th overtone in air: the resonance frequency at the maximum of G and the full width 2Γ at half height; beside it the admittance locus B versus G, a circle to 1.2 percent of its radius"
       width="900">
</p>

*5th overtone in air, board 1920, 2026-09-11, processed by the chain above. The dashed circle is fitted
on the ±3Γ core, as a guide only. The peak is skewed: this is the rotation that the phase-shifted
Lorentzian below models. Reproduced by
[`make_conductance_figure.py`](figures/method/make_conductance_figure.py), which
first checks the chain against the worked example of `ALGORITHM.md` §11.*

## The phase-shifted Lorentzian: the default method

On this instrument the conductance peak is a complex Lorentzian rotated by an angle $\varphi$. The
angle grows in magnitude from about −8° at 5 MHz to about −28° at 45 MHz, on the two instruments measured. It depends
mainly on the frequency and little on the load, but it is not a constant: it is fitted on every sweep. This
rotation moves the maximum of $G$ to $f_{res} + \Gamma\tan(\varphi/2)$: a few hertz in air, up to several
hundred hertz in liquid.

The default method fits the real part of the rotated Lorentzian (Johannsmann *et al.* 2021,
eq. 3) to $G$ alone, with five free parameters ($G_{max}$, $f_{res}$, $\Gamma$, $\varphi$, $G_{off}$):

$$
G(f) = G_{max}\,\frac{\Gamma\,(\Gamma\cos\varphi - \Delta\sin\varphi)}{\Delta^2 + \Gamma^2} + G_{off},
\qquad \Delta = f_{res} - f
$$

- **Fit:** the window is ±3Γ around the maximum of $G$, which with the half width is also the seed of the fit.
- **Gate:** each fit must pass checks on the rms residual, $|\varphi|$ and the fitted Γ. A sweep that
  fails publishes the maximum and the half width of $G$ instead. Every such fallback is counted and logged.

## From the sweep to the logged value

One sweep gives one $f_{res}$ and one $\Gamma$, and from them $D = 2\Gamma/f_{res}$. The logged values are the trimmed mean of the last 8
sweeps of each overtone, the lowest and the highest left out. The mean frequency is also the centre of the next sweep, so the window
follows the resonance.

## The three methods and their datalogs

A multiscan or single-mode run measures F and D with one of three methods, chosen in the **Measurement method**
drop-down of the Measurement Setup before START and locked during the run:

| Method | F and D | Datalog |
|---|---|---|
| **PS Lorentzian fit** (default) | the phase-shifted Lorentzian, fitted to G; the maximum of G as fallback | `<ts>_multi.csv` |
| **Max / half width of G** | the maximum of G and the two-sided half width at half height | `<ts>_multi_max.csv` |
| **Legacy (amplitude)** | the method of `main`: maximum of the amplitude and its −0.3 dB band; D = band / F, in ppm | `<ts>_multi_legacy.csv` |

The three datalogs are not comparable with each other. A legacy D is the number `main` logs. In single mode the datalogs are `<ts>_F<n>.csv`, `<ts>_F<n>_max.csv`
and `<ts>_F<n>_legacy.csv`, with n = 1, 3, 5, 7, 9.

Columns, units and what older files hold: [`DATA_FORMAT_datalog.md`](../../software/docs/DATA_FORMAT_datalog.md).

## How well it agrees with theory

On overtones 3–9 of two instruments, the shifts of the phase-shifted Lorentzian in water are within −1…+13 % (frequency) and −4…+9 %
(half bandwidth) of the Kanazawa–Gordon relation. With the maximum of $G$ the bandwidth is as good, −7…+6 %, but the frequency shift is
20–36 % too large. This is a consistency check, without a reference impedance analyser and with the temperature of the liquid not measured.
Data, uncertainties and limits: [manuscript](../../research/paper/arxiv/main.pdf).
