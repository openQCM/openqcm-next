---
title: "QCM impedance analysis with a DDS and a gain–phase detector: admittance reconstruction, overtone frequency and dissipation tested in Newtonian liquids"
author:
  - "Marco Mauro (mauro@novaetech.com)"
  - "Raffaele Battaglia (battaglia@novaetech.com)"
affiliation: "Novaetech S.r.l., Piazza Bartolo Longo 28, 80045 Pompei (NA), Italy"
correspondence: "info@openqcm.com"
date: "Draft v0.5, 2026-12-22"
abstract: |
  Quartz crystal microbalances (QCM) report frequency and dissipation on several overtones, and the dissipation normally requires an impedance analyser or a ring-down instrument. We show that a low-cost open-source instrument, which drives the crystal with a direct digital synthesiser (DDS) in a resistive divider and reads it with a scalar gain–phase detector, provides both quantities on the overtones without added hardware. The two detector outputs are inverted in closed form into the complex admittance of the crystal, whose conductance requires only the unsigned phase that the detector returns. A fit of the phase-shifted Lorentzian to the conductance yields the resonance frequency and the half-bandwidth. The fitted phase rotation explains in closed form why the simpler conductance-maximum estimator overestimates the frequency shift while reading the bandwidth within a few percent. On overtones 3–9 of two instruments, the shifts in water, isopropanol and aqueous glucose solutions agree closely with the three properties of the Kanazawa–Gordon relation (equal frequency and bandwidth shifts, $\sqrt n$ scaling, proportionality to the tabulated $\sqrt{\rho\eta}$); the residual deviations of a few percent show the same overtone pattern in all the liquids of an instrument. Raw data and analysis code are released.
keywords: [quartz crystal microbalance, QCM-D, dissipation, overtones, impedance analysis, AD8302, gain-phase detector, phase-shifted Lorentzian, Kanazawa–Gordon, open-source instrumentation]
bibliography: ../literature/references.bib
---

# 1. Introduction

A quartz crystal microbalance (QCM) is an AT-cut quartz disc driven in thickness-shear resonance at a fundamental frequency, typically 5 MHz, and at its odd overtones $n$ = 3, 5, 7, … . A rigid film lowers the resonance frequency in proportion to its mass [@Sauerbrey1959]; a liquid lowers it and damps it by an amount set by the product of its density and viscosity [@KanazawaGordon1985AC]; soft layers do both in proportions fixed by their mechanical properties [@Johannsmann2021]. The QCM therefore reports two numbers per overtone: the shift of the resonance frequency $\Delta f$ and the shift of the half-bandwidth $\Delta\Gamma$, or of the dissipation $D = 2\Gamma/f_\mathrm{res}$. The second separates a rigid film from a viscoelastic one and a Newtonian liquid from a structured one, and an oscillator read by its frequency alone does not provide it [@Arnau2008; @RodriguezPardo2004]. It is usually measured with a ring-down instrument [@Rodahl1995] or with an impedance analyser and a fit of the admittance trace [@Martin1991; @Johannsmann2021; @JohannsmannReviakine2024]: bench instruments.

Compact sweep-based instruments excite the crystal with a direct digital synthesiser (DDS) and read it with a scalar detector. The open-source openQCM NEXT [@openQCMNEXT] places the crystal in a resistive divider read by an AD8302 gain/phase detector [@AD8302Datasheet], whose outputs are the logarithmic amplitude ratio and the *modulus* of the phase difference of its inputs. Its software takes the resonance at the maximum of the magnitude and the dissipation from its width a fixed number of decibels below it. The magnitude of a divider transfer function is not the conductance of the crystal, and in liquid this reading overshoots the Kanazawa–Gordon frequency shift by more than half on the overtones (SI S8). The phase channel, which would make a vector measurement possible, has been left unused because its sign is lost, its output folds at zero and it carries an offset; derivatives of the instrument replaced the detector with a logarithmic amplifier [@Horst2022] or a vector network analyser [@Munoz2023; @Hardware2026NanoVNA].

We show that this is not necessary. The two detector outputs, inverted in closed form through the known divider, give the complex admittance of the crystal, and its conductance needs only the unsigned phase. A fit of the phase-shifted Lorentzian [@Johannsmann2015; @Leppin2020; @Johannsmann2021] to the conductance yields the frequency and the half-bandwidth of each overtone. The building blocks are known: the phase-shifted Lorentzian is also the background-phase model of microwave-resonator circle fits [@Gao2008; @PetersanAnlage1998; @Khalil2012; @Probst2015]; gain–phase detectors read complex impedances through a known resistor in bioimpedance spectroscopy [@Yang2006Bioimpedance; @Mohamadou2018; @Zompanti2026], on piezoelectric transducers [@Khmelev2018; @Huang2020EMI] and on a surface-acoustic-wave resonator in liquid [@Nguyen2017SAW]; the sign ambiguity of the AD8302 has been resolved in hardware with a quadrature reference [@McDermott2004; @Grossmann2016; @Mlynek2017]. On quartz crystals the AD8302 has displayed $\lvert Z\rvert$ and phase without a liquid [@Sakti2019] and the magnitude in water [@Demir2024]; in liquid, the admittance of the fundamental has been obtained from amplitude detectors and an analogue multiplier [@Ahumada2016] and from a sampled divider [@Burda2022a; @Burda2022b]. We found no publication that inverts the two outputs of a gain–phase detector to the admittance of a quartz crystal microbalance, nor one that compares both shifts with Kanazawa–Gordon on several overtones for a low-cost sweep-based instrument; the closest comparison is that of a network-analyser instrument on the fundamental [@SoaresDeCarvalho2026] (Table 1; full table and searches in SI S1).

The contributions are three:

- the complex admittance of the crystal, reconstructed in closed form from the two scalar detector outputs, with the conductance independent of the sign of the phase (Section 2.2);
- frequency and half-bandwidth from the phase-shifted Lorentzian, with the closed-form bias $\Gamma\tan(\varphi/2)$ that explains the frequency error of the simpler conductance-maximum estimator (Sections 2.3 and 3.2);
- a test against the three properties of the Kanazawa–Gordon relation (equal frequency and bandwidth shifts, $\sqrt n$ scaling, proportionality to $\sqrt{\rho\eta}$) with tabulated liquid constants, on overtones 3–9 of two instruments, in water, isopropanol and glucose solutions (Sections 3.3 and 3.4).

**Table 1.** QCM interrogation schemes in liquid against the two features of this work. KG, Kanazawa–Gordon; “not reported”, not stated in the source. Architectures, estimators and the grade of reading of every source are in SI Table S1.

| system | complex admittance | quantitative multi-overtone KG test in liquid |
|---|---|---|
| ring-down QCM-D | no: time domain [@Rodahl1995] | yes, $n$ = 1–13: sucrose solutions relative to water [@Zhao2015] |
| impedance analyser or multi-tone lock-in | yes, measured [@Johannsmann2021; @Leppin2020] | yes: up to eight overtones in hydrocarbons [@Daridon2011], $n$ = 3–9 on droplets [@Leppin2020] |
| PC virtual impedance analyser | yes, from a sampled divider [@Burda2022a; @Burda2022b] | not reported: fundamental only [@Burda2022a; @Burda2022b] |
| low-cost vector network analyser | yes: $S_{11}$ measured, admittance computed from it [@Munoz2023; @Hardware2026NanoVNA; @SoaresDeCarvalho2026] | not reported: compared on the fundamental only [@SoaresDeCarvalho2026] |
| amplitude detectors and analogue multiplier | yes, conductance and susceptance [@Ahumada2016] | not reported: fundamental only [@Ahumada2016] |
| synthesiser + AD8302, on a QCM | partly: $\lvert Z\rvert$ and phase, separately [@Sakti2019]; magnitude [@Demir2024] | not reported: no liquid [@Sakti2019], one overtone [@Demir2024] |
| gain–phase detector, on other resonators | yes, impedance [@Khmelev2018; @Nguyen2017SAW] or admittance [@Huang2020EMI] | not applicable |
| DDS + log amplifier | no: amplitude only [@Horst2022] | not reported: water, qualitative [@Horst2022] |
| openQCM NEXT, published software | no: phase acquired, not used [@openQCMNEXT; @openQCMDissipationPost2025] | no; the product page shows the run of the first instrument of this work, read with the conductance maximum [@openQCMNEXTProduct] |
| **this work** | **yes, scalar detector inverted** | **yes, $n$ = 3–9, two instruments** |

# 2. Materials and Methods

## 2.1 Instrument

The instrument is the openQCM NEXT [@openQCMNEXT], low-cost open-source electronics used without added hardware (Fig. 1). An AD9851 direct digital synthesiser, followed by an LC reconstruction filter and a driver, excites a 5 MHz AT-cut crystal on the fundamental and on the overtones $n$ = 3, 5, 7 and 9 (5–45 MHz). The crystal is the series element of a voltage divider loaded by $R_{17} = 52.3\ \Omega$. An AD8302 gain/phase detector compares the node across $R_{17}$ (input A) with the drive, which reaches input B through a resistive attenuator of ratio $K = 10.419$. The two outputs are digitised by the 12-bit ADC of a Teensy 4.0. Each overtone is swept over −12/+6 kHz around its previous resonance at a nominal step of 1 Hz, in about 1.8 s, with the sensor held at 25 °C by a Peltier element. The arithmetic of the firmware rounds the synthesised frequency to a coarser grid, up to 3.7 Hz on the highest overtones, with a negligible effect on the fitted shifts (SI S7).

![Fig. 1. Measurement circuit: the crystal in a divider with $R_{17}$, read by the AD8302 gain/phase detector (drawn after the openQCM NEXT schematic; the measuring divider in blue).](../figures_v2/fig01_measurement_circuit.svg)

## 2.2 Complex-admittance reconstruction

The detector returns the logarithm of the ratio of its input amplitudes and the *modulus* of their phase difference. With $V_\mathrm{CP} = 0.900$ V [@AD8302Datasheet],

$$V_\mathrm{MAG} = V_\mathrm{CP} + 0.600\ \mathrm{V}\cdot\log_{10}\frac{|V_\mathrm{INPA}|}{|V_\mathrm{INPB}|},\qquad V_\mathrm{PHS} = V_\mathrm{CP} - 0.010\ \mathrm{V}/^\circ\cdot\left(|\angle V_\mathrm{INPA} - \angle V_\mathrm{INPB}| - 90^\circ\right), \tag{1}$$

with $V_\mathrm{INPA}/V_\mathrm{INPB} = K\,H$, where $H(f) = R_{17}/(Z_\mathrm{el}(f) + R_{17})$ is the divider transfer function and $Z_\mathrm{el} = R_\mathrm{el} + jX_\mathrm{el}$ the electrical impedance of the crystal. Neither reading is the admittance of the crystal (Fig. 2a,b): the magnitude peaks between the series and the parallel resonance, and the phase reading folds at zero in air and stays tens of degrees above it in liquid.

Because the divider is known, the inversion has a closed form. With the attenuator term removed from the magnitude output (SI S3) and $Z_\mathrm{el} + R_{17} = Me^{-j\phi}$, $\phi = \angle H$,

$$M \equiv |Z_\mathrm{el} + R_{17}| = R_{17}\,10^{(V_\mathrm{CP} - V_\mathrm{MAG})/0.6},\qquad R_\mathrm{el} = M\cos\phi - R_{17},\qquad X_\mathrm{el} = -M\sin\phi, \tag{2}$$

$$G = \frac{M\cos\phi - R_{17}}{(M\cos\phi - R_{17})^2 + (M\sin\phi)^2},\qquad B = \frac{M\sin\phi}{(M\cos\phi - R_{17})^2 + (M\sin\phi)^2}. \tag{3}$$

Both channels are smoothed before the inversion. The resonance frequency and the bandwidth depend on the *shape* of $G(f)$ and tolerate errors of a few percent on the magnitude scale; the motional resistance does not.

**The unsigned phase.** The conductance (3) depends on $\phi$ only through $\cos\phi$ and $\sin^2\phi$: it is even in the sign of the phase, so $G(f)$, and with it $f_\mathrm{res}$ and Γ, needs only the modulus that the detector returns; the susceptance needs the sign, and only $G$ is used in what follows. The reading follows $r(f) = |\phi(f) + \phi_b| - \delta$, with $\phi_b$ a phase of the board and $\delta$ an offset of the channel. In air the argument crosses zero near the series resonance and the reading folds (Fig. 2a): the vertex measures $\delta$. In liquid the static capacitance usually keeps the phase away from zero (Fig. 2b) and the reading is used as it is. The residual phase left in the reading distorts the peak of $G$; its effect is absorbed by the rotation angle of Section 2.3. The fold rule and its limits are in SI S3.

## 2.3 Phase-shifted Lorentzian and the bias of the conductance maximum

Near resonance the motional admittance is $Y_m \propto 1/(\Gamma - j\Delta)$, with $\Delta = f_\mathrm{res} - f$ [@Johannsmann2021]. A phase error of the chain that multiplies the admittance by $e^{j\varphi}$ rotates the resonance circle, and the conductance becomes

$$G(f) = A\,\frac{\Gamma\cos\varphi - \Delta\sin\varphi}{\Delta^2 + \Gamma^2} + G_\mathrm{off}, \tag{4}$$

the real part of the phase-shifted Lorentzian of Johannsmann et al. [@Johannsmann2021, Eq. 13] (sign convention in SI S4). The peak height above $G_\mathrm{off}$ is $(A/\Gamma)\cos^2(\varphi/2)$, and the dispersive term, antisymmetric about $f_\mathrm{res}$, skews the peak. The simplest estimator takes the frequency of the conductance maximum, $f_{G\max}$, and the half-height half-width $\Gamma_\mathrm{hh}$; it is exact only for $\varphi = 0$. For a rotated resonance its biases follow in closed form from $dG/d\Delta = 0$ and from the half-height crossings (SI S4):

$$f_{G\max} = f_\mathrm{res} + \Gamma\tan\frac{\varphi}{2},\qquad \Gamma_\mathrm{hh} = \Gamma\sqrt{1 + 2\tan^2\frac{\varphi}{2}}. \tag{5}$$

The frequency bias is first order in $\varphi$, the width bias second order: for the angles found here the maximum is displaced by up to 0.29 Γ while the width is at most 8 % too large. The conductance maximum is therefore a poor frequency estimator and a fair bandwidth estimator on this class of instrument.

The five parameters of Eq. (4) are fitted to $G(f)$ by Levenberg–Marquardt on $|f - f_{G\max}| \le 3\Gamma_\mathrm{hh}$, starting from the simple estimator; a fit that fails a plausibility gate falls back to it, which never happened here. The dissipation $D = 2\Gamma/f_\mathrm{res}$ follows from the same fit, so the tests on $\Delta\Gamma_n$ below are tests on $\Delta D$.

## 2.4 Kanazawa–Gordon relation and test criteria

The small-load approximation (SLA) relates the complex frequency shift $\Delta\tilde f = \Delta f + i\Delta\Gamma$ of a thickness-shear resonator to the load impedance $\tilde Z_L$ at its surface [@Johannsmann2008; @Johannsmann2015; @Johannsmann2021]:

$$\frac{\Delta\tilde f}{f_F} = \frac{i}{\pi Z_q}\,\tilde Z_L(\omega), \tag{6}$$

with $f_F$ the fundamental frequency, $Z_q = \sqrt{\rho_q\mu_q}$ the acoustic impedance of quartz, and the time dependence $\exp(i\omega t)$. Equation (6) holds for $|\tilde Z_L| \ll Z_q$ and is applied overtone by overtone, with $\omega = 2\pi n f_F$ in the load impedance and $f_F$ in the normalisation (SI S2). A semi-infinite Newtonian liquid of density $\rho_L$ and viscosity $\eta_L$ presents $\tilde Z_L = \sqrt{i\omega\rho_L\eta_L} = (1+i)\sqrt{\pi n f_F\rho_L\eta_L}$, so that

$$\Delta f_n + i\Delta\Gamma_n = \frac{f_F}{\pi Z_q}(i - 1)\sqrt{\pi n f_F\rho_L\eta_L}, \tag{7}$$

whose real and imaginary parts are the Kanazawa–Gordon (KG) relation [@KanazawaGordon1985AC; @KanazawaGordon1985ACA] extended to the overtones:

$$\Delta f_n = -\sqrt n\,f_F^{3/2}\sqrt{\frac{\rho_L\eta_L}{\pi\rho_q\mu_q}},\qquad \Delta\Gamma_n = -\Delta f_n. \tag{8}$$

Equation (8) has three properties, used here as complementary tests:

- **KG-1.** $\Delta\Gamma_n/(-\Delta f_n) = 1$ on every overtone and for every Newtonian liquid, independently of the liquid constants and of the temperature.
- **KG-2.** Both shifts scale as $\sqrt n$: $\Delta f_n/n$ and $\Delta\Gamma_n/n$ fall with a log–log slope of $-1/2$.
- **KG-3.** Both shifts are proportional to $\sqrt{\rho_L\eta_L}$: between two liquids the ratio of the shifts is the ratio of $\sqrt{\rho\eta}$, independently of a common scale factor of the instrument.

The three tests check the consistency of the shifts with the Newtonian model and its tabulated constants; they are not a comparison with a reference instrument.

With $\rho_q = 2648$ kg m⁻³, $\mu_q = 2.947\times10^{10}$ Pa [@Johannsmann2021] and $f_F = 5.0046$ MHz, Eq. (8) gives $\Delta f_n = -673.6\sqrt n$ Hz for water at 25 °C [@NISTWebBookWater] and $-902.1\sqrt n$ Hz for isopropanol. These absolute values change by 1–2 %/K with the temperature of the liquid, to which KG-1 and KG-2 are insensitive (SI S2).

## 2.5 Experiments and data processing

Two openQCM NEXT instruments were used, each with its own 5 MHz crystal. The first measured air, deionised water and isopropanol in sequence; the second air, deionised water and glucose 5, 7.5 and 10 % w/v (commercial solutions for infusion, the 7.5 % a 1:1 mix of the other two). The liquids were poured onto the sensor at room temperature, which was not measured at the interface. On each plateau three sweeps of all five overtones were saved, 120 sweeps in all.

Two estimators run on the same $G(f)$: the conductance maximum with its half-height width (A) and the phase-shifted Lorentzian (P). Both are implemented in the instrument software; the values of this work were computed offline with the same algorithm (SI S5). Plateau values are means of three sweeps, and shifts are liquid minus air of the same instrument and estimator. The absolute level is compared with Eq. (8) through $\epsilon_f = \Delta f_n/\Delta f_{n,\mathrm{KG}} - 1$ and $\epsilon_\Gamma = \Delta\Gamma_n/\Delta\Gamma_{n,\mathrm{KG}} - 1$; KG-3 through the ratio of each liquid shift to the water shift of the same instrument and overtone, $R_{f,n}$ and $R_{\Gamma,n}$, against the tabulated $\sqrt{\rho\eta}/\sqrt{\rho\eta}_w$ [@CRC84]. The analysis is retrospective: the data were acquired before it was designed. Its sensitivity to the analysis choices, the uncertainty of each comparison and the firmware details are in SI S5–S7 and S9.

# 3. Results

Summary ranges refer to overtones 3–9; the fundamental, the overtone most sensitive to the mounting of the crystal, is shown (grey band) but excluded from them.

## 3.1 Reconstructed admittance and fit

The inversion yields a conductance and a susceptance of the expected resonant form (Fig. 2c,d), and the phase-shifted Lorentzian describes the conductance to better than 1 % of its range in liquid and 3 % in air (Fig. 3).

![Fig. 2. First instrument, 5th overtone, first sweep in air (a, c) and in water (b, d). (a, b) Detector outputs: $V_\mathrm{MAG}$ (left axis, attenuator removed) and $V_\mathrm{PHS}$ (right axis; dashed, zero phase difference). (c, d) Conductance $G$ and susceptance $B$ reconstructed by Eqs. (2)–(3).](../figures_v2/fig02_raw_admittance.png)

![Fig. 3. Fit of Eq. (4) (solid) to the reconstructed conductance (dots) of the sweeps of Fig. 2, in air (a) and in water (b). Vertical lines: $f_\mathrm{res}$ (solid) and maximum of $G$ (dotted); circles, $f_\mathrm{res} \pm \Gamma$ on the fit; dashed, half-height width $2\Gamma_\mathrm{hh}$. Below, the residual in percent of the range of $G$.](../figures_v2/fig03_psl_fit.png)

## 3.2 The rotation accounts for the error of the conductance maximum

Equation (5) predicts that the conductance maximum is displaced from the resonance by $\Gamma\tan(\varphi/2)$. Figure 4 tests this on all 120 sweeps, in air and in five liquids, with Γ and φ from the fit of the same sweep: the points lie on the identity, within 0.05 Γ in liquid and 0.12 Γ on the narrow air peaks. The fitted angle is negative, so the maximum lies below the resonance, by up to 0.28 Γ (SI S4).

The half-height width is affected differently: the rotation widens it by a few percent, and the baseline taken at the edge of the sweep, which in liquid lies on the skirt of the broad peak, narrows it by a similar amount (SI S4). The fit is therefore expected to correct the frequency, not the bandwidth.

![Fig. 4. Displacement of the conductance maximum from the fitted resonance, in units of Γ, against $\tan(\varphi/2)$ from the same sweep; line, Eq. (5). One point per sweep and overtone (first instrument filled, second open), coloured by medium. Below, the residual in units of Γ.](../figures_v2/fig04_psl_bias.png){width=0.55}

## 3.3 Estimators in water

Both instruments give plateaus whose shifts grow with the overtone order (Fig. 5). In water (Fig. 6) the conductance maximum reads the bandwidth shift within a few percent of the Kanazawa–Gordon value (−7…+6 %) but overestimates the frequency shift by 20–36 %. The phase-shifted Lorentzian reduces the frequency error to −1…+13 % and leaves the bandwidth error essentially unchanged (−4…+9 %). This gain in frequency is robust: it holds on every overtone of both instruments and under every alternative analysis setting we tried (SI S5). The two instruments differ by up to 12 % in frequency, far beyond the replica scatter, a difference associated with the instrument–crystal pair (Section 4).

![Fig. 5. $\Delta f_n/n$ (top) and $\Delta\Gamma_n/n$ (bottom) relative to air against time, first (a) and second (b) instrument, phase-shifted Lorentzian. Time is that of the saved sweep files; 1–3, the three sweeps of each medium, joined to guide the eye. Shading spans the saved sweeps of a medium; the medium was changed in the gaps, at times that were not recorded. Red ring, a sweep on the threshold of the fold rule (SI S3).](../figures_v2/fig05_time_traces.png)

![Fig. 6. Water, first (a) and second (b) instrument. Top: error against Kanazawa–Gordon of the frequency (blue) and half-bandwidth (brown) shifts. Bottom: $\Delta\Gamma_n/(-\Delta f_n)$; dashed line, unity. Open triangles, conductance maximum with half-height width (A); filled circles, phase-shifted Lorentzian (P). Error bars, replica standard deviation of liquid and air combined; beige band, change of the Kanazawa–Gordon shift for ±2 K on the temperature of the water, which was not measured; asterisk, the plateau with the sweep on the fold threshold (Fig. 5); grey band, the fundamental.](../figures_v2/fig06_water_estimators.png)

## 3.4 Kanazawa–Gordon tests

With the fit, the data agree closely with the three tests in all the liquids of both instruments (Fig. 7). KG-1: $\Delta\Gamma_n/(-\Delta f_n)$ lies between 0.86 and 1.02, with an overtone pattern shared by the liquids of each instrument. KG-2: both shifts scale as $\sqrt n$ within the scatter of four overtones (SI Table S6). KG-3: the ratios to water follow the tabulated $\sqrt{\rho\eta}$ (Fig. 7c); isopropanol is reproduced within 4–5 %, and the glucose ratios follow the three concentrations on every overtone but lie 2–5 % below the prediction. This deficit is systematic, larger than the replica scatter and growing with the concentration; the reference values and a common temperature change do not account for it, while the temperature of each pour, the composition of the solutions and the instrument remain open (SI S9).

The steps of 2.5 % w/v between glucose solutions exceed the replica scatter by more than 30 standard deviations (SI S9): within a session the method resolves small changes of $\sqrt{\rho\eta}$ easily, and the accuracy of a liquid property read through Kanazawa–Gordon is limited by the systematic deviations, not by the noise.

![Fig. 7. Kanazawa–Gordon tests, phase-shifted Lorentzian. (a, b) KG-1 for the liquids of the first and of the second instrument; dashed line, unity; error bars, grey band and asterisk as in Fig. 6. (c) KG-3: liquid-to-water shift ratio at the same overtone, $R_{f,n}$ (filled, drawn slightly to the left) and $R_{\Gamma,n}$ (open, to the right), $n$ = 3–9 by marker, against the tabulated $\sqrt{\rho\eta}/\sqrt{\rho\eta}_w$ (isopropanol at 25 °C; glucose [@CRC84]); line, identity. Below, the deviation in percent. Bars and boxes, change of the reference for ±2 K on that liquid alone.](../figures_v2/fig07_kg_validation.png)

## 3.5 Rotation angle

The fitted angle depends mainly on the frequency and little on the load (Fig. 8): it grows in magnitude from about −8° at 5 MHz to about −28° at 45 MHz in air on both instruments, repeats within a few tenths of a degree over almost every plateau, and changes by about 2° between liquids. It is not a constant, however: it differs between air and liquid by several degrees on some overtones and between the two boards by up to 5° (SI S5, Table S10). Since φ is fitted on every sweep, these changes do not enter $f_\mathrm{res}$ and Γ: no calibration of φ is needed, and no fixed value may be assumed.

![Fig. 8. Fitted rotation angle against frequency, both instruments: air (open symbols, dashed) and mean over the liquids (filled symbols, solid; bar, range between the liquid means; the scatter within a plateau is at most 0.2°, except 2.5° on the plateau with the sweep on the fold threshold).](../figures_v2/fig08_phi.png){width=0.6}

# 4. Discussion

**Phase rotation.** The data separate into two layers. The first, equal frequency and bandwidth shifts, $\sqrt n$ scaling and proportionality to $\sqrt{\rho\eta}$, follows the Newtonian model once the conductance is read with the phase-shifted Lorentzian. The second is the rotation $\varphi$, which accounts for the frequency error of the conductance maximum (Fig. 4). A phase response of the measuring chain is a sufficient cause: in a forward model, a board phase imposed on the divider is returned as the fitted angle (SI S6). It is not a pure delay, and with board and crystal changing together these data cannot say whether it comes from the detector, the drive network or the mounting of the crystal. Since $\varphi$ is fitted on every sweep, it needs neither to be known nor to be constant.

**Residual deviations.** Three residuals survive the fit: the water frequency shift of the second instrument, up to 13 % above the theory; the overtone pattern of $\Delta\Gamma_n/(-\Delta f_n)$; the deficit of the glucose ratios. Known mechanisms of the right size include the Möbius distortion that a phase error on the divider produces in air, the reference of every shift (SI S6), the fit window, clipped by the sweep on the most damped overtones (SI S5), and, for glucose, the unmeasured temperature and composition of the samples. The data do not separate them. A sweep window scaled with Γ would remove the clipping. The method itself requires only a known reference impedance: any divider or thru configuration read by a gain/phase detector can be inverted in the same way, with the rotation of Eq. (4) absorbing the residual phase of the chain.

**Limits.** Frequency and half-bandwidth are shape estimates and tolerate small errors on the magnitude scale and on the phase; the motional resistance does not, and is not a validated output of this method. The tests use two instruments and two crystals, one session each, without a measured liquid temperature and without a reference impedance analyser on the same crystal, and the analysis is retrospective. The agreement with Kanazawa–Gordon is therefore a consistency check; absolute accuracy, and the sources of the residual deviations, require the experiments listed in SI S11.

# 5. Conclusions

A low-cost QCM built from a DDS, a resistive divider and a scalar gain/phase detector provides frequency and dissipation on its overtones without added hardware, provided the two detector outputs are inverted to the complex admittance and the conductance is fitted with the phase-shifted Lorentzian. The rotation angle of the fit, set mainly by the frequency, explains in closed form why the conductance maximum overshoots the frequency shift in water by 20–36 % while reading the bandwidth within a few percent.

With the fit, the shifts agree closely with the Kanazawa–Gordon response of Newtonian liquids on two instruments: the frequency shift in water is within −1…+13 % of the theory and the bandwidth within −4…+9 %, their ratio is 0.86–1.02 in all liquids, they scale as $\sqrt n$, and the tabulated $\sqrt{\rho\eta}$ is reproduced to 4–5 % for isopropanol and 2–5 % for glucose solutions. The remaining deviations are systematic and larger than the noise; separating their sources, electronics, crystal or samples, needs a reference instrument and crossed boards and crystals.

# Supplementary Materials

The Supporting Information contains: S1 literature comparison; S2 small-load approximation and Kanazawa–Gordon checks; S3 phase reading, fold and locus; S4 closed-form biases; S5 fitting, gate and repeatability; S6 forward model and resistive standards; S7 firmware effects (carry-over and frequency steps); S8 magnitude-channel estimator and production datalogs; S9 glucose series; S10 Tables S2–S13; S11 further experiments; S12 bill of materials.

# Author Contributions

The two authors contributed equally to this work.

# Funding

This research received no external funding.

# Data Availability Statement

The reconstruction and the estimators are implemented in the instrument software of the openQCM NEXT repository, `impedance-analysis` branch (`software/openQCM/processors/impedanceChain.py`, `software/openQCM/core/lorentzian.py`), together with the firmware. Raw sweeps and datalogs are in `research/air-ipa-water-1920-2026-09-11/` (first instrument) and `research/glucose-2024-05-29/` (second instrument); the open, short and 50 Ω sweeps of the first instrument are in `research/osl-125MHz-2026-09-03/`, and none exist for the second. The run of the first instrument, as logged by the instrument with the conductance maximum, is also shown on the product page of the manufacturer [@openQCMNEXTProduct]. `research/paper/analysis/` contains the plateau statistics, the Kanazawa–Gordon tests, the sensitivity and uncertainty analyses and the figures, all regenerated by `reproduce.py` (results in `results/v2/`), and an independent re-implementation of the chain written from the equations, which reproduces the full-grid fit of the instrument code to $10^{-5}$ Hz. The software, the firmware and the analysis code are released under the GNU General Public License, version 3 or later; the data and the texts under CC BY 4.0; the schematic under CC BY-SA 4.0. Repository: https://github.com/openQCM/openqcm-next.

# Acknowledgments

The authors warmly thank Dr. Qifeng Wang, Research Associate at Northwestern University at the time, for his generous and valuable contribution to the early stage of this work. He shared his knowledge of the quartz crystal microbalance and his ideas, and worked with us on the first data analysis and the first Python code for impedance analysis.

# Conflicts of Interest

Marco Mauro and Raffaele Battaglia are co-founders of the openQCM project and are affiliated with Novaetech S.r.l., which develops and sells the openQCM NEXT. The authors declare no other conflicts of interest.

# References
