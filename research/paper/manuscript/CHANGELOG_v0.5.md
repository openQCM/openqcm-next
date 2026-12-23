# Manuscript v0.4 → v0.5 (2026-12-21)

Driven by the independent review `REVISION_PLAN_v0.4.md` (IDs R1–R9; in the git history, last in `e1c68ed`), fact-checked the same day. Marco's decision:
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

Not done on 2026-12-21 (R9.1–3 and R9.6 closed on 2026-12-22, last section below): SI S1 still points to the literature table instead of including it, Table 1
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

## Authors, bibliography, literature tables and figures (2026-12-22, R9)

SI tables renumbered: the literature table is now Table S1, the old S1–S13 are S2–S14. The sections above keep the old numbers.

- **Authors and declarations.** Authors, affiliation and addresses given by Marco; equal contribution of the two authors and no
  funding, as he stated. The conflict-of-interest text says that the authors co-founded openQCM and belong to the company that
  develops and sells the instrument. Licences in the Data Availability Statement (`LICENSING.md`). Keywords cut to ten.
- **Bibliography.** The entries with a DOI compared with Crossref or DataCite, those without one checked on their source
  where it could be reached (not seen: Bredée 1940 itself, the CRC page). Wrong and corrected: Bredée and de Booys (title), the 1916 dextrose density (author and title: R. F. Jackson, read in full, formula
  confirmed), AD8302 data sheet (Rev. B, 2018), Kanazawa and Gordon 1985b (title), author names of Muñoz 2023 and 2026,
  Mohamadou, Nogales, Mlynek. Our reading notes moved from `note` (printed) to `annote` (not printed).
- **Table 1.** A source in every cell; "not reported" where the source is silent. Dixon 2008 dropped (no test in a Newtonian
  liquid) and Zhao 2015 added for the ring-down row. "KG cited" withdrawn for Muñoz 2023, which does not cite it.
- **Prior art, updated on 2026-12-22.** The sentence "neither the inversion of a scalar gain/phase detector on a resonator…"
  was wrong: it exists on ultrasonic transducers (Khmelev 2018, with the same AD9851 and AD8302), on a piezoceramic sensor
  (Huang 2020) and on a surface-acoustic-wave resonator (Nguyen 2017). The claim is now limited to the quartz crystal
  microbalance and to what the search found; new works cited, three rows of Table 1 added or rewritten. The product page of the manufacturer already
  shows the run of the first instrument (conductance maximum) against Kanazawa–Gordon: said in Table 1 and in the Data
  Availability Statement. Search record in `literature/novelty_assessment.md`.
- **Acknowledgments.** Added, at Marco's request: Dr. Qifeng Wang (then at Northwestern University), for the early
  stage of the work: knowledge and ideas, first data analysis and first Python code for impedance analysis.
- **SI S1.** The table is in the document (Table S1, with the grade of reading) instead of a path in the repository.
- **Introduction.** Two general statements narrowed: an oscillator *read by its frequency alone* does not give the
  dissipation; the dissipation is *usually* measured with bench instruments.
- **SI S2–S4.** Wording about the drafting process removed.
- **Figures 5–7.** Fig. 5: shading only between the first and the last saved sweep of a medium, lines broken at the changes
  (which were not timed), sweeps numbered, the fold-threshold sweep ringed. Figs. 6–7: replica standard deviations on both
  rows, change of the reference for ±2 K on the liquid, asterisk on the threshold plateau; in Fig. 7c the marker
  identifies the overtone in both ratios. Captions of Figs. 2, 3, 5–8 completed. No result changed: the only new numbers
  are three rows of `kg_scenarios.csv` (`run_kg_uncertainty.py`).
- **Pipeline.** `reproduce.py --pdf` stopped when pdflatex cut a UTF-8 character at the end of a message line (new author names
  in the references): the output of the steps is now decoded with replacement.

## Figures and cross-references (2026-12-22, Marco reading the PDF)

Supersedes the marks added to Figs. 5–7 in the section above. No result changed: the figures are redrawn from the same files.

- **Fig. 1** redrawn at its printed size (no text below 8 pt), with the symbols of Eqs. (1)–(2). Not drawn any more: connector pins,
  part numbers of the amplifiers, coupling capacitors, drive resistor; the caption says so for the last two.
- **Palette.** Two colours, the frequency blue and the dissipation brown of the instrument software: *G* and *B*,
  *V*_MAG and *V*_PHS (Fig. 2), the fit (Fig. 3), the two instruments (Fig. 8). The media have the same colours in Figs. 4 and 7.
- **Size.** Figs. 3 and 5–7 drawn so that at the width of the page their text is as large as that of Fig. 2.
- **Fig. 5.** Lines joined across the media; the borders of the shading fall halfway between two sweeps, because the changes were not
  timed (said in the caption). Ring and sweep numbers removed.
- **Figs. 6–7.** Temperature bands, bars, boxes and asterisk removed. Fig. 7: (a) over (b), (c) on the right.
- **Sweep on the fold threshold.** Only in SI S3, which now also gives the scatter of the fitted angle on that plateau and
  says where the sweep shows in Figs. 5–7. The effect of ±2 K on one liquid stays in SI S2.
- **Links.** Figures, equations, tables and sections cited in the text are links in both PDFs (`md2tex.py`). References
  between the main text and the SI stay plain text: the two PDFs are separate files and the journal renames them.

## SI figures on the same palette (2026-12-22)

All twelve SI figures redrawn with the colours of the main text, now defined in one module (`analysis/palette.py`). No result changed.

- Blue and brown for *V*_MAG and *V*_PHS (S1), *G* and *B* (S2), the shifts of frequency and bandwidth (S12); the shades of the software for
  the overtones (S8, S9); the media as in Figs. 4 and 7 (S5, S10); the instruments as in Fig. 8 (S11); one colour per estimator (S3–S7).
- **Fig. S7, defect corrected.** The points of the second instrument were drawn with a white edge and no fill, hence invisible; the values
  were already in the tables. The caption now names the six estimators and says that five widths of M lie outside the axes.
- Legends moved off the data (S2, S3, S8, S10); S10 and S11 printed smaller; captions of S2, S11 and S12 completed.

## Symbols and legends in the SI (2026-12-22)

No result changed: pipeline run again from an empty results folder, every file it writes identical to the committed one.

- **Subscripts.** Γ_hh, Δf_KG, ε_f, f_res and the like were printed with the underscore in the text of the SI, in the headers of its tables and
  on the axes of Figs. S1–S3, S5, S7, S8, S10 and S12. Now set as subscripts (`md2tex.py` for the headers).
- **Table S5.** The header "max |ε_f| [%]" was cut at its vertical bars and spread over three columns; one column now.
- **Figs. S9 and S12.** Legends below the panels, at the size of the axis labels; in S12 each entry shows marker, line and slope.

## Table S10, label of the air data of 2026-09-03 (2026-12-23)

"Same instrument class" is now "first instrument, crystal not certain": Marco confirmed that the board is the one of DS-2; the crystal was either
another one or the same regenerated. No number changed.
