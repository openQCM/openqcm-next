---
title: "QCM impedance analysis with a DDS and a gain–phase detector: admittance reconstruction, overtone frequency and dissipation tested in Newtonian liquids"
author:
  - "openQCM NEXT impedance-analysis working group (author list to be finalised)"
date: "Draft v0.5, 2026-12-21"
abstract: |
  Quartz crystal microbalances (QCM) report frequency and dissipation on several overtones, and the dissipation normally requires an impedance analyser or a ring-down instrument. We show that a low-cost open-source instrument, which drives the crystal with a direct digital synthesiser (DDS) in a resistive divider and reads it with a scalar gain–phase detector, provides both quantities on the overtones without added hardware. The two detector outputs are inverted in closed form into the complex admittance of the crystal, whose conductance requires only the unsigned phase that the detector returns. A fit of the phase-shifted Lorentzian to the conductance yields the resonance frequency and the half-bandwidth. The fitted phase rotation explains in closed form why the simpler conductance-maximum estimator overestimates the frequency shift while reading the bandwidth correctly. On overtones 3–9 of two instruments, the shifts in water, isopropanol and aqueous glucose solutions agree closely with the three properties of the Kanazawa–Gordon relation (equal frequency and bandwidth shifts, $\sqrt n$ scaling, proportionality to the tabulated $\sqrt{\rho\eta}$); the residual deviations of a few percent show the same overtone pattern in all the liquids of an instrument. Raw data and analysis code are released.
keywords: [quartz crystal microbalance, QCM-D, dissipation, overtones, impedance analysis, AD8302, gain-phase detector, direct digital synthesis, phase-shifted Lorentzian, Kanazawa–Gordon, open-source instrumentation]
bibliography: ../literature/references.bib
---

# 1. Introduction

A quartz crystal microbalance (QCM) is an AT-cut quartz disc driven in thickness-shear resonance at a fundamental frequency, typically 5 MHz, and at its odd overtones $n$ = 3, 5, 7, … . A rigid film lowers the resonance frequency in proportion to its mass [@Sauerbrey1959]; a liquid lowers it and damps it by an amount set by the product of its density and viscosity [@KanazawaGordon1985AC]; soft layers do both in proportions fixed by their mechanical properties [@Johannsmann2021]. The QCM therefore reports two numbers per overtone: the shift of the resonance frequency $\Delta f$ and the shift of the half-bandwidth $\Delta\Gamma$, or of the dissipation $D = 2\Gamma/f_\mathrm{res}$. The second separates a rigid film from a viscoelastic one and a Newtonian liquid from a structured one, and an oscillator circuit does not provide it [@Arnau2008; @RodriguezPardo2004]. Measuring it requires a ring-down instrument [@Rodahl1995] or an impedance analyser fitted on the admittance trace [@Martin1991; @Johannsmann2021; @JohannsmannReviakine2024]: bench instruments.

Compact sweep-based instruments excite the crystal with a direct digital synthesiser (DDS) and read it with a scalar detector. The open-source openQCM NEXT [@openQCMNEXT] places the crystal in a resistive divider read by an AD8302 gain/phase detector [@AD8302Datasheet], whose outputs are the logarithmic amplitude ratio and the *modulus* of the phase difference of its inputs. Its software takes the resonance at the maximum of the magnitude and the dissipation from its width a fixed number of decibels below it. The magnitude of a divider transfer function is not the conductance of the crystal, and in liquid this reading overshoots the Kanazawa–Gordon frequency shift by more than half on the overtones (SI S8). The phase channel, which would make a vector measurement possible, has been left unused because its sign is lost, its output folds at zero and it carries an offset; derivatives of the instrument replaced the detector with a logarithmic amplifier [@Horst2022] or a vector network analyser [@Munoz2023; @Hardware2026NanoVNA].

We show that this is not necessary. The two detector outputs, inverted in closed form through the known divider, give the complex admittance of the crystal, and its conductance needs only the unsigned phase. A fit of the phase-shifted Lorentzian [@Johannsmann2015; @Leppin2020; @Johannsmann2021] to the conductance yields the frequency and the half-bandwidth of each overtone. The building blocks are known: the phase-shifted Lorentzian is also the background-phase model of microwave-resonator circle fits [@Gao2008; @PetersanAnlage1998; @Khalil2012; @Probst2015]; the AD8302 reads complex impedances through a known resistor in bioimpedance spectroscopy [@Yang2006Bioimpedance; @Mohamadou2018; @Zompanti2026], and its sign ambiguity has been resolved in hardware with a quadrature reference [@McDermott2004; @Grossmann2016; @Mlynek2017]; it has displayed $\lvert Z\rvert$ and phase of a QCM in air [@Sakti2019]; and a sampled divider has been inverted to fit the Butterworth–Van Dyke model on the fundamental [@Burda2022a; @Burda2022b]. To our knowledge, neither the inversion of a scalar gain/phase detector to $G + jB$ on a resonator nor a quantitative multi-overtone comparison with Kanazawa–Gordon on this class of instrument has been reported (Table 1; full table in SI S1).

The contributions are three:

- the complex admittance of the crystal, reconstructed in closed form from the two scalar detector outputs, with the conductance independent of the sign of the phase (Section 2.2);
- frequency and half-bandwidth from the phase-shifted Lorentzian, with the closed-form bias $\Gamma\tan(\varphi/2)$ that explains the frequency error of the simpler conductance-maximum estimator (Sections 2.3 and 3.2);
- a test against the three properties of the Kanazawa–Gordon relation (equal frequency and bandwidth shifts, $\sqrt n$ scaling, proportionality to $\sqrt{\rho\eta}$) with tabulated liquid constants, on overtones 3–9 of two instruments, in water, isopropanol and glucose solutions (Sections 3.3 and 3.4).

**Table 1.** QCM interrogation schemes in liquid against the two features of this work; architectures, estimators and the verification grade of every entry are in the full table, SI S1.

| system | complex admittance | quantitative multi-overtone KG test in liquid |
|---|---|---|
| ring-down QCM-D [@Rodahl1995; @Dixon2008] | no (time domain) | yes (vendor) |
| impedance analyser or multi-tone lock-in [@Johannsmann2021; @Leppin2020] | yes, vector | yes, $n$ = 3–9 |
| PC virtual impedance analyser [@Burda2022a; @Burda2022b] | yes, from a sampled divider | no: fundamental, KG cited |
| VNA-based low-cost QCM-D [@Munoz2023; @Hardware2026NanoVNA] | yes, $S_{11}$ | no: KG cited only |
| DDS + AD8302 [@Sakti2019] | partly: $\lvert Z\rvert$ and phase | no: air only |
| DDS + log amplifier [@Horst2022] | no | no: qualitative |
| openQCM NEXT, published software [@openQCMNEXT; @openQCMDissipationPost2025] | no | no |
| **this work** | **yes, scalar detector inverted** | **yes, $n$ = 3–9, two instruments** |

# 2. Materials and Methods

## 2.1 Instrument

The instrument is the openQCM NEXT [@openQCMNEXT], low-cost open-source electronics used without added hardware (Fig. 1; bill of materials in SI S12). An AD9851 direct digital synthesiser (clocked at 125 MHz on the first instrument; not recorded for the second), followed by an LC reconstruction filter and a driver, excites a 5 MHz AT-cut crystal (14 mm blank, gold electrodes) on the fundamental and on the overtones $n$ = 3, 5, 7 and 9 (5–45 MHz). The crystal is the series element of a voltage divider loaded by $R_{17} = 52.3\ \Omega$. An AD8302 gain/phase detector compares the node across $R_{17}$ (input A) with the drive, which reaches input B through a resistive attenuator of ratio $K = 10.419$. The two detector outputs are digitised by the 12-bit ADC of a Teensy 4.0, averaging 500 readings per point. Each overtone is swept over −12/+6 kHz around its previous resonance in 1 Hz steps, in about 1.8 s; a Peltier element holds the sensor at 25 °C.

![Fig. 1. Measurement circuit: the crystal in a divider with $R_{17}$, read by the AD8302 gain/phase detector (drawn after the openQCM NEXT schematic; the measuring divider in blue).](../figures_v2/fig01_measurement_circuit.svg)

## 2.2 Complex-admittance reconstruction

The detector returns the logarithm of the ratio of its input amplitudes and the *modulus* of their phase difference. With $V_\mathrm{CP} = 0.900$ V [@AD8302Datasheet],

$$V_\mathrm{MAG} = V_\mathrm{CP} + 0.600\ \mathrm{V}\cdot\log_{10}\frac{|V_\mathrm{INPA}|}{|V_\mathrm{INPB}|},\qquad V_\mathrm{PHS} = V_\mathrm{CP} - 0.010\ \mathrm{V}/^\circ\cdot\left(|\angle V_\mathrm{INPA} - \angle V_\mathrm{INPB}| - 90^\circ\right), \tag{1}$$

with $V_\mathrm{INPA}/V_\mathrm{INPB} = K\,H$, where $H(f) = R_{17}/(Z_\mathrm{el}(f) + R_{17})$ is the divider transfer function and $Z_\mathrm{el} = R_\mathrm{el} + jX_\mathrm{el}$ the electrical impedance of the crystal. Neither reading is the admittance of the crystal (Fig. 2a,b): the magnitude peaks between the series and the parallel resonance, and the phase reading folds at zero in air and stays tens of degrees above it in liquid.

Because the divider is known, the inversion has a closed form, exact for the ideal divider. With the nominal attenuator term removed from the magnitude output, $V_\mathrm{MAG} = V_\mathrm{MAG,raw} - 0.6\log_{10}K$ (SI S3), and $Z_\mathrm{el} + R_{17} = Me^{-j\phi}$, $\phi = \angle H$,

$$M \equiv |Z_\mathrm{el} + R_{17}| = R_{17}\,10^{(V_\mathrm{CP} - V_\mathrm{MAG})/0.6},\qquad R_\mathrm{el} = M\cos\phi - R_{17},\qquad X_\mathrm{el} = -M\sin\phi, \tag{2}$$

$$G = \frac{M\cos\phi - R_{17}}{(M\cos\phi - R_{17})^2 + (M\sin\phi)^2},\qquad B = \frac{M\sin\phi}{(M\cos\phi - R_{17})^2 + (M\sin\phi)^2}. \tag{3}$$

Both channels are smoothed before the inversion (SI S3). The resonance frequency and the bandwidth depend on the *shape* of $G(f)$ and tolerate errors of a few percent on the magnitude scale; the motional resistance does not (SI S6).

**The unsigned phase.** The conductance (3) depends on $\phi$ only through $\cos\phi$ and $\sin^2\phi$: it is even in the sign of the phase, so $G(f)$, and with it $f_\mathrm{res}$ and Γ, needs only the modulus that the detector returns. The susceptance needs the sign. The reading in degrees, $r = (1.8\ \mathrm{V} - V_\mathrm{PHS})/0.010$ V, follows $r(f) = |\phi(f) + \phi_b| - \delta$, with $\phi_b$ a phase of the board inside the modulus and $\delta$ an offset of the channel outside it. In air the argument crosses zero near the series resonance and the reading folds (Fig. 2a): the vertex measures $\delta$, and negating the branch past it restores the sign. In liquid the static capacitance keeps the phase away from zero on most overtones (Fig. 2b) and the reading is used as it is, with $\phi_b - \delta$ left in it; the fundamental of both instruments and the 3rd overtone of the second still fold. The instrument tells the two cases apart from the depth and position of the minimum of the reading, a rule whose decision is marginal for one group of sweeps (SI S3, S5). The residual phase is not harmless, since $G(\phi + \delta) \ne G(\phi)$ distorts the peak: its effect on the shape of $G$ is absorbed by the rotation angle of Section 2.3, which does not identify $\phi_b$ and $\delta$ separately. $G$ is thus a reconstruction conditional on the calibration of the two channels, and $B$ an estimate that also relies on the assumed sign branch; only $G$ enters the fit.

## 2.3 Phase-shifted Lorentzian and the bias of the conductance maximum

Near resonance the motional admittance is $Y_m \propto 1/(\Gamma - j\Delta)$, with $\Delta = f_\mathrm{res} - f$ [@Johannsmann2021]. A phase error of the chain that multiplies the admittance by $e^{j\varphi}$ rotates the resonance circle, and the conductance becomes

$$G(f) = A\,\frac{\Gamma\cos\varphi - \Delta\sin\varphi}{\Delta^2 + \Gamma^2} + G_\mathrm{off}, \tag{4}$$

the real part of the phase-shifted Lorentzian of Johannsmann et al. [@Johannsmann2021, Eq. 13] (sign convention in SI S4). The peak height above $G_\mathrm{off}$ is $(A/\Gamma)\cos^2(\varphi/2)$, and the dispersive term, antisymmetric about $f_\mathrm{res}$, skews the peak. The simplest estimator takes the frequency of the conductance maximum, $f_{G\max}$, and the half-height half-width $\Gamma_\mathrm{hh}$; it is exact only for $\varphi = 0$. For a rotated resonance its biases follow in closed form from $dG/d\Delta = 0$ and from the half-height crossings (SI S4):

$$f_{G\max} = f_\mathrm{res} + \Gamma\tan\frac{\varphi}{2},\qquad \Gamma_\mathrm{hh} = \Gamma\sqrt{1 + 2\tan^2\frac{\varphi}{2}}. \tag{5}$$

The frequency bias is first order in $\varphi$, the width bias second order: for $|\varphi| \le 32^\circ$, the range found here, the maximum is displaced by up to 0.29 Γ while the width is at most 8 % too large. The conductance maximum is therefore a poor frequency estimator and a fair bandwidth estimator on this class of instrument.

The five parameters $f_\mathrm{res}$, Γ, $\varphi$, $A$ and $G_\mathrm{off}$ of Eq. (4) are fitted to $G(f)$ by Levenberg–Marquardt on $|f - f_{G\max}| \le 3\Gamma_\mathrm{hh}$, starting from the simple estimator and $\varphi = 0$; a fit that fails a plausibility gate falls back to the simple estimator, which never happened on the data of this work (SI S5). The dissipation $D = 2\Gamma/f_\mathrm{res}$ is derived from the same fit; its shift, $\Delta D \approx 2\Delta\Gamma_n/(nf_F)$ for small loads, is tested through $\Delta\Gamma_n$.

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

The three tests check the consistency of the shifts with the Newtonian model and its tabulated constants; they do not replace a comparison with a reference instrument on the same crystal.

With $\rho_q = 2648$ kg m⁻³, $\mu_q = 2.947\times10^{10}$ Pa [@Johannsmann2021] and $f_F = 5.0046$ MHz the coefficient is 715 Hz per $\sqrt n$ per unit of $\sqrt{\rho_L\eta_L}$ (kg m⁻² s⁻¹ᐟ²), which gives $\Delta f_n = -673.6\sqrt n$ Hz for water at 25 °C (997.05 kg m⁻³, 0.890 mPa s [@NISTWebBookWater]) and $-902.1\sqrt n$ Hz for isopropanol (781.0 kg m⁻³, 2.038 mPa s). These absolute predictions change by 1.2–1.6 %/K with the temperature of the liquid; KG-1 and KG-2 are insensitive to it, and the ratio between isopropanol and water changes by 0.45 %/K for a common temperature change of both and more if they differ (SI S2).

## 2.5 Experiments and data processing

Two openQCM NEXT instruments were used, each with its own 5 MHz crystal and the sensor held at 25 °C. The first measured air, deionised water and isopropanol in sequence; the second air, deionised water and glucose 5, 7.5 and 10 % w/v. The 5 and 10 % w/v solutions were commercial glucose solutions for infusion, the 7.5 % solution a 1:1 mix of the two by volume. Each liquid was poured onto the sensor at room temperature, whose value at the interface was not measured. On each plateau three sweep sets of all five overtones were saved: 45 sweeps on the first instrument, 75 on the second.

Two estimators run on the same smoothed $G(f)$: the conductance maximum with its half-height width (A) and the phase-shifted Lorentzian (P); the estimator of the production software, on the magnitude channel, is in SI S8. Reconstruction and estimators are those implemented in the instrument software (`software/openQCM/processors/impedanceChain.py`, `software/openQCM/core/lorentzian.py`); the values of this work were computed offline with the same algorithm on the full 1 Hz grid, reproduce the full-grid fit of the instrument code to $10^{-5}$ Hz, and differ by less than 0.6 Hz from the 300-point fit the instrument runs during acquisition (SI S5). Plateau values are means of three sweeps, and shifts are liquid minus air of the same instrument and estimator, with the replica standard deviations added in quadrature as a descriptive scatter. KG-1 is tested by $\Delta\Gamma_n/(-\Delta f_n)$, KG-2 by the log–log slope of $\Delta f_n/n$ and $\Delta\Gamma_n/n$ against $n$ on overtones 3–9 (expected $-1/2$), and the absolute level by $\epsilon_f = \Delta f_n/\Delta f_{n,\mathrm{KG}} - 1$ and $\epsilon_\Gamma = \Delta\Gamma_n/\Delta\Gamma_{n,\mathrm{KG}} - 1$ against Eq. (8) with the measured air fundamental. KG-3 is tested by the ratio of each liquid shift to the water shift of the same instrument at the same overtone, $R_{f,n} = \Delta f_{n,\mathrm{liq}}/\Delta f_{n,w}$ and $R_{\Gamma,n} = \Delta\Gamma_{n,\mathrm{liq}}/\Delta\Gamma_{n,w}$, in which a common scale factor of the instrument cancels (the air reference does not, and its scatter is propagated, SI S5); the reference is the tabulated $\sqrt{\rho\eta}/\sqrt{\rho\eta}_w$, 1.339 for isopropanol and 1.078, 1.121 and 1.167 for glucose 5, 7.5 and 10 % w/v [@CRC84] (SI S9). The values are reported as acquired; a carry-over of the firmware changes $f_\mathrm{res}$ by at most 2 Hz on 115 of 120 sweeps (SI S7). The analysis is retrospective: both datasets were acquired before it was designed, and its choices (overtones 3–9 for the summary ranges, the fold threshold, the ±3Γ window) were made on them; their effect is quantified in SI S5.

# 3. Results

Summary ranges refer to overtones 3–9. The fundamental, the overtone most sensitive to the mounting of the crystal, is shown (grey band) but excluded from the ranges (SI S5).

## 3.1 Reconstructed admittance and fit

The inversion yields a conductance and a susceptance of the expected resonant form (Fig. 2c,d). The phase-shifted Lorentzian describes the conductance to an rms residual of 0.15–0.8 % of its range in liquid and 1–3 % in air, where the rounded fold of the phase channel lies under the narrow peak (Fig. 3).

![Fig. 2. 5th overtone in air (a, c) and in water (b, d). (a, b) Detector outputs: $V_\mathrm{MAG}$ (left axis, attenuator removed) and $V_\mathrm{PHS}$ (right axis; dashed, zero phase difference). (c, d) Conductance $G$ and susceptance $B$ reconstructed by Eqs. (2)–(3).](../figures_v2/fig02_raw_admittance.png)

![Fig. 3. Fit of Eq. (4) (solid) to the reconstructed conductance (dots), 5th overtone in air (a) and in water (b). Vertical lines: $f_\mathrm{res}$ (solid) and maximum of $G$ (dotted); circles, $f_\mathrm{res} \pm \Gamma$ on the fit; dashed, half-height width $2\Gamma_\mathrm{hh}$. Below, the residual in percent of the range of $G$.](../figures_v2/fig03_psl_fit.png)

## 3.2 The rotation accounts for the error of the conductance maximum

Equation (5) predicts that the conductance maximum is displaced from the resonance by $\Gamma\tan(\varphi/2)$. Figure 4 tests this on all 120 sweeps, in air and in five liquids, with Γ and φ from the fit of the same sweep: the points lie on the identity, with residuals within ±0.05 Γ in liquid and up to 0.12 Γ on the narrow air peaks. With $\varphi < 0$ on every sweep except the fundamental of the second instrument in liquid ($\varphi \approx +1^\circ$), the maximum lies below the resonance, by up to 0.28 Γ. Between air and liquid the change of $\Gamma\tan(\varphi/2)$ accounts for the difference between the frequency shifts of the two estimators within 3.7 % of $\Delta\Gamma$ (SI S4).

The half-height width is affected differently. The rotation widens it by 1.4–7.9 % in liquid (Eq. 5 with the fitted angles), while the baseline taken at the edge of the sweep lies on the dispersive skirt of the broadened peak and narrows it by a similar amount (Fig. 3b; SI S4 and Fig. S10). The fit is therefore expected to correct the frequency, not the bandwidth.

![Fig. 4. Displacement of the conductance maximum from the fitted resonance, in units of Γ, against $\tan(\varphi/2)$ from the same sweep; line, Eq. (5). One point per sweep and overtone (first instrument filled, second open), coloured by medium. Below, the residual in units of Γ.](../figures_v2/fig04_psl_bias.png){width=0.55}

## 3.3 Estimators in water

Both instruments give plateaus whose shifts grow with the overtone order (Fig. 5). In water (Fig. 6) the conductance maximum reads the bandwidth shift within −7…+6 % of the Kanazawa–Gordon value but overestimates the frequency shift by 20–36 %, so that $\Delta\Gamma_n/(-\Delta f_n)$ falls to 0.71–0.85. The phase-shifted Lorentzian reduces the frequency error to −1…+13 %, leaves the bandwidth essentially unchanged (−4…+9 %) and brings the ratio to 0.86–1.01. The error is nearly independent of $n$, as the $\sqrt n$ scaling of KG-2 requires. The two instruments differ by up to 12 % in frequency and 10 % in bandwidth, far beyond the replica scatter (SI Table S6); the difference is associated with the instrument–crystal pair (Section 4). The frequency improvement holds under every analysis choice tested (fold threshold, fit window, baseline, smoothing, firmware correction, fit thinning): the fit is closer to the theory than the conductance maximum on all eight overtone–instrument pairs, with a mean $|\epsilon_f|$ of 7.5–8.0 % against 26–27 %. The bandwidth errors of the two estimators are comparable, and the fit is the better of the two on three to six of the eight pairs depending on the choice (SI S5). One group, water on the 3rd overtone of the first instrument, sits on the fold threshold: its $\Delta\Gamma$ moves by up to 45 Hz ($\epsilon_\Gamma$ = +7…+13 %) with the decision.

![Fig. 5. $\Delta f_n/n$ (top) and $\Delta\Gamma_n/n$ (bottom) relative to air against time, first (a) and second (b) instrument, phase-shifted Lorentzian; shading marks the media. Lines are guides to the eye.](../figures_v2/fig05_time_traces.png)

![Fig. 6. Water, first (a) and second (b) instrument. Top: error against Kanazawa–Gordon of the frequency (blue) and half-bandwidth (brown) shifts. Bottom: $\Delta\Gamma_n/(-\Delta f_n)$; dashed line, unity. Open triangles, conductance maximum with half-height width (A); filled circles, phase-shifted Lorentzian (P). Error bars, replica scatter; grey band, the fundamental.](../figures_v2/fig06_water_estimators.png)

## 3.4 Kanazawa–Gordon tests

With the fit, the data agree closely with the three tests in all the liquids of both instruments (Fig. 7). KG-1: $\Delta\Gamma_n/(-\Delta f_n)$ lies between 0.86 and 1.02 (Fig. 7a,b), with an overtone pattern shared by the liquids of each instrument and therefore associated with the instrument–crystal pair. KG-2: $\Delta f_n/n$ and $\Delta\Gamma_n/n$ fall with log–log slopes between −0.45 and −0.62 against −0.5 (+0.38 to +0.55 for the shifts themselves, against +0.5), within 1.3 standard errors on the second instrument and steeper on the first (SI Table S5). KG-3: the ratios to water follow the tabulated $\sqrt{\rho\eta}$ (Fig. 7c). The ratio of isopropanol, 1.339, is reproduced within 4 % in frequency and 5 % in bandwidth, and the absolute shifts of both liquids are within −4…+9 % of Eq. (8). The glucose ratios follow the three concentrations on every overtone but lie below the prediction, on average by 3.0–4.0 % in frequency and 1.7–2.0 % in bandwidth (SI Table S12), with an overtone pattern shared by the three solutions; the frequency deficit grows with the concentration (the channel captures 59–72 % of the increment glucose adds to water), and the bandwidth deviation changes sign between $n$ = 7 and 9. In frequency they exceed the uncertainty propagated from the replica scatter 10 to 44 times: they are systematic, not noise. Neither the reference, confirmed to 0.3 % by an independent compilation [@Bredee1940; @NBS1916], nor a common temperature change, to which these ratios are sensitive by about 0.1 %/K, accounts for them; a temperature difference between pours, the composition of the commercial solutions and the instrument remain open (Section 4).

The concentration steps of 2.5 % w/v exceed the replica scatter by at least 34 standard deviations (14 for the step from water to 5 %), and the single-sweep scatter corresponds to 0.04–0.08 % of the water shift in frequency and 0.01–0.06 % in bandwidth (SI Table S10). These are ratios of step to scatter within one session, not a validated concentration resolution: the accuracy of a liquid property read through Kanazawa–Gordon is limited by the systematic deviations, not by the noise.

![Fig. 7. Kanazawa–Gordon tests, phase-shifted Lorentzian. (a, b) KG-1 for the liquids of the first and of the second instrument; dashed line, unity; grey band, the fundamental. (c) KG-3: liquid-to-water shift ratio at the same overtone, $R_{f,n}$ (filled) and $R_{\Gamma,n}$ (open), $n$ = 3–9, against the tabulated $\sqrt{\rho\eta}/\sqrt{\rho\eta}_w$ (isopropanol at 25 °C; glucose [@CRC84]); line, identity. Below, the deviation in percent.](../figures_v2/fig07_kg_validation.png)

## 3.5 Rotation angle

The fitted angle depends mainly on the frequency and little on the load (Fig. 8). Its standard deviation over the sweeps of a plateau is at most 0.23°, except for the fold-threshold group (2.5°, SI S5); it changes by about 2° at most on overtones 3–9 from one liquid to another, and grows in magnitude with frequency, from −7…−8° at 5 MHz to −27…−28° at 45 MHz in air on both instruments, though not monotonically on every overtone step (SI Table S9). It is not a constant: between air and liquid it changes by 3–8° at the fundamental and by 4–5° on the 5th overtone, and it differs between the two boards by up to 5°. Since φ is fitted on every sweep, these changes do not enter $f_\mathrm{res}$ and Γ to first order: no calibration of φ is needed, and no fixed value may be assumed.

![Fig. 8. Fitted rotation angle against frequency, both instruments: air (open symbols, dashed) and mean over the liquids (filled symbols, solid; bar, range between liquids).](../figures_v2/fig08_phi.png){width=0.6}

# 4. Discussion

**Phase rotation.** The data separate into two layers. The first, made of equal frequency and bandwidth shifts, $\sqrt n$ scaling and proportionality to $\sqrt{\rho\eta}$, follows the Newtonian model once the conductance is read with the phase-shifted Lorentzian. The second is the rotation $\varphi$, which accounts for the frequency error of the conductance maximum (Fig. 4). A phase response of the chain is a sufficient cause: a board phase imposed on the transfer function in a forward model is returned as the fitted angle within 0.7° in liquid (SI S6). It is not a pure delay: resistive standards give 1–2° at 5 MHz and 12–18° at 45 MHz, against −8° and −27° measured. The phase response of the AD8302 near 0°, the drive network, the input matching and the mounting of the crystal are candidates that these data, with board and crystal changing together, cannot separate. Since $\varphi$ is fitted on every sweep, it needs neither to be known nor to be constant.

**Residual deviations.** Three residuals survive the fit: the water frequency shift of the second instrument, 6–13 % above the theory; the overtone pattern of $\Delta\Gamma_n/(-\Delta f_n)$, shared by the liquids of each instrument; the 2–5 % deficit of the glucose ratios, which grows with the concentration. Several mechanisms of the right size are known, and the data do not separate them. First, a phase error on the divider transfer function is a Möbius transformation of the admittance, which reduces to the rotation of Eq. (4) only for $|Z_\mathrm{el}| \gg R_{17}$: true in liquid, not in air, the reference of every shift (SI S6). Second, the fit window: it is clipped by the sweep on the most damped overtones, and its width alone moves $\Delta\Gamma$ by up to 5 % (SI S5). Third, for the glucose series, the unmeasured temperature of each pour and the composition of the commercial solutions. The detector itself works inside its specified range: the ratio at its inputs is −20 to +16 dB on every sweep (SI S3). A sweep window scaled with Γ would remove the clipping. The method itself requires only a known reference impedance: any divider or thru configuration read by a gain/phase detector can be inverted in the same way, with the rotation of Eq. (4) absorbing the residual phase of the chain.

**Limits.** Frequency and half-bandwidth are shape estimates and tolerate a few percent of error on the magnitude scale and a few degrees on the phase; the motional resistance does not, and is not a validated output of this method. The tests use two instruments and two crystals, one session each, without a measured liquid temperature, without a reference impedance analyser on the same crystal, and without a return to water between glucose concentrations; the analysis is retrospective. The agreement with Kanazawa–Gordon is therefore a consistency check: absolute accuracy, and the attribution of the residual deviations to the electronics, the crystal or the samples, require the experiments listed in SI S11.

# 5. Conclusions

A low-cost QCM built from a DDS, a resistive divider and a scalar gain/phase detector provides frequency and dissipation on its overtones without added hardware, provided the two detector outputs are inverted to the complex admittance and the conductance is fitted with the phase-shifted Lorentzian. The rotation angle of the fit depends mainly on the frequency, repeats within 0.23° over a plateau (one fold-threshold group excepted) and changes by about 2° between liquids on overtones 3–9. It explains in closed form, to within 0.12 Γ on 120 sweeps, why the conductance maximum overshoots the frequency shift in water by 20–36 % while reading the bandwidth within a few percent.

With the fit, the shifts agree closely with the Kanazawa–Gordon response of Newtonian liquids on two instruments: the frequency shift in water is within −1…+13 % of the theory and the bandwidth within −4…+9 %, their ratio is 0.86–1.02 in all liquids, they scale as $\sqrt n$, and the tabulated $\sqrt{\rho\eta}$ is reproduced to 4–5 % for isopropanol and to 2–5 % for glucose solutions, whose 2.5 % w/v steps exceed the replica scatter by 34 or more standard deviations. The gain in frequency over the conductance maximum holds under every analysis choice tested. The remaining deviations are systematic and larger than the noise; they limit the accuracy, and separating their sources, electronics, crystal or samples, needs a reference instrument and crossed boards and crystals.

# Supplementary Materials

The Supporting Information contains: S1 literature comparison; S2 small-load approximation and Kanazawa–Gordon checks; S3 phase reading, fold and locus; S4 closed-form biases; S5 fitting, gate and repeatability; S6 forward model and resistive standards; S7 firmware carry-over; S8 magnitude-channel estimator and production datalogs; S9 glucose series; S10 Tables S1–S12; S11 further experiments; S12 bill of materials.

# Author Contributions

*To be completed (CRediT taxonomy).*

# Funding

*To be completed.*

# Data Availability Statement

The reconstruction and the estimators are implemented in the instrument software of the openQCM NEXT repository, `impedance-analysis` branch (`software/openQCM/processors/impedanceChain.py`, `software/openQCM/core/lorentzian.py`), together with the firmware. Raw sweeps and datalogs are in `research/air-ipa-water-1920-2026-09-11/` (first instrument) and `research/glucose-2024-05-29/` (second instrument); the open, short and 50 Ω sweeps of the first instrument are in `research/osl-125MHz-2026-09-03/`, and none exist for the second. `research/paper/analysis/` contains the plateau statistics, the Kanazawa–Gordon tests, the sensitivity and uncertainty analyses and the figures, all regenerated by `reproduce.py` (results in `results/v2/`), and an independent re-implementation of the chain written from the equations, which reproduces the full-grid fit of the instrument code to $10^{-5}$ Hz. Repository: https://github.com/openQCM/openqcm-next.

# Conflicts of Interest

*To be completed.*

# References
