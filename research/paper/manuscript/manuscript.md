---
title: "QCM impedance analysis with a DDS and a gain–phase detector: admittance reconstruction, overtone frequency and dissipation validated in Newtonian liquids"
author:
  - "openQCM NEXT impedance-analysis working group (author list to be finalised)"
date: "Draft v0.4 — 2026-12-21"
abstract: |
  A quartz crystal microbalance (QCM) reports frequency and dissipation on several overtones, and the dissipation normally requires an impedance analyser or a ring-down instrument. We show that a compact open-source instrument, which excites the crystal with a direct digital synthesiser (DDS) in a resistive divider and reads it with a scalar gain–phase detector, provides both quantities on the overtones without added hardware. The two detector outputs are inverted exactly into the complex admittance of the crystal, whose conductance needs only the unsigned phase that the detector returns. A fit of the phase-shifted Lorentzian to the conductance yields the resonance frequency and the half-bandwidth. The fitted phase rotation, a property of the electronics, explains in closed form why the simpler conductance-maximum estimator overestimates the frequency shift while reading the bandwidth correctly. On overtones 3–9 of two instruments, the shifts measured in water, isopropanol and aqueous glucose solutions follow the Kanazawa–Gordon relation: equal frequency and bandwidth shifts, $\sqrt n$ scaling, and proportionality to the tabulated $\sqrt{\rho\eta}$ of the liquids, with residual deviations of a few percent that are common to all the liquids of an instrument. Raw data and analysis code are released.
keywords: [quartz crystal microbalance, QCM-D, dissipation, overtones, impedance analysis, AD8302, gain-phase detector, direct digital synthesis, phase-shifted Lorentzian, Kanazawa–Gordon, open-source instrumentation]
bibliography: ../literature/references.bib
---

# 1. Introduction

A quartz crystal microbalance (QCM) is an AT-cut quartz disc driven in thickness-shear resonance at a fundamental frequency, typically 5 MHz, and at its odd overtones $n$ = 3, 5, 7, … . Whatever is coupled to its surface shifts the resonance: a rigid film lowers the frequency in proportion to its mass [@Sauerbrey1959], a liquid lowers it and also damps it by an amount set by the product of its density and viscosity [@KanazawaGordon1985AC], and soft layers do both in proportions fixed by their mechanical properties [@Johannsmann2021]. The QCM therefore reports two numbers per overtone, the shift of the resonance frequency $\Delta f$ and the shift of the half-bandwidth $\Delta\Gamma$, or of the dissipation $D = 2\Gamma/f_\mathrm{res}$. The second is what separates a rigid film from a viscoelastic one and a Newtonian liquid from a structured one, and it is what an oscillator circuit does not provide [@Arnau2008; @RodriguezPardo2004]. Measuring it requires either a ring-down instrument [@Rodahl1995] or an impedance analyser fitted on the admittance trace [@Martin1991; @Johannsmann2021; @JohannsmannReviakine2024]: bench instruments.

Compact sweep-based instruments excite the crystal with a direct digital synthesiser (DDS) and read it with a scalar detector. The open-source openQCM NEXT [@openQCMNEXT] places the crystal in a resistive divider and reads it with an AD8302 gain/phase detector [@AD8302Datasheet], whose outputs are the logarithmic amplitude ratio and the *modulus* of the phase difference of its inputs. Its software reads the resonance as the maximum of the magnitude and the dissipation as its width a fixed number of decibels below it. The magnitude of a divider transfer function is not the conductance of the crystal, and in liquid this reading overshoots the Kanazawa–Gordon frequency shift by more than half on the overtones (SI S8). The phase channel, which would make a vector measurement possible, has been left unused, because its sign is lost, its output folds at zero and it carries an offset; derivatives of the instrument replaced the detector by a logarithmic amplifier [@Horst2022] or by a vector network analyser [@Munoz2023; @Hardware2026NanoVNA].

We show that this is not necessary. The two detector outputs, inverted exactly through the known divider, give the complex admittance of the crystal, and its conductance needs only the unsigned phase. A fit of the phase-shifted Lorentzian of Johannsmann et al. [@Johannsmann2015; @Leppin2020; @Johannsmann2021] to the conductance then yields the frequency and the half-bandwidth of each overtone, and these follow the Kanazawa–Gordon response of Newtonian liquids on overtones 3–9, on two instruments, in water, isopropanol and glucose solutions. Neither the fit function nor the hardware is new: the phase-shifted Lorentzian is also the background-phase model of microwave-resonator circle fits [@Gao2008; @PetersanAnlage1998; @Khalil2012; @Probst2015], the AD8302 reads complex impedances through a known resistor in bioimpedance spectroscopy [@Yang2006Bioimpedance; @Mohamadou2018; @Zompanti2026], its sign ambiguity has been resolved in hardware with a quadrature reference [@McDermott2004; @Grossmann2016; @Mlynek2017], it has displayed $\lvert Z\rvert$ and phase of a QCM in air [@Sakti2019], and a sampled divider has been inverted to fit the Butterworth–Van Dyke model on the fundamental [@Burda2022a; @Burda2022b]. To our knowledge the inversion of a scalar gain/phase detector to $G + jB$ on a resonator, and a quantitative multi-overtone comparison with Kanazawa–Gordon on this class of instrument, have not been reported (Table 1; full table in SI S1).

The contributions are three. (i) The complex admittance of the crystal, reconstructed exactly from the two scalar detector outputs, with the conductance independent of the sign of the phase (Section 2.2). (ii) Frequency and half-bandwidth from the phase-shifted Lorentzian, and the closed-form bias $\Gamma\tan(\varphi/2)$ that explains the frequency error of the simpler conductance-maximum estimator (Sections 2.3 and 3.2). (iii) A validation against the three properties of the Kanazawa–Gordon relation — equal frequency and bandwidth shifts, $\sqrt n$ scaling, proportionality to $\sqrt{\rho\eta}$ — with tabulated liquid constants, on two instruments (Sections 3.3 and 3.4).

**Table 1.** Interrogation schemes for QCM in liquid and the method of this work; the full table, with the verification grade of every entry, is in SI S1.

| system | architecture | complex $Y$ | estimator | liquid validation against KG |
|---|---|---|---|---|
| ring-down QCM-D [@Rodahl1995; @Dixon2008] | drive switched off, decay captured | no (time domain) | damped-sinusoid fit | water and many liquids (vendor); overtones |
| impedance analyser or multi-tone lock-in [@Johannsmann2021; @Leppin2020] | bench analyser or 32-tone comb | yes, vector | phase-shifted Lorentzian on $G$ and $B$ | water and solvent mixtures, $n$ = 3–9 |
| PC virtual impedance analyser [@Burda2022a; @Burda2022b] | USB DAC/ADC, reference-resistor divider | yes, from the divider | BVD fits | KG cited, no numeric comparison; fundamental only |
| DDS + AD8302 on a QCM [@Sakti2019] | AD9910 DDS, series resistor, AD8302 | partly: $\lvert Z\rvert$ and phase | $\lvert Z\rvert$ minimum, zero-phase crossing | none (air only) |
| openQCM-derived open hardware [@Horst2022] | AD9851 DDS, AD8310 log amplifier | no (amplitude only) | spline, peak and width | qualitative; to $n$ = 5 in water |
| VNA-based low-cost QCM-D [@Munoz2023; @Hardware2026NanoVNA] | DG8SAQ VNWA / NanoVNA-H | yes ($S_{11}$) | maximum of $G$, FWHM | KG cited only; one harmonic at a time |
| openQCM NEXT, published software [@openQCMNEXT; @openQCMDissipationPost2025] | AD9851 DDS, 52.3 Ω divider, AD8302 | no (phase acquired, not used) | magnitude maximum, fixed-cut-off width | vendor data; $n$ = 1–9 |
| **this work** | the row above, no hardware added | yes, exact divider inversion | phase-shifted Lorentzian on $G$ | water, isopropanol, glucose; KG-1/2/3; two instruments; $n$ = 1–9 |

# 2. Materials and Methods

## 2.1 Instrument

The instrument is the openQCM NEXT [@openQCMNEXT], low-cost open-source electronics used without added hardware (Fig. 1; bill of materials in SI S12). An AD9851 direct digital synthesiser, clocked at 125 MHz and followed by an LC reconstruction filter and a driver, excites a 5 MHz AT-cut crystal (14 mm blank, gold electrodes) on the fundamental and on the overtones $n$ = 3, 5, 7 and 9 (5–45 MHz). The crystal is the series element of a voltage divider loaded by $R_{17} = 52.3\ \Omega$ to ground. An AD8302 gain/phase detector compares the node across $R_{17}$ (input A) with the drive, which reaches input B through a resistive attenuator of ratio $K = (R_{11}+R_{19})/R_{19} = 10.419$. Its two outputs are digitised by the 12-bit ADC of a Teensy 4.0, which averages 500 readings per frequency point. Each overtone is swept over −12/+6 kHz around its previous resonance in 18 001 steps of 1 Hz, in about 1.8 s; a Peltier element holds the sensor at 25 °C.

![Fig. 1. Measurement circuit: the crystal in a divider with $R_{17}$, read by the AD8302 gain/phase detector (drawn after the openQCM NEXT schematic; the measuring divider in blue).](../figures_v2/fig01_measurement_circuit.svg)

## 2.2 Complex-admittance reconstruction

The detector does not return the admittance of the crystal: it returns the logarithm of the ratio of its input amplitudes and the *modulus* of their phase difference. With $V_\mathrm{CP} = 0.900$ V [@AD8302Datasheet],

$$V_\mathrm{MAG} = V_\mathrm{CP} + 0.600\ \mathrm{V}\cdot\log_{10}\frac{|V_\mathrm{INPA}|}{|V_\mathrm{INPB}|},\qquad V_\mathrm{PHS} = V_\mathrm{CP} - 0.010\ \mathrm{V}/^\circ\cdot\left(|\angle V_\mathrm{INPA} - \angle V_\mathrm{INPB}| - 90^\circ\right), \tag{1}$$

and $V_\mathrm{INPA}/V_\mathrm{INPB} = K\,H$, where $H(f) = R_{17}/(Z_\mathrm{el}(f) + R_{17})$ is the divider transfer function and $Z_\mathrm{el} = R_\mathrm{el} + jX_\mathrm{el}$ the electrical impedance of the crystal. The raw readings (Fig. 2a,b) cannot be used directly: the magnitude peaks between the series and the parallel resonance, and the phase reading folds at zero in air and stays tens of degrees above it in liquid.

Because the divider is known, the inversion is exact. With the attenuator removed from the magnitude output (SI S3) and $Z_\mathrm{el} + R_{17} = Me^{-j\phi}$, $\phi = \angle H$,

$$M \equiv |Z_\mathrm{el} + R_{17}| = R_{17}\,10^{(V_\mathrm{CP} - V_\mathrm{MAG})/0.6},\qquad R_\mathrm{el} = M\cos\phi - R_{17},\qquad X_\mathrm{el} = -M\sin\phi, \tag{2}$$

$$G = \frac{M\cos\phi - R_{17}}{(M\cos\phi - R_{17})^2 + (M\sin\phi)^2},\qquad B = \frac{M\sin\phi}{(M\cos\phi - R_{17})^2 + (M\sin\phi)^2}. \tag{3}$$

Equations (2)–(3) were derived independently of the instrument code and agree with it to machine precision. The resonance frequency and the bandwidth depend on the *shape* of $G(f)$ and tolerate errors of a few percent on the magnitude scale; the motional resistance does not (SI S6).

**The unsigned phase.** The conductance (3) depends on $\phi$ only through $\cos\phi$ and $\sin^2\phi$: it is even in the sign of the phase, so $G(f)$, and with it $f_\mathrm{res}$ and Γ, needs only the modulus that the detector returns. The susceptance needs the sign. The reading in degrees, $r = (1.8\ \mathrm{V} - V_\mathrm{PHS})/0.010$ V, follows $r(f) = |\phi(f) + \phi_b| - \delta$, with $\phi_b$ a phase of the board inside the modulus and $\delta$ an offset of the channel outside it. In air the argument crosses zero near the series resonance and the reading folds (Fig. 2a): the vertex of the fold measures $\delta$, and negating the branch past it restores the sign. In liquid the static capacitance keeps the phase away from zero (Fig. 2b), there is no fold, and the reading is used as it is, with $\phi_b - \delta$ left in it. The instrument decides between the two cases from the depth and position of the minimum of the reading (SI S3). An offset is not harmless — $G(\phi + \delta) \ne G(\phi)$ distorts the peak — and on damped loads it is absorbed by the rotation angle of Section 2.3. Both channels are smoothed before the inversion (SI S3).

## 2.3 Phase-shifted Lorentzian and the bias of the conductance maximum

Near resonance the motional admittance is $Y_m \propto 1/(\Gamma - j\Delta)$, with $\Delta = f_\mathrm{res} - f$ [@Johannsmann2021]. Any phase error of the chain that multiplies the admittance by $e^{j\varphi}$ rotates the resonance circle, and the conductance becomes

$$G(f) = A\,\frac{\Gamma\cos\varphi - \Delta\sin\varphi}{\Delta^2 + \Gamma^2} + G_\mathrm{off}, \tag{4}$$

the real part of the phase-shifted Lorentzian of Johannsmann et al. [@Johannsmann2021, Eq. 13] (as printed there the $G$ line carries $+\Delta\sin\varphi$; on $G$ alone the two conventions differ only in the sign of $\varphi$, SI S4). The amplitude $A$ is not the peak height, which is $(A/\Gamma)\cos^2(\varphi/2)$ above $G_\mathrm{off}$. The dispersive term is antisymmetric about $f_\mathrm{res}$ and skews the peak. The simplest estimator takes $f_{G\max}$, the frequency at which $G$ is maximum, and the half-height half-width $\Gamma_\mathrm{hh}$; it is exact for $\varphi = 0$. For a rotated resonance, setting $dG/d\Delta = 0$ and solving for the half-height crossings gives its biases in closed form (SI S4):

$$f_{G\max} = f_\mathrm{res} + \Gamma\tan\frac{\varphi}{2},\qquad \Gamma_\mathrm{hh} = \Gamma\sqrt{1 + 2\tan^2\frac{\varphi}{2}}. \tag{5}$$

The frequency bias is first order in $\varphi$ and the width bias second order: with angles up to 32° in magnitude, as found here, the maximum is displaced by up to 0.29 Γ while the half-height width is too wide by at most 8 %. The conductance maximum is therefore a poor frequency estimator and a fair bandwidth estimator on this class of instrument.

The five parameters $f_\mathrm{res}$, Γ, $\varphi$, $A$ and $G_\mathrm{off}$ of Eq. (4) are fitted to $G(f)$ by Levenberg–Marquardt on $|f - f_{G\max}| \le 3\Gamma_\mathrm{hh}$, starting from the simple estimator and $\varphi = 0$. A fit that fails a plausibility gate falls back to the simple estimator; the gate never fired on the data of this work (SI S5). The dissipation factor $D = 2\Gamma/f_\mathrm{res}$ is reported by the instrument alongside.

## 2.4 Kanazawa–Gordon relation and test criteria

The small-load approximation (SLA) relates the complex frequency shift $\Delta\tilde f = \Delta f + i\Delta\Gamma$ of a thickness-shear resonator to the load impedance $\tilde Z_L$ at its surface, normalised to the acoustic impedance of quartz $Z_q = \sqrt{\rho_q\mu_q}$ [@Johannsmann2008; @Johannsmann2015; @Johannsmann2021]:

$$\frac{\Delta\tilde f}{f_F} = \frac{i}{\pi Z_q}\,\tilde Z_L(\omega), \tag{6}$$

with $f_F$ the fundamental frequency, $\rho_q$ and $\mu_q$ the density and shear modulus of quartz, and the time dependence $\exp(i\omega t)$. Equation (6) holds for $|\tilde Z_L| \ll Z_q$ and is applied overtone by overtone, with $\omega = 2\pi n f_F$ in the load impedance and $f_F$ in the normalisation [@Johannsmann2021] (SI S2). A semi-infinite Newtonian liquid of density $\rho_L$ and viscosity $\eta_L$ presents $\tilde Z_L = \sqrt{i\omega\rho_L\eta_L} = (1+i)\sqrt{\pi n f_F\rho_L\eta_L}$, so that

$$\Delta f_n + i\Delta\Gamma_n = \frac{f_F}{\pi Z_q}(i - 1)\sqrt{\pi n f_F\rho_L\eta_L}, \tag{7}$$

whose real and imaginary parts are the Kanazawa–Gordon (KG) relation [@KanazawaGordon1985AC; @KanazawaGordon1985ACA] extended to the overtones:

$$\Delta f_n = -\sqrt n\,f_F^{3/2}\sqrt{\frac{\rho_L\eta_L}{\pi\rho_q\mu_q}},\qquad \Delta\Gamma_n = -\Delta f_n. \tag{8}$$

Equation (8) has three properties, which we use as complementary tests:

- **KG-1.** $\Delta\Gamma_n/(-\Delta f_n) = 1$ on every overtone and for every Newtonian liquid. It needs no liquid constants and no temperature.
- **KG-2.** Both shifts scale as $\sqrt n$: $\Delta f_n/n$ and $\Delta\Gamma_n/n$ fall with a log–log slope of $-1/2$ against $n$.
- **KG-3.** Both shifts are proportional to $\sqrt{\rho_L\eta_L}$. Between two liquids the coefficient cancels and the ratio of the shifts is the ratio of $\sqrt{\rho\eta}$, a test that does not depend on the scale of the instrument.

With $\rho_q = 2648$ kg m⁻³, $\mu_q = 2.947\times10^{10}$ Pa [@Johannsmann2021] and $f_F = 5.0046$ MHz the coefficient is 715 Hz per $\sqrt n$ per unit of $\sqrt{\rho_L\eta_L}$ (kg m⁻² s⁻¹ᐟ²). For water at 25 °C (997.05 kg m⁻³, 0.890 mPa s [@NISTWebBookWater]) this gives $\Delta f_n = -673.6\sqrt n$ Hz, for isopropanol (781.0 kg m⁻³, 2.038 mPa s) $-902.1\sqrt n$ Hz. The absolute predictions depend on the temperature of the liquid by 1.2–1.6 %/K; KG-1, KG-2 and the ratios between liquids are insensitive to it (SI S2).

## 2.5 Experiments and data processing

Two openQCM NEXT instruments, each with its own 5 MHz crystal, were used. The first measured air, deionised water and isopropanol in sequence, with the sensor at 25.00 °C. The second measured air, deionised water and glucose 5, 7.5 and 10 % w/v in sequence, with the sensor at 24.95–25.02 °C. The 5 and 10 % w/v solutions were commercial glucose solutions for infusion and the 7.5 % solution a 1:1 mix of the two by volume. Each liquid was poured onto the sensor at room temperature; the temperature of the liquid was not measured. On each plateau three raw sweep sets of all five overtones were saved, 45 sweeps on the first instrument and 75 on the second.

Two estimators run on the same smoothed $G(f)$: the conductance maximum with its half-height width (A) and the phase-shifted Lorentzian (P); the quantity of the production software, read on the magnitude channel, is in SI S8. Plateau values are the mean of the three sweeps; shifts are liquid minus air of the same instrument and estimator, with the replica standard deviations added in quadrature. KG-1 is tested by $\Delta\Gamma_n/(-\Delta f_n)$; KG-2 by the log–log slope of $-\Delta f_n/n$ and $\Delta\Gamma_n/n$ against $n$ on overtones 3–9; the absolute level by the relative errors $\epsilon_f = \Delta f_n/\Delta f_{n,\mathrm{KG}} - 1$ and $\epsilon_\Gamma = \Delta\Gamma_n/\Delta\Gamma_{n,\mathrm{KG}} - 1$ against Eq. (8) with the measured air fundamental. KG-3 is tested by the ratio of each liquid shift to the water shift of the same instrument at the same overtone, $R_{f,n} = \Delta f_{n,\mathrm{liq}}/\Delta f_{n,w}$ and $R_{\Gamma,n} = \Delta\Gamma_{n,\mathrm{liq}}/\Delta\Gamma_{n,w}$, against the tabulated $\sqrt{\rho\eta}/\sqrt{\rho\eta}_w$: 1.339 for isopropanol, and 1.078, 1.121 and 1.167 for glucose 5, 7.5 and 10 % w/v from the density and viscosity of aqueous D-glucose [@CRC84] (SI S9). In these ratios the instrument scale and the air reference cancel. The as-acquired values are reported; a carry-over of the firmware changes $f_\mathrm{res}$ by at most 2 Hz on 115 of 120 sweeps (SI S7).

# 3. Results

Summary ranges refer to overtones 3–9. The fundamental is shown in the figures (grey band) but excluded from the ranges: as is customary, it is the overtone most sensitive to the mounting of the crystal, and on one of the two sensors its bandwidth already departs from the others in air (SI S5).

## 3.1 Reconstructed admittance and fit

The inversion turns the two detector outputs into a conductance and a susceptance of the expected form (Fig. 2c,d): on the 5th overtone, a resonance of 100 Hz half-width and 10 mS peak in air, and of 1.6 kHz and 0.85 mS in water. The phase-shifted Lorentzian describes the conductance with an rms residual of 0.15–0.8 % of its range in liquid and 1–3 % in air, where the rounded fold of the phase channel sits under the narrow peak (Fig. 3).

![Fig. 2. Raw readings and reconstructed admittance, 5th overtone in air (left) and in water (right). (a, b) The two detector outputs as written by the instrument: $V_\mathrm{MAG}$ (left axis, attenuator removed) and $V_\mathrm{PHS}$ (right axis; dashed, 1.8 V, i.e. zero phase difference). (c, d) Conductance $G$ and susceptance $B$ reconstructed from the same sweeps by Eqs. (2)–(3).](../figures_v2/fig02_raw_admittance.png)

![Fig. 3. Phase-shifted Lorentzian fit of the reconstructed conductance, 5th overtone in air (a) and in water (b): $G$ (dots), fit of Eq. (4) (solid), $f_\mathrm{res}$ (solid vertical) and maximum of $G$ (dotted). Circles: $f_\mathrm{res} \pm \Gamma$ on the fitted curve, at unequal heights because of the rotation; arrow, $2\Gamma$. Dashed: half-height width of $G$, $2\Gamma_\mathrm{hh}$, with the baseline of the first samples of the sweep. Below, the residual in percent of the range of $G$.](../figures_v2/fig03_psl_fit.png)

## 3.2 The rotation accounts for the error of the conductance maximum

The displacement of the conductance maximum from the resonance is the one that Eq. (5) predicts for a resonance rotated by $\varphi$. Figure 4 plots the measured $(f_{G\max} - f_\mathrm{res})/\Gamma$ against $\tan(\varphi/2)$, with Γ and φ from the fit of the same sweep, for all 120 sweeps in air and in five liquids: the points lie on the identity line, with a residual within ±0.05 Γ in liquid and at most 0.12 Γ on the narrow air peaks, where the rounded fold sits under the maximum. With $\varphi < 0$ the maximum lies below the resonance, by up to a quarter of the half-bandwidth.

The half-height width behaves differently because two biases of opposite sign meet: Eq. (5) makes it 0.5–6 % too wide, and in liquid the baseline taken at the edge of the sweep sits on the skirt of the broadened peak and narrows it by a similar amount (Fig. 3b; SI Fig. S10). The improvement brought by the fit is therefore expected in frequency, not in bandwidth.

![Fig. 4. Displacement of the conductance maximum from the fitted resonance, in units of the fitted half-bandwidth, against $\tan(\varphi/2)$ from the fit of the same sweep; identity line: Eq. (5). Each point is one sweep of one overtone (45 sweeps of the first instrument, filled; 75 of the second, open), coloured by medium. Below, the residual in units of Γ.](../figures_v2/fig04_psl_bias.png){width=0.55}

## 3.3 Estimators in water

Both instruments give flat plateaus whose shifts grow with the overtone order (Fig. 5). Figure 6 compares the two estimators on the water shift. The maximum of the reconstructed conductance reads the bandwidth shift within −7…+6 % of the Kanazawa–Gordon value, but overestimates the frequency shift by 20–36 % on every overtone, so the ratio $\Delta\Gamma_n/(-\Delta f_n)$ falls to 0.71–0.85. The phase-shifted Lorentzian removes most of the frequency excess (−1…+13 %), leaves the bandwidth essentially unchanged (−4…+9 %), and brings the ratio to 0.86–1.01 (per-overtone values in SI Tables S2 and S4). The error is nearly flat in $n$, which is the $\sqrt n$ scaling of KG-2.

The two instruments, each with its own crystal, agree on the water shifts to within 12 % in frequency and 10 % in bandwidth, the second being systematically more loaded in frequency (SI Table S6). The difference exceeds the replica scatter by far and is therefore instrumental (Section 4).

![Fig. 5. Frequency shift $\Delta f_n/n$ (top) and half-bandwidth shift $\Delta\Gamma_n/n$ (bottom) against time, relative to air, for the first instrument (left: air, water, isopropanol; 45 sweeps) and the second (right: air, water, glucose 5, 7.5 and 10 % w/v; 75 sweeps); phase-shifted Lorentzian. Lines join successive saved sweeps of each overtone as guides to the eye; shading marks the liquid plateaus.](../figures_v2/fig05_time_traces.png)

![Fig. 6. Water shifts of the two estimators, first instrument (a) and second instrument (b). Top: relative error against the Kanazawa–Gordon prediction for water at 25 °C of the frequency shift (blue) and of the half-bandwidth shift (brown). Bottom: $\Delta\Gamma_n/(-\Delta f_n)$; dashed line, unity. Open triangles and dashed lines: maximum of the conductance with half-height width (A); filled circles and solid lines: phase-shifted Lorentzian (P). Error bars: replica scatter. Grey band: the fundamental, excluded from the summary ranges.](../figures_v2/fig06_water_estimators.png)

## 3.4 Kanazawa–Gordon validation

With the fit, the three tests hold in all the liquids of both instruments (Fig. 7). The Newtonian ratio $\Delta\Gamma_n/(-\Delta f_n)$ stays between 0.86 and 1.02 on overtones 3–9 (KG-1, Fig. 7a,b). Its overtone pattern is the same for all the liquids of an instrument — lowest at $n = 7$ on the first, a zig-zag common to water and the three glucose solutions within ±0.02 on the second — and is therefore a property of the instrument, not of the liquid. The shifts scale as $\sqrt n$ in every liquid, with log–log slopes between −0.45 and −0.62 against the expected −0.5 (KG-2; SI Table S5).

The ratios to water reproduce the tabulated $\sqrt{\rho\eta}$ (KG-3, Fig. 7c). For isopropanol, whose $\sqrt{\rho\eta}$ is 1.339 times that of water, the measured ratio is 1.29–1.35 in frequency and 1.29–1.41 in bandwidth, i.e. within 4 % and 5 %; the absolute shifts of both liquids are within −4…+9 % of Eq. (8). The glucose series tests small steps of the liquid constants: both ratios grow with the concentration on every overtone and follow the prediction, but stay below it, on average over $n$ = 3–9 by 3.0–4.0 % in frequency and 1.7–2.0 % in bandwidth (SI Table S12). The deviation depends on the overtone and has the same form at the three concentrations: the bandwidth agrees within ±2 % on $n$ = 7 and 9 and is 3–5 % low on $n$ = 3 and 5. Neither the reference, which an independent compilation confirms to 0.3 % [@Bredee1940; @NBS1916], nor the temperature, to which this ratio is sensitive by about 0.1 %/K, accounts for a deviation of this size; since it does not depend on the liquid, we attribute it to the instrument (Section 4).

The concentration steps are resolved with a wide margin: each step of 2.5 % w/v exceeds the replica scatter by at least 14 standard deviations on overtones 3–9, and the scatter within a plateau corresponds to a noise-equivalent resolution of 0.04–0.12 % in relative $\sqrt{\rho\eta}$ per plateau of three sweeps (SI Table S10). The accuracy of a liquid property read through Kanazawa–Gordon is therefore set by the instrumental deviation above, not by the noise.

![Fig. 7. Kanazawa–Gordon tests, phase-shifted Lorentzian. (a, b) KG-1: $\Delta\Gamma_n/(-\Delta f_n)$ against the overtone order for the liquids of the first (a) and second (b) instrument; dashed line, unity; error bars, replica scatter; grey band, the fundamental. (c) KG-3: shift of each liquid divided by the water shift of the same instrument at the same overtone, $R_{f,n}$ (filled) and $R_{\Gamma,n}$ (open), $n$ = 3–9, against the tabulated $\sqrt{\rho\eta}/\sqrt{\rho\eta}_w$ (isopropanol at 25 °C; glucose from [@CRC84]); line, identity. Below, the deviation from the identity in percent.](../figures_v2/fig07_kg_validation.png)

## 3.5 Rotation angle

The fitted angle behaves as a property of the instrument (Fig. 8). It repeats to within 0.23° across the sweeps of a plateau (one sweep excepted, SI S5), it changes by at most 2° on overtones 3–9 when water is replaced by another liquid or the glucose concentration is changed, and on both instruments it grows in magnitude with frequency, from −7…−8° at 5 MHz in air to −27…−32° at 45 MHz. It is not, however, a constant of the instrument: between air and liquid it changes by 3–8° at the fundamental and by 4–5° on the 5th overtone, and it differs between the two boards by up to 5°. Because the angle is a free parameter of the fit on every sweep, these changes do not enter $f_\mathrm{res}$ and Γ to first order; no calibration of $\varphi$ is needed, but no single value can be assumed either.

![Fig. 8. Rotation angle $\varphi$ of the fit against frequency, both instruments. Open symbols and dashed lines: air; filled symbols and solid lines: mean over the liquids of the instrument, with the range between liquids as bar.](../figures_v2/fig08_phi.png){width=0.6}

# 4. Discussion

**Instrumental phase rotation.** The data separate into a physical and an instrumental layer. The physical layer — equal frequency and bandwidth shifts, their $\sqrt n$ scaling, their proportionality to $\sqrt{\rho\eta}$ — is recovered on overtones 3–9 once the conductance is read with the phase-shifted Lorentzian. The instrumental layer is the rotation $\varphi$, which accounts for the whole frequency error of the conductance maximum (Fig. 4). Its origin is the phase response of the chain: on the first instrument, a board phase imposed on the transfer function in a forward model is returned as the fitted angle within 0.7° in liquid (SI S6). It is not a pure delay — resistive standards give 1–2° at 5 MHz and 12–18° at 45 MHz, against the −8° and −27° measured — and the AD8302's phase response near 0°, the drive network and the input matching are the candidates. Since $\varphi$ is fitted on every sweep, it needs neither to be known nor to be constant.

**Residual deviations.** Three residuals survive the fit, and none of them depends on the liquid: the absolute frequency shift in water is 6–13 % above the theory on the second instrument against −1…+8 % on the first; the Newtonian ratio carries an overtone pattern common to the liquids of an instrument; the glucose ratios are 2–4 % below the tabulated $\sqrt{\rho\eta}$, with the same overtone dependence. Three mechanisms of the right size are known, and the data do not separate them. The rotated Lorentzian assumes that the chain multiplies the admittance by a constant, whereas a phase error on the divider transfer function is a Möbius transformation of the admittance, which reduces to a rotation only for $|Z_\mathrm{el}| \gg R_{17}$: true in liquid, not in air, the reference of every shift (SI S6). The ±3Γ fit window is clipped by the sweep on the most damped overtones (SI S5). And the divider ratio in liquid sits at the edge of the detector's range, where the admittance locus is out of round (SI S3). Two design changes follow: a sweep window scaled with Γ, and a larger or switchable reference resistor that keeps the divider ratio inside the detector's range in liquid. The method itself needs only a known reference impedance: any divider or thru configuration read by a gain/phase detector can be inverted in the same way, and the rotation of Eq. (4) absorbs the residual phase of the chain.

**Limits.** Frequency and half-bandwidth are shape estimates and tolerate a few percent of error on the magnitude scale and a few degrees on the phase. The motional resistance does not, and it is not a validated output of this method; a one-port calibration with known loads would fix the magnitude scale and the board phase. The validation uses two instruments and two crystals, one session each; the temperature of the liquids was not measured; no reference impedance analyser measured the same crystal; there was no return to water between glucose concentrations; and each plateau has three sweeps. The experiments that would remove these limits are listed in SI S11.

# 5. Conclusions

A QCM built from a DDS, a resistive divider and a scalar gain/phase detector measures frequency and dissipation on its overtones as an impedance analyser does, provided the two detector outputs are inverted to the complex admittance and the conductance is fitted with the phase-shifted Lorentzian. The rotation angle of the fit is a property of the electronics, stable to 0.23° and independent of the liquid to 2° on overtones 3–9; it explains in closed form, to within 0.12 Γ on 120 sweeps, why the conductance maximum overshoots the frequency shift in water by 20–36 % while reading the bandwidth correctly. With the fit, the shifts follow the Kanazawa–Gordon response of Newtonian liquids on two instruments: the frequency shift in water is within −1…+13 % of the theory and the bandwidth within −4…+9 %, their ratio is 0.86–1.02 in all liquids, they scale as $\sqrt n$, and the tabulated $\sqrt{\rho\eta}$ is reproduced to 4–5 % between water and isopropanol and to 2–4 % for glucose solutions, whose 2.5 % w/v steps are resolved at 14 or more standard deviations. The remaining deviations are common to all the liquids of an instrument and therefore instrumental.

# Supplementary Materials

The Supporting Information contains: S1 literature comparison; S2 small-load approximation and Kanazawa–Gordon checks; S3 phase reading, fold and locus; S4 closed-form biases; S5 fitting, gate and repeatability; S6 forward model and resistive standards; S7 firmware carry-over; S8 magnitude-channel estimator and production datalogs; S9 glucose series; S10 Tables S1–S12; S11 further experiments; S12 bill of materials.

# Author Contributions

*To be completed (CRediT taxonomy).*

# Funding

*To be completed.*

# Data Availability Statement

Raw sweeps, datalogs, calibration sweeps and all analysis scripts are in the `impedance-analysis` branch of the openQCM NEXT repository: `research/air-ipa-water-1920-2026-09-11/` (first instrument), `research/glucose-2024-05-29/` (second instrument), `research/paper/analysis/` (pipeline: `run_estimators.py`, `run_glucose.py`, `run_v2.py`, `run_glucose_kg3.py`, `make_figures_v2.py` for Figs. 2–4, which calls `make_figures_v2b.py` for Figs. 5–8; results in `results/v2/`). The analysis package is an independent re-implementation of the chain from the equations and reproduces the instrument's values to all printed digits. The instrument software and firmware are in the same repository.

# Conflicts of Interest

*To be completed.*

# References
