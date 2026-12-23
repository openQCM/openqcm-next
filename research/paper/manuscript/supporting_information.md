---
title: "Supporting Information: QCM impedance analysis with a DDS and a gain–phase detector: admittance reconstruction, overtone frequency and dissipation tested in Newtonian liquids"
author:
  - "Marco Mauro (mauro@novaetech.com)"
  - "Raffaele Battaglia (battaglia@novaetech.com)"
affiliation: "Novaetech S.r.l., Piazza Bartolo Longo 28, 80045 Pompei (NA), Italy"
correspondence: "info@openqcm.com"
date: "Draft v0.5, 2026-12-22"
bibliography: ../literature/references.bib
---

*Every number in this document is regenerated from the raw data by the scripts in `research/paper/analysis/`, run in order by `reproduce.py` (`run_estimators.py`, `run_glucose.py`, `run_v2.py`, `run_bias_theory.py`, `run_forward_model.py`, `run_glucose_kg3.py`, the review analyses `run_sensitivity.py`, `run_detector_levels.py`, `run_bias_checks.py`, `run_kg_uncertainty.py`, `run_frequency_grid.py`, then `make_figures_v2.py`, `make_si.py`); the tables below are written by `make_si.py` from `results/v2/asis/*.csv`. Variant "as acquired" unless stated; the firmware-corrected variant is in `results/v2/fwfix/` and Section S7. DS-2 is the first instrument of the main text (air, water, isopropanol) and DS-3 the second (air, water, glucose solutions); A is the maximum of the reconstructed conductance with its half-height width, P the phase-shifted Lorentzian, M the maximum and −3 dB width of the magnitude channel. Acquisition: sweeps of 18 001 points at a nominal step of 1 Hz (S7); attenuator ratio $K = (R_{11}+R_{19})/R_{19}$; sensor temperature 24.93–25.00 °C (DS-2, board 1920, DDS clock 125 MHz, firmware 0.1.5c, one acquisition of 75 min) and 24.95–25.02 °C (DS-3, firmware 0.1.5; board and crystal not recorded, DDS clock 125 MHz as found from the raw sweeps, S7).*

# S1. Literature comparison, full table

Table S1 extends Table 1 of the main text to the works closest to this one: the methods that give frequency and bandwidth in liquid, the compact and low-cost instruments, and the uses of the AD8302 as an impedance detector. The entries report what each source states; "not reported" (n/r) means that the source, as read, does not say it, not that the instrument cannot do it. The last column grades the reading: F, full text, source code or vendor page; A, abstract; R, bibliographic record or secondary source. A wider table and the review of the literature are in `research/paper/literature/` (`comparison_table.md`, `literature_review.md`), the record of the searches in `novelty_assessment.md`.

The literature was searched last on 22 December 2026 in Crossref, OpenAlex (with its full-text index), Europe PMC, arXiv, GitHub and the open web; Scopus, Web of Science and the Chinese databases were not. The statement of the main text, that no publication was found, refers to this search.

**Table S1.** Interrogation schemes for the QCM in liquid and related uses of the AD8302. KG, Kanazawa–Gordon; BVD, Butterworth–Van Dyke; HWHM and FWHM, half and full width at half maximum. {cols=0.135,0.165,0.13,0.165,0.215,0.09,0.03}

| system | hardware and excitation | complex admittance | frequency; bandwidth or dissipation | liquids and comparison with KG | overtones in liquid | read |
|---|---|---|---|---|---|---|
| ring-down QCM-D [@Rodahl1995; @Zhao2015] | drive switched off at resonance, decay of the oscillation recorded; commercial | no: time domain | fit of the decaying sinusoid; $D$ from the decay time | gas and liquids of varying viscosity [@Rodahl1995]; sucrose 0.5–50 % by mass relative to water, on a lipid bilayer: $\Delta f_n/n$ and $\Delta D_n$ in agreement with KG, shown as graphs [@Zhao2015] | 1–13 [@Zhao2015] | A, F |
| Martin et al. [@Martin1991] | bench network analyser, swept | yes, measured | fit of a modified BVD circuit; motional resistance | water–glycerol; KG comparison n/r | n/r | R |
| Schröder et al. [@Schroder2001] | dedicated network-analysis electronics, swept | admittance | maximum of $G$; bandwidth n/r | liquids; KG comparison n/r | n/r | A |
| Kasper et al. [@Kasper2016] | broadband impedance analyser with calibrated fixture, swept | yes, measured | equivalent circuit; $D$ from resistance and inductance | buffer and NaCl solution; no KG comparison | 1–7 | F |
| QCM-I [@QCMIprinciples] | network-analyser based, swept; commercial | yes | fitted conductance curve (function not stated); FWHM | vendor data; KG comparison n/r | yes | F |
| Johannsmann et al., Leppin et al. [@Johannsmann2021; @Leppin2020] | bench impedance analyser; or a 32-tone comb with lock-in detection, four overtones in parallel | yes, measured | phase-shifted Lorentzian on $G$ and $B$; HWHM from the fit | worked KG example for water, $-\Delta f = \Delta\Gamma = 716\sqrt n$ Hz at 5 MHz [@Johannsmann2021]; inkjet droplets, $\Delta\Gamma \approx -\Delta f \propto n^{1/2}$ approximately [@Leppin2020] | 3–9 | F |
| Kankare et al. [@Kankare2006] | swept double-sideband excitation with lock-in detection | complex loading | nonlinear model fit | glycerol–water, 0–100 %; load compared with the tabulated $\sqrt{\rho\eta}$ | n/r | A |
| Yoshimoto et al. [@Yoshimoto2004] | n/r in the record read | n/r | n/r | Newtonian liquids; shift of the $N$-th overtone $\sqrt N$ times that of the fundamental | several | R |
| multi-overtone tests on bench analysers [@BundSchwitzgebel1998; @McHale2008; @Cassiede2011; @Daridon2011] | bench network or impedance analysers, swept | yes, measured | BVD-type fit; bandwidth or motional resistance | water, alcohols, glycerol solutions, ionic liquids, hydrocarbons; quantitative: slope 10 % below KG on the 3rd overtone (ionic liquids), viscosity within 5 % from the frequency and 2 % from the bandwidth (hydrocarbons) | up to eight | A |
| phase-shift method [@CostasCostas2021; @Montagut2011RSI] | fixed-frequency drive with a phase detector | no: phase only | not estimated | solutions of increasing viscosity; calibration on density–viscosity | n/r | A |
| Burda, PC virtual analyser [@Burda2022a; @Burda2022b] | USB instrument (Analog Discovery 2) with a reference-resistor divider, both channels sampled | yes, from the sampled divider | BVD, by direct extremum methods and by least squares | water, glycerol–water, glycerin; KG cited, no numeric comparison | fundamental only (10 MHz) | F |
| Fort et al. [@Fort2024] | ring-down and oscillator front ends; bench impedance analyser as the reference | reference only | frequency-domain estimate; decay time | water and glucose solutions; compared with the BVD circuit of a Newtonian liquid | fundamental only (10 MHz) | F |
| Addabbo et al. [@Addabbo2022] | ring-down read by an FPGA reciprocal counter | no | counting; not estimated | water and glucose 9–16 % by mass; no KG comparison | fundamental only (10 MHz) | F |
| Landi et al. [@Landi2026] | low-cost impedance analyser, swept; calibration on one resistive load | yes, from sampled voltage and current | local searches on the impedance spectrum | air, water, lubricating oil; within 10 % rms of a bench analyser; KG comparison n/r | n/r | A |
| Ahumada et al. [@Ahumada2016] | swept source, amplitude detectors for voltage and current, analogue multiplier, Arduino Due | yes: susceptance from the multiplier, conductance from it and the amplitudes | maximum of $G$; half-bandwidth | glycerol–water 0.3–40 %, hyaluronic acid; viscosity computed from KG | fundamental only (10 MHz) | F |
| Sakti et al. [@Sakti2019] | DDS (AD9910), 50 Ω series resistor, AD8302, microcontroller ADC | partly: $\lvert Z\rvert$ and unsigned phase, separately | read from the curves; bandwidth n/r | none: no liquid load reported | none (10 MHz) | F |
| Demir [@Demir2024] | PLL synthesiser (ADF4351), directional couplers, AD8302, Arduino Due | no: magnitude used | frequency and depth of the magnitude dip | water, water with glycerol; no KG comparison | one, near 50 MHz (10 MHz crystal) | F |
| Horst et al. [@Horst2022] | DDS (AD9851), logarithmic amplifier (AD8310), Teensy 4.0; derived from the openQCM | no: amplitude only | peak of a spline; FWHM | water; qualitative, shift larger than the 750 Hz expected | up to 5 | F |
| Muñoz et al., low-cost VNA [@Munoz2023; @Hardware2026NanoVNA] | vector network analysers (DG8SAQ VNWA; NanoVNA-H) | yes: $S_{11}$ measured, admittance computed by the analyser software after calibration | maximum of $G$; FWHM | water and polyethylene glycol solutions; no numeric comparison with KG | fundamental (2023); 3rd (2026) | F |
| Soares De Carvalho et al., low-cost VNA [@SoaresDeCarvalho2026] | vector network analyser (NanoVNA), own software | yes: $S_{11}$ measured, admittance computed from it | symmetric Lorentzian on $G$; HWHM from the fit | water: −749 Hz against −722 Hz from KG (3.7 %); glycerol–water: exponents 0.42 ($\Delta f$) and 0.46 ($\Delta D$) of the power law in $\rho\eta$ | fundamental only; overtones on dry films | F |
| Koltuk et al. [@Koltuk2025] | VNA with a microfluidic cell | $S_{11}$, magnitude and phase | n/r | glycerol 2–10 % by volume; KG comparison n/r | 5th | A |
| Adel et al. [@Adel2024] | Hartley oscillator and counter | no | counting; not estimated | glycerol–water 0–30 %, viscosities by rheometer; no KG comparison | fundamental only | F |
| Kırımlı et al. [@Preprints2026LineShape; @AIready2026arXiv] | bench impedance analyser, swept | yes, measured | symmetric Lorentzian with offset on $G$ | glycerol–water gradients; KG as the regression baseline | fundamental only (10 MHz) | F, A |
| NanoVNA–QCM-D code [@NanoVNAQCMD2026] | NanoVNA-H driven from Python | $G$ only | maximum of $G$; FWHM and symmetric Lorentzian | none reported | n/r | F |
| rheoQCM code [@rheoQCM] | VNA (N2PK), swept | yes, measured | phase-shifted Lorentzian on $G$ and $B$; HWHM | software; no test reported in the code | yes | F |
| openQCM Q-1 and NEXT, published software [@openQCMQ1; @openQCMNEXT; @openQCMDissipationPost2025] | DDS (AD9851), series resistor of 52.3 Ω, AD8302, Teensy 4.0 | no: phase acquired, not used | maximum of the magnitude; width at a fixed cut-off below the peak | the product page shows the run of the first instrument of this work, read with the conductance maximum, against KG [@openQCMNEXTProduct] | 1–9 (NEXT) | F |
| openQCM Q-1 as the reference of a viscosity sensor [@MirandaMartinez2021] | as above | no | peak of the curve; n/r | water, acetone, isopropanol, glycerin, sugar and salt solutions; compared with a rotational viscometer | n/r | F |
| AD8302 impedance spectroscopy outside the QCM [@Yang2006Bioimpedance; @Mohamadou2018; @Zompanti2026; @BenAtitallah2022; @Nogales2026] | generator, known resistor or operational amplifier with a resistor bank, AD8302 | yes: $\lvert Z\rvert$ and unsigned phase; no resonator | not applicable | tissue, phantoms, batteries | not applicable | F, A |
| Love-wave immunosensor [@RochaGaso2014] | DDS and AD8302, fixed frequency | no: amplitude and phase | phase at fixed frequency | buffers in a flow cell; KG not applicable | not applicable | F |
| gain–phase detector on other resonators [@Khmelev2018; @Huang2020EMI; @Nguyen2017SAW] | DDS (AD9851), divider and current sensor, AD8302 [@Khmelev2018]; FPGA source, amplitude detectors, AD8302 for the phase [@Huang2020EMI]; divider with RF gain–phase meters [@Nguyen2017SAW] | yes: impedance [@Khmelev2018; @Nguyen2017SAW] or admittance [@Huang2020EMI]; sign of the phase resolved with two orthogonal signals [@Huang2020EMI], n/r in the others | resonance and $Q$ [@Khmelev2018]; n/r | ultrasonic transducers; piezoceramic sensor; surface-acoustic-wave sensor in saline and glycerin | not applicable | F |
| **this work** | DDS (AD9851), series resistor of 52.3 Ω, AD8302, Teensy 4.0 | **yes, from the scalar detector outputs** | **phase-shifted Lorentzian on $G$; HWHM from the fit** | **water, isopropanol, glucose solutions; three KG tests on two instruments** | **1–9 (tests on 3–9)** | |

# S2. Small-load approximation to Kanazawa–Gordon: sources and checks

The derivation of main-text Eqs. (6)–(8) is written out in `notes/derivations.md` (Section 6) and checked against the literature in `notes/theory_sla_to_kg_check.md`. The points that matter: (i) the SLA normalises the complex shift to the *fundamental* $f_F$ and is applied at the overtone frequency $f_n = nf_F$ inside the load impedance, which is what produces $\Delta f_n \propto \sqrt n$ [@Johannsmann2021]; (ii) with $\exp(i\omega t)$ the imaginary part of the shift is $+\Delta\Gamma$ and the Newtonian impedance is $(1+i)\sqrt{\omega\rho\eta/2}$, so $\Delta\Gamma_n = -\Delta f_n > 0$; (iii) for $n = 1$ Eq. (8) is the relation of Kanazawa and Gordon [@KanazawaGordon1985AC], in the form given in [@Johannsmann2021]. Numerical check with $\rho_q = 2648$ kg m⁻³, $\mu_q = 2.947\times10^{10}$ Pa ($Z_q = 8.83\times10^6$ kg m⁻² s⁻¹), $f_F$ = 5 004 596 Hz (DS-2) and 5 000 107 Hz (DS-3): coefficient 715.04 and 714.08 Hz per $\sqrt n$ per unit $\sqrt{\rho\eta}$; water ($\sqrt{\rho\eta}$ = 0.9420 kg m⁻² s⁻¹ᐟ², NIST Chemistry WebBook, IAPWS-95 density and IAPWS 2008 viscosity [@NISTWebBookWater]) 673.6 and 672.7 Hz·$\sqrt n$; isopropanol (1.2616, handbook values 781.0 kg m⁻³ and 2.038 mPa s; Kerscher et al. [@Kerscher2024] measure 780.9 and 2.07) 902.1 Hz·$\sqrt n$ (910 Hz with Kerscher's values). The 2021 tutorial writes the SLA as its Eq. (23) with $f_0$ the fundamental and derives its Eq. (29), $(-1+i)\sqrt n\sqrt{f_0}\sqrt{\rho\eta}/(\sqrt\pi Z_q)$, for the Newtonian liquid, which is Eq. (8) of the main text. Temperature sensitivity of the prediction: $\partial\ln\sqrt{\rho\eta}/\partial T = -1.15$ %/K for water near 25 °C (NIST values at 23 and 27 °C) and $-1.6$ %/K for isopropanol [@Kerscher2024], so ±2 K on the unmeasured liquid temperature is ±2–3 % on $\Delta f_\mathrm{KG}$ and $\Delta\Gamma_\mathrm{KG}$ and nothing on KG-1 and KG-2. A ratio between two liquids (KG-3) is not immune: for isopropanol to water $d\ln R = -1.6\,\%/\mathrm{K}\cdot\delta T_\mathrm{IPA} + 1.15\,\%/\mathrm{K}\cdot\delta T_w$, i.e. −0.45 %/K for a common change and ±5.5 % for ±2 K in opposite directions (scenarios, not uncertainties; `results/v2/review/kg_uncertainty.md`). A change of ±2 K on one liquid alone moves the reference by 2.3 % for water and, with the coefficient of water, for the glucose solutions, and by 3.2 % for isopropanol. Shifts are measured from air, not from vacuum: the air load (ρ = 1.184 kg m⁻³, η = 18.5 µPa s) lowers $\epsilon$ by 0.50 % (water) and 0.37 % (isopropanol) and raises the KG-3 ratios by 0.04–0.13 %, neglected in the main text.

# S3. The phase reading: fold detection, offset, sign, and the locus

**Inversion constants and smoothing.** The attenuator in front of input B is removed from the magnitude output before Eq. (2) of the main text: $V_\mathrm{MAG} \leftarrow V_\mathrm{MAG} - 0.030\cdot20\log_{10}K = V_\mathrm{MAG} - 0.6107$ V, with $K = 10.419$ (20.356 dB), computed and not rounded to 20 dB (the 0.36 dB difference is 4 % on $M$). Both channels are smoothed before the inversion with a Savitzky–Golay filter (51 points, order 3) followed by a smoothing spline ($s = 10^{-3}$) on the nominal 1 Hz grid. The simple estimator A takes the baseline $G_0$ as the mean of the first 100 samples of the sweep and the half-height crossings $f_\pm$ of $G - G_0$, $\Gamma_\mathrm{hh} = (f_+ - f_-)/2$.

**Model and rule.** $r(f) = |\phi(f) + \phi_b| - \delta$ (main text, Section 2.2). The instrument declares a fold when the reading's minimum reaches at least 88 % of the way from its off-resonance level to 0° and sits within 5 Γ of the conductance maximum; in the instrument the decision is latched over two consecutive sweeps, while the offline analysis of this work decides on each sweep alone (S5). With a fold, the reading is shifted by $\delta = -\min r$, i.e. $r + \delta = r - \min r$, which puts the vertex at 0° (a vertex at −6.4° raises the reading by 6.4°), and the branch past the vertex is negated for $B$; without a fold the reading is used unsigned and uncorrected. On DS-2 the fold is present on all overtones in air (vertex from +0.6° at $n$ = 9 to −6.4° at $n$ = 5, i.e. δ = −0.6…+6.4°), on the fundamental in both liquids, and on none of the overtones $n \ge 3$ in liquid, where the minimum stays 9–45° above zero; on DS-3 the same, with the fold also on $n = 3$ in all four liquids. One sweep of 120 (DS-2, water, $n = 3$, third replica) has a minimum depth of 0.880, exactly at the threshold: the instrument's datalog shows the logged pair alternating between two states 105 Hz and 7.7 × 10⁻⁶ apart from 13:12 onwards, and the 0.2 % firmware correction flips its decision (Section S7). The other two replicas of the same plateau sit just below it (0.8786 and 0.8782), so the threshold splits three nearly identical sweeps. This is the fragility of the rule, the one failure observed, and its effect on the shifts is quantified in S5. In the main text it is the last water sweep of the first instrument at $n = 3$ in Fig. 5 and the source of the wide error bars of that point in Figs. 6 and 7; the fitted angle scatters by 2.5° on this plateau, against at most 0.2° on every other one.

**Why $G$ is even in the sign and not in the offset.** $G$ depends on $\phi$ through $\cos\phi$ and $\sin^2\phi$ only, so the unsigned reading suffices for $G$ and for everything derived from it; $B$ depends on $\sin\phi$ and needs the sign. An additive $\delta$ is not removed: at fixed $M$, $\partial G/\partial\phi = -M\sin\phi\,(M^2 - R_{17}^2)/[(M\cos\phi - R_{17})^2 + M^2\sin^2\phi]^2$ vanishes only where the phase is zero, which in liquid without a fold never happens (the minimum stays 9–45° above zero), so an uncorrected offset changes $G$ across the whole peak and distorts its shape; the forward model (S6) gives ≤11 Hz on $f_\mathrm{res}$ (15 Hz where the offset triggers a spurious fold) and ≤7 Hz on Γ for ±5° in liquid, and an almost one-to-one entry of $\delta$ into the fitted angle, $\varphi_\mathrm{fit} \approx \phi_b - \delta$. The fitted angle therefore does not separate $\phi_b$ from $\delta$. $G$ is a reconstruction conditional on the calibration of the two channels; $B$ also relies on the assumed sign branch, and only $G$ enters the fit. In liquid the fundamental of both instruments and the 3rd overtone of the second instrument still fold.

**What the rule must not do.** Flipping the sign on a damped load (no fold) splits the locus into two arcs (step of 28–89 % of the range of $B$); zeroing the minimum on a damped load subtracts 9–45° and takes $r_n$ to 0.5–0.8; estimating $\delta$ by making the locus round buys roundness by breaking the trajectory. The repository documents these three failed variants (`research/air-ipa-water-1920-2026-09-11/fold-hypothesis.md`). The locus $B(G)$ is a circle to 1–7 % of its radius in air and 5–18 % in liquid, visibly rotated with respect to the $G$ axis (Fig. S2); the out-of-roundness in liquid is consistent with the Möbius distortion of a phase error (S6).

**Levels at the detector.** The AD8302 compares $K\,H$, not $H$: on the raw samples $20\log_{10}|KH|$ spans −20.1 to −1.4 dB in liquid and −20.1 to +16.3 dB in air on the two datasets ($|H|$ alone, −40.5 to −4.1 dB, is 20.36 dB lower), inside the ±30 dB range of the data sheet on every sweep, and the ADC inputs stay below 2.9 V of 3.3 V (`results/v2/review/detector_levels.md`). Absolute input levels in dBm, the detector's frequency response and its phase linearity near 0° were not measured. A round trip $Z \to (V_\mathrm{MAG,raw}, |\phi|) \to$ inversion returns $R$ and $|X|$ exactly (10⁻¹⁵) and the sign of $X$ only with the signed phase.

**Fold rounding.** The smoothing (Savitzky–Golay 51/3 + spline) rounds the V of the fold over 20–50 Hz; on synthetic air-like data the recovered $\delta$ is 1.0–1.8° more negative than the true offset, with no effect on $f_\mathrm{res}$ or Γ when a fold exists. The rounded fold under the narrow air peaks is what leaves the fit residual at 1–3 % of the range in air (Fig. S3) and the closed-form bias of the maximum 5–8 Hz short there (main text Fig. 4).

![Fig. S1. Raw detector voltages for the fundamental and the 5th overtone in air and for the 5th overtone in water (DS-2). Right axis: the unsigned phase reading. In air the reading folds at zero and overshoots it (the signature of δ); in water it does not reach zero.](../figures_v2/si/fig02_raw_sweeps.png)

![Fig. S2. Reconstructed conductance and susceptance (top) and admittance locus (bottom) on ±4 Γ for the sweeps of Fig. S1. Dotted line and triangle: the maximum of $G$; dashed line and circle: $f_\mathrm{res}$ of the phase-shifted fit.](../figures_v2/si/fig03_G_B_locus.png)

# S4. Closed-form biases of the simple estimators for a rotated Lorentzian

With $\Delta = f_\mathrm{res} - f$ and $G - G_\mathrm{off} = A(\Gamma\cos\varphi - \Delta\sin\varphi)/(\Delta^2 + \Gamma^2)$, $dG/d\Delta = 0 \iff \sin\varphi\,\Delta^2 - 2\Gamma\cos\varphi\,\Delta - \Gamma^2\sin\varphi = 0$, whose maximum is $\Delta_\mathrm{max} = \Gamma(\cos\varphi - 1)/\sin\varphi = -\Gamma\tan(\varphi/2)$, hence $f_{G\max} = f_\mathrm{res} + \Gamma\tan(\varphi/2)$. The peak height above $G_\mathrm{off}$ is $(A/\Gamma)\cos^2(\varphi/2)$ and the curve has a negative lobe $-(A/\Gamma)\sin^2(\varphi/2)$ at $\Delta = \Gamma/\tan(\varphi/2)$. The half-height crossings (level $G_\mathrm{off}$ + half the peak height, $c = \cos^2(\varphi/2)$) solve $c\Delta^2 + 2\Gamma\sin\varphi\,\Delta + \Gamma^2(c - 2\cos\varphi) = 0$, $\Delta_\pm = \Gamma[-\sin\varphi \pm \sqrt{c(2-c)}]/c$, so $\Gamma_\mathrm{hh} = (\Delta_+ - \Delta_-)/2 = \Gamma\sqrt{(2-c)/c} = \Gamma\sqrt{1 + 2\tan^2(\varphi/2)}$ and $f_\mathrm{mid} = f_\mathrm{res} + 2\Gamma\tan(\varphi/2)$. Checked on noise-free model curves ($A$ = 1 mS, $G_\mathrm{off}$ = 0.1 mS, window −12…+6 kHz; `results/v2/review/bias_checks.md`): with the half level referred to the true $G_\mathrm{off}$, $\Gamma_\mathrm{hh}/\Gamma$ matches $\sqrt{1 + 2\tan^2(\varphi/2)}$ within 7.4 × 10⁻⁵ and the midpoint matches $2\Gamma\tan(\varphi/2)$ within 0.002 Hz on the 1 Hz grid, for φ = 0…−40° and Γ = 65 and 1600 Hz, with both crossings inside the window and convergence on finer grids. The operational estimator A takes the baseline from the first 100 samples, and on a wide resonance these lie on the dispersive tail $(A/\Delta)\sin\varphi$ and on the Lorentzian skirt: at Γ = 1600 Hz the estimated baseline is 0.118–0.198 mS instead of 0.100, and $\Gamma_\mathrm{hh}/\Gamma$ is 0.965–0.995 for every φ, φ = 0 included (0.983), against 1.000–1.125 in theory; at Γ = 65 Hz the baseline is within 3.5 % and the closed forms hold to 0.005. On the data, the widening predicted by Eq. (5) with the fitted angles is +1.4…+7.9 % on the liquid sweeps ($n$ = 3–9); the narrowing of the half-height width in liquid (Fig. S10) is this baseline effect, not a crossing cut by the window, which does not occur. The argmax bias does not depend on the baseline (−3.0/−2.8 Hz at φ = −5°, Γ = 65 Hz … −582/−582 Hz at −40°, 1600 Hz; `results/closed_forms_check.csv`). A symmetric Lorentzian with constant background fitted to a rotated one is biased by 1.9–2.1 Γ tan(φ/2) in frequency and over-estimates Γ by 2–35 % between −8° and −28°; with a linear background Γ is right to 0.2 % and the frequency bias is ≈1.25 Γ tan(φ/2).

**Sign convention.** Johannsmann et al. print Eq. 13 with $+\Delta\sin\varphi$ in $G$ and $+\Delta\cos\varphi$ in $B$; with one $\varphi$ in both lines that is not a single rotation (the lines correspond to $\varphi$ and $-\varphi$). Fitting $G$ alone, the two conventions are observationally identical and differ only in the sign quoted for $\varphi$; the main text uses the rotation form, in which the fitted angle is negative on both boards and the maximum of $G$ lies below $f_\mathrm{res}$. On the data the measured $f_{G\max} - f_\mathrm{res}$ is negative on every liquid sweep and on every air sweep with $n \ge 3$ (Table S9), as the convention requires. Two exceptions to the sign of the closed form: on the fundamental of the second instrument in liquid the fitted φ is slightly positive (+0.7…+1.2°) while the maximum still lies 6–9 Hz below $f_\mathrm{res}$ (under 0.05 Γ), and on three air sweeps at $n$ = 1 of the first instrument the maximum lies 2–3 Hz above it.

**The differential bias on the data.** Per dataset, liquid and overtone, $\Delta f_A - \Delta f_P$ (−150 to −646 Hz on $n$ = 3–9) is the change of $f_{G\max} - f_\mathrm{res}$ between liquid and air; the change of the sweep-by-sweep mean of $\Gamma\tan(\varphi/2)$ predicts it within 68 Hz, i.e. within 3.7 % of $\Delta\Gamma$ (`results/v2/review/bias_differential.csv`). The remaining $\Delta f_P - \Delta f_\mathrm{KG}$ (−205 to +29 Hz in water and isopropanol) lies outside the bias law and is not explained by it.

![Fig. S3. Conductance (dots) with the phase-shifted Lorentzian (solid) and the symmetric Lorentzian with linear background (dashed) on ±3 $\Gamma_\mathrm{hh}$ for three sweeps of DS-2; below, the residuals in percent of the range of $G$.](../figures_v2/si/fig04_fits_residuals.png)

# S5. Fitting: window, initialisation, acceptance gate, fallback rate, residuals, repeatability

Window $|f - f_{G\max}| \le 3\Gamma_\mathrm{hh}$, clipped by the sweep edge on the right on 27 of 120 sweeps: DS-2 water at $n$ = 9 (2.9 Γ available) and isopropanol at $n$ = 5–9 (2.2–3.0 Γ); DS-3 all four liquids at $n$ = 9 (2.5–2.9 Γ) and glucose 10 % at $n$ = 7 (2.9 Γ); seeds $f_{G\max}$, $\Gamma_\mathrm{hh}$, $\varphi = 0$, $G_\mathrm{off} = \min G$, $A$ from the range of $G$; frequencies scaled to kHz about the seed and conductances to mS; Levenberg–Marquardt with tolerances 10⁻¹². Gate (instrument constants): convergence, $f_\mathrm{res}$ inside the window, $0.3 \le \Gamma/\Gamma_\mathrm{hh} \le 3$, $|\varphi| \le 60^\circ$, rms residual ≤ 5 % of the range; the limits were set at about ten times the observed values on DS-2 and never fired: 45/45 fits of DS-2 and 75/75 of DS-3 converged and were accepted (fallback rate 0 %; this refers to the numerical acceptance criteria only, not to the fold decision). Residuals (rms, percent of the range of $G$): phase-shifted 1.0–2.7 % in air and 0.15–0.65 % in liquid on DS-2, 0.9–1.4 % and 0.2–0.8 % on DS-3; symmetric Lorentzian with linear background 3.0–4.2 % and 0.8–3.5 % (DS-2), 1.8–4.2 % and 0.7–3.8 % (DS-3), always S-shaped (Fig. S3). The fit's covariance gives 0.1–0.8 Hz on $f_\mathrm{res}$, an order of magnitude below the replica scatter, because the residual is structured; the replica scatter is the number quoted. Repeatability over the three sweeps of a plateau (Fig. S4): DS-2, $f_\mathrm{res}$ 1.5–23 Hz in air (the air baseline was still drifting at −0.3 to −2 Hz/min) and 0.3–29 Hz in liquid, Γ ≤ 2.3 Hz in air and ≤ 38 Hz in liquid (the two-state sweep; ≤ 13 Hz otherwise); DS-3, $f_\mathrm{res}$ ≤ 2.4 Hz in air and ≤ 7.6 Hz in liquid, Γ ≤ 0.7 and ≤ 4.5 Hz. The magnitude estimator's −3 dB width is undefined inside the window on 15 of 45 (DS-2) and 33 of 75 (DS-3) sweeps; the half-height width of $G$ is two-sided on all 120.

**Instrument software and offline analysis.** The reconstruction, the smoothing, the fold rule, the estimator A, the phase-shifted fit and its gate are the algorithm of the instrument software (`software/openQCM/processors/impedanceChain.py`, `software/openQCM/core/lorentzian.py`). The values of this work were computed offline by `research/paper/analysis/qcmchain.py`, a re-implementation written from the equations; on the 45 sweeps of DS-2 it agrees with the reference values produced by the instrument code (`software/tests/data/psl_expected_2026-09-11.json`, checked by the software's regression test) to 4 × 10⁻⁶ Hz on $f_\mathrm{res}$, 8 × 10⁻⁶ Hz on Γ and 7 × 10⁻⁷ ° on φ. Four differences: (i) during acquisition the instrument thins the fit window to 300 points after the reconstruction, while the offline analysis fits every point of the sweep; on the 120 sweeps the thinned fit differs from the full one by at most 0.29 Hz (DS-2) and 0.41 Hz (DS-3) on $f_\mathrm{res}$ and 0.47 and 0.53 Hz on Γ (this is not a simulation of the live acquisition, whose samples are the same; the software regression test checks the full-grid fit against the reference values to 10⁻³ Hz); (ii) the instrument latches the fold decision over two sweeps, the offline analysis decides per sweep, which matters only for the threshold sweep of S3; (iii) the files of DS-3, written by an earlier software version that removed the attenuator with 0.600 V instead of 0.6107 V, are converted by `data.py` before entering the same chain, and no software test covers them; (iv) the magnitude estimator M, the firmware carry-over correction (S7) and all plateau, shift and Kanazawa–Gordon statistics exist only in `research/paper/analysis/`.

**Sensitivity to the analysis choices.** The choices of this analysis have no physical reference, and the analysis is retrospective: it was designed on the same data. Thirteen scenarios rerun A and P on all 120 sweeps, one change at a time (`run_sensitivity.py`, `results/v2/review/sensitivity.md`): fold threshold 0.87 and 0.89, windows ±2 and ±2.5 $\Gamma_\mathrm{hh}$ and a symmetric window limited by the sweep edge, baseline from 50 or 200 samples, no smoothing, firmware correction, the instrument's 300-point thinning, and, as diagnostic extremes, the fold forced on every sweep or on none. Nothing was tuned on Kanazawa–Gordon. In water the fit is closer to the theory than the conductance maximum on all eight overtone–instrument pairs in every scenario, forced ones included (mean $|\epsilon_f|$ 7.5–8.0 % against 26–27 % in the alternative settings; 9.7 % against 57 % with every sweep folded). For the bandwidth the two estimators are comparable: the fit is the better one on three to six of the eight pairs, with mean $|\epsilon_\Gamma|$ 3.6–5.4 % against 3.9–5.8 %. Only DS-2 water at $n$ = 3 is on the fold threshold; the alternative settings change one or two of its three decisions and no other, and move its Δf by up to 24 Hz and ΔΓ by up to 45 Hz ($\epsilon_\Gamma$ +7.3…+13.2 %, KG-1 1.002–1.027). The window width is the largest effect elsewhere: ±2 $\Gamma_\mathrm{hh}$ moves ΔΓ by up to 59 Hz (4.7 %) and lowers the smallest KG-1 ratio to 0.82; the edge-limited symmetric window moves Δf and ΔΓ by up to 25 and 29 Hz, all at $n$ = 9. Baseline length and thinning move nothing above 0.5 Hz. The gate rejects no fit in any alternative setting. The KG-3 deviations keep their sign and order in every scenario (isopropanol −1.4…−0.7 % in frequency and +0.7…+2.1 % in bandwidth on average; glucose −3.6…−3.5 % and −2.0…−1.7 %). Not reconstructible from the dumps: the live fold latch over consecutive sweeps and the transient of the sweep (S11).

**Uncertainty of the Kanazawa–Gordon comparisons.** With three sweeps per plateau, standard uncertainties are indicative (`run_kg_uncertainty.py`, `results/v2/review/kg_uncertainty.md`). For KG-3, $R = (L - A_0)/(W - A_0)$ depends on the air value $A_0$ through $\partial R/\partial A_0 = (R - 1)/(W - A_0)$, so the air reference does not cancel; propagating the standard errors of the three plateau means, it contributes up to 28 % of $u(R)$. The glucose deviations are −4.40 ± 0.12 % (5 %, $n$ = 3, frequency) and in frequency lie 10 to 44 standard uncertainties from zero: they are systematic. For KG-1, $u$ is 0.0002–0.019 (largest for the fold-threshold group), and including the covariance of $f$ and Γ from the same fit changes it by a factor 0.76–3.5. For KG-2 the slopes of $\log(\mathrm{shift}/n)$ of the fit have standard errors of 0.006–0.055 with two degrees of freedom; on the first instrument they are steeper than −0.5 (up to 8 standard errors for Γ in water), on the second within 1.3; leaving out one overtone moves a slope by up to 0.12. Plateau scatter is quoted as the quadrature sum of replica standard deviations, a descriptive measure.

**The fundamental.** The ranges of the main text exclude $n = 1$. In air the half-bandwidth grows with the overtone on both sensors from $n = 3$ on, but the fundamental does not follow: 66 Hz against 76 Hz at $n = 3$ on the first sensor, 115 Hz against 51 Hz on the second, where it is the widest resonance of the five. In water the fundamental of the first instrument reads $\epsilon_f$ = +2.0 % but $\epsilon_\Gamma$ = +29 %, ratio $\Delta\Gamma_1/(-\Delta f_1)$ = 1.27 (isopropanol +4.2 %, +36 %, 1.31), outside the range of its overtones; on the second instrument it is close to them (+7.5 %, +6.5 %, 0.99). All values are in Tables S2, S3 and S6 ($n = 1$ rows).

![Fig. S4. Standard deviation over the three plateau sweeps of $f_\mathrm{res}$ (left) and Γ (right) per estimator, overtone and load, DS-2.](../figures_v2/si/fig09_repeatability.png)

# S6. Forward model, board phase, resistive standards

**Conditioning of the inversion.** The inversion is least well conditioned near the series resonance, where $R_\mathrm{el}$ is the difference of two close numbers: a relative error $\epsilon$ on $M$ becomes $\epsilon\,(1 + R_{17}/R_m)$ on the motional resistance $R_m$, i.e. 1.3–2.4 $\epsilon$ in air ($R_m/R_{17}$ = 0.7–4) and 1.04–1.08 $\epsilon$ in liquid ($R_m/R_{17}$ = 12–24). The resonance frequency and the bandwidth depend on the shape of $G(f)$ and are much less sensitive (item vii below).

**Board phase.** A board phase does not multiply the admittance; it multiplies the measured transfer function, $H_\mathrm{meas} = He^{j\phi_b}$. Inverting exactly with that phase gives $Y' = 1/[(Z_\mathrm{el} + R_{17})e^{-j\phi_b} - R_{17}]$, a Möbius transformation of $Y_\mathrm{el} = 1/Z_\mathrm{el}$ that reduces to the rotation $Y_\mathrm{el}e^{j\phi_b}$ only when $|Z_\mathrm{el}| \gg R_{17}$. A Butterworth–Van Dyke crystal of known $f_s$, Γ, $R_1$, $C_0$ was sent through the divider and the detector laws with a board phase on $\angle H$, an offset δ, the fold, the ADC quantisation and the firmware carry-over, and through the same chain and estimators (`run_forward_model.py`, `results/forward_model.md`). Findings: (i) the fitted angle equals the imposed board phase to 0.7° on the liquid-like cases and to 1° on the air-like ones, except the one case where the offset triggers a spurious fold; (ii) with $\phi_b = 0$ both estimators recover $f_s$ to the grid; (iii) with $\phi_b = -8$ to $-25^\circ$ the maximum of $G$ is off by −91 to −743 Hz on liquid-like cases, the phase-shifted fit by −9 to −59 Hz (≤2 % of Γ), the symmetric fit by −96 to −833 Hz; (iv) the residual of the phase-shifted fit scales as $\approx -0.34\,\Gamma\,(R_{17}/R_1)$ at $\phi_b = -20^\circ$: −344 Hz at $R_1 = R_{17}$ and −12 Hz at 1.6 kΩ for Γ = 1 kHz, so for air-like cases (Γ = 65–190 Hz, $R_1$ = 36–204 Ω) −12 to −39 Hz, a third to a half of the argmax bias for $R_1/R_{17} \ge 1.8$ and three quarters or more at $R_1/R_{17}$ = 0.7; (v) with a fold, δ is removed and does not move $f_\mathrm{res}$ or Γ (≤0.5 Hz for δ = −3…+7°); (vi) without a fold, ±5° of δ enters the fitted angle almost one to one and moves $f_\mathrm{res}$ by ≤11 Hz (15 Hz where a spurious fold is declared) and Γ by ≤7 Hz; (vii) ±5 % on the slope of the magnitude channel, applied to $\log_{10}|K\,H|$ before the nominal compensation, is a magnitude error of 1–10 % (largest in air) and moves the fitted $f_\mathrm{res}$ by ≤8 Hz and Γ by ≤24 Hz (≤1.5 % of Γ) on the water-like case and by ≤22 and ≤28 Hz on the isopropanol-like one, Γ by up to 10 Hz on the 65 Hz air resonance, and $R_m = 1/G_\mathrm{max}$ by up to 22 %; even with an ideal magnitude channel $R_m$ is 24–39 % low in liquid; (viii) the firmware carry-over moves $f_\mathrm{res}$ by ≈2 Hz; (ix) the smoothing widens a 65 Hz half-bandwidth by 6.5 Hz (+10 %) and a 190 Hz one by 3.5 Hz, negligible in liquid.

The repository's two-channel forward model, which fits a BVD crystal through the divider and the detector laws to $V_\mathrm{MAG}$ and $V_\mathrm{PHS}$ jointly with a board phase inside the modulus, gives $\phi_b = -7.6, -13.8, -19.9, -22.1, -20.4^\circ$ in air on the first instrument (DS-2), equal to the P angle within 0.4–0.8° on $n = 1$–7. The short and 50 Ω standards measured on the same front end (1–51 MHz) give phase slopes of 0.27–0.40° MHz⁻¹ (0.74–1.10 ns), i.e. 1.4–2.0° at 5 MHz and 12–18° at 45 MHz, and read $M$ 4–16 % low (8–14 % at 5 MHz); the fitted angle grows roughly as $f^{0.55}$ (Fig. S11). A least-squares decomposition $\varphi = \varphi_0 - 360^\circ f\tau$ gives $\varphi_0 = -7.0^\circ$, τ = 1.28 ns (rms 1.2°) for the first instrument in air and $\varphi_0 = -8.2^\circ$, τ = 1.31 ns (rms 2.6°) for the second instrument, an approximation whose parameters move when $n = 1$ is excluded.

![Fig. S5. Forward model. Left: error of three estimators against $R_1/R_{17}$ for a board phase of −20° on the transfer function (Γ = 1 kHz). Right: error in units of Γ against the board phase for four measured-like cases; solid: phase-shifted fit; dotted: maximum of $G$.](../figures_v2/si/fig10_forward_model.png)

# S7. Firmware effects: carry-over and frequency steps

**Carry-over.** Firmware versions up to 0.1.5c did not reset the per-point sums, so each printed point carried 1/500 of the previous one (+0.2 % on the counts). The recursion is exact and was undone offline on the counts ($m_i = v_i - v_{i-1}/500$). On DS-2 it changes $f_\mathrm{res}$ by ≤2.2 Hz and Γ by ≤1.7 Hz on 43 of 45 sweeps with P and φ by ≤0.2°; the exceptions are the threshold sweep of S3, whose fold decision flips ($f_\mathrm{res}$ +37 Hz with P, +111 Hz with A; φ +4.3°), and one water sweep at $n$ = 9 (+10 Hz on $f_\mathrm{res}$, −18 Hz on Γ). With A the changes are larger (≤2 Hz on 21 of 45 sweeps, up to 111 Hz). On DS-3 it changes $f_\mathrm{res}$ by ≤2 Hz (P; ≤6 Hz with A), Γ by ≤2 Hz and φ by ≤0.2°. Over the 120 sweeps the fit moves by ≤2 Hz on 115 and by ≤4 Hz on 118. The A and P ranges of Table S5 move by ≤2 percentage points (the M rows by up to 3.4) (corrected variant: DS-2 P $\epsilon_f$ = −1.6…+7.8 %, $\epsilon_\Gamma$ = −4.3…+7.3 %; DS-3 P +6.0…+13.0 %, −4.4…+4.6 %); the bias law gives +14 ± 30 Hz on 120 sweeps. Fig. S6 shows the differences on the shifts.

**Frequency steps.** The sweep requests steps of 1 Hz, but the firmware of both instruments computes the 32-bit tuning word of the AD9851, for a 125 MHz clock, in single precision (24 significant bits). The synthesised frequency is therefore rounded to multiples of 0.47, 0.93, 1.86, 3.73 and 3.73 Hz on $n$ = 1, 3, 5, 7 and 9, instead of the 0.029 Hz of the DDS, with an error of at most half a step and zero mean. On $n$ = 1 and 3 every request still gives a different frequency; on $n$ = 5 the 18 001 requests give about 9700 distinct frequencies, on $n$ = 7 and 9 about 4800. The raw liquid sweeps at $n$ = 7 and 9 show the corresponding ripple, with the period of 3.73 Hz expected for a 125 MHz clock, on both instruments. The files store the requested frequency, which is the axis of every result of this work. To measure the effect, the raw samples of the 120 sweeps were moved from the synthesised to the requested frequency along the local slope of the signal, and the analysis was repeated (`run_frequency_grid.py`, `results/v2/review/frequency_grid.md`). This is an upper bound, because it assumes a reading that follows every step completely, while the measured ripple is at most half of that. With P, $f_\mathrm{res}$ changes by at most 0.9 Hz, Γ by at most 1.7 Hz and φ by at most 0.11°; with A, $f_\mathrm{res}$ by at most 3 Hz and the width by at most 3.8 Hz. No fold decision changes. On the shifts of the plateau means P moves by at most 0.5 Hz in $\Delta f_n$ and 0.8 Hz in $\Delta\Gamma_n$.

![Fig. S6. Difference of the air-to-liquid shifts between the firmware-corrected and the as-acquired variants, both datasets, estimators A and P.](../figures_v2/si/figS_firmware_correction.png)

# S8. The raw-magnitude baseline and the production datalogs

**Magnitude-only estimator from the sweeps (M).** Maximum of the divider ratio in dB on the same grid and its −3 dB full width where it exists (Table S4 and Fig. S7): $\epsilon_f$ = +52…+92 % (DS-2) and +50…+116 % (DS-3) on $n$ = 3–9, growing with the overtone; the width is undefined inside the window for $n \ge 7$ in liquid and reaches 6 kHz at $n$ = 5. **Production datalog of the first instrument** (same instants as the impedance datalog, Fig. S8): maximum of the baseline-corrected magnitude and its −0.3 dB width; on the last 10 min of each plateau (95 of 486 rows were exact duplicates written in bursts and were dropped) $\epsilon_f$ = +51, +69, +76, +89 % (water, $n$ = 3–9) and +57, +74, +85, +90 % (isopropanol), against +23, +29, +22, +18 % and +22, +27, +22, +22 % for the live A estimator; the −0.3 dB width changes by 0.8–3.7 kHz (water) and 1.1–6.4 kHz (isopropanol) where the theory's ΔΓ is 1.2–2.7 kHz. The live A estimator reproduces the offline analysis of the dumped sweeps within the plateau drift (Table S12).

![Fig. S7. Error metrics on overtones 3–9 for six estimators on both datasets: $\epsilon_f$, $\epsilon_\Gamma$ (water and isopropanol) and $r_n$ (all liquids). M, magnitude maximum; A, conductance maximum with half-height width; MP, half-height midpoint; S+, symmetric Lorentzian with linear background; C, Butterworth–Van Dyke circle; P, phase-shifted Lorentzian. The width of M (half of the −3 dB width) exists on some overtones only, and five of its points lie outside the axes.](../figures_v2/si/figS_estimator_errors.png)

![Fig. S8. The run of the first instrument as logged by the instrument: the impedance chain (left; A live) and the production magnitude chain at the same instants (right); overtone-normalised frequency relative to the air plateau, dissipation factor, and the production −0.3 dB width.](../figures_v2/si/figS_datalogs_0911.png)

# S9. Glucose series: reference values, concentration lines, the 5 % offset, the fit window

**Reference.** The 5 and 10 % w/v solutions were commercial glucose solutions for infusion; the 7.5 % w/v solution is a 1:1 volume mixture of the two. The reference $\sqrt{\rho\eta}/\sqrt{\rho\eta}_w$ is interpolated in the CRC table of aqueous D-glucose at 20 °C [@CRC84] at the molar concentration $c = 10\,c_{w/v}/M$ ($M$ = 180.16 g mol⁻¹), with water at 20 °C (0.9982 g cm⁻³, 1.002 mPa s) as the reference row (`run_glucose_kg3.py`). The viscosity of Bredée and de Booys at 25 °C [@Bredee1940] with the density formula of Jackson [@NBS1916] gives the same ratio within 0.3 % (Table S13). Table S13 also gives the measured ratios per overtone, their deviation from the reference and the fraction of the glucose increment $\sqrt{\rho\eta}/\sqrt{\rho\eta}_w - 1$ that each channel captures.

**Concentration lines.** Relative to water, the fitted resonance moves by −72 Hz (fundamental) to −307 Hz (9th) at 10 % w/v (−17 to −128 Hz at 5 %) and broadens by +94 to +379 Hz at 10 %; lines through the four concentrations have slopes −7.1, −13.8, −17.8, −24.7, −30.4 Hz per % w/v in $\Delta f_n$ and +9.2, +13.1, +16.6, +28.0, +37.8 Hz per % in $\Delta\Gamma_n$ (Fig. S9). The 5 % plateau is less loaded than the line on every overtone: +10 to +18 Hz in Δf and −9 to −14 Hz in ΔΓ, constant in hertz over $n$ rather than ∝ √n, so not an error of ρη. Drift cannot explain it: the slope of $f_\mathrm{res}$ over the three replicas is ≤0.4 Hz/min inside the glucose plateaus and −0.2 to −1.0 Hz/min in water, the 5 % plateau is 4.3 min off the line of plateau times against concentration, so a time-linear drift maps into at most ≈4 Hz, and explaining the residual by drift alone would need −2 to −4 Hz/min, three to sixteen times what is measured (`results/glucose_tables_asis.md`). Without a return to water between concentrations the experiment cannot tell a property of the first solution from a step of the instrument. Read through KG, the ratio $\rho\eta/(\rho\eta)_w$ from the bandwidth exceeds that from the frequency on $n$ = 7 and 9 (1.36 and 1.42 against 1.27 and 1.30 at 10 %, the squares of $R_{\Gamma,n}$ and $R_{f,n}$ of main-text Fig. 7c); the ±3Γ fit window is clipped by the sweep edge there (2.5–2.6 Γ on the right at $n$ = 9), and refitting with a symmetric window limited by the edge moves the $n$ = 9 ratio from 1.418 to 1.395, a fifth of the gap, and nothing at $n$ = 7; the rest is unexplained. A roughness term, which in the Daikhin–Urbakh description adds to Δf without a counterpart in ΔΓ [@DaikhinUrbakh1996; @DaikhinUrbakh1997], would act in the opposite direction and is not supported.

**The glucose ratios in detail.** The nominal concentrations 5, 7.5 and 10 % w/v correspond to 4.92, 7.31 and 9.65 % by mass; the temperature dependence of $\sqrt{\rho\eta}/\sqrt{\rho\eta}_w$ is about 0.1 %/K. Measured against the increment that glucose adds to water, the frequency captures 59–72 % of it and the bandwidth 76–86 %. The frequency ratio is 4–5 % low at $n = 3$ and 2 % low at $n = 9$; the bandwidth ratio is within ±2 % on $n$ = 7 and 9 and 3–5 % low on $n$ = 3 and 5. In concentration units, the bandwidth reads the three solutions 1.1–1.3 % w/v low and the frequency 2.0–2.5 % w/v low; on $n = 7$ the bandwidth reads them within 0.5 % w/v. The scatter within a plateau is 0.3–1.7 Hz on $f_\mathrm{res}$ and 0.2–1.3 Hz on Γ; divided by the water–air shift of the same overtone (the Kanazawa–Gordon sensitivity), the median single-sweep scatter of the four liquid plateaus corresponds to 0.04–0.08 % of relative $\sqrt{\rho\eta}$ from the frequency and 0.01–0.06 % from the bandwidth on $n$ = 3–9 (0.12 % from the bandwidth at $n$ = 1), about 0.01–0.06 % w/v. This is the scatter of a single sweep within one session, not a validated resolution; a plateau mean would need the uncertainty of the reference and independent sweeps. The steps between concentrations exceed the replica scatter by 14 standard deviations or more from water to 5 % and by 34 or more for the steps of 2.5 % w/v (Table S11). The relative $\sqrt{\rho\eta}$ estimated from the shifts is linear in the concentration, with a slope of 0.0131 per % w/v and the 5 % point 0.008 below the line (Table S11).

![Fig. S9. Shifts relative to water of the fitted resonance frequency, half-bandwidth and dissipation against glucose concentration, one line per overtone (least squares with intercept).](../figures_v2/si/figS_glucose_lines.png)

![Fig. S10. The half-height width against the fitted Γ: rotation widens it (air, above the identity), the baseline on the skirt narrows it (liquid, below).](../figures_v2/si/figS_halfheight_width.png){width=0.8}

![Fig. S11. The rotation angle against frequency for air (open symbols) and water (filled) on both instruments, with the phase of a pure delay for the two delays measured on the resistive standards of the first instrument.](../figures_v2/si/figS_phi_vs_frequency.png){width=0.8}

![Fig. S12. KG-2 on log–log axes: $-\Delta f_n/n$ (blue) and $\Delta\Gamma_n/n$ (brown) against $n$ for A (open) and P (filled) with the fitted slopes on $n$ = 3–9 and the KG line of slope −1/2.](../figures_v2/si/figS_kg2_loglog.png)

# S10. Tables

**Table S2.** Resonance frequency, half-bandwidth, dissipation and rotation angle per dataset, medium and overtone (mean ± sd of three sweeps). A = maximum of $G$ + half height; P = phase-shifted Lorentzian; fold = number of sweeps on which the phase reading folds.

| dataset | medium | n | f (A) [Hz] | f (P) [Hz] | Γ (A) [Hz] | Γ (P) [Hz] | D (A) [10⁻⁶] | D (P) [10⁻⁶] | φ (P) [°] | fold |
|---|---|---|---|---|---|---|---|---|---|---|
| DS-2 | air | 1 | 5004598 ± 2 | 5004596 ± 2 | 65.4 ± 0.2 | 65.6 ± 0.1 | 26.1 | 26.2 | -8.0 ± 0.05 | 3/3 |
| DS-2 | air | 3 | 14988738 ± 8 | 14988740 ± 7 | 78.0 ± 0.1 | 76.0 ± 0.1 | 10.4 | 10.1 | -14.5 ± 0.03 | 3/3 |
| DS-2 | air | 5 | 24973688 ± 13 | 24973699 ± 13 | 108.0 ± 0.8 | 102.4 ± 0.7 | 8.6 | 8.2 | -20.6 ± 0.06 | 3/3 |
| DS-2 | air | 7 | 34957566 ± 22 | 34957593 ± 21 | 158.7 ± 2.6 | 147.6 ± 2.3 | 9.1 | 8.4 | -22.9 ± 0.04 | 3/3 |
| DS-2 | air | 9 | 44943110 ± 23 | 44943157 ± 23 | 203.7 ± 0.8 | 188.7 ± 1.0 | 9.1 | 8.4 | -26.8 ± 0.00 | 3/3 |
| DS-2 | water | 1 | 5003826 ± 3 | 5003909 ± 2 | 937.0 ± 3.2 | 934.5 ± 3.9 | 374.5 | 373.5 | -5.0 ± 0.02 | 3/3 |
| DS-2 | water | 3 | 14987288 ± 52 | 14987478 ± 16 | 1318.2 ± 33.1 | 1351.4 ± 38.2 | 175.9 | 180.3 | -15.0 ± 2.45 | 1/3 |
| DS-2 | water | 5 | 24971737 ± 24 | 24972088 ± 13 | 1582.0 ± 2.0 | 1645.6 ± 1.0 | 126.7 | 131.8 | -24.0 ± 0.04 | 0/3 |
| DS-2 | water | 7 | 34955379 ± 19 | 34955726 ± 18 | 1822.9 ± 2.8 | 1871.6 ± 3.2 | 104.3 | 107.1 | -22.5 ± 0.05 | 0/3 |
| DS-2 | water | 9 | 44940695 ± 37 | 44941165 ± 29 | 2099.7 ± 0.5 | 2130.1 ± 9.6 | 93.4 | 94.8 | -27.9 ± 0.23 | 0/3 |
| DS-2 | isopropanol | 1 | 5003555 ± 2 | 5003656 ± 2 | 1285.6 ± 0.5 | 1296.9 ± 0.5 | 513.9 | 518.4 | -5.0 ± 0.02 | 3/3 |
| DS-2 | isopropanol | 3 | 14986825 ± 3 | 14987054 ± 5 | 1670.5 ± 1.1 | 1718.6 ± 1.2 | 222.9 | 229.3 | -14.2 ± 0.18 | 0/3 |
| DS-2 | isopropanol | 5 | 24971122 ± 10 | 24971627 ± 1 | 2025.1 ± 4.4 | 2166.8 ± 12.6 | 162.2 | 173.5 | -24.7 ± 0.17 | 0/3 |
| DS-2 | isopropanol | 7 | 34954645 ± 5 | 34955093 ± 0 | 2383.2 ± 1.8 | 2569.8 ± 2.2 | 136.4 | 147.0 | -21.4 ± 0.11 | 0/3 |
| DS-2 | isopropanol | 9 | 44939783 ± 1 | 44940476 ± 12 | 2709.8 ± 3.1 | 2925.5 ± 11.6 | 120.6 | 130.2 | -27.2 ± 0.04 | 0/3 |
| DS-3 | air | 1 | 5000106 ± 1 | 5000107 ± 1 | 110.0 ± 0.7 | 114.7 ± 0.7 | 44.0 | 45.9 | -7.3 ± 0.13 | 3/3 |
| DS-3 | air | 3 | 14977476 ± 1 | 14977481 ± 1 | 52.6 ± 0.1 | 51.2 ± 0.1 | 7.0 | 6.8 | -19.7 ± 0.03 | 3/3 |
| DS-3 | air | 5 | 24955252 ± 1 | 24955258 ± 1 | 70.0 ± 0.1 | 66.9 ± 0.1 | 5.6 | 5.4 | -19.5 ± 0.02 | 3/3 |
| DS-3 | air | 7 | 34931726 ± 2 | 34931742 ± 2 | 106.2 ± 0.3 | 98.3 ± 0.2 | 6.1 | 5.6 | -25.3 ± 0.05 | 3/3 |
| DS-3 | air | 9 | 44909699 ± 3 | 44909726 ± 2 | 152.3 ± 0.1 | 139.8 ± 0.1 | 6.8 | 6.2 | -27.9 ± 0.05 | 3/3 |
| DS-3 | water | 1 | 4999377 ± 3 | 4999384 ± 1 | 811.1 ± 1.4 | 831.0 ± 1.5 | 324.5 | 332.5 | 0.7 ± 0.03 | 3/3 |
| DS-3 | water | 3 | 14976009 ± 3 | 14976163 ± 3 | 1170.8 ± 1.3 | 1196.4 ± 1.9 | 156.4 | 159.8 | -18.8 ± 0.03 | 3/3 |
| DS-3 | water | 5 | 24953443 ± 5 | 24953662 ± 4 | 1571.3 ± 1.1 | 1640.4 ± 0.6 | 125.9 | 131.5 | -14.4 ± 0.02 | 0/3 |
| DS-3 | water | 7 | 34929332 ± 3 | 34929765 ± 5 | 1806.6 ± 2.3 | 1800.1 ± 0.1 | 103.4 | 103.1 | -28.7 ± 0.01 | 0/3 |
| DS-3 | water | 9 | 44906947 ± 36 | 44907503 ± 8 | 2111.9 ± 2.4 | 2129.1 ± 4.5 | 94.1 | 94.8 | -31.9 ± 0.03 | 0/3 |
| DS-3 | glucose 5 % | 1 | 4999359 ± 2 | 4999367 ± 0 | 837.5 ± 0.4 | 857.1 ± 0.8 | 335.0 | 342.9 | 0.9 ± 0.01 | 3/3 |
| DS-3 | glucose 5 % | 3 | 14975959 ± 2 | 14976123 ± 0 | 1214.3 ± 0.2 | 1240.7 ± 0.2 | 162.2 | 165.7 | -19.5 ± 0.01 | 3/3 |
| DS-3 | glucose 5 % | 5 | 24953369 ± 3 | 24953588 ± 1 | 1627.6 ± 2.4 | 1703.3 ± 0.5 | 130.5 | 136.5 | -14.4 ± 0.00 | 0/3 |
| DS-3 | glucose 5 % | 7 | 34929237 ± 4 | 34929667 ± 1 | 1905.2 ± 0.8 | 1918.9 ± 0.3 | 109.1 | 109.9 | -28.1 ± 0.01 | 0/3 |
| DS-3 | glucose 5 % | 9 | 44906784 ± 7 | 44907375 ± 1 | 2251.6 ± 4.0 | 2303.8 ± 0.8 | 100.3 | 102.6 | -31.0 ± 0.04 | 0/3 |
| DS-3 | glucose 7.5 % | 1 | 4999332 ± 3 | 4999341 ± 0 | 869.0 ± 0.2 | 888.7 ± 0.9 | 347.6 | 355.5 | 1.1 ± 0.01 | 3/3 |
| DS-3 | glucose 7.5 % | 3 | 14975895 ± 4 | 14976075 ± 1 | 1252.1 ± 0.3 | 1284.0 ± 0.5 | 167.2 | 171.5 | -20.2 ± 0.01 | 3/3 |
| DS-3 | glucose 7.5 % | 5 | 24953306 ± 5 | 24953536 ± 1 | 1672.6 ± 1.8 | 1754.4 ± 0.8 | 134.1 | 140.6 | -14.5 ± 0.01 | 0/3 |
| DS-3 | glucose 7.5 % | 7 | 34929154 ± 14 | 34929594 ± 1 | 1968.6 ± 1.1 | 1999.1 ± 0.2 | 112.7 | 114.5 | -27.8 ± 0.00 | 0/3 |
| DS-3 | glucose 7.5 % | 9 | 44906672 ± 3 | 44907291 ± 0 | 2323.1 ± 5.7 | 2403.7 ± 1.4 | 103.5 | 107.1 | -30.7 ± 0.02 | 0/3 |
| DS-3 | glucose 10 % | 1 | 4999304 ± 3 | 4999311 ± 0 | 902.1 ± 0.7 | 924.9 ± 0.9 | 360.9 | 370.0 | 1.2 ± 0.01 | 3/3 |
| DS-3 | glucose 10 % | 3 | 14975822 ± 2 | 14976023 ± 0 | 1292.4 ± 0.9 | 1329.0 ± 0.8 | 172.6 | 177.5 | -20.8 ± 0.03 | 3/3 |
| DS-3 | glucose 10 % | 5 | 24953248 ± 3 | 24953483 ± 1 | 1719.4 ± 1.6 | 1808.4 ± 0.8 | 137.8 | 144.9 | -14.6 ± 0.02 | 0/3 |
| DS-3 | glucose 10 % | 7 | 34929080 ± 7 | 34929516 ± 1 | 2036.5 ± 0.9 | 2081.6 ± 2.2 | 116.6 | 119.2 | -27.5 ± 0.02 | 0/3 |
| DS-3 | glucose 10 % | 9 | 44906553 ± 2 | 44907196 ± 3 | 2398.9 ± 2.4 | 2508.4 ± 1.2 | 106.8 | 111.7 | -30.4 ± 0.07 | 0/3 |

**Table S3.** Air-to-liquid shifts for A and P, all datasets and liquids, with the three tests. $\epsilon$ only where ρη is tabulated (water, isopropanol).

| dataset | liquid | n | est. | Δf [Hz] | Δf/n | ΔΓ [Hz] | ΔΓ/n | Δf_KG | ε_f [%] | ε_Γ [%] | r = ΔΓ/(−Δf) | ΔD [10⁻⁶] |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| DS-2 | water | 1 | A | -772 ± 3 | -772 | 872 ± 3 | 872 | -674 | +14.7 | +29.4 | 1.129 | 348.4 |
| DS-2 | water | 3 | A | -1451 ± 52 | -484 | 1240 ± 33 | 413 | -1167 | +24.3 | +6.3 | 0.855 | 165.5 |
| DS-2 | water | 5 | A | -1951 ± 28 | -390 | 1474 ± 2 | 295 | -1506 | +29.5 | -2.1 | 0.756 | 118.1 |
| DS-2 | water | 7 | A | -2187 ± 29 | -312 | 1664 ± 4 | 238 | -1782 | +22.7 | -6.6 | 0.761 | 95.2 |
| DS-2 | water | 9 | A | -2415 ± 44 | -268 | 1896 ± 1 | 211 | -2021 | +19.5 | -6.2 | 0.785 | 84.4 |
| DS-2 | water | 1 | P | -687 ± 3 | -687 | 869 ± 4 | 869 | -674 | +2.0 | +29.0 | 1.265 | 347.3 |
| DS-2 | water | 3 | P | -1262 ± 18 | -421 | 1275 ± 38 | 425 | -1167 | +8.2 | +9.3 | 1.011 | 170.2 |
| DS-2 | water | 5 | P | -1611 ± 19 | -322 | 1543 ± 1 | 309 | -1506 | +7.0 | +2.5 | 0.958 | 123.6 |
| DS-2 | water | 7 | P | -1868 ± 27 | -267 | 1724 ± 4 | 246 | -1782 | +4.8 | -3.3 | 0.923 | 98.6 |
| DS-2 | water | 9 | P | -1991 ± 37 | -221 | 1941 ± 10 | 216 | -2021 | -1.4 | -3.9 | 0.975 | 86.4 |
| DS-2 | isopropanol | 1 | A | -1043 ± 3 | -1043 | 1220 ± 1 | 1220 | -902 | +15.7 | +35.3 | 1.169 | 487.7 |
| DS-2 | isopropanol | 3 | A | -1914 ± 8 | -638 | 1593 ± 1 | 531 | -1562 | +22.5 | +1.9 | 0.832 | 212.5 |
| DS-2 | isopropanol | 5 | A | -2566 ± 17 | -513 | 1917 ± 4 | 383 | -2017 | +27.2 | -5.0 | 0.747 | 153.5 |
| DS-2 | isopropanol | 7 | A | -2921 ± 23 | -417 | 2224 ± 3 | 318 | -2387 | +22.4 | -6.8 | 0.762 | 127.3 |
| DS-2 | isopropanol | 9 | A | -3327 ± 23 | -370 | 2506 ± 3 | 278 | -2706 | +22.9 | -7.4 | 0.753 | 111.5 |
| DS-2 | isopropanol | 1 | P | -940 ± 3 | -940 | 1231 ± 1 | 1231 | -902 | +4.2 | +36.5 | 1.310 | 492.2 |
| DS-2 | isopropanol | 3 | P | -1686 ± 9 | -562 | 1643 ± 1 | 548 | -1562 | +7.9 | +5.1 | 0.974 | 219.2 |
| DS-2 | isopropanol | 5 | P | -2072 ± 13 | -414 | 2064 ± 13 | 413 | -2017 | +2.7 | +2.3 | 0.996 | 165.3 |
| DS-2 | isopropanol | 7 | P | -2501 ± 21 | -357 | 2422 ± 3 | 346 | -2387 | +4.8 | +1.5 | 0.969 | 138.6 |
| DS-2 | isopropanol | 9 | P | -2681 ± 26 | -298 | 2737 ± 12 | 304 | -2706 | -1.0 | +1.1 | 1.021 | 121.8 |
| DS-3 | water | 1 | A | -729 ± 3 | -729 | 701 ± 2 | 701 | -673 | +8.4 | +4.2 | 0.962 | 280.5 |
| DS-3 | water | 3 | A | -1467 ± 3 | -489 | 1118 ± 1 | 373 | -1165 | +25.9 | -4.0 | 0.762 | 149.3 |
| DS-3 | water | 5 | A | -1808 ± 5 | -362 | 1501 ± 1 | 300 | -1504 | +20.2 | -0.2 | 0.830 | 120.3 |
| DS-3 | water | 7 | A | -2394 ± 4 | -342 | 1700 ± 2 | 243 | -1780 | +34.5 | -4.5 | 0.710 | 97.4 |
| DS-3 | water | 9 | A | -2752 ± 36 | -306 | 1960 ± 2 | 218 | -2018 | +36.4 | -2.9 | 0.712 | 87.3 |
| DS-3 | water | 1 | P | -723 ± 1 | -723 | 716 ± 2 | 716 | -673 | +7.5 | +6.5 | 0.991 | 286.6 |
| DS-3 | water | 3 | P | -1317 ± 3 | -439 | 1145 ± 2 | 382 | -1165 | +13.1 | -1.7 | 0.869 | 152.9 |
| DS-3 | water | 5 | P | -1596 ± 4 | -319 | 1573 ± 1 | 315 | -1504 | +6.1 | +4.6 | 0.986 | 126.1 |
| DS-3 | water | 7 | P | -1976 ± 6 | -282 | 1702 ± 0 | 243 | -1780 | +11.0 | -4.4 | 0.861 | 97.4 |
| DS-3 | water | 9 | P | -2223 ± 8 | -247 | 1989 ± 5 | 221 | -2018 | +10.1 | -1.4 | 0.895 | 88.6 |
| DS-3 | glucose 5 % | 1 | A | -747 ± 2 | -747 | 727 ± 1 | 727 | n/a | n/a | n/a | 0.974 | 291.0 |
| DS-3 | glucose 5 % | 3 | A | -1517 ± 2 | -506 | 1162 ± 0 | 387 | n/a | n/a | n/a | 0.766 | 155.1 |
| DS-3 | glucose 5 % | 5 | A | -1883 ± 3 | -377 | 1558 ± 2 | 312 | n/a | n/a | n/a | 0.827 | 124.8 |
| DS-3 | glucose 5 % | 7 | A | -2489 ± 4 | -356 | 1799 ± 1 | 257 | n/a | n/a | n/a | 0.723 | 103.0 |
| DS-3 | glucose 5 % | 9 | A | -2915 ± 8 | -324 | 2099 ± 4 | 233 | n/a | n/a | n/a | 0.720 | 93.5 |
| DS-3 | glucose 5 % | 1 | P | -739 ± 1 | -739 | 742 ± 1 | 742 | n/a | n/a | n/a | 1.004 | 297.0 |
| DS-3 | glucose 5 % | 3 | P | -1358 ± 1 | -453 | 1190 ± 0 | 397 | n/a | n/a | n/a | 0.876 | 158.9 |
| DS-3 | glucose 5 % | 5 | P | -1670 ± 1 | -334 | 1636 ± 1 | 327 | n/a | n/a | n/a | 0.980 | 131.2 |
| DS-3 | glucose 5 % | 7 | P | -2075 ± 2 | -296 | 1821 ± 0 | 260 | n/a | n/a | n/a | 0.877 | 104.2 |
| DS-3 | glucose 5 % | 9 | P | -2351 ± 3 | -261 | 2164 ± 1 | 240 | n/a | n/a | n/a | 0.921 | 96.4 |
| DS-3 | glucose 7.5 % | 1 | A | -775 ± 3 | -775 | 759 ± 1 | 759 | n/a | n/a | n/a | 0.980 | 303.7 |
| DS-3 | glucose 7.5 % | 3 | A | -1581 ± 4 | -527 | 1199 ± 0 | 400 | n/a | n/a | n/a | 0.759 | 160.2 |
| DS-3 | glucose 7.5 % | 5 | A | -1946 ± 5 | -389 | 1603 ± 2 | 321 | n/a | n/a | n/a | 0.824 | 128.4 |
| DS-3 | glucose 7.5 % | 7 | A | -2572 ± 14 | -367 | 1862 ± 1 | 266 | n/a | n/a | n/a | 0.724 | 106.6 |
| DS-3 | glucose 7.5 % | 9 | A | -3027 ± 5 | -336 | 2171 ± 6 | 241 | n/a | n/a | n/a | 0.717 | 96.7 |
| DS-3 | glucose 7.5 % | 1 | P | -766 ± 1 | -766 | 774 ± 1 | 774 | n/a | n/a | n/a | 1.011 | 309.7 |
| DS-3 | glucose 7.5 % | 3 | P | -1406 ± 1 | -469 | 1233 ± 1 | 411 | n/a | n/a | n/a | 0.877 | 164.6 |
| DS-3 | glucose 7.5 % | 5 | P | -1722 ± 1 | -344 | 1687 ± 1 | 337 | n/a | n/a | n/a | 0.980 | 135.2 |
| DS-3 | glucose 7.5 % | 7 | P | -2148 ± 2 | -307 | 1901 ± 0 | 272 | n/a | n/a | n/a | 0.885 | 108.8 |
| DS-3 | glucose 7.5 % | 9 | P | -2435 ± 2 | -271 | 2264 ± 1 | 252 | n/a | n/a | n/a | 0.930 | 100.8 |
| DS-3 | glucose 10 % | 1 | A | -802 ± 3 | -802 | 792 ± 1 | 792 | n/a | n/a | n/a | 0.988 | 316.9 |
| DS-3 | glucose 10 % | 3 | A | -1654 ± 2 | -551 | 1240 ± 1 | 413 | n/a | n/a | n/a | 0.750 | 165.6 |
| DS-3 | glucose 10 % | 5 | A | -2003 ± 3 | -401 | 1649 ± 2 | 330 | n/a | n/a | n/a | 0.823 | 132.2 |
| DS-3 | glucose 10 % | 7 | A | -2646 ± 7 | -378 | 1930 ± 1 | 276 | n/a | n/a | n/a | 0.730 | 110.5 |
| DS-3 | glucose 10 % | 9 | A | -3146 ± 3 | -350 | 2247 ± 2 | 250 | n/a | n/a | n/a | 0.714 | 100.1 |
| DS-3 | glucose 10 % | 1 | P | -795 ± 1 | -795 | 810 ± 1 | 810 | n/a | n/a | n/a | 1.019 | 324.1 |
| DS-3 | glucose 10 % | 3 | P | -1458 ± 1 | -486 | 1278 ± 1 | 426 | n/a | n/a | n/a | 0.877 | 170.6 |
| DS-3 | glucose 10 % | 5 | P | -1775 ± 1 | -355 | 1742 ± 1 | 348 | n/a | n/a | n/a | 0.981 | 139.6 |
| DS-3 | glucose 10 % | 7 | P | -2226 ± 2 | -318 | 1983 ± 2 | 283 | n/a | n/a | n/a | 0.891 | 113.6 |
| DS-3 | glucose 10 % | 9 | P | -2530 ± 4 | -281 | 2369 ± 1 | 263 | n/a | n/a | n/a | 0.936 | 105.5 |

**Table S4.** The same for the other estimators: M (magnitude maximum, Γ = half of the −3 dB width where defined), MP (midpoint of the half-height crossings), S (symmetric Lorentzian, constant background), S+ (symmetric + linear background), C (BVD admittance circle of the repository).

| dataset | liquid | n | est. | Δf [Hz] | Δf/n | ΔΓ [Hz] | ΔΓ/n | Δf_KG | ε_f [%] | ε_Γ [%] | r = ΔΓ/(−Δf) | ΔD [10⁻⁶] |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| DS-2 | water | 1 | M | -788 ± 4 | -788 | 779 ± 1 | 779 | -674 | +17.0 | +15.6 | 0.988 | 311.2 |
| DS-2 | water | 3 | M | -1771 ± 10 | -590 | 1636 ± 1 | 545 | -1167 | +51.8 | +40.3 | 0.924 | 218.4 |
| DS-2 | water | 5 | M | -2567 ± 26 | -513 | 6163 ± 71 | 1233 | -1506 | +70.4 | +309.2 | 2.401 | 493.6 |
| DS-2 | water | 7 | M | -3158 ± 29 | -451 | n/a | n/a | -1782 | +77.2 | n/a | n/a | n/a |
| DS-2 | water | 9 | M | -3879 ± 88 | -431 | n/a | n/a | -2021 | +91.9 | n/a | n/a | n/a |
| DS-2 | water | 1 | MP | -755 ± 4 | -755 | 872 ± 3 | 872 | -674 | +12.1 | +29.4 | 1.155 | 348.4 |
| DS-2 | water | 3 | MP | -1577 ± 75 | -526 | 1240 ± 33 | 413 | -1167 | +35.1 | +6.3 | 0.787 | 165.5 |
| DS-2 | water | 5 | MP | -2220 ± 19 | -444 | 1474 ± 2 | 295 | -1506 | +47.4 | -2.1 | 0.664 | 118.1 |
| DS-2 | water | 7 | MP | -2516 ± 29 | -359 | 1664 ± 4 | 238 | -1782 | +41.2 | -6.6 | 0.661 | 95.2 |
| DS-2 | water | 9 | MP | -2907 ± 29 | -323 | 1896 ± 1 | 211 | -2021 | +43.9 | -6.2 | 0.652 | 84.4 |
| DS-2 | water | 1 | S | -756 ± 4 | -756 | 869 ± 4 | 869 | -674 | +12.3 | +29.0 | 1.149 | 347.3 |
| DS-2 | water | 3 | S | -1592 ± 86 | -531 | 1362 ± 75 | 454 | -1167 | +36.4 | +16.8 | 0.856 | 181.8 |
| DS-2 | water | 5 | S | -2287 ± 18 | -457 | 1904 ± 7 | 381 | -1506 | +51.8 | +26.4 | 0.832 | 152.5 |
| DS-2 | water | 7 | S | -2566 ± 29 | -367 | 2090 ± 3 | 299 | -1782 | +44.0 | +17.3 | 0.815 | 119.6 |
| DS-2 | water | 9 | S | -3019 ± 29 | -335 | 2631 ± 20 | 292 | -2021 | +49.4 | +30.2 | 0.872 | 117.1 |
| DS-2 | water | 1 | S+ | -734 ± 4 | -734 | 869 ± 4 | 869 | -674 | +8.9 | +29.0 | 1.184 | 347.3 |
| DS-2 | water | 3 | S+ | -1476 ± 59 | -492 | 1273 ± 36 | 424 | -1167 | +26.5 | +9.1 | 0.863 | 169.9 |
| DS-2 | water | 5 | S+ | -2024 ± 18 | -405 | 1545 ± 2 | 309 | -1506 | +34.4 | +2.6 | 0.763 | 123.7 |
| DS-2 | water | 7 | S+ | -2299 ± 28 | -328 | 1729 ± 4 | 247 | -1782 | +29.0 | -3.0 | 0.752 | 98.9 |
| DS-2 | water | 9 | S+ | -2601 ± 33 | -289 | 1985 ± 1 | 221 | -2021 | +28.7 | -1.8 | 0.763 | 88.4 |
| DS-2 | water | 1 | C | -694 ± 3 | -694 | 886 ± 4 | 886 | -674 | +3.1 | +31.5 | 1.276 | 354.0 |
| DS-2 | water | 3 | C | -1609 ± 309 | -536 | 1466 ± 280 | 489 | -1167 | +37.9 | +25.7 | 0.911 | 195.7 |
| DS-2 | water | 5 | C | -1528 ± 19 | -306 | 1428 ± 2 | 286 | -1506 | +1.5 | -5.2 | 0.934 | 114.3 |
| DS-2 | water | 7 | C | -1829 ± 27 | -261 | 1615 ± 3 | 231 | -1782 | +2.6 | -9.4 | 0.883 | 92.4 |
| DS-2 | water | 9 | C | -2021 ± 36 | -225 | 1827 ± 1 | 203 | -2021 | +0.0 | -9.6 | 0.904 | 81.3 |
| DS-2 | isopropanol | 1 | M | -1072 ± 2 | -1072 | 1083 ± 0 | 1083 | -902 | +18.8 | +20.1 | 1.010 | 433.0 |
| DS-2 | isopropanol | 3 | M | -2448 ± 8 | -816 | 2648 ± 13 | 883 | -1562 | +56.7 | +69.5 | 1.082 | 353.5 |
| DS-2 | isopropanol | 5 | M | -3506 ± 14 | -701 | n/a | n/a | -2017 | +73.8 | n/a | n/a | n/a |
| DS-2 | isopropanol | 7 | M | -4428 ± 23 | -633 | n/a | n/a | -2387 | +85.5 | n/a | n/a | n/a |
| DS-2 | isopropanol | 9 | M | -5158 ± 23 | -573 | n/a | n/a | -2706 | +90.6 | n/a | n/a | n/a |
| DS-2 | isopropanol | 1 | MP | -1034 ± 3 | -1034 | 1220 ± 1 | 1220 | -902 | +14.6 | +35.3 | 1.180 | 487.7 |
| DS-2 | isopropanol | 3 | MP | -2079 ± 8 | -693 | 1593 ± 1 | 531 | -1562 | +33.0 | +1.9 | 0.766 | 212.5 |
| DS-2 | isopropanol | 5 | MP | -2881 ± 15 | -576 | 1917 ± 4 | 383 | -2017 | +42.8 | -5.0 | 0.665 | 153.5 |
| DS-2 | isopropanol | 7 | MP | -3348 ± 22 | -478 | 2224 ± 3 | 318 | -2387 | +40.3 | -6.8 | 0.664 | 127.3 |
| DS-2 | isopropanol | 9 | MP | -3839 ± 24 | -427 | 2506 ± 3 | 278 | -2706 | +41.9 | -7.4 | 0.653 | 111.5 |
| DS-2 | isopropanol | 1 | S | -1039 ± 3 | -1039 | 1235 ± 1 | 1235 | -902 | +15.2 | +36.9 | 1.189 | 493.6 |
| DS-2 | isopropanol | 3 | S | -2084 ± 8 | -695 | 1747 ± 5 | 582 | -1562 | +33.4 | +11.8 | 0.838 | 233.1 |
| DS-2 | isopropanol | 5 | S | -2999 ± 14 | -600 | 2557 ± 7 | 511 | -2017 | +48.7 | +26.8 | 0.853 | 204.8 |
| DS-2 | isopropanol | 7 | S | -3379 ± 22 | -483 | 2662 ± 5 | 380 | -2387 | +41.6 | +11.5 | 0.788 | 152.3 |
| DS-2 | isopropanol | 9 | S | -3923 ± 31 | -436 | 2925 ± 28 | 325 | -2706 | +45.0 | +8.1 | 0.746 | 130.2 |
| DS-2 | isopropanol | 1 | S+ | -1007 ± 3 | -1007 | 1232 ± 1 | 1232 | -902 | +11.7 | +36.6 | 1.223 | 492.5 |
| DS-2 | isopropanol | 3 | S+ | -1946 ± 7 | -649 | 1645 ± 1 | 548 | -1562 | +24.5 | +5.3 | 0.845 | 219.5 |
| DS-2 | isopropanol | 5 | S+ | -2630 ± 13 | -526 | 2070 ± 12 | 414 | -2017 | +30.4 | +2.6 | 0.787 | 165.8 |
| DS-2 | isopropanol | 7 | S+ | -3037 ± 22 | -434 | 2535 ± 4 | 362 | -2387 | +27.2 | +6.2 | 0.835 | 145.1 |
| DS-2 | isopropanol | 9 | S+ | -3427 ± 27 | -381 | 3012 ± 6 | 335 | -2706 | +26.6 | +11.3 | 0.879 | 134.1 |
| DS-2 | isopropanol | 1 | C | -941 ± 3 | -941 | 1332 ± 5 | 1332 | -902 | +4.3 | +47.7 | 1.416 | 532.4 |
| DS-2 | isopropanol | 3 | C | -1545 ± 11 | -515 | 1425 ± 2 | 475 | -1562 | -1.1 | -8.8 | 0.922 | 190.2 |
| DS-2 | isopropanol | 5 | C | -1967 ± 14 | -393 | 1939 ± 11 | 388 | -2017 | -2.5 | -3.9 | 0.986 | 155.3 |
| DS-2 | isopropanol | 7 | C | -2493 ± 20 | -356 | 2183 ± 2 | 312 | -2387 | +4.4 | -8.5 | 0.876 | 124.9 |
| DS-2 | isopropanol | 9 | C | -2765 ± 24 | -307 | 2496 ± 2 | 277 | -2706 | +2.2 | -7.8 | 0.903 | 111.1 |
| DS-3 | water | 1 | M | -769 ± 3 | -769 | 733 ± 1 | 733 | -673 | +14.3 | +9.0 | 0.954 | 293.3 |
| DS-3 | water | 3 | M | -1741 ± 3 | -580 | 1356 ± 2 | 452 | -1165 | +49.5 | +16.4 | 0.779 | 181.1 |
| DS-3 | water | 5 | M | -2523 ± 6 | -505 | 6012 ± 9 | 1202 | -1504 | +67.7 | +299.7 | 2.383 | 481.9 |
| DS-3 | water | 7 | M | -3387 ± 9 | -484 | n/a | n/a | -1780 | +90.3 | n/a | n/a | n/a |
| DS-3 | water | 9 | M | -4354 ± 14 | -484 | n/a | n/a | -2018 | +115.8 | n/a | n/a | n/a |
| DS-3 | water | 1 | MP | -700 ± 1 | -700 | 701 ± 2 | 701 | -673 | +4.0 | +4.2 | 1.002 | 280.5 |
| DS-3 | water | 3 | MP | -1698 ± 4 | -566 | 1118 ± 1 | 373 | -1165 | +45.8 | -4.0 | 0.658 | 149.3 |
| DS-3 | water | 5 | MP | -1961 ± 4 | -392 | 1501 ± 1 | 300 | -1504 | +30.4 | -0.2 | 0.766 | 120.3 |
| DS-3 | water | 7 | MP | -2825 ± 8 | -404 | 1700 ± 2 | 243 | -1780 | +58.7 | -4.5 | 0.602 | 97.4 |
| DS-3 | water | 9 | MP | -3300 ± 5 | -367 | 1960 ± 2 | 218 | -2018 | +63.5 | -2.9 | 0.594 | 87.3 |
| DS-3 | water | 1 | S | -699 ± 1 | -699 | 713 ± 2 | 713 | -673 | +3.8 | +6.0 | 1.021 | 285.3 |
| DS-3 | water | 3 | S | -1694 ± 4 | -565 | 1306 ± 3 | 435 | -1165 | +45.4 | +12.1 | 0.771 | 174.4 |
| DS-3 | water | 5 | S | -1975 ± 4 | -395 | 1666 ± 1 | 333 | -1504 | +31.3 | +10.7 | 0.843 | 133.5 |
| DS-3 | water | 7 | S | -2927 ± 6 | -418 | 2392 ± 1 | 342 | -1780 | +64.5 | +34.4 | 0.817 | 137.0 |
| DS-3 | water | 9 | S | -3492 ± 7 | -388 | 3048 ± 9 | 339 | -2018 | +73.0 | +51.0 | 0.873 | 135.8 |
| DS-3 | water | 1 | S+ | -707 ± 1 | -707 | 716 ± 2 | 716 | -673 | +5.2 | +6.4 | 1.012 | 286.3 |
| DS-3 | water | 3 | S+ | -1554 ± 4 | -518 | 1138 ± 2 | 379 | -1165 | +33.4 | -2.4 | 0.732 | 151.9 |
| DS-3 | water | 5 | S+ | -1840 ± 4 | -368 | 1569 ± 1 | 314 | -1504 | +22.4 | +4.3 | 0.852 | 125.7 |
| DS-3 | water | 7 | S+ | -2541 ± 6 | -363 | 1730 ± 0 | 247 | -1780 | +42.8 | -2.8 | 0.681 | 99.0 |
| DS-3 | water | 9 | S+ | -2943 ± 8 | -327 | 2070 ± 1 | 230 | -2018 | +45.8 | +2.6 | 0.703 | 92.2 |
| DS-3 | water | 1 | C | -733 ± 1 | -733 | 734 ± 2 | 734 | -673 | +9.0 | +9.1 | 1.001 | 293.6 |
| DS-3 | water | 3 | C | -1284 ± 3 | -428 | 1376 ± 3 | 459 | -1165 | +10.2 | +18.1 | 1.072 | 183.8 |
| DS-3 | water | 5 | C | -1696 ± 5 | -339 | 1463 ± 0 | 293 | -1504 | +12.8 | -2.7 | 0.862 | 117.2 |
| DS-3 | water | 7 | C | -1887 ± 6 | -270 | 1743 ± 0 | 249 | -1780 | +6.0 | -2.1 | 0.924 | 99.8 |
| DS-3 | water | 9 | C | -2202 ± 8 | -245 | 2022 ± 1 | 225 | -2018 | +9.1 | +0.2 | 0.918 | 90.1 |
| DS-3 | glucose 5 % | 1 | M | -789 ± 2 | -789 | 759 ± 1 | 759 | n/a | n/a | n/a | 0.962 | 303.7 |
| DS-3 | glucose 5 % | 3 | M | -1802 ± 1 | -601 | 1430 ± 1 | 477 | n/a | n/a | n/a | 0.794 | 191.0 |
| DS-3 | glucose 5 % | 5 | M | -2697 ± 4 | -539 | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| DS-3 | glucose 5 % | 7 | M | -3568 ± 3 | -510 | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| DS-3 | glucose 5 % | 9 | M | -4579 ± 5 | -509 | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| DS-3 | glucose 5 % | 1 | MP | -713 ± 1 | -713 | 727 ± 1 | 727 | n/a | n/a | n/a | 1.020 | 291.0 |
| DS-3 | glucose 5 % | 3 | MP | -1767 ± 1 | -589 | 1162 ± 0 | 387 | n/a | n/a | n/a | 0.657 | 155.1 |
| DS-3 | glucose 5 % | 5 | MP | -2047 ± 1 | -409 | 1558 ± 2 | 312 | n/a | n/a | n/a | 0.761 | 124.8 |
| DS-3 | glucose 5 % | 7 | MP | -2954 ± 3 | -422 | 1799 ± 1 | 257 | n/a | n/a | n/a | 0.609 | 103.0 |
| DS-3 | glucose 5 % | 9 | MP | -3462 ± 5 | -385 | 2099 ± 4 | 233 | n/a | n/a | n/a | 0.606 | 93.5 |
| DS-3 | glucose 5 % | 1 | S | -713 ± 1 | -713 | 739 ± 1 | 739 | n/a | n/a | n/a | 1.038 | 295.7 |
| DS-3 | glucose 5 % | 3 | S | -1764 ± 1 | -588 | 1371 ± 1 | 457 | n/a | n/a | n/a | 0.777 | 183.1 |
| DS-3 | glucose 5 % | 5 | S | -2064 ± 1 | -413 | 1736 ± 1 | 347 | n/a | n/a | n/a | 0.841 | 139.1 |
| DS-3 | glucose 5 % | 7 | S | -3059 ± 2 | -437 | 2529 ± 1 | 361 | n/a | n/a | n/a | 0.827 | 144.8 |
| DS-3 | glucose 5 % | 9 | S | -3652 ± 3 | -406 | 3112 ± 9 | 346 | n/a | n/a | n/a | 0.852 | 138.6 |
| DS-3 | glucose 5 % | 1 | S+ | -722 ± 1 | -722 | 742 ± 1 | 742 | n/a | n/a | n/a | 1.027 | 296.7 |
| DS-3 | glucose 5 % | 3 | S+ | -1612 ± 1 | -537 | 1181 ± 0 | 394 | n/a | n/a | n/a | 0.733 | 157.8 |
| DS-3 | glucose 5 % | 5 | S+ | -1924 ± 1 | -385 | 1632 ± 0 | 326 | n/a | n/a | n/a | 0.848 | 130.8 |
| DS-3 | glucose 5 % | 7 | S+ | -2660 ± 2 | -380 | 1845 ± 1 | 264 | n/a | n/a | n/a | 0.693 | 105.6 |
| DS-3 | glucose 5 % | 9 | S+ | -3093 ± 2 | -344 | 2296 ± 2 | 255 | n/a | n/a | n/a | 0.742 | 102.3 |
| DS-3 | glucose 5 % | 1 | C | -751 ± 1 | -751 | 762 ± 0 | 762 | n/a | n/a | n/a | 1.015 | 304.8 |
| DS-3 | glucose 5 % | 3 | C | -1325 ± 1 | -442 | 1448 ± 1 | 483 | n/a | n/a | n/a | 1.093 | 193.4 |
| DS-3 | glucose 5 % | 5 | C | -1771 ± 1 | -354 | 1529 ± 1 | 306 | n/a | n/a | n/a | 0.863 | 122.5 |
| DS-3 | glucose 5 % | 7 | C | -1976 ± 2 | -282 | 1853 ± 1 | 265 | n/a | n/a | n/a | 0.938 | 106.1 |
| DS-3 | glucose 5 % | 9 | C | -2301 ± 2 | -256 | 2182 ± 1 | 242 | n/a | n/a | n/a | 0.948 | 97.2 |
| DS-3 | glucose 7.5 % | 1 | M | -818 ± 6 | -818 | 791 ± 1 | 791 | n/a | n/a | n/a | 0.966 | 316.3 |
| DS-3 | glucose 7.5 % | 3 | M | -1868 ± 1 | -623 | 1506 ± 1 | 502 | n/a | n/a | n/a | 0.806 | 201.1 |
| DS-3 | glucose 7.5 % | 5 | M | -2821 ± 3 | -564 | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| DS-3 | glucose 7.5 % | 7 | M | -3701 ± 3 | -529 | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| DS-3 | glucose 7.5 % | 9 | M | -4720 ± 4 | -524 | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| DS-3 | glucose 7.5 % | 1 | MP | -737 ± 1 | -737 | 759 ± 1 | 759 | n/a | n/a | n/a | 1.030 | 303.7 |
| DS-3 | glucose 7.5 % | 3 | MP | -1841 ± 1 | -614 | 1199 ± 0 | 400 | n/a | n/a | n/a | 0.651 | 160.2 |
| DS-3 | glucose 7.5 % | 5 | MP | -2113 ± 1 | -423 | 1603 ± 2 | 321 | n/a | n/a | n/a | 0.758 | 128.4 |
| DS-3 | glucose 7.5 % | 7 | MP | -3049 ± 2 | -436 | 1862 ± 1 | 266 | n/a | n/a | n/a | 0.611 | 106.6 |
| DS-3 | glucose 7.5 % | 9 | MP | -3568 ± 5 | -396 | 2171 ± 6 | 241 | n/a | n/a | n/a | 0.608 | 96.7 |
| DS-3 | glucose 7.5 % | 1 | S | -736 ± 1 | -736 | 771 ± 1 | 771 | n/a | n/a | n/a | 1.048 | 308.4 |
| DS-3 | glucose 7.5 % | 3 | S | -1845 ± 1 | -615 | 1438 ± 1 | 479 | n/a | n/a | n/a | 0.779 | 192.0 |
| DS-3 | glucose 7.5 % | 5 | S | -2132 ± 1 | -426 | 1793 ± 2 | 359 | n/a | n/a | n/a | 0.841 | 143.7 |
| DS-3 | glucose 7.5 % | 7 | S | -3159 ± 2 | -451 | 2627 ± 5 | 375 | n/a | n/a | n/a | 0.832 | 150.4 |
| DS-3 | glucose 7.5 % | 9 | S | -3756 ± 3 | -417 | 3132 ± 14 | 348 | n/a | n/a | n/a | 0.834 | 139.5 |
| DS-3 | glucose 7.5 % | 1 | S+ | -747 ± 1 | -747 | 773 ± 1 | 773 | n/a | n/a | n/a | 1.036 | 309.3 |
| DS-3 | glucose 7.5 % | 3 | S+ | -1679 ± 1 | -560 | 1225 ± 1 | 408 | n/a | n/a | n/a | 0.729 | 163.6 |
| DS-3 | glucose 7.5 % | 5 | S+ | -1986 ± 1 | -397 | 1684 ± 0 | 337 | n/a | n/a | n/a | 0.848 | 135.0 |
| DS-3 | glucose 7.5 % | 7 | S+ | -2749 ± 2 | -393 | 1925 ± 2 | 275 | n/a | n/a | n/a | 0.700 | 110.2 |
| DS-3 | glucose 7.5 % | 9 | S+ | -3191 ± 2 | -355 | 2422 ± 2 | 269 | n/a | n/a | n/a | 0.759 | 107.9 |
| DS-3 | glucose 7.5 % | 1 | C | -779 ± 1 | -779 | 795 ± 1 | 795 | n/a | n/a | n/a | 1.021 | 318.2 |
| DS-3 | glucose 7.5 % | 3 | C | -1373 ± 1 | -458 | 1517 ± 1 | 506 | n/a | n/a | n/a | 1.105 | 202.6 |
| DS-3 | glucose 7.5 % | 5 | C | -1825 ± 1 | -365 | 1580 ± 0 | 316 | n/a | n/a | n/a | 0.866 | 126.7 |
| DS-3 | glucose 7.5 % | 7 | C | -2041 ± 2 | -292 | 1925 ± 1 | 275 | n/a | n/a | n/a | 0.943 | 110.2 |
| DS-3 | glucose 7.5 % | 9 | C | -2373 ± 2 | -264 | 2276 ± 1 | 253 | n/a | n/a | n/a | 0.959 | 101.4 |
| DS-3 | glucose 10 % | 1 | M | -839 ± 8 | -839 | 822 ± 0 | 822 | n/a | n/a | n/a | 0.981 | 329.0 |
| DS-3 | glucose 10 % | 3 | M | -1937 ± 1 | -646 | 1586 ± 2 | 529 | n/a | n/a | n/a | 0.819 | 211.8 |
| DS-3 | glucose 10 % | 5 | M | -2929 ± 2 | -586 | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| DS-3 | glucose 10 % | 7 | M | -3828 ± 5 | -547 | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| DS-3 | glucose 10 % | 9 | M | -4875 ± 4 | -542 | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| DS-3 | glucose 10 % | 1 | MP | -765 ± 1 | -765 | 792 ± 1 | 792 | n/a | n/a | n/a | 1.036 | 316.9 |
| DS-3 | glucose 10 % | 3 | MP | -1921 ± 1 | -640 | 1240 ± 1 | 413 | n/a | n/a | n/a | 0.645 | 165.6 |
| DS-3 | glucose 10 % | 5 | MP | -2179 ± 1 | -436 | 1649 ± 2 | 330 | n/a | n/a | n/a | 0.757 | 132.2 |
| DS-3 | glucose 10 % | 7 | MP | -3148 ± 3 | -450 | 1930 ± 1 | 276 | n/a | n/a | n/a | 0.613 | 110.5 |
| DS-3 | glucose 10 % | 9 | MP | -3688 ± 3 | -410 | 2247 ± 2 | 250 | n/a | n/a | n/a | 0.609 | 100.1 |
| DS-3 | glucose 10 % | 1 | S | -762 ± 0 | -762 | 807 ± 1 | 807 | n/a | n/a | n/a | 1.059 | 323.0 |
| DS-3 | glucose 10 % | 3 | S | -1932 ± 1 | -644 | 1507 ± 2 | 502 | n/a | n/a | n/a | 0.780 | 201.2 |
| DS-3 | glucose 10 % | 5 | S | -2202 ± 1 | -440 | 1854 ± 2 | 371 | n/a | n/a | n/a | 0.842 | 148.6 |
| DS-3 | glucose 10 % | 7 | S | -3263 ± 2 | -466 | 2710 ± 4 | 387 | n/a | n/a | n/a | 0.831 | 155.2 |
| DS-3 | glucose 10 % | 9 | S | -3872 ± 4 | -430 | 3148 ± 8 | 350 | n/a | n/a | n/a | 0.813 | 140.2 |
| DS-3 | glucose 10 % | 1 | S+ | -774 ± 0 | -774 | 809 ± 1 | 809 | n/a | n/a | n/a | 1.046 | 323.8 |
| DS-3 | glucose 10 % | 3 | S+ | -1751 ± 1 | -584 | 1270 ± 1 | 423 | n/a | n/a | n/a | 0.726 | 169.7 |
| DS-3 | glucose 10 % | 5 | S+ | -2050 ± 1 | -410 | 1738 ± 1 | 348 | n/a | n/a | n/a | 0.848 | 139.3 |
| DS-3 | glucose 10 % | 7 | S+ | -2840 ± 2 | -406 | 2017 ± 2 | 288 | n/a | n/a | n/a | 0.710 | 115.5 |
| DS-3 | glucose 10 % | 9 | S+ | -3301 ± 3 | -367 | 2561 ± 1 | 285 | n/a | n/a | n/a | 0.776 | 114.0 |
| DS-3 | glucose 10 % | 1 | C | -810 ± 1 | -810 | 832 ± 1 | 832 | n/a | n/a | n/a | 1.028 | 333.0 |
| DS-3 | glucose 10 % | 3 | C | -1423 ± 1 | -474 | 1589 ± 1 | 530 | n/a | n/a | n/a | 1.117 | 212.2 |
| DS-3 | glucose 10 % | 5 | C | -1879 ± 1 | -376 | 1635 ± 1 | 327 | n/a | n/a | n/a | 0.870 | 131.0 |
| DS-3 | glucose 10 % | 7 | C | -2110 ± 2 | -301 | 1998 ± 1 | 285 | n/a | n/a | n/a | 0.947 | 114.4 |
| DS-3 | glucose 10 % | 9 | C | -2460 ± 3 | -273 | 2368 ± 1 | 263 | n/a | n/a | n/a | 0.963 | 105.5 |

**Table S5.** Summary on overtones 3–9 (range over $n$; over water and isopropanol for $\epsilon$; over all liquids for $r_n$), every estimator and dataset.

| dataset | estimator | ε_f [%] | ε_Γ [%] | r_n (water) | r_n (all liquids) | $\max\lvert\epsilon_f\rvert$ [%] |
|---|---|---|---|---|---|---|
| DS-2 | M | +51.8 … +91.9 | +40.3 … +309.2 | 0.92 … 2.40 | 0.92 … 2.40 | 91.9 |
| DS-2 | A | +19.5 … +29.5 | -7.4 … +6.3 | 0.76 … 0.85 | 0.75 … 0.85 | 29.5 |
| DS-2 | MP | +33.0 … +47.4 | -7.4 … +6.3 | 0.65 … 0.79 | 0.65 … 0.79 | 47.4 |
| DS-2 | S | +33.4 … +51.8 | +8.1 … +30.2 | 0.81 … 0.87 | 0.75 … 0.87 | 51.8 |
| DS-2 | S+ | +24.5 … +34.4 | -3.0 … +11.3 | 0.75 … 0.86 | 0.75 … 0.88 | 34.4 |
| DS-2 | C | -2.5 … +37.9 | -9.6 … +25.7 | 0.88 … 0.93 | 0.88 … 0.99 | 37.9 |
| DS-2 | P | -1.4 … +8.2 | -3.9 … +9.3 | 0.92 … 1.01 | 0.92 … 1.02 | 8.2 |
| DS-3 | M | +49.5 … +115.8 | +16.4 … +299.7 | 0.78 … 2.38 | 0.78 … 2.38 | 115.8 |
| DS-3 | A | +20.2 … +36.4 | -4.5 … -0.2 | 0.71 … 0.83 | 0.71 … 0.83 | 36.4 |
| DS-3 | MP | +30.4 … +63.5 | -4.5 … -0.2 | 0.59 … 0.77 | 0.59 … 0.77 | 63.5 |
| DS-3 | S | +31.3 … +73.0 | +10.7 … +51.0 | 0.77 … 0.87 | 0.77 … 0.87 | 73.0 |
| DS-3 | S+ | +22.4 … +45.8 | -2.8 … +4.3 | 0.68 … 0.85 | 0.68 … 0.85 | 45.8 |
| DS-3 | C | +6.0 … +12.8 | -2.7 … +18.1 | 0.86 … 1.07 | 0.86 … 1.12 | 12.8 |
| DS-3 | P | +6.1 … +13.1 | -4.4 … +4.6 | 0.86 … 0.99 | 0.86 … 0.99 | 13.1 |

**Table S6.** KG-2: log–log slopes, √n slopes through the origin and coefficients of variation of the √n-normalised shifts, A and P, fits on $n$ = 1–9 and 3–9.

| dataset | liquid | est. | fit | b(Δf) | b(ΔΓ) | k(−Δf) [Hz/√n] | k(ΔΓ) | k_KG | CV(−Δf/√n) [%] | CV(ΔΓ/√n) [%] |
|---|---|---|---|---|---|---|---|---|---|---|
| DS-2 | isopropanol | A | n=1-9 | -0.470 | -0.677 | 1112 | 867 | 902 | 3.4 | 17.5 |
| DS-2 | isopropanol | A | n=3-9 | -0.503 | -0.589 | 1115 | 852 | 902 | 1.9 | 4.5 |
| DS-2 | isopropanol | P | n=1-9 | -0.517 | -0.638 | 926 | 932 | 902 | 3.1 | 14.0 |
| DS-2 | isopropanol | P | n=3-9 | -0.564 | -0.536 | 925 | 920 | 902 | 3.6 | 1.8 |
| DS-2 | water | A | n=1-9 | -0.473 | -0.654 | 827 | 656 | 674 | 4.5 | 14.4 |
| DS-2 | water | A | n=3-9 | -0.539 | -0.621 | 829 | 647 | 674 | 3.4 | 6.1 |
| DS-2 | water | P | n=1-9 | -0.506 | -0.639 | 696 | 677 | 674 | 3.7 | 12.7 |
| DS-2 | water | P | n=3-9 | -0.576 | -0.625 | 696 | 669 | 674 | 4.1 | 6.1 |
| DS-3 | glucose 5 % | A | n=1-9 | -0.389 | -0.520 | 917 | 691 | n/a | 10.1 | 3.1 |
| DS-3 | glucose 5 % | A | n=3-9 | -0.395 | -0.471 | 924 | 690 | n/a | 6.5 | 2.0 |
| DS-3 | glucose 5 % | P | n=1-9 | -0.477 | -0.516 | 775 | 711 | n/a | 2.9 | 3.6 |
| DS-3 | glucose 5 % | P | n=3-9 | -0.493 | -0.474 | 776 | 710 | n/a | 2.4 | 3.3 |
| DS-3 | glucose 7.5 % | A | n=1-9 | -0.390 | -0.524 | 950 | 714 | n/a | 10.1 | 3.5 |
| DS-3 | glucose 7.5 % | A | n=3-9 | -0.399 | -0.468 | 957 | 713 | n/a | 6.5 | 1.9 |
| DS-3 | glucose 7.5 % | P | n=1-9 | -0.478 | -0.516 | 802 | 740 | n/a | 3.0 | 3.6 |
| DS-3 | glucose 7.5 % | P | n=3-9 | -0.492 | -0.464 | 803 | 739 | n/a | 2.6 | 3.1 |
| DS-3 | glucose 10 % | A | n=1-9 | -0.392 | -0.528 | 983 | 739 | n/a | 10.2 | 3.9 |
| DS-3 | glucose 10 % | A | n=3-9 | -0.407 | -0.466 | 991 | 737 | n/a | 6.7 | 1.9 |
| DS-3 | glucose 10 % | P | n=1-9 | -0.478 | -0.517 | 831 | 771 | n/a | 3.2 | 3.8 |
| DS-3 | glucose 10 % | P | n=3-9 | -0.490 | -0.454 | 832 | 769 | n/a | 2.9 | 3.2 |
| DS-3 | water | A | n=1-9 | -0.401 | -0.532 | 876 | 655 | 673 | 9.1 | 3.6 |
| DS-3 | water | A | n=3-9 | -0.413 | -0.499 | 882 | 653 | 673 | 5.8 | 2.0 |
| DS-3 | water | P | n=1-9 | -0.493 | -0.536 | 739 | 668 | 673 | 2.5 | 4.6 |
| DS-3 | water | P | n=3-9 | -0.515 | -0.517 | 740 | 666 | 673 | 2.6 | 3.8 |

**Table S7.** Reproducibility between the two instruments: the air-to-water shifts of DS-2 and DS-3 (A and P) and the live A estimator of the first instrument (its datalog).

| n | Δf/n A DS-2 | DS-3 | Δf/n P DS-2 | DS-3 | ΔΓ/n A DS-2 | DS-3 | ΔΓ/n P DS-2 | DS-3 | ε_f P DS-2 [%] | DS-3 | ε_Γ P DS-2 [%] | DS-3 | r P DS-2 | DS-3 | φ_water DS-2 [°] | DS-3 | ε_f A live 09-11 [%] |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | -772 | -729 | -687 | -723 | 872 | 701 | 869 | 716 | +2.0 | +7.5 | +29.0 | +6.5 | 1.26 | 0.99 | -5.0 | 0.7 | +14.2 |
| 3 | -484 | -489 | -421 | -439 | 413 | 373 | 425 | 382 | +8.2 | +13.1 | +9.3 | -1.7 | 1.01 | 0.87 | -15.0 | -18.8 | +23.1 |
| 5 | -390 | -362 | -322 | -319 | 295 | 300 | 309 | 315 | +7.0 | +6.1 | +2.5 | +4.6 | 0.96 | 0.99 | -24.0 | -14.4 | +29.3 |
| 7 | -312 | -342 | -267 | -282 | 238 | 243 | 246 | 243 | +4.8 | +11.0 | -3.3 | -4.4 | 0.92 | 0.86 | -22.5 | -28.7 | +21.7 |
| 9 | -268 | -306 | -221 | -247 | 211 | 218 | 216 | 221 | -1.4 | +10.1 | -3.9 | -1.4 | 0.97 | 0.90 | -27.9 | -31.9 | +17.5 |

**Table S8.** Water and isopropanol shifts per overtone, P and A against Kanazawa–Gordon.

| dataset | liquid | n | ε_f P [%] | ε_Γ P [%] | ε_f A [%] | ε_Γ A [%] | P within 8 % (f / Γ) | A within 8 % (f / Γ) |
|---|---|---|---|---|---|---|---|---|
| DS-2 | water | 1 | +2.0 | +29.0 | +14.7 | +29.4 | yes / no | no / no |
| DS-2 | water | 3 | +8.2 | +9.3 | +24.3 | +6.3 | no / no | no / yes |
| DS-2 | water | 5 | +7.0 | +2.5 | +29.5 | -2.1 | yes / yes | no / yes |
| DS-2 | water | 7 | +4.8 | -3.3 | +22.7 | -6.6 | yes / yes | no / yes |
| DS-2 | water | 9 | -1.4 | -3.9 | +19.5 | -6.2 | yes / yes | no / yes |
| DS-2 | isopropanol | 1 | +4.2 | +36.5 | +15.7 | +35.3 | yes / no | no / no |
| DS-2 | isopropanol | 3 | +7.9 | +5.1 | +22.5 | +1.9 | yes / yes | no / yes |
| DS-2 | isopropanol | 5 | +2.7 | +2.3 | +27.2 | -5.0 | yes / yes | no / yes |
| DS-2 | isopropanol | 7 | +4.8 | +1.5 | +22.4 | -6.8 | yes / yes | no / yes |
| DS-2 | isopropanol | 9 | -1.0 | +1.1 | +22.9 | -7.4 | yes / yes | no / yes |
| DS-3 | water | 1 | +7.5 | +6.5 | +8.4 | +4.2 | yes / yes | no / yes |
| DS-3 | water | 3 | +13.1 | -1.7 | +25.9 | -4.0 | no / yes | no / yes |
| DS-3 | water | 5 | +6.1 | +4.6 | +20.2 | -0.2 | yes / yes | no / yes |
| DS-3 | water | 7 | +11.0 | -4.4 | +34.5 | -4.5 | no / yes | no / yes |
| DS-3 | water | 9 | +10.1 | -1.4 | +36.4 | -2.9 | no / yes | no / yes |

**Table S9.** Bias of the conductance maximum and of the half-height width per dataset, medium and overtone (mean of three sweeps).

| dataset | medium | n | Γ_P [Hz] | φ [°] | f_Gmax − f_res [Hz] | Γ tan(φ/2) [Hz] | meas − pred [Hz] | (meas − pred)/Γ | Γ_hh/Γ_P | √(1+2tan²(φ/2)) |
|---|---|---|---|---|---|---|---|---|---|---|
| DS-2 | air | 1 | 66 | -8.0 | +3 ± 1 | -5 | +7 | +0.110 | 0.997 | 1.005 |
| DS-2 | air | 3 | 76 | -14.5 | -2 ± 0 | -10 | +8 | +0.103 | 1.026 | 1.016 |
| DS-2 | air | 5 | 102 | -20.6 | -11 ± 0 | -19 | +7 | +0.073 | 1.054 | 1.033 |
| DS-2 | air | 7 | 148 | -22.9 | -28 ± 2 | -30 | +2 | +0.014 | 1.075 | 1.040 |
| DS-2 | air | 9 | 189 | -26.8 | -47 ± 1 | -45 | -2 | -0.009 | 1.080 | 1.055 |
| DS-2 | isopropanol | 1 | 1297 | -5.0 | -101 ± 0 | -56 | -44 | -0.034 | 0.991 | 1.002 |
| DS-2 | isopropanol | 3 | 1719 | -14.2 | -230 ± 2 | -215 | -15 | -0.009 | 0.972 | 1.015 |
| DS-2 | isopropanol | 5 | 2167 | -24.7 | -505 ± 10 | -475 | -31 | -0.014 | 0.935 | 1.047 |
| DS-2 | isopropanol | 7 | 2570 | -21.4 | -448 ± 5 | -486 | +38 | +0.015 | 0.927 | 1.035 |
| DS-2 | isopropanol | 9 | 2925 | -27.2 | -693 ± 12 | -708 | +16 | +0.005 | 0.926 | 1.057 |
| DS-2 | water | 1 | 934 | -5.0 | -83 ± 2 | -41 | -42 | -0.045 | 1.003 | 1.002 |
| DS-2 | water | 3 | 1351 | -15.0 | -191 ± 37 | -179 | -12 | -0.009 | 0.976 | 1.018 |
| DS-2 | water | 5 | 1646 | -24.0 | -351 ± 14 | -349 | -2 | -0.001 | 0.961 | 1.044 |
| DS-2 | water | 7 | 1872 | -22.5 | -347 ± 2 | -372 | +25 | +0.014 | 0.974 | 1.039 |
| DS-2 | water | 9 | 2130 | -27.9 | -470 ± 15 | -529 | +59 | +0.028 | 0.986 | 1.060 |
| DS-3 | air | 1 | 115 | -7.3 | -0 ± 0 | -7 | +7 | +0.062 | 0.959 | 1.004 |
| DS-3 | air | 3 | 51 | -19.7 | -5 ± 0 | -9 | +4 | +0.079 | 1.026 | 1.030 |
| DS-3 | air | 5 | 67 | -19.5 | -6 ± 0 | -12 | +5 | +0.077 | 1.046 | 1.029 |
| DS-3 | air | 7 | 98 | -25.3 | -16 ± 0 | -22 | +6 | +0.064 | 1.080 | 1.049 |
| DS-3 | air | 9 | 140 | -27.9 | -27 ± 1 | -35 | +8 | +0.055 | 1.090 | 1.060 |
| DS-3 | glucose 5 % | 1 | 857 | 0.9 | -8 ± 2 | +7 | -14 | -0.017 | 0.977 | 1.000 |
| DS-3 | glucose 5 % | 3 | 1241 | -19.5 | -164 ± 2 | -213 | +49 | +0.039 | 0.979 | 1.029 |
| DS-3 | glucose 5 % | 5 | 1703 | -14.4 | -219 ± 2 | -215 | -4 | -0.002 | 0.956 | 1.016 |
| DS-3 | glucose 5 % | 7 | 1919 | -28.1 | -430 ± 3 | -480 | +50 | +0.026 | 0.993 | 1.061 |
| DS-3 | glucose 5 % | 9 | 2304 | -31.0 | -591 ± 7 | -639 | +48 | +0.021 | 0.977 | 1.074 |
| DS-3 | glucose 7.5 % | 1 | 889 | 1.1 | -9 ± 3 | +8 | -17 | -0.019 | 0.978 | 1.000 |
| DS-3 | glucose 7.5 % | 3 | 1284 | -20.2 | -180 ± 3 | -228 | +48 | +0.038 | 0.975 | 1.031 |
| DS-3 | glucose 7.5 % | 5 | 1754 | -14.5 | -230 ± 4 | -224 | -7 | -0.004 | 0.953 | 1.016 |
| DS-3 | glucose 7.5 % | 7 | 1999 | -27.8 | -440 ± 13 | -494 | +55 | +0.027 | 0.985 | 1.059 |
| DS-3 | glucose 7.5 % | 9 | 2404 | -30.7 | -619 ± 3 | -660 | +40 | +0.017 | 0.966 | 1.073 |
| DS-3 | glucose 10 % | 1 | 925 | 1.2 | -7 ± 3 | +10 | -17 | -0.018 | 0.975 | 1.000 |
| DS-3 | glucose 10 % | 3 | 1329 | -20.8 | -201 ± 2 | -244 | +43 | +0.033 | 0.973 | 1.033 |
| DS-3 | glucose 10 % | 5 | 1808 | -14.6 | -234 ± 2 | -232 | -2 | -0.001 | 0.951 | 1.016 |
| DS-3 | glucose 10 % | 7 | 2082 | -27.5 | -436 ± 6 | -509 | +74 | +0.036 | 0.978 | 1.058 |
| DS-3 | glucose 10 % | 9 | 2508 | -30.4 | -643 ± 2 | -682 | +39 | +0.015 | 0.956 | 1.071 |
| DS-3 | water | 1 | 831 | 0.7 | -6 ± 1 | +5 | -12 | -0.014 | 0.976 | 1.000 |
| DS-3 | water | 3 | 1196 | -18.8 | -154 ± 1 | -198 | +44 | +0.037 | 0.979 | 1.027 |
| DS-3 | water | 5 | 1640 | -14.4 | -218 ± 1 | -208 | -11 | -0.006 | 0.958 | 1.016 |
| DS-3 | water | 7 | 1800 | -28.7 | -434 ± 2 | -461 | +27 | +0.015 | 1.004 | 1.064 |
| DS-3 | water | 9 | 2129 | -31.9 | -556 ± 29 | -609 | +53 | +0.025 | 0.992 | 1.079 |

**Table S10.** The rotation angle: every dataset and medium; stability per overtone; between boards and days; monotonicity.

(a) every dataset and medium

| dataset | medium | n | f [MHz] | φ [°] | sd | min | max | sweeps |
|---|---|---|---|---|---|---|---|---|
| DS-2 | air | 1 | 5.005 | -8.0 | 0.05 | -8.0 | -7.9 | 3 |
| DS-2 | air | 3 | 14.989 | -14.5 | 0.03 | -14.5 | -14.5 | 3 |
| DS-2 | air | 5 | 24.974 | -20.6 | 0.06 | -20.7 | -20.5 | 3 |
| DS-2 | air | 7 | 34.958 | -22.9 | 0.04 | -22.9 | -22.8 | 3 |
| DS-2 | air | 9 | 44.943 | -26.8 | 0.00 | -26.8 | -26.8 | 3 |
| DS-2 | isopropanol | 1 | 5.004 | -5.0 | 0.02 | -5.0 | -5.0 | 3 |
| DS-2 | isopropanol | 3 | 14.987 | -14.2 | 0.18 | -14.4 | -14.0 | 3 |
| DS-2 | isopropanol | 5 | 24.972 | -24.7 | 0.17 | -24.9 | -24.6 | 3 |
| DS-2 | isopropanol | 7 | 34.955 | -21.4 | 0.11 | -21.5 | -21.3 | 3 |
| DS-2 | isopropanol | 9 | 44.940 | -27.2 | 0.04 | -27.3 | -27.2 | 3 |
| DS-2 | water | 1 | 5.004 | -5.0 | 0.02 | -5.1 | -5.0 | 3 |
| DS-2 | water | 3 | 14.987 | -15.0 | 2.45 | -17.9 | -13.6 | 3 |
| DS-2 | water | 5 | 24.972 | -24.0 | 0.04 | -24.0 | -23.9 | 3 |
| DS-2 | water | 7 | 34.956 | -22.5 | 0.05 | -22.5 | -22.5 | 3 |
| DS-2 | water | 9 | 44.941 | -27.9 | 0.23 | -28.1 | -27.7 | 3 |
| DS-3 | air | 1 | 5.000 | -7.3 | 0.13 | -7.4 | -7.2 | 3 |
| DS-3 | air | 3 | 14.977 | -19.7 | 0.03 | -19.7 | -19.7 | 3 |
| DS-3 | air | 5 | 24.955 | -19.5 | 0.02 | -19.5 | -19.5 | 3 |
| DS-3 | air | 7 | 34.932 | -25.3 | 0.05 | -25.4 | -25.3 | 3 |
| DS-3 | air | 9 | 44.910 | -27.9 | 0.05 | -28.0 | -27.9 | 3 |
| DS-3 | glucose 5 % | 1 | 4.999 | 0.9 | 0.01 | 0.9 | 0.9 | 3 |
| DS-3 | glucose 5 % | 3 | 14.976 | -19.5 | 0.01 | -19.5 | -19.5 | 3 |
| DS-3 | glucose 5 % | 5 | 24.954 | -14.4 | 0.00 | -14.4 | -14.4 | 3 |
| DS-3 | glucose 5 % | 7 | 34.930 | -28.1 | 0.01 | -28.1 | -28.1 | 3 |
| DS-3 | glucose 5 % | 9 | 44.907 | -31.0 | 0.04 | -31.0 | -31.0 | 3 |
| DS-3 | glucose 7.5 % | 1 | 4.999 | 1.1 | 0.01 | 1.1 | 1.1 | 3 |
| DS-3 | glucose 7.5 % | 3 | 14.976 | -20.2 | 0.01 | -20.2 | -20.1 | 3 |
| DS-3 | glucose 7.5 % | 5 | 24.954 | -14.5 | 0.01 | -14.5 | -14.5 | 3 |
| DS-3 | glucose 7.5 % | 7 | 34.930 | -27.8 | 0.00 | -27.8 | -27.8 | 3 |
| DS-3 | glucose 7.5 % | 9 | 44.907 | -30.7 | 0.02 | -30.7 | -30.7 | 3 |
| DS-3 | glucose 10 % | 1 | 4.999 | 1.2 | 0.01 | 1.2 | 1.2 | 3 |
| DS-3 | glucose 10 % | 3 | 14.976 | -20.8 | 0.03 | -20.9 | -20.8 | 3 |
| DS-3 | glucose 10 % | 5 | 24.953 | -14.6 | 0.02 | -14.6 | -14.6 | 3 |
| DS-3 | glucose 10 % | 7 | 34.930 | -27.5 | 0.02 | -27.5 | -27.5 | 3 |
| DS-3 | glucose 10 % | 9 | 44.907 | -30.4 | 0.07 | -30.5 | -30.4 | 3 |
| DS-3 | water | 1 | 4.999 | 0.7 | 0.03 | 0.7 | 0.8 | 3 |
| DS-3 | water | 3 | 14.976 | -18.8 | 0.03 | -18.9 | -18.8 | 3 |
| DS-3 | water | 5 | 24.954 | -14.4 | 0.02 | -14.5 | -14.4 | 3 |
| DS-3 | water | 7 | 34.930 | -28.7 | 0.01 | -28.7 | -28.7 | 3 |
| DS-3 | water | 9 | 44.908 | -31.9 | 0.03 | -32.0 | -31.9 | 3 |
| air 2026-09-03 (first instrument, crystal not certain) | air | 1 | 4.999 | -7.8 | n/a | -7.8 | -7.8 | 1 |
| air 2026-09-03 (first instrument, crystal not certain) | air | 3 | 14.974 | -17.5 | n/a | -17.5 | -17.5 | 1 |
| air 2026-09-03 (first instrument, crystal not certain) | air | 5 | 24.951 | -22.6 | n/a | -22.6 | -22.6 | 1 |
| air 2026-09-03 (first instrument, crystal not certain) | air | 7 | 34.926 | -25.7 | n/a | -25.7 | -25.7 | 1 |
| air 2026-09-03 (first instrument, crystal not certain) | air | 9 | 44.903 | -28.9 | n/a | -28.9 | -28.9 | 1 |
| water 2026-07-28 (board not recorded) | water | 1 | 4.998 | 2.2 | n/a | 2.2 | 2.2 | 1 |

(b) stability per overtone

| dataset | n | φ air | φ liquids (min … max) | range over liquids | air − mean(liquids) | range over all media | max replica sd |
|---|---|---|---|---|---|---|---|
| DS-2 | 1 | -8.0 | -5.0 … -5.0 | 0.1 | -3.0 | 3.0 | 0.05 |
| DS-2 | 3 | -14.5 | -15.0 … -14.2 | 0.8 | +0.2 | 0.8 | 2.45 |
| DS-2 | 5 | -20.6 | -24.7 … -24.0 | 0.8 | +3.7 | 4.1 | 0.17 |
| DS-2 | 7 | -22.9 | -22.5 … -21.4 | 1.1 | -0.9 | 1.5 | 0.11 |
| DS-2 | 9 | -26.8 | -27.9 … -27.2 | 0.7 | +0.7 | 1.1 | 0.23 |
| DS-3 | 1 | -7.3 | 0.7 … 1.2 | 0.5 | -8.3 | 8.5 | 0.13 |
| DS-3 | 3 | -19.7 | -20.8 … -18.8 | 2.0 | +0.1 | 2.0 | 0.03 |
| DS-3 | 5 | -19.5 | -14.6 … -14.4 | 0.2 | -5.0 | 5.1 | 0.02 |
| DS-3 | 7 | -25.3 | -28.7 … -27.5 | 1.2 | +2.7 | 3.4 | 0.05 |
| DS-3 | 9 | -27.9 | -31.9 … -30.4 | 1.5 | +3.1 | 4.0 | 0.07 |

(c) between boards and days, air

| n | φ air DS-2 (09-11) | air 2026-09-03 | φ air DS-3 (2024) | 09-03 − DS-2 | DS-3 − DS-2 |
|---|---|---|---|---|---|
| 1 | -8.0 | -7.8 | -7.3 | +0.2 | +0.7 |
| 3 | -14.5 | -17.5 | -19.7 | -3.0 | -5.2 |
| 5 | -20.6 | -22.6 | -19.5 | -2.0 | +1.1 |
| 7 | -22.9 | -25.7 | -25.3 | -2.8 | -2.4 |
| 9 | -26.8 | -28.9 | -27.9 | -2.0 | -1.1 |

(d) monotonicity

| dataset | medium | φ(n = 1 … 9) [°] | monotonic in n | largest step in the wrong direction [°] |
|---|---|---|---|---|
| DS-2 | air | -8.0 / -14.5 / -20.6 / -22.9 / -26.8 | yes | 0.0 |
| DS-2 | isopropanol | -5.0 / -14.2 / -24.7 / -21.4 / -27.2 | no | 3.3 |
| DS-2 | water | -5.0 / -15.0 / -24.0 / -22.5 / -27.9 | no | 1.4 |
| DS-3 | air | -7.3 / -19.7 / -19.5 / -25.3 / -27.9 | no | 0.2 |
| DS-3 | glucose 5 % | 0.9 / -19.5 / -14.4 / -28.1 / -31.0 | no | 5.0 |
| DS-3 | glucose 7.5 % | 1.1 / -20.2 / -14.5 / -27.8 / -30.7 | no | 5.6 |
| DS-3 | glucose 10 % | 1.2 / -20.8 / -14.6 / -27.5 / -30.4 | no | 6.2 |
| DS-3 | water | 0.7 / -18.8 / -14.4 / -28.7 / -31.9 | no | 4.4 |
| air 2026-09-03 (first instrument, crystal not certain) | air | -7.8 / -17.5 / -22.6 / -25.7 / -28.9 | yes | 0.0 |

**Table S11.** Glucose: ratios to water and their KG reading, the dependence on concentration, steps between concentrations in units of the replica scatter, and the resolution. In (a), $x$ from Δf (from ΔΓ) at a single overtone is the measured ratio $R_{f,n} = \Delta f_{n,\mathrm{sol}}/\Delta f_{n,w}$ ($R_{\Gamma,n}$) of main-text Fig. 7c; it equals $\sqrt{\rho\eta}/\sqrt{\rho\eta}_w$ only within the KG interpretation (main text Eq. 8), so the means over $n$, the lines of (b) and the $\sigma_x$ of (c) are KG-based estimates from the same shifts, not measurements of the density–viscosity product. The step/σ counts in parentheses in (c) do not depend on the model.

(a) ratios to water at the same overtone (x from Δf = R_f,n, x from ΔΓ = R_Γ,n) and, within KG, x = √(ρη)/√(ρη)_water

| est. | liquid | % w/v | x from Δf, n = 1…9 | mean 3–9 ± sd_n | x from ΔΓ | mean ± sd_n | x from both | mean ± sd_n |
|---|---|---|---|---|---|---|---|---|
| A | water | 0.0 | 1.000 / 1.000 / 1.000 / 1.000 / 1.000 | 1.000 ± 0.000 | 1.000 / 1.000 / 1.000 / 1.000 / 1.000 | 1.000 ± 0.000 | 1.000 / 1.000 / 1.000 / 1.000 / 1.000 | 1.000 ± 0.000 |
| A | glucose 5 % | 5.0 | 1.025 / 1.034 / 1.041 / 1.040 / 1.059 | 1.044 ± 0.011 | 1.038 / 1.039 / 1.037 / 1.058 / 1.071 | 1.051 ± 0.016 | 1.031 / 1.036 / 1.040 / 1.047 / 1.064 | 1.047 ± 0.013 |
| A | glucose 7.5 % | 7.5 | 1.063 / 1.078 / 1.076 / 1.074 / 1.100 | 1.082 ± 0.012 | 1.083 / 1.073 / 1.067 / 1.095 / 1.108 | 1.086 ± 0.019 | 1.072 / 1.076 / 1.072 / 1.083 / 1.103 | 1.083 ± 0.014 |
| A | glucose 10 % | 10.0 | 1.100 / 1.127 / 1.108 / 1.105 / 1.143 | 1.121 ± 0.018 | 1.130 / 1.109 / 1.099 / 1.135 / 1.146 | 1.122 ± 0.022 | 1.115 / 1.119 / 1.104 / 1.118 / 1.144 | 1.121 ± 0.017 |
| P | water | 0.0 | 1.000 / 1.000 / 1.000 / 1.000 / 1.000 | 1.000 ± 0.000 | 1.000 / 1.000 / 1.000 / 1.000 / 1.000 | 1.000 ± 0.000 | 1.000 / 1.000 / 1.000 / 1.000 / 1.000 | 1.000 ± 0.000 |
| P | glucose 5 % | 5.0 | 1.023 / 1.030 / 1.046 / 1.050 / 1.058 | 1.046 ± 0.011 | 1.036 / 1.039 / 1.040 / 1.070 / 1.088 | 1.059 ± 0.024 | 1.030 / 1.034 / 1.043 / 1.059 / 1.072 | 1.052 ± 0.017 |
| P | glucose 7.5 % | 7.5 | 1.060 / 1.067 / 1.079 / 1.087 / 1.096 | 1.082 ± 0.012 | 1.081 / 1.076 / 1.072 / 1.117 / 1.138 | 1.101 ± 0.032 | 1.070 / 1.071 / 1.076 / 1.101 / 1.116 | 1.091 ± 0.021 |
| P | glucose 10 % | 10.0 | 1.100 / 1.106 / 1.112 / 1.126 / 1.138 | 1.121 ± 0.014 | 1.131 / 1.116 / 1.107 / 1.165 / 1.191 | 1.145 ± 0.040 | 1.115 / 1.111 / 1.109 / 1.144 / 1.163 | 1.132 ± 0.026 |

(b) KG-based x against concentration (least squares with intercept on 0, 5, 7.5, 10 % w/v)

| est. | x_rel | slope [per % w/v] | intercept | residual of the 5 % point | rms |
|---|---|---|---|---|---|
| A | from Δf, n = 3–9 | 0.01198 | 0.9942 | -0.0106 | 0.0070 |
| A | from ΔΓ, n = 3–9 | 0.01214 | 0.9966 | -0.0059 | 0.0041 |
| A | from both, n = 3–9 | 0.01203 | 0.9952 | -0.0086 | 0.0058 |
| P | from Δf, n = 3–9 | 0.01194 | 0.9950 | -0.0087 | 0.0061 |
| P | from ΔΓ, n = 3–9 | 0.01436 | 0.9954 | -0.0081 | 0.0056 |
| P | from both, n = 3–9 | 0.01307 | 0.9952 | -0.0084 | 0.0058 |

(c) steps and resolution; σ_x = replica sd / slope, slope = the water shift of the same overtone (KG sensitivity); the step/σ counts in parentheses do not depend on the model

| est. | n | sd f [Hz] | sd Γ [Hz] | slope f [Hz per x] | slope Γ | σ_x from f | σ_x from Γ | water to 5 %: Δx_f (σ) | Δx_Γ (σ) | 5 to 7.5 %: Δx_f (σ) | Δx_Γ (σ) | 7.5 to 10 %: Δx_f (σ) | Δx_Γ (σ) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A | 1 | 2.7 | 0.6 | 729 | 701 | 0.0037 | 0.0008 | 0.025 (6) | 0.038 (18) | 0.038 (8) | 0.045 (63) | 0.037 (7) | 0.047 (47) |
| A | 3 | 2.3 | 0.6 | 1467 | 1118 | 0.0016 | 0.0005 | 0.034 (15) | 0.039 (32) | 0.044 (16) | 0.034 (106) | 0.050 (18) | 0.036 (44) |
| A | 5 | 3.6 | 1.7 | 1808 | 1501 | 0.0020 | 0.0011 | 0.041 (13) | 0.037 (21) | 0.035 (12) | 0.030 (15) | 0.032 (11) | 0.031 (19) |
| A | 7 | 5.3 | 1.0 | 2394 | 1700 | 0.0022 | 0.0006 | 0.040 (20) | 0.058 (41) | 0.035 (6) | 0.037 (47) | 0.031 (5) | 0.040 (48) |
| A | 9 | 5.2 | 3.2 | 2752 | 1960 | 0.0019 | 0.0016 | 0.059 (4) | 0.071 (30) | 0.041 (14) | 0.036 (10) | 0.043 (31) | 0.039 (12) |
| P | 1 | 0.3 | 0.9 | 723 | 716 | 0.0004 | 0.0012 | 0.023 (14) | 0.036 (15) | 0.037 (58) | 0.044 (26) | 0.040 (79) | 0.051 (29) |
| P | 3 | 0.5 | 0.7 | 1317 | 1145 | 0.0004 | 0.0006 | 0.030 (14) | 0.039 (23) | 0.037 (65) | 0.038 (77) | 0.039 (66) | 0.039 (46) |
| P | 5 | 0.9 | 0.7 | 1596 | 1573 | 0.0006 | 0.0004 | 0.046 (17) | 0.040 (81) | 0.032 (59) | 0.032 (52) | 0.033 (41) | 0.034 (46) |
| P | 7 | 0.8 | 0.2 | 1976 | 1702 | 0.0004 | 0.0001 | 0.050 (19) | 0.070 (427) | 0.037 (67) | 0.047 (232) | 0.040 (70) | 0.048 (38) |
| P | 9 | 1.7 | 1.3 | 2223 | 1989 | 0.0008 | 0.0006 | 0.058 (17) | 0.088 (38) | 0.038 (105) | 0.050 (64) | 0.043 (34) | 0.053 (58) |

**Table S12.** Live datalog of the first instrument (A as published by the instrument): plateau shifts against KG.

| run | liquid | n | Δf [Hz] | ε_f [%] | ΔΓ [Hz] | ε_Γ [%] | r_n |
|---|---|---|---|---|---|---|---|
| DS-2 datalog 2026-09-11 | water | 1 | -769 ± 2 | +14.2 | 870 ± 1 | +29.2 | 1.13 |
| DS-2 datalog 2026-09-11 | water | 3 | -1436 ± 48 | +23.1 | 1239 ± 27 | +6.2 | 0.86 |
| DS-2 datalog 2026-09-11 | water | 5 | -1948 ± 5 | +29.3 | 1473 ± 1 | -2.2 | 0.76 |
| DS-2 datalog 2026-09-11 | water | 7 | -2169 ± 6 | +21.7 | 1663 ± 2 | -6.7 | 0.77 |
| DS-2 datalog 2026-09-11 | water | 9 | -2373 ± 17 | +17.5 | 1898 ± 2 | -6.1 | 0.80 |
| DS-2 datalog 2026-09-11 | isopropanol | 1 | -1042 ± 1 | +15.5 | 1220 ± 0 | +35.2 | 1.17 |
| DS-2 datalog 2026-09-11 | isopropanol | 3 | -1904 ± 7 | +21.9 | 1592 ± 1 | +1.9 | 0.84 |
| DS-2 datalog 2026-09-11 | isopropanol | 5 | -2560 ± 4 | +26.9 | 1919 ± 3 | -4.9 | 0.75 |
| DS-2 datalog 2026-09-11 | isopropanol | 7 | -2908 ± 6 | +21.8 | 2223 ± 2 | -6.9 | 0.76 |
| DS-2 datalog 2026-09-11 | isopropanol | 9 | -3312 ± 8 | +22.4 | 2507 ± 3 | -7.4 | 0.76 |

**Table S13.** Glucose solutions against the tabulated liquid constants: concentration, mass fraction, density and viscosity relative to water (CRC, 20 °C), $x = \sqrt{\rho\eta}/\sqrt{\rho\eta}_w$ from CRC and from Bredée and de Booys (25 °C), measured ratios $R_{f,n}$ and $R_{\Gamma,n}$ (P) with their mean over $n$ = 3–9, mean deviation from the CRC value (dev.) and fraction of the increment $x - 1$ captured (incr.), means over $n$ = 3–9.

| % w/v | mass % | $\rho/\rho_w$ | $\eta/\eta_w$ | $x$ CRC | $x$ Bredée | $R_{f,n}$, $n$ = 1…9 | mean | $R_{\Gamma,n}$, $n$ = 1…9 | mean | dev. f [%] | dev. Γ [%] | incr. f | incr. Γ |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 5.0 | 4.92 | 1.0190 | 1.1402 | 1.0779 | 1.0768 | 1.023 / 1.030 / 1.046 / 1.050 / 1.058 | 1.046 | 1.036 / 1.039 / 1.040 / 1.070 / 1.088 | 1.059 | -3.0 | -1.7 | 0.59 | 0.76 |
| 7.5 | 7.31 | 1.0285 | 1.2227 | 1.1214 | 1.1192 | 1.060 / 1.067 / 1.079 / 1.087 / 1.096 | 1.082 | 1.081 / 1.076 / 1.072 / 1.117 / 1.138 | 1.101 | -3.5 | -1.8 | 0.68 | 0.83 |
| 10.0 | 9.65 | 1.0379 | 1.3131 | 1.1674 | 1.1643 | 1.100 / 1.106 / 1.112 / 1.126 / 1.138 | 1.121 | 1.131 / 1.116 / 1.107 / 1.165 / 1.191 | 1.145 | -4.0 | -2.0 | 0.72 | 0.86 |

# S11. Experiments that would remove the limits

1. Reference impedance analyser on the same crystal, same day, air and water: absolute $f_\mathrm{res}$, Γ, $R_m$, and the reference's own φ (expected ≈ 0).
2. Air and water on both instruments with raw sweeps and the liquid temperature logged at the interface, repeated on two days: the reproducibility between instruments without a change of crystal.
3. Two boards × two sensors in air and water, overtones 1–9: whether φ(n) is a board constant, and whether the behaviour of the fundamental follows the sensor or the board.
4. A water–glycerol series at controlled liquid temperature with tabulated ρη: the absolute KG-3 test over a wider range.
5. Bench calibration of the phase channel: a known phase ramp through 0° (δ and the fold rounding) and an RLC standard in the operating range (0.5–5 kΩ) for $\phi_b(f)$.
6. Long plateau (≥ 1 h) in water with the fit running live beside the conductance maximum, saving consecutive sweeps and fold states: drift, autocorrelation, fallback rate, and the two-state behaviour of the 3rd overtone.
7. Larger or switchable divider resistor (0.5–1 kΩ) for liquids, as a design experiment on the operating point of the detector, weighed against the poorer conditioning of the inversion in air (S6); the present data show the detector inside its range (S3).
8. Sweep window scaled with Γ (±6 Γ): removes the clipping of the fit window and the baseline-on-skirt bias.
9. Re-acquisition with firmware without carry-over and, for the concentration series, a return to water between solutions and a repeated 5 % point.
10. A viscoelastic film: the estimator where $\Delta\Gamma_n/(-\Delta f_n) \ne 1$ is expected.
11. Sweeps at several speeds, up and down, in air and water, against a fixed-frequency measurement: the transient of a narrow resonance swept at about 10 kHz/s.

# S12. Bill of materials

Table S14 lists the electronics of the instrument: the 85 components of the as-built schematic (`docs/schematic/`) and the Teensy 4.0 board. The prices are public distributor prices for one piece, read on 22 December 2026, before taxes and duties. The schematic gives only the value of resistors, capacitors and inductors, which are priced with a representative part of the same type; the same holds for the sockets, the transistors and the relay. The oscillator X1 is out of production and is priced with an equivalent of the same manufacturer (KC5032Z125.000C1JX00). The price of the Peltier controller, 62.99 EUR, is converted at the reference rate of the European Central Bank of 21 December 2026 (1 EUR = 1.0707 USD). The parts cost about 235 USD per instrument, and four of them (Peltier controller, DDS, gain/phase detector and Teensy 4.0) make up more than three quarters of it. Not included: the printed circuit board and its assembly, the quartz crystal, the sensor module with the Peltier element and the thermistor, the measurement cell, the fan and heat sink, the power supply, the enclosure and the cables. The complete list, with one line per value and the link to each price, is `research/paper/data/bom/openqcm_next_bom.csv`.

**Table S14.** Bill of materials of the openQCM NEXT electronics used in this work, in order of cost (TEC: thermoelectric cooler, i.e. the Peltier element).

| reference | function | part | manufacturer | qty | unit price [USD] | cost [USD] | source |
|---|---|---|---|---|---|---|---|
| U8 | TEC controller module | MTD415T | Thorlabs | 1 | 67.44 | 67.44 | Thorlabs |
| U1 | Direct digital synthesiser | AD9851BRSZRL | Analog Devices | 1 | 53.61 | 53.61 | DigiKey |
| U3 | Gain/phase detector | AD8302ARUZ | Analog Devices | 1 | 38.58 | 38.58 | DigiKey |
| none | Microcontroller board | Teensy 4.0 | PJRC | 1 | 23.80 | 23.80 | SparkFun |
| U4 U5 | Output amplifiers (phase ×1.5, magnitude ×2) | LM7301IM5/NOPB | Texas Instruments | 2 | 3.96 | 7.92 | DigiKey |
| U2 | Drive-level digital potentiometer | AD5252BRUZ1 | Analog Devices | 1 | 7.18 | 7.18 | DigiKey |
| U7 | TEC supply overvoltage protection | LTC4360CSC8-1#TRMPBF | Analog Devices | 1 | 4.56 | 4.56 | DigiKey |
| IC3 | TEC supply relay | IM03, 5 V, DPDT | TE Connectivity (Axicom) | 1 | 3.58 | 3.58 | DigiKey |
| C33 | TEC supply bulk capacitor | ECASD41E106M040KA0 | Murata | 1 | 2.11 | 2.11 | Mouser |
| J2 | Sensor-module FFC connector (crystal, TEC, thermistor) | 2005280120 | Molex | 1 | 2.03 | 2.03 | DigiKey |
| P1 P2 | Sockets for the Teensy 4.0 | 1 × 14 socket, 2.54 mm | any | 2 | 0.87 | 1.74 | DigiKey |
| U9 | Temperature sensor (I2C) | MCP9808T-E/MC | Microchip | 1 | 1.40 | 1.40 | DigiKey |
| X1 | DDS reference clock | KC5032A125.000C10E00 | Kyocera | 1 | 1.34 | 1.34 | DigiKey |
| J1 | TEC power jack, 2 A | 694102304002 | Würth Elektronik | 1 | 1.28 | 1.28 | DigiKey |
| IC1 | 5 V regulator | MIC5219-5.0YM5-TR | Microchip | 1 | 1.19 | 1.19 | DigiKey |
| IC2 | 3.3 V regulator | MIC5219-3.3YM5-TR | Microchip | 1 | 1.19 | 1.19 | DigiKey |
| D1 | RGB status LED | 150120M173000 | Würth Elektronik | 1 | 0.83 | 0.83 | DigiKey |
| J3 | Fan connector | SM04B-SURS-TF | JST | 1 | 0.70 | 0.70 | DigiKey |
| U6 | TEC supply switch (MOSFET) | SI1308EDL-T1-GE3 | Vishay | 1 | 0.62 | 0.62 | DigiKey |
| Q1 Q2 Q3 | Crystal driver / relay driver | MMBT3904 | any | 3 | 0.14 | 0.42 | DigiKey |
| F1 | TEC supply resettable fuse | 0ZCG0200AF2B | Bel Fuse | 1 | 0.39 | 0.39 | DigiKey |
| D2 | Relay flyback diode | 1N4148W-7-F | Diodes Inc. | 1 | 0.18 | 0.18 | DigiKey |
| R | Resistors, 0805 | 13 values | any | 30 | 0.10 | 3.00 | DigiKey |
| C | Ceramic capacitors, 0805 | 10 values | any | 27 | 0.17 to 0.18 | 4.70 | DigiKey |
| L | Inductors, 0805 (reconstruction filter) | 2 values | any | 3 | 1.34 to 1.68 | 4.70 | DigiKey |
|  | **Total** |  |  | 86 |  | **234.49** |  |
