# Changelog

Reconstruction of the openQCM NEXT development history. Format inspired by
Conventional Commits. Versions are marked by Git tags.

## [Unreleased] — `impedance-analysis`

### Docs — software manual in technical form, PDF and markdown (2026-12-23)

- `9c273cf`: `docs/guide/manual.html`, ten chapters and three appendices, in place of `user-manual.md` and its PDF, which followed the Q-1 manual too closely. Sections,
  figures, tables and equations are numbered; the procedures have prerequisites and expected result; section 6.5 has the acceptance criteria of a sweep.
  `openQCM_NEXT_Software_Manual_v1.0.0-rc.1.pdf`, 34 pages, is made by `build_manual.py`, which replaces `build_manual_pdf.py`.
- `c5a95cf`: `docs/guide/manual.md`, the same text for GitHub, written by the same script.
- `figures/make_manual_graphs.py`: five graphs, from the sweeps of 2026-09-11, the electrical model and the average of the program.
- Checked: every page looked at; quoted texts found in the code; links, anchors and equations of the markdown. The residual of the fit is 0.15–0.65 % in liquid and up to
  2.65 % in air on the 45 sweeps, not 0.16–0.50 % and 2.6 % as written elsewhere. Not checked: the procedures on the board.

### Docs — user manual redrafted on the Q-1 model, and its PDF (2026-12-23)

- `af3fb35`: `docs/guide/user-manual.md` follows the structure of the openQCM Q-1 manual: cover, scope, introduction to the QCM, 23 chapters, 21 numbered
  figures, glossary, references pinned to `a7a2e4c`, revisions. The chapters have new numbers.
- `docs/guide/openQCM_NEXT_Software_User_Manual_v1.0.0-rc.1.pdf`, 37 pages, made from the markdown by `docs/guide/build_manual_pdf.py` (Python standard library
  and Google Chrome). Marco's decision: only the blue `#008EC0` and the brown `#DD8E6B` of the interface, with light tints and greys.
- `make_manual_figures.py`: numbered marks in blue, new captures (menus, connection, cursors, status bar), 15 simulated minutes instead of 30, about one minute.
  `make_manual_schematics.py`: signal path, first measurement, firmware update.
- Checked: every page looked at, anchors, figure numbers, bookmarks, web links; the two DOI answer 403 to an automatic request. Not checked: the procedures on the board.

### Docs — first version of the software user manual (2026-12-23)

- `9c212ac`: `docs/guide/user-manual.md`, for the people who use the instrument, 12 chapters from the installation to the troubleshooting. Linked from `README.md` and
  `docs/README.md`. Markdown only; the PDF comes later.
- The 13 screenshots in `docs/guide/figures/` are the real program fed with **simulated** data: ADC counts of a 5 MHz crystal, air then water, through
  `MultiscanProcess`, `Worker` and `MainWindow`. `make_manual_figures.py` makes them again in about two minutes, in a temporary folder.
- README, "Use", corrected: the control is switched ON before *T SET*, which is disabled until then.
- Not checked: the procedures on the board, the page as GitHub shows it.

### Changed — Legacy: D is the band / 1e6, shown in Hz (2026-12-23)

Marco's decision: band / F in ppm, used since 2026-12-17, was a misunderstanding. The original NEXT software divides the −0.3 dB band by a fixed
1 000 000, the same for every overtone. Carried from `main` (`cdf1270`, `07613a0`): `resonance.amplitude_dissipation`, the unit in the Datalog View,
`dissipation_ppm` removed.

- `9cfe4db`: `ImpedanceChain.published_dissipation()` gives the D of the run's method to multiscan and single mode. In a *Legacy* run the dissipation panel
  is in Hz, it is not divided by n, and the D / Γ selector is hidden.
- The other two methods are unchanged: D = 2Γ/f in 10⁻⁶.
- Checked: replay of the 2026-09-11 sweeps against `ec5e658`, only D of *Legacy* changes; board in air, 95 s: 49, 48, 59, 67, 79 Hz.
- ⚠️ **`_legacy` datalogs from 2026-12-17 to 2026-12-23 are in ppm.** The Datalog View recognises them.

### Software — one copy of the application icon (2026-12-23)

`bf22640` (`786e8b9` on `main`): 56 unused files removed, six more copies of `favicon.png` and `favicon.ico` and the three `icon/colour` folders. The application loads
`openQCM/res/icon/favicon.png`; `favicon.ico` stays next to it for a Windows package. No code changes.

### Docs — the datalog of 2024-05-29 holds the maximum and half width of G (2026-12-23)

- It was described as *amplitude method, width at −0.3 dB*. The sweeps of that day, processed again with the first impedance code (`7cf7726`), give the
  logged frequency within 1 Hz in air and the logged width within about 10 %; the amplitude peak is 250–1350 Hz away in water on overtones 3–9.
- `e65fb6b`: READMEs of the study and of `research/`. `ccd909f`, `b54de9a`: labels and column names of the section written by `run_glucose.py`, and one
  internal note that drew a conclusion from the wrong label. Full pipeline in a clone: no number changes. The manuscript does not use this datalog.
  The entry of `a2832fc` below says *amplitude method*: read *maximum of G*.
- No screenshot of the main window in the README: it waits for a run in water with the default method (`05ba0fb`, `edc04aa`).

### Docs — schematic and firmware folders, SI Table S10 (2026-12-23)

- `docs/schematic/` keeps what is current: the as-built sheet, its KiCad project and the netlist read by the manuscript. The original Rev. 3.0, its
  A4 redrawing in Italian and the check reports are in `archive/schematic/`. Method page and circuit figure point to the as-built sheet.
- Carried from `main`: `software/` ships the two `0.1.5e` images only; the image of `0.1.5` and the release image of `0.1.5a` are in
  `archive/firmware/`. The updater takes the file named after `Constants.FW_VERSION`, so it is not affected.
- SI Table S10: the air data of 2026-09-03 are labelled "first instrument, crystal not certain". No number changed.

### Docs — README of every study on one model, full glucose datalog (2026-12-23)

Fifth phase of the reorganisation. No code of the software, no raw data changed.

- `a2832fc`: `research/glucose-2024-05-29/data/2024-May-29_14-21-38_multi_.csv`, 541 rows, the whole session. Until now only an extract was here.
- `ff3be14`, `9312b00`: the scripts of the manuscript read it. Pipeline run from an empty results folder: only the section on the production datalog
  of DS-3 changes (amplitude method, water: Δf 1.17–1.42 times Kanazawa–Gordon), plus the manifest. No number of the manuscript uses it.
- `8ecd2ea`, `6efc6a2`: the five studies have the same README: question, answer, status, conditions, files, results, limits, how to reproduce.
  Three long pages keep their text under a new name: `datalog-as-acquired.md`, `impedance-vs-amplitude.md`, `characterisation.md`.
- `a0ded07`: the air sweeps of 2026-09-03 are of board 1920; their crystal is not certain.
- Not recorded, written as such: board and crystal of 2024-05-29, terminations of 2026-09-03, temperature of every liquid.

### Docs — algorithm reference, datalog format, research environment, developer guide (2026-12-23)

Fourth phase of the reorganisation, documents only. 137 tests OK (1 skipped).

- `50912db`: `ALGORITHM.md` aligned with `impedanceChain.py` and `lorentzian.py`; section numbers unchanged. The worked example (§11) was computed on
  the samples of the file without the smoothing of the instrument: it has both columns now. On that sweep the default method gives
  f_res 4 998 023.32 Hz, Γ 979.25 Hz, D 391.86 · 10⁻⁶.
- `02555dc`: `software/docs/DATA_FORMAT_datalog.md`, new: names, columns, units, how to read the files, what older ones hold. `Relative_time` starts from
  the first averaged values, about a minute after START; the README said from the start of the run.
- `411d8ff`: the research scripts need the environment of the software plus pandas 1.4.2. The scripts of the manuscript need neither PyQt nor pyserial.
- `3ac6e2a`: developer guide, one measurement followed through the code and the steps to add a method.
- Seen, not changed: some comments of the code are out of date (`impedanceChain.py`: a legacy D "is not main's number", the damped-load branch "is not
  validated"; `lorentzian.py`: "argmax (the standard)", φ "the same in air and in liquid").

### Docs — README for two readers (2026-12-23)

Third phase of the reorganisation, documents only.

- `eed5e92`: the README is an entry point for who uses, changes, studies or cites the project, 580 → 180 lines. The method moves to
  `docs/impedance-analysis/METHOD.md`, the architecture and the file tree to `docs/guide/development.md`. Corrected: the phase-shifted Lorentzian
  is the default method (the README said "optional" and "experimental" elsewhere), its angle is not the same in air and in liquid, the datalog names.
  The table of the tags and the roadmap are gone: they are in this file and in HANDOFF §5.
- The README says that this version has been run on macOS only and not yet in liquid (`docs/VERIFICATION_1.0.0.md`, B6 and C).

### Docs — superseded material to `archive/`, working notes out (2026-12-23)

Second phase of the reorganisation. Files moved with `git mv`, unchanged; references in separate commits. No change of behaviour, no data
touched, no path used by the manuscript moved.

- From `main`: `bb2589a` firmware `0.1.5a`–`d`, `a80aec6` Peak Detection prototypes, `4a44c7a` `archive/README.md` with what
  replaced each item, `70b0379` `CLAUDE.md`.
- `ef5dce7`, `af9e5b4`, `88ca24b`: earlier descriptions of the method, `admittance-circle-fit` and the executed plan to `archive/`; the open
  plan on the noise to `docs/internal/`.
- `e1c68ed`: the overtone note and the section of Johannsmann 2021 to `docs/impedance-analysis/`.
- `4ce4c6d`, `f675567`: three session prompts, the review plan of the manuscript v0.4 and `docs/SESSION_PROMPT.md` leave the
  repository; the open points of the last one are in HANDOFF §5.
- `ec73657`: `LEGGIMI.md` is now `docs/schematic/openQCM_NEXT_A4_note.md`, in English.
- `16ab385`: comments and docstrings only, syntax trees identical. `6160be4`, `05b68f6`: links; `fs-estimators-liquid.md` marked superseded.
- 137 tests OK (1 skipped), 42 on `main`. Paper pipeline from an empty results folder: 88 result files identical, only the manifest with
  hashes and date differs.

### Docs — indexes for outside readers (2026-12-23)

First phase of the reorganisation (HANDOFF, "Reorganisation of the repository"). New files only, no file moved.

- `f293daa`, `2232016` (from `main`, `1a0ced8`, `d183541`): `CITATION.cff`; `firmware/README.md`, which version to use, what each one changes
  and its effect on the data, what the `-TEST` variants are for.
- `a55632c`: `research/README.md`, the studies with their status, conditions, data formats and use in the manuscript.
- `1225ab9`: `docs/README.md`, what to read for each purpose.

### Research — paper: symbols and legends of the SI (2026-12-22)

`6363105`: Γ_hh, Δf_KG, ε_f and the like, printed with the underscore in text, table headers and axes, are now subscripts; the split
header of Table S5 is one column; legends of S9 and S12 below the panels, larger. Closes the two cosmetic items left open by `82595eb`.
Full run on `8e24df2` (`constants.py` changed for `1.0.0-rc.1`): 88 result files identical; main 15 pp., SI 46 pp.

### Changed — towards the first release, `1.0.0-rc.1` (2026-12-22)

- `b66e127`: the datalog name says the method the same way in both modes. PS Lorentzian: `<ts>_multi.csv`, `<ts>_F<n>.csv`. Maximum of G:
  `_max`. Legacy: `_legacy`. ⚠️ Until now `<ts>_multi.csv` was the maximum of G, the default wrote `<ts>_multi_lorentzian.csv` and the
  fundamental was `F0`, now `F1`. The program log is `openqcm-next.log`, 1 MB and three old files; it never rolled over before.
- `6e578ea`: the `_amplitude` comparison datalog, a test tool, is removed with its code.
- `14798d3`: `-TEST` firmware is no longer accepted silently; the F/D vertical axis setting stays as it is.
- `2385fb4`: plot titles without "Real-Time Plot" and "(exact)"; the title of the dissipation plot follows the quantity shown; the sweep
  plot is called "Amplitude", which is all it draws.
- `b3ab3ee`: update check with the standard library (`common/updateCheck.py`). Only a newer version is announced; a missing page no longer
  stops the launch; Help > Check for Updates always answers. `pandas` is no longer a dependency.
- `f9221f7`: version `1.0.0-rc.1`, one constant for window title, About and update check.
- `docs/VERIFICATION_1.0.0.md`: what is verified and what is missing before `1.0.0`. README: the installation command for Apple silicon.
- 137 tests OK. F, D, G and B identical to the previous version on the sweeps of 2026-09-11, multiscan and single mode.

### Changed — viewers and messages for the first release, circle through the points (2026-12-22)

- `21df28d`: a published PS Lorentzian fit is no longer logged. A rejected one is, in one short line with the reason,
  repeated only when the fit is lost again.
- `d23c23d`: Raw Data View on autoscale; the −0.3 dB band, its threshold line and D are gone (legacy method).
- `bd76ed9`: the header of the Impedance Data View is f_res, Γ and D; a note only when they need one.
- `700b95d`: the table of the live fit window goes from ten to seven columns; reason and counts in the tooltip of "source".
- `779837e`: in a PS Lorentzian run the admittance circle is the phase-shifted Lorentzian on G and B together, with f_res and Γ
  of the fit, over ±3Γ; before, its height was read off one point. rms distance of the points, % of the radius, on
  the 45 sweeps of 2026-09-11: air 18–28 → 2–8, liquids 11–29 → 6–22. Black on light, white on dark. Display only: f_res, Γ, D and the
  datalogs are unchanged. The R1 shown with the circle rises 5–19 % in air.
- 129 tests OK. Tried on the instrument by Marco.

### Docs — two sessions in one worktree: commit by name (2026-12-22)

`602bb4b` (`main`: `5384ae4`), `CLAUDE.md`: a session commits only its own files, by name, after reading what is already staged; one session at
a time edits `HANDOFF.md` and this file. Reason: `49166d8`. A separate branch and worktree for the paper (`931162a`) was
set up and dropped the same day, with no work on it: Marco found it more than the case needs.

### Changed — multiscan plots around f/n, PS Lorentzian no longer "experimental" (2026-12-22)

- `a7ec749`: in multiscan the amplitude, conductance and susceptance plots draw each overtone around its measured
  resonance divided by n (15 MHz around 5 MHz), instead of the offset from the calibration peak. The sweep is moved, not
  scaled: widths read as measured, a shift Δf moves the curve by Δf/n. Axis label "Frequency, overtones at f/n". Single mode, N-SCALE,
  computations and datalogs unchanged: two recorded runs replayed in the old and new window differ in those 15 curves
  only. Tried on the instrument and kept by Marco; 120 tests OK.
- `49166d8`: the System Log and the Impedance Data View no longer call the default method "EXPERIMENTAL"; README, ALGORITHM §7.1
  and the architecture figure follow. ⚠️ The commit is titled after the SI figures of the paper: the files were staged when another session
  committed.

### Research — paper: SI figures on the same palette (2026-12-22)

`49166d8`: the twelve SI figures take the colours of the main text, defined in one module (`research/paper/analysis/palette.py`).
⚠️ Fig. S7 did not show the second instrument until now: open markers with a white edge and no fill. The values were already
in the SI tables. `82595eb`: captions of S2, S7, S11 and S12, PDFs. Full run: 103 result files identical; main 15 pp. (unchanged), SI 46 pp.
Open, cosmetic: "Γ_hh" printed with the underscore in five places of the SI, small legends in S9 and S12.

### Research — paper: figures redrawn, linked cross-references (2026-12-22)

`1eaa11f`: after Marco's reading of the PDF, approved by him on previews. Fig. 1 redrawn at its printed size; one palette for the
main text (frequency blue and dissipation brown of the software) and one text size; Fig. 5 joined across the media; the ring, the
asterisks and the ±2 K bands of `1b9ad4a` removed. `ef641cb`: figures, equations, tables and sections are links in both PDFs
(`md2tex.py`); main text and SI do not link to each other, being separate files. `96cafb2`: captions, the sweep on the fold
threshold discussed only in SI S3. `163ad45`: acknowledgment to Qifeng Wang reworded. Full run: 102 result files identical, only the
descriptions of three figures differ; main 15 pp., SI 47 pp.

### Research — paper: authors, bibliography, literature tables, Figs. 5–7, prior art (2026-12-22)

`4effa5a`: authors Marco Mauro and Raffaele Battaglia (Novaetech S.r.l.), equal contribution, no external funding,
acknowledgment to Qifeng Wang (Northwestern University), conflict-of-interest statement, licences. Table 1 has a source in
every cell and "not reported" where the source is silent; the literature table is in the SI as Table S1, the old S1–S13 are
S2–S14. `551dcc2`: every bibliographic record compared with Crossref, DataCite or its source (wrong until now: author and
title of the 1916 dextrose density, title of Bredée 1940, revision of the AD8302 data sheet, some author lists); reading notes
no longer printed. ⚠️ The sentence "no gain/phase detector inverted on a resonator" was wrong: Khmelev 2018 (AD9851 and
AD8302, ultrasonic transducers), Huang 2020, Nguyen 2017. The claim is now limited to the quartz crystal microbalance.
`1b9ad4a`: replica scatter, ±2 K reference bands and the sweep on the fold threshold in Figs. 5–7. `17b5f3b`: `reproduce.py --pdf`
no longer stops on a UTF-8 character cut by pdflatex. Full run: 103 result files identical; main 16 pp., SI 46 pp.

### Docs — licences (2026-12-22)

`1a8f458` (on `main` as `2e6af3f`), `884bc9f`. Marco's decision: code and firmware GPL-3.0 (or later, as the existing headers and
`software/docs/LICENSE.txt` already say), data and texts CC BY 4.0, schematic CC BY-SA 4.0. `LICENSE` is the verbatim
GPL text; `LICENSING.md` maps content to licence and lists the third-party files that keep their own (three firmware
libraries, data sheets, the Johannsmann 2021 excerpt). README and `docs/schematic/README.md` point there.

### Research — paper: real sweep step, bill of materials; as-built schematic (2026-12-22)

`b003026`: §2.1 says "nominal step of 1 Hz" and SI S7 gives the DDS rounding of firmware up to `0.1.5d` and its effect on
the 120 sweeps (`analysis/run_frequency_grid.py`; same raw-sample correction as `dds_step_staircase.py`, here with the
offline chain): PS Lorentzian ≤ 0.84 Hz on f_res and ≤ 1.64 Hz on Γ, maximum of G ≤ 3 Hz, no fold decision changed; on the
shifts ≤ 0.5 and ≤ 0.8 Hz. The rounding is visible in the raw liquid sweeps at n = 7 and 9 as a ripple of 3.725 Hz period on
both instruments, nothing at the step of a 180 MHz clock: the DDS clock of the 2024 board (DS-3) was 125 MHz too.
`a339484`: SI Table S13, 85 components of the as-built netlist plus the Teensy 4.0, at public prices for one piece
(`research/paper/data/bom/openqcm_next_bom.csv`, read by `make_si.py`, which stops if list and netlist differ). Completed the
same day with Marco's data (`28ce101`, `4fd5b95`): X1 is KC5032A125.000C10E00 (out of production, priced with an equivalent), IC3 is a TE IM03 5 V DPDT
relay and not the schematic's IMC03TS, MTD415T 62.99 EUR; total 234.49 USD. Open: relay suffix (GR or TS). Pipeline rerun: 103 result files unchanged (main 15 pp., SI 39 pp.).
`be4fd78`: as-built KiCad project, PDF and netlists in `docs/schematic/` (Rev. 3.0 with X1 at 125 MHz), re-checked with
`kicad-cli`. `2aebba9` (on `main` as `6042a17`), `bb0f62e`: the AD9851 is supplied at 5 V, limit 180 MHz, not at 3.3 V.

### Fixed — firmware 0.1.5e: the DDS follows the commanded frequency (2026-12-22)

`69e944f`. Up to `0.1.5d` (and the `-TEST` variants, and the 2022 `0.1.5`) `SetFreq()` kept the AD9851 tuning word in
a 32-bit `float`, 24 significant bits for a word that needs up to 31. The output sat on a grid of 0.47 / 0.93 / 1.86 /
3.73 / 3.73 Hz on n = 1 / 3 / 5 / 7 / 9: the sweep commanded at 1 Hz was a staircase from the 5th overtone up, 9 665
distinct frequencies of 18 001 at n = 5 and about 4 830 at n = 7 and 9, up to 1.86 Hz from the command. The word is now
computed in 64-bit integers and rounded to the nearest: 0.015 Hz at most. Nothing else changes in the firmware.

- **Host** (`3ebbd30`): `Constants.FW_VERSION` is `0.1.5e`; `firmware_update/` ships the two `0.1.5e` images in place of
  `0.1.5d`. ⚠️ A board on `0.1.5d` is now offered the update; `main` still expects `0.1.5d` until the change is carried.
- **Existing data** (`7e00ec4`, `dds_step_staircase.py`): every dataset acquired so far carries the staircase. On the 45
  sweeps of 2026-09-11 the full correction moves the maximum of G by ≤ 1 Hz and the PS Lorentzian by ≤ 0.16 Hz on
  f_res and ≤ 0.61 Hz on Γ (n = 9); no fold decision and no fallback changes. `real_axis()` rebuilds the real axis.
- **Docs** (`37e4ac8`): HANDOFF §3 "Firmware 0.1.5e", README, ALGORITHM, SESSION_PROMPT, CLAUDE, the data format, the
  campaign pages, the paper notes. The manuscript is not touched; its sentences to correct are in
  `research/paper/notes/running_list.md`.

Verified without a board: the sketch's own `SetFreq()`, run on the host at every integer frequency below 62.5 MHz, sends
the nearest word every time (`0.1.5d`: 3 %); no floating-point instruction left in the compiled function; the toolchain
rebuilds the committed `0.1.5d` images byte for byte; 117 tests OK. **Not run on a board yet.** Not fixed here: the
adaptive-sweep firmware `0.1.5d-SEG` / `-SEG-TEST` on its own branch.

### Research — manuscript v0.5 after the independent review (2026-12-21)

`dc75e9b`: forward model, the magnitude slope error acts on |K·H|. `8b15843`: the analyses the review asked for
(`run_sensitivity.py`, `run_detector_levels.py`, `run_bias_checks.py`, `run_kg_uncertainty.py`; summary
`research/paper/notes/review_analyses_v0.5.md`): the frequency gain of the fit over the conductance maximum holds in
all 13 analysis scenarios (8/8 water pairs, mean |ε_f| 7.5–8.0 % vs 26–27 %), the bandwidth is comparable (P better on
3–6/8); the detector sees |K·H| = −20…+16 dB, inside its range; the bias-law deviation at Γ = 1600 Hz is the
estimator's baseline; the glucose KG-3 deficit is 10–44 standard uncertainties from zero. `adc58e6`: stale equation
numbers and comments, breakable code paths in LaTeX. `1ab55d5`: manuscript and SI v0.5 (path A: title "…tested in
Newtonian liquids", abstract word-level, KG as a consistency check, every fact-checked correction;
`manuscript/CHANGELOG_v0.5.md` maps changes to review IDs, `notes/number_check_v0.5.md` traces the numbers).
`59f7c52`: results, figures, SI and PDFs regenerated by `reproduce.py --pdf` (main 16 pp., SI 38 pp., no overfull
lines). `782a189`: main text simplified on Marco's request (details to the SI; body ≈3140 words, 15 pp.). Open: SI S1 table inline, Table 1 sources, authors/back matter, licence and
release tag, S12 bill of materials, figure items of R9.3, experiments E1–E5.

### Research — paper pipeline reproducible from an empty results/ (review R1, 2026-12-21)

`47d0aba`: the independent review `research/paper/REVISION_PLAN_v0.4.md` is versioned. `d5e79c1`: the glucose ratios to
water are written by `run_v2.py` (both variants) instead of the figure script that ran after their consumer;
`make_figures.py` no longer loads v0.1 results on import; `run_glucose.py` skips the DS-3 production-datalog section
when the gitignored full datalog is absent (no manuscript number uses it) and no longer raises on NaN in numpy 1.21;
`reproduce.py` runs the nine steps (optionally LaTeX) and writes a manifest with versions and input SHA-256;
`compare_results.py` compares two results trees. Measured: clean run 82 s, two clean runs identical, DS-2 equal to
the archive to 1.4e-4 Hz, two DS-3 air n = 3 sweeps move by one bin (A) / 0.05 Hz (P), four SI entries change at the
last digit. Archived results kept as the v0.4 reference until the v0.5 regeneration.

### Fixed — full-grid PSL fit in the tests; v0.4 independent review checked (2026-12-21)

`d3e2747`: `fit_phase_shifted_lorentzian(max_points=None)` fits `Constants.PSL_MAX_POINTS` (300) points, as the
code always did; the docstring said "None = all" and the tests used None for the full grid, so the DS-2 regression
bounded the 300-point fit against the full-grid research values and the decimation test compared the 300-point fit
with itself. The full grid is `max_points=0`; the regression now holds it to 1e-3 Hz (measured 3.7e-6 / 8.1e-6 Hz on
f / Γ), the decimation test bounds full vs 300 at 0.2 % of Γ (measured 3.4 Hz on a 2.1 kHz synthetic with 0.2 % white
noise). Production unchanged. Measured full vs 300 on the 120 research sweeps: < 0.6 Hz.
`research/paper/REVISION_PLAN_v0.4.md` (untracked independent review, proposes a major revision) was fact-checked
claim by claim: nearly everything reproduces; two slips (R6 Γ minimum at n = 7, not 9; R3 "by construction" not in
the text); three findings it missed (this test bug, line 99 temperature claim, Data Availability calibration
folders). Marco's decision: path A (retrospective scope, KG as a consistency check that the data pass with very
good agreement), title "…dissipation tested in Newtonian liquids", abstract with word-level edits only. Order: this
fix, then pipeline reproducibility (R1), sensitivity and covariance analyses (R2, R4, R5, R7), then the text.

### Research — manuscript v0.4: no em dash, SI review copy, software pointer (2026-12-21)

`32eec1c`: no em dash in `manuscript.md` and the SI (SI empty cells read "n/a"). `6d12012`: `md2tex.py` also writes
`arxiv/si_review.tex`, the line-numbered SI (`si_review.pdf`, 36 pp.). `d2082f3`: Methods 2.5 and the Data
Availability Statement name the instrument software (`processors/impedanceChain.py`, `core/lorentzian.py`) as the
implementation; SI S5 documents the agreement of the offline analysis with it (≤1e-5 Hz on 45 DS-2 sweeps) and four
differences (300-point fit thinning, fold latch, DS-3 conversion, research-only M and statistics). Open: SI S12 bill
of materials, back-matter placeholders.

### Removed — MERGE F/D (2026-12-21)

`46e7859`. Marco tried the combined frequency/dissipation view and decided against it, so it is
removed. The commit reverts `908a81a`, `0e27bc6`, `860d84d` and `8b5d23c` together. The UI
files are again identical to the state before `908a81a`. The multiscan display defaults
(`d17aa9b`) and the tick-label fix (`191f416`) stay. The MERGE F/D entries below are history.
117 tests OK.

### Fixed — MERGE F/D: zoom and pan move both axes; one X authority (2026-12-21)

Marco reported two problems in the merged view: the mouse moved the frequency curves only, and the X
scale did not update correctly.

- **Zoom and pan** (`860d84d`). `_merge_follow_y` applies every manual change of the frequency Y range
  to the dissipation axis as the same affine change. A wheel zoom keeps the point under the mouse fixed
  on both axes, and a pan moves both by the same fraction of the plot. Automatic framing is not
  followed. Bench, scripted: a zoom of 0.5 halved the span of the dissipation axis (0.190 → 0.095), and
  a +20 % pan moved it by +20 % of its span.
- **X scale** (`8b5d23c`). The dissipation ViewBox and the hidden dissipation plot both drove the X
  axis. The hidden plot's range was about 2 s off because its geometry differs. Linked ViewBoxes push
  their range to each other, and each push turns the receiver's X autorange off. After AUTO the
  frequency X autorange stayed OFF, and the axis moved only because the dissipation ViewBox pushed it.
  Now the dissipation ViewBox autoranges Y only, and the hidden plot is unlinked while the view is
  merged. Same run after the fix: the frequency X autorange stays on after AUTO.
- The "3 s past the data" seen on the X axis is pyqtgraph's normal autorange padding, 4.4 % of the span
  before and after the fix. It is not a defect.

124 tests OK.

### Changed — MERGE F/D legend: one row per overtone (2026-12-21)

`0e27bc6`. Marco chose layout B from four mock-ups taken on the bench. With MERGE F/D on, each row of
the frequency legend shows the frequency line beside its dissipation line, on a semi-opaque
background (`PairedSample`). The separate `Γ <n>` entries are gone, so the legend drops from 10
rows to 5.

The sample is 40 px wide. The legend grid sizes a column from the sample's size hint, so a wider
`boundingRect` alone drew over the label. `_sync_merged_legend` rebuilds the legend in overtone order
only when it differs from what it should hold, because `_update_legend`, START and Clear add and
remove entries by name. 120 tests OK.

### Carried from `main` — frequency-axis ticks below 1 Hz (2026-12-21)

`191f416`, which is `main`'s `29aa8b3`. `NonScientificAxis` truncated every tick label to an integer.
After the automatic SET REF (`d17aa9b`) the shifts are below 1 Hz, so every tick read "0". Labels are
now fixed-point, with decimals that follow the tick spacing. Bench screenshot: −0.1…−0.5 Hz. 119
tests OK.

### Added — MERGE F/D: dissipation on the frequency panel's right axis, a trial (2026-12-21)

`908a81a`, Marco's request. This is a first trial and is off by default (`Constants.plot_merge_freq_diss`).

- **Button.** MERGE F/D is a checkable button in Plot Controls, styled like N-SCALE.
- **Plot.** A second ViewBox behind the frequency panel holds a copy of every visible dissipation
  curve. The right axis reads it. `_sync_merged_diss` copies the data and the pen after each redraw,
  so the reference, N-SCALE and the D/Γ choice are already applied.
- **Legend.** The frequency legend lists the copies as `Γ <n>` or `D <n>`.
- **Layout.** The dissipation canvas is hidden; its readout card and the D/Γ selector stay.
- **Mouse.** Zoom, pan, the right-click menu and the Δ cursors act on the frequency axis only.
  AUTO also rescales the right axis.

Display only. Bench test on board 193300101: multiscan for 200 s with the view merged. All five
copies were visible, with the same data as the dissipation panel. New `tests/test_merge_fd.py`;
116 tests OK.

### Changed — multiscan display defaults: N-SCALE, Γ panel, automatic SET REF (2026-12-21)

`d17aa9b`, Marco's request. Display only: buffers and datalog are unchanged.

- **Γ at launch.** The dissipation panel shows the bandwidth Γ in Hz when the program starts. The
  `diss_panel_default` constant sets this.
- **N-SCALE on.** START in multiscan turns N-SCALE on. The `multiscan_auto_nscale` constant sets
  this.
- **Automatic SET REF.** After the warm-up, each overtone takes its first finite F and D as its
  reference. The `multiscan_auto_reference` constant sets this, and the code is
  `MainWindow._auto_reference_step`.
  - A NaN is never stored. An overtone discarded by Peak Detection, or with no measurable band on its
    first sweep, waits for a valid sweep.
  - Pressing SET/UNSET REF meanwhile cancels what is still pending.
  - The System Log gets one "Reference set automatically on <n> at sweep k" line per overtone.
- **Axis label.** The per-tick reset of the frequency-axis label now keeps N-SCALE's "/ n".

Bench test on board 193300101 (`autoref_hw.py`, audit harness): Peak Detection, then multiscan for
150 s. All five overtones were referenced at sweep 9, the first after the warm-up of 8. The
datalog holds absolute values. New `tests/test_auto_reference.py` (4 tests); 114 tests OK.

### Research — manuscript v0.4: prose tightened to ≈3500 words (2026-12-21)

Step B of the v0.4 revision, one section at a time after Marco's ok: Results `8e75ea4`, Materials and Methods
`df1b366` (acquisition details moved to the SI introduction; KG-1/2/3 kept as a list), Discussion `142bed5`,
Introduction `64ea648` (contributions as a list), Conclusions (no equivalence claim with an impedance analyser), abstract (186 words) and Table 1 reduced to three columns —
complex admittance, quantitative multi-overtone KG test in liquid — `20e8490` (full table in SI S1; `md2tex.py`
wraps tables from three columns up). Body ≈3490 words; `main.pdf` 15 pp.

### Research — manuscript v0.4: MDPI structure and new figures (2026-12-21)

`8279752`: new Figs. 4 (displacement of the conductance maximum in units of Γ against tan(φ/2), residual panel),
6 (error against Kanazawa–Gordon of the estimators A and P in water, KG-1 ratio below), 7 (KG-1 per instrument and
KG-3 parity plot of isopropanol and glucose against the tabulated √ρη) and 8 (rotation angle against frequency) in
`make_figures_v2.py` / `make_figures_v2b.py`; the old Figs. 7–9 retired. `3035e3e`: `manuscript.md` v0.4 in the MDPI
order (Introduction, Materials and Methods, Results, Discussion, Conclusions, back matter), Table 1 in five
columns, inversion constants, smoothing, conditioning and the glucose detail moved to SI S3, S6, S9; corrections:
amplitude A in Eq. (4), −7…−8° at 5 MHz in air only, φ stability 0.23°, absolute level −4…+9 %. Body ≈4000
words (target ≈3500 in the next step). v0.3 in `manuscript/archive/`; zip backup of v0.3 in
`~/Documents/openqcm-paper-backup_v0.3_2aa144d_2026-12-21.zip`. PDFs: `main.pdf` 15 pp., `si.pdf` 36 pp.

### Research — manuscript v0.3 and SI aligned (2026-12-18)

`f67d6dc`: `research/paper/manuscript/manuscript.md` rewritten for Sensors (MDPI, Communication) around
four results — admittance reconstruction from the AD8302 outputs, the phase-shifted Lorentzian for f and Γ,
Kanazawa–Gordon in water and isopropanol, glucose as a KG-3 test against the CRC density and viscosity
(`analysis/run_glucose_kg3.py`, `results/v2/asis/glucose_kg3_crc.csv`). Only the openQCM NEXT cited; Table 2
moved to the SI. Nine figures (`figures_v2/fig01`…`fig09`, file numbers = figure numbers); the SI renumbered
to the main text, S-prefixed in `si.tex`, with Table S12 (glucose reference) and the fundamental (S5). Open:
S12 bill of materials (placeholder), Bredée 1940 / NBS 1916 entries to verify against the originals. v0.2 text
in `manuscript/archive/manuscript_v0.2_2026-10-16.md`. PDFs: `main.pdf` 18 pp., `si.pdf` 35 pp.

### Changed — the `_amplitude` comparison datalog writes `main`'s D in ppm (2026-12-18)

`9e667f8`: it holds `main`'s pair of the same sweep, and `main` publishes D = band / F in ppm since
today (`main`'s `e8bdf93`); the file still wrote band/1e6, `main`'s old unit. Bench, real Worker,
multiscan 110 s: `_amplitude` D = 9.6 / 3.04 / 2.34 / 1.94 / 1.84 ppm for F1..F9, the numbers `main`
logged an hour earlier on the same crystal. `_amplitude` files before and after are in different
units; Datalog View tells them apart by magnitude (comment `b60da2b`, shared).

### Added — `resonance.dissipation_ppm`, shared with `main` (2026-12-18)

`1e1e83a`: D = amplitude band at `THRESHOLD_DB` / peak frequency × 1e6, the number of this branch's
`legacy` method. `main` now publishes it (`main`'s `e8bdf93`). The Raw Data View shows it (it printed
band/1e6 under the name D); Datalog View's unit note updated. `tests/test_dissipation_ppm.py`.

### Fixed — serial timeouts in seconds; the write timeout is applied at last (2026-12-18)

`06ca74a`. `serial_timeout_ms` / `serial_writetimeout_ms` = 4.0 went to pyserial, which takes seconds.
Measured on the board (`serial_timeout_probe.py`, audit harness): the read timeout never engaged --
every read is `read(inWaiting())`; with 4 s, 4 ms and 0 the max read was 0.16 ms, 0 short reads, same
bytes per sweep. The write timeout was **never applied**: the code set `writetimeout`, which is not a
pyserial attribute, so `write_timeout` stayed `None` (block forever). Now `serial_read_timeout_s = 0`
(non-blocking, what the code relies on) and `serial_write_timeout_s = 0.5` (longest write measured
0.25 ms) through `write_timeout`, in the three processes and the GUI handle; Calibration's 0.1 s
override removed. Bench, real Worker, multiscan 160 s before/after: 10 rows each, 8.0 s cycle, no error. An independent review confirmed
the dead-code removals above; its cosmetic findings are fixed in `69f1926, 92e0037`.

### Fixed / Removed — open points of the comment cleanup (2026-12-18)

Problems the cleanup brought to light, handled one at a time on Marco's instruction:

- **Fixed — `Worker.stop()` drains the TEC-current queue** (`29e5998`): it was the only queue left
  out, so the last current samples were lost. `tests/test_worker_stop.py`.
- **Fixed — one drain order** (`459ac37`): `_update_plot` consumed the temperature queue (which
  writes the multiscan datalog row) before F and D, the opposite of `stop()`. Both now call
  `Worker.consume_all()`, the only place the order is written. The per-cycle row was protected by
  its own F/D fields; the averaging path was not.
- **Removed — functions with no caller** (`3bdb732, c8baab4, 42e9b3b`): `FileStorage.CSV_sweeps_save`,
  `plot_sweep_spline.foo`, `ElidedLabel.fullText`, `Worker.get_value2_buffer` and, on this branch, `ImpedanceChain._phase_offset_deg` with its three
  `PHASE_OFFSET_*` bounds (superseded estimator kept "for reference"; `fit_admittance.py` keeps a
  copy, ALGORITHM.md §4.4 the reasons).
- **Removed — the Multiscan datalog sampling-time option** (`be99077`): the selector was hidden and
  fixed at "Default", so the time-averaged branch could not run; it was also defective
  (sampling_time/7 buffer slots, NaN-padded averages, TypeError without a sampling time). One row per
  cycle is now the only path.
- **Fixed — Peak Detection status message** (`deca3e9`): Calibration posted
  `[flag, flag2, flag2, k, None, None]`; the counter sat one slot late (the GUI compensated) and the
  `None` TEC state read as "active", flipping the TEC toggle during every Peak Detection. Common
  layout now; the worker keeps the last TEC state on `None`. `tests/test_status_message.py`.
- **Measured, not changed — serial timeouts**: `serial_timeout_ms` / `serial_writetimeout_ms` = 4.0
  are SECONDS to pyserial. On the board (`serial_timeout_probe.py` in the audit harness, 15 sweeps of
  2001 points per setting) neither timeout engages: every read is `read(inWaiting())`, max read
  0.16 ms, max write 0.25 ms, 0 short reads, same bytes/lines per sweep with 4 s, 4 ms or a
  non-blocking read. Proposal pending Marco's decision.

### Changed — source comments: dead code removed, design documented (2026-12-18)

Marco asked for a general cleanup of the old commented-out code and for comments another AI can
read to understand the design. Done file by file, one commit per file (or group): `mainWindow.py`
`b08a32c`, `constants.py` `013fff1`, `Multiscan.py` `75e29ac`, `worker.py` `5809440`, shared modules
`e152931` (byte-identical on `main`, cherry-picked there), `Serial.py` `68f7ac6`, `impedanceChain.py`
`90e4924`, Parser / lorentzian / fit window / UI builder / theme `bf34853`, last UI-builder tags `42badc0`.
`main` got the same cleanup (`9f001a7`..`b3ff98e`).

- **Removed**: Spyder `# ====` blocks of old code, code parked in `''' '''` strings, single commented
  statements, commented-out alternative values of constants, `VER 0.1.x` / `Phase n` / `R1` / `B1`
  history tags (the explanation after the tag is kept), empty `TODO`s and banner lines.
  `mainWindow.py` 6625 → 4958 lines, `Multiscan.py` 2029 → 1510, `constants.py` 1108 → 812.
- **Added**: a module docstring on every touched module (role, process it runs in, who calls it,
  queues/files), class docstrings, a docstring on every undocumented method, section headers.
  Comments that recorded a measurement, a date, a ⚠️ or a branch divergence are kept.
- **Corrected** stale comments (helpers that no longer exist, wrong queue numbers in Parser, the
  Calibration `points_overtone` span is 50 kHz, `_t3_store` is used, the phase fold/offset live in
  `ImpedanceChain`).
- **Observable**: comments and stand-alone strings only. For every file the AST, with comments and
  stand-alone strings stripped, is identical before and after (`ast.dump` comparison); 104 tests OK.
  CRLF kept in `Calibration.py` and `fileStorage.py`.

### Fixed — the overtone buttons in single mode no longer put empty entries in the F/D legend (2026-12-17)

The bug was reported by Marco from the terminal during single-mode runs. In single mode the overtone buttons reach
`_update_legend` through `_update_scan_selector`, and that call added the multiscan lines to the frequency and
dissipation legends. Before any multiscan run in the session those lines are `None`, and pyqtgraph's
`ItemSample.paint` then printed `'NoneType' object has no attribute 'opts'` on every repaint. After a multiscan
run the legend pointed at stale multiscan lines instead.

`_update_legend` now acts in multiscan only, since the single-mode legend is set by START and Clear. It also
skips lines that do not exist yet. The display only was affected, not the measurement or the datalog.

Reproduced headless on both branches: single mode, fundamental button pressed, legend `[('1st', no line)]`. After
the fix the legend is empty. New `tests/test_legend.py` (2 tests) fails on the old code. Tests: 104 OK on the
branch, 32 OK on `main`.

Commit `f343c21`, on `main` as `e4602d3`.

### Added — the measurement method and the impedance panel in single mode (GUI) (2026-12-17)

The Measurement method drop-down is now enabled in single mode as well. The System Log line names the single-mode
datalog. At START in single mode the impedance panel (G, B and the admittance locus) is rebuilt, then refreshed on
every tick from the G/B the process now ships for the overtone being measured. `_update_impedance_panel` takes
`only=` for this: the multiscan overtone selector is hidden in single mode and does not decide what is drawn.
Impedance Fit and Impedance Data View read the same buffers, so they show that overtone.

Checked with the window built headless: the drop-down is enabled in single mode and in multiscan, disabled in Peak
Detection, and locked during a run. A new test feeds the panel with the selector all off and `only=1`: overtone 1
is drawn, overtone 0 is not, in all three methods. 102 tests OK. Not yet run on the bench.

Commit `b672e86`.

### Added — single mode measures with the run's method (2026-12-17)

`SerialProcess` now inherits the impedance chain (`7f154f4`). On the raw ADC counts of each sweep it:
- computes G and B and ships the G/B message in the slot of its overtone;
- publishes the pair of the run's method (PS Lorentzian, maximum of G or legacy), with D = 2Γ/f_res in ppm as in
  multiscan. Until now single mode logged the amplitude peak and band/1e6 (`main`'s unit).

That pair now travels as field 2 of `add3`/`add4` to a comparison file. The tracking follows the published F,
finite values only. With the sweep dump enabled, `g<n>.txt` is written too.

| Method | Datalog (Marco) | Comparison file |
|---|---|---|
| PS Lorentzian (default) | `<ts>_F<n>.csv` | `<ts>_F<n>_amplitude.csv` |
| Max / half width of G | `<ts>_F<n>_max.csv` | `<ts>_F<n>_max_amplitude.csv` |
| Legacy | `<ts>_F<n>_legacy.csv` | none |

⚠️ `<ts>_F<n>.csv` changes meaning. Before this commit it held the amplitude peak and band/1e6; now it holds the
PS Lorentzian F and D in ppm. The Datalog View still reads both, since it tells the units apart by the size of D.

Replay of the 2026-09-11 dumps, single mode, 26 sweeps:
- **legacy:** F identical to the previous code, and the amplitude D identical to the D it logged. The legacy
  D equals band/F·1e6 within 2.3e-6.
- **lorentzian:** published by the fit.
- **Cost:** +150 ms of CPU per sweep.

The GUI drop-down is still disabled in single mode until the next commit. 101 tests OK.

Commit `fe365e5`.

### Changed — the impedance chain moves to `processors/impedanceChain.py` (2026-12-17)

First step of giving single mode the three measurement methods (Marco). The analysis of one sweep moves out of
`MultiscanProcess.elaborate_multi` into an `ImpedanceChain` mixin that `MultiscanProcess` inherits, unchanged:
- SG + spline of V_MAG and V_PHS;
- the phase fold and its offset;
- the exact inversion to G and B, with the maximum and half-height width of G;
- the measurement method and the G/B message.

Single mode will use the same class instead of a copy. `elaborate_multi` now calls `_impedance_inputs()` and
`impedance_sweep()`.

Replay of the 2026-09-11 dumps, 11 cycles: `argmax` and `legacy` identical (685 messages); `lorentzian` identical
except the fit's cost in ms, which is timing. 100 tests OK.

Commit `7f154f4`.

### Added — measurement-method drop-down: PS Lorentzian (default), maximum of G, legacy (2026-12-17)

The "Experimental: PS Lorentzian" checkbox of the Measurement Setup becomes a **Measurement method** drop-down
(Marco), multiscan only, chosen before START and locked during the run. The three methods, in Marco's order:

| Method | F and D | Datalog |
|---|---|---|
| PS Lorentzian fit (`lorentzian`, **default**) | phase-shifted Lorentzian on G, maximum of G as fallback | `_multi_lorentzian.csv` + `_amplitude` |
| Max / half width of G (`argmax`) | maximum of G, two-sided half-height width (the former standard) | `_multi.csv` + `_amplitude` |
| Legacy (amplitude) (`legacy`) | `main`'s amplitude maximum and −0.3 dB band, **D = band / F in ppm** | `_multi_legacy.csv` |

- **Legacy D (Marco's choice "b").** It is in ppm like the other two, so the panels, the D/Γ selector and SET REF
  work unchanged. It is not `main`'s number (band in Hz / 1e6) and not a half-height width: a legacy D compares
  only with another legacy D. No `_amplitude` file beside it: its F would be the datalog's.
- **Measurement chain.** The chosen pair feeds F/D, the datalog and the tracking window. G, B and the
  impedance views keep the maximum of G in every mode. The G/B message carries the mode, and Impedance Fit
  and Impedance Data View say when a legacy run logged from the amplitude (`admittanceCircle.no_fit_mode`).
- `Constants.IMPEDANCE_ESTIMATOR` is now `"lorentzian"`.

Verified:
- **Replay of the 2026-09-11 dumps, 11 cycles.** `argmax` is identical to the previous tree (685 messages).
  `lorentzian` is identical except the fit's cost in ms (field 19 and two log lines), which is timing.
  `legacy` publishes F equal to the `_amplitude` F in 20 of 20 cycles, and D equal to band / F within 9e-6
  (mean of ratios versus ratio of means).
- **Headless main window.** The drop-down lists the three in order with PS Lorentzian current. It is enabled
  only in multiscan and locked by `_enable_ui(False)`.
- **Tests.** Updated the setup-card, default and datalog-name tests; 100 OK. Not yet run on the bench.

Commit `2554f82`.

### Removed — Tools → Conductance Data (2026-12-17)

The matplotlib/tkinter conductance viewer (`sweep_data/plot_conductance.py`) was the first view of the impedance
curves; Raw Data View, Impedance Data View and Impedance Fit (live) replace it (Marco). Removed: the menu action, the
`_conductance_data_plot` handler, the script (1286 lines) and `Constants.plot_color_multi_g`, which only that script
read. `sweep_data/fit_admittance.py` and the older "Raw Data (from sweep files)" viewer stay, so matplotlib stays in
the requirements: both load it on use only. Tools menu checked headless (the entry is gone, nothing under
`sweep_data/`, matplotlib or tkinter is loaded at start-up); 100 tests OK. Branch only: `main` never had this view.

Commit `d9edc19`.

### Fixed — only a finite value moves the tracking window or reaches the tracking file (2026-12-17)

- **`elaborate_multi`.** An overtone whose averaged frequency is NaN (two or more warm-up sweeps missed) raised
  `ValueError` in `int(NaN)`. That happened after its F and D were sent and before the datalog clock, so the cycle's row
  was lost. A non-finite value now keeps the previous window.
- **`set_frequencies_RT`.** It is called before the first `elaborate_multi` with `None`, which numpy wrote as `nan` into
  `PeakFrequenciesRT.txt`. `None` and NaN now leave the file alone.

Replay of the 2026-09-11 dumps: 685 messages identical before and after. With sweeps 1, 6 and 11 cut, the output is
identical too: the averaging did not produce the NaN on these data, so the `int()` path is covered by reading, not by a
trigger. 2 new tests in `tests/test_tracking_file.py`, 100 OK.

**Still open, a decision for Marco:** with no resonance in the window (no crystal, a dry or broken sensor), the maximum
of G falls on the window edge. F is then published at the edge with no error flag, and the tracker can move the window
about 12 kHz per cycle, away from the calibration peak. Freezing the window at an edge peak stops that runaway, but it
also stops the window recapturing a resonance that drifts out of it fast. Clamping to a distance from the calibration
peak needs a limit that a large but genuine shift must not hit.

Commit `e576483`, on `main` as `8fe3714`.

### Fixed — a sweep of the wrong length is rejected, not parsed over the previous one (2026-12-17)

A complete sweep is `samples` data lines plus the temperature line. Anything shorter was parsed anyway. In multiscan the
arrays are reset once per cycle, not per overtone, so the tail kept the previous overtone's samples and the published
D came out low with no flag. In single mode the tail was zeros. A sweep exactly one line over matched neither branch,
and the previous sweep was reprocessed. `Multiscan` and `Serial` now raise `ValueError("sweep of N lines, expected M")`
for any length but `samples + 1`. The existing `except` resets the arrays, flags the sweep and reports it, and the
single-mode `except` now says which exception.

Replay of the 2026-09-11 dumps:
- Normal sweeps: multiscan 685 and single 121 messages, **identical** before and after.
- Sweep 46 (cycle 9, 3rd overtone) cut to 12 000 lines: before, that overtone's published D dropped 164.1 → 135.6
  (−17 %) in silence. After, the System Log reads `Serial read failed (overtone 1): ValueError: sweep of 12000 lines,
  expected 18001` and D stays at 164.3.

Harness: `~/Documents/openqcm-next-audit-harness/replay_trunc.py` (`TRUNC_SWEEP=<n>`). Commit `d2a967a`, on `main` as
`e818c9b`.

### Fixed — single mode writes no datalog row before the first valid temperature (2026-12-17)

`Worker.store_data` wrote a row on every temperature message, the warm-up included. Those messages carry NaN, and
`_timestart` stays 0 until the first valid temperature, so every single-mode datalog began with rows of `nan` whose
Relative_time was the Unix epoch (1.79e9 s). The Datalog View read such a file as a run of −20740 days. Rows now start
with the first valid temperature, at a relative time of 0. One new test in `tests/test_datalog_rows.py`, which fails on
the previous `worker.py` with exactly those epoch-stamped rows. 98 OK. Files already written keep their warm-up rows.
Commit `eef28be`, on `main` as `05b12ab`.

### Fixed — the multiscan warm-up is an explicit gate, not an AttributeError swallowed for years (2026-12-17)

`_temperature_mean` did not exist until the first cycle after the warm-up. Every `elaborate_multi` call of the warm-up
therefore raised `AttributeError` at the clock message, and `run()`'s bare `except` swallowed it, printing only after
the warm-up. That accident is what held the datalog clock back. It also skipped `elaborate_ampli_phase_multi`, so
there were no amplitude/phase curves during the warm-up, and it would have hidden any real exception of that phase.

- `_temperature_mean` starts as NaN.
- `elaborate_multi` returns before the clock while `k < environment`, so the clock behaves as before, by intent now.
- The general `except` reports the exception type and text, in the warm-up too.

Replay of the 45 dumps of 2026-09-11, 11 cycles: 605 → 685 messages. The output is identical apart from
`add_A_multi`/`add_P_multi`, now 60 each instead of 20 (8 warm-up cycles × 5 overtones). `add5`, the datalog clock,
is 20 before and after, and no exception line appears.

Commit `7d7b88e`, on `main` as `cbfdff0`.

### Fixed — the application starts from any folder (2026-12-17)

Every runtime file is read and written by a path relative to `software/`: `openQCM/config.txt`, the peak and calibration
files, `logged_data/`. The application therefore only worked when started from there. `python software/run.py` from
the repository root crashed in `MainWindow.__init__` with `FileNotFoundError: 'openQCM/config.txt'`. `OPENQCM.__init__`
(`app.py`) now moves to the folder that holds the package (`SOFTWARE_DIR`) before the logger creates `logged_data/`. The
acquisition processes are spawned with that cwd and inherit it. A frozen build (`sys.frozen`) is left alone, because its
data layout is a packaging decision still to make. Checked from the repository root on both branches: cwd moved,
`MainWindow` built, config read from `software/openQCM/config.txt` (`~/Documents/openqcm-next-audit-harness/cwd_probe.py`).
Commit `d65fe7f`, on `main` as `aa9f2e7`.

### Fixed — "Yes" in the critical firmware popup runs the updater for an outdated firmware (2026-12-17)

When the board reported an older firmware, a No on the first update popup led to the critical one, whose answer was
assigned and never used: Yes did nothing. Only the empty-version branch ran the updater. Both copies of the check, in
the manual and the automatic query paths, now run `_run_firmware_updater()` on Yes. Code reading only: the popups are
modal and the path needs a board on an old firmware. Commit `d266ab7`, on `main` as `fd74b43`.

### Fixed — START on a port that is gone no longer leaves the window "Connected" (2026-12-17)

`start()` closes the GUI handle to hand the port to the acquisition process. When `Worker.start()` then found the port
unavailable, only a popup followed: the window stayed "Connected" over a closed handle, and every TEC command and query
failed silently. The failure branch now calls `_reacquire_serial_lock()`, which re-opens the port or, since `d74ac6d`,
goes to Disconnected. Checked with the real `MainWindow` offscreen on a port that does not exist: Disconnected, popup,
no process spawned (`~/Documents/openqcm-next-audit-harness/start_port_gone_probe.py`). Commit `455d3ff`, on `main` as
`37d5b62`.

### Fixed — a board unplugged during a run ends the run and the connection (2026-12-17)

Before, every write failed, the acquisition process raised `_flag_error_usb` and looped for ever. The GUI unpacked that
flag into `_` and never checked whether the process was alive, so the plots froze and the window stayed "running".
The next press of Start/Stop then **started** a new run. A failed re-open of the port after STOP also left the window
claiming Connected over a closed handle.

- **`Multiscan` / `Serial` `_link_lost()`.** The loop ends, with one System Log line, when a sweep failed **and** the
  device node is gone from `get_ports()`. `_flag_error_usb` alone does not mean unplugged: a sweep timeout, a corrupt
  line or a failed TEC command raise it too, and those keep passing. The final `close()` tolerates a vanished node.
- **`MainWindow`.** On every plot tick, after the queues are drained, a single or multiscan run whose process is no
  longer alive is stopped. If the port is gone, the window goes to Disconnected with a popup that names the real cause
  (`_report_link_lost` takes the popup text now; its default still speaks of a firmware update). If the port is still
  there, a popup says the acquisition ended unexpectedly. Peak detection is not watched, because it ends its own
  process by design.
- **`_reacquire_serial_lock`.** A port that cannot be re-opened puts the window in Disconnected.

Bench, NEXT `0.1.5d`:
- Headless multiscan: cable pulled at 198.2 s, process ended at 198.3 s (0.17 s later). Datalog 14 rows, all 14
  columns, last row complete.
- In the app (Marco): popup and Disconnected; reconnect, then a new run logged normally.

5 new tests in `tests/test_link_lost.py`. 97 OK, 1 skipped. Commit `d74ac6d`, cherry-picked to `main` as `8eeb63d`.

### Fixed — Peak Detection: fails cleanly without a maximum, and keeps a discarded overtone in its slot (2026-12-17)

Two defects in Peak Detection, fixed together because the first fix feeds the second.

- **No maximum hung the window.** `scipy.signal.argrelextrema` returns a tuple, so `len()` of it was 1 even with no
  maximum. `argmax` of the empty selection then raised outside the `try` of `CalibrationProcess.run()`, the process died
  before `add5`, and the window stayed on "please wait..." for ever, while the next run silently reused the previous
  peak files. Both detections now take `[0]`. A fundamental with no amplitude or phase maximum returns `None`, and
  `run()` reports it as a failed calibration, inside the `try`.
- **A discarded overtone shifted the others.** It was removed with `np.delete`, so every later overtone slid down one
  slot. Every consumer reads slot *i* as harmonic 2i+1, so with the 5th discarded the 7th was swept with the 5th's
  constants, shown and logged as the 5th. It is now **NaN in its own slot**:
  - `Multiscan._init_overtone_slots`: a NaN slot is not swept and is published as NaN from the first cycle. Left at
    the initial 0, the datalog writer would drop it and shift the columns. The cycle closes on the last slot that is
    swept; waiting for a discarded last slot would never write a row.
  - `get_frequencies` / `get_frequencies_RT`: no `int(nan)` for a NaN slot.
  - `MainWindow`: the slot's button is unchecked and disabled, `scan_selector` never selects it, single mode refuses
    START on it, and the calibration popup lists it as discarded.
  - `dataLogView`: an all-`nan` column takes its harmonic from its position.

Why NaN and not an empty field or 0: `loadtxt` reads `nan`, it is written as `nan` (`CSVsave_Multi` drops only
zeros), and no real frequency is NaN.

Bench, NEXT `0.1.5d` on `/dev/tty.usbmodem193300101`, headless Worker:
- Peak Detection finds all five peaks (5.0025 / 14.981 / 24.9625 / 34.941 / 44.9205 MHz).
- Multiscan with slot 2 set to NaN: 13 rows in 150 s, every row 14 columns, `nan,nan` in the 5th's place.
- Multiscan with slot 4 set to NaN: the same, so the cycle closes on the 7th.
- The viewer reads harmonics 1, 3, 5, 7, 9 from all four files.
- Not checked on the bench: the GUI side (buttons, popup, START refusal). Covered by tests only.

11 new tests in `tests/test_peak_slots.py`. 92 OK, 1 skipped. Commit `1bd1a46`, cherry-picked to `main` as `5101043`.

### Fixed — Datalog View drew this branch's dissipation 10⁶ times too large (2026-12-17)

`ui/dataLogView.py` multiplied every dissipation column by 1e6 and labelled it ppm. That holds for the legacy unit
(`main`'s multiscan files, this branch's `*_amplitude` and single-mode files, and this branch's `*_multi.csv` written
before D was published in ppm), not for this branch's current `*_multi.csv`, which already holds ppm: the 2026-12-16
log's 26.07 ppm on the fundamental was drawn, read out and reported as 26 093 556 ppm.

The file name cannot tell the two apart, because this branch's `*_multi.csv` changed unit under the same name. The
magnitude can. Across the 189 logs in `logged_data` the legacy medians reach 0.0013 at most and the ppm medians start
at 2.97, so `dissipation_scale()` scales by 1e6 below `LEGACY_DISSIPATION_MAX` = 0.1 and draws the values as they are
above it. Curves, the reference readout and the two-window report all use the file's own scale.

Verified: 5 new tests in `tests/test_datalog_view.py` built on rows of real files; 81 tests OK, 1 skipped. Commit
`c601078`, cherry-picked to `main` as `3616491`, where all 49 logs read as legacy and nothing changes.

### Fixed — macOS 27: a sweep held by the USB serial driver no longer derails the run (2026-12-11)

On the M5 Pro Mac mini (macOS 27.2, 26B123) multiscan runs fell out of step after minutes to tens of minutes, with or
without the TEC. Symptoms: `timeout at overtone index`, then `IndexError` / "TEC current not read" on every sweep
until STOP. Same board, firmware and software were clean on macOS 13 (Intel) and 14 (M2).

The cause was traced with a passive pyserial tracer (every read and write timestamped), on firmware `0.1.5`, TEC off:
- **The macOS driver holds the data.** `AppleUSBACMData` hands data to the tty at most 1020 bytes at a time and keeps
  the rest of a sweep (~300 KB here) in the driver. About once every 600 sweeps of the real acquisition it stops handing
  it over while the whole sweep has already crossed the bus.
- **Nothing is lost.** After the release, 282 KB arrived within 20 ms, all 18 001 lines contiguous.
- **What releases it:** neither a DTR toggle nor `tcflush` does. One written byte does, within 6 ms. Before this fix the
  release came only from the next sweep command, after the 4 s timeout. By then the acquisition had flushed mid-stream,
  so from that point it read each reply in place of the next.
- **Not established:** what makes it happen. Copies of the read loop never stalled in ~4400 sweeps, while the real
  process did (168–1099 sweeps).

The fix is in the new `common/serialLink.py`, used by `Multiscan.py` and `Serial.py`:
- **`StallGuard`:** after `SERIAL_STALL_KICK_S` = 0.5 s without a byte inside a sweep, write one empty line. The
  firmware ignores it (no field parsed, no answer) on every version from 0.1.5 on. The release is logged; the System
  Log gets the first three and then one every fifty.
- **`drain_until_quiet`:** replaces the sleep/flush/sleep resyncs after a timeout or an over-long sweep. It flushes only
  once the board has gone quiet, kicking once so that held data cannot pass for silence. It also runs before a sweep
  command when bytes are unexpectedly waiting.
- **`read_reply_line`:** the TEC current (`A`) is read as one line within 0.5 s, instead of whatever had arrived after
  a fixed 0.1 s. A late reply used to become the head of the next sweep.
- The exception handlers in `Multiscan.py` now say which exception and what was read (the 2026-11-10 diagnostic, kept).

Verified:
- 76 tests OK, 1 skipped (6 new in `tests/test_serial_link.py`); uses a fake port that holds data until written to.
- Replay before/after: multiscan 604 messages equal apart from the diagnostic's own "TEC current not read" line; single
  121 messages identical.
- On the board (Mac mini, `/dev/tty.usbmodem193300101`, firmware 0.1.5), with the fix:
  - the real acquisition without the GUI: 1073 sweeps, no stall;
  - the app, TEC switched on mid-run: one stall after ~2700 multiscan sweeps (16:46:14, overtone 2). The guard wrote
    the empty line after 0.5 s of silence, the data resumed 1 ms later and the sweep completed (291 KB, end mark).
    There was no timeout, read error, resync or desync; the sweep simply took ~0.5 s longer.
  
  The fix handles the stall, it does not prevent it. Before the fix the rate was ~1 in 600 sweeps; whether the new `A`
  read or resync lowers it is not established.

README: new section "macOS 27 — USB serial stalls".

### Carried from `main` — the plots are redrawn only when new data or the view changed (B1, 2026-11-10)

`d1d6861` cherry-picked as `e99bb98` (one conflict, in `MainWindow.__init__`: the B1 state lines next to this branch's
`_diss_mode`, both kept) and `5e3bc08` clean as `b0c08e9` (a mouse zoom in Y is still undone on the next tick).
`_update_plot` redraws only when the worker's data revision or the view state moved. The branch adds its own two pieces
in `5bcc168`: D/Gamma in `_plot_view_key()`, and `consume_queue_GB_multi` through `_drain`, so a new G/B spectrum
redraws the live impedance panel. Verified here: 70 tests OK (1 skipped); `guiprobe_b1` against `c05c055` identical in
multiscan and single (curves, pens, labels, Y state, popups, datalog), setData 4753 → 1984 in multiscan; removing either
branch piece changes the hash (the G/B one with one message per tick). The Impedance Data View has its own timer and is
not affected. On the board B1 was measured on `main` (OPTIMIZATION_PLAN B1 row): a tick without new data 14 → 2–3 ms.

### Carried from `main` — datalog Date/Time no longer ahead of the clock by the UTC offset (2026-11-06)

`e19d896` cherry-picked clean as `49325ea`. The acquisition stamp was "naive local `now()` − naive 1970-01-01", local
wall-clock seconds posing as an epoch, and `localtime(when_s)` added the UTC offset a second time: every multiscan row
(here both `_multi.csv` and `_multi_amplitude.csv`) was +1 h in CET, +2 h in CEST. `Multiscan.elaborate_multi`,
`Serial.elaborate` and the two `Worker` fallbacks now stamp `int(time() * 1e6)`; same fix as openQCM Q-1 `3365c16`.
Verified here: the 70 tests pass (1 skipped); replay identical before and after with epochs blanked, multiscan (604)
and single (121); on the 30 MHz test board on the M5 Pro Mac, file `14-29-18`, first row `14:30:46` after the warm-up,
in both datalogs.

### Carried from `main` — SESSION_PROMPT: B1 for the next session (2026-10-23)

`3268e9e` cherry-picked clean as `8d2c16c`: the session prompt now carries the reminder that OPTIMIZATION_PLAN item
B1 (redraw the time series only on new data) is postponed to a session of its own, with B0's measurement behind it, and
that the bench NEXT was reflashed with the production `0.1.5d` on 2026-10-23. B1 touches `_update_plot`, which differs
here: expect conflicts when it comes.

### Removed — the impedance code nothing calls (2026-10-23)

`be89ac3`, item E2 of `main`'s `OPTIMIZATION_PLAN.md`, this branch only, 111 lines. Never called, checked on the AST
over `software/`, `tests/` and `research/` (attribute access only: `plot_conductance.py` has free functions of the same
names): `parameters_finder_impedance`, `_half_bandwidth_G`, `_phase_signed`, `elaborate_conductance_multi` (it called
methods that no longer exist, and `plt.show()` inside the acquisition process), the `PchipInterpolator` import; then,
searching again, the three helpers only they used, `_Zabs_Vmag`, `_G_calc`, `_B_calc`. In the Worker,
`get_masked_G_buffer` and the buffer only it read (the GB message keeps its field 7). `_phase_offset_deg` stays, as
ALGORITHM §13 asks. Verified: the 70 tests pass; pyflakes 46 → 44; replay and GUI probe identical before and after in
all three modes (multiscan still equal to its baseline). HANDOFF, ALGORITHM §4/§8/§13 and `conductance-calculation.md`
now say these are removed.

### Performance — `elaborate_multi` stops computing three series nobody reads (2026-10-23)

`9440312`, item E1 of `main`'s `OPTIMIZATION_PLAN.md`, this branch only. Every sweep computed, and never read, the phase
through Savitzky-Golay and spline (`phase_result_fit`) and the baseline-corrected Vmag through `baseline_coeffs_Vmag()`
— a degree-8 polyfit of the calibration, 100 001 points, on data that never change — then SG and spline
(`Vmag_result_fit`). They go, with `baseline_coeffs_Vmag` and the unused `filtered_Vmag`; the grid they shared stays,
taken from `len(Vmag)` (the SG output has its input's length, checked). Published values unchanged: the replay gives the
same 604 parser messages and the GUI probe the same record. 60 replayed sweeps take **33.1–34.1 s instead of
40.8–42.7 s** of wall time (~0.14 s per sweep) and 37–39 s of CPU instead of 105–109 s (the polyfit ran multithreaded).
Processing is serial between sweeps, so on the instrument the cycle, and the datalog row cadence, shortens by about that
much — to be measured on the board.

### Refactor — `plot_conductance` uses the one `load_frequencies_file` too (2026-10-23)

`e93d217`, this branch only: the sixth copy of `load_frequencies_file`, in `sweep_data/plot_conductance.py`, now imports
`common/runtimeFiles.load_frequencies_file`, like the five that `main` consolidated (below). Same behaviour.

### Carried from `main` — the Standby TEC reset runs `common/tecReset.reset_sequence` (2026-10-23)

`f05fbb6` cherry-picked clean as `8e3e473` (item D2): `_TEC_Reset_button` sends `reset_sequence()` through
`_serial_write` instead of re-implementing X0 / X1 / X0; `Temperature_Control_OFF` lends `_tec_off_state()` for the end
of the sequence. Verified here with the new `tecresetprobe.py` (real `MainWindow` offscreen, fake port, virtual sleep):
the same writes at the same times, the same `config.txt` and TEC card, for a reset with the register clear and in error
and for ON and OFF; the 70 tests, replay and GUI probe identical in all three modes.

### Carried from `main` — one `load_frequencies_file`, in `common/runtimeFiles.py` (2026-10-23)

`302c03e` cherry-picked clean as `3c7ba1b` (item D1, the first brick of HANDOFF §5 "Runtime files"): the copies in
Serial, Multiscan, worker, mainWindow and plot_sweep_spline delegate to one implementation; same behaviour, a missing or
one-row file still raises. Verified here: the 70 tests, replay and GUI probe identical in all three modes, a Worker still
raises `OSError` without the file.

### Carried from `main` — commented-out code from the files shared byte for byte (2026-10-23)

`2d05562` cherry-picked clean as `c203e2d` (item C8 of `main`'s `OPTIMIZATION_PLAN.md`): 378 lines of commented-out
code and their orphaned lead-ins, from the six files identical on both branches (`Serial.py`, `Calibration.py`,
`plot_sweep_spline.py`, `popUp.py`, `fileStorage.py`, `app.py`), each file's AST unchanged. Verified here: the six files
are byte-identical to `main`; the 70 tests pass (1 skipped); the replay harness gives identical parser messages before
and after in multiscan (604, still equal to its baseline), single and peak detection. Also carried: `7168caf` as
`a437d3f`, the SESSION_PROMPT CRLF counts (685 and 171); this HANDOFF's two CRLF notes follow.

### Carried from `main` — the constants nothing reads (2026-10-23)

`2663d41` cherry-picked as `be635fd` (item C7 of `main`'s `OPTIMIZATION_PLAN.md`): nineteen `Constants` that nothing
reads in either worktree, this branch's research scripts included (`plot_colors`, `plot_max_lines`, `plot_title_color`,
`plot_color_temperature`, `PID_Setting_default_index`, `overtone_maximum_number`, `null_string`,
`process_join_timeout_ms`, `parser_timeout_ms`, `log_default_level`, `csv_delimiter`, `sweep_file`, `sweep_file_path`,
`dist5MHz`, `dist10MHz`, `dist5`, `dist10`, `SG_order_environment`, `SG_window_environment`), and a `mainWindow.py`
comment that named two of them. `LEFT`, `RIGHT` and `FREQUENCY_STEP`, which this branch's research reads, stay. One
conflict: this branch has one blank line less around `plot_colors`; resolved by removing the block as on `main`
(48 lines here). Verified here: the 70 tests pass (1 skipped); the replay harness gives identical parser messages
before and after in multiscan (604, still equal to its baseline), single and peak detection; the GUI probe gives
identical records in all three modes.

### Carried from `main` — dead code from the shared part of Multiscan (2026-10-23)

`6288b33` cherry-picked as `667ab6f` (item C6 of `main`'s `OPTIMIZATION_PLAN.md`, 127 lines): the never-called
`get_Temperature_set_Serial`, `get_readFREQ`, `_TempCtrl` and `get_sweep_parameters`; the phase half of
`baseline_coeffs`; the write-only `_overtone_number`, `_filtered_mag`, `_dummy`, `Temperature_Pid_default`,
`_temperature_buffer_1..4`, `_just_another_counter`, `_flag_error`, `_boolean_buffer_length` and the three per-START
ring buffers. `_frequency_buffer_*_a` and `_my_list_f_a`, which this branch reads, stay. Two conflicts, both where this
branch rewrote the lines, resolved by keeping its text: the reformatted amplitude fit in `baseline_coeffs` (only the
phase half went), and the head of `elaborate_multi` (its commented `_Xm`/`_Xp` and `filtered_Vmag` stay; only
`self._filtered_mag` went). Verified here: the 70 tests pass (1 skipped); pyflakes 50 → 49 (what remains in
`Multiscan.py` is this branch's own, items E1/E2); the replay harness gives identical parser messages before and after
in multiscan (604, still equal to its baseline), single (121) and peak detection (33); the GUI probe in multiscan gives
the same record (91 ticks, the impedance panel included); a Worker still opens 71 descriptors.

### Carried from `main` — dead code from MainWindow and PopUp (2026-10-23)

`9b7a3a8` cherry-picked as `a0ef21e` (item C5 of `main`'s `OPTIMIZATION_PLAN.md`): the never-called `setColumnCount`,
`clear_all_plot`, `_set_grid`, `dummy`, `start_download` and `PopUp.question_QCM`; the never-read `_my_serial`, six ring
buffers, `_arr`, `_plt1`/`_plt1_line`, `_labelref1/2`, `_vector_reference_*`, `_QCS_installed`, `_ser_err_usb`; the
per-tick `label1/2/3` that nothing shows. Two conflicts in `mainWindow.py`, both on lines only this branch has and both
resolved by keeping them: `_diss_mode` above the removed `_vector_reference_*`, and the theme loop, which here also lists
`_pltG`, `_pltSus` and `_pltLocus` (only `_plt1` left it). Verified here: the 70 tests pass (1 skipped); pyflakes
57 → 50; the GUI probe (`guiprobe.py` in the audit harness: the real `MainWindow` offscreen fed the replay records,
START, reference set and clear, STOP, labels and curve data hashed per tick) gives identical records before and after in
single (9 curves), multiscan (40, the impedance panel included) and peak detection.

### Carried from `main` — dead code from the Worker and its Serial targets (2026-10-23)

`457af43` cherry-picked as `7bdf01f` (item C4 of `main`'s `OPTIMIZATION_PLAN.md`): the dead Worker methods
(`get_Temperature_set_Worker`, `my_stop`, `serial_write`, `get_frequency_range_multi`, `get_overtone`), the unused
`_queue_F_SWEEP_multi`, eight write-only attributes and the multiscan re-read of `PeakFrequencies.txt` in `start()`;
`Serial.write` and `Serial.get_Temperature_set_Serial`. Two one-line conflicts in `worker.py`, both resolved by keeping
this branch's lines: `_queue_GB_multi` (the impedance panel's queue) under the removed `_queue_F_SWEEP_multi`, and
`_cycle_F_a`/`_cycle_D_a` above the removed `_number_of_peaks`. Verified here: the 70 tests pass (1 skipped);
pyflakes 59 → 57, none left in `worker.py`; a Worker opens 76 → 71 descriptors; the replay harness gives identical
parser messages before and after in multiscan (604, still equal to its baseline), single (121) and peak detection (33).

### Carried from `main` — dead code in Serial and Calibration (2026-10-23)

`d869d88` cherry-picked clean as `ab8fa43` (item C3 of `main`'s `OPTIMIZATION_PLAN.md`, 86 lines): in `Serial.py`
`waveletSmooth`, `_TempCtrl`, `_dummy`, `_flag_error`, `_filtered_mag`, `Temperature_Pid_default` with its `loadtxt`,
the unused phase half of `baseline_coeffs` and three locals; in `Calibration.py` `FindPeak` with its attributes,
`_QCStype_int` and two locals. Both files are identical on the two branches. Verified here: the 70 tests pass
(1 skipped); pyflakes 64 → 59; the replay harness gives identical parser messages before and after in multiscan (604,
still equal to its baseline), single (121) and peak detection (33).

### Carried from `main` — unused imports and the `progressbar` dependency (2026-10-23)

`736a3a6` cherry-picked as `98823c9` (item C2 of `main`'s `OPTIMIZATION_PLAN.md`): every unused import goes from the
nine shared files, with `progressbar` out of `requirements.txt` and `environment.yml`. One conflict, on `Multiscan.py`'s
imports: `main` dropped the `FileStorage` line right under this branch's `lorentzian` import; resolved by keeping
`lorentzian`. Verified here: the 70 tests pass (1 skipped); pyflakes 106 → 64, and the imports it still reports are
this branch's own (`PchipInterpolator` in `Multiscan.py`, three in `sweep_data/plot_conductance.py`, two in the tests);
the replay harness gives identical parser messages before and after (multiscan 604, equal to its baseline; single 121).
The single-mode baseline of 112 messages no longer reproduces even on the pre-C2 tree, which serves 13 sweeps instead
of 12 with the first 112 messages equal: a property of the harness run, not of this change.

### Carried from `main` — five dead modules removed (2026-10-22)

`72062b6` cherry-picked clean as `7d28821` (item C1 of `main`'s `OPTIMIZATION_PLAN.md`, 849 lines):
`processors/Sigma_Clip.py`, `Simulator.py`, `SocketClient.py` (with the `SocketProcess` import in `worker.py`,
`Constants.simulator_default_speed` and the nested `Constants.SocketClient`), `util/ReadLine.py` and its two imports,
`util/embedding_in_qt_sgskip.py`, `res/README.txt`. Nothing in this worktree — code, tests, `sweep_data/` or
`research/` — referenced them (the MTD415T bench's own simulator is a different module). Verified here: the 70 tests
pass, pyflakes 107 → 104, and the replay harness gives identical parser messages before and after (multiscan 604,
G/B included; single 112). Also carried: `140f983` as `fd1c607`, the SESSION_PROMPT count of `Calibration.py`'s CRLF lines
(825 since the read-loop change). README's Repository Structure and HANDOFF's CRLF notes follow.

### Carried from `main` — spawned children no longer import the GUI (2026-10-22)

`26c178f` cherry-picked clean as `63df818` (item A3 of `main`'s `OPTIMIZATION_PLAN.md`): `run.py` and
`openQCM/__main__.py` import `openQCM.app` inside the `__main__` guard, so the acquisition child, which re-runs the
main module as `__mp_main__`, no longer loads the GUI. On `main`: 1.32–1.37 → 1.06–1.09 s of CPU and 104 → 77 MB per
START. Verified here: the 70 tests pass; this branch's acquisition child starts in 1.09–1.14 s, 85 MB, with neither
`openQCM.app` nor `mainWindow` loaded; `python run.py -h` still reaches the application.

### Carried from `main` — the ParserProcess is no longer started (2026-10-22)

`4c9003e` cherry-picked clean as `1102568` (item A2 of `main`'s `OPTIMIZATION_PLAN.md`). `ParserProcess` has no
`run()` and only holds the queues and the request Events, so `Worker.start()` no longer spawns it: on `main` an idle
parser spawn measured 1.29–1.36 s of CPU and 94 MB per START. Verified here: the 70 tests pass; on the board this
branch's Worker (15 queues) runs a multiscan with the acquisition as its only child, descriptors 103 while running and
6 after `close()`, which still releases all 15 queues.

### Carried from `main` — the serial read loops stop spinning while the board is sweeping (2026-10-22)

`438dfbf` cherry-picked clean as `c70b93b` (item A1 of `main`'s `OPTIMIZATION_PLAN.md`). The sweep read loops of
`SerialProcess`, `MultiscanProcess` and `CalibrationProcess` turned ~350 000 times per sweep (`read(0)` returns at
once); a turn with nothing waiting now sleeps 1 ms and the end-of-sweep `'s'` is looked for in the chunk just
read. On `main`, measured on the board: multiscan 78.7 % → 11.9 % of a core, 8.13 s per cycle either way.
Verified here: the 70 tests pass, and this branch's processes replayed through a fake firmware on a pty with the
45 dumps of 2026-09-11 publish identical parser messages before and after the pick — multiscan 604 messages,
G/B included, single 112. `Calibration.py` still 825 CRLF, 0 bare LF.

### Research — manuscript, manual review round 1: QCM introduction, Fig. 1 without the 0 Ω links, "board 1920" and the 2026-09-10 run removed (2026-10-16)

Marco's annotations on `arxiv/main_review.pdf` applied (`research/paper/manuscript/CHANGELOG_v0.2.md`, "Manual review,
round 1"): new opening paragraph on what a QCM is and does; contribution (i), Abstract and Conclusion no longer present
the SLA → KG derivation as a result, only the three tests drawn from it; Fig. 1 without R37, R38, R12 (0 Ω), its SVG in
`figures_v2/` now the source with a vector PDF exported by Inkscape; "board 1920" replaced by "first instrument" in the
main text, captions, Table 2, SI and Figs. 3–4 (the repository path keeps the number); the 2026-09-10 replicate removed
from the main text and from the SI (S8, Table S6 column, Table S11 rows, filtered in `make_si.py`; the result CSVs are
unchanged). `main.pdf`, `main_review.pdf` (20 pp.) and `si.pdf` (34 pp.) recompiled.

### Research — manuscript review copy with line numbers (2026-10-12)

`research/paper/analysis/md2tex.py` also writes `arxiv/main_review.tex`, the main text with continuous line numbers
(`lineno` with `displaymath,mathlines`, so display equations are numbered too); compiled as `arxiv/main_review.pdf`
(21 pp., same pagination as `main.pdf`) for Marco's manual review, annotated in macOS Preview — the annotations are
standard PDF annotations, to be extracted with PyMuPDF and applied to `manuscript/manuscript.md`, the only source.
Per-page restarting numbers (`pagewise`) were tried and dropped: the first line of some pages carried the previous
page's count. `lineno` installed in TinyTeX (`tlmgr install lineno`). `main.tex`, `si.tex` and their PDFs unchanged.

### Carried from `main` — SESSION_PROMPT: manuscript figures 3, 4, 6–8 revised, the glucose KG reading (2026-10-12)

`4cbc939` cherry-picked clean as `eded93c`: the "Paper — manoscritto v0.2" entry of `docs/SESSION_PROMPT.md` now
describes the revision of 2026-10-09 (`e5c85e2`; figure handoff, Fig. 7c,d as ratios to water, glucose √(ρη) as a
KG-based estimate, open approval of Figs. 6 and 8) and qualifies the decision of record on the glucose ρη. Verified on
the branch: the "Paper" entry is identical to `main`'s; the file still differs from `main` only in the older wording
of the note on the untracked `0.1.5c_TEST` hex (two lines, not touched by this pick).

### Research — manuscript v0.2: Figs. 3, 4, 6–8 revised; the glucose response separated from its Kanazawa–Gordon reading (2026-10-09)

`e5c85e2`. Five figures of `research/paper/` replaced by the reviewed previews of the figure handoff of 2026-10-09,
installed byte-identical (PNG regenerated here under Python 3.9.12 / matplotlib 3.5.1 and compared) and drawn by the
new `analysis/make_figures_v2b.py`, which `make_figures_v2.py` now calls. Fig. 3: phase-shifted Lorentzian only, no
live datalog; Fig. 4: 2 × 2, signed shifts, dashed KG-1 unity; Fig. 6: KG-3 zoomed with an inset to the model
origin; Fig. 8: every symbol at the exact overtone. Fig. 7 (c, d), the substantive change: each glucose shift divided
by the water shift at the same overtone, frequency and half-bandwidth separately, against nominal concentration —
the old abscissa x_rel was computed from the same shifts through KG, so plotting the shifts against it was an
internal-consistency check, not an independent KG-3 test for glucose; the OLS line and the ±3σ band are gone. Text
aligned: §7.3 now separates the measured ratios (n = 3–9: 1.030–1.138 in frequency, 1.039–1.191 in bandwidth) from
the KG reading (x_rel 1.052 / 1.091 / 1.132, slope 0.0131 per % w/v, values unchanged); the ≥14 σ steps are stated
as model-independent, σ_x as a KG-based noise figure; Abstract, §6, §7.4, Discussion, Limitations, Conclusion and
SI (Table S10, S9) qualify every glucose ↔ √(ρη) equivalence as KG-based. `main.pdf` (21 pp.) and `si.pdf`
(34 pp.) recompiled. Open: Figs. 6 and 8 have no recorded approval; the SI PDF still numbers Table S10 as
"Table 11" (`md2tex.py` uses the plain LaTeX counter; already so in the previous build).

### Carried from `main` — SESSION_PROMPT: manuscript v0.2 state, TeX tooling (2026-10-08)

`docs/SESSION_PROMPT.md` cherry-picked from `main`: the "Paper — manoscritto v0.2" inventory entry (where the
revision lives, the three decisions of record of 2026-10-08, what changed in the conclusions, the missing full datalog
of 2024-05-29) and the environment note on TinyTeX and PyMuPDF.

### Research — manuscript v0.2: theory SLA → KG, three experiments with the KG-1/2/3 tests, Supporting Information, compiled arXiv PDFs (2026-10-08)

`research/paper/` revised after the revision prompt of 2026-10-08. Main text rewritten (`manuscript/manuscript.md`;
v0.1 archived in `manuscript/archive/`): Section 2 derives Kanazawa–Gordon from the small-load approximation and
casts it as three tests (KG-1 ΔΓ/(−Δf) = 1, KG-2 √n scaling, KG-3 ∝ √(ρη)); Results are three experiments on the
same analyses — air → water (A vs P, DS-2 and DS-3), air → water → isopropanol (P), air → water → glucose (P) —
plus a synthesis that tests the instrumental-φ hypothesis for every medium and dataset. All detail moved to a
separate SI (`manuscript/supporting_information.md`, tables generated by `analysis/make_si.py`). New pipeline
`analysis/run_v2.py` (shifts, KG-1/2/3, bias law on 120 sweeps, φ stability, glucose relative √(ρη) and
resolution, datalog plateaus → `analysis/results/v2/`), `analysis/make_figures_v2.py` (8 main + 12 SI figures in
`figures_v2/`), `analysis/md2tex.py` (LaTeX without pandoc); `arxiv/main.pdf` (19 pp.) and `arxiv/si.pdf` (34 pp.)
compiled with TeX Live 2026. Independent checks: derivation against the sources
(`notes/theory_sla_to_kg_check.md`), every quoted number against the tables (`notes/number_check_v0.2.md`, 206
confirmed, 34 corrections applied), literature verification pass (`literature/`, 59 references added, Horst 2022
and Sakti 2019 corrected, novelty statement rewritten). Decisions of record (Marco, 2026-10-08): no dedicated
air → water dataset exists, Experiment 1 uses the air → water step of DS-2 and DS-3; glucose ρη only relative to
water; liquid constants at 25 °C with the ±2 K caveat. What changed in the conclusions: the "8 %" claim holds for
the frequency on board 1920 only (second instrument +6…+13 %) and is not an improvement for the bandwidth; φ is
an instrument property to first order but differs between air and liquid by 3–8° at the fundamental and 4–5° on
n = 5. Open: the full 2024-05-29 datalog is gitignored and absent (only the extract remains). The regenerated
per-sweep CSVs differ from the committed ones by rounding only (≤0.1 Hz).

### Carried from `main` — firmware 0.1.5d: the sweep-average sums are reset at every frequency point (2026-10-02)

`712d3af` and `5a98912`, cherry-picked clean as `6a5d4b6` and `3e6398c`. Up to `0.1.5c` (and the `-TEST`
variants) the sums of the 500 ADC readings of each point were never reset, so each point carried 1/500 of the
previous one: **+0.2 %** on the counts of both channels, the first point of a sweep carrying the last of the
previous sweep. `firmware/openQCM_Next_py_0.1.5d_teensy/` and `..._0.1.5d_TEST_teensy/` zero both sums before
each point (same averaging, wire format and commands; FLASH code 55 120 B and 45 564 B); `Constants.FW_VERSION`
is `0.1.5d` and `firmware_update/` ships the two 0.1.5d images. 70 tests pass after the cherry-pick.

### Docs — firmware 0.1.5d, and what it means for this branch's data (2026-10-02)

`9fdf22b`. HANDOFF §3 has a "Firmware 0.1.5d" section; §4 states that **every dataset in `research/` was
acquired with 0.1.5c or earlier** and carries the bias, and the five campaign pages (`air-ipa-water-1920-2026-09-10`,
`-09-11` and its `handoff-tables.md`, `board-125MHz-air-2026-09-03`, `osl-125MHz-2026-09-03`) get a dated note.
From the conversions on the range of the 2026-09-11 sweeps — derived, not measured — V_MAG reads 0.8–2.8 mV
high, so the divider magnitude M is 0.3–1.1 % low, and the phase reading 0.18–0.37° low: not negligible for
the exact inversion, where `R_q = M·cos φ − R17` is a difference of close numbers. Within a sweep it can be
undone offline, `m_i = v_i − v_(i−1)/500`. Also `ALGORITHM.md` §2, the ADC stage of `PLAN_signal_chain_noise.md`,
`software/docs/DATA_FORMAT_sweep_data.md`, README (current firmware, the per-point average in the method
section, roadmap) and SESSION_PROMPT.

### Carried from `main` — the sweep-file format: column 3 peaks at resonance (2026-10-02)

`f00d660`, cherry-picked clean as `e1d06f7`: `software/docs/DATA_FORMAT_sweep_data.md` said column 3 of `<n>.txt` dips at
resonance; it peaks (`90 − |Δφ|`, measured on the 15 sweeps of 2026-09-11). The `g<n>.txt` section of this branch's
copy is untouched.

### Fixed — a quieter console (2026-10-01)

`e6056cd`, from Marco's todo list ("il terminale è troppo verboso"). The `DEBUG: sweep parameters` print of every
warm-up sweep is gone. A standard run no longer prints a `Resonance (overtone n): STANDARD estimator …` line per
overtone; an experimental run still reports which estimator published (first sweep of each overtone, every change
of source) but through `add_message()` only — the extra `print()` wrote every such line twice on the console. The
per-overtone `Phase (overtone n): fold, delta …` diagnostic prints only with the new development switch
`Constants.LOG_PHASE_DIAGNOSTICS` (default False), and its circle residual is no longer computed otherwise. Tests:
the standard mode is silent, and with a parser the line reaches the System Log once and the console never — 70
tests. HANDOFF §4 has a "Console" bullet.

### Carried from `main` — `research/notes/` removed (2026-10-01)

`4009d36`, cherry-picked clean as `dd4c9cf`: the v0.1.6 notes and diagram on the `parser6` / `queue6` path, obsolete.

### Docs — SESSION_PROMPT: the July provenance item closed (2026-10-01)

`docs/SESSION_PROMPT.md`: the item "provenance of the July air/isopropanol datasets" is closed — HANDOFF §4 and
`ALGORITHM.md` cite the tables of 2026-09-11 (`handoff-tables.md`), the CHANGELOG stays as history. `main`'s
companion commits `e90bff9`, `a150094` are listed as not ported in HANDOFF.

### Docs — ALGORITHM.md cites the tables of 2026-09-11 instead of the July campaign (2026-10-01)

`9af0186`: the same replacement as in HANDOFF, in `ALGORITHM.md` §4.2 (φ_b; the negative minimum of the reading,
−6.9° in air), §4.4 (flipping on a damped load: B steps of 28–84 % in water and 43–89 % in isopropanol, from
`fold-hypothesis.md`; the roundness fit: δ 3.7–20.5° above the fold, B steps of 25–63 %), §9 open defects (liquid
baseline −2 to −16 %, φ_b −7.6…−22.1°, divider ratio −22.2 to −36.6 dB, the mask removing 32–76 % of the window in
liquid) and §12 (FIT 1 and FIT 2 within 1.2–2.6 ppm in air). φ_b applied as a rotation after unfolding is no
longer claimed.

### Docs — HANDOFF §4 cites the tables of 2026-09-11 instead of the July campaign (2026-10-01)

`1b653e9`, after Marco read `handoff-tables.md`: the phase-offset section (δ from the fold against the roundness fit,
the Γ split, the board phase φ_b), the standing limitations (divider ratio, sweep window) and roadmap items 5–9
(saturation mask, liquid baseline, δ averaging, FIT 1, fit tooling) now carry the numbers of the nine dumps of
2026-09-11 and cite the page. Removed, because one board and one sensor cannot give them: the body and module swap
("body 3"), φ_b applied as a rotation after unfolding, and the residuals of the two reverted morning changes of
2026-07-28. The lessons stay; only numbers without data behind them go.

### Research — the HANDOFF §4 tables re-derived on the dumps of 2026-09-11 (2026-10-01)

`d5102de`: `research/air-ipa-water-1920-2026-09-11/handoff-tables.md`, seven tables from the nine dumps in the repo
(board 1920; air, water, isopropanol), one script each, `fit_admittance.py` unchanged as the tool. They replace the July 2026 numbers in HANDOFF §4 whose raw data were never kept: δ from the fold against
the roundness fit (largest B step ≤ 3.8 % against 25–63 % where the roundness search is accepted), FIT 1 against
FIT 2 (1.2–2.6 ppm on f_s in air), the −28 dB mask (37–58 % of the window removed in water, 32–76 % in isopropanol),
the divider ratio in liquid (−36.6 to −22.2 dB), the chain's half width against a Lorentzian in liquid (−2 to −16 %),
and a board phase φ_b = −7.6 … −22.1° in air, identifiable only where the phase crosses zero. The body and module
swap cannot be re-derived from one board and one sensor.

### Carried from `main` — `Constants.environment` = 8, the production value (2026-10-01)

`3b78344`, cherry-picked clean as `f9fff51`: the averaging buffer and the warm-up go from the development value
3 to **8**, the production value fixed by Marco (not 10, as the documents had said). If the warm-up proves too
long it may be lowered again; the cost is purely metrological. 69 tests pass after the cherry-pick.

### Docs — stale statements corrected; the July validation no longer cited (2026-10-01)

`199cf46`. `ALGORITHM.md` names the maximum of G as the **standard** estimator and keeps the phase-shifted
Lorentzian as a short §7.1 on the **experimental** option, with pointers to the plan, the validation page and the
tests; its §0 table logs D, the no-fold branch is recorded as exercised on 2026-09-11, the locus as drawn again.
The on-device validation of July 2026 (air, isopropanol; raw data never kept, cited path that does not exist) is
removed from HANDOFF §4, `conductance-calculation.md` and the `ALGORITHM.md` paragraph that reconciled against
it. HANDOFF: cherry-pick in place of `git merge main` in §2, δ from the fold (not Taubin), the estimator
selectable per run, `environment` 8, the OSL folder versioned, 69 tests. `PLAN_psl_live_estimator.md` gets a
status line and a T7 criterion that no longer names the dropped `_multi_fit.csv`. The README roadmap drops the
PID window (it exists); the 2026-09-10 research page records board and liquids as its conditions. The duplicate
rows of 2026-09-11 are **95**, not 96, recounted on the datalog (here, in `PLAN_signal_chain_noise.md` and in the
entry of 2026-09-17 below).

### Docs — two more datasheets: AD9851 and AD5251/AD5252 (2026-10-01)

`64de645`: `docs/datasheet/AD9851.pdf` (the DDS) and `docs/datasheet/ad5251_5252.pdf` (the digital
potentiometer), beside the AD8302, MTD415T and Teensy 4.0 references; the README's Repository Structure lists them.

### Docs — the README's Architecture section drawn, and corrected against the code (2026-09-30)

The ASCII sketch becomes `docs/figures/software_architecture.svg`: instrument, acquisition process
(`MultiscanProcess` / `SerialProcess` / `CalibrationProcess`, the five steps of a sweep), the queues, and the GUI
process with `Worker` and `MainWindow`. Read from the code, and corrected in the text: `ParserProcess` only holds
the `multiprocessing.Queue` objects (its `run()` is commented out); the `Worker` is not a process, it lives in the
GUI process, is drained by `_update_plot()` on the 50 ms `QTimer`, writes the datalog (one row per cycle, on the
temperature message) and sends TEC/PID commands through `serial_write()`. Serial link read from the code and the
0.1.5c firmware: 115200 baud, 8 bits, 1 stop bit. Then a simplified block diagram,
`docs/figures/software_blocks.svg`, heads the section: the multiprocessing pipeline — two processes, the queue
between them — with the three `multiprocessing.Event` flags they also share (stop, PID read, TEC reset).
The section Repository Structure is rebuilt from the tracked files and the modules' docstrings (gone:
`data_view/`, `mainWindow_new_ui.py`; added: the modules of the last months, `tests/`, `docs/figures`,
`docs/schematic`, `docs/datasheet`, `research/`; runtime files marked).

### Docs — datasheets and schematic in the repo; the README method in steps; the AD8302 ratio corrected in two documents (2026-09-29)

`684af2d`: `docs/datasheet/` (AD8302 rev. B, MTD415T, Teensy 4.0 cards) and `docs/schematic/` (the original
`openQCM_NEXT-MAIN` rev. 3.0 of 2021-08-25, the one-sheet A4 reconstruction whose netlist matches it — 85
components, 94 nets — and its LEGGIMI). What they settled: R11 = 47 Ω and R19 = 4.99 Ω, as in `Constants`
(the 2023 supporting-info PDF drew 46.9 Ω and 5 Ω); the ×2 and ×1.5 ahead of the ADC are two LM7301
non-inverting stages (1 + R21/R23, 1 + R20/R22) to A9 and A3, the pins the firmware reads; the sensor sits on
J2 between QCM_IN and QCM_OUT, with R38 and R12 (0 Ω) on the return and C11/C19 (1 nF) into the detector.
`223ada7`: the README section rewritten in steps — divider, the AD8302 laws cited from the datasheet (eq. 8a,
9), digitization, transfer function, four steps to G, the compact formula — and the circuit redrawn after the
A4 schematic. `02ff7d6`: `ALGORITHM.md` §1 and `conductance-calculation.md` wrote the magnitude law with
V_INPB/V_INPA; the datasheet has V_INPA/V_INPB. Every conversion in the code was read and uses the datasheet's
sign; the inverted law would give a negative crystal resistance on every measured sweep (air n = 1: −21 Ω,
water n = 1: −48 Ω). **The code was never affected.**

### Docs — the impedance measurement method on the README's front page (2026-09-29)

`60e9830`: a section "Impedance Measurement Method" in `README.md` — the divider (crystal and R = 52.3 Ω read
by the AD8302), ADC counts to volts with the front-end gains and the INPB attenuator, the detector's two laws,
M = |Z_q + R|, the phase rebuilt from the fold, the exact inversion to G and B, f_res / Γ / D = 2Γ/f_res after
Johannsmann, Langhoff and Leppin (*Sensors* 2021), and the phase-shifted Lorentzian as the experimental
estimator. Two SVG figures in `docs/impedance-analysis/figures/method/`: the measurement circuit, and G(f) with
the admittance locus of the 5th overtone in air of 2026-09-11, board 1920 (`air_1/g5`), chosen as the most
circular locus of the 61 sweeps in the repository (1.17 % rms of the radius on ±3Γ; the frozen water
reference sweep 4.1 %). `make_conductance_figure.py` redraws it and first checks its chain against
ALGORITHM §11. Measured while choosing, and why no liquid sweep was used: every liquid locus is 5–18 % out of
round (n = 5: water 10.2 %, isopropanol 9.3 %; n = 3 in water 15–18 %, its fold depth on the 0.88 threshold) —
the open point of `fold-hypothesis.md`, unchanged. The version table's branch row follows the code (the fit
window and the Data View compute nothing; δ is measured at the fold vertex, not by roundness) and the note
under it says cherry-pick, not merge.

### Carried from `main` — one datalog row per cycle, clocked by the temperature message (2026-09-17)

`ef8491c` (main `2da0705`) and `22089e6` (main `ab33541`), plus the branch-only follow-up: the multiscan row was
written from the temperature handler when the **status** queue's overtone number read 0 — another queue,
consumed later — so one GUI drain wrote 0, 1 or up to 5 identical rows per cycle. Measured on this branch's
datalog of 2026-09-11: 95 duplicate rows in 486, each within 0.021 s of the row before it (corrected 2026-10-01: this
entry said 96), and 19 s gaps. The temperature
message is now the datalog clock: `[time, T, overtone, is_last_of_cycle, F[], D[]]`, posted after that overtone's
F and D; the worker drains F and D before it and writes one row per cycle, from the message's own copies of F and
D (a backlog no longer shifts a row onto the next cycle's values). On this branch the message also carries
main's pair as fields 6–7, so `<ts>_multi_amplitude.csv` describes the same cycle as `<ts>_multi.csv`.
`91d8e51` (main `4e491da`), after the first bench run on `main` (93 consecutive steps of 7.84–8.07 s once the GUI
was idle, three pairs 0.00 s apart after 13–18 s gaps in the first three minutes): the row is stamped with the
**process's** time of the overtone that closed the cycle — `Relative_time`, `Date`/`Time` via `CSVsave_Multi(...,
when_s=)`, the sampling readout — never with the GUI's clock at drain time; the comparison file gets the same
stamp. ⚠️ `common/fileStorage.py` is a **CRLF** file (179 CRLF, 0 bare LF) like `Calibration.py`: edit it in
binary — a text-mode write turned the first version of this commit into a whole-file diff on both branches, and
it was rewritten before the push. `tests/test_datalog_rows.py` (6 tests, the worker fed as the process feeds it,
three drain patterns, the stamps checked against the messages' own times). 69 tests OK. ⚠️ Any noise statistic on a datalog written before this commit must drop the duplicate rows first.

### Docs — plan of analysis for the signal chain, ADC to logged f and D (2026-09-17)

`docs/impedance-analysis/PLAN_signal_chain_noise.md`: the chain as read (firmware ADC loop, SG 51/3, the
stage-6 spline, the estimators, the buffer, the datalog writer), what the data already say — per-point raw
noise of half an ADC count on V_MAG and one to two on V_PHS; logged f white noise 0.1–0.8 Hz in air and
0.5–2 Hz in liquid against a 2–10× larger spread over ten minutes, i.e. drift dominates — and two answers
measured on Marco's questions: the `UnivariateSpline(s = 0.001)` stage is a smoother (0.236 mV rms whatever the
signal, up to +31 Hz on Γ in liquid, n = 9), and the duplicate-row mechanism above. Blocks A–E of analysis,
levers A–H ranked, Marco's verdicts of the day recorded in §5 (A later; F would be increased; G done; H: 0.01 °C
is enough).

### Fixed — the live fit window's long titles widened the plots past their panes, and the pane clipped the locus circle (2026-09-17)

Bench, fundamental in air, standard run: the locus circle sat cut on the right and off-centre while the
scale of the locus had not changed. Reproduced on the real platform with a fake worker at 910×690: the
locus pane was 369 px wide and its view box 677 px. A pyqtgraph title is a `LabelItem` whose **minimum
width is the width of its text** (`LabelItem.updateMin`), the title shares the view box's column, so a
title like "locus | circle fitted HERE on the ±Γ core (display only): R1 = 65 Ω, residual 2.3 % of r"
makes the plot at least that wide, the graphics layout cannot shrink it and the pane clips it on the
right — the frame was right (`viewRange` held the whole circle), the operator saw its left part. The
same happened to the left column's G(f) and B(f) titles. Not the divider, and not the framer: pyqtgraph
keeps a framed target whole through any resize of an aspect-locked view. Fix in `ui/impedanceFitWindow.py`:
every dynamic title goes through `fit_title()`, which elides it from the right to the width of its pane
minus the left axis, measured on the rendered item (`itemRect`) so it holds whatever the font is; the full
text becomes the plot's tooltip; the titles are re-elided after each resize of either graphics widget
(event filter, deferred one event-loop turn: done inside the resize event the geometry is still the old
one — measured, 395 px in a 345 px plot). Measured after the fix on the real platform: title ≤ plot ≤
pane and the circle whole at 910×690, 1180×860, and with the divider at 700/200 and 500/400.
`tests/test_fit_window.py`: no title wider than its pane minus the axis, the tooltip carries the whole
text, a resize schedules one refit; the three assertions that read a title now read the tooltip
(offscreen fonts elide it to a few characters). 63 tests OK.

⚠️ The first diagnosis of the day was wrong and was withdrawn before commit: "a trackpad scroll zoomed
the view and the framer left it so" — Marco had not scrolled, and the real-platform measurement found the
title. The framer is unchanged.

### Docs — the branch's documents brought to the state of 2026-09-17, and a prompt for the next session

`docs/impedance-analysis/SESSION_PROMPT_2026-09-17.md`: the text to paste as the first message of the next
session; it tells the assistant to read `docs/SESSION_PROMPT.md`, HANDOFF §4/§6/§1, the `[Unreleased]`
entries here, the plan and ALGORITHM §7.1, report the state in ten lines and wait for Marco. The previous
prompt (`SESSION_PROMPT_liquid_frequency_excess.md`) is marked done. HANDOFF: date line, pointer to the new
prompt, §4 state on 2026-09-17 with T7 open (Marco's) and the two things noted and not changed (the main
panel's x axis is f − `peaks_mag`; the 2×2 fit-window layout offered and not taken). Plan: §2.3 superseded
note, T7 marked open, decisions D10 (locus back, shared circle) and D11 (fit window layout) recorded.

### Fixed — the main-panel circle was not the fit window's circle (2026-09-16, evening)

Bench, 5th overtone, standard mode: the fit window drew R1 = 188 Ω on the ±Γ core, the main panel a circle
about twice the size over the same points, its top cut by the view. The panel had anchored the ±Γ core on
`peaks_mag`, the calibration centre of the sweep (the origin of the panel's x axis), ~900 Hz from the
resonance in that run: the core fell on the tail of the locus and Taubin fitted a large circle. Anchor is
now the published f_res (`Worker.get_fr_G_buffer`, fallback the maximum of G), the same as the fit
window's, so the two views draw one circle. Legend entry shortened to "circle". The test feeds
`peaks_mag` 150 Hz off and a non-circular tail, and fails with the old anchor. 62 tests OK.

### Changed — the admittance locus is back in the main panel, its circle shared with the fit window; the fit window sized so all three plots fit (2026-09-16, evening)

`3680d7c` The right-hand dock stacks G(f), B(f) and the admittance locus B vs G (`pltLocus`) in one vertical
splitter, every pane collapsible by its handle (Marco: "il separatore deve schiacciare il cerchio"). The
locus shows the shipped G and B of each overtone, decimated together, with one dashed circle each. The
circle rule moved out of the fit window into `ui/admittanceCircle.py`, so both views draw the same circle
for the same sweep: the published fit's own in an experimental run (diameter G_max, centre
offset + (G_max/2)e^{jφ}, B_off anchored on the measured B at f_res), a display-only Taubin circle on the ±Γ
core in a standard run, labelled so. `LocusFramer` (range over measurement AND circle, framed once, again
only on a change of scale) is shared too; the main panel frames over every overtone shown. Nothing is
published from either. `tests/test_admittance_circle.py`, `tests/test_main_panel.py`.

`67bb754` Fit window. Measured on the previous layout at 1080×720 with the table at 240 px: the three left
rows shared 520 px as 3/1/2, the residual strip kept ~85 px including title and axis, G(f) was flat, and the
aspect-locked locus in a 2/5 column drew its circle no larger than the column was wide. Each tab is now a
horizontal splitter: curves on the left (rows 5/2/4, minimum heights 180/90/150, one shared x label), the
locus on the right in its own graphics widget (minimum 260×260, collapsible), default split 640/480 so the
locus pane is about square; window 1180×860, table 200 px. Headless at the default size: left column
675 px, locus pane 507×606. 62 tests OK.

### Fixed / Changed — the estimator box was overprinted on "Time elapsed"; B(f) and the locus are back in the live fit window (2026-09-16, evening)

The checkbox had been added at row 5 of `gridSetup`, where the elapsed-time block already was: a
QGridLayout draws two items of one cell on top of each other. Row 6 now, and the label shortened to
"Experimental: PS Lorentzian" (a QCheckBox neither wraps nor elides, and the old text ran ~275 px past a
~290 px sidebar; the full sentence stays in the tooltip). `tests/test_setup_card.py` asserts that no cell
of the card holds two items — verified to fail on the defect.

The live fit window gains B(f) under the residual and the admittance locus B vs G on the right, both as
measured, plus one circle: in an experimental run the circle **of the published fit** (diameter G_max,
centre offset + (G_max/2)e^{jφ}, vertical position anchored on the measured B at f_res, since the process
fits G alone), in a standard run one fitted **here** in closed form on the ±Γ core, display only and said
so in the title. B carries no model curve. The table and its note sit under a movable divider and can be
dragged shut; the status line no longer counts fits during a standard run. ⚠️ G is shipped baseline-removed and B as computed, so the locus is translated along G:
said in the panel title. 43 tests OK. ⚠️ Measured: offscreen this window segfaults on `grab()` as well as
on `show()`, so it cannot be captured headless.

### Changed — the prudent setting: the standard estimator stays the maximum of G; the fit is an experimental mode chosen per run (2026-09-16, evening)

`Constants.IMPEDANCE_ESTIMATOR = "argmax"` (default and standard; the fit does not run in a standard run).
A box "Experimental: phase-shifted Lorentzian fit" in the Measurement Setup, off by default, chosen before
START and locked while running, hands the mode to the spawned acquisition process (`Worker(estimator=…)` →
`MultiscanProcess.set_estimator()` before `start()`). An experimental run writes `<ts>_multi_lorentzian.csv`
(+ `_amplitude`), not comparable with `<ts>_multi.csv`. The G/B message carries the mode (field 24); the live
fit window and the Data View say "STANDARD" or "EXPERIMENTAL, published by the fit / by the FALLBACK
(reason)"; the System Log says at START which estimator governs the run and at the first sweep of each
overtone what was published. 36 tests OK. Plan decisions D7–D9.

### Docs — ALGORITHM §7.1 "the published estimator", datalog note, HANDOFF §4, session prompt (2026-09-16, T6)

`ALGORITHM.md` gains §7.1 (model, seeds, window, the gate's three parameters with the measured values, the
fallback and its witnesses, the message fields) and its §9/§10/rebuild list follow the code;
`datalog-quantities-2026-09-10.md` carries the dated note that the impedance datalog changed estimator;
HANDOFF §4 names `core/lorentzian.py`, the B(f) panel and the rewritten fit window; the session prompt
records T1–T6 done and T7 (bench) pending.

### Changed — Impedance Data View: the band is f_r ± Γ of the fit when the fit was published (2026-09-16, T5)

`ui/impedanceDataView.py` reads `get_fit_G_buffer`: fit published → band f_r ± Γ with edges on the measured
curve and "published by the fit, φ, maximum of G at …" in the header; fallback or no fit → the measured
crossings as before, with the fallback's reason. Computes nothing. `tests/test_data_view.py`, 4 tests; 32 in all.

### Changed — the live fit window shows the published estimator and computes nothing (2026-09-16, T4)

`ui/impedanceFitWindow.py` rewritten around the fit the process ships in the G/B message: per overtone the
shipped G, the phase-shifted Lorentzian drawn from the shipped parameters, the published f_res, the maximum
of G (the fallback), the fit window and the residual; a ten-column table of process numbers only, the gate
limits printed from `Constants` beside them. FIT 1, FIT 2, the B and locus panels, R1, L1, masked and the
import of `sweep_data/fit_admittance.py` are gone; `IMPEDANCE_FIT_POINTS` removed. `tests/test_fit_window.py`
with a fake worker (built and fed, not shown: the offscreen segfault of HANDOFF §6). 28 tests OK.

### Changed — the impedance panel shows B(f) under G(f); the admittance locus and its circle overlay are gone (2026-09-16, T3)

`pltGB` → `pltSus`: the lower view of the right-hand dock is the susceptance against the same frequency offset
as G, x-linked, one curve per overtone. `_fit_circle_taubin`, `IMPEDANCE_PANEL_SHOW_FIT` and
`IMPEDANCE_PANEL_FIT_GAMMA` removed. The process ships B as the chain computes it, no baseline removed (D1).
Verified headless (setupUi, module import, 22 tests); the look on the real platform is Marco's check.

### Changed — the acquisition publishes the phase-shifted Lorentzian fit; the fallback is counted and logged (2026-09-16, T2)

`Multiscan.elaborate_multi` → `_publish_resonance()` → `core.lorentzian.publish()`: the datalog's `Frequency_n`
and `Dissipation_n`, the sweep tracker and fields 4–5 of the G/B message carry the fit when it passes the
gate, the maximum of G and the half-height width otherwise. Per-overtone counts of fit/fallback sweeps, a
System Log line on the first sweep and on every change of source with the reason; the G/B message gains the
seed, the fit parameters, the source, the counts and the reason (fields 11–23), read by
`Worker.get_fit_G_buffer()`. Replay of the 45 dumps of 2026-09-11 through the process: 45/45 by the fit,
within 2 Hz of the offline numbers. ⚠️ Datalogs before and after this commit are not comparable: the
frequency moves by +2…+47 Hz in air and +170…+700 Hz in liquid, D by −7…+8 %. `IMPEDANCE_ESTIMATOR = "argmax"`
restores the previous behaviour. `tests/test_publish_process.py`, 8 tests.

### Added — `core/lorentzian.py`: the phase-shifted Lorentzian estimator, its fallback gate and the first versioned tests (2026-09-16, T1 of the plan)

One shipped implementation of the rotated complex Lorentzian on G (Johannsmann eq. 3, real part, five
parameters, LM on a ±3Γ window decimated to 300 points), `accept()` with a reason for every rejection and
`publish()` returning the fit or the fallback (maximum of G, half-height width, untouched). Constants:
`IMPEDANCE_ESTIMATOR = "lorentzian"` (`"argmax"` restores the previous estimator), `PSL_BAND_GAMMA`,
`PSL_MAX_POINTS`, and the gate parameters `PSL_RMS_MAX` 5 %, `PSL_PHI_MAX_DEG` 60, `PSL_GAMMA_RATIO` (0.3, 3.0) —
approved by Marco as parameters of the measurement, to be kept in view. `software/tests/test_lorentzian.py`
(14 tests, `python -m unittest`): synthetic recovery, the argmax bias Γ·tan(φ/2), decimation, the gate, and the
45 dumps of 2026-09-11 reproduced within 0.5 Hz and 0.05°; decimated cost 1–2 ms per overtone. The research
library delegates its G-only fit to the module. ⚠️ Nothing in the process uses it yet (T2). Plan and decisions:
`docs/impedance-analysis/PLAN_psl_live_estimator.md`.

### Docs — the phase-shifted Lorentzian on G closes the liquid frequency excess; block A validation; synthesis (2026-09-14/15)

`research/air-ipa-water-1920-2026-09-11/`: `phase-shifted-lorentzian.md`, `psl-validation.md`,
`synthesis-two-lorentzians.md`, scripts `psl_lib.py`, `phase_shifted_lorentzian.py`, `psl_validation.py`,
`synthesis_figures.py`, `fold_rounding.py`. Johannsmann's rotated complex Lorentzian (Sensors 2021, 21, 3490,
eq. 3) fitted to G alone on the ±3Γ window brings frequency and half-bandwidth onto Kanazawa–Gordon together
on the overtones (Δf/Δf_KG 0.99–1.08, ΔΓ/ΔΓ_KG 0.96–1.09, |Δf|/ΔΓ 0.98–1.08 in water and isopropanol), where
argmax + half height and the symmetric Lorentzian both give a 20–30 % frequency excess. The bias of the
maximum of G is Γ·tan(φ/2) with φ = −8…−28°, verified on 45 sweeps and on synthetic sweeps with known truth;
the result is independent of the chain's smoothing, of a ±5° phase offset and of the fit window. G and B
agree on φ and disagree on f_res, so the joint six-parameter fit is a compromise and the estimator is the fit
on G alone. This **corrects** the 2026-09-11 conclusion below that the excess was not an estimator artefact.
The published estimator is unchanged. Also: the plateau at the fold measured on the raw phase
(`figures/rounding/`, slope at the crossing 5–40 times below its value at ±Γ/2, in the raw samples too).

### Docs — start prompt for the session that takes over the liquid frequency excess (2026-09-11)

`docs/impedance-analysis/SESSION_PROMPT_liquid_frequency_excess.md` (Italian on purpose): state measured on
the two liquid runs, where the data and scripts are and how to run them, the open inventory (the 20–30 %
frequency excess with ΔΓ right, the 0.88 fold threshold sitting on water n = 3, air D doubled between days,
duplicate datalog rows, the circle's θ) and what not to redo. The f_s-estimator
prompt is marked done.

### Docs — second liquid run with sweep dumps: the datalog, the raw phase, the unfolding rules, the four f_s estimators (2026-09-11)

`9e2a480`, `dfbb6fe`: `research/air-ipa-water-1920-2026-09-11/` (board 1920, same sensor as the day before,
TEC 25 °C, air → water → isopropanol, three hand-copied dumps per phase; the dumps are in `data/` as one
7.8 MB compressed archive, `scripts/load_dumps.py` packs and unpacks them byte-exact).
The datalog repeats the 2026-09-10 picture: ΔΓ within ±8 % of Kanazawa–Gordon on n = 3–9, Δf 17–29 % beyond
it. The raw phase shows that in liquid on n ≥ 3 the reading never reaches zero and its minimum is smooth, not
a fold — the process's "no fold" branch is right there, and the two-state 3rd overtone in water is the fold
test sitting on its 0.88 threshold. Always flipping the sign splits the locus into two arcs; always zeroing
the minimum makes |Δf|/ΔΓ worse; the air-measured offset applied in liquid changes it by −0.02…−0.05. None
of the four estimators (argmax, half-height midpoint, Lorentzian, BVD circle) brings |Δf|/ΔΓ to 1: the
circle's 1.0–1.14 rests on a free 25–31° rotation and its fit overlaps the locus poorly. Marco: `argmax`
stays published; the frequency excess is open (⚠️ corrected on 2026-09-15: it is an estimator artefact, see the
entry above). The 2026-09-10 addendum's extrapolation (200–600 Hz from the
air skew) is corrected in place: measured 0.02–0.10 Γ in liquid.

### Docs — start prompt for the dedicated f_s-estimator session on liquid sweeps (2026-09-11)

`docs/impedance-analysis/SESSION_PROMPT_fs_estimators.md` (Italian on purpose, like
`docs/SESSION_PROMPT.md`): the text to paste as the first message of the analysis session that takes
the water / isopropanol dumps of 2026-09-11 and measures which estimator — `argmax`, half-height
midpoint, Lorentzian fit, BVD circle fit — brings |Δf|/ΔΓ towards 1 on overtones 3–9. Analysis only; the published
estimator changes afterwards, if at all, on Marco's ok.

### Docs — three f_s estimators on the same exact G, in air (2026-09-10)

`04422c0`, addendum to `research/air-ipa-water-1920-2026-09-10/README.md` plus `scripts/fs_estimators.py`.
On the five air sweeps the half-height midpoint and the Lorentzian fit both fall 0.25–0.33 Γ **below**
the `argmax` the datalog publishes (−12 to −42 Hz from n = 1 to 9): the G peak is skewed with its tail
to the right. Scaled to the liquid Γ that is 200–600 Hz, the size of the Kanazawa–Gordon overshoot in
the entry below — consistent, not yet confirmed: liquid dumps are needed. `fit_admittance.py`'s `gamma`
is the full width at half height (2Γ, ratio 2.04 → 1.85 with n), so its D = gamma/fs already equals
2Γ/f. The BVD circle fit stays a candidate for the liquid comparison (Marco, 2026-09-11).

### Docs — air → isopropanol → water on board 1920, both datalogs against Kanazawa–Gordon (2026-09-10)

`research/air-ipa-water-1920-2026-09-10/`: the first run with `DATALOG_AMPLITUDE_TOO`, analysed with the
official test-report pipeline (its functions, short-run parameters) plus a Kanazawa–Gordon comparison
at 25 °C. ΔΓ from this branch's D agrees with the theory within ±8 percent on overtones 3–9 in both
liquids (fundamental 18–28 percent high, the same excess it shows in air); the frequency from the
maximum of G overshoots by 22–31 percent on the overtones (|Δf|/ΔΓ = 1.2–1.35 where a Newtonian liquid
gives 1.0 — the `argmax` estimator on a broad skewed peak, to test against the half-height midpoint and
the BVD fit); main's amplitude maximum moves up to 2× the theory at n = 9. Raw datalogs and scripts
tracked with the report. Also found: 34 of 175 datalog rows are exact duplicates written in bursts of
five within a millisecond.

### Added — a second datalog with main's quantities, for the comparison test (2026-09-10)

`817f847`. `Constants.DATALOG_AMPLITUDE_TOO = True` (this branch only, a test tool): every multiscan
datalog row is written twice, same sweep and instant — `<ts>_multi.csv` with this branch's pair
(max of the exact G; D = 2Γ/f in ppm) and `<ts>_multi_amplitude.csv` with exactly main's (max of the
fitted amplitude; width at −0.3 dB / 1e6), main's header. The amplitude pair comes from the
`find_peak_and_band` call the process already makes and travels as the third element of the F and
D messages: no new queue. ⚠️ The two Dissipation columns are different physical quantities — see the
Docs entry below before comparing them.

### Docs — what the two datalogs actually record, before adding the comparison file (2026-09-10)

`docs/impedance-analysis/datalog-quantities-2026-09-10.md`. Both chains reproduced offline on
today's dump with the processes' own functions, five figures. Two corrections to the plan for the
second datalog: `main`'s Dissipation column is the **full width at −0.3 dB below the amplitude
maximum, / 1e6** — not a half width; and the two Frequency columns are two estimators (maximum of
the fitted amplitude vs maximum of the exact G), 2–18 Hz apart on this crystal in air. The D column
of this branch (2Γ/f, Γ at half height of G) and `main`'s width are different physical quantities
with no constant between them.

### Carried from `main` — Tools → PID Control, and config.txt as the PID memory (2026-09-08)

`6d78f5f`, `d27830e`, `bff2818`, cherry-picked as `6a39be7`, `23eda86`, `8ec8a5d`, all clean. The
TEC controller's cycling time and P/I/D shares, hidden in the sidebar since the redesign, come back
in their own window (`ui/pidControlDialog.py`), between Peak Data View and this branch's Conductance
Data / Impedance Fit entries. Set PID has two paths: in Standby the GUI sends and **reads back**
`C? P? I? D?`, showing what the controller reports; during an acquisition it writes `config.txt`
and the process forwards what changed at its next sweep, now printing `PID sent to the controller:
P600` for each parameter — `Multiscan.py` and `Serial.py` used to do that in silence, including the
four defaults that leave at the first sweep of every START.

The PID rows of `config.txt` survive STOP and restart (`_reset_temperature_config` replaces the
full-default rewrite in `stop()` and `__init__`; TEC Reset still resets everything), and on connect
the controller is aligned to the file, software → machine, because the MTD415T is volatile and
returns to its factory values at every power cycle. One log line with the numbers each time.
Bench-tested on `main` on 2026-09-08, multiscan and single mode, seven points, all passed; the
detail is in `main`'s HANDOFF §3 "PID Control, and why config.txt is the memory".

Verified here after the cherry-pick: every touched file compiles, the app imports headless, the
menu order is the expected one, both processes carry the four log lines, and the connect-time
alignment on a fake factory controller sends `C50 P500 I50 D300` and reads back "match".

Followed by `0f21919` (Read PID: shows what the controller holds, does not save), cherry-picked clean;
compiles and imports here.

And by `d5d2457` as `01ea6f8`: the acquisition process's lines reach the System Log through a
message queue (`ParserProcess.add_message` / `Worker.consume_queue_message`), since `LogStream`
mirrors the GUI process only. ⚠️ Conflicted here in `worker.py` and `Parser.py`, where this branch
already adds its own `data_queue_GB_multi` for the impedance panel: resolved keeping both, G/B queue
first and message queue last, both optional keyword parameters. Verified: the parser takes 13 queues,
G/B data and a message each land in their own queue, the consumer prints the line, the app imports.

And by `7bdaa8f` as the next commit: Read PID works during a measurement, answered by the acquisition
process between sweeps through `ParserProcess.pid_read_request` / `add_pid` and the shared
`common/pidQuery.read_pid()`. One conflict, again the parser call in `worker.py`: resolved as G/B,
message, PID queue in that order (14 queues). Verified: signature order, request taken once, an
answer reaches the worker, both processes take the request, the app imports.

And the fix `7a7f1b3`, clean: T SET no longer overwrites the PID rows of `config.txt` with the hidden
sidebar widgets (it sent P1000 I200 D100 after a T SET during a run). Verified here: a T SET at
20.0 leaves rows 1–4 and 6 as they were.

And `53487f7`, clean: TEC OFF no longer resets the set-point spin box to 25 °C while file and
controller still hold the set-point in force.

And `5dab81d`, clean: PID Control layout, Set PID filled accent on the left and stretching, Read PID
fixed on the right.

And `51034e8` as `43483b7`, clean: the hidden sidebar PID widgets (`tab_2`) and the three functions
only they used are removed; `_Temperature_PID_Setting_isEnabled` is now `_Temperature_Setting_isEnabled`.
Verified here: setupUi builds, no leftover name in the tree.

And `77575b0` as `2fe6e1b`, clean: Tec Current is a themed auxiliary view (`ui/tecCurrentView.py`),
built like Raw Data View and Peak Data View, one instance, closed with the main window; the four
update blocks in `_update_plot` collapse into `_update_tec_current_view()`. Verified here: compiles,
the dialog builds and updates, the main window imports.

And `b42e9a9` as `2e1e10f` (Tec Current follows a theme change while open) and `012b843` as `54b2459`
(Raw Data View shows the one overtone a single-frequency run interrogates: `SerialProcess` ships its
sweep into that overtone's slot, the view hides the tab bar and selects it), both clean. Verified here
with the same headless script as on `main`: slot fill, F1..F9 mapping, tab selection and fit.

And `3116187` as `9ee760a`, clean: Raw Data View follows a theme change while open (`apply_theme()` on
every tab; the main window's theme hook walks the open views). Verified here: after switching to
light the tabs' background and sample brush equal the palette, the app imports.

And `ed71499`, clean: Peak Data View and Datalog View follow a theme change too (Peak Data View redraws its
last data set in the new colours). Verified here: both repaint to the light background, the app imports.

And `9169e64`, clean: Peak Data View pans ten times faster -- its downsampling was never on (`auto=True`
missing, and bare ScatterPlotItems break pyqtgraph 0.11's setting loop); every point item is now a
PlotDataItem in symbol mode. Verified here with the same headless script as on `main`.

And `4abe377`, clean: the point budget (`AUTO_DOWNSAMPLE_FACTOR` = 1, one min and one max per pixel) and the
`OPENQCM_PLOT_DEBUG=1` per-view-change report. Verified here: full span render 14 ms, pan 44 ms.

And `8a4d25e`, clean: TEC Reset clears the error register (Enable pin toggle, data sheet 6.3) and writes
nothing to config.txt; the controller keeps set-point and PID through it, so does the file.

And `0b3e77c`, clean: during a measurement TEC Reset is run by the acquisition process between two sweeps
(`tec_reset_request`, `common/tecReset.py`) and reported in the System Log; every X the process
forwards from the config flag is logged. Verified here: request taken once, both processes wired, the
app imports.

And `2e313b7` + `e863a24`, clean: the MTD415T error table has one name per bit (bits 13/14 were mislabelled),
and the controller's errors reach the System Log on change through `common/tecStatus.py`, one line
when an error appears and one when it clears, instead of a console print per sweep. Verified here:
16 entries, bit 2 and bit 13 decode right, no old print left in either process.

And `3cefc79`, clean: START no longer fails with "Too many open files" -- the app raises its own
descriptor limit at start-up, `start()` closes the previous Worker before building the new one, and
the count is printed on START and STOP. Found on this worktree (terminal limit 256, 15 queues here).
Verified here: `Worker.close()` releases 15 queues, is_running() stays False, the app imports.

And `34f8388`, clean: `close()` joins the two processes first, otherwise the un-joined parser kept the
queues' semaphores (bench: 97 descriptors before the second START instead of ~15). Verified here with
the same headless script: a started-and-stopped parser, 93 -> 6 after close().

And `dcbac95`, clean: a TEC controller error locks ON/OFF and T SET until the register is clear again;
RESET cannot be pressed twice in flight; from Standby the button reads the register back with E?.
Verified here: the register rides in both processes' status message, the lock method is present.

And `43f4590`, clean: the lock survives STOP (re-applied after the card's idle redraw) and starts from the
device on connect (one E?). Found on this worktree: after STOP the card went idle with RESET grey while
the latch-up still stood.

### Carried from `main` — the legacy sweep-file viewer is imported lazily (2026-09-07)

`b38664e`, cherry-picked as `66cce65`. `mainWindow.py` imported `sweep_data/plot_sweep_spline` and
`util/embedding_in_qt_sgskip.ApplicationWindow` at module level for a Tools entry that is hidden
whenever the sweep dump is off. The first now lives inside `_raw_data_plot()`; the second was dead
and is gone.

Followed on this branch by `857e518`, which did the same for its two dependencies of its own on that
package (bench-verified 2026-09-10: Tools → Conductance Data opens its matplotlib figure with the dump
on; the figures are never closed and accumulate — "Figure 13" — which is one more reason the dump
viewers are development tools slated for removal): `plot_conductance` (Tools → Conductance Data, matplotlib and tkinter with it) is imported
inside `_conductance_data_plot()`, and `ui/impedanceFitWindow.py` loads `sweep_data/fit_admittance.py`
on the first `ImpedanceFitWindow()` instead of at import. `sweep_data/` is now optional in a release
tree here as well. Measured headless after both: matplotlib in `sys.modules` True → False, tkinter
True → False, import time 1.87 s → 1.56 s; with the package moved away the app imports and the fit
window reports "offline fit module missing".

### Docs — Open/Short/Load characterisation, and the proof that OSL is the wrong tool for roundness (2026-09-07)

Three known terminations were swept in place of the sensor on a 125 MHz board (1–51 MHz, 100 001
points): open, short, 50 Ω. Written up in `HANDOFF.md` and in the dataset's own README; the raw
files are **untracked** in `research/osl-125MHz-2026-09-03/` and are the only copy.

- ⚠️ **No linear one-port calibration can change the roundness of the admittance locus.** The error
  model is bilinear, a Möbius transformation, and Möbius transformations map circles to circles: the
  circle-fit residual is **invariant** under any OSL. Measured on this board's crystal sweeps,
  **9.67 % before and 9.74 % after**. The 6–15 % out-of-round on this front end is therefore not a
  linear error network, and OSL must not be re-proposed as the fix for it.
- **The phase error is a pure delay** — 0.76 ns (short) and 1.10 ns (load50), residual **0.57° and
  0.52° rms over 48 MHz**. ⚠️ This retires an earlier conclusion in the same session that the group
  delay was not constant: that was read off **five** points, and 100 001 disagree. De-rotating moves
  `f_r` by ≤20 Hz and the residual by <2 %.
- Magnitude reads **6–11 % low** (a 50 Ω resistor reconstructs as 41–43 Ω); the accompanying
  reactance is the delay, the error on the real part is unexplained.
- What OSL *would* change is absolute values: Γ up 10–50 %, `R_m` = 52/21/35/58/110 Ω. ⚠️ Nothing in
  these three files can say which Γ is right — that needs a **fourth standard inside the operating
  range** (a few pF, or 1–10 kΩ). **Parked by Marco pending that.**
- ⚠️ The acquisition hook, `OPENQCM_CAL_DUMP` in `common/sweepDump.py` plus a call in
  `processors/Calibration.py`, is **in the working tree and uncommitted**.

### Docs — the two sweep-dump families are not on the same scale (2026-09-07)

`DATA_FORMAT_sweep_data.md` documented `<n>.txt` and `g<n>.txt` in separate sections and never
stated the relation between them. Now it does, verified over all 18001 points of a real pair with
maximum error exactly `0.00e+00`:

```
(0.9 + col2_of_<n>.txt * 0.030) - 0.610692  ==  col2_of_g<n>.txt
 0.9 + col3_of_<n>.txt * 0.010              ==  col3_of_g<n>.txt
```

⚠️ **`g<n>.txt` is already attenuator-compensated by `_Vmag_bit_mag`; `<n>.txt` and `cal_*.txt` are
not.** Compensating twice puts the crystal at 10.4× its true impedance — above an open circuit.
That happened on real data this month: the resonance appeared at +22…+56 dB and was read as
"beyond the AD8302's ±30 dB range". On the correct scale it is ~+5 dB at resonance, +34 dB off it,
**inside** the range. The repository has exactly two conventions and the document now names which
files use which.

### Changed — the phase fold is decided by the depth of the peak, not by a threshold in degrees (2026-09-03)

`_phase_offset_fold` decided whether the phase folds by testing `min(r)` against
`FOLD_THRESHOLD_DEG_G = 5.0`. ⚠️ **That number cannot answer the question it was asked.** §4.2 of
`ALGORITHM.md` states `min(r) = −δ` at the vertex: it measures the channel **offset**, not whether
the argument crossed zero. The two coincide only while δ happens to be near zero.

- ⚠️ **And δ is not near zero, nor constant.** Measured on one in-specification board, in air, the
  phase baseline falls from **86.2° at the fundamental to 57.8° at the 9th** while δ ranges from
  **−0.90° to +6.67°**. An absolute threshold in degrees is being compared against a reference that
  moves by 28° across the overtones of a single sweep set.
- `_phase_fold_decision()` asks the question that has a physical answer. The AD8302 maps **1.8 V to
  0°** and **0.9 V to 90°**; off resonance the `C0` branch holds the reading near 90°, and the sign
  flips where it reaches **zero** — the peak of `V_PHS`, not 90°. The test is whether the peak gets
  there, normalised by the sweep's own excursion: `depth = (baseline − min) / baseline`, one when
  the phase reaches 0° exactly, more when it overshoots.
- Measured in air, 125 MHz board: depths **1.049 / 1.046 / 1.096 / 1.102 / 0.984**, peak
  0.14–0.42 Γ from the conductance resonance, circle residual 1.5–6.0 % of the radius. The frozen
  water reference from the old board gives 0.985. The documented isopropanol minima of 12–44°
  project to 0.48–0.86.
- `PHASE_FOLD_DEPTH_MIN = 0.88`, ⚠️ deliberately **not** the midpoint: the fold side is measured and
  the no-fold side is projected from files that no longer exist, so the measured side gets the
  wider margin.
- ⚠️ **The peak must BE the resonance**, within `PHASE_FOLD_PEAK_MAX_GAMMA`. A sweep can carry a
  spur that a bare `argmax` would latch onto; a synthetic spike 154 Γ from resonance is rejected.
- ⚠️ **Roundness is not the judge**, and that is deliberate: the note above `_phase_offset_fold`
  records an estimator reverted for buying roundness at the cost of the trajectory. *A continuous
  trajectory is not negotiable; roundness is a diagnostic.* The circle residual and the largest step
  in B are computed **for the log** so the bench can see whether the decision produced a circle;
  they decide nothing.
- `_fold_latched()` requires two consecutive sweeps to agree before the decision changes. Verified
  against an alternating sequence: six alternating sweeps do not move it, two agreeing ones do.
- **Compatibility, measured rather than argued.** On the in-specification board the old threshold
  and the new criterion give the **same answer on all five overtones**. The change removes a latent
  fragility — a criterion resting on a moving reference — without moving a single decision on
  hardware where the old one was right.
- The log prints the numbers behind the verdict, and is keyed on the **decision** as well as on a
  drift in δ past `PHASE_OFFSET_LOG_DEG`. Keying it on δ alone would hide a decision that flipped
  while δ barely moved; keying it on δ rounded to a tenth made one overtone reprint every sweep.
- ⚠️ **The damped-load branch is NOT validated.** Every sweep available comes out "fold", so nothing
  exercises the case where the answer must be "no fold" — the isopropanol run that did no longer
  exists. `Constants.PHASE_FOLD_BY_PEAK_DEPTH = False` restores the threshold exactly.
- The sweeps behind every number are in `research/board-125MHz-air-2026-09-03/`, saved outside
  `sweep_data/` on purpose.

### Fixed — the half-height markers sat on the floor of the plot (2026-09-02)

Two unit mismatches at once, and they compounded. `GBand.half_level` is `baseline + half` on the
**raw conductance in siemens**; what the panel receives is `(G − baseline) × 1000` — **millisiemens,
baseline removed**. Sending the raw level put the markers at **0.0134 on an axis reaching 26.85**,
which is **0.36 % of the plot height**: flat on the axis, invisible, and the header read
`G max 26.85 S | half 0.01341 S`, a pair that cannot both be true.

- `_shipped_half_level()` converts once, where the units are known — in `elaborate_multi`, which is
  the only place that knows both the ×1000 and the baseline it subtracted. The baseline is now kept
  in a name instead of being computed inline and discarded.
- The view's axes said **S** while the numbers were milli. Both are now labelled **mS**, as is the
  header. That mislabelling is what made 0.0134 look plausible rather than absurd.
- Measured end to end on a skewed peak in realistic units: the marker height goes from **0.36 %** to
  **50 %** of the plot span, and both markers intercept the drawn curve to within 0.05 mS.

### Fixed — the drawn band was a symmetric guess, not the measured one (2026-09-02)

Impedance Data View drew `f_r ∓ Γ`. The two half-height crossings Γ is measured from are **not**
symmetric about `f_r` — the peak is skewed by the residual C0 branch, which is the whole reason the
measurement went two-sided in July — so the markers sat off the half height even though the number
was right. On a real fundamental in air: **16.5 S and 10.2 S against a half height of 13.49 S**.

- `_half_bandwidth_G_exact` now returns a `GBand(bandwidth, f_left, f_right, half_level)` instead of
  a bare float. It already computed all four; three were discarded. **`bandwidth` is unchanged**, so
  no published value moves.
- The crossings and the half-height level (in raw G units — the search runs on the baseline-
  subtracted curve, so the level has to carry the baseline back) travel as three trailing fields on
  the GB message. ⚠️ The consumer's `len(data) > N` guards already existed for exactly this, and an
  8-field payload from an older producer still works: verified, the crossings stay NaN.
- The view draws the measured crossings and a dotted line at the half height, so the construction
  can be checked by eye. Where a side has no crossing in the window — damped loads, where Γ reaches
  kilohertz and the window is sized for air — that side alone falls back to `f_r ∓ Γ` and the header
  says which.
- Verified on a peak with two deliberately different half-widths (90 Hz left, 42 Hz right, so the
  crossings are known analytically): Γ comes out **65.7 Hz** against the exact 66.0, the crossings
  land within 0.3 Hz, and the markers sit on the half-height line to 1e-9. The old symmetric drawing
  on the same curve gives **17.59 S and 7.82 S against 13.54** — the shape of the reported symptom.
- ⚠️ A malformed band buffer now degrades to "no crossings" instead of aborting the whole pane
  update. Letting it escape to the outer handler blanked G and B as well, message included.

### Added — Tools > Impedance Data View (2026-09-02)

`ui/impedanceDataView.py`, a live view of the two impedance spectra, one tab per overtone, built to
the same rules as Raw Data View — it **pulls** on a 300 ms timer of its own, it re-resolves the
worker on every tick, it reads **memory only**, and a closed dialog costs nothing because the timer
stops. Sits in Tools directly under Raw Data View.

- **Top panel: conductance G**, with the published peak and band drawn on it — a diamond at `f_r`
  and two markers at `f_r ∓ Γ`, plus the shaded region between them.
- **Bottom panel: susceptance B**, X axis linked to the conductance.
- The header line carries `f_r`, `Γ`, `D = 2Γ/f_r` in ppm and `G max`, so the window agrees with the
  dissipation panel by construction.

⚠️ **It computes nothing, and that is the point.** Raw Data View re-runs the fit in the GUI thread
and has to be careful to use the very parameters the acquisition used; this one reads
`get_G_exact_buffer` / `get_B_exact_buffer` / `get_F_G_values_buffer` and the published
`get_fr_G_buffer` / `get_gamma_G_buffer` — the same arrays the live impedance panel draws — so it
*cannot* disagree with the instrument. The module imports neither `core.resonance` nor anything from
`processors`, and a test asserts it. Do not add a local inversion of the divider here.

⚠️ **`f_r ∓ Γ` is deliberately symmetric while the two real half-height crossings are not.** Γ is
published as their average and the crossings themselves are not published, so drawing them would
mean re-deriving them. The marker *heights* are read off the measured curve at those two
frequencies, which is a lookup rather than a second measurement — verified on a synthetic Lorentzian,
where they land at 0.00165 S against a peak of 0.0033 S, i.e. exactly half height.

- A band wider than the acquired window — which happens on damped loads, the window being sized for
  air — is called out in the header instead of being drawn pinned to the end of the array.

### Fixed — the dissipation cards read 10⁶ times the curve above them (2026-09-02)

`_update_indicator_D` and `_update_indicator_D_single` multiplied the value by `1e6` before printing
it. That was right only while the buffers held Γ in **MHz**, where it produced Hz. Since the pipeline
publishes D in units of 10⁻⁶ the same multiplication printed **26173228.8** on the card while the
curve directly above it drew **26.21** — and, with the panel switched to Γ, **65466132.9** against
65.5 Hz.

- Both indicators now share `_diss_indicator_text`, which formats the value handed to it — the
  **same array the curve is drawn from**, already converted and already n-scaled — with no factor at
  all: two decimals in ppm for D, one in Hz for Γ.
- ⚠️ The factor must not come back. A card that disagrees with its own plot is the defect this file
  keeps producing, and the docstring now says why the multiplication existed and why it is wrong.
- The two panels are the same measurement seen two ways, and now visibly so: Γ = 65.47 Hz at
  f_res = 5 MHz is D = 2Γ/f_res = **26.19 ppm**, which is what the other panel shows. Q ≈ 38 200,
  against the air validation figure of Γ = 62.8 Hz (D = 25.1 ppm) at the fundamental.

### Added — the dissipation panel chooses its quantity, and N-SCALE follows (2026-09-02)

A selector on the dissipation readout card switches the panel between **D (10⁻⁶)** and **Γ (Hz)**.
It answers the question the previous entry left open, because the right n-scaling depends on which
of the two is on screen:

| shown | N-SCALE off | N-SCALE on |
|---|---|---|
| frequency | ÷1 | **÷n** |
| Γ (Hz) | ÷1 | **÷n** |
| D (10⁻⁶) | ÷1 | **÷1, never** |

`D_n = 2Γ_n/(n f₀)` already carries the overtone scaling through the resonance frequency; dividing
again would give `2Γ/(n²f₀)`. `ΔΓ/n = (f₀/2)ΔD` is Johannsmann's Eq. (12). The rule is written out in
`research/qcm_overtone_normalization_note.md`.

- **The buffers and the datalog never change.** `Dissipation_n` is D whatever the screen shows — a
  log that depended on a combo box would be unreadable a week later. Γ is recovered at draw time,
  exactly, as `Γ[Hz] = D[ppm]·1e-6·f_res/2`, from the resonance frequency measured in the same
  sweep. No new queue, no worker plumbing.
- ⚠️ **With SET REF the reference is converted on its own terms and subtracted after.** Converting
  `D − D_ref` instead scales a *difference* by `f_res` and is wrong by `D_ref·(f − f_ref)/2`.
  Measured: **0.0013 Hz** for `D_ref` = 25.1 ppm over a 100 Hz shift, **0.97 Hz** for a liquid
  reference of 387 ppm over 5 kHz, against a Γ of order a kilohertz. Small, never zero.
- The axis caption and the card title follow the selector, and the caption only says `/ n` when the
  panel is actually divided — with D selected and N-SCALE on it does not, because it is not.
- The Δ cursor follows too: `ΔD … ppm` or `ΔΓ … Hz`.
- `_nscaled`/`_nscale_div` now take the channel they are scaling. Frequency is untouched in every
  combination: `Δf/n` is the standard normalisation and stays right.

### Changed — ⚠️ MEASURED VALUES — the dissipation is now D, as Johannsmann defines it (2026-09-02)

`Dissipation_n` used to hold `half_bandwidth/1e6`: **Γ itself** — a *half width*, dimensional, in
MHz — under a column named *Dissipation* and a panel labelled *ppm*. It now holds the **dissipation
factor**

```
D = Q⁻¹ = 2·Γ / f_res          published as D·1e6, i.e. in units of 10⁻⁶
```

following Johannsmann, Langhoff & Leppin, *Sensors* **2021**, 21, 3490, §2 (CC BY 4.0; the
transcribed sections are in `research/files_johannsmann_sensors-21-03490/`). Γ is unchanged and was
never wrong — it is exactly the paper's *half bandwidth at half height*, Eq. (8) — it simply is not
D. The panel's *ppm* label becomes correct without being touched.

- ⚠️ **No single constant rescales an old datalog.** The factor is `2e12/f_res`, so it depends on
  the overtone: **×400 000** at the fundamental, ×133 333, ×80 000, ×57 142, **×44 444** at the 9th.
- ⚠️ **This reconciles the instrument with its own validation.** The air/isopropanol tables further
  down this file were already written in D. Read back as `2Γ/f_res` they give Γ = 62.8 Hz at the
  fundamental in air and 2542 Hz at the 9th in isopropanol — which is what `HANDOFF.md` records
  independently ("isopropanol Γ reaches 2.5 kHz"; the 62 Hz band inside an 18 kHz span). Fed back
  through `parameters_finder_impedance_exact` and the new formula they return **25.12 / 5.60 / 5.40
  / 4.90 / 5.60** against the table's 25.1 / 5.6 / 5.4 / 4.9 / 5.6. The published column was not the
  quantity the instrument had been validated against.
- Verified against the paper's own conversion, Eq. (12) `ΔΓ/n = (f₀/2)·ΔD`: raising Γ by 2.5·n Hz on
  overtone n moves D by **+0.995 ppm** on n = 1, 3 and 9 alike. The missing 0.5 % is the documented
  liquid baseline bias, not the conversion.
- The Δ cursor drops its `×1e6`: the curve is already in ppm. ⚠️ **That line now differs from
  `main` deliberately** — there the curve is a bandwidth in MHz and the factor turns it into Hz —
  and must not be reconciled by a cherry-pick, like `_nscale_div` beside it.
- ⚠️ **`main` is not converted and must not be.** Its column is the *full width at −0.3 dB of the
  baseline-corrected magnitude*: another curve, another threshold, not a half width at half height,
  so `2Γ/f_res` cannot be formed from it. The two branches stay incomparable on that column — now
  for a reason of kind rather than of scale.
- ~~Open: N-SCALE~~ — **settled the same week**, see the entry above this one.
- Full reasoning, with the cross-checks: `docs/impedance-analysis/ALGORITHM.md` §9.

### Docs — the board number is 1900 here too (2026-08-31)

`OPENQCM_SERIALNUMBER` is **1900** (series 19, unit 00) in both worktrees. It arrived on this branch
with the `0.1.5c` cherry-pick, which is to say inside a commit about stopping a sweep — that commit
staged the whole firmware directory and says nothing about the number. The SESSION_PROMPT item
warning that the two worktrees diverge is therefore wrong and is removed.

### Carried from `main` — firmware 0.1.5c stops a sweep (2026-08-31)

`b79b066`. The board sweeps once per command and reads serial only at the top of `loop()`, so after
a Stop it kept sending for the rest of the sweep — about 1.8 s per overtone — and a question asked
in that window came back answered with `amplitude;phase` data, which the firmware check reported as
*Please update firmware version*.

New firmware pair `0.1.5c`, the `0.1.5b` one kept: `'Q'` ends the sweep in progress at the next
whole sample. ⚠️ It also gets a top-level no-op branch, because anything unrecognised falls into the
sweep parser where `atol("Q")` is 0 and the board starts a scan from 0 Hz.

Host: `_drain_serial()` waits for silence before every query, `_reacquire_serial_lock` sends `'Q'`
to a firmware that knows it, and `_board_busy()` reports a busy board as busy instead of as an old
one. A finished peak detection now gives the port back — its completion path never went through
`stop()`.

Verified here after the cherry-pick: both 0.1.5c sketches compile, `Constants.FW_VERSION` is
`0.1.5c`, the app imports.

### Carried from `main` — the device queries come back in standby (2026-08-31)

`24be1c2`. After a Stop or a finished peak detection the two Tools entries stayed greyed out, so
neither the firmware version nor the board number could be asked for again without reconnecting.

⚠️ `stop()` calls `_enable_ui` **before** `worker.stop()` and a second before
`_reacquire_serial_lock()`, so the menu state it computed was out of date. The refresh moves into
`_reacquire_serial_lock()`, where every path that regains the port ends. ⚠️ And `_serial_connected`
was the wrong test: `start()` hands the port over by **closing the handle without dropping the
reference**. `_can_query_device()` asks whether the handle is open and the worker idle, and drives
both the menu and the two guards.

Verified here after the cherry-pick across the six lifecycle states, and the app imports.

### Carried from `main` — disabled menu entries look disabled (2026-08-31)

`b9d1398`. The two device queries were unclickable and still painted like every other entry.
⚠️ Once a style sheet sets a colour on `QMenu`, Qt stops applying its own disabled palette to the
items, so `QMenu::item:disabled` has to be written out; `QMenu::item:selected:disabled` goes with it
so the highlight stops following the cursor over an entry that would do nothing. Applies to every
menu in the application.

### Carried from `main` — the device queries need an open port (2026-08-31)

`ff90b6b`. *Check Firmware Version* and *Check Board Serial Number* talk to the board over the
persistent handle. ⚠️ Disconnected, the firmware query ran anyway and came back empty, which that
code reads as "no firmware information" and answers with *Please update firmware version* — a closed
port reported as an out-of-date board.

Both entries are greyed out unless the port is open and the acquisition idle (while a measurement
runs the child process owns the port), and `get_firmware_version` gets the not-connected guard the
serial-number query already had. The runtime guards stay in both: a shortcut can reach a menu item,
and the automatic query on connect never goes through the menu.

Verified here after the cherry-pick on the three states, and the app imports.

### Carried from `main` — a board reply is its first non-empty line (2026-08-31)

`7a92f6d`. The firmware check kept raising the update warning on the prototype board even after the
`-TEST` version was accepted, and the cause was upstream of the comparison: the reply was parsed
with `rstrip('\r\n')`, which strips only the **trailing** terminator, so a leading blank line
survived and `'\r\n0.1.5b-TEST\r\n'` compared as `'\r\n0.1.5b-TEST'`.

`_first_reply_line()` is the single parsing rule now, for the firmware version and for the
identification number — the second already read replies this way, which is why that path never
showed the fault. ⚠️ The branches that raise the warning printed nothing, so a wrong answer and no
answer were indistinguishable; both log the raw reply now.

Verified here after the cherry-pick: `'0.1.5b-TEST\r\n'` and `'\r\n0.1.5b-TEST\r\n'` both parse
and pass, `'0.1.5a'` and `''` do not.

### Carried from `main` — the firmware check accepts the prototype build (2026-08-31)

`b890039`, code applied clean; only the changelog conflicted and the branch keeps its own. The
no-TEC board answers `0.1.5b-TEST` and the check was exact string equality, so it raised the
firmware-update warning on every connect — on a firmware that speaks the whole protocol, `'S'`
included.

The rule is now `_firmware_is_current()`, one function instead of the four copies it had in
`get_firmware_version`. ⚠️ `Constants.accept_test_firmware` is a **development switch, to set to
`False` before a production build**: a shipped instrument must not accept a prototype firmware
without saying so.

Verified here after the cherry-pick, on both positions: on, `0.1.5b` and `0.1.5b-TEST` pass and
`0.1.5a` does not; off, only `0.1.5b` passes. App imports.

### Carried from `main` — the menu bar is homologous with Q-1 v3.0 (2026-08-31)

`9ec5f2e`. One conflict, in `Tools`, and it is the good kind: `main` added *Check Firmware Version*
below a separator while this branch had already added *Conductance Data* and *Impedance Fit (live)*.
Resolved by keeping both — the branch's two impedance views join the viewer group, the firmware
check stays below the separator where Q-1 puts it. The two documentation files conflicted as usual
and the branch keeps its own.

`View` is reordered to Q-1's shape (panels, plot toggles, separator, Theme), `Help` becomes
*Website* · *Email Support* ― *Check for Updates…* ― *About*, and no objectName changed anywhere.

Verified here after the cherry-pick, dumping the menu tree at runtime:

```
Tools -> Raw Data View · Peak Data View · Raw Data (from sweep files) ·
         Conductance Data · Impedance Fit (live) · Tec Current ―
         Check Firmware Version
```

⚠️ The branch's two impedance entries have no Q-1 counterpart and are not meant to acquire one: they
sit with the viewers, which is where Q-1's grammar puts a view.

### Reverted — the overtone chips keep their 3 px gap (2026-08-28)

`847e87a` carried over, code only. Closing the gap bought 2 px of chip and was not worth how five
touching pills looked. Verified here after the revert: spacing 3, chips 50 / 64 / 78 at rows of
260 / 330 / 400, app imports.

This closes the overtone-chip work for now. The row is back exactly as it was this morning, and
everything the day's attempts measured is on `main` in HANDOFF §3.

### Carried from `main` — no gap between the overtone chips (2026-08-28)

`e247885`, code applied clean. `horizontalLayout_2` goes from 3 px of spacing to 0: the five chips
split whatever the row does not spend, so the four gaps were costing 2.4 px per chip. Verified here
after the cherry-pick: chips 52 / 60 / 66 / 80 at rows of 260 / 300 / 330 / 400, against 50 / 58 /
64 / 78 before, and the app imports.

That exhausts the row. What is left is the cards' margins and the sidebar width itself:
`chip = (sidebar - 48) / 5`.

### Reverted — the overtone chips stretch again (2026-08-28)

`ea105f8` carried over, code only; the documentation files conflicted as usual and the branch keeps
its own. Pinning the chips (`6949237`, widened in `15694d4`) is undone: they share the sidebar's
width again — 50 px at a 260 px row, 64 at 330, 78 at 400, gaps fixed at 3 — and `sidebarPane`'s
maximum is back to 400.

It worked mechanically and was rejected on looks: at a wide sidebar five fixed chips separated by
80 px read as five islands. Second attempt on this branch, second revert; the first was `f995a8e`.
What both attempts established is on `main` in HANDOFF §3, "The overtone chips, and why they still
stretch" — the style-sheet `min-width: 0px` that defeats `setFixedWidth`, the `5*W + 12 <= row`
rule, the sidebar's 48 px inset, the five-to-one cost of chip width against the container minimum,
and the variant nobody has tried yet: chips packed left behind a single trailing spacer.

Verified here after the revert: chips back to stretching on both themes, row minimum 387, container
minimum 435, app imports.

### Carried from `main` — the chips are 72 px wide (2026-08-28)

`e70af23`, code applied clean; the two documentation files conflicted, as they always do here, and
the branch keeps its own. `OVERTONE_CHIP_WIDTH` goes 64 → **72** and `sidebarPane`'s maximum
400 → **520**.

⚠️ **The second half is not optional.** The width is honoured only while `5*W + 12` fits the row:
72 px per chip needs a 372 px row, and behind a 400 px pane maximum the layout squeezed them
straight back down — raising the constant alone changed nothing on screen. Verified here after the
cherry-pick: chips 72 with gaps 3 and 20 at rows of 372 and 440, still 64 at 330 and 48 at 250.

⚠️ **520 is a maximum, not a default.** `mainSplitter.setSizes([280, 700, 380])` is unchanged, so
the sidebar opens at 280 px — a ~232 px row, chips at ~44 — and has to be dragged wider before the
72 px shows. The container's minimum is `row minimum + 48`, measured, so a sidebar of **420 px** is
what it takes to see them at full width without dragging.

### Carried from `main` — the overtone chips stop stretching (2026-08-28)

`1347bae`, applied clean. Each chip is pinned at 64 px with a **`Fixed`** size policy and a stretch
sits between one chip and the next, so widening the sidebar buys **spacing** rather than five wider
buttons. Verified here after the cherry-pick, on both themes, by driving the row layout directly:
chips 64 px with gaps of 3 / 15 / 25 / 35 at rows of 330 / 380 / 420 / 460, and the app imports.

⚠️ Pinning these was tried on this branch before (`22c7bff`, `22c249e`) and reverted in `f995a8e`.
What sank it was `setFixedWidth` on its own: `theme.qss` carries `min-width: 0px` on the chip rule
and a style-sheet min-width beats the widget's own minimum, so the layout item's minimum stays at
8 px however wide the button claims to be. The `Fixed` policy is what stops the row **stretching**
them, and below a 330 px row they are still allowed to shrink — which is why the narrow sidebar
does not clip any worse than before. The row's minimum falls from 387 px to 332 and the sidebar
container's from 435 to 380, so the clipping recorded on 2026-08-27 is 55 px smaller, not gone: the
pane still allows 260.

### Fixed — the impedance panel curves were built in two places (2026-08-28)

The previous two commits changed the conductance and locus series and nothing happened on screen.
⚠️ **They are created twice**: once in `start()` and once in `clear()` — and `start()` calls
`self.clear()` immediately after its own copy has run, so the `clear()` version wins every time.
Editing the other one is invisible by construction.

⚠️ **And `PlotItem.clear()` empties the legend.** `removeItem()` calls `legend.removeItem()` on
everything it removes, so the legend object survives as an empty, invisible box. Measured: two
entries before `clear()`, zero after, legend still alive. That is why the keys appeared when the
panel was built and vanished at the first acquisition.

Both copies are now one `_build_impedance_curves()`: it clears the two panels, re-adds the legend
keys, then creates the five conductance lines, the five locus sample series and the five dashed
circles. Starting from `clear()` every time is what keeps the count at exactly one and two keys —
adding them anywhere else appends a duplicate pair per acquisition. Verified across three
consecutive calls: 1 and 2 entries each time, locus with `symbol='o'` and no pen, conductance a
2 px line, fit dashed, `_pltGB_seq` reset, and an all-NaN `setData` still harmless.

### Fixed — the legends were anchored outside the plot (2026-08-28)

⚠️ **`addLegend(offset=(-10, 10))` freezes the legend where the panel was when it was created.**
A negative x anchors to the right edge, and the anchor is computed once, while the panel is still
its construction size — it does not follow the resize that the layout applies immediately after.
Measured: with the default offset the legend sits at x = 30 before and after a resize; with
`(-10, 10)` it sits at x = 68.6 both times, computed against a 265 px viewbox, so on the real
panels it landed outside the visible area and never appeared. The impedance panels and the three
panes of the live fit window all use the default anchor now, like `_legend_f` and `_legend_D`,
which is why those two were never affected.

### Changed — dots where there is a fit, lines where there is none (2026-08-28)

Refines the previous commit. The **admittance locus** keeps its samples plus the fitted circle as
the only line: the two have to be distinguishable. The **conductance** goes back to a line — it
carries no fit, so nothing needs telling apart, and a spectrum reads better as a curve. The live
fit window already followed this rule: G(f) and B(f) are curves, the locus is samples.

### Changed — ⚠️ temporary: the frequency and dissipation axes are left alone (2026-08-28)

`Constants.plot_reassert_yrange_freq_diss = False`, **to be restored when the vertical axis is
settled**. It is not the same switch as `plot_force_yrange`, which was already False: with that one
off, `_set_yrange_forced` still called `enableAutoRange` on **every sweep**, so a manual vertical
zoom or pan survived exactly one sweep before snapping back. The axis was not locked to a range, it
was locked to the data.

The two panels now go through `_yrange_freq_diss`, which skips the call entirely while the constant
is False. pyqtgraph then turns autorange off by itself the moment the user drags, so the zoom
stays, and **AUTO in Plot Controls brings the automatic framing back**. Temperature is unchanged.

### Changed — the impedance panels say which line is a fit (2026-08-28)

Both panels drew the measurement as a continuous line, and the admittance panel drew the fitted
circle as a second line in the same colour. Nothing on screen said which was which.

The measured series are **samples** now, in both panels: `pen=None` with a size-3 symbol, the same
way Raw Data View draws its raw sweep. The only line left in either panel is the fitted circle,
which is the point — a fit worth drawing over data has to be distinguishable from it.

Each panel carries a legend: *measured* in Conductance, *measured* and *BVD circle fit* in the
admittance locus. ⚠️ **The legend keys are empty proxy items created with the panels**, not the real
series: those are rebuilt on every START, so a legend fed from them would gain a duplicate entry per
acquisition. Verified that the entry count stays at two across a rebuild, and that an all-NaN
`setData` — the path a deselected overtone takes — still raises nothing now that the item is a
scatter.

There is no fit in the Conductance panel and none is added here: the Lorentzian (FIT 2) lives in the
live admittance-fit window, and this panel shows G(f) as measured.

### Fixed — the fit window's chrome ignored the dark theme (2026-08-28)

Its plots followed the theme after the previous commit; the frame around them did not. The window
is a plain `QWidget`, and the application sheet gives a background to `QMainWindow`, `QDialog` and
`#centralwidget` only — none of which it is.

⚠️ **A background rule that misses is not a neutral omission.** `QWidget {{ color: … }}` matched
anyway, so the window took the dark theme's pale text on the platform's light background: the
"freeze" label nearly invisible and the table unreadable, worse than either theme on its own.
Anything added as a top-level `QWidget` rather than a `QDialog` lands in the same hole.

Three changes:

- `ui/theme.py` names `QWidget#impedanceFitWindow` beside the other window classes, and the window
  sets the sheet on itself as well — the same belt-and-braces `ChevronComboBox` uses for its popup,
  which is a top-level container the window's sheet does not reach either.
- **Tables had no rule at all.** `QTableView` / `QTableWidget`, `QHeaderView::section` and
  `QTableCornerButton::section` are styled now, so a table keeps the panel colour instead of the
  platform's white base under inherited pale text. This is the only table in the application today.
- The green / amber / red of the `rms` and `masked` columns are **two sets, one per theme**: the
  inks chosen against white are muddy on the `#37393b` panel. One `_grade()` decides all of them.
  The status line and the footnote take `palette["muted"]` instead of a hard-coded `#888`.

### Changed — the live admittance-fit window follows the theme (2026-08-28)

`ui/impedanceFitWindow.py` was never connected to `ui/theme.py`. It drew on
`Constants.plot_background_color`, a fixed `(25, 25, 25)`, with the matplotlib
default palette — `#1f77b4` / `#2ca02c` / `#d62728` — while every other panel followed the
interface. Now it reads `theme.PLOT[theme]`: background `(43, 43, 43)` on dark and `#f2f4f7` on
light, axis pen and text pen from `palette["axis"]`, titles from `palette["title"]`, measured G, B
and locus in `Constants.plot_color_multi[n]` (the same blue ramp as the main plots), fits and the
`f_s` marker in `#f44336` — the red Raw Data View gives its peak, for the same reason: the derived
quantity drawn over the measurement.

⚠️ **The `parent` was the visible half.** It was opened as `ImpedanceFitWindow(worker, n)` with no
parent, so it inherited no application style sheet and its frame and table stayed in the platform's
own colours while the rest of the GUI was dark. It is now opened with `theme_name` and `parent=self`
plus `Qt.Window`, which is what keeps a parented widget a window of its own — the same construction
Raw Data View uses. It is not given `WA_DeleteOnClose`: unlike Raw Data View it is cached in
`self._window_fit` and reused, so deleting it on close would leave a dangling reference. Being
cached, it is now rebuilt on a theme switch as well as on a change in overtone count, since the
palette is read when the plots are built.

Numerically nothing moved: driven headless on the archived sweeps, the restyled window reports
R1 = 37.36 / 24.97 / 53.15 / 80.00 / 129.71 ohm, identical to an independent computation.

### Docs — the two circle fits, measured (2026-08-28)

`research/admittance-circle-fit/`: analysis, figures, the PDF, and
`compare_circle_fits.py`, which runs both estimators on one archived sweep so the numbers can be
reproduced.

The impedance panel and the fit window draw **different circles from the same buffers** — radius
0.9 % (n=5) to 10.1 % (n=1) apart, the panel's always smaller, so the R1 it implies would read up
to 11.3 % high. Both are kept on purpose.

⚠️ **The cause is the domain, not the algorithm**, and the comment in `_update_impedance_panel`
that guessed otherwise is corrected. Restricting the *geometric* estimator to the same `+-1` half
width gives -9.9 % of the -10.1 %; Taubin plus trimming on the whole band gives -3.8 %. The domain
matters only because the measured locus **is not a circle**: its radial residual is 1.5 % to 4.3 %
of the radius, smooth and systematic (+10 % at resonance, -7 % at `+-1` half width on the
fundamental, turning points exactly at the core boundary), and the disagreement scales with it
across the five overtones — R2 = 0.92, slope 3.0. Where the BVD circle describes the data the two
agree to 0.9 %.

⚠️ The same comment had claimed the core fit "reproduces the offline reference within a few
percent in both air and liquid". On the fundamental of this sweep it is 10 %, in air.

Neither estimate reaches the datalog: both views are display-only and the logged values still come
from the approximate formula in `MultiscanProcess`.

### Carried from `main` — the real-time time axis is the Q-1 one (2026-08-28)

`c13f45e`, applied clean on `constants.py`, `mainWindow.py` and `dataLogView.py`. The four live axes
print `0 / 45 / 2:00 / 5:00 / 1:02:05` under **`Time (hh:mm:ss)`** instead of bare seconds under
`Time (Sec)`. The plotted x values do not move — still epoch microseconds — so the buffers, the
datalog and the Δ cursors are untouched; only the tick labels are relative.

`Constants.DateAxis` is gone, replaced by `ElapsedTimeAxis` plus the shared
`format_elapsed_seconds`. ⚠️ **Checked here specifically**: no branch-only code referenced the
removed class, and the conductance views draw against frequency, not time, so nothing on this branch
loses an axis. Verified after the cherry-pick — `py_compile`, the app imports, and both axes produce
the same five tick strings as on `main`.

The defects that go out with the seconds axis: the raw epoch printed for the whole warm-up
(`1787904318`), no reference reset between runs, a NaN reference raising out of the paint path, and
a reference taken from `buffer[0]` — the **newest** sample, since `RingBuffer.get_all()` returns
newest-first — instead of `np.nanmin`. `self.start_time` is microseconds in both modes now.

### Carried from `main` — datalog file names follow the Q-1 rule (2026-08-28)

`00481a1`, applied clean: `switcher.py` was already identical on the two branches, and
`constants.py` / `worker.py` / `DATA_FORMAT_sweep_data.md` auto-merged around the impedance work.

`2026-Jul-29_17-03-49_multi_.csv` becomes `2026-08-28_09-56-55_multi.csv`, and a single-overtone run
`2026-Jul-28_19-34-16_fundamental.csv` becomes `..._F0.csv`. The prefix is `%Y-%m-%d_%H-%M-%S`, so
the alphabetical order of `logged_data/` is the chronological one — `Jul` sorted before `Jun` — and
the switcher labels are `F0 F3 F5 F7 F9`, which also takes the space out of the file name. The
multiscan label loses its trailing underscore, a separator with nothing after it; that part is not
from Q-1, which has no multiscan mode.

⚠️ Two copies of the name would have defeated the rename and are gone with it: `Worker.start()` held
its own copy of the format string, so editing the constant renamed nothing, and
`Constants.csv_filename` / `csv_sweeps_export_path` were `strftime` calls **in the class body**,
carrying the moment the module was imported rather than the moment START was pressed. The raw-sweep
dump path now derives from the run's own timestamp inside `store_data`.

Nothing on this branch reads a datalog file name — the conductance viewer works from `g<n>.txt` in
`sweep_data/`, which this does not touch. Verified here after the cherry-pick, not only on `main`:
`py_compile`, the app imports, no reference left to either removed constant anywhere in the
branch-only code, and the names recomposed for every mode.

### Carried from `main` — the sidebar width attempt, tried and reverted (2026-08-27)

`f995a8e` reverts it (one conflict again on the three-pane `setSizes`, back to `[280, 700, 380]`).
The chips share the row as they always did, and the pane is 260/400 again. What follows is kept
because the measurement is worth having, not because the code still does it.

`d61647e`, one conflict: the splitter has **three** panes here (sidebar | plots | impedance dock),
so `setSizes` keeps its three-way form with `SIDEBAR_MIN_WIDTH` in the first slot.

The sidebar's scroll area is `widgetResizable` with the horizontal bar **off**, so a container wider
than the viewport is not scrolled — it is silently **clipped**. The container's minimum is 371 px
and the pane's was 260, opened at 300, so the cards lost their right edge. `SIDEBAR_MIN_WIDTH` = 380
now, maximum 460. Numbers across the day's commits on `main`, CHANGELOG *Changed*.

### Carried from `main` — Plot Controls in two rows, chips that stop stretching (2026-08-27)

`45da71c`, applied clean. AUTO / CLEAR on one row and SET REF / N-SCALE on the next, in a
`QGridLayout` with the slack in an empty third column. **N-SCALE is brown while off and blue while
on** — the other way round from Connect and the temperature toggle, deliberately: it is a checkable
state, so brown means measured hertz and blue means divided by n. The overtone chips get the
temperature ON / RESET treatment, natural width plus a trailing spacer, instead of sharing whatever
width the sidebar has — ⚠️ **and they still do**: pinning them (`22c7bff`, `22c249e`) was reverted
in `f995a8e`, because a fixed width cannot both fit the narrowest sidebar and stay readable. ⚠️ `setFixedWidth` alone did not hold: `theme.qss`
carried `min-width: 0px` on the chip rule, and a style-sheet min-width overrides the widget's own
minimum — the buttons reported 75 and rendered at 42. Reasoning on `main`, CHANGELOG *Changed*.

Verified here with the same gates: the grid holds the four buttons one per cell with the stretch on
column 2, the chip row ends in an expanding spacer, and the unchecked N-SCALE renders 260 brown
pixels and no blue while the checked one renders 260 blue and no brown, on both themes.

### Changed — N-SCALE divides dissipation too, which `main` does not (2026-08-27)

`17a3561` carried clean; this commit is the branch's own behaviour on top of it.

The divisor reaches the four dissipation assignments in `_update_plot`, the Δ-cursor readout for
**both** channels, and the dissipation axis label, which gains "/ n" alongside the frequency one.

⚠️ **The difference from `main` is deliberate and specified, not drift**, and must not be reconciled
by a cherry-pick in either direction: what the dissipation panel holds is not the same quantity on
the two branches. The divisor's docstring says so at the point where someone would be tempted to
"fix" it, and the verification suite reads which contract it is checking from the environment — on
`main` all four dissipation assignments must be **unwrapped**, here all four must be **wrapped**, and
the same gates run on both worktrees.

### Carried from `main` — Plot Controls > N-SCALE (2026-08-27)

`17a3561`, applied clean. Each overtone's frequency is drawn divided by **n** (1, 3, 5, 7, 9) while
the button is held down, so the five can be read against one another. It scales whatever is drawn —
the shift when a reference is set, the absolute frequency when it is not. ⚠️ Display only: the
buffers, the datalog and the status bar keep the measured values. Details on `main`, CHANGELOG
*Changed* and HANDOFF §3.

### Carried from `main` — the plot right-click menu acted on the wrong plot (2026-08-27)

`3ef2e27` clean, `2b7db5a` with one conflict: this branch adds `_pltG` and `_pltGB` to the target
list and their two canvases to the connections. Resolved by keeping the six targets and taking
`main`'s consolidation around them.

The hit test compared a click against rectangles measured in **other scenes** — `sceneBoundingRect()`
is in the coordinates of the item's own scene, and every `GraphicsLayoutWidget` owns a separate one
whose origin is its own top-left corner. Full numbers on `main`, CHANGELOG *Changed* and HANDOFF §3.

⚠️ **This branch felt it hardest.** `main` has four plot targets over three scenes; here it is
**six over five**, because the impedance dock's conductance and admittance views joined the same
set. The Impedance Fit window is worse still: `PlotMenu` is attached per tab, so five tabs are five
more scenes in one target list, and every tab after the first was answering with tab 0's plots.

The main window also drops its own copy of the menu here, as on `main`: the defect existed twice
because the menu existed twice. Verified in this worktree with the same two suites — all panels
answer for themselves across the scenes, the cross-scene coincidences the layout contains are
asserted still present and all resolved correctly, the Δ-cursor item appears only where cursors
exist, and the phase twin still follows `_plt0`'s grid.

### Fixed — the conductance viewer called hide() on a window that no longer exists (2026-08-27)

`_conductance_data_plot` is branch-only and had copied `_raw_data_plot`'s opening line,
`self.window_pro.hide()`. That attribute went away with the matplotlib log viewer carried below,
and the call is the **first statement of the method, outside its `try`** — so `Tools > Conductance
Data` would have raised `AttributeError` before drawing anything. Removed rather than repaired:
hiding an unrelated window was never part of plotting conductance. `main` lost the same line from
`_raw_data_plot` in the same port; this copy was invisible to that commit, and the gate that caught
it was the one asserting `mainWindow.py` no longer mentions `window_pro`.

### Carried from `main` — the two-window log analysis, and the retirement of `data_view/` (2026-08-27)

`1a073d9`, `600a33b`, `6a8779f`, all three applied clean.

`Tools > Log Data` used to open a second, matplotlib viewer of the same log files. That entry is
**gone** (`bdb4b48`, `fbefaa8`, both applied — the first with two conflicts, this branch's two extra
Tools entries and its own copy of the handler): it opened the same Datalog View `File > Open Log…`
opens, so it was two menu items for one window. `openQCM/data_view/` is removed with it. Its two-window
analysis went first into `core/logAnalysis.py` and then into Datalog View's own panel, as draggable
bands rather than four spin boxes — that was the condition for deleting the package.

⚠️ **Four measured defects went out with the move**, and the numbers the old window printed for them
were wrong, not differently rounded: the 9th overtone reported the **7th's** Hadamard deviation
(0.03 where the answer is 1.30), the final window was normalised by the initial window's length, the
Hadamard loop folded the run's last sample into a window starting at sample 0, and a window reaching
past the end of the run lost its last sample. Full numbers on `main` — CHANGELOG *Changed*, HANDOFF
§1 — and not repeated here.

Verified here the same way as on `main`: the panel's text equals `format_report()` on the same
inputs character for character, moving the reference cursor leaves every reported number unchanged,
`openQCM.data_view.main` no longer imports, and this branch's `mainWindow.py` mentions neither the
package nor `window_pro` — which is how the conductance defect above surfaced.

### Changed — the two impedance views move into a card (2026-08-27)

The right-hand dock was the only plot area in this GUI still drawn on bare window background: a
loose label, then the splitter, no frame. `_build_impedance_panel` now puts the conductance
spectrum and the admittance locus in a **compact card** — the same one the frequency and
dissipation readouts wear above their own plots — and the floating "Impedance — exact formula"
label becomes the card's title, so the panel carries one label instead of two. The splitter is
unchanged: both views still collapse.

The look comes from the `cardCompact` property added to the shared style sheet on `main`
(`c43b5cf`, carried below), not from a name `theme.py` would have to know. ⚠️ The property is set
in the builder, which runs at `setupUi()`, **before** `_apply_theme()` puts the sheet on the
window: Qt evaluates property selectors at polish time and a later `setProperty` would do nothing.

Verified off the real builder rather than a mock: the card is the two plots' ancestor, the old
`impedanceHeader` label is **gone** rather than hidden, the title is not duplicated as a loose
label, the splitter still holds both views and both stay collapsible, and — rendered, on both
themes — the card with the property does not look like the same card without it.

### Carried from `main` — compact cards opt in by property (2026-08-27)

`c43b5cf`, applied clean. `QGroupBox[cardCompact="true"]` joins the two `#groupFreqReadout` /
`#groupDissReadout` rules in `theme.qss`, so a card built on this branch can take the compact look
without adding a dead `#name` selector to a file `main` also uses. Measured there on Qt 5.9.7: a
box that sets the property renders pixel-identical to one named `groupFreqReadout`.

### Carried from `main` — the two curve palettes and the grey plot panel (2026-08-27)

`8dc1cf7`. One whitespace conflict in `constants.py` (this branch has a bare blank line where `main`
has a line of spaces, and `plot_color_multi_g` sits between the two palettes); everything else
applied clean.

Dissipation gets its own brown ramp (`Constants.plot_color_multi_diss`), both ramps are now
specified in Rec. 709 luminance, and `theme.PLOT[*]["bg"]` reads the interface's own window colour
so the light plot panel is `#f2f4f7` instead of white. The reasoning is on `main` — CHANGELOG
*Changed*, HANDOFF §3 — and is not repeated here.

Verified here the same way as on `main`, by reading the pens and swatch stylesheets back out of a
live `DataLogViewDialog` rather than out of `Constants`: both ramps lightening, brown steps 35 ± 0,
minimum blue step 28, the three identity blues pinned, the dark panel still exactly `(43,43,43)`,
and both series' palest entry 33 from the light panel. This branch's `mainWindow.py` has all seven
`_pltD` sites on the brown and no live `_pltD` site left on the blues.

⚠️ **Known, not addressed here**: `Constants.plot_color_multi_g`, the hex palette the conductance
plots use (`sweep_data/plot_conductance.py`, 26 call sites), is branch-only and is a copy of an
**older** blue list — `#4663FF`, `#7AA0FF`, `#ADB6FF`, `#FFE4FF` are not, and never were, the
current `plot_color_multi`. It also colours the phase and the raw magnitude plots, not just the
conductance. Aligning it is a decision about those offline figures, not a port of this commit.

### Carried from `main` — combo and spin box restyle (2026-07-29)

`97e2caf`, `1c6bbab`, `b3f9760`, all applied clean. The platform arrow on a `QComboBox` — a square
button with a hard divider — is replaced by a chevron the widget paints itself (`ui/widgets.py`), and
the spin boxes get the same treatment; their buttons stay clickable, only the border and arrow are
removed. The popup is styled on its own objects because its container is a top-level window the main
window's style sheet does not reach, which also meant its colours ignored a theme switch.

Verified here: all five combos and all five spin boxes converted, the popup container takes the
palette's panel colour on both themes with its frame removed, and this branch's seven Tools entries are
untouched. `impedanceFitWindow.py` needed nothing — its overtone combo became the tab bar earlier
today.

⚠️ ~~**Known, not addressed** (same on `main`): the four `QSpinBox` in
`data_view/qt_designer_ui.py` keep the platform look.~~ Moot since 2026-08-27: that viewer was
retired and the package removed.

### Carried from `main` — status bar (2026-07-29)

`d0def43`, applied clean on all three files. The machine state now lives in the colour of **one dot**
(`statusIndicator`) with plain text beside it, as in Q-1 v3.0: NEXT used to say it three times — a
coloured pill, a `<font color>` tag inside every message, and the literal word "Infobar" in front of
each one. Messages are rewritten into Q-1's short register, the connection lifecycle finally reaches
the message line, and the multiscan branches now set a state colour, which neither the dot nor the old
pill ever did.

Checked here that nothing of the old scheme survived on this branch: no `_status_pill`, no
`● Program Status`, no `<font color>` in the bar, no `color_err`. All 19 live message texts match
`main`'s, so this branch had no message of its own left in the old verbose register, and the multiscan
conversion landed in all four branches. The dot cycles grey → green → red as expected and the extra
Tools entries are untouched.

### Carried from `main` — harmonic numbering (2026-07-29)

`78ef8fe`, applied clean. The main window called the fundamental `F0` in the pills, both readout
cards, the hidden radios and the plot legend, while the new views name overtones by harmonic order —
the same resonance read `F0` in one window and `F1` in another. Displayed text only: the widget names
keep the historical `F0` because the controller reaches them as strings. Verified on this branch that
the labels read `F1`/`D1`/`1st` and that `overtoneBtn_F0`, `radioBtn_F0`, `label_F0_col`, `F0` and
`D0` all still resolve.

### Carried from `main` — Datalog View (2026-07-29)

Four more cherry-picks, all clean: `dd5fb37`, `badd438`, `129471d`, `c0a1a92`. Details in `main`'s
CHANGELOG.

- **Datalog View** (`ui/dataLogView.py`, **File → Open Log…**, Ctrl/Cmd+O): opens a datalog and shows
  frequency and dissipation as the shift from a **movable reference cursor**, with a control panel
  carrying the reference readouts and the overtone pills, and temperature absolute in its own small
  panel. Verified here against this worktree's **own** 20 logs — all parse, and the largest
  five-overtone one gives F1..F9 pills, readouts equal to the mean of five samples at the cursor, and
  a cursor that stays in step across both panels.
- `QDialog` joins the theme's window-background rule, so Raw Data View, Peak Data View and Datalog
  View follow light/dark instead of leaving a platform-coloured frame around dark canvases.
- The Open Log handler imports `QFileDialog` explicitly: `mainWindow.py` has no `QtWidgets`, and the
  widgets are reachable as `QtGui.*` only because pyqtgraph injects them there.

⚠️ **Not ported:** `da81e2b`, which restores `Calibration.py`'s CRLF endings after a script normalised
them on `main`. The same mistake was caught here before committing, so this branch's file never lost
them and the patch has nothing to apply.

### Carried from `main` — Peak Data View (2026-07-29)

Two more cherry-picks, `8c40c58` and `c06963f`. Details in `main`'s CHANGELOG; what is specific here:

- **`Constants.BASELINE_POLY_ORDER`** replaces the literal `8` of the calibration baseline. Main had
  seven call sites; **this branch has two more that main could not know about** — `baseline_coeffs_Vmag()`
  in `Multiscan.py` and the same V_MAG baseline in `sweep_data/plot_conductance.py`. Both read the
  constant now: same order, same purpose, and leaving them behind would have recreated the divergence
  one file over. Value unchanged, so no measurement moves.
- **Peak Data View** (`ui/peakDataView.py`, **Tools → Peak Data View**) applied clean. It reconstructs
  the baseline from that constant and re-derives the phase peak, which is not recorded — see `main`'s
  entry. Verified on this branch against the same 5 MHz calibration: five peaks labelled F1..F9, phase
  peaks within their search window, amplitude-to-phase disagreement of −500, −500, +500, −2500 and
  −2000 Hz.

### Changed — Tools > "Impedance Fit (live)": one tab per overtone (2026-07-29)

The window now matches Raw Data View's shape. The overtone combo box is gone: a `QTabWidget` with
one tab per overtone is the selector, labelled from `rawDataView.OVERTONE_NAMES` so one list names
the overtones in both live windows.

Each tab owns its own three panels — G(f) with the FIT 2 Lorentzian, B(f) beneath it sharing the x
axis, and the aspect-locked admittance locus with the fitted circle and the `f_s` marker — so a tab
switch is instant and each overtone keeps its own zoom, which a single shared canvas could not do.
The cost is three empty plots per overtone.

**The cost profile is unchanged on purpose**: every overtone is still refitted on every tick, because
the table below shows them all, and only the visible tab's curves are updated. Switching tab redraws
from the cached fit rather than recomputing it. The table stays one overview across all overtones —
that is the point of it — and clicking a row raises that overtone's tab.

Verified offscreen against a synthetic series-RLC admittance with a C0 offset: five tabs, all five
overtones fitted in one tick and the table filled, only the visible tab drawn, the tab switch drawing
from cache, the row click selecting the tab, and freeze/hide still stopping the timer. The fits
recover `f_s`, `Gamma` and `R1` exactly on that input, at 0.00 % circle residual.

### Carried from `main` by cherry-pick (2026-07-29)

Nine commits, one at a time, `9694d89`..`b6061b0` plus `92ce817` on `main`. The full rationale and
the measured evidence are in `main`'s CHANGELOG; what matters here is how each one met the impedance
work. The per-commit reconciliation notes are in HANDOFF §2, "ported with conflict resolution".

- **`core/resonance.py`** — the filtering/fitting chain and the band walk in one module, imported by
  both acquisition processes and by every viewer. `savitzky_golay` and `parameters_finder` had three
  copies, and the one in `sweep_data/plot_sweep_spline.py` had already drifted: it returned the
  sample index instead of interpolating, overstating the band by up to 2%. On this branch
  `elaborate_multi` is where the two lines of work meet — **all five** Savitzky-Golay calls now go
  through the shared module (the impedance work added four beyond `main`'s one: the phase,
  `Vmag_corr`, `Vphase` and the raw `Vmag`), and the magnitude spline became
  `resonance.spline_fit`, verified **bit-identical** on the snapshot sweeps. The published frequency
  and bandwidth still come from the conductance path, untouched; the magnitude-path band survives
  only to raise the error flags.
- **`core/averaging.py`** — `robust_mean` replaces `scipy.stats.trim_mean` at the six averaging
  sites. `trim_mean` cut `int(proportiontocut * N)` per tail, which is zero below N=10, so outlier
  rejection was an accident of `Constants.environment == 10` rather than a property of the average.
  Bit-identical for N ≥ 10.
- ⚠️ **DEV ONLY — `Constants.environment` 10 → 3** so test runs reach steady state almost
  immediately. **Restore 10 before any production build**, on this branch as well as on `main`. The
  reason is now purely metrological — how many sweeps go into each logged point — because
  `core/averaging.py` removed the robustness dependency. Note the values logged at N=3 differ from
  those logged at N=10 by construction: fewer sweeps averaged.
- **`ui/rawDataView.py`** — Tools → **Raw Data View**: live amplitude and phase sweep per overtone,
  five tabs, with the peak, the dissipation band and the threshold taken from `resonance.py` at full
  sample resolution. Pull model with its own timer; reads memory only, never a file.
- **`common/sweepDump.py`** — the raw sweep dump becomes a development tool, off by default
  (`OPENQCM_SWEEP_DUMP=1` to enable). This branch's **second** series, `g<n>.txt` with the divider's
  raw `V_MAG`/`V_PHS`, goes through the same module via its `prefix` parameter, which was added on
  `main` first so this branch needs no copy of its own. `Tools → Raw Data (from sweep files)` is
  hidden while the dump is off.
- **Phase sweep into the GUI process** (`consume_queue_P_multi`), which also closed a `mp.Queue`
  that `MultiscanProcess` filled on every sweep and nobody drained. Both it and this branch's
  `consume_queue_GB_multi` are drained in `stop()` and in `_update_plot`.
- **Single-overtone warm-up fix** — `Serial.elaborate` raised `UnboundLocalError` on every sweep
  before the buffer filled, swallowed by a bare `except:`, so the first nine sweeps never reached
  the plots.

⚠️ **Known, not addressed:** `sweep_data/plot_conductance.py` still carries its own copy of
`savitzky_golay`. It differs from `core/resonance.py` only in the docstring and in the wording of
its exception messages — the numerical body is identical, so it is a benign duplicate rather than a
divergent one, unlike the `plot_sweep_spline.py` copy that was removed. Worth folding in next time
that file is touched.

### Added — `docs/impedance-analysis/ALGORITHM.md`, the reference for the whole measurement (2026-07-28)
- Every step from ADC counts to the logged frequency and bandwidth, with the code path, the derived
  constants, the reason each guard exists, and a **worked numerical example** on a committed
  `g<n>.txt` that a reimplementation can be checked against sample by sample.
- Preceded by a **verified** account of what this branch changes with respect to `main`: three lines
  in `elaborate_multi()` switch the published frequency and bandwidth from the magnitude channel to
  the conductance, plus one line that switches the sweep re-centring. `constants.py`, `worker.py`,
  `Parser.py` and `mainWindow_ui.py` are purely additive; `mainWindow.py` changes four lines, all
  adding the new plots to existing collections. The magnitude signal feeding `main`'s legacy
  measurement is **bit-identical** on both branches — proven over the whole ADC range, max deviation
  0.000e+00 — so that measurement still runs here unchanged, alongside the new one.
- Two real differences that are *not* the measurement, both documented: the phase channel conversion
  is mirrored (`main` reports `90 − |φ|`, this branch `|φ|`, which is the physical quantity), and
  this branch writes `g<n>.txt` on every sweep.
- ⚠️ Records that the CSV column named `Dissipation_n` is **not** a dissipation: it is
  `half_bandwidth/1e6`, a HALF width in MHz. `D = 2·half_bandwidth/f_r`.

### Fixed — ⚠️ MEASURED VALUES: global phase offset of the AD8302 phase channel (2026-07-28)
- **Root cause of the distorted admittance circles, and it is not what the first
  attempt said it was.** The detector's phase output carries a **global
  per-overtone offset** δ ≈ 7…17° (board + cable phase + detector offset):
  it reads `r(f) = |φ_true(f)| − δ`. Where the true phase crosses zero (air, low
  damping) the reading therefore **dives below zero**, down to −12°. That
  "impossible" negative reading is not a local overshoot — it is
  `min(r) = −δ`, the *signature* of the offset.
- **Two of my own earlier changes were wrong and are reverted.** The morning's
  "G from the folded phase" removed a real and necessary offset correction (the
  old `_phase_signed` shift by `−min(r)` was a crude but broadly correct
  estimator of δ). The afternoon's "fold-overshoot repair" (excision + PCHIP
  bridge) treated the *symptom* of a global offset as a local defect and, by
  pairing a raw G with a repaired B, made the displayed locus worse than before:
  circle residual 10–18 % of the radius against 1.6–3.1 % for the untouched old
  code. `_phase_repair` and the `PHASE_REPAIR_*` constants are gone.
- **The fix: estimate δ by requiring the locus to be a circle.** The
  Butterworth–Van Dyke model guarantees the admittance locus *is* a circle, so δ
  is simply the offset that makes it one — a coarse+fine search over closed-form
  Taubin fits on a decimated slice of the resonance band
  (`_phase_offset_deg`, ~3 ms per overtone against a multi-second sweep).
  This subsumes the old shift, its conditional fold threshold, and the offline
  reference fit's "rotation" parameter — which turned out to be the same physical
  quantity, found independently.

  Circle residual, as a fraction of the fitted radius, over five datasets:

  | strategy | air (4 datasets) | isopropanol |
  |---|---|---|
  | no correction (the reverted morning patch) | 4.1–14.6 % | 2.7–10.6 % |
  | `−min(r)` (the old shift) | 1.2–6.6 % | 4.5–17.6 % |
  | **δ from the circle fit** | **0.75–2.1 %** | **1.7–7.7 %** |

- **Guards, so the correction only applies where it is identifiable**: rejected if
  the best residual still exceeds `PHASE_OFFSET_MAX_RMS` (5 % of the radius) or
  if the optimum is pinned to a search bound. On the damped isopropanol overtones
  both fire, so those keep exactly their previously validated values; the
  fundamental there is corrected (δ = +7.5°, residual 1.8 %).
- **Validation.** On ideal synthetic data the estimator returns **−0.00°** and
  leaves accuracy untouched (err D −0.33 %, unchanged). With a **+12° offset
  injected** into the synthetic phase it recovers **+12.00°** and restores full
  accuracy (err f_r +0.0 Hz, err D −0.33 %); without the correction the same data
  gives err f_r −28 Hz and **err D +102 %**. Reproducibility across two
  independent acquisitions of the same hardware: δ within **0.5°**, f_r within
  **7 Hz**, R_m within **2.4 %**.
- **Effect on published values** (air, sensor S3): f_r moves −20…+2 Hz versus the
  broken intermediate state and now agrees with the offline Lorentzian fit to
  1–15 Hz; D = 9.3/2.8/3.6/4.3/5.0 ppm. Sensor S3 measures **0.89–1.07×** the S1
  reference R_m — a healthy crystal; the anomaly was entirely the phase channel.
- Diagnostics: the offset is printed once per overtone and again only on a drift
  above `PHASE_OFFSET_LOG_DEG` (3°), instead of the per-sweep flood the first
  attempt produced.
- **Known limit — δ is only weakly identifiable on some overtones.** On sensor S2
  (the partially recovered module) the reported δ oscillated between consecutive
  sweeps, alternating over 15.4-17.0° across seven consecutive log lines. Those
  lines are all the FUNDAMENTAL re-logging, not different overtones: an offline
  re-estimate on the same raw sweeps puts δ at 15.8-17.6° on the fundamental
  (depending on smoothing) but at 7.6/9.5/11.8/13.0° on the 3rd/5th/7th/9th, and
  no logged value is anywhere near those.
  This is not noise in the data but the shape of the objective: the
  residual-vs-δ valley is **1.25–1.75° wide** where the crystal is clean, and
  **3.5–6.5° wide** where the residual floor is high (S2's F0 floor is 2.4 % of
  the radius against 0.8 % on S1), so ±0.8° of sweep-to-sweep noise moves the
  minimum without meaningfully changing the fit. Consequences on published values
  over the observed 1.6° wander are small — **1 Hz** on `f_r`, **−2.5 %** on `D`,
  **+4.7 %** on `R_m` — and `f_r` still agrees with an independent Lorentzian fit
  to **0.007–0.32 ppm**. Averaging δ across sweeps would remove the jitter and is
  recorded as a roadmap item, not applied: it introduces cross-sweep state and
  shifts published values, so it needs a decision.

### Added, then DISABLED — saturation mask on the spectra shipped for display and fitting (2026-07-28)
> **Ships off** (`IMPEDANCE_PANEL_MASK_SATURATED = False`). At the floor below it
> removes 35–63 % of the band in water and 20 % on the 9th overtone in air, and
> throwing away half the signal to make the circle rounder is the wrong trade.
> The code, the constants and the measurements stay in place so the study can
> resume from here; with the flag off the behaviour is bit-identical to before
> (water residuals back to 4.1/18.1/9.9/6.4/5.5 %).
>
> Two directions the data suggests, for when it is revisited: **weight** the
> samples by their expected error instead of dropping them, and mask **only the
> circle fit** — which needs a clean arc — while leaving the Lorentzian the tails
> that pin its background. Fixing the root cause is better still: `R17 = 52.3 Ω`
> is far too small a reference for a liquid load, and a switchable reference
> resistor would put the whole sweep back inside the detector's window.

- **What it fixes.** On a liquid load the whole sweep sits in the AD8302's
  dynamic-range corner: against `R17 = 52.3 Ω` a water-loaded crystal reads
  `R1` = 0.6–3 kΩ, so the divider ratio is **−23 to −36 dB** with a resonance
  contrast of about 6 dB. On the 2026-07-28 water run **82 %** of the 3rd
  overtone's sweep is below `RATIO_DB_FLOOR`, and those samples are the straight
  tail that pulls the locus out of round. Dropping them takes the circle residual
  from **18.1 % to 4.7 %** of the radius and brings the two independent Γ
  estimators from −5.5 % to **−0.6 %** apart.
- Applied as a **contiguous interval**, not sample by sample. The divider ratio
  falls monotonically away from resonance so the usable region is one interval by
  construction, but the threshold test flickers where the ratio grazes the floor —
  up to 12 fragments with 1–4 sample holes on that run, which would zigzag the
  panel's line plots. A 5-sample majority filter kills the flicker, then the
  outermost survivors set the interval.
- **Display and fitting only.** The logged resonance frequency and half-bandwidth
  are computed *before* the mask, deliberately: masking removes exactly the
  off-resonance samples that `_half_bandwidth_G_exact` uses as its baseline, which
  is a separate defect (see below). So **no published value changes**.
- **The floor is −28 dB, not the nominal −30, and it is a compromise.** No single
  value is good everywhere; this is the one that fixes the case it was introduced
  for. Circle residual / disagreement between the two Γ estimators:

  | | no mask | −28 dB | −30 dB | −32 dB |
  |---|---|---|---|---|
  | water, 3rd | 18.1 % / −5.5 % | **4.7 % / −0.6 %** | 10.3 % / −4.5 % | 13.4 % / +22.7 % |
  | air, 9th | 7.9 % / −2.9 % | 5.8 % / +20.6 % | 6.6 % / +13.5 % | 7.9 % / −2.9 % |

  So it costs something in air on the 9th overtone: 20 % of that band goes, and
  with the tails gone FIT 2's background and FIT 1's rotation are less constrained
  even though the residual improves. That cost falls on diagnostic numbers only.
- The fit window gains a **`masked [%]` column**, coloured green below 10 %, orange
  below 20 %, red above — because the circle residual keeps looking fine while the
  arc gets too short to pin either fit. The dropped fraction is also printed once
  per overtone and again on a move of more than 10 points.

### Known — the liquid baseline is taken ON the resonance (2026-07-28)
- The sweep window is fixed and sized for air (**−12 kHz / +6 kHz**), while in
  water Γ_FWHM is 1.9–5.0 kHz. So the sweep starts only 2.4–6.3 half-widths below
  resonance and `G − average(G[:100])` subtracts a "baseline" that is **13 % of the
  peak on the 3rd overtone and 66 % on the 9th**.
- It does **not** distort the circle (subtracting a constant translates it, and the
  fit is translation-invariant: 18.2 % either way), but it biases the **published**
  half-bandwidth, because `_half_bandwidth_G_exact` looks for the half-height on
  that translated curve. Against the Lorentzian, which has a free background and is
  immune: Γ is low by **−2.5 % (n=1), −4.3 %, −4.3 %, −7.4 %, −13.9 % (n=9)**.
  D in liquid is therefore underestimated, and the error grows with overtone.
- Not fixed here — it changes published values. Options: take the width from a
  Lorentzian with a free background instead of a half-height crossing, or scale the
  sweep window with the measured Γ.

### Fixed — ⚠️ MEASURED VALUES: δ comes from the fold, not from a roundness fit (2026-07-28, later)
- **Reverts the circular-locus estimator of the same day.** Prompted by the user
  recalling that the published version behaved better, and confirmed by
  reproducing `c83a820`'s reconstruction on all 11 archived datasets.
- **Why it was wrong.** `_phase_offset_deg` minimised the out-of-roundness of the
  admittance point cloud, and applied the sign flip *inside* its own objective. So
  it could buy roundness by pushing δ past the value where the corrected phase
  reaches zero, until the flip landed on the antipode of the circle. It did:
  δ came out up to 12° beyond `−min(r)`, the corrected phase sat at +12° where it
  should be 0, and the flip made **B jump by up to 77 % of its own range**. In air
  that jump is a chord along the circle, so the cloud stayed round while B(f) was
  discontinuous; in water the flip fired with no fold at all and **split the locus
  into two disconnected arcs**, with a fitted circle four times too large.
- **The rms metric was misleading in both directions.** It reported the water
  fragmentation as an improvement (11.1 % against 19.8 %) — a circle through two
  disconnected arcs can have a small radial residual and no physical meaning.
- **δ is not a free parameter.** The reading is `r(f) = |φ(f) + φ_b| − δ`; where the
  argument crosses zero, `min(r) = −δ` exactly. `_phase_offset_fold` takes it from
  the minimum, and when there is **no fold** applies neither an offset nor a flip —
  the original `_phase_signed` behaviour, which was right.
- **Measured across 11 datasets, 55 overtones:**

  | | continuity: max step of B between adjacent samples, % of B range | circle residual, air | water |
  |---|---|---|---|
  | δ from the roundness fit | 20–86 % | 0.8–2.5 % | 3.1–11.1 % (meaningless) |
  | **δ from the fold** | **0.5–7.5 %** | 1.2–7.9 % | 3.8–19.8 % |

- **Independent check that does not involve circularity**: disagreement between the
  two Γ estimators (FIT 1 circle vs FIT 2 Lorentzian, which share nothing). Median
  over 55 overtones **3.78 %** from the fold against **5.03 %** from the roundness
  fit; on the fundamentals the roundness fit is catastrophic (0.37 % against
  37.6 %).
- Effect on published values versus the reverted state: Γ moves by −0.5…+16 %
  depending on the overtone. The attenuator correction, which is verified
  independently by a synthetic THRU, is **kept**.
- `--offset fold|circle|none` in `sweep_data/fit_admittance.py`; `phase_offset_deg`
  and `_phase_offset_deg` are retained, documented as superseded, because *how*
  they fail is the useful part.
- **Still open:** with δ pinned by the fold the air locus is 1.2–7.9 % out of round,
  systematically. A board phase φ_b inside the absolute value fits both channels
  4–5× better and reproduces to 0.2–0.4° across acquisitions, but applied as a
  post-unfold rotation it restores continuity without recovering roundness. See the
  2026-07-28 investigation report.

### Added — live admittance-fit window, Tools > "Impedance Fit (live)" (2026-07-28)
- Runs **FIT 1** (BVD circle, f_s and Γ off the arc geometry) and **FIT 2**
  (Levenberg–Marquardt Lorentzian on G) on every completed sweep, per overtone,
  and shows: **three views** for the selected overtone — G(f) with FIT 2, **B(f)**
  with FIT 1 under it and x-linked, and the B–G locus spanning both rows — plus a
  table for all of them
  with δ, f_s, Γ, D, R₁, L₁, the circle residual, and — the point of having two
  estimators — **FIT 2 minus FIT 1** on both f_s and Γ. Their disagreement is an
  honest error bar in a way a single fit's covariance is not.
- It imports `sweep_data/fit_admittance.py` **by file path** instead of
  reimplementing it. The offline script has to stay standalone (it is run straight
  from a directory of archived `g<n>.txt`), and importing the same file is what
  makes it impossible for the live and offline numbers to drift apart. Verified:
  the window reproduces the offline table to the 8th significant digit.
- Cost, measured on five overtones of a real air sweep: **123 ms** for the first
  fit, **13 ms** for every one after it, against a sweep that takes seconds; a
  timer tick with no new sweep costs 2 µs, and a closed window costs nothing (the
  timer stops on hide). Two things buy that: refitting only when the per-overtone
  revision counter moves, and reusing the previous sweep's rotation angle as a
  bracket instead of re-running the 181-point grid — with the golden search cut
  from 40 iterations to 14, since 40 on a 12° bracket resolves 0.007°, digits that
  do not exist.
- The measured phase offset δ now travels on the existing G/B channel, so the
  window shows it per overtone instead of the user reading the console. `0.00`
  means the estimate was rejected on that sweep.
- **B(f) matters more than it looks.** G is *even* in the phase, so a broken
  reconstruction can leave G and the fitted circle looking perfect while B is
  discontinuous — exactly what the reverted roundness-fitted offset did, stepping
  by up to 77 % of B's range. The B panel therefore reports that step explicitly
  (largest difference between adjacent samples, as a fraction of B's span); a
  continuous trajectory keeps it at a few per cent. The dashed FIT 1 line there
  comes from the circle's own geometry, so where it diverges from the measurement
  is where the circle model fails.
- **C0 is deliberately not shown.** The published spectra have a constant baseline
  removed before shipping, which *translates* the admittance circle — and
  translating it is precisely what C0 does, so the fitted offset is no longer
  ω·C0. f_s, Γ, D and R₁ are unaffected. Run the offline script on `g<n>.txt` when
  C0 is what you need.

### Added — `sweep_data/fit_admittance.py` draws the data it fits (2026-07-28)
- One row of three panels per overtone: the **raw** detector voltages as
  acquired (with the mask floor and the fit band marked), **G(f) with the FIT 2
  Lorentzian** on top, and the **admittance plane with the FIT 1 circle** —
  including the centre and the point the arc regression calls f_s, which makes
  the fitted rotation visible. `--save` writes it, `--no-plot` skips it. The
  frequency axis is detuning in kHz: at 1 Hz resolution on a 45 MHz carrier an
  absolute axis is all offset notation and no information.
- **The figure immediately showed the script was behind the pipeline**: a radial
  spur stuck out of the locus at f_r on every overtone, the signature of the
  uncorrected global phase offset. The offline path applied only the old
  conditional fold flip and relied on the arc-fit rotation to absorb the rest —
  which it cannot, because the offset rotates `(Z_q + R17)` about `-R17`, not the
  admittance locus. `phase_offset_deg()` is now a port of the pipeline's
  estimator; `--no-offset` reproduces the old behaviour for comparison. Circle
  residual on the 2026-07-28 air run: **3.9-7.7 % → 0.68-2.28 %** of the radius,
  and FIT 1 vs FIT 2 agreement on f_s tightens from 23-129 Hz to 2-52 Hz.
- One subtlety, found by measurement: the flip inside the estimator must be
  **unconditional**. Making it conditional on the corrected phase reaching zero
  puts a discontinuity inside the search and manufactures a false optimum — on
  the fundamental it returns +10.0° at 2.01 % residual instead of the true
  +15.8° at 1.17 %.

### Fixed — ⚠️ MEASURED VALUES (verification round, 2026-07-27)
- **Attenuator compensation was 0.600 V instead of 0.61069 V.** The ADC→V
  conversion has to undo the INPB R11/R19 attenuator, and that is **not** one
  clean decade: k = (47.0 + 4.99)/4.99 = 10.4188 = 20.3564 dB, which at
  30 mV/dB is 0.61069 V. The hardcoded 0.600 undid exactly 20.000 dB and left
  0.3564 dB uncompensated, underestimating M = |Z_q + R17| by **4.02 %**. The
  inversion amplifies that by (1 + R17/R_m), because `R_q = M·cosφ − R17` is a
  difference of close numbers at resonance: up to **−22 %** on R_m at the
  fundamental in air. Now derived from the schematic values in
  `Constants.V_MAG_DECADE_OFFSET` instead of hardcoded, and applied at **both**
  conversion sites — `_Vmag_bit_mag` (the published path) and the one inside
  `run()` that writes `g<n>.txt` (the offline reference), which had drifted apart.
  Confirmed by a synthetic THRU (Z_q = 0.001 Ω through the full forward model):
  M read **50.199 Ω** before and **52.301 Ω** after, against a true 52.30 Ω.
- **The conductance is no longer routed through the phase unfold.** G is *even*
  in φ, so it must be computed from the phase exactly as the AD8302 emits it —
  folded. `_phase_signed` does more than flip the sign: it also **shifts** the
  phase by its minimum, and that shift is not sign-symmetric. Sending G through
  it biased the published dissipation by **+6 to +20 %** in air while doing
  nothing about a sign ambiguity G is already immune to. B keeps the signed
  phase, which is the only quantity that genuinely needs it.

  **Combined effect on the published values**, measured on the frozen datasets.
  The two fixes push D the same way, they do not cancel:

  | n | D air before → after | D isopropanol before → after |
  |---|---|---|
  | 1 | 25.08 → 29.74 ppm | 387.1 → 380.1 ppm |
  | 3 | 5.58 → 6.89 ppm | 194.4 → 194.7 ppm |
  | 5 | 5.42 → 6.71 ppm | 146.1 → 146.3 ppm |
  | 7 | 4.86 → 5.65 ppm | 123.8 → 123.9 ppm |
  | 9 | 5.61 → 6.04 ppm | 112.6 → 112.7 ppm |

  `f_r` moves ≤ 13 Hz. R_m rises 7–11 % in air (the direction the underestimated
  M predicted). In liquid the unfold does not fire for n ≥ 3, so only the
  constant contributes there.

  Verification harness: synthetic BVD through the reference forward model
  (attenuator k, Z2_eff, AD8302 transfer functions, ×2/×1.5 buffers, 12-bit ADC)
  into the real `MultiscanProcess` methods. Isolating the formulas, air now gives
  **f_r 0.00 Hz, D −0.34 %, G_max −1.43 %** against analytic truth; the residual
  G_max offset is the R17-vs-Z2_eff item, still open.

### Changed — ⚠️ MEASURED VALUES
- **The published resonance frequency and dissipation now come from the EXACT
  complex-divider inversion.** `elaborate_multi` computes `Y_q = 1/(M·e^{-jφ} −
  R17)` once from the RAW absolute `V_MAG` and the signed phase, and reads f_r
  and Γ off that conductance via the new
  `parameters_finder_impedance_exact()`. The old
  `parameters_finder_impedance()` (approximate `G = cosφ/|Z|`, fed the
  baseline-corrected `V_MAG`) is no longer called. The panel and the datalog now
  share one computation, so they cannot disagree.
- **The half-bandwidth is measured two-sided and interpolated**
  (`_half_bandwidth_G_exact`). The old one returned `f_r − f_left`, correct only
  for a symmetric peak — the real one is skewed by the residual C0 branch — and
  snapped the crossing to the 1 Hz grid, which quantised D by a few percent when
  Γ is a few tens of hertz. Falls back to one-sided when the sweep window holds
  no crossing on a side, which happens on damped loads.

  **Impact, measured on real data.** `f_r` moves by at most 71 Hz (≤1.6 ppm).
  `D` changes a lot, and for the better:

  | | air, D before → after | isopropanol, D before → after |
  |---|---|---|
  | n=1 | 68.4 → 25.1 ppm | 386 → 387 ppm |
  | n=3 | 24.3 → 5.6 ppm | 227 → 194 ppm |
  | n=5 | 17.0 → 5.4 ppm | 183 → 146 ppm |
  | n=7 | 12.7 → 4.9 ppm | 152 → 124 ppm |
  | n=9 | 11.8 → 5.6 ppm | 140 → 113 ppm |

  In air the formula dominates (D falls 2–3×) and the two-sided window adds a
  further ~20 %; in liquid the formula contributes ~5 % and the window ~15–20 %.
  The new values are the physical ones: ~5 ppm on the overtones in air is
  textbook for a good 5 MHz crystal, and 387 ppm at the fundamental in
  isopropanol matches the Kanazawa–Gordon prediction (~400 ppm). The old
  approximate values were inflated 2–4× in air.
  **A pre-change and a post-change datalog are not comparable.**

### Performance
- **The impedance panel no longer dominates the GUI.** It was recomputing and
  redrawing on every `plot_update_ms` tick (20 Hz) data that only changes once
  per sweep. Three fixes: a per-overtone revision counter so the panel repaints
  only on new data (the selector state is part of the key, so toggling an
  overtone still responds at once); the list→array conversion moved to the
  consumer, done once per sweep instead of 20 times a second; and one overtone
  per queue message instead of re-sending all five lists on every
  `elaborate_multi` call, cutting the queue payload and pickling cost 5×.
  Measured on five overtones × 3000 points: steady-state cost per tick
  **≈5 ms → ≈1 µs**, i.e. from ~10 % of the 50 ms budget to nothing.

### Added
- **Live impedance panel** — a right-hand dock in the main window with two
  real-time views, both computed with the **exact** complex-divider inversion:
  - **Conductance G(f)**, all overtones overlaid, x plotted as the offset from
    the detected peak so every overtone shares one axis;
  - **Admittance circle B vs G**, all overtones overlaid, aspect-locked so a
    circle looks like a circle.

  Per-overtone colours match the frequency/dissipation plots, the scan selector
  is honoured (deselected overtones disappear here too), and both views join the
  existing right-click menu (grid, autoscale, reset zoom) and the light/dark
  theme. The panel is collapsible, and the two plots sit in their own vertical
  splitter so either can take the whole height.

  The exact formula (`_phase_signed` / `_RX_exact` / `_G_exact` / `_B_exact`,
  ported from `sweep_data/plot_conductance.py`) runs in `elaborate_multi` on a
  new RAW absolute `V_MAG` chain. It arrived as a display-only path — at that
  point `parameters_finder_impedance()` still published the logged values from
  the approximate formula, and the offline regression fixture confirmed nothing
  had moved. It is now also the **published** path: see "Changed — MEASURED
  VALUES" above.

  Data path mirrors the existing `A_multi` channel: `Multiscan` →
  `Parser.add_GB_multi` → `Worker.consume_queue_GB_multi` →
  `get_G_exact_buffer` / `get_B_exact_buffer` / `get_F_G_values_buffer` → GUI.
  The queue argument is optional, so an older `ParserProcess` call signature
  still works and `add_GB_multi` degrades to a no-op. The whole computation and
  the panel refresh are wrapped in try/except: a diagnostic view must never take
  down an acquisition.
- `Constants.FOLD_THRESHOLD_DEG_G` (5.0) — the air/liquid discriminator for the
  conditional phase unfold, previously hard-coded in the offline script.
- **Impedance panel tuned for damped (liquid) loads.** On an isopropanol
  acquisition the displayed circles came out visibly distorted. Three changes,
  all display-side:
  - **Adaptive window** (`IMPEDANCE_PANEL_BAND_GAMMA`, default 3.0): the
    producer now clips each spectrum to a few half-bandwidths around resonance
    before shipping it. In air the sweep spans ±50 to ±190 Γ and almost all of
    it piles onto one spot of the locus; in a liquid Γ grows to ~1–2.5 kHz and
    the far points are exactly the ones acquired deepest in the AD8302
    dynamic-range corner. Also cuts the queue payload and the redraw cost.
  - **Fitted-circle overlay** (`IMPEDANCE_PANEL_SHOW_FIT`): a dashed circle per
    overtone, so the circle the data supports stays visible even when the raw
    locus is out of round — and its diameter is a far more robust 1/R_m than
    the peak of G.
  - **The fit runs on the core, not on everything plotted**
    (`IMPEDANCE_PANEL_FIT_GAMMA`, default 1.0). Past about one half-bandwidth
    the deviation from a circle is *systematic*, not sporadic, so on a damped
    load a majority of a ±3 Γ window is off-circle and residual-based outlier
    rejection locks onto the wrong subset (measured: −36 % error on R_m at the
    3rd overtone). Fitting the core instead reproduces the offline reference
    within **+0.5 % to +6.6 %** in air and isopropanol alike. `f_r` and Γ now
    travel with the spectrum so the panel knows where the core is; both are
    optional in the payload, so an older producer still unpacks.

### Validated
- **The 5° conditional-unfold threshold is confirmed across the air→liquid
  transition** — the systematic test left open in the handoff. In isopropanol
  the fundamental sits at min|φ| = 2.04°, the critical intermediate case, and
  the rule correctly unfolds it (circle rms 0.52 % vs 33.4 % if left folded),
  while the 3rd to 9th (12.1° to 43.8°) are correctly left alone (e.g. 1.06 %
  vs 2.49 % on the 7th). Right call on all five overtones, in both regimes.

### Changed
- **Aligned with `main`** (merge of `main` @ 52a42a9, 47 commits; pre-merge state
  tagged `v0.1.6G-pre-merge`). The branch now carries the whole `main` line —
  `run.py` entry point, serial connection Steps 1–2, `requirements.txt` /
  `environment.yml`, the GUI redesign (programmatic UI builder + dark/light theme),
  robust trimmed-mean averaging, responsive calibration cancellation, firmware
  `0.1.5a` and `docs/DATA_FORMAT_sweep_data.md` — on top of the conductance feature.
- ⚠️ **Logged values will shift**: main's `trim_mean` replaces the
  Savitzky-Golay + `np.average` on the acquisition ring buffer, and now averages the
  **conductance-derived** frequency and dissipation. By design, not a regression —
  but a pre-merge and a post-merge `logged_data/*_multi_.csv` are not directly
  comparable.
- **G DATA VIEW moved to the menu bar**: **Tools → Conductance Data**
  (`actionConductance_Data`). The old sidebar button is gone — main's redesign
  removed that whole family of buttons in favour of the menu. The handler
  `_conductance_data_plot` is unchanged.
- **DEBUG state removed** (roadmap item, closed by the merge): `environment` back to
  `10`; `plot_autoscale_yaxis` dropped in favour of main's `plot_force_yrange`,
  which gates the same forced Y-range with inverted polarity.
- `Calibration_{5,10}MHz.txt` and `PeakFrequencies{,RT}.txt` now hold the **5 MHz**
  sensor module currently mounted (they previously described a 10 MHz crystal).
  These are runtime output, rewritten by `Calibration.py` on every calibration run.

### Added
- **`g<n>.txt` documented** in `software/docs/DATA_FORMAT_sweep_data.md`: the second
  sweep family written by this branch — same layout as `<n>.txt`, but columns 2–3 are
  the **raw AD8302 voltages** V_MAG / V_PHS instead of dB / degrees. Includes the ADC→V
  conversion, the divider inversion it feeds, and the two traps (never baseline-correct
  V_MAG before the exact inversion; column 3 is `|phase|`, sign folded).
- Example `g<n>.txt` sweeps versioned alongside main's `<n>.txt`, for the same reason
  main versions those: the Conductance Data view needs input on a fresh clone.

### Removed
- The three dead Qt-Designer UI files (`res/mainWindow_new.ui`,
  `res/mainWindow_new_ui.py`, `ui/mainWindow_new_ui.py`). Nothing has imported them
  since the GUI redesign; they only generated merge conflicts.

### Verified
- Offline path **byte-identical** across the merge (`plot_conductance.py`,
  `fileStorage.py`), and offline results identical to the pre-merge baseline to the
  last digit. `py_compile` clean across the package.
- ⏳ **Not yet verified**: on-device smoke test (acquisition, Tools → Conductance Data)
  and the logged-value comparison.

## [Unreleased] — `main`

### Added
- **The `0.1.5c` firmware images exist** — `firmware/openQCM_Next_py_0.1.5c_teensy/` and
  `..._0.1.5c_TEST_teensy/` now carry their `.ino.TEENSY40.hex`, built with the `teensy:avr 1.58.1`
  core (FLASH 55 120 B and 45 500 B). ⚠️ HANDOFF §5 claimed the 0.1.5c image was *already built*;
  it was not, and **no `-TEST` variant had ever been built** — only `0.1.5a` and `0.1.5b` non-TEST
  carried a hex. Without them the update procedure cannot put a current firmware on a board, and on
  a no-TEC prototype the only image in `firmware_update/` is the wrong variant as well as three
  versions old.

- **The two device queries log which path asked** — `[auto]` beside the reply when it is the
  handshake that runs at connection, `[menu]` when it is the operator's check from Tools. One word,
  and it is what distinguishes a board that answers nothing from a board nobody asked.
  - It settled the open question of 2026-09-01, when a bench run appeared to log the
    identification-number reply **twice for a single connection**. A temporary diagnostic printing
    the caller frames and the clock showed the two calls **2.24 s apart**, tagged `auto` and `menu`:
    the handshake, then the manual check that the bench procedure prescribes at that exact point. Two
    events, not one delivered twice. They read alike only because a `0.1.5a` board, which has no
    branch for `'S'`, answers nothing to either.
  - Ruled out along the way, and worth not re-deriving: `actionSerialNumber` is connected **once**,
    in `__init__`; the repository contains no `trigger()` call at all; the action carries no shortcut
    and no `MenuRole`, and the menu bar is not native. Nothing but a click can fire it.
- **Firmware 0.1.5c: `'Q'` ends a sweep in progress** — `firmware/openQCM_Next_py_0.1.5c_teensy/`
  and `..._0.1.5c_TEST_teensy/`, the 0.1.5b pair kept as the previous step. The board sweeps once per
  command and reads serial only at the top of `loop()`, so a sweep ran to completion whatever the
  host did; `'Q'` stops it at the next whole sample and the measurement still terminates with the
  contracted `temperature;status;error;s` line.
  - The poll sits at the **end** of a sweep iteration, so the break never lands mid-line, and it
    consumes only the `'Q'` line — any other character is left for the parser at the top of `loop()`.
  - `'Q'` also gets a **top-level no-op branch**, so the letter does not fall through to the sweep
    parser and silently overwrite `freq_start`. ⚠️ **Corrected 2026-09-01**: this entry first said an
    unrecognised letter sets the board off on a scan from 0 Hz. It does not — `message` is latched
    only after the **third** field, so a single letter never begins a sweep. That is Q-1's failure,
    not ours, and the hardware says so: a `0.1.5a` board, which has no branch for `'S'`, answers
    nothing and keeps working.
  - Both compile for `teensy:avr:teensy40`; `Constants.FW_VERSION` moves to `0.1.5c` with them.

### Fixed
- **UNSET REF wiped the plots and did not unset the reference** — two faults, and the first was
  hiding the second.
  - `reference_not()` called `clear()`, so pressing it emptied the panels of a run that was still
    going. `reference()` has had its own `clear()` commented out for a while; the pair is symmetric
    again.
  - ⚠️ **And it never reset the four `_reference_value_*` holders.** All four draw sites subtract
    them **unconditionally** — not one tests `_reference_flag` — so unsetting lowered the flag,
    wiped the panels, and redrew exactly the same offset curves from the same buffers. The wipe was
    what looked like a reset. They are now zeroed, to the same values and shapes `start()` uses, so
    a run that never had a reference and one that had it removed end up in the same state.
  - `_labelref1` / `_labelref2` go back to *not set*, which the info window prints beside
    *Ref. Frequency* and *Ref. Dissipation* and which had kept showing the stale reference.

- **Single-measurement plots started 4–6 s late** — the relative time axis called zero the first
  sweep *acquired*, not the first datum *displayed*.
  - `Serial.elaborate` pushes a timestamp on **every** sweep but a NaN value until
    `_k >= environment`, since no trimmed mean exists before the circular buffer has filled. The
    origin was `np.nanmin(t1_buffer)` — the oldest timestamp, belonging to sweep 0, a sample that is
    never drawn — so the first visible point sat at `environment × sweep_period`. **Measured 5.4 s**
    for `environment = 3` and a 1.8 s sweep, matching the reported 4–6 s; at the production value of
    **10** it would be 15–20 s.
  - `_first_valid_timestamp()` takes the oldest sample that actually carries a datum — the last of
    the leading non-NaN run, array order running backwards in time — and that becomes zero. First
    point: **+5.4 s → +0.0 s**.
  - It is retried each tick instead of firing once on `_ser_control == environment`: the counter and
    the samples reach the GUI on different queues, so the tick that sees the counter need not be the
    tick that sees the datum.
  - ⚠️ **This reverses a deliberate choice** recorded in `HANDOFF.md` §3, taken on the reading that
    zero means "acquisition started". Zero now means "first measurement shown". The section has been
    rewritten rather than edited, so the next reader does not restore `nanmin` as a fix.
  - ⚠️ **And the note claiming multiscan already used `nanmin` over the buffer was wrong.** Multiscan
    takes `buffer[0]`, the *newest* sample, **per overtone**, then `nanmin` **across overtones** — a
    minimum over overtones, not over time. That is why it never showed the offset. Single mode now
    behaves the same way; multiscan is untouched.

- **The sampling time read 0 for the whole of every single-frequency run** — `Worker.store_data()`
  updated `time_elapsed` **only in its multiscan branch**; the single branch never touched it, and
  carried a `# VER 0.1.4 TODO time controlled sampling time in sigle mode` where the work should
  have gone. The value stayed at its initial `0`, so the status bar's `S:` looked like a broken
  field rather than an unimplemented one.
  - Single mode writes a datalog row on **every** call — the time-controlled sampling of multiscan
    is still a TODO there — so the interval is simply the time since the previous write. The first
    write has no predecessor and leaves the value alone.
  - Measured against a simulated 1.8 s sweep: `0` before the first write, then **1.81, 1.81,
    1.80 s**. It was `0, 0, 0, 0`.
  - ⚠️ **And multiscan stops truncating it.** It computed `int((now - time_pre)/1e6)` while the GUI
    formats the value with `"{0:.1f}"` — a format that is only meaningful for a float — so a 1.8 s
    interval was reported as `1`, off by 45%. Display-only: the datalog's own relative-time column
    is computed separately and is untouched.
  - The new reference is `_last_datalog_write`, in **seconds**, and deliberately not multiscan's
    `time_pre`, which is epoch microseconds. Same trap as `_timestart`.

- **"Time elapsed" was showing the sampling interval, on its own row** — two changes that turned out
  to be one thing.
  - ⚠️ **The number was the wrong quantity.** `Worker.get_time_elapsed()` returns
    `(now - time_pre) / 1e6`, and `time_pre` is reset after **every datalog write** — so it is the
    interval between two samples, not how long the run has been going. The status bar's `S:` is the
    honest label for it; the sidebar's *Time elapsed (sec)* never was. New `get_run_elapsed()`
    returns seconds since START and feeds the sidebar; `S:` keeps the interval. Two labels, two
    quantities, where there had been one value under both.
  - ⚠️ It is measured from **START, not from the first datum**: the warm-up is 3 sweeps in
    development and 10 in production, and a readout frozen at 0 for the first 15–20 s of a run reads
    as broken rather than as warming up.
  - ⚠️ It does **not** reuse `_timestart`, which is seconds in single mode and epoch microseconds in
    multiscan — the same unit split `HANDOFF.md` §3 records for `start_time`. A readout that has to
    work in both modes cannot rest on a value whose unit depends on the mode, and unifying
    `_timestart` would move the datalog's relative-time column in both processors.
  - The readout now sits **on one row with its label**, right-aligned, using the same
    `QHBoxLayout` + `addStretch(1)` shape as the temperature readout. The two already shared a QSS
    rule; the layout was the only thing that still differed.

- **The datalog name in the sidebar was cut with room to spare** — `_show_log_filename` elided the
  text against `lblLogFile.width()`, but it runs while the label is still **hidden**, and a widget
  that has never been laid out carries Qt's default 100 px. So the width was always
  `max(140, 100 - 8)` = **140 px**, whatever the sidebar was doing.
  - Measured with the real font: `Log: 20260901_153045_multi.csv` is **224 px** and fits whole from
    **244 px**, while the sidebar pane is **260–400 px**. The name was being truncated inside a
    panel that had room for all of it, at every width.
  - The second half of the fault was that the width is not a constant either: the sidebar is a
    splitter pane, and nothing re-elided when it was dragged.
  - `ui/widgets.ElidedLabel` now owns it — it keeps the full string, re-elides on resize, on show
    (the label is filled while hidden, and being shown does not have to change the geometry) and on
    font change (the theme makes it bold, and bold is wider), and always carries the whole text in
    its tooltip. Horizontal size policy `Ignored`, for the same reason `label_COM_status` has it: a
    long name must not widen the sidebar.
  - ⚠️ The eliding must not come back to the caller. The caller cannot know the width — that is the
    whole defect, and it is now stated in `_show_log_filename`'s docstring.

- **A board that had just re-enumerated was reported as a board still sweeping** — after a
  firmware update the Teensy re-enumerates the USB device, so the handle the window is holding
  points at a device node that no longer exists and every read raises `OSError(6, 'Device not
  configured')`. `_drain_serial` caught that and returned the same `False` it returns for a board
  that never fell silent, `_board_busy` read the `False` and answered *The board is still sending
  measurement data. Wait a moment and try again.* — advice that cannot work, because waiting does
  not revive a dead handle. The only thing that did was Disconnect/Connect, which the message never
  mentions.
  - ⚠️ **The two failures were always distinguishable and the code threw the distinction away.**
    `_drain_serial` now returns one of three outcomes — `DRAIN_QUIET`, `DRAIN_BUSY`,
    `DRAIN_LINK_LOST` — and prints the elapsed time on the lost-link path. Measured against fake
    handles: a dead handle raises on the first `inWaiting()` in **0 ms**, a board that never stops
    burns the **whole 6 s timeout**. Same `False` before, four orders of magnitude apart on the
    clock.
  - `_board_busy` claims busy only for `DRAIN_BUSY`; the new `_link_lost()` covers the other case
    and `_report_link_lost()` gives it its own message — *the connection to the board was lost […]
    press Connect to reconnect* — and takes the window to Disconnected, so the state matches the
    port. Wired into both firmware-version blocks and the board-number query.
  - ⚠️ `_can_query_device()` could not have caught this and still cannot: pyserial's `isOpen()`
    returns the `is_open` flag, which stays `True` after the device node underneath it is gone.
    Only a real read finds out. That is why the menu entry was enabled and the query went ahead.
  - Verified on hardware on 2026-09-01, downgrading a prototype board to `0.1.5a-TEST` and updating
    it from the software. ⚠️ **The port name does not change across the re-enumeration** on macOS
    (`/dev/tty.usbmodem131313201` before and after), so a reconnect finds the same entry in the
    list — but the handle onto it is still dead, which is exactly what made the fault confusing.

- **The firmware updater is launched observably, and gives the port back** — three defects in
  `_run_firmware_updater`, all found by running the procedure rather than reading it.
  - The path was built from **`os.getcwd()`**, so the updater only opened when the application
    happened to be started from `software/`. Now resolved from the module, like `APP_ICON`.
  - The launch was **silent whichever way it went**: `os.startfile` raises and `open` returns a
    non-zero exit code, and neither was looked at, so a procedure that did nothing read exactly
    like one that worked. It now logs the target and whether it exists, and reports a failed launch
    instead of appearing to succeed.
  - It kept the serial handle across an operation that is **guaranteed** to invalidate it. The
    launcher returns as soon as the loader is on screen, not when the board has been flashed, so
    there is nothing to wait for and nothing to detect: the connection is forfeit the moment the
    operator starts. The window now says so and goes to Disconnected.
  - The disconnect body moved out of `_toggle_serial_connection` into `_disconnect_serial(message)`,
    because the button is no longer the only thing that can end a connection and eleven widgets
    have to move together.

- **The updater hands the loader the right image instead of opening it empty** — `firmware_update/`
  now carries both `0.1.5c` hex files, and `_firmware_image()` picks between them from the version
  the board has just reported: the `-TEST` suffix of a no-TEC prototype selects the TEST image, and
  anything else the production one. The file name is **derived from `Constants.FW_VERSION`**, never
  written out, because the image and the version the check demands are the same fact — spelling it
  twice is how the folder came to ship `0.1.5` while the dialog asked for `0.1.5c`, so the operator
  updated and was immediately asked to update again.
  - ⚠️ Before this, the loader opened with **no file** and the operator browsed a folder whose only
    `.hex` was three versions old and, on a prototype, the wrong variant as well: 172 890 B of TEST
    image against 201 707 B of TEC image, and nothing on screen to say which one belonged there.
  - `Teensy.app` declares **no** `CFBundleDocumentTypes`, so this was checked rather than assumed:
    the binary implements `application:openFile:`, which is what `open -a` sends. Verified against
    Teensy Loader 1.52 — `open` returns 0 and the loader comes up with the image loaded.
  - A missing image is not fatal: the loader still opens empty, exactly as before, and the log says
    which file was looked for. On macOS a non-zero `open -a` with the image retries without it, so
    the procedure can never end up worse than it was.
  - The disconnection is also **announced in a dialog** — *Disconnected from serial port. Firmware
    update in progress. Reconnect when it is done.* Redundant with the status bar and the Connect
    button by design: at that moment the operator is looking at the Teensy Loader in another
    application, and coming back to a window that quietly stopped being connected is how the next
    query gets blamed on the board. Non-blocking, because the loader is what needs the hands.
  - ⚠️ **Verified on macOS only.** The Windows branch drives `TyUploader.exe` with the image as an
    argument through `subprocess.Popen` instead of `os.startfile`, which cannot pass one, and that
    path has not been run. It has to be checked before a production build.

- **`'Q'` was never sent: the stop-sweep write sat in the wrong branch** — it was inside the
  `except` of `_reacquire_serial_lock`, so it could only run when re-opening the port **failed**, and
  a failed `_open_serial_lock` raises with the handle still closed, so even then the write itself
  would have failed. On the normal path — the port comes back, which is every real Stop — the letter
  never left the host. The whole of firmware 0.1.5c's stop-sweep branch was unreachable from the
  software.
  - It survived four bench sessions because the outcome was right anyway: the drain in
    `_serial_query` waits out the tail on its own, which is exactly what it was built to do for
    boards that do not know `'Q'`. The feature was dead and the symptom was cured by its fallback.
  - The bench log is what gave it away: `Drained 7172 bytes` on a `0.1.5c-TEST` board, the same
    count to the byte as on a `0.1.5b` board — the firmware `'Q'` is deliberately withheld from.
    A working `'Q'` cannot leave the tail the same length as no `'Q'` at all.
  - Moved to the success path, and it now prints `Stop-sweep sent to firmware <version>`. Without
    that line the fix is not observable at the bench: both states end with a correct answer, and only
    the drained byte count separates them.
  - ⚠️ **And with it working, `'Q'` turns out not to shorten anything here.** Same board, same
    Stop, `Stop-sweep sent` in the log: still 7172 bytes. The drain now reports its duration too, and
    that is what settles it — **414 ms, of which 268 ms is the unconditional quiet window**. The
    7172 bytes read out in ~146 ms, seven turns of a loop that polls every 20 ms, which on USB CDC
    means they were already in the buffer. A board still sweeping would have taken past 1500 ms.
  - The cause is the **sequence**, not the firmware, whose poll is correct and correctly placed. The
    parent regains the port only after the child releases it, and the child releases it once the
    board has finished, so `'Q'` always reaches an idle board. A timely one would have to be sent by
    the child, and its whole prize is those ~146 ms. The stop path is not being restructured for
    that. `'Q'` stays — right primitive, one write, harmless — but the claim that it turns waiting
    out a sweep into milliseconds was mine and the bench did not support it.

- **A question asked while the board is still talking is answered with sweep data** — after a Stop
  the board keeps sending for the rest of its sweep (~1.8 s per overtone), and
  `reset_input_buffer()` empties what has arrived, not what is still coming. The firmware check read
  `amplitude;phase` lines and reported them as *Please update firmware version*.
  - `_drain_serial()` waits for 250 ms of silence before every query, inside `_serial_query`, giving
    up after 6 s. `_reacquire_serial_lock` also sends `'Q'` now — but only to a firmware that knows
    it, since on an older one the letter would start a 0 Hz scan.
  - `_board_busy()` reports a busy board as busy: *The board is still sending measurement data* and
    not as a firmware to update. Two signs, either enough — the port never fell silent, or the answer
    carries a semicolon.
  - Simulated against a board streaming for 1.8 s: 1360 bytes drained and the real answer parsed; a
    board that never stops is reported busy after 6 s instead of answering with a sweep line.
- **A finished peak detection gives the port back** — its completion path calls only `_enable_ui`,
  never `stop()`, so the GUI never re-acquired the handle and the two device queries stayed greyed
  out until the user disconnected and reconnected.
- **Machine identification number: firmware 0.1.5b as its own folders, and the host side** —
  - `firmware/openQCM_Next_py_0.1.5b_teensy/` and `..._0.1.5b_TEST_teensy/` carry the `'S'` command.
    ⚠️ The **`0.1.5a` pair is restored to exactly what it was and kept**, to be deleted later: the
    previous commit had bumped `FW_VERSION` inside folders named `0.1.5a`, which left a sketch
    reporting a version its own directory contradicted.
  - **Host**: `Tools > Check Board Serial Number`, plus the same query run silently on connect.
    Three outcomes, distinguished on purpose — no valid answer is a firmware older than 0.1.5b,
    `NO_SERIAL` is an unprogrammed EEPROM, anything matching `^\d{3,5}$` within 100–25599 is the
    number. Shown under the brand (`lblSerialNumber`, themed) and in the window title.
  - ⚠️ The window title has **two independent suffixes** — the board number from connect, the
    datalog filename from START — so it is composed in one place, `_window_title()`. Writing either
    straight into `setWindowTitle` erases the other.
  - Verified: all five sketches compile for `teensy:avr:teensy40`; the restored 0.1.5a pair is
    byte-identical to its previous state; and `_query_serial_number` driven against a stub gives
    `1920` → S/N shown and title `openQCM NEXT [1920]`, `NO_SERIAL` → "not programmed",
    empty / `0.1.5b` / `99999` → treated as no answer, and a reply with a leading blank line still
    parses. With a log open the title composes as `openQCM NEXT [1920] — <file>.csv`.
- **Machine identification number: the `'S'` command, in both operational firmwares** — the board
  reports its number over serial, `1920`, or `NO_SERIAL` when the EEPROM has never been programmed.
  It only ever reads: an unprogrammed board is reported as such and nothing is written to it.
  - The branch sits beside `'F'` in both sketches — production and the no-TEC TEST variant, which is
    kept in step with production while the prototype board is in use. `'S'` was free: the protocol
    uses T C P I D X A L F E and a sweep command starts with a digit.
  - Both firmwares go to **`0.1.5b`** (`0.1.5b-TEST` for the variant), and ⚠️ **`Constants.FW_VERSION`
    moves with them**: the host compares the `'F'` reply against that string exactly and pops a
    firmware-update warning on any difference, so a bump that stopped at the sketch would warn on
    every connect.
  - `OPENQCM_SERIALNUMBER` is **1900** — series 19, unit 00. It read 1920 when the sketch was
    written and this entry said so until 2026-09-01; the current value reached this branch
    inside the `0.1.5c` cherry-pick, which staged the whole firmware directory and says
    nothing about the number. See the note at the top of this file.
  - Verified: all three sketches compile for `teensy:avr:teensy40` (programmer 35856 bytes,
    production 55056, TEST 45500).
- **Machine identification number: the programmer sketch** —
  `firmware/openQCM_Next_SerialNumber/`, ported from the Q-1 tool and written to the shared
  serial-number format specification. It writes four bytes into the Teensy EEPROM — magic `0xA5`,
  series, unit high, unit low, big-endian — **the Q-1 layout byte for byte**, so a board programmed
  by either tool reads correctly in both.
  - The format is **`SSNN`, one compact integer with no separator**: series 20 unit 52 is `2052`,
    and the board after `2099` is `2100`. The obsolete `SERIES-NNNN` form appears nowhere.
  - The operator sets **one macro**, `OPENQCM_SERIALNUMBER`; series and unit are derived at compile
    time, so they cannot disagree. A `#error` rejects anything outside 100–25599.
  - An existing number is never overwritten without a `Y` on the serial monitor.
  - Verified: compiles clean for `teensy:avr:teensy40`; the range guard fires at both 99 and 25600;
    and the format expressions, compiled and run on the host, give `100 / 2052 / 2099 / 2100 /
    25599` with the EEPROM round trip intact.
  - ⚠️ `OPENQCM_SERIALNUMBER` is currently the placeholder **100** — set it to the real number
    before programming the first board.
- ⚠️ **TEST-ONLY firmware variant (no-TEC board)** — _internal, temporary; to be removed._
  New Teensy sketch `firmware/openQCM_Next_py_0.1.5a_TEST_teensy/` (version `0.1.5a-TEST`)
  for a special openQCM NEXT board built for testing that **does not mount the
  temperature-control (TEC) section** (no MTD415T on Serial1, no MCP9808, no fan / enable /
  status / control-switch pins). It strips every Serial1/MTD415T interaction (which would
  otherwise block ~250 ms per query on a board with no TEC), keeps the DDS/ADC sweep engine
  identical to production, and **simulates the temperature** (stable `25.00 °C` baseline with
  a slow ±`0.05 °C` wobble; optional real Teensy die temperature via `#define USE_INTERNAL_TEMP`).
  The end-of-measurement line stays fully host-compatible — `temperature;status(0);error(0);s` —
  so **no software change is required**; TEC commands (`T/C/P/I/D/L/X/A/E`) are accepted as
  benign no-ops. Compiles clean for Teensy 4.0. **This is a throwaway variant for internal
  bench testing and will be deleted once the test board is retired — do not build on it.**
- **Pinned dependencies for reproducible setup**: `software/requirements.txt` (pip) and
  `software/environment.yml` (conda). Tested on Python 3.9.12; PyQt5 pinned to 5.9.2
  (the GUI relies on the classic QtGui widget namespace).
- **Serial connection as a separate feature (Step 1)**: dedicated **Connect / Disconnect**
  and **Refresh** buttons (in the Start/Stop row), decoupled from the operation-mode selection.
  - **Refresh** rescans connected devices (serial ports) on demand; disabled while connected.
  - Multi-instance protection via a per-port lock file (`fcntl` on Unix, skipped on
    Windows where COM ports are natively exclusive).
  - On connect the port is validated (open/close probe) and the **firmware version
    check runs here** (moved from the blind call at application startup).
  - **START is now gated on an active connection** (`_enable_ui`), and the port
    combo box is disabled while connected. Connection status shown in `label_COM_status`.
- **Serial connection — Step 2**: the connection now holds a **persistent, exclusive**
  serial handle (`_serial_lock`) while idle (Standby). The GUI serial queries (set
  temperature, TEC on/off, PID, firmware version) go through it via `_serial_write` /
  `_serial_query` instead of opening the port ad-hoc; the port is **handed over** to the
  acquisition process on START (handle closed) and **re-acquired** on STOP.
- **GUI theme system (dark/light)** — first phase (Phase 0) of the GUI redesign inspired by
  openQCM Q-1 v3.0. New `ui/theme.py` (`LIGHT`/`DARK` palettes + a parameterised Qt Style Sheet
  builder + per-theme pyqtgraph plot colors) and a **View → Theme → Light/Dark** menu in
  `ui/mainWindow.py` (`_setup_theme_menu`, `_apply_theme`, `_apply_plot_theme`). The whole window
  (controls, group boxes, tabs, menus, readout fields) and the plots (background, axes, titles)
  follow the active theme; accent blue `#008EC0` and dissipation brown `#DD8E6B` stay fixed on both.
  The choice persists in `QSettings('openQCM','NEXT')` (default light on first run). The per-overtone
  readout fields (`F0`..`D9`, temperature indicator) were migrated from hardcoded white inline styles
  to QSS objectName rules so they theme correctly.
- **GUI single-window shell (QSplitter)** — Phase 1 of the GUI redesign. `_build_shell()` in
  `ui/mainWindow.py` (called at the end of `__init__`) re-parents the fixed two-column grid into a
  horizontal `QSplitter`: a scrollable, collapsible left sidebar of control groups (brand, connection,
  F/D readouts, overtone selector, sampling, Temperature/PID tab, with the action row + status pinned
  to the bottom) and the plots on the right. Widgets are moved as-is (objectNames + signal wiring
  preserved), so it composes with the theme and all existing behaviour; commenting out the
  `_build_shell()` call reverts to the old layout. **⚠️ Visual layout tuning is still pending** (see
  HANDOFF §5): the action-button row is cramped in the narrow sidebar and needs rearranging.
- **Scientific menu wiring (GUI redesign Phase 5)** — completes the File/View/Tools/Help menu.
  `Help → Help` now opens the openQCM NEXT software webpage (replacing the `dummy` placeholder) and a
  new `Help → About openQCM NEXT` dialog shows name/version/description + link; `View` gained
  show/hide toggles for the **Sidebar** (`sidebarScroll`) and the bottom **Status bar**
  (`statusBarFrame`). File→Quit, View→Theme/Δ Cursors, Tools→Raw/Log/Tec, Help→Firmware/Software were
  already wired. This closes the phased GUI redesign (Phases 0–5).
- **GUI refinement pass (main window)** — visual/UX polish on top of the phased redesign:
  - Single **temperature ON/OFF toggle** replacing the two buttons: blue "ON" (enable) / brown "OFF"
    (disable), enabled only while the serial port is connected, kept in sync with the firmware TEC
    status during acquisition (`_toggle_temperature_control` / `_update_tec_toggle` / `_tec_on`).
  - Unified **"secondary" outline button style** (blue outline; brown for a toggle's deactivate state
    — Disconnect, temperature OFF; grey outline when disabled) applied to Connect/Disconnect, Refresh,
    the plot controls, T SET and TEC Reset; each sized to its label (trailing stretch) so it no longer
    fills the sidebar width.
  - **Renames**: Autoscale → AUTO, Set/Clear Reference → SET REF / UNSET REF, Clear Plots → CLEAR,
    Temperature Set → T SET.
  - **Card titles** rendered bold (set on the `QGroupBox` widget font — Qt ignores font-weight on the
    `::title` subcontrol — with the card content reset to normal weight).
  - **Start / Stop** button: larger (17 px, not bold) with minimalist outline glyphs (▷ play / □ stop).
  - **Plot Controls** card anchored just below Temperature (the sidebar stretch now sits between it
    and the Start/Stop button).
  - Removed redundant sidebar captions ("Serial COM Port", the "Connected: …" status label,
    "Operation mode", "Frequency (single mode)"); the **frequency selector is shown only in Single
    Measurement**.
  - **Sidebar**: correct default width (300 px), smoothly resizable (260–400 px); the rich-text brand
    label now wraps so it no longer forces a ~459 px minimum that clipped the column.
  - **Temperature card** redistributed: the setpoint spinbox and the live temperature indicator are
    aligned to the right margin with an expanding gap.
- **GUI System Log tab (Phase 2 of the GUI redesign)** — the center pane is now a `QTabWidget`
  (`centerTabs`) with **Plots** and **System Log** tabs. The plots are re-parented as-is into the
  Plots tab (no widget recreated); the System Log tab hosts a read-only `QTextEdit` (`systemLog`)
  fed by a new `LogStream` class that mirrors the **main process's** `stdout`/`stderr` into the
  widget with `[HH:MM:SS]` timestamps while still forwarding to the original streams (terminal +
  rotating log file unaffected). Installed in `__init__` right after `_build_shell()`, restored in
  `closeEvent`. Theme-aware, monospace (`QTextEdit#systemLog` rule added to `ui/theme.py`). Scope:
  captures main-process `print()`; child-process (Serial/Multiscan/Calibration) prints and
  `logging`-module messages are not intercepted (they keep going to terminal / log file). Adapted
  from openQCM Q-1 v3.0.
- **GUI single Start/Stop toggle (Phase 3a of the GUI redesign)** — the separate Start and Stop
  buttons are merged into one toggle on `pButton_Start`: it runs `_toggle_start_stop()` (Stop if
  acquiring, else Start), stays enabled while running (gated only on an active serial connection),
  and shows **Start** (green) / **Stop** (red) via a `running` dynamic property + `unpolish/polish`
  and theme QSS (`#pButton_Start` in `ui/theme.py`). The visual state flips inside `_enable_ui`, so
  it tracks every idle↔running transition (start / stop / normal completion / calibration cancel).
  The old `pButton_Stop` is hidden and the inline stylesheet on `pButton_Start` is dropped so the
  toggle follows the theme. Adapted from openQCM Q-1 v3.0.
- **GUI datalog filename display (Phase 3d of the GUI redesign)** — while acquiring, the active
  CSV filename is shown in the sidebar (new runtime `lblLogFile` label, middle-elided with the full
  name as tooltip, accent-colored via theme QSS) and appended to the window title; both are cleared
  on Stop. A new `Worker.get_csv_filename()` getter mirrors the names composed by the datalog loop
  (serial: `<ts>_<overtone>.csv`, multiscan: `<ts>_multi_.csv`; calibration returns an empty string
  → label hidden). Adapted from openQCM Q-1 v3.0.
- **GUI theme-aware program status pill (Phase 3c of the GUI redesign)** — the `infostatus` label
  is now styled through a `_status_pill(key)` helper (`standby`/`warn`/`err`/`ok`): the standby
  state follows the active theme palette (fixing the light pill stuck on the dark theme), while the
  warning/error/ok states keep their yellow/red/green backgrounds with forced dark text; all 15
  inline `setStyleSheet` call sites were converted. Status texts drop the hardcoded black
  `<font>` HTML in favour of a `● Program Status: …` prefix whose dot/text color comes from the
  pill stylesheet. A theme switch re-applies the current pill (`_apply_theme` remembers the last
  state via `_status_key`); the "Stanby" typo is fixed. `infobar` message colors are unchanged.
- **GUI overtone quick-select buttons F0–F9 (Phase 3b of the GUI redesign)** — five compact
  checkable buttons replace the legacy overtone radio row visually (the hidden radios remain the
  source of truth for `scan_selector`, so the plotting/readout logic is untouched). Behaviour by
  mode: **multiscan** = multi-select, purely-visual curve filter, live during acquisition (all
  overtones are always acquired); **serial** = exclusive selection that drives `cBox_Speed` (the
  combo lists the calibrated overtones in reverse order) with bidirectional sync, idle-only;
  **calibration** = disabled. Styled via `overtoneBtn` property QSS (accent when checked, kept on
  `:checked:disabled`). Adapted from openQCM Q-1 v3.0 with the NEXT-specific multiscan semantics.
- **GUI sidebar action-area layout (Phase 3e of the GUI redesign)** — resolves the cramped
  action row flagged in Phase 1: **Refresh + Connect** move into the connection card as its bottom
  row (`gridLayout`), styled by theme QSS objectName rules instead of their former inline
  stylesheets; in `_build_shell` the legacy action row is decomposed — the plot controls
  (Reference / Clear) keep the old row, while the **Start/Stop toggle gets its own prominent
  full-width row** (min-height 34) with the **progress bar underneath**, followed by the status
  labels at the sidebar bottom.
- **Responsive, clean cancellation of Peak Detection (calibration)** — ported and adapted
  from the more mature openQCM Q-1 v3.0. The peak-detection sweep can now be stopped mid-run
  without a hard process kill or a corrupt serial state, replacing the previous behaviour where
  the **Stop** button was disabled for the whole (~1 min) sweep.
  - `processors/Calibration.py`: the inner sweep-read loop now polls `self._exit`
    (`while not self._exit.is_set()`) with a short `0.1 s` serial read timeout, so a Stop
    interrupts within ~0.1 s instead of blocking on `serial_timeout_ms` (4 s). On cancellation
    mid-sweep (`_exit` set with `k < calib_sections` and no acquisition error) it emits a `-1`
    sentinel on `parser5` and returns, skipping peak detection / file storage. On start it drains
    any bytes left over from a previously interrupted run before sweeping.
  - `core/worker.py`: latches the `-1` sentinel in `_queue_data5` into `_calibration_cancelled`
    (exposed via `is_calibration_cancelled()`, reset each `start()`); `stop()` now shuts the
    peak-detection process down gracefully (`join` first, `terminate()` only as a fallback) so the
    serial port is released cleanly. Measurement modes (serial/multiscan) keep the direct terminate.
  - `ui/mainWindow.py`: the **Stop** button is no longer disabled during peak detection; the
    calibration branch of `_update_plot` checks `is_calibration_cancelled()` first and tears down
    once; `stop()` reports **"Peak Detection Cancelled"** when invoked during calibration.
    Fixed a latent `AttributeError` this exposed: `stop()`'s legend-removal loop read
    `self._overtones_number_all`, which was only set for serial/multiscan — undefined in
    calibration mode, where `stop()` was previously unreachable (Stop disabled). It is now
    initialised to `0` in `__init__` (and in the calibration `start()` branch), so the loop is a
    no-op. Without this, pressing Stop mid-peak-detection raised before `worker.stop()` ran and the
    sweep continued to completion.

### Added
- **GUI plot interactions (Phase 4 of the GUI redesign)** — adapted from openQCM Q-1 v3.0, on
  NEXT's **two separate** frequency / dissipation panels (single dual-axis panel explicitly
  rejected):
  - **Grid off by default** everywhere (the phase overlay's grid was the only one still on) with a
    per-plot **Show/Hide grid** toggle (`alpha 0.3`; the amplitude and phase-twin grids toggle
    together).
  - **Custom right-click menu** on all four plots (amplitude/phase, temperature, frequency,
    dissipation): Auto-scale, Reset zoom, mouse pan/select-zoom mode switch, grid toggle — one
    `sigMouseClicked` handler per pyqtgraph scene with viewbox hit-testing (the default pyqtgraph
    menus were already suppressed).
  - **Δ cursors on the frequency and dissipation panels**: two movable time cursors per panel
    (amber/green) with a live readout of `Δt` (the axis carries epoch µs → seconds) and `ΔF` (Hz)
    or `ΔD` (ppm) computed by nearest-sample lookup on the plotted buffers (multiscan → the
    fundamental, single mode → the measured overtone, same convention as the status bar). Toggled
    per-panel from the right-click menu or globally via the new **View → Δ Cursors (F / D)**
    checkable action (state kept in sync). Cursor items are parented to the ViewBox with
    `ignoreBounds` so they survive `clear()` and never drive the autorange.
  - Min-Y-scale enforcement deferred by decision.

### Changed
- **GUI palette reduction — Start/Stop toggle now blue/brown** — moving toward a two-color palette
  (openQCM blue `#008EC0` + brown `#DD8E6B`): the Start/Stop toggle is **blue when idle (Start)**
  and **brown when running (Stop)** instead of red. Added `brown` / `brown_hover` palette keys
  (`ui/theme.py`, `#DD8E6B` on both themes). The remaining state colors (status pill yellow/red/
  green) are left for a follow-up pass.
- **GUI center: collapsible amplitude/temperature pane + per-plot readout cards** — the Plots tab
  is now a vertical `QSplitter` (`plotSplitter`): the amplitude/phase-sweep + temperature canvases
  sit on top and can be **collapsed/hidden by dragging the handle** (`setCollapsible(0, True)`);
  the frequency and dissipation plots take the bottom pane. The per-overtone F/D readouts moved out
  of the sidebar "Current Readings" card into two **horizontal cards above their plots**:
  "Frequency (Hz)" above the frequency plot (F0..F9 + color swatches) and "Dissipation (ppm)" above
  the dissipation plot (D0..D9 + swatches). Readout widget names are unchanged (`F0..F9` / `D0..D9`
  / `label_F*_col`; new `label_D*_col` swatches wired into the controller), so the update logic is
  untouched. The now-empty sidebar "Current Readings" card was removed (also helps the sidebar stay
  narrow).
- **GUI Plot Controls card + Autoscale button** — the plot-control buttons moved from a plain
  row into a titled **"Plot Controls"** sidebar card holding **Autoscale**, **Set/Clear Reference**
  (the toggle) and **Clear Plots**. The new **Autoscale** button (`pButton_Autoscale` →
  `autoscale()` → `_autoscale_plot_all(True)`) re-enables **X and Y autorange on all four plots**
  (amplitude/sweep, frequency, dissipation, temperature); it follows the other plot controls'
  enable state (usable during acquisition). Styled as a card via `#groupPlotControls` QSS.
- **GUI Temperature card simplified — removed the inner tab container** — the Temperature card
  wrapped its controls in a single-tab `QTabWidget` whose bordered `::pane` drew a redundant box
  inside the card. The `QTabWidget` is gone; the Temperature Control widgets now sit directly in
  the `groupTempPID` card (borderless `tab` container + `gridLayout_4`, top separator `line_4`
  hidden). The PID widgets stay created on a hidden standalone `tab_2` (kept for the controller /
  future advanced-temperature window). The center Plots/System Log tab widget is unaffected.
- **GUI sidebar horizontal compaction (fine-tuning)** — several changes to narrow the sidebar:
  F0–F9 overtone chips shrunk to the minimum (tight padding, `min-width: 0`, 3px row spacing);
  the TEC **ON / OFF / RESET** buttons moved onto a single compact equal-width row (tight padding);
  **Set Reference / Clear Reference merged into one toggle** on `pButton_Reference`
  (`_toggle_reference` calls `reference()` / `reference_not()` by `_reference_flag` and relabels
  the button; the label is re-synced on Start; `pButton_Reference_Not` is hidden but kept alive);
  the Temperature Control state banner now word-wraps so its longer state strings no longer force
  the card wide; the sidebar scroll `minimumWidth` lowered 220 → 170. The current-readings F/D grid
  is deliberately left for a later pass (now the main remaining width driver).
- **GUI fine-tuning: hide datalog sampling time and the PID section** — the datalog
  sampling-time selector is hidden from the sidebar (kept created/functional — acquisition uses
  the default sampling time; "Time elapsed" stays). The Temperature card is simplified to
  Temperature Control only: the PID Control tab is removed and the now single-tab bar hidden, card
  renamed "Temperature". Everything is **hidden-only** — the PID widgets (`cBox_PID`,
  `spinBox_Cycling_Time/P/I/D_Share`, `pButton_PID_Set` on the still-alive `tab_2`) and
  `cBox_sampling_time` stay created and referenced by the controller, so no logic changed. Advanced
  temperature/PID control is planned as a **dedicated window** (see HANDOFF §5).
- **GUI: programmatic UI builder (redesign R1, structural parity)** — the Qt-Designer generated
  `ui/mainWindow_new_ui.py` is replaced by a hand-written `ui/mainWindow_ui.py` (same
  `Ui_MainWindow` class name, one-line import switch in `ui/mainWindow.py`), in the style of
  openQCM Q-1 v3.0. The builder constructs the single-window shell **directly** — splitter
  [scrollable sidebar | center tabs (Plots | System Log)] — making the whole `_build_shell()`
  re-parenting layer obsolete (method deleted). It also absorbs every widget previously created at
  runtime: Connect/Refresh (connection-card bottom row), the F0–F9 overtone quick-select buttons
  (legacy radios created hidden, still the `scan_selector` source of truth), `systemLog`,
  `lblLogFile`, and the hidden legacy `pButton_Stop`. New **File / View / Tools / Help menu
  skeleton** (File→Quit; Tools→Raw Data / Log Data / Tec Current; Help→Help / Firmware Info /
  Software Info; the theme submenu now populates the builder's View menu). The controller keeps
  all behaviour and only wires signals (`_setup_serial_connection_ui`, `_setup_overtone_buttons`,
  `_setup_log_filename_label`, `_install_system_log` reduced to wiring/aliases). Verified by an
  attribute-contract check (every `self.ui.<name>` the controller references exists on the new
  builder) plus an offscreen `QT_QPA_PLATFORM=offscreen` instantiation; widget properties
  (spinbox ranges/defaults, combo policies, texts, brand header, tab titles) replicated from the
  generated file, which stays in the repo as reference. Visual-style pass (mockup cards, bottom
  status bar) is the follow-up R2 step.
- **GUI: mockup style pass (redesign R2)** — on top of the R1 programmatic builder:
  - **Full-width bottom status bar** (`statusBarFrame`): the program-status pill (`infostatus`) and
    message (`infobar`) move out of the sidebar to the bar's left; compact live readings
    **F / D / T / S** (`statusFreqValue`/`statusDissValue`/`statusTempValue`/`statusSampValue`) and
    the **progress bar** (fixed 160 px) sit on the right. Readings are mirrored from the existing
    update paths: fundamental in multiscan / measured overtone in single mode
    (`_update_indicator_F/_D[_single]`), temperature via a new `_set_indicator_temperature`
    helper, elapsed time next to `time_indicator`; reset to `--` on Stop
    (`_reset_status_readings`).
  - **Card-style sidebar**: "Serial Connection" (COM row + Refresh/Connect) and "Measurement
    Setup" (mode, single-mode frequency, F0–F9 quick-select, datalog sampling + elapsed time)
    become titled group boxes; the readouts card and the Temperature/PID tabs follow; the datalog
    filename sits right above a prominent Start toggle at the sidebar bottom. Brand header
    restyled (left-aligned title + muted subtitle, no hardcoded black).
  - **Dark-theme fix**: the sidebar container and scroll-area viewport now follow the theme
    palette (they defaulted to the platform light palette, leaving gray-on-gray labels on dark).
- **GUI: R2 mockup-fidelity fixes** (after the first on-device check):
  - **Status-bar height bug fixed**: `statusBarFrame` had no fixed height and swallowed half the
    window (squeezing the sidebar into a scroll). Now `setFixedHeight(36)` + the splitter takes
    all extra vertical space (`outer.addWidget(mainSplitter, 1)`).
  - **Mockup styling**: card titles rendered **inside** the rounded cards (bold, objectName-scoped
    QSS); the Temperature/PID tabs wrapped in a **"Temperature & PID"** card; readouts card
    retitled "Current Readings — F (Hz) · D (ppm)"; Start toggle idle color switched to the
    **accent blue** of the mockup (running stays red); F0–F9 restyled as rounded chips;
    status-bar readings use full text color.
  - **Theme quick-toggle** in the menu-bar top-right corner (`themeToggleButton`, shows the theme
    it switches to), wired alongside the View → Theme menu.
  - **Plot canvas order** per the mockup: amplitude/phase sweep + temperature on top, then the
    resonance-frequency and dissipation time series.
- **GUI: dark-theme completeness fixes** (after the second on-device check): generic
  `QPushButton` base style (the untargeted buttons — TEC ON/OFF/RESET, PID Set, Reference/Clear —
  fell back to the native light style on dark), themed scroll bars, themed horizontal separator
  lines, themed splitter handle. **Menu bar forced in-window** (`setNativeMenuBar(False)`): on
  macOS the native system bar swallowed the File/View/Tools/Help row and the corner theme toggle
  (mockup layout restored). Fixed "Temperature _PID" card title — the `&` needed escaping (`&&`).
- **GUI: QSS refinement pass (mockup fidelity)** — refined light/dark palettes (softer window,
  borders and field fills), 10px rounded cards with 13px bold inside titles and wider sidebar
  spacing, restyled inputs (rounded, padded, min-height), **Connect primary / Refresh outline**
  button pair, larger Start toggle (40px, 14px bold), pill-shaped F0–F9 chips, **borderless bold
  readout values** (F/D grid, temperature, elapsed time), themed tabs (accent bold on the selected
  tab, rounded pane), slim rounded progress bar, padded in-window menu items, muted infobar. The
  TEC state banner's six inline styles are replaced by a theme-aware `_tec_state_pill` helper
  (off follows the theme; warn amber / active translucent accent / err red), re-applied on theme
  switch. Note: frequency and dissipation keep **two separate plot panels** by explicit decision.
- **Entry point unified into `run.py`**: added a thin `software/run.py` launcher and
  removed the duplicate root `software/app.py`; the `OPENQCM` class now lives only in
  `openQCM/app.py`. Launch with `python run.py` (or `python -m openQCM`).
- Firmware version check no longer runs automatically at startup; it runs on connect.
- **Robust anti-outlier averaging of the raw acquisition buffer**: every physical observable
  averaged from the 10-sample circular buffer — resonance frequency and dissipation (per
  overtone) and temperature — is now aggregated with `scipy.stats.trim_mean` (proportion
  `Constants.trim_mean_proportiontocut = 0.10`) instead of Savitzky-Golay + `np.average`,
  consistently across **both** acquisition processors (`processors/Multiscan.py`, multi-overtone,
  and `processors/Serial.py`, single-overtone). The former SG (window=3, order=1) was a linear
  3-point moving average with no outlier rejection — a single bad sweep leaked almost fully into
  the logged value (and was amplified at the buffer edges by the SG reflective padding).
  `trim_mean` drops the min/max sample before averaging, staying as smooth as the mean (no median
  "staircase"). The per-sweep Savitzky-Golay (sweep-curve smoothing, Stage A) is unchanged; the
  datalog-decimation average in `core/worker.py` is a separate, pending change.
- **Development: observable plots default to Y autorange** (`ui/mainWindow.py`,
  `core/constants.py`): the per-update forced (padded) Y-range on the frequency, dissipation and
  temperature plots is now gated behind `Constants.plot_force_yrange` (default `False`), applied
  through a new `_set_yrange_forced` helper. With the flag off the plots autoscale tight to the
  data; the forced range — introduced so autoscale would not over-emphasise small signal
  variations — can be restored and its paddings (`y_f_range` / `y_d_range` / `y_t_range`) tuned
  for distribution by setting the flag `True`. The sweep-spectrum plot's own fixed range is
  unchanged.

### Fixed
- **The device queries come back in standby** — after a Stop or a finished peak detection the two
  Tools entries stayed greyed out, so the firmware version and the board number could not be asked
  for again without disconnecting.
  - ⚠️ **Ordering**: `stop()` calls `_enable_ui` *before* `worker.stop()` and a full second before
    `_reacquire_serial_lock()`, so the menu state it computed was a second out of date. The refresh
    moves into `_reacquire_serial_lock()` — every path that regains the port ends there — and
    `start()` greys them the moment it hands the port over.
  - ⚠️ **`_serial_connected` was the wrong test**: `start()` hands the port over by **closing the
    handle without dropping the reference**, so `_serial_lock is not None` stays true while the child
    process owns the port. `_can_query_device()` asks whether the handle is **open** and whether the
    worker is idle, and it now drives both the menu state and the two methods' guards — a greyed
    entry and a refused query can no longer disagree.
  - The refusal message says what to do about either cause: *Connect to the device, and stop the
    acquisition first.*
  - Verified across the lifecycle: disconnected, acquiring, stopped-but-port-not-back and
    connected-without-a-handle all grey the entries; connected in standby and stopped-with-the-port-
    re-acquired enable them.
- **Disabled menu entries look disabled** — the two device queries were correctly unclickable and
  still painted like every other entry, which reads as a bug rather than as a state. ⚠️ Once a style
  sheet sets a colour on `QMenu`, Qt stops applying its own disabled palette to the items, so it has
  to be said: `QMenu::item:disabled` in `disabled_text` (`#9aa0a6` light, `#7c8085` dark), plus
  `QMenu::item:selected:disabled` so the highlight stops following the cursor over an entry that
  would do nothing — an item that lights up and then ignores the click is worse than one that never
  lights up. `QMenuBar::item:disabled` goes with them. It applies to every menu in the application,
  not only these two entries.
- **The two device queries are greyed out unless the board can answer them** — *Check Firmware
  Version* and *Check Board Serial Number* talk to the board over the persistent serial handle, so
  they need an open port and an idle acquisition; while a measurement runs, the child process owns
  the port.
  - ⚠️ Disconnected, the firmware query ran anyway and came back empty, which that code reads as "no
    firmware information" and answers with ***Please update firmware version*** — a closed port
    reported as an out-of-date board, and the wrong problem to go looking for. It now has the same
    not-connected guard the serial-number query already had.
  - `_enable_device_queries()` is called from `_enable_ui` and from both branches that move the
    connection state, so the menu follows Start.
  - The runtime guards stay: a menu item can be reached by a shortcut, and the automatic query on
    connect never goes through the menu.
  - Verified on the three states: disconnected and acquiring both grey the entries and both methods
    warn if reached anyway; connected and idle, the firmware query answers with its information
    popup.
- **A board reply is read as its first non-empty line, everywhere** — the firmware-version check used
  `read_serial.rstrip('\r\n')`, which strips only the **trailing** terminator. A leading blank line
  survives it, so `'\r\n0.1.5b-TEST\r\n'` compared as `'\r\n0.1.5b-TEST'` and raised the
  firmware-update warning; measured, the old rule fails on exactly that shape while the new one does
  not. `_first_reply_line()` is now the single parsing rule for the firmware version and for the
  identification number, which already read replies that way.
- ⚠️ **The branches that raise the update warning printed nothing**, so a wrong answer and no answer
  at all were indistinguishable from the outside. Both now log the raw reply, `repr()` included, and
  the serial-number query prints the raw bytes beside the parsed value.
- **`PopUp.info` does not exist in NEXT** — the board-number query raised `AttributeError` the first
  time the menu entry was clicked with a programmed board. `info()` is a Q-1 method; NEXT's
  equivalent is `info_not_blocking()`, and the call was ported without checking. ⚠️ The reason it
  survived verification: every path was exercised with `auto_mode=True`, which is precisely the mode
  that **skips all four popups**. The regression check now runs `auto_mode=False` with `PopUp`
  replaced by a recorder — `PopUp.warning` is modal and would otherwise hang a headless run — and
  asserts that every method it names exists on the real class: `info_not_blocking` on success,
  `warning` for a blank EEPROM, for no answer, for a closed port and for a running acquisition.
- **Application icon now loads on all platforms** — it was set from non-resolving paths:
  `app.py` used the Windows-only `'\icon\favicon.ico'`, and the window icon + sidebar brand logo
  used the cwd-relative `"favicon.png"`, so no icon appeared on macOS/Linux (or whenever the app
  was launched from another directory). All three now use an absolute, module-relative path to
  `openQCM/res/icon/favicon.png`: `QApplication.setWindowIcon` (dock / taskbar + default window
  icon), the `MainWindow` window icon, and the sidebar brand logo (guarded by `os.path.exists`).
- **Long serial-port name widened the sidebar** — on Connect, `label_COM_status` showed
  "Connected: <port>" and a long port name forced the whole (scroll-bar-off) sidebar wider. The
  label now has an `Ignored` horizontal size policy and `minimumWidth 0`, so its content never
  dictates the sidebar width (the full "Connected: <port>" is kept in its tooltip).
- **Peak-detection / calibration plot was invisible on the light theme** — the live amplitude
  sweep drawn during peak detection (and the serial-mode amplitude sweep and the temperature
  curve) used a hardcoded **white** pen (`Constants.plot_colors[0]` / `plot_color_temperature`),
  which vanished once the theme system set the light theme's plot background to white. These
  single curves now use a theme-aware foreground color (new `theme.PLOT[theme]["curve"]`, dark on
  light / light on dark) via a `_curve_color()` helper, applied at every plot/setData site and
  re-applied on theme switch in `_apply_plot_theme`. The colored multi-overtone
  frequency/dissipation curves were unaffected. Regression from the GUI theme system (Phase 0).

### Docs
- Rewrote `README.md` with a full structure (badges, TOC, features, architecture,
  version history, roadmap).
- Removed internal development references from the README.
- Expanded the Repository Structure (full software package tree) and aligned Quick Start /
  Features / Roadmap with the serial-connection flow (Connect/Disconnect/Refresh).
- Added a developer `HANDOFF.md` (architecture, branches incl. impedance-analysis, planned
  tasks, conventions/gotchas) so the project can be resumed from any clone.

## [v0.1.6G-test] — branch `impedance-analysis` (from v0.1.6-dev)
- Alternative impedance analysis via **conductance spectrum G(f)** derived from
  the AD8302 MAG/PHASE signals (software post-processing, same firmware).
- Core in `processors/Multiscan.py`; offline script `sweep_data/plot_conductance.py`.
- Note: approximate formula; development/DEBUG state. Not production-ready.

### Unreleased (impedance dev — 2026-07-21)
- **G DATA VIEW / `sweep_data/plot_conductance.py`** — offline-only additions
  (the live `Multiscan.py` pipeline is unchanged):
  - **Susceptance vs conductance (B–G) plots** — admittance locus per overtone.
    A raw `B = sin(phi)/|Z|` version (folded phase → "lens" shape), plus a
    **motional** version that reconstructs the *signed* phase (re-activated the
    unused `_phase_V_phase` unfold) and removes the baseline from G and B so the
    locus closes into the **admittance circle** (1:1 aspect via a new optional
    `_plot(..., aspect_equal=True)`).
  - **Exact complex-divider formula** (`_RX_exact`/`_G_exact`/`_B_exact`, from
    `docs/impedance-analysis/conductance-calculation.md`): inverts the divider
    `Z_q = M·e^{-j·phi} − R17` and computes `Y_q = 1/Z_q`. New "conductance
    (exact formula)" spectrum + exact admittance circle, side by side with the
    approximate ones. On real 5 MHz data the exact G_max is ~5× higher
    (physically plausible R_m), matching the synthetic prediction.
  - **Unit fix**: the "conductance shifted" plots were labelled mS but plotted S;
    now converted to mS.
  - ⚠️ **The "exact" formula is NOT yet validated against hardware** — the source
    doc `conductance-calculation.md` and its constants (R17, AD8302 slopes, V_CP,
    unfold heuristic) still need validation with known reference impedances; the
    synthetic test only proved algebraic self-consistency. See the doc's
    "VALIDATION STATUS" banner and `HANDOFF.md`.
  - ⏳ **Pending**: once validated, port the exact formula into
    `parameters_finder_impedance` (live pipeline) — this **will change the logged
    frequency/dissipation values**.
  - **Conditional phase unfold (liquid fix)** — new `_phase_signed()` used by the
    motional and exact B–G plots. The AD8302 outputs |phase| only; the previous
    always-unfold (`_phase_V_phase`: shift min→0 + flip after the minimum) is
    correct **only when the phase actually crosses zero** (air / low damping).
    In liquid the phase minimum stays 10–40° above zero (heavy damping, C0/stray
    dominated — no zero crossing): unfolding there subtracted a large real offset
    and inverted half the sweep, distorting the admittance locus into an **"S"**
    (observed on-device in liquid). `_phase_signed` unfolds only if
    `min|phase| < fold_threshold_deg` (default 5°; air minima ~0–2°, liquid
    ~10–40°), otherwise the raw phase already is the signed phase. Verified on
    synthetic BVD in both regimes: liquid exact G/B error 55%/121% → **0.000**,
    air unchanged. **Confirmed on-device**: the liquid B–G loci now close into
    circles (no more "S"). ⏳ A *systematic* test across the air→liquid transition
    (validating the `fold_threshold_deg` discrimination) is still to be run.
  - **Exact-formula fix + AIR VALIDATION (2026-07-23)** — root cause of the
    negative-resistance/negative-G circles found: the exact inversion was fed the
    **baseline-corrected** `V_MAG` (relative level; calibration polynomial
    subtracted), which scales `M = R17·10^((0.9−V)/0.6)` by `10^(Vb/0.6)` (0.55×
    at F0 → `M(res) < R17` → `R_q < 0` everywhere). **Fix**: new `amp_a_sp_raw`
    chain (same SG+spline, no baseline subtraction) feeds `_RX_exact`; the
    approximate path is untouched. The phase channel receives no baseline anywhere
    (verified offline + live) — correct for this method. Source PDFs confirm the
    divider topology and the INPB ×10 attenuation already compensated by the
    −0.6 V conversion offset. **On-device air validation (5 MHz)**: all exact
    circles at positive G; `R_m` = 10.6/12.1/40.5/76.5/132.6 Ω (F0→9th), `D` =
    3–10 ppm, circle-fit diameter = `G_max` within ±5% (rms 1–6%). The nominal
    constants are **rehabilitated**; remaining for metrology: phase systematics
    (esp. liquid) via reference-impedance calibration. Docs: rewritten
    "VALIDATION STATUS" banner in `conductance-calculation.md`.

## [v0.1.6-dev-073] — `main`
- GUI: buttons reorganized into an "Add-On" menu, Temperature/PID tab widget.
- Robustness: fallback when reading `PeakFrequenciesRT.txt`; exit confirmation.
- `data_view/main.py` refactor. Measurement logic unchanged.
- Firmware updated to **0.1.5a** (POT_VALUE 240, noise reduction).

## [v0.1.6-dev] — `main`
- **Automatic peak detection**: fundamental + overtones [3,5,7,9], auto-classifies
  the quartz @5MHz/@10MHz.
- **TEC current monitoring** (serial command "A").
- **Dark UI + real-time plot** performance (setData, 50 ms timer, TEC SecondWindow).
- Multi-start bugfix; Linux path separator fix.

## [v0.1.5] — `main`
- Production baseline, working and stable.
