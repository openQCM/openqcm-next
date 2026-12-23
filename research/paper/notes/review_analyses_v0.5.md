# Analyses requested by the v0.4 review (R2, R4, R5, R7) — results for v0.5

2026-12-21. Review: `REVISION_PLAN_v0.4.md` (in the git history, last in `e1c68ed`). Scripts in `../analysis/`, outputs in
`../analysis/results/v2/review/` (each with a `.md` table), all run by `reproduce.py`. Inputs are the v0.4 per-sweep
tables and the raw sweeps; the v0.4 results are untouched. P = phase-shifted Lorentzian, A = maximum of G with its
half-height width; n = 3–9 unless stated. Path A (Marco, 2026-12-21): retrospective scope, KG as a consistency check.

## R4 — sensitivity to the analysis choices (`run_sensitivity.py`)

Thirteen scenarios on all 120 sweeps, one change at a time; eleven are alternative settings of the rule, two force
the fold on every sweep or on none (diagnostic extremes). Nothing was tuned on KG.

- **The paper's main paired result holds in every scenario, forced ones included**: in water, P is closer to KG than
  A on the frequency in 8 of 8 overtone × instrument pairs; mean |ε_f| is 7.5–8.0 % for P against 26–27 % for A in
  the rule scenarios (9.7 % vs 56.9 % with every sweep folded).
- **The bandwidth comparison is not robust**: P beats A on |ε_Γ| in 5 of 8 pairs in v0.4 and in 3–6 of 8 across
  scenarios; the mean |ε_Γ| of P ranges 3.6–5.4 % against 3.9–5.8 % for A. "Both estimators read the bandwidth
  within a few percent" is supported; "P improves the bandwidth" is not.
- **Fold threshold.** Only DS-2 water n = 3 sits on the threshold (depths 0.87862, 0.87816, 0.88040 against 0.88).
  Thresholds 0.87/0.89, the firmware correction and no smoothing each change one or two of these decisions; that
  single group moves by up to 24 Hz in Δf and 45 Hz in ΔΓ (ε_Γ +7.3 … +13.2 %, KG-1 1.002–1.027). No other sweep
  changes decision in any rule scenario.
- **Fit window.** The largest rule effect: ±2 Γ_hh moves ΔΓ by up to 59 Hz (4.7 %, DS-3 gluc10 n = 3) and lowers the
  KG-1 minimum to 0.824; ±2.5 Γ_hh up to 26 Hz; the symmetric window clipped at the sweep edge (the remedy for the
  27/120 right-clipped sweeps: DS-2 water n = 9, isopropanol n = 5–9, DS-3 all liquids n = 9 and gluc10 n = 7) moves
  Δf by up to 25 Hz and ΔΓ by up to 29 Hz, all at n = 9. The ±3 Γ_hh choice therefore carries a few percent on Γ.
- Baseline length (50/200 samples) and the instrument's 300-point thinning: ≤ 0.5 Hz everywhere.
- Gate: 0 fallbacks in every rule scenario; the 30 rejections are all in `fold_all` (|φ| > 60°).
- KG-3: isopropanol mean deviation −1.4 … −0.7 % (f) and +0.7 … +2.1 % (Γ) over the rule scenarios; glucose mean
  −3.6 … −3.5 % (f) and −2.0 … −1.7 % (Γ). Not changed in sign or order by any choice.

Not reconstructible from the dumps: the live fold latch across consecutive sweeps, the sweep-speed transient (E2).

## R2 — detector and ADC levels (`run_detector_levels.py`)

| dataset | medium | 20 log\|H\| [dB] | 20 log\|K·H\| at the detector [dB] | \|K·H\| at max G [dB] | ADC max (mag / phase) [V] |
|---|---|---|---|---|---|
| DS-2 | air | −36.6 … −4.5 | −16.2 … +15.9 | +6.6 … +15.8 | 2.75 / 2.80 |
| DS-2 | liquid | −36.6 … −22.2 | −16.3 … −1.9 | −6.9 … −1.9 | 1.69 / 2.70 |
| DS-3 | air | −40.4 … −4.1 | −20.1 … +16.3 | +8.3 … +16.2 | 2.78 / 2.83 |
| DS-3 | liquid | −40.5 … −21.7 | −20.1 … −1.4 | −6.8 … −1.4 | 1.72 / 2.78 |

The AD8302 compares K·H, K = 10.4188 (+20.356 dB): every sweep is inside its nominal ±30 dB, and the ADC stays below
3.3 V. "The divider ratio sits at the edge of the detector's range" (SI S3, Discussion) compared |H| with the
detector range and is withdrawn; so is the larger R17 justified by it. Absolute levels in dBm, the detector's
frequency response and its phase linearity near 0° are not in the data. Round trip Z → (V_MAG,raw, |φ|) →
compensation → inversion: exact to 1e-15; with the unsigned phase R and |X| are exact and X has the wrong sign in
104 of 200 random cases (G is even in φ, B odd).

Forward model: the slope error k_mag now acts on log10|K·H| before the nominal compensation
(`run_forward_model.py`, block D only changes). One-off comparison with the archived v0.4 rows:

| case | k_mag | M error v0.4 → now [%] | f_psl − f_s v0.4 → now [Hz] | Γ_psl − Γ v0.4 → now [Hz] |
|---|---|---|---|---|
| air n=1 like | 1.05 / 0.95 | +2.7 → −8.7 / −2.6 → +9.5 | −30.3 → −33.7 / −32.0 → −28.5 | +10.9 → +0.0 / +7.4 → +17.8 |
| air n=9 like | 1.05 / 0.95 | +8.1 → −3.9 / −7.5 → +4.0 | −15.8 → −17.9 / −18.0 → −15.8 | +9.2 → +3.8 / +4.7 → +10.5 |
| water n=5 like | 1.05 / 0.95 | +15.3 → +2.6 / −13.3 → −2.5 | −32.7 → −35.5 / −23.9 → −20.5 | −6.6 → −14.2 / +22.2 → +31.1 |
| ipa n=9 like | 1.05 / 0.95 | +13.4 → +0.8 / −11.8 → −0.8 | −63.6 → −68.7 / −32.0 → −26.4 | −4.0 → −17.9 / +23.1 → +38.0 |

A ±5 % slope error is now a ±1–10 % magnitude error (largest in air, where |K·H| is far from 0 dB) and moves P by
up to 6 Hz in f and 15 Hz in Γ relative to v0.4's model; the SI S6 table must be regenerated with it.

## R7 — the bias law (`run_bias_checks.py`)

- With the **known** baseline, the closed forms hold to the grid: on 1 Hz, |Γ_hh/Γ − √(1 + 2 tan²(φ/2))| ≤ 7.4e-5 and
  the midpoint within 0.002 Hz of 2Γ tan(φ/2), for φ = 0 … −40° and Γ = 65 and 1600 Hz; both crossings always inside
  the window. The review's acceptance (1 Hz, 0.001) is met by orders of magnitude.
- The **operational** estimator (baseline = mean of the first 100 samples) is biased by its baseline on wide
  resonances: at Γ = 1600 Hz the estimated baseline is 0.118–0.198 mS against 0.100 (the dispersive tail), and
  Γ_hh/Γ = 0.965–0.995 for every φ, including φ = 0 (0.983). SI S4's attribution to a crossing cut by the window is
  wrong; the deviation is the baseline, and the `run_bias_theory.py` comment "G_off is recovered" is false there.
- Data: Δf_A − Δf_P (−150 … −646 Hz in liquid) is matched by the change of Γ tan(φ/2) between liquid and air within
  68 Hz, i.e. ≤ 3.7 % of ΔΓ. The remaining Δf_P − Δf_KG (water and isopropanol: −205 … +29 Hz, median −100 Hz) is
  outside the bias law and stays unexplained.

## R5 — KG comparisons with uncertainty (`run_kg_uncertainty.py`)

- **KG-1** (P): standard uncertainty 0.0002–0.019 (largest DS-2 water n = 3, the fold-threshold group);
  leave-one-sweep-out ranges are of the same size. The f–Γ covariance changes u by a factor 0.76–3.5 (largest at
  DS-3 water n = 3, then the fold-threshold group).
- **KG-3**: the air reference contributes up to 28 % of u(R) (it does not cancel). The glucose deviations from the CRC
  ratio are 10–44 standard uncertainties from zero in f and 3–156 in Γ (e.g. 5 %, n = 3: −4.40 ± 0.12 % in f): the
  deficit is systematic, not replica noise. Isopropanol: f within ±0.9 % except n = 5 (−4.0 ± 0.5 %); Γ +4.9 / +5.3 % at n = 7 / 9, where the
  window is right-clipped.
- **KG-2** (P, slope of log(shift/n), expected −0.5): DS-2 −0.536 … −0.625 with SE 0.006–0.031 (Γ in water 8 SE from
  −0.5); DS-3 −0.454 … −0.517, all within 1.3 SE. Leave-one-n-out ranges up to 0.12. The −0.5 model leaves residuals
  of 2.6–8.2 % (DS-2) and 3.1–5.4 % (DS-3). On the shifts themselves the slopes are +0.38 … +0.55.
- **Scenarios** (not uncertainties): liquid temperature on the isopropanol/water ratio −0.45 %/K for a common shift,
  ±5.5 % for ±2 K in opposite directions; a finite air load lowers ε by 0.50 % (water) and 0.37 % (isopropanol) and
  raises the KG-3 ratios by 0.04–0.13 %.

## What changes in the text (to be applied in the v0.5 text step)

1. Frequency: the paired A → P improvement in water is robust to every analysis choice tested; keep it as the main
   result. Bandwidth: report that both estimators are within a few percent and that P does not improve it.
2. State the fold-threshold sensitivity of DS-2 water n = 3 and the window dependence of Γ (a few percent).
3. Withdraw "edge of the detector's range" and the R17 recommendation; give the |K·H| range.
4. SI S4: the baseline, not the window, explains the 1600 Hz rows; give the known-baseline test.
5. KG-3 glucose deficit: systematic (≫ replica scatter); attribute to nothing without a control (temperature,
   composition, instrument are all open).
6. KG-2: describe the regression on shift/n with −0.5 expected (or on the shift with +0.5), with SE.
