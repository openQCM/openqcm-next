# Manuscript v0.4 → v0.5 (2026-12-21)

Driven by the independent review `../REVISION_PLAN_v0.4.md` (IDs R1–R9), fact-checked the same day. Marco's decision:
path A, a retrospective scope with Kanazawa–Gordon presented as a consistency check that the data pass with close
agreement; title and abstract changed at word level only. v0.4 is archived in `archive/manuscript_v0.4_2026-12-21.md`
and `archive/supporting_information.template_v0.4_2026-12-21.md`.

| ID | change | where |
|---|---|---|
| — | "validated" → "tested" (title); "inverted exactly" → "in closed form"; "a property of the electronics" removed; "follow" → "agree closely with"; "common to all the liquids" → "the same overtone pattern in all the liquids" | title, abstract, Introduction |
| R1 | pipeline reproducible from an empty `results/` (`reproduce.py`, `compare_results.py`); results regenerated for v0.5 (four SI entries move at the last digit) | `analysis/`, README |
| R2 | detector levels on |K·H|: −20 to +16 dB, inside the AD8302 range; "edge of the detector's range" and the R17 recommendation withdrawn; raw and compensated V_MAG distinguished; forward-model slope error on log|K·H| | §2.2, Discussion, SI S3, S6 (vii), S11 item 7 |
| R3 | inversion "exact for the ideal divider"; G conditional on calibration, B on the assumed branch, φ_fit does not identify φ_b and δ; fold exceptions in liquid named; δ wording (r + δ = r − min r); ∂G/∂φ vanishes only at zero phase; ΔD tested through ΔΓ | §2.2, §2.3, SI S3 |
| R4 | sensitivity to fold threshold, window, baseline, smoothing, firmware, thinning (13 scenarios): frequency gain of P robust in all; bandwidth comparable; fold-threshold group and window effect stated; clipped-window list completed (27/120); "fallback 0 %" qualified | §3.3, SI S5 |
| R5 | KG-2 described on shift/n (−0.5) and on the shift (+0.5) with standard errors; the air reference does not cancel in KG-3 (propagated); KG-1 with f–Γ covariance; "the three tests hold" → close agreement; "therefore instrumental" → "associated with the instrument–crystal pair"; temperature sentence on ratios corrected (−0.45 %/K common); retrospective analysis declared | §2.4, §2.5, §3.4, Discussion, SI S2, S5 |
| R6 | glucose: "at least 14" → 34 for 2.5 % steps (14 from water to 5 %); resolution → single-sweep scatter 0.04–0.08 % (f) and 0.01–0.06 % (Γ) on n = 3–9, not a validated resolution; deficit grows with concentration and is systematic (10–44 standard uncertainties in f); liquid-independence claims removed | §3.4, Discussion, Conclusions, SI S9 |
| R7 | bias law: known-baseline test separated from the operational estimator; the 1600 Hz deviation is the baseline, not a cut crossing; Δf_A − Δf_P matched within 3.7 % of ΔΓ; "a quarter" → 0.28 Γ; widening 1.4–7.9 %; φ at 45 MHz in air −27…−28°; φ sign exceptions; non-monotonic φ(n); plateau SD with its exception | §3.2, §3.5, Conclusions, SI S4 |
| R8 | 300-point thinning stated as < 0.6 Hz (measured), regression test fixed in the software (`d3e2747`); Data Availability: correct calibration folder, repository URL, reproduce.py; DS-3 clock not attributed | §2.1, §2.5, Data Availability, SI S5 |
| R9 | "flat plateaus" removed; Fig. 3/4 provenance equation numbers; process wording in SI S2; README updated; this change log | §3.3, `make_figures_v2.py`, SI S2 |

Not done (need Marco or new work): SI S1 still points to the literature table instead of including it, Table 1
sources per entry and "not reported" wording, an updated prior-art search (R9.1–2); author list, affiliations, CRediT,
funding, conflicts, licence and a tagged release for "raw data and analysis code are released" (R9.6); SI S12 bill of
materials; Fig. 5 shading and set markers, Fig. 6–7 uncertainty bars on the references (R9.3); experiments E1–E5.

## Simplification pass (2026-12-21, Marco)

The first v0.5 text had absorbed the review's numbers into the main text and become dense with figures and SI
pointers. On Marco's request the main text was rewritten for readability: concept first, one supporting number where it
carries the argument, details and every number asked for by the review moved to the SI (S2–S5, S9), which keeps them
all. Body 4145 → about 3140 words; SI pointers 28 (v0.4) → 22. No claim was strengthened: the main text keeps the
retrospective scope, the consistency-check framing, the systematic glucose deficit and the robustness of the frequency
gain, each stated once in words. `notes/number_check_v0.5.md` says where each number is now quoted.

## Frequency steps of the DDS (2026-12-22)

§2.1 said "in 1 Hz steps". That is the step requested by the software; the firmware of both instruments computes the
tuning word in a 32-bit float, so the synthesised step is 0.47 to 3.73 Hz depending on the overtone. §2.1 now says
"nominal step of 1 Hz" and states the rounding; SI S7 (renamed "Firmware effects") quantifies it on the 120 sweeps with the new
`analysis/run_frequency_grid.py`. The results of the paper are unchanged:
the stored frequency axis is still the requested one, and correcting the raw samples in full moves P by at most 0.9 Hz in
f_res and 1.7 Hz in Γ (0.5 and 0.8 Hz on the shifts). The ripple of the rounding is found in the raw
liquid sweeps of both instruments at n = 7 and 9, at the period of a 125 MHz clock: this also settles the DDS clock of DS-3,
which R8 had left open.

## Bill of materials (2026-12-22)

SI S12 filled: Table S13, generated by `make_si.py` from `data/bom/openqcm_next_bom.csv` (public prices for one piece, chosen by
Marco; read on 2026-12-22) and checked against the as-built netlist. Oscillator and relay identified by Marco,
MTD415T price read by Marco on the Thorlabs page (62.99 EUR). The off-board parts are listed as not included.
